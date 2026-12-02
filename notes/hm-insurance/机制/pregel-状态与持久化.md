---
title: "Pregel 的状态与持久化"
date: 2026-11-29
description: "状态靠 Channel 合并，并发靠同步点隔离，恢复靠两个写入时点，interrupt 与 Send 是绕开 branch 的两条特殊路径。"
categories:
  - "安心保项目"
  - "机制"
tags:
  - "LangGraph"
  - "Python"
  - "Agent"
top: true
---

# Pregel 的状态与持久化

> 类型：机制讲解
> 日期：2026-11-29
> 一句话：状态靠 Channel 合并，并发靠同步点隔离，恢复靠两个写入时点，interrupt 与 Send 是绕开 branch 的两条特殊路径。
> 项目: hm-insurance
> 相关：调度骨架与派发见《pregel-引擎全解》，表结构见《checkpointer-四张表与保存时机》，回滚见《回滚与分支-快照树与状态复用》

## 机制拆解

### 一、Channel 与 reducer：合并语义

![Channel 合并语义](./Pregel-Channel合并语义.svg)
图 1　同一步内同名 channel 的多个写入，按类型决定合并方式

`channel.update(values)` 收到的不是一个值，是**本步该 channel 的所有写入**。每类 channel 自己决定怎么处理这个 list：

| channel 类型              | 收到 `[v1, v2]` 时                                                      | 典型用途                      |
| :------------------------ | :---------------------------------------------------------------------- | :---------------------------- |
| `LastValue`               | `len != 1` 抛 `InvalidUpdateError`（`INVALID_CONCURRENT_GRAPH_UPDATE`） | 无 reducer 的普通字段         |
| `BinaryOperatorAggregate` | 首个当初始值，其余逐个喂给 reducer 折叠                                 | `messages`、`additional_info` |
| `Topic`                   | 累积进列表，可选每步清空                                                | 多值收集                      |
| `DeltaChannel`            | 收增量，靠重放祖先写入重建                                              | 长对话里不断增大的字段        |
| `EphemeralValue`          | 0 个则清空；多个时 `guard=True` 报错、`guard=False` 取最后一个          | `branch:to:*` 分支信号        |
| `NamedBarrierValue`       | 累积已见集合，`seen == names` 才 available                              | 多入边 join                   |
| `UntrackedValue`          | 同 `LastValue`，但不持久化                                              | 缓存、临时计数                |

前四类是业务字段的常用形态：`LastValue` 覆盖、`BinaryOperatorAggregate` 折叠、`Topic` 累积、`DeltaChannel` 增量；后三类偏框架内部——`EphemeralValue` 承载分支信号，`NamedBarrierValue` 等 join，`UntrackedValue` 不落盘。

合并发生在 super-step 末尾的 `apply_writes`：先滤掉 `PUSH` / `RESUME` / `INTERRUPT` 这些控制信号，再按 channel 分组，把同一 channel 的多个值作为 list 交给 `update`；合并成功就版本号 +1、记进 `updated_channels`。本步没人写的 channel 会收到一次空更新（`update(EMPTY_SEQ)`），`EphemeralValue` 就在这一刻被清空，`branch:to:*` 的「只活一步」由此而来。每个节点执行后，它订阅的版本记进 `versions_seen`，下一轮 `_triggers` 拿它比较，避免同一版本重复触发。

「默认覆盖」只发生在跨 super-step：这一步写一次、下一步再写一次，后者覆盖前者。同一步内并行写两次，`LastValue` 不会替调用方选一个，而是报错（`channels/last_value.py:56`，`INVALID_CONCURRENT_GRAPH_UPDATE`）——选哪个都破坏语义。所以并行分支汇合时，共享字段必须加 reducer。需要强制覆盖而不折叠时，用 `Overwrite(value)` 包一层绕过 reducer；同一 channel 一步内收到多个 `Overwrite` 仍然报错。

### 二、checkpoint 怎么省空间

一次会话会攒下几十上百个快照，如果每个都存整份 State，存储很快失控。省空间靠四层手段叠加：

| 手段                  | 做法                                      | 省在哪                     |
| :-------------------- | :---------------------------------------- | :------------------------- |
| 只写变化的 channel    | 版本没变就不落 blob                       | 相邻快照共享同一行         |
| 小值内联              | 字符串、数字、布尔放主表 `channel_values` | 不占 `checkpoint_blobs`    |
| 主表轻量化            | 只放索引与 metadata，值在 blobs           | 列历史不必读大字段         |
| `DeltaChannel` 存哨兵 | 中间快照不存完整值，靠重放祖先写入重建    | 大字段的中间态几乎不占空间 |

前三条是通用规则，第四条只在字段用 `Annotated[T, DeltaChannel(reducer)]` 声明时生效。它的 reducer 签名是 `(state, list[writes]) -> new_state`，必须满足批不变性——先后应用两批写入，与一次性应用合并后的批次，结果相同；只有这样才能在重放时把多批写入合成一次计算。

快照节奏由两个计数器控制：该 channel 每累计 100 次更新（`snapshot_frequency`）写一次完整 `_DeltaSnapshot`，或距上次快照超过 5000 个 super-step（`DELTA_MAX_SUPERSTEPS_SINCE_SNAPSHOT`）强制写一次。前者控制单字段的增量条数，后者给长期不再更新的字段兜底，避免重放链无限拉长。

### 三、super-step 的并发规则

![super-step 并发](./Pregel-super-step并发.svg)
图 2　并行执行、写入隔离、边界合并、下一步可见

一次 super-step 固定三段：准备 task、并行执行、合并写入。并发不是可选项——只要多个节点的 trigger 同时命中，它们就在同一步里一起跑，并发度由命中数决定，不由配置决定。

三条规则保证确定性：

1. **本步内互相看不见**：task A 的写入不会出现在 task B 的输入里，所有写入等 `apply_writes` 合并后，下一步的节点才能读到。
2. **合并顺序固定**：`writes_sort_key(task_path, task_id, idx)` 排序，不按完成先后。对顺序敏感的 reducer（如 `add_messages`）来说，这个顺序必须稳定，否则重放会得到不同的值。
3. **失败逐 channel 独立**：A 崩了，B 已产出的写入照常应用，失败信息写进 `ERROR` channel 后图中断——不是数据库事务那种整体回滚。

这也解释了持久化的两个时点为什么分开：`aput_writes` 在 task 完成时落盘，`aput` 在边界写快照。中间这段窗口，就是「部分失败可恢复」的依据。

并发实现上，同步图用线程池，异步图用 `asyncio.gather`，并发度等于本步 task 数，没有单独的配置项；想限制并发只能收窄 fan-out。Plan 为什么不重新扫全图，见《pregel-引擎全解》第一节的 `trigger_to_nodes`。

### 四、ChannelWrite 与 checkpoint：一条写入的完整链路

![ChannelWrite 与 checkpoint](./Pregel-ChannelWrite与checkpoint.svg)
图 3　返回值经 ChannelWrite 变成 writes，两个时点分别落过程与快照

节点跑完返回 dict 或 Command，这还不是可落盘的东西。中间隔着一环：**`ChannelWrite`**。

`PregelNode.writers` 里挂着 `ChannelWrite`，它把返回值交给 mapper 转成 `(channel, value)` 元组——业务字段按 `output_keys` 过滤，`Command.goto` 转成 `branch:to:*`。这批元组就是 `task.writes`，`aput_writes` 才有东西可写。

`ChannelWrite` 本身不负责任何持久化。它通过 `CONFIG_KEY_SEND` 把写入交给运行时，运行时收进 `checkpoint_pending_writes`，task 完成时由 `put_writes` 调 `aput_writes`。三者是「发送 → 收集 → 持久化」的接力，不是直接调用——`ChannelWrite` 的源码里没有 checkpointer 的引用。

完整链路：

```
Execution → ChannelWrite → task.writes → put_writes → aput_writes
                                                        ↓
                                             边界 apply_writes → aput
```

**两个写入点**的分工：

| 时点             | 调用                         | 写入                               | 目的                             |
| :--------------- | :--------------------------- | :--------------------------------- | :------------------------------- |
| 每个 task 完成时 | `put_writes` → `aput_writes` | `checkpoint_writes`                | 过程留痕：崩溃后可重放，不必重跑 |
| super-step 边界  | `_put_checkpoint` → `aput`   | `checkpoints` + `checkpoint_blobs` | 结果提交：恢复的基准             |

拆成两次的理由不同：**过程要细**，一个 super-step 可能并行多个 task，每个完成就落一次，粒度到 `task_id + idx`；**结果要省**，快照只写版本变大的 channel，一行头加 N 行 blob。

`durability` 三档只改写盘时机，不改最终内容：`sync` 在下一步开始前同步写完；`async` 在下一步执行时异步写；`exit` 只在图退出时写。档位越松，崩溃窗口越大，能恢复的进度越少。

`put_writes` 对全是特殊 channel 的写入按 `last write wins` 去重，`WRITES_IDX_MAP` 里定义：`__error__=-1`、`__scheduled__=-2`、`__interrupt__=-3`、`__resume__=-4`。普通业务 channel 不去重，全部保留交给 reducer——这就是「一个节点写三个字段就是三行 writes」的由来。

**三个崩溃窗口**：

- 崩在 task 执行中：该 task 没有任何写入，重跑；同一步其他已完成的有写入，重放跳过。
- 崩在 writes 之后、aput 之前：成功 task 的写入都在库里，快照停在上一轮。恢复以旧快照为底，重放全部成功写入，**已做的功不丢**。
- 崩在 aput 之后：新快照已提交，直接从这里继续，不需要重放。

窗口期是 ChannelWrite 之后到边界这一段。`durability="sync"` 把窗口压到每个 task 完成，`"exit"` 拉到整个 run 结束，能恢复的进度依次减少。

**恢复四步**：

1. 读快照：config 指定 `checkpoint_id` 就精确取，否则取最新；
2. 载入该快照关联的 `checkpoint_writes`；
3. 已成功的 task 把写入填回内存 task，失败的保持空；
4. 剩余 task 进入下一轮 Plan，失败的重新生成 task。

**一个常见误解**：「一轮对话存一次」不对。一轮可能产生 4 到 8 个快照，取决于有没有进子图、子图里 ReAct 循环了几轮——子图每个节点跑完也是一次 super-step，也存一次，只是 `checkpoint_ns` 不同。

### 五、interrupt 与 Send：两条特殊路径

![interrupt 与 Send](./Pregel-interrupt与Send.svg)
图 4　异常挂起重放，与 TASKS 包分发

两者都绕开 `branch:to`，各自写一个特殊 channel。

**`interrupt` 走「异常 + 重放」**。节点内第一次调用 `interrupt(value)` 抛 `GraphInterrupt`，循环捕获后写 `__interrupt__`，图挂起。恢复时 `Command(resume=...)` 写 `__resume__`，节点**从头重放**——`interrupt()` 靠 `interrupt_counter()` 按节点内调用序号去 `scratchpad.resume[idx]` 取值，取到就返回，不再抛。

所以 `interrupt()` 之前的逻辑会重新执行一遍。这是为什么要在挂起前把关键输入冻结进 State：重放时读快照，而不是重新算。项目的 `pending_enroll` 就是这个用法。

中断的 id 由 `xxh3_128(ns + NS_SEP + answered)` 生成，`answered` 是该 task 已收到的答案个数。多个 `interrupt()` 按调用序号匹配 resume 值：第 0 次取第 0 个，第 1 次取第 1 个。

`resume` 有两种形态：`Command(resume=value)` 是单值，对应单个中断；`Command(resume={interrupt_id: value})` 按 id 指定，用于并行分支同时挂起多个中断的场景。

**`Send` 走「TASKS 包」**。节点返回 `Send("worker", {...})` 时，不写 `branch:to:worker`，而是往 `__pregel_tasks` 追加一个包。Plan 阶段从 TASKS 按 `idx` 取包，用 `packet.node` 和 `packet.arg` 生成 task，`task.path = (PUSH, idx)`，触发条件是 `PUSH_TRIGGER` 而不是 `branch:to`。源码注释写明：这些 task 在 superstep n+1 执行。

一个 Send 包对应一个 task，所以同一节点能拿 N 份不同输入并行跑——这是 `branch:to` 做不到的，它只回答「下一步是谁」，不带输入。

`Send(node, arg)` 的 `arg` 直接作为目标节点的输入，不从 channel 组装。所以同一个节点被多个 Send 拉起时，每份输入互相独立、不会覆盖；节点写回 State 的部分仍按各自的 reducer 合并。

## 追问序列

1. Channel 收到多个写入时怎么合并，为什么并行写同一字段会报错
2. super-step 的并发、写入隔离与合并顺序由什么保证
3. checkpoint 在调度循环的哪个位置，三个崩溃窗口分别丢什么
4. ChannelWrite 在「返回值到落盘」之间承担什么
5. interrupt 和 Send 为什么不走 branch:to
6. 四种核心 channel 各适合什么，checkpoint 怎么省空间

## 未解疑问

- 多个 `interrupt` 在并行分支同时挂起时，`resume` 值如何归属到具体 task，未验证
- `Send` 包的 `idx` 在恢复重放后是否稳定（TASKS 列表重建时顺序是否变化），未验证
- `DeltaChannel` 仍是 beta，源码注释标注 `_DeltaSnapshot` 的 blob 形状与 `get_delta_channel_history` 契约可能变化，长期兼容性未验证

## 相关代码

```
.langgraph/channels/                     last_value 56 / binop 127 / ephemeral_value 55 / named_barrier_value 56
.langgraph/pregel/_algo.py               apply_writes 234 / prepare_next_tasks 392
.langgraph/pregel/_loop.py               put_writes 463 / _checkpointer_put_after_previous 1998 / _reapplies_pending_writes 830
.langgraph/checkpoint/base/__init__.py   writes_sort_key 185 / WRITES_IDX_MAP 824
.langgraph/types.py                      interrupt 913 / Overwrite 1062 / _interrupt_id 583
.langgraph/types.py                  Durability 99 / interrupt 913 / Overwrite 1062 / _interrupt_id 583
```
