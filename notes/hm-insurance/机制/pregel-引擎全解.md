---
title: "LangGraph Pregel 引擎"
date: 2026-11-29
description: "BSP 把执行切成同步点，边被编译成 channel 写入，派发靠 trigger 版本判定。"
categories:
  - "安心保项目"
  - "机制"
tags:
  - "LangGraph"
  - "Python"
  - "Agent"
  - "图论"
top: true
---

# LangGraph 底层引擎 Pregel 全解

> 类型：机制讲解
> 日期：2026-11-29
> 一句话：BSP 把执行切成同步点，边被编译成 channel 写入，派发靠 trigger 版本判定。
> 项目: hm-insurance
> 相关：状态合并与持久化见《pregel-状态与持久化》，父子图数据见《子图数据怎么回到父图》，表结构见《checkpointer-四张表与保存时机》

## 结论

整个引擎是一个 **Plan → Execution → Update** 的循环：挑出可执行 task、并行执行、合并写入，循环到没有 task。后面所有机制都挂在这个循环上。

边在运行时不是控制流跳转，是一条写 `branch:to:<目标>` 的指令。编译期做两件事：`add_node` 为每个节点注册一个 `branch:to:<自己>` 的 `EphemeralValue` 通道，`add_edge` 往起点节点的 writers 里追加一条写目标通道的 `ChannelWriteEntry`。

写这个通道有五条路径：静态边、条件边、`Command(goto=)`、`Command(graph=PARENT)`、显式写字段。另有一条旁路 `Send`，它不写 trigger channel，而是往 `__pregel_tasks` 塞携带独立输入的包。

四层认知：上层抽象与控制流原语都归约到「Channel + PregelNode 上的 Plan/Execution/Update」，持久化层只是围绕边界的副作用。

遇到任何没见过的特性，用三个问题归位：**它在 Plan、Execution、Update 的哪一步生效？它读写哪个 channel？它走 `aput_writes` 还是 `aput`？** 三个问题答完，位置基本就确定了。

## 机制拆解

### 一、BSP 模型：用同步点换确定性

**为什么这么设计**：AI 工作流有三个绕不开的特点——慢、随机、贵。一次 LLM 调用可能几十秒，输出不确定，失败重试的成本很高。如果引擎像普通程序那样一条线跑到底，会同时丢三样东西：中途崩了只能从头再跑；并行分支可能读到别人写了一半的状态；出了问题说不清是哪一步、哪个分支造成的。BSP（Bulk Synchronous Parallel）把执行切成「计算—同步—计算」的段，每段内部并行、段之间用同步点隔开，正好对上这三个痛点。

**三条直接收益**：

| 收益               | 机制                                                    | 对 AI 工作流的意义                       |
| :----------------- | :------------------------------------------------------ | :--------------------------------------- |
| 执行确定、可复现   | 切分点由 trigger 版本决定，调度顺序与路由不依赖完成先后 | 同一输入重跑得到同一路径，排查有稳定地基 |
| 天然带快照         | 每个同步点末尾自动落盘                                  | 随时暂停、回退到某一步，或从快照开新分支 |
| 不存在并发读半成品 | 写入在同步点之后才对其他节点可见                        | 并行分支不会读到「写了一半」的状态       |

它不消灭 LLM 的随机性，只是把随机性关进「一个 super-step」里——同步点之外的部分仍然确定。后面所有设计都能从这三条推出来：边为什么写成 channel 而不是直接调用、checkpoint 为什么卡在边界、并发写同一字段为什么报错。

**三阶段是什么**：一次 super-step 固定三段——Plan 挑出可执行 task、Execution 并行执行、Update 合并写入。三段循环，直到 Plan 找不到下一个 task。

![运行时三阶段循环](./Pregel-运行时三阶段循环.svg)
图 1　Plan 挑 task、Execution 并行跑、Update 合并写入，循环到没有 task

一次完整的循环按这个顺序走：

1. `prepare_next_tasks` 拿上一步的 `updated_channels`，经 `trigger_to_nodes` 反查出候选节点，逐个跑 `_triggers` 判定，生成 task 列表；
2. 并行执行 task，每个 task 完成时 `put_writes` 落盘；
3. `apply_writes` 合并本步写入，更新 `channel_versions` 与 `versions_seen`；
4. `_put_checkpoint` 写快照，`step` 加一；
5. 回到第 1 步。

循环在 `apply_writes` 末尾收口：如果本步更新的 channel 与 `trigger_to_nodes` 没有交集，说明没有任何节点的 trigger 被点亮，给所有 channel 发 `finish()`，循环结束。

Plan 挑人的依据是 trigger 通道的两个条件——通道当前有值（`is_available()`），且版本比该节点上次见过的更新（`versions[trigger] > seen[trigger]`）。只看前者会让同一信号反复触发，只看后者会漏掉首次。信号值本身是 `None`，不承载信息，只标记这条路被走过。

为了不每次遍历全部节点，`add_node` 时会建一张 channel 到节点的倒排表 `trigger_to_nodes`，Plan 只沿上一步更新的 channel 反查——这是大图仍然跑得快的原因。低层 API 上，这套订阅关系由 `PregelNode.subscribe_to(*channels, read=True)` 声明，`read=False` 时通道只触发、不传值：订阅回答「什么时候醒来」，State schema 回答「醒来能看见什么」。

![节点触发链](./Pregel-节点触发链.svg)
图 2　一条边从编译期到下一轮 Plan 的四个环节

一条边的完整时序：`node1` 的 writers 产出 `(branch:to:node2, None)` → 进入 `task.writes` → `put_writes` 落 `checkpoint_writes` → 边界 `apply_writes` 合并进通道、版本 +1 → 下一轮 Plan 命中 → 生成 `node2` 的 task。

不是 `node1` 调用 `node2`，是写信号、边界合并、下一轮扫描。这也是同一步里两个节点不能连续执行的原因。

### 二、编译期映射：声明变成 channel 与节点

图定义是给人看的——State 字段、节点、边都是声明式 API；引擎要的是可调度结构：channel 放状态、PregelNode 放执行单元、triggers 放依赖。编译期把前者降级成后者，运行时就不再理解「边」和「节点」，只看 channel 写没写、谁订阅了它。一套运行时能支撑多种上层写法，靠的就是这层降级。

![编译期映射](./Pregel-编译期映射.svg)
图 3　State、add_node、add_edge 各自的编译产物

| 声明             | 编译产物                                                                        |
| :--------------- | :------------------------------------------------------------------------------ |
| State 字段       | 一个 Channel：普通字段是 `LastValue`，带 reducer 的是 `BinaryOperatorAggregate` |
| `add_node`       | 该节点的 `branch:to:<自己>` 通道，以及一个 PregelNode                           |
| `add_edge(A, B)` | A 的 writers 里追加一条写 `branch:to:B` 的指令                                  |

PregelNode 由三个字段定义：`channels` 读什么、`triggers` 谁触发它、`writers` 写到哪。`add_edge` 建立的正是一组监听关系——B 的 `triggers` 订阅 `branch:to:B`，A 的 `writers` 负责写它，边在运行时就是这一写一订阅。图上的箭头只是 `ChannelWriteEntry` 的可视化。

字段展开成哪种 channel，由 `_get_channel` 按顺序判四条分支：

| 判定                  | 结果                                                 |
| :-------------------- | :--------------------------------------------------- |
| 是 managed value      | 不进 channels，进 managed 映射（如 project context） |
| 注解里带 channel 实例 | 直接用该实例                                         |
| 注解里带双参 callable | `BinaryOperatorAggregate`，callable 就是 reducer     |
| 都不匹配              | `LastValue`                                          |

三类都不命中的字段才是 `LastValue`，这就是「不写 reducer 默认覆盖」的出处。

`PregelNode` 还有一个 `mapper`，把 `_proc_input` 组好的 dict 转成 schema 类（TypedDict / Pydantic）。节点拿到的不是裸 dict，而是声明过的类型。节点的 `input_schema` 默认等于图的 `state_schema`；显式声明时，`input_channels` 只列声明过的字段，这就是「节点能读到什么」的边界。

`START` 与 `END` 不是节点：`START` 是一个名为 `__start__` 的 channel，输入写进去就触发第一批节点的 trigger；`END` 没有对应的 PregelNode，边指向它时不写 branch 通道，循环在下一步自然终止。

### 三、静态边：编译期定死

显式边是最常见的拓扑，编译期把它固化成一条常量写入，运行时不必判断目标、不必查表，信号到了直接写。代价是编译后再改不生效——用灵活性换了确定性，也换来「重放得到同一路径」。

`add_node` 时就为节点注册了分支通道（`state.py:1525`）：

```python
branch_channel = _CHANNEL_BRANCH_TO.format(key)      # branch:to:<节点名>
self.channels[branch_channel] = EphemeralValue(Any, guard=False)
```

`add_edge(A, B)` 本身不碰 channel，也不碰 writers，只往 `builder.edges` 里记一条 `(start, end)`（`state.py:966`）：

```python
self.edges.add((start_key, end_key))
```

真正的 attach 发生在 `compile()`：遍历边表，对每条边调 `attach_edge`，这时才往起点节点的 writers 追加写入指令（`state.py:1557`）：

```python
self.nodes[starts].writers.append(
    ChannelWrite((ChannelWriteEntry(_CHANNEL_BRANCH_TO.format(end), None),))
)
```

准确的说法是「`add_edge` 记录意图，`compile` 时兑现」。编译之后再调 `add_edge` 只会得到一条警告，不会反映到已编译的图里。

多起点走另一个分支：`add_edge([A, B], C)` 为 C 建一个 `join:A+B:C` 通道，类型 `NamedBarrierValue`。A、B 各写自己的名字进去，等 `seen == {A, B}` 通道才 available。这是「等所有上游」的实现，也是静态边里唯一需要额外 channel 的情况。

`end == END` 时 `attach_edge` 直接跳过：END 没有 PregelNode，没有 trigger 通道可写，循环在这一步自然终止。

### 四、另外四条路径

静态边覆盖不了分支和动态委派——「下一步去哪」常常要等模型输出才知道。条件边、`Command`、跨图跳转、显式字段就是四种「目标在运行时才确定」的写法，按封装程度从高到低排列。它们的差别，本质是「目标什么时候从变量变成常量」。

![五条写入路径](./pregel-五条写入路径.svg)
图 4　五条写 branch:to 的路径，以及 Send 走 TASKS 的旁路

| 方式                           | 什么时候决定目标       | 编译产物                                             |
| :----------------------------- | :--------------------- | :--------------------------------------------------- |
| `add_edge(A, B)`               | 编译期定死             | 一条 `ChannelWriteEntry(branch:to:B, None)`          |
| `add_conditional_edges`        | 编译期挂载，运行时求值 | 一个 `Branch`，`branch.run(get_writes, reader)`      |
| `Command(goto=...)`            | 运行时                 | `_control_branch` 把 goto 转成 `(branch:to:x, None)` |
| `Command(graph=PARENT)`        | 运行时，跨命名空间     | 写到父图 ns 下的 `branch:to:x`                       |
| `return {"branch:to:x": None}` | 运行时                 | 绕过 API，可行但不推荐                               |

条件边与静态边的差别不在「多一层判断」，而在编译产物：静态边写入的是常量目标，条件边挂的是 `Branch` 对象，运行时才跑 path 函数算出目标。所以静态边改不了，另外几种能改——差别是「目标在什么时候成为常量」。

path 函数的返回值有四种形态，`Branch` 统一转成写入：

| 返回        | 转成                                   |
| :---------- | :------------------------------------- |
| 节点名      | `(branch:to:节点名, None)`             |
| `END`       | 不写，本步后终止                       |
| 节点名列表  | 多个 `(branch:to:x, None)`，下一轮并行 |
| `Send(...)` | `(TASKS, Send)`，走旁路                |

`Command(goto=...)` 的 goto 同样接受这四种。`Command(update=..., goto=...)` 的价值在于把状态更新和跳转放进同一次返回，省掉「先写字段、下一步再跳」的两段。

`Command(graph=PARENT)` 换的是命名空间：写入目标变成父图 config 里 `checkpoint_ns` 对应的 `branch:to:x`，由 `_control_branch` 拼出父图的通道名，所以子图能直接改写父图的下一站。

`return {"branch:to:x": None}` 能生效，是因为通道真实存在，`_get_updates` 也按 `output_keys` 放行。但它绕过了 `Command` 的封装：goto 与 update 的原子性没有保证，内部命名也可能随版本变化，只适合调试。

`Send` 是另一条派发路径：不写 `branch:to`，而是写 `__pregel_tasks`，包里带 `node` 与 `arg`。区别在于 `branch:to` 只回答「下一步是谁」，值没有信息量；`Send` 还要回答「带什么输入进去」。所以同一节点跑 N 份不同输入的 map-reduce，只能用 `Send`。

### 五、四层认知地图

LangGraph 的概念多，容易以为每个都是独立机制、学一个记一个。它们其实分属四层，上层都归约到下层同一套原语。有了这张地图，遇到新特性不必背，直接归位：改的是调度，还是只换了写入通道，还是只负责可恢复。

![四层认知地图](./pregel-四层认知地图.svg)
图 5　上层抽象、控制流原语、持久化原语依次归约到核心骨架

| 层         | 包含什么                                                     | 归约成下层的什么                          |
| :--------- | :----------------------------------------------------------- | :---------------------------------------- |
| 上层抽象   | StateGraph API、ReAct、Deep Agent                            | Channel + PregelNode + branch 写入        |
| 控制流原语 | `Command` / `Send` / `interrupt`                             | `branch:to` / `TASKS` / `__interrupt__`   |
| 持久化原语 | `aput` / `aput_writes` + 三张表                              | 过程落 writes，快照落 checkpoints + blobs |
| 核心骨架   | Plan → Execution → Update、Channel（含 reducer）、PregelNode | 不可再分                                  |

判断一个特性属于哪层，只看一条：**它有没有改变「谁写哪个 channel、下一轮谁被触发」**。改变了的是骨架层；只是换了写入通道的是原语层；不参与调度、只负责可恢复的是持久化层。

上层写法再花哨，编译完都落到 `Channel` + `PregelNode` 上——这也是为什么 `add_edge`、`Command`、`Send` 最终都能用同一套 `apply_writes` 与 `_triggers` 处理。

## 追问序列

1. 运行时是不是三阶段循环，Plan 靠什么决定哪些节点该跑
2. `add_edge` 之后，`node1` 究竟怎么触发 `node2`
3. `add_edge` 是否在编译期就定好节点结束后 ChannelWrite 该写哪个 trigger channel；条件边是不是多加一层判断
4. 除了这种写 trigger channel 的方式，还有哪些
5. 上层抽象、控制流原语、持久化原语、核心骨架这四层的关系怎么画

## 未解疑问

- 显式 `return {"branch:to:x": None}` 是否被框架完全认可（channel 存在，但绕过 API，未实测）
- `Command(goto=[...])` 多目标派发时，是否每个目标各生成一个 task、顺序如何
- Deep Agent 层的具体归约路径未验证，只按文档归入上层抽象

## 相关代码

```
.langgraph/graph/state.py            add_edge 966 / attach_node 1525 / attach_edge 1557 / attach_branch 1577 / _control_branch 1774
.langgraph/pregel/_algo.py           prepare_next_tasks 392 / _triggers 1260 / _proc_input 1353
.langgraph/pregel/_loop.py           _checkpointer_put_after_previous 1998
.langgraph/pregel/main.py            subscribe_to 264
```
