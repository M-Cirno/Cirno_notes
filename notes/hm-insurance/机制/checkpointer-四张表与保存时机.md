---
title: "Checkpointer 四张表"
date: 2026-11-26
description: "Checkpointer 把「图执行到哪一步、State 长什么样」拍成快照存进 PG——本篇讲它**存了什么、什么时候存**；写入怎么被合并成新的 State，见 [state-字段与更新路径](./state-字段与更新路径.md)。"
categories:
  - "安心保项目"
  - "机制"
tags:
  - "PostgreSQL"
  - "LangGraph"
  - "Python"
  - "Agent"
top: true
outline: [2, 4]
---

# Checkpointer：四张表与保存时机

> 类型：机制讲解
> 日期：2026-11-26（2026-11-28 重写保存时机：触发动作与两个原语分层）
> 一句话：Checkpointer 把「图执行到哪一步、State 长什么样」拍成快照存进 PG——本篇讲它**存了什么、什么时候存**；写入怎么被合并成新的 State，见 [state-字段与更新路径](./state-字段与更新路径.md)。
> 项目: hm-insurance
> 实例: `AsyncPostgresSaver`（langgraph-checkpoint-postgres 3.2.0）

## 一、定位：管执行现场，不管业务数据

很多人的第一反应是「LangGraph 版的 ORM」——**不对**。ORM 管的是业务数据（用户、订单、会话标题）；Checkpointer 管的是**图的执行现场**。

![定位](./Checkpointer-01定位.svg)

三个要点：

1. **它是框架的一部分**，不是你写的。`agent.astream_events(...)` 执行时，Pregel 引擎自己在 super-step 边界调用 `aput` 保存——业务代码一行都没写，数据已经在库里了。
2. **它和业务库分开**。项目里两者共用同一个 PG 实例，但用**独立连接池**：

```python
checkpoint_pool = AsyncConnectionPool(
    conninfo=settings.db.checkpoint_url,
    min_size=1, max_size=5,
    kwargs={
        "autocommit": True,        # Checkpointer 自己管事务边界
        "prepare_threshold": 0,    # 不做预准备语句
        "row_factory": dict_row,   # 行转 dict
    },
    open=False,
)
```

分开的理由：Checkpointer 的连接是 autocommit 语义，和业务 ORM 的事务语义不同，混用会互相拖累。

3. **它必须是应用级单例**。`init_checkpointer()` 里调了 `setup()`（幂等建表），返回的 saver 要传给 `create_agent`，同一个 thread_id 才能续接同一份状态。

## 二、接口：常用的就五个

接口分两层——**平时你用的是上层，底层那些是框架在调**：

![接口](./Checkpointer-04接口.svg)

上层通过 `CompiledStateGraph` 暴露，项目里用到三处：

```python
snapshot = await agent.aget_state(config)                    # 读最新快照
await agent.aupdate_state(config, {"additional_info": ...})  # 手动改 State 并保存
agent.checkpointer.adelete_thread(thread_id)                 # 删会话（穿透到底层）
```

底层 `AsyncPostgresSaver` 还有十几个方法（`aput` / `aput_writes` / `aget_tuple` / `alist` / `acopy_thread` / `aprune` …），但**常用的就 5 个**：`setup`、`aput`、`aput_writes`、`aget_tuple`、`alist`，加上删除用的 `adelete_thread`。其余是高级场景（线程复制、历史裁剪），框架自己会调，不需要记。

## 三、四张表

每个刚接触的人都会说「三张表」——漏了 `checkpoint_migrations`。`setup()` 实际执行 **10 个 migration**，建出 4 张表 + 3 个索引。

![四张表](./Checkpointer-02四张表.svg)

实测全库数据量：

```
checkpoint_migrations: 10 行   ← 当前 schema 版本 v=10
checkpoints:           208 行
checkpoint_blobs:      250 行
checkpoint_writes:     303 行
```

四张表分工的**一句话版本**：

| 表                      | 干什么                         | 为什么必须单独一张                                 |
| :---------------------- | :----------------------------- | :------------------------------------------------- |
| `checkpoint_migrations` | 记账：schema 升到第几版        | 没有它，`setup()` 无法判断哪个字段已加过           |
| `checkpoints`           | 索引：一行一个快照的头         | 列历史时不能把 State 全读出来                      |
| `checkpoint_blobs`      | 内容：按 channel 存实际值      | State 体积大且每次只变一点，不能整个重写           |
| `checkpoint_writes`     | 缓冲：节点产出、尚未合并的写入 | 多个节点可能并行写同一个字段，需要先记账再统一应用 |

### 表 1：`checkpoint_migrations`

记录迁移脚本执行到第几版，一行代表执行过一次迁移。

**为什么需要**：框架升级会改表结构（比如给 `checkpoint_writes` 加 `task_path`）。应用每次启动都会调 `setup()`，如果不知道"已经加到哪一版"，就会重复建表或重复加字段——前者报错，后者失败。

**解决什么**：让 `setup()` 幂等。启动一百次和启动一次结果一样；升级时只跑「版本号大于当前 v」的那几条 SQL。字段只有一个 `v INTEGER PRIMARY KEY`，值直接取 SQL 在 `MIGRATIONS` 列表里的下标，新增迁移往列表尾追加即可。

### 表 2：`checkpoints`（主表）

每个 super-step 结束时的**快照头**。一行代表图在某一刻的完整状态索引。

**为什么需要**：恢复会话时要知道「上一次执行到哪一步、State 的哪个版本、父快照是谁」。这些信息必须能**不解序列化就查出来**——否则列一次历史要把几十个快照的 messages 全读进内存。

```sql
thread_id            TEXT NOT NULL,
checkpoint_ns        TEXT NOT NULL DEFAULT '',
checkpoint_id        TEXT NOT NULL,
parent_checkpoint_id TEXT,
type                 TEXT,
checkpoint           JSONB NOT NULL,
metadata             JSONB NOT NULL DEFAULT '{}',
PRIMARY KEY (thread_id, checkpoint_ns, checkpoint_id)
```

| 字段                   | 是什么                              | 为什么                                                                                                                                      |
| :--------------------- | :---------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------ |
| `thread_id`            | 会话 ID，前端传的 UUID 字符串       | 所有操作都以会话为单位，必须能按会话过滤；用 `TEXT` 是因为框架不限定业务侧主键类型                                                          |
| `checkpoint_ns`        | 命名空间。父图为空串，子图为路径    | 父子图各有 State，同一 thread 下会产生两套快照，没有它就无法区分；默认空串而非 `NULL`，因为主键里的 `NULL` 不参与唯一性判断，会导致重复插入 |
| `checkpoint_id`        | 本快照 ID（UUIDv7）                 | 每个快照要被独立寻址（resume 要精确指定）；UUIDv7 前 48 位是时间戳，字符串排序即时间序                                                      |
| `parent_checkpoint_id` | 上一个快照 ID，首个为 `NULL`        | 沿链回溯（时间旅行）、分叉检测（同一 parent 多个 child 说明发生了 resume）。**它不参与"恢复时选哪个快照"**                                  |
| `type`                 | 序列化格式标记                      | 给未来留的扩展位。当前实现把值放 blob 表，这一列实测都是 `NULL`                                                                             |
| `checkpoint`           | JSONB：快照元信息                   | 必须携带"哪些 channel 在这一步变成了什么版本"；用 JSONB 是因为这些元信息随框架版本演进，拆列就要改表                                        |
| `metadata`             | JSONB：`{"step":1,"source":"loop"}` | 列历史、按步排序是高频操作，单独一列可以只读它；塞进 `checkpoint` 则每次排序都要解析整个快照体                                              |

#### 恢复时到底选哪个快照

这是最容易误解的一点。看 `aget_tuple` 的源码：

```python
if checkpoint_id:                      # config 里带了 id
    where = "WHERE thread_id=%s AND checkpoint_ns=%s AND checkpoint_id=%s"
else:                                  # 没带 id
    where = "... ORDER BY checkpoint_id DESC LIMIT 1"   # 取最新
```

![恢复选取](./Checkpointer-08恢复选取.svg)

| 场景                          | 取哪个快照                         | 用途                     |
| :---------------------------- | :--------------------------------- | :----------------------- |
| config 指定了 `checkpoint_id` | **精确取那一个**                   | 时间旅行、指定某一步回溯 |
| 没指定                        | `checkpoint_id` 最大的，即**最新** | 正常续聊                 |

**不是「取上一个」**。原因很实际：发生过 resume 后，同一个 `parent` 会有两个 child（中断前的分支、恢复后的分支）。此时"上一个"没有定义，只能靠"最新"或"显式指定 id"来确定。这也是为什么「恢复」和「回溯」是两个动作——恢复默认最新，回溯必须指定。

#### `checkpoint` 里那 7 个键

| 键                 | 是什么                      | 为什么                                                                            |
| :----------------- | :-------------------------- | :-------------------------------------------------------------------------------- |
| `v`                | 快照结构版本（实测 4）      | 框架改过结构，旧快照要能被识别并兼容解析                                          |
| `id`               | 与 `checkpoint_id` 相同     | 冗余一份，读取后可与行字段互校                                                    |
| `ts`               | 生成时间                    | 排查"这一步为什么慢"需要时间戳，而 `metadata` 只有 step 没有耗时                  |
| `versions_seen`    | 各节点已见过的 channel 版本 | 判断节点要不要重跑：版本没变就跳过，这是断点恢复不做无用功的依据                  |
| `channel_values`   | 本步更新过的 channel 的值   | 小值（`active_workflow` 这种几十字节）直接内联，避免再查 blob 表                  |
| `channel_versions` | 每个 channel 当前版本       | 恢复时要知道"读哪个 version 的 blob"，全靠这张映射                                |
| `updated_channels` | 本步更新了哪些 channel      | 排查最快的一眼：有 `branch:to:*` 说明发生了跳转，只剩 `messages` 说明只是对话推进 |

### 表 3：`checkpoint_blobs`

按 `channel + version` 存 State 里各字段的**实际值**（序列化后的二进制）。

**为什么需要**：`messages` 会从几百字节长到几十 KB，而且每一步都在变。如果塞进 `checkpoints` 的 JSONB，主表会迅速膨胀——列 100 个快照的历史要把所有 messages 一起读出来。

```sql
thread_id, checkpoint_ns, channel, version → PRIMARY KEY
type TEXT NOT NULL,
blob BYTEA
```

| 字段                          | 是什么                                                | 为什么                                                                                      |
| :---------------------------- | :---------------------------------------------------- | :------------------------------------------------------------------------------------------ |
| `thread_id` / `checkpoint_ns` | 归属会话与命名空间                                    | 和主表对齐，删会话时能按 `thread_id` 批量清理                                               |
| `channel`                     | 这个值属于哪个 State 字段                             | State 是多字段结构，按字段分片才能"只写变了的那个"                                          |
| `version`                     | 该 channel 这个值的版本号（形如 `...0003.0.7332...`） | 主键放 version 而不是 `checkpoint_id`，是为了让**多个快照共享同一个版本**——值没变就不重复存 |
| `type`                        | 序列化格式，实测 `msgpack`                            | 读取方要知道怎么反序列化；msgpack 比 JSON 紧凑，且能还原 `AIMessage` 这类对象               |
| `blob`                        | 序列化后的二进制值                                    | 用 `BYTEA` 不用 `JSONB`：二进制更省空间，且不需要数据库理解内容                             |

#### 行的粒度：四元组确定，一版一行

![blobs 的行结构与版本复用](./Checkpointer-09增量与全量.svg)

`checkpoint_blobs` 的一行由 **`(thread_id, checkpoint_ns, channel, version)` 四元组**确定，存的是该 channel 在该版本上的**完整快照**。三条推论：

- 同一 thread、同一 namespace 下，同一 channel 的**每个不同版本各占一行**，不是每个 channel 只有一行。
- 只有 channel 发生变化才产生新版本、新增一行；值没变时，相邻两个快照的 `channel_versions` 指向同一个 version，**共用同一行**。
- 每行是完整值而非差量，体积随字段内容增长（实测见下一条）。

`checkpoints` 表本身不存状态值，只有 `channel_versions` 这类元信息——值全部在 blobs，小值则内联在 `channel_values`。

写入判断再分两层。

**第一层：跨 channel 是增量的。** 只写版本号变大了的 channel：

```python
new_versions = {k: v for k, v in current_versions.items()
                if v > previous_versions.get(k, null_version)}
```

某一步只有 `messages` 变了，就只写 `messages`，`active_workflow` 一条不写。

**第二层：单个 channel 内部是全量的。** 新版本写入时存的是该 channel 此刻的完整值——`messages` 各版本的 blob 大小可直接验证：

```
180 B → 487 B → 1535 B → 9485 B → 11742 B → 13020 B
```

大小随对话推进而增长，说明每一版都是完整的消息列表。如果存增量，所有版本应该都只有几百字节。

例外是 `DeltaChannel`：这类 channel 每步只在 blobs 里写一个零字节哨兵，真正的增量落到 `checkpoint_writes`，恢复时沿祖先链重放。项目的 `messages` 用的是 `add_messages`，不是 `DeltaChannel`，所以走上面的全量路径。

**还有第三种情况：根本不进 blob。** 原始类型（`str` / `int` / `float` / `bool` / `None`）直接内联在 `checkpoints.checkpoint` 的 `channel_values` 里：

```python
for k, v in checkpoint["channel_values"].items():
    if v is None or isinstance(v, (str, int, float, bool)):
        pass                    # 原始类型：留在主表 JSONB 里
    else:
        blob_values[k] = ...    # 复杂对象：摘出来写 blob
```

实测某会话的 blobs 只有 3 个 channel，`active_workflow` 不在其中——它是字符串，内联在主表 `channel_values` 里：`{"active_workflow": "chitchat", "previous_workflow": ""}`。

**读的时候怎么拼回来**：先查 `checkpoints` 一行拿 `channel_versions`（每个 channel 该读哪个版本），`channel_values` 里有内联的直接用，缺的按 `(thread_id, ns, channel, version)` 去 blobs 取，最后 msgpack 反序列化。一次读取 = 1 次主表查询 + N 次 blob 查询。

### 表 4：`checkpoint_writes`

记录节点**刚产出、还没合并进 State** 的写入。

要说清它，先看一件事：**节点的 return 值不是立刻改 State 的。**

```python
# 1. 节点返回 dict / Command，比如 router_node
return Command(
    update={"active_workflow": "recommendation_plan", "previous_workflow": "chitchat"},
    goto="recommendation_plan",
)

# 2. 框架不立刻改 State，而是把 update 拆成一条条「写入」存进 checkpoint_writes
#      task_id=<本次 router 执行的 task id>
#      task_path='~__pregel_pull, router'
#      idx=1  channel=previous_workflow  type=msgpack  blob=<chitchat 序列化>
#      idx=2  channel=active_workflow    type=msgpack  blob=<recommendation_plan>

# 3. 下一个 super-step 开始，框架读这些写入，按 channel 的 reducer 合并进 State
```

所以「待应用」= **已经产出、还没合并进 State**。

```sql
thread_id, checkpoint_ns, checkpoint_id, task_id, idx → PRIMARY KEY
task_path TEXT NOT NULL DEFAULT '',
channel TEXT NOT NULL,
type TEXT,
blob BYTEA NOT NULL
```

| 字段                                            | 是什么                                            | 为什么                                                                                 |
| :---------------------------------------------- | :------------------------------------------------ | :------------------------------------------------------------------------------------- |
| `thread_id` / `checkpoint_ns` / `checkpoint_id` | 归属哪个会话、哪个命名空间、将要应用到哪个快照    | 写入必须挂在"它要应用的目标快照"上，恢复时才知道这批写入属于哪一步                     |
| `task_id`                                       | 产生这笔写入的任务 ID（一次节点执行 = 一个 task） | 同一 super-step 里多个节点并行执行，没有它就无法区分「这笔是谁写的」，应用时会互相覆盖 |
| `idx`                                           | 同一 task 内多笔写入的顺序号                      | 一个节点可能同时写多个字段，需要顺序号保证按产出顺序应用                               |
| `task_path`                                     | 任务执行路径，实测形如 `~__pregel_pull, router`   | 排查时要能回答"这个值是谁写的"；没有它只能看到字段变了，不知道是哪个节点改的           |
| `channel`                                       | 这笔写入要落到哪个字段                            | 要知道目的字段才能按对应 reducer 合并；也容纳 `branch:to:*` 这类路由信号               |
| `type`                                          | 序列化格式；`null` 表示无数据                     | 区分"有值的写入"和"纯信号写入"——`branch:to:router` 是 `type=null`、`blob=0` 字节       |
| `blob`                                          | 写入的值（`type=null` 时为空）                    | 值的载体，格式与 blob 表一致                                                           |

最值得看的是 `task_path` 和 `channel` 两列：

```
task_path='~__pregel_pull, __start__'  channel=branch:to:router        type=null  blob=0
task_path='~__pregel_pull, router'     channel=active_workflow         type=msgpack blob=9
```

第一行：「入口处决定下一步由 router 处理」，第二行：「router 节点产出了 active_workflow 的值」。

**为什么要多这一层，而不是直接改 State**：

| 问题                                           | writes 怎么解决                                          |
| :--------------------------------------------- | :------------------------------------------------------- |
| 一个 super-step 里多个节点并行写同一个 channel | 靠 `task_id` 分开记录，应用时按 idx 排序合并，不互相覆盖 |
| 节点跑到一半进程崩了                           | 写入已经落盘，重启后能重放出同样的 State，不用重跑节点   |
| 想知道「这个值是谁写的」                       | `task_path` 记录了写入来源节点                           |

这也解释了 `checkpoint_writes` 的 303 行为什么比 `checkpoints` 的 208 行还多——**一次保存往往包含多笔写入**。

#### 一个节点写几个 channel

规则很简单：**节点的 return dict 里有几个 key，就产生几笔写入**（`goto` 额外算一笔 `branch:to:*`）。

![多channel分布](./Checkpointer-11多channel分布.svg)

`router` 是最典型的 3 笔：

```python
return Command(
    update={
        "previous_workflow": previous_workflow,   # 第 1 笔
        "active_workflow": result.intent,          # 第 2 笔
    },
    goto=result.intent,                            # 第 3 笔 → branch:to:*
)
```

同一个 `task_id`、不同 `idx`，在 `checkpoint_writes` 里就是三行。**寒暄分支只有 update 没有 goto，所以是 2 笔**——这也是「看有没有 `branch:to:*` 判断跳没跳转」的由来。最极端的一次是 resume：`__resume__` + `__interrupt__` + `messages` + `branch:to:model`，4 笔。

### 三张表怎么协作

```
checkpoints          一行快照头（轻，可索引）
    ↓ 按 (thread_id, ns, channel, version) 找到值
checkpoint_blobs     本步各 channel 的值（重，增量）
    ↑ 下一个 super-step 从这里读出来应用
checkpoint_writes    节点刚产出、还没合并进 State 的写入
```

**blobs 和 writes 的区别**（最容易混）：

|          | blobs                                | writes                           |
| :------- | :----------------------------------- | :------------------------------- |
| 存什么   | **已经被 State 接纳**的 channel 值   | 节点刚产出的**待应用**写入       |
| 主键     | channel + version                    | task_id + idx                    |
| 生命周期 | 长期（历史版本都保留）               | 短，下个 super-step 应用后可清理 |
| 谁写     | 框架在 `aput` 里从 writes 提取后写入 | 框架在节点 return 后写入         |

### 三个索引

```sql
checkpoints_thread_id_idx        ON checkpoints(thread_id)
checkpoint_blobs_thread_id_idx   ON checkpoint_blobs(thread_id)
checkpoint_writes_thread_id_idx  ON checkpoint_writes(thread_id)
```

**为什么每张表都只建 `thread_id` 索引**：所有查询都先按会话过滤（列历史、读状态、删会话）。复合主键虽然也以 `thread_id` 开头，但只按第一列查时效率不如单列索引直接；删会话 `delete from ... where thread_id = ANY(...)` 能直接命中。

## 四、保存时机

### 先分清：触发动作与两个原语

保存不是「一轮对话结束存一次」，而是由框架在图执行过程中自动触发。但「触发源」与「写入方式」是两层，不能并列。

**super-step 是什么**：图执行的最小调度单位——一组可以并行跑完的节点。router 跑完是一次，子图里 model 跑完是一次，工具跑完是一次；父子图各跑各的、各存各的。

**第一层：触发动作**

| 触发                             | 产生什么                                 | 时机        |
| :------------------------------- | :--------------------------------------- | :---------- |
| 节点 `return` / `Command.update` | 该 task 的 `writes`                      | task 完成时 |
| `Send`                           | `__pregel_tasks` 的写入，再派生出新 task | 同上        |
| `interrupt()`                    | `__interrupt__` 特殊 channel 的写入      | 挂起时      |
| `Command(resume=...)`            | `__resume__` 特殊 channel 的写入         | 恢复时      |
| `aupdate_state`                  | 一组 update，不经过 task                 | API 调用时  |

**第二层：两个原语**

| 原语          | 写什么                                       | 调用点                                                         |
| :------------ | :------------------------------------------- | :------------------------------------------------------------- |
| `aput_writes` | `checkpoint_writes`：过程写入                | 每个 task 完成后由 `put_writes` 提交（`durability != "exit"`） |
| `aput`        | `checkpoints` + `checkpoint_blobs`：状态快照 | `_put_checkpoint`，super-step 边界                             |

![触发源与两个原语](./Checkpointer-12触发源与原语.svg)
图 1　常规路径先写过程再写快照；aupdate_state 跳过 task 直接提交

关键时间差：`aput_writes` 在 **task 完成时**就落盘了，`aput` 要到 **super-step 边界**才发生。这个先后顺序正是「部分失败可恢复」的基础——节点崩了，已成功节点的写入还在。

### aput_writes：只动 checkpoint_writes

![aput_writes 写了什么](./Checkpointer-13aput_writes写什么.svg)
图 2　一个 task 的多笔写入，按 task_id 与 idx 分开落盘

节点 `return` 一个 dict，框架把它拆成 `(channel, value)` 序列。`router` 这种返回 `Command(update={...}, goto=...)` 的节点产生 3 笔：两个业务字段加一条 `branch:to:*` 路由信号。

为什么不直接改 State：一个 super-step 里多个 task 并行写同一个 channel，直接写会互相覆盖；先按 `task_id` + `idx` 记账，等边界再按 reducer 合并，才能既并行又确定。进程中途崩了，已落盘的写入还在，恢复时重放即可，不必重跑已成功的节点。

特殊 channel（`__interrupt__` / `__resume__` / `__error__` / `__scheduled__`）走 `WRITES_IDX_MAP`，同一 task 内按 last write wins 去重——`interrupt` 的「排他」就是这条规则。

### aput：动 checkpoints 与 checkpoint_blobs

![aput 写了什么](./Checkpointer-14aput写什么.svg)
图 3　快照头与变化 channel 的值，两张表各司其职

`aput` 写两处：主表一行快照头，blobs N 行。N 等于本步版本变大的 channel 数，不是全部字段数。

主表只放索引与元信息，所以列 100 个快照的历史不必把 messages 读进内存；值按 channel 分片，只写变了的那个，避免整份 State 重写。追加而不是原地更新，则保住了不可变历史——时间旅行与审计都依赖这一点。

### `metadata.source` 有四种值

用它就能判断这次保存的性质：

| source   | 含义                 | 对应动作                                |
| :------- | :------------------- | :-------------------------------------- |
| `input`  | 外部输入进入图       | 用户发消息、子图被父图启动、resume 恢复 |
| `loop`   | 节点执行完的自然循环 | 节点 return 后进入下一个 super-step     |
| `update` | 显式改状态           | `aupdate_state` 提交后立即保存          |
| `fork`   | 从历史快照分叉       | 指定 `checkpoint_id` 重跑               |

类型定义在 `langgraph/checkpoint/base/__init__.py`：`Literal["input", "loop", "update", "fork"]`。前两种是运行时自动产生的常规路径，后两种来自显式操作。

### 三张表的行数关系

一次保存里三张表的行数不是 1:1:1：

| 表                  | 写几行 | 关键字段                                                                                             | 实测样本                                            |
| :------------------ | :----- | :--------------------------------------------------------------------------------------------------- | :-------------------------------------------------- |
| `checkpoints`       | 1 行   | `thread_id` / `checkpoint_ns` / `checkpoint_id` / `parent_checkpoint_id` / `metadata` / `checkpoint` | ns=`''`、`{"step":1,"source":"loop"}`               |
| `checkpoint_blobs`  | N 行   | `channel` / `version` / `type` / `blob`                                                              | `messages` 的 version 尾号 `...7332`，blob 487 字节 |
| `checkpoint_writes` | M 行   | `task_id` / `task_path` / `idx` / `channel` / `type` / `blob`                                        | `task_path='~__pregel_pull, router'`，blob 9 字节   |

N 是本步变化的 channel 数，M 是本步各 task 产出的写入笔数。M 通常大于 N——一个节点写三个字段就是三行 writes，要到边界才合并成一个 channel 版本。

### 一个真实会话：7 轮 = 44 个快照

![七轮总览](./Checkpointer-06七轮总览.svg)

| 轮次    | 快照数 | 为什么是这个数                       |
| :------ | :----- | :----------------------------------- |
| 第 1 轮 | 6      | 首轮，路由进子图，子图调 1 轮工具    |
| 第 2 轮 | 8      | 子图两段（模型查了两次）             |
| 第 3 轮 | 8      | 同上                                 |
| 第 4 轮 | 8      | 同上                                 |
| 第 5 轮 | 6      | 含 `__interrupt__`：工具挂起等人确认 |
| 第 6 轮 | 4      | 意图不明 → fallback，没进子图        |
| 第 7 轮 | 4      | 只路由不调工具                       |

**所以「一轮对话存几次」没有固定答案**：4~8 个都可能，取决于两件事——路有没有进子图、子图里 ReAct 循环了几轮。这组数字可以直接用 `select count(*) from checkpoints where thread_id=...` 核到。

## 五、和其他机制的关系

| 机制          | 和 Checkpointer 的关系                                                   |
| :------------ | :----------------------------------------------------------------------- |
| **会话记忆**  | 就是 Checkpointer 的另一个叫法；thread_id 是会话主键                     |
| **历史回放**  | `get_history` 用 `aget_state` 读快照，拆出 messages 和 additional_info   |
| **HITL 中断** | 断点存在快照里（`__interrupt__` channel），`Command(resume=)` 从断点继续 |
| **引用溯源**  | 实时走 custom 流推前端；`aupdate_state` 写进 State 供回放                |
| **子图**      | 靠 `checkpoint_ns` 区分父子图的快照                                      |

## 相关

- 字段合并：[state-字段与更新路径](./state-字段与更新路径.md)
- 断点语义：[interrupt-重放语义](./interrupt-重放语义.md)
- 源码：`app/infra/checkpointer.py`（连接池与初始化）、`langgraph/checkpoint/postgres/base.py`（建表 SQL）、`langgraph/pregel/main.py`（aput 调用点）
- 实测数据取自 2026-11-25 的项目数据库（checkpoints 208 / blobs 250 / writes 303）
