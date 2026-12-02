# Checkpointer 是什么：从表结构到保存时机

> 类型：机制教程
> 日期：2026-11-25
> 一句话：Checkpointer 是 LangGraph 自带的持久层——它把「图执行到哪一步、State 长什么样」拍成快照存进 PG，让会话能跨请求续接、能断点恢复、能历史回放。
> 项目: hm-insurance
> 实例: `AsyncPostgresSaver`（langgraph-checkpoint-postgres 3.2.0）

## 一、先定位：它到底是什么

很多人的第一反应是「Checkpointer 是 LangGraph 版的 ORM」——**不对**。ORM 管的是你的业务数据（用户、订单、会话标题）；Checkpointer 管的是**图的执行现场**。

![定位](./Checkpointer-01定位.svg)

图 1　Checkpointer 是框架内置层，业务代码大多通过 Agent 间接访问

三个要点：

1. **它是框架的一部分**，不是你写的。`agent.astream_events(...)` 执行时，Pregel 引擎自己在 super-step 边界调用 `aput` 保存——你的业务代码一行都没写，数据已经在库里了。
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

3. **它必须作为应用级单例**。`init_checkpointer()` 里调了 `setup()`（幂等建表），返回的 saver 要传给 `create_agent`，同一个 thread_id 才能续接同一份状态。

## 二、暴露了哪些接口

接口分两层——**平时你用的是上层，底层那些是框架在调**：

![接口](./Checkpointer-04接口.svg)

图 2　上层通过 Agent 暴露，底层是 Saver 自己的方法

### 上层：通过 `CompiledStateGraph` 暴露

```python
snapshot = await agent.aget_state(config)              # 读最新快照
await agent.aupdate_state(config, {"additional_info": ...})  # 手动改 State 并保存
config = {"configurable": {"thread_id": str(thread_id)}}
```

项目里：

- `chat_thread/service.py` 的 `get_history` 用 `aget_state` 读对话历史和引用
- `chat/service.py` 用 `aupdate_state` 补写 `additional_info`
- 删除会话时直接拿 `agent.checkpointer.adelete_thread(...)`——这里穿透到了底层

### 底层：`AsyncPostgresSaver` 的方法

源码里完整清单（`a*` 是异步版，同步版去掉 `a`）：

| 类别     | 方法                                         | 用途                                                  |
| :------- | :------------------------------------------- | :---------------------------------------------------- |
| **建表** | `setup()`                                    | 执行 10 个 migration，幂等                            |
| **写**   | `aput(config, checkpoint, metadata, ...)`    | 写一个快照到 `checkpoints`                            |
| **写**   | `aput_writes(config, writes, task_id)`       | 写节点产生的待应用写入到 `checkpoint_writes`          |
| **读**   | `aget(config)`                               | 读一个 checkpoint（不含元数据）                       |
| **读**   | `aget_tuple(config)`                         | 读完整 `CheckpointTuple`（含 pending_writes、parent） |
| **读**   | `alist(config, filter=...)`                  | 列出某 thread 的所有 checkpoint                       |
| **读**   | `aget_delta_channel_history(...)`            | 读某个 channel 的历史变化                             |
| **删**   | `adelete_thread(thread_id)`                  | 删掉一个 thread 的全部快照和写入                      |
| **删**   | `adelete_for_runs(run_ids)`                  | 按 run id 删                                          |
| **管**   | `acopy_thread(src, dst)`                     | 复制会话状态                                          |
| **管**   | `aprune(thread_ids, strategy="keep_latest")` | 裁剪历史快照                                          |
| **辅助** | `get_next_version(...)`                      | 算下一个 channel 版本号                               |

**常用的就 5 个**：`setup`、`aput`、`aput_writes`、`aget_tuple`、`alist`、`adelete_thread`。其余是高级场景。

## 三、它管的表：4 张，逐字段拆开

每个刚接触的人都会说「三张表」——漏了 `checkpoint_migrations`。`setup()` 实际执行 **10 个 migration**，建出 4 张表 + 3 个索引。

![四张表](./Checkpointer-02四张表.svg)

图 3　四张表的字段与实测数据量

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

下面逐张拆。

### 表 1：`checkpoint_migrations`

**干什么**：记录迁移脚本已经执行到第几个版本。一行代表执行过一次迁移。

**为什么需要它**：框架升级会改表结构（比如给 `checkpoint_writes` 加 `task_path` 字段）。应用每次启动都会调 `setup()`，如果不知道"已经加到哪一版"，就会重复建表或重复加字段——前者报错，后者失败。

**解决什么问题**：让 `setup()` 变成幂等的。启动一百次和启动一次结果一样；升级时只跑「版本号大于当前 v」的那几条 SQL。

```sql
v INTEGER PRIMARY KEY
```

| 字段 | 是什么               | 为什么                                                                                                                            |
| :--- | :------------------- | :-------------------------------------------------------------------------------------------------------------------------------- |
| `v`  | 已执行到的迁移版本号 | 需要有一个"进度标记"来决定跳过哪些脚本。版本号直接取 SQL 在 `MIGRATIONS` 列表里的下标，新增迁移只需往列表尾追加，不用维护额外状态 |

10 行 = 当前版本 10。

### 表 2：`checkpoints`（主表）

**干什么**：每个 super-step 结束时的**快照头**。一行代表图在某一刻的完整状态索引。

**为什么需要它**：恢复会话时要知道「上一次执行到哪一步、State 的哪个版本、父快照是谁」。这些信息必须能**不解序列化就查出来**——否则列一次历史要把几十个快照的 messages 全读进内存。

**解决什么问题**：三个能力全靠它——按快照 id 精确定位（resume 用）、沿 `parent_checkpoint_id` 回溯（时间旅行）、按 `metadata.step` 排序（列历史）。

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

| 字段                   | 是什么                                         | 为什么                                                                                                                                                                          |
| :--------------------- | :--------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `thread_id`            | 会话 ID，前端传的 UUID 字符串                  | 所有操作都以会话为单位（列历史、读状态、删会话），必须能按会话过滤；用 `TEXT` 是因为框架不限定业务侧主键类型，UUID / 自增 ID / 自定义命名都能装                                 |
| `checkpoint_ns`        | 命名空间。父图为空串，子图为路径               | 父子图各自有 State，同一 thread 下会同时产生两套快照，没有这一列就无法区分哪条属于谁；默认空串而非 `NULL`，是因为它参与主键，而主键里的 `NULL` 不参与唯一性判断，会导致重复插入 |
| `checkpoint_id`        | 本快照的 ID（UUIDv7）                          | 每个快照要被独立寻址——`Command(resume=)` 要精确指定从哪个快照继续，写完要能回查；用 UUIDv7 是因为它前 48 位是时间戳，字符串排序即时间序，查"最近 N 个"不用额外字段              |
| `parent_checkpoint_id` | 上一个快照的 ID，首个快照为 `NULL`             | 快照之间需要"谁接在谁后面"的关系才能做两件事：**时间旅行**沿链回溯、**分叉检测**（同一 parent 有多个 child 说明发生过 resume 或重跑）。注意它**不参与"恢复时选哪个快照"**       |
| `type`                 | 快照序列化格式标记                             | 给未来留的扩展位：同一张表可能要容纳不同序列化方式（json / msgpack）。当前实现把值放 blob 表，这一列实测都是 `NULL`                                                             |
| `checkpoint`           | JSONB：快照元信息                              | 快照必须携带"哪些 channel 在这一步变成了什么版本"，否则恢复时不知道该信任哪份值。用 JSONB 而不是拆成列，是因为这些元信息随框架版本演进，拆列就得改表结构                        |
| `metadata`             | JSONB：执行上下文 `{"step":1,"source":"loop"}` | 列历史、按步排序、按 source 过滤是高频操作，单独一列可以只读它；如果塞进 `checkpoint` 里，每次排序都要解析整个快照体                                                            |

**恢复时到底选哪个快照**——这是最容易误解的一点。看 `aget_tuple` 的源码：

```python
if checkpoint_id:                      # config 里带了 id
    where = "WHERE thread_id=%s AND checkpoint_ns=%s AND checkpoint_id=%s"
else:                                  # 没带 id
    where = "... ORDER BY checkpoint_id DESC LIMIT 1"   # 取最新
```

![恢复选取](./Checkpointer-08恢复选取.svg)

图 4　恢复时只看 config 里的 checkpoint_id，不看 parent 链

| 场景                          | 取哪个快照                         | 用途                     |
| :---------------------------- | :--------------------------------- | :----------------------- |
| config 指定了 `checkpoint_id` | **精确取那一个**                   | 时间旅行、指定某一步回溯 |
| 没指定                        | `checkpoint_id` 最大的，即**最新** | 正常续聊                 |

**不是「取上一个」**。原因很实际：发生过 resume 后，同一个 `parent` 会有两个 child（一条是中断前的分支，一条是恢复后的分支）。此时"上一个"没有定义，只能靠"最新"或"显式指定 id"来确定。这也是为什么「恢复」和「回溯」是两个动作——恢复默认最新，回溯必须指定。

`checkpoint` 里那 7 个键：

| 键                 | 是什么                      | 为什么                                                                            |
| :----------------- | :-------------------------- | :-------------------------------------------------------------------------------- |
| `v`                | 快照结构版本（实测 4）      | 框架改过结构，旧快照要能被识别并兼容解析                                          |
| `id`               | 与 `checkpoint_id` 相同     | 冗余一份，读取后可与行字段互校，防止错位                                          |
| `ts`               | 生成时间                    | 排查"这一步为什么慢"需要时间戳，而 `metadata` 只有 step 没有耗时                  |
| `versions_seen`    | 各节点已见过的 channel 版本 | 判断节点要不要重跑：版本没变就跳过，这是断点恢复不做无用功的依据                  |
| `channel_values`   | 本步更新过的 channel 的值   | 小值（`active_workflow` 这种几十字节）直接内联，避免再查 blob 表                  |
| `channel_versions` | 每个 channel 当前版本       | 恢复时要知道"读哪个 version 的 blob"，全靠这张映射                                |
| `updated_channels` | 本步更新了哪些 channel      | 排查最快的一眼：有 `branch:to:*` 说明发生了跳转，只剩 `messages` 说明只是对话推进 |

### 表 3：`checkpoint_blobs`

**干什么**：按 `channel + version` 存 State 里各字段的**实际值**（序列化后的二进制）。

**为什么需要它**：`messages` 会从几百字节长到几十 KB，而且每一步都在变。如果把这些值塞进 `checkpoints` 的 JSONB，主表会迅速膨胀——列 100 个快照的历史要把所有 messages 一起读出来，内存和时间都撑不住。

**解决什么问题**：把"轻的索引"和"重的内容"分开。主表保持一行几百字节，内容按需才取；同一个 channel 的多个版本可以并存，天然支持增量与回溯。

```sql
thread_id, checkpoint_ns, channel, version → PRIMARY KEY
type TEXT NOT NULL,
blob BYTEA
```

| 字段                          | 是什么                                                                      | 为什么                                                                                                            |
| :---------------------------- | :-------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------- |
| `thread_id` / `checkpoint_ns` | 归属会话与命名空间                                                          | 和主表对齐，删会话时能按 `thread_id` 批量清理，不用回主表反查                                                     |
| `channel`                     | 这个值属于哪个 State 字段（`messages` / `active_workflow` / `__start__` …） | State 是多字段结构，按字段分片存才能做到"只写变了的那个"，否则每次都要整份重写                                    |
| `version`                     | 该 channel 这个值的版本号（形如 `...0003.0.7332...`，由步数与随机数组成）   | 主键里放 version 而不是 `checkpoint_id`，是为了让**多个快照共享同一个版本**——值没变就不重复存，这是增量存储的落点 |
| `type`                        | 序列化格式，实测 `msgpack`                                                  | 读取方要知道怎么反序列化；msgpack 比 JSON 紧凑，且能直接还原 `AIMessage` 这类对象                                 |
| `blob`                        | 序列化后的二进制值                                                          | 用 `BYTEA` 不用 `JSONB`：二进制更省空间（`messages` 单条最大到 12KB），且不需要数据库理解内容                     |

### 什么时候增量写、什么时候全量写

这个问题的答案要分两层，混在一起就容易想错。

![增量与全量](./Checkpointer-09增量与全量.svg)

图 5　三道判断决定写不写；写的时候是该 channel 的完整值

**第一层：跨 channel 是增量的。** 只写版本号变大了的 channel。`new_versions` 的算法就是「当前版本 > 之前版本」的子集：

```python
new_versions = {k: v for k, v in current_versions.items()
                if v > previous_versions.get(k, null_version)}
```

所以某一步只有 `messages` 变了，就只写 `messages`，`active_workflow` 一条不写。

**第二层：单个 channel 内部是全量的。** 一旦决定要写，写的是这个 channel 此刻的**完整值**，不是 diff。

实测证据——同一会话 `messages` 各版本的 blob 大小：

```
180 B → 487 B → 1535 B → 9485 B → 11742 B → 13020 B
```

大小随对话推进而增长，说明每一版都是完整的消息列表。如果存的是增量，所有版本应该都只有几百字节。

**还有第三种情况：根本不进 blob。** 原始类型（`str` / `int` / `float` / `bool` / `None`）直接内联在 `checkpoints.checkpoint` 的 `channel_values` 里，blob 表一条都没有：

```python
for k, v in checkpoint["channel_values"].items():
    if v is None or isinstance(v, (str, int, float, bool)):
        pass                    # 原始类型：留在主表 JSONB 里
    else:
        blob_values[k] = ...    # 复杂对象：摘出来写 blob
```

实测某会话的 blobs 只有 3 个 channel，`active_workflow` 不在其中：

```
channel=messages           count=150    ← 列表，走 blob
channel=__start__          count=51     ← 结构体，走 blob
channel=__pregel_tasks     count=48     ← 列表，走 blob
channel=additional_info    count=1      ← dict，走 blob
```

注意 `active_workflow` / `previous_workflow` 不在这里——它们是字符串，全部内联在主表。

而主表的 `channel_values` 里能看到内联值：`{"active_workflow": "chitchat", "previous_workflow": ""}`。

**所以完整回答是**：

| 维度                               | 行为                             |
| :--------------------------------- | :------------------------------- |
| 哪些 channel 要写                  | 增量：只写版本变了的             |
| 每个 channel 写什么                | 全量：完整当前值                 |
| 原始类型                           | 不写 blob，内联主表              |
| 同一 (channel, version) 重复写     | `ON CONFLICT DO NOTHING`，不覆盖 |
| DeltaChannel（框架支持，项目未用） | 存增量快照 `_DeltaSnapshot`      |

**读的时候怎么拼回来**：先查 `checkpoints` 一行拿 `channel_versions`（每个 channel 该读哪个版本），`channel_values` 里有内联的直接用，缺的按 `(thread_id, ns, channel, version)` 去 blobs 取，最后 msgpack 反序列化。所以一次读取 = 1 次主表查询 + N 次 blob 查询（N = 需要回填的复杂 channel 数）。

**为什么不把值直接塞进主表**：

- 主表会膨胀到不可查——列历史必须扫全表
- 拆开后主表一行几百字节，内容按需才取
- 同一 channel 的多个版本并存，支持增量与回溯

### 表 4：`checkpoint_writes`

**干什么**：记录节点**刚产出、还没合并进 State** 的写入。一行代表"某次节点执行产生的一笔待应用变更"。

**为什么需要它**：一个 super-step 里可能有多个节点并行执行，都往同一个 channel 写。如果直接改 State，谁先谁后无法控制，后写的会覆盖先写的。而且节点执行中途崩了，已经算出来的结果就丢了。

**解决什么问题**：先把结果**记账**，等这一步所有节点都跑完，再统一按顺序应用。这样并行不冲突、崩溃可重放、每条写入都能追到来源。

```sql
thread_id, checkpoint_ns, checkpoint_id, task_id, idx → PRIMARY KEY
task_path TEXT NOT NULL DEFAULT '',
channel TEXT NOT NULL,
type TEXT,
blob BYTEA NOT NULL
```

| 字段                                            | 是什么                                            | 为什么                                                                                                                  |
| :---------------------------------------------- | :------------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------- |
| `thread_id` / `checkpoint_ns` / `checkpoint_id` | 归属哪个会话、哪个命名空间、将要应用到哪个快照    | 写入必须挂在"它要应用的目标快照"上，恢复时才知道这批写入属于哪一步                                                      |
| `task_id`                                       | 产生这笔写入的任务 ID（一次节点执行 = 一个 task） | 同一 super-step 里多个节点并行执行，各自产出写入，没有 task_id 就无法区分「这笔是谁写的」，应用时会互相覆盖             |
| `idx`                                           | 同一 task 内多笔写入的顺序号                      | 一个节点可能同时写多个字段（`active_workflow` + `previous_workflow` + `branch:to:*`），需要顺序号保证应用时按产出顺序来 |
| `task_path`                                     | 任务的执行路径，实测形如 `~__pregel_pull, router` | 排查时要能回答"这个值是谁写的"；没有它，只能看到字段变了，不知道是哪个节点改的                                          |
| `channel`                                       | 这笔写入要落到哪个字段                            | 要知道目的字段才能按对应的 reducer 合并；也容纳 `branch:to:*` 这类路由信号                                              |
| `type`                                          | 序列化格式；`null` 表示无数据                     | 用来区分"有值的写入"和"纯信号写入"——`branch:to:router` 是 `type=null`、`blob=0` 字节，它只表示"下一步走这"，没有实际值  |
| `blob`                                          | 写入的值（`type=null` 时为空）                    | 值的载体，格式与 blob 表一致                                                                                            |

最值得看的是 `task_path` 和 `channel` 两列：

```
task_path='~__pregel_pull, __start__'  channel=branch:to:router        type=null  blob=0
task_path='~__pregel_pull, router'     channel=active_workflow         type=msgpack blob=9
```

第一行：「入口处决定下一步由 router 处理」，第二行：「router 节点产出了 active_workflow 的值」。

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
checkpoints_thread_id_idx       ON checkpoints(thread_id)
checkpoint_blobs_thread_id_idx   ON checkpoint_blobs(thread_id)
checkpoint_writes_thread_id_idx  ON checkpoint_writes(thread_id)
```

**为什么每个表都只建 `thread_id` 索引**：所有查询都先按会话过滤（列历史、读状态、删会话），而主键虽然也以 `thread_id` 开头，但复合主键的索引在"只按第一列查"时效率不如单列索引直观。删会话时 `delete from ... where thread_id = ANY(...)` 直接命中。

## 四、保存时机与内容

### 先说清楚：什么触发了保存

保存不是「一轮对话结束存一次」，而是**由框架在图执行过程中自动触发**。三种触发源：

| 触发源          | 谁调             | 什么时候                 | 写哪张表                           |
| :-------------- | :--------------- | :----------------------- | :--------------------------------- |
| `aput`          | 框架自动         | **每个 super-step 结束** | `checkpoints` + `checkpoint_blobs` |
| `aput_writes`   | 框架自动         | 节点产出待应用写入后     | `checkpoint_writes`                |
| `aupdate_state` | **业务代码手动** | 流结束后补写引用         | 触发一次 `aput`                    |

![保存时机](./Checkpointer-03保存时机.svg)

图 6　super-step 边界自动拍快照，另有两个补充写入点

**super-step 是什么**：图执行的最小调度单位——一组可以并行跑完的节点。所以：

- router 节点跑完 → 一个 super-step → 存一次
- 子图里 model 节点跑完 → 一次
- 工具节点跑完 → 一次
- 父图和子图各跑各的 super-step，各存各的

源码里的调用点（`langgraph/pregel/main.py`）：

```python
checkpoint = create_checkpoint(checkpoint, channels, step + 1, ...)
next_config = await checkpointer.aput(
    checkpoint_config, checkpoint, checkpoint_metadata,
    get_new_channel_versions(...),
)
for task_id, task in zip(run_task_ids, run_tasks):
    if push_writes := [w for w in task.writes if w[0] == PUSH]:
        await checkpointer.aput_writes(next_config, push_writes, task_id)
```

**`metadata.source` 只有两种值**，用它就能判断这次保存的性质：

| source  | 含义                 | 对应动作                                |
| :------ | :------------------- | :-------------------------------------- |
| `input` | 外部输入进入图       | 用户发消息、子图被父图启动、resume 恢复 |
| `loop`  | 节点执行完的自然循环 | 节点 return 后进入下一个 super-step     |

所以看一条快照的 `source`，就知道它是「被喂进来的」还是「自己跑出来的」。

### channel 是什么

前面反复出现「channel」这个词，这里说清。

**channel 是 LangGraph 对「State 的一个字段 + 它的更新规则」的称呼。** 它不只是值，是一套完整的槽位：

```
channel = 名字 + 当前值 + 版本号 + 合并函数（reducer）
```

你定义的 `InsuranceAgentState` 里每个字段就是一个 channel：

| 你的字段            | 对应 channel        | reducer                                |
| :------------------ | :------------------ | :------------------------------------- |
| `messages`          | `messages`          | `add_messages`（追加，不覆盖）         |
| `active_workflow`   | `active_workflow`   | 默认（覆盖）                           |
| `previous_workflow` | `previous_workflow` | 默认（覆盖）                           |
| `additional_info`   | `additional_info`   | `merge_additional_info`（按 key 合并） |

**除了你的字段，框架还会塞进一批内部 channel**，这就是为什么 `checkpoint_blobs` 里会出现你没定义过的名字：

| 内部 channel       | 干什么                                                                                                                            |
| :----------------- | :-------------------------------------------------------------------------------------------------------------------------------- |
| `__start__`        | 图的入口触发信号。用户输入时写一次，子图启动时也写一次                                                                            |
| `__pregel_tasks`   | 待执行任务队列。模型返回 `tool_calls` 时，工具调用被排到这里，下个 super-step 取出来执行                                          |
| `branch:to:<node>` | 路由信号。「下一步该执行哪个节点」写在这里。`branch:to:router` 表示由 router 决定，`branch:to:recommendation_plan` 表示直接跳子图 |
| `__interrupt__`    | 中断标记。`interrupt()` 被调用时写入                                                                                              |
| `__resume__`       | 恢复标记。`Command(resume=...)` 续跑时写入                                                                                        |

**关键点**：channel 的**版本号**（`version`）决定「这个值要不要重算」。节点执行前会比对 `versions_seen`（我见过哪些版本）和当前版本——见过了就跳过，没变就不重跑。这也是为什么 `checkpoints` 里要存 `channel_versions`。

`branch:to:*` 这类 channel 有个特殊之处：它的值没有实际数据，只是「有值 / 没值」两种状态。所以 `checkpoint_writes` 里它是 `type=null`、`blob=0` 字节。

### 「待应用写入」是什么

这是 `checkpoint_writes` 表存在的理由。

**节点的 return 值不是立刻改 State 的。** 看这条链路：

```python
# 1. 节点返回一个 dict，比如 router_node
return Command(
    update={"active_workflow": "recommendation_plan", "previous_workflow": "chitchat"},
    goto="recommendation_plan",
)

# 2. 框架不立刻改 State，而是把 update 里的每一项拆成一条「写入」
#    存进 checkpoint_writes：
#      task_id=<本次 router 执行的 task id>
#      task_path='~__pregel_pull, router'
#      idx=1  channel=previous_workflow  type=msgpack  blob=<chitchat 序列化>
#      idx=2  channel=active_workflow    type=msgpack  blob=<recommendation_plan>

# 3. 下一个 super-step 开始，框架读这些写入
#    按 channel 的 reducer 合并进 State，并更新 channel 的 version
```

所以「待应用」= **已经产出、还没合并进 State**。

**为什么要多这一层，而不是直接改 State**：

| 问题                                                     | writes 怎么解决                                          |
| :------------------------------------------------------- | :------------------------------------------------------- |
| 一个 super-step 里有多个节点并行执行，都写同一个 channel | 靠 `task_id` 分开记录，应用时按 idx 排序合并，不互相覆盖 |
| 节点跑到一半进程崩了                                     | 写入已经落盘，重启后能重放出同样的 State，不用重跑节点   |
| 想知道「这个值是谁写的」                                 | `task_path` 记录了写入来源节点                           |

这也解释了 `checkpoint_writes` 的 303 行为什么比 `checkpoints` 的 208 行还多——**一次保存往往包含多笔写入**（一个节点可能同时写 3 个 channel）。

### 收齐之后怎么合并：reducer 在哪一步生效

「待应用」的写入不会自己变成 State，要等一个明确的合并动作。完整链路是：

![写入合并链路](./Checkpointer-10写入合并链路.svg)

图 7　多个任务的写入先按路径排序，再按 channel 分组，最后交 reducer 合并

源码在 `langgraph/pregel/_algo.py` 的 `apply_writes`：

```python
# ① 按 task path 排序，保证应用顺序确定——不随并发完成的先后而漂移
tasks = sorted(tasks, key=lambda t: writes_sort_key(task_path_str(t.path)))

# ② 按 channel 分组，同一 channel 的多个值收进一个 list
pending_writes_by_channel[chan].append(val)

# ③ 交给 channel 的 update()，reducer 在这一步执行
if channels[chan].update(vals):
    checkpoint["channel_versions"][chan] = next_version
```

**reducer 不是作用在 writes 表上，而是作用在「合并」这个动作上。** writes 是原材料，可能多条指向同一个 channel；reducer 决定这些原材料怎么揉成最终值。

三种 reducer 的实际效果：

| channel           | reducer                 | 收到 `[v1, v2]` 的结果        |
| :---------------- | :---------------------- | :---------------------------- |
| `messages`        | `add_messages`          | 两条都追加 → `[...v1, ...v2]` |
| `active_workflow` | 默认（无 reducer）      | 取最后一个 `v2`，丢弃 `v1`    |
| `additional_info` | `merge_additional_info` | 按 key 合并两个 dict          |

**这就是为什么 `messages` 能累积而 `active_workflow` 只能保留最后一个**——不是框架区别对待，是 reducer 不同。

**发生错误时不是「整体不合并」**。`apply_writes` 逐 channel 独立合并：

```python
for chan, val in task.writes:
    if chan in (NO_WRITES, PUSH, RESUME, INTERRUPT, RETURN, ERROR, ERROR_SOURCE_NODE):
        pass                      # 控制信号，跳过
    elif chan in channels:
        pending_writes_by_channel[chan].append(val)
    else:
        logger.warning(f"wrote to unknown channel {chan}, ignoring it")
```

同一 super-step 内任务是并行的：A 节点崩了，B 节点已产出的 writes 照常应用。失败信息写进 `ERROR` channel，图会中断，但那一步已落盘的写入不会丢。**跟数据库事务的「要么全过要么全不过」不一样。**

### 一个节点写几个 channel

规则很简单：**节点的 return dict 里有几个 key，就产生几笔写入**（`goto` 额外算一笔 `branch:to:*`）。

![多channel分布](./Checkpointer-11多channel分布.svg)

图 8　实测各节点平均写入的 channel 数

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

同一个 `task_id`、不同 `idx`，在 `checkpoint_writes` 里就是三行。**寒暄分支只有 update 没有 goto，所以是 2 笔**——这也是上一节说的「看有没有 branch:to:\* 判断跳没跳转」的由来。

最极端的一次是 resume：`__resume__` + `__interrupt__` + `messages` + `branch:to:model`，4 笔。

### 一次保存往三张表写了什么

把上面两个概念串起来，看一次真实保存：

![一次保存字段](./Checkpointer-05一次保存字段.svg)

图 9　一次保存的字段级解剖，值取自真实记录

| 表                  | 写几行 | 关键字段                                                                                             | 这次的真实值                                        |
| :------------------ | :----- | :--------------------------------------------------------------------------------------------------- | :-------------------------------------------------- |
| `checkpoints`       | 1 行   | `thread_id` / `checkpoint_ns` / `checkpoint_id` / `parent_checkpoint_id` / `metadata` / `checkpoint` | ns=`''`、`{"step":1,"source":"loop"}`               |
| `checkpoint_blobs`  | N 行   | `channel` / `version` / `type` / `blob`                                                              | `messages` 的 version 尾号 `...7332`，blob 487 字节 |
| `checkpoint_writes` | M 行   | `task_id` / `task_path` / `idx` / `channel` / `type` / `blob`                                        | `task_path='~__pregel_pull, router'`，blob 9 字节   |

**三句话概括一次保存**：

1. `checkpoints` 插一行——记「第几步、谁触发的、父快照是谁」
2. `checkpoint_blobs` 写 N 行——只写本步**变了**的 channel，每个 channel 一个新 version
3. `checkpoint_writes` 写 M 行——本步各节点产出的待应用写入，按 task 和 idx 分开

### 一个真实会话：7 轮 = 44 个快照

![七轮总览](./Checkpointer-06七轮总览.svg)

图 10　同一会话七轮对话的快照数量，绿=进子图、蓝=纯父图、红=含中断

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

## 五、和项目里其他机制的关系

| 机制          | 和 Checkpointer 的关系                                                          |
| :------------ | :------------------------------------------------------------------------------ |
| **会话记忆**  | 就是 Checkpointer 的另一个叫法；thread_id 是会话主键                            |
| **历史回放**  | `get_history` 用 `aget_state` 读快照，拆出 messages 和 additional_info 返给前端 |
| **HITL 中断** | 断点存在快照里（`__interrupt__` channel），`Command(resume=)` 从断点继续        |
| **引用溯源**  | sources 走 custom 流（实时）+ `aupdate_state` 写 State（回放）                  |
| **子图**      | 靠 `checkpoint_ns` 区分父子图的快照                                             |

详见 [状态与状态管理](./状态与状态管理.md) 和 [中断与恢复机制](./中断与恢复机制.md)。

## 相关

- 源码：`app/infra/checkpointer.py`（连接池与初始化）
- 框架：`langgraph/checkpoint/postgres/base.py`（表结构 SQL）、`langgraph/pregel/main.py`（aput 调用点）
- 实测数据取自本文写作时项目数据库（checkpoints 208 行 / blobs 250 行 / writes 303 行）
