---
title: "State：字段与更新路径"
date: 2026-11-26
description: "State 是所有节点共享的一张白板——本篇讲它有哪些字段、一次写入怎么变成新值、谁在改它。**存到哪**见 [checkpointer-四张表与保存时机](./checkpointer-四张表与保存时机.md)，**怎么流出去**见流式篇（第 4 步生成）。"
categories:
  - "安心保项目"
  - "机制"
tags:
  - "LangGraph"
  - "Python"
  - "RAG"
---

# State：字段与更新路径

> 类型：机制讲解
> 日期：2026-11-26
> 一句话：State 是所有节点共享的一张白板——本篇讲它有哪些字段、一次写入怎么变成新值、谁在改它。**存到哪**见 [checkpointer-四张表与保存时机](./checkpointer-四张表与保存时机.md)，**怎么流出去**见流式篇（第 4 步生成）。
> 项目: hm-insurance

## 一、为什么要有 State

因为**节点之间要传数据，但节点是独立函数，互不认识**：

```python
def router_node(state): ...      # 不知道后面是谁
def chitchat_node(state): ...    # 不知道前面是谁
```

没有 State 的话，router 判断出的意图怎么告诉下一个节点？只能靠全局变量或硬编码参数——那就乱了。

State 是**一张所有节点共享的白板**：谁都能读，谁都能按规则写。框架负责在节点之间传递它。

> 图 = 节点 + 边 + 一张共享状态。

这是 LangGraph 的核心抽象。

## 二、先分清三个东西：现在、档案、直播

最容易混的就是这三个。一句话定位：

|            | State                         | Checkpointer              | 事件流                |
| :--------- | :---------------------------- | :------------------------ | :-------------------- |
| **是什么** | 数据本身                      | State 的快照存档          | 执行过程的广播        |
| **在哪**   | 内存                          | PostgreSQL                | 网络流                |
| **活多久** | 一次 run                      | 永久（thread_id 维度）    | 流过即弃              |
| **谁读**   | 每个节点                      | `aget_state` / 恢复       | 前端 SSE              |
| **谁写**   | 节点 return / `aupdate_state` | 框架自动（每 super-step） | `writer()` / 模型输出 |
| **类比**   | 现在                          | 档案                      | 直播                  |

![三者关系](./状态管理-三者关系.svg)

一次对话怎么串起来：

```
1. 用户发消息
   → Checkpointer 读出上次存档 → 恢复成内存 State        ② → ①

2. router 节点执行
   → 读 State（active_workflow）
   → return Command(update=...) → 写 State              ①

3. 框架在每个节点结束后
   → 把 State 拍快照 → 存进 Checkpointer                 ① → ②

4. 同时，节点/工具产生的事件
   → messages / custom 通道 → SSE 推给前端               ③

5. 下一轮再来
   → 又从 Checkpointer 读回来                            ② → ①
```

**关键点**：② 和 ③ 是两条平行旁路，互不干扰。Checkpointer 存的是**完整快照**（数据在不在），事件流发的是**过程片段**（发生了什么）。

这也解释了「custom 事件不落盘」——事件流这层压根没有存储职责。而历史回放能恢复引用，是因为 **sources 最终被写进了 State**，不在事件流里。

## 三、这个项目的 State 长什么样

```python
class InsuranceAgentState(MessagesState):     # TypedDict 继承
    # —— 会话基础 ——
    active_workflow: Intent
    previous_workflow: Intent
    chitchat_count: int                        # 连续闲聊计数，用于限流
    additional_info: Annotated[dict[str, AdditionalInfo], merge_additional_info]

    # —— 投保流程（2026-11 加入）——
    enrollment_stage: EnrollmentStage          # 阶段快照，不是真相
    current_plan_id: str | None                # 方案指针，用时回查数据库
    pending_enroll: dict | None                # 确认卡冻结的待投保快照
    enroll_answers: dict[str, str]             # 对话里补充的试算参数（如性别）
    last_quotes: dict[str, str]                # 最近一次试算结果
    pending_intent: str | None                 # 未达成的目标，跨轮暂存
    plan_saved_this_turn: bool                 # 本轮是否新建方案，供交接节点判断
```

`messages` **是从 MessagesState 继承来的**——但不是 Python 类的继承，是 TypedDict 的字段合并：

```python
# langgraph/graph/message.py
class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

所以 `InsuranceAgentState` 的字段 = `messages` + 下面这些。`messages` 自带 `add_messages` reducer，决定了它是**追加**而不是覆盖。

> 这些字段**必须显式声明**。写入未声明的字段会被框架当作未知 channel 静默丢弃——`chitchat_count` 曾经因此完全不生效，表现是「聊了十轮也不触发限流」。

### 每个字段各为了什么

会话基础：

| 字段                | 为什么存在                             | 谁写                                             |
| :------------------ | :------------------------------------- | :----------------------------------------------- |
| `messages`          | 记录完整对话，模型靠它理解上下文       | 框架自动（节点返回的消息被 `add_messages` 追加） |
| `active_workflow`   | 本轮去了哪，给下一轮当 previous        | router 的 `Command.update`                       |
| `previous_workflow` | 上轮去了哪，判断追问 / 重置闲聊计数    | router 写入，chitchat 读取                       |
| `chitchat_count`    | 连续闲聊超过阈值就用固定话术拉回业务   | chitchat 节点                                    |
| `additional_info`   | 引用来源按 AI 消息 id 存档，供历史回放 | service 的 `aupdate_state`                       |

投保流程：

| 字段                   | 为什么存在                                                   | 谁写                     |
| :--------------------- | :----------------------------------------------------------- | :----------------------- |
| `enrollment_stage`     | 决定「下一步允许做什么」；进入子图先用数据库对账刷新         | 各节点在关键动作后写     |
| `current_plan_id`      | 指向当前方案；**只存指针，不存方案内容**                     | 保存成功 / 交接节点      |
| `pending_enroll`       | interrupt 前冻结的确认快照，节点重放时不会拿到被改过的新方案 | confirm 之前的 load 节点 |
| `enroll_answers`       | 试算缺参数时从用户话里用规则提取（如性别），不反解析模型输出 | load_plan                |
| `last_quotes`          | 复用最近的试算结果，避免同一轮反复算价                       | 试算工具                 |
| `pending_intent`       | 用户先说「保存」但信息不全时暂存目标，补齐后消费             | router                   |
| `plan_saved_this_turn` | 交接节点据此判断要不要顺势进投保                             | 交接节点                 |

这套设计的核心原则是**State 只存指针，真相在数据库**：用户可能在页面直接改方案或投保，Agent 感知不到；若把方案状态当真相放进 State，必然漂移。每次进入投保子图都先跑一次 `reconcile_stage`，用库里的 `insurance_plans.status` 覆盖 State 的阶段。

### 为什么 Intent 里没有 router

```python
Intent = Literal["chitchat", "recommendation_plan", "enrollment", "claim", "human_handoff", "fallback"]
```

**router 不是"意图"，是"做意图判断的那个节点"**。`Intent` 是目的地，`router` 是售票员——售票员不是目的地，跳完就去 END，它自己不是一个业务工作流。

## 四、channel：字段在框架里的形态

前面写字段，框架那边看到的是 **channel**。

**channel 是「State 的一个字段 + 它的更新规则」**，不只是一个值：

```
channel = 名字 + 当前值 + 版本号 + 合并函数（reducer）
```

你定义的每个字段就是一个 channel：

| 你的字段            | 对应 channel        | reducer                                |
| :------------------ | :------------------ | :------------------------------------- |
| `messages`          | `messages`          | `add_messages`（追加，不覆盖）         |
| `active_workflow`   | `active_workflow`   | 默认（覆盖）                           |
| `previous_workflow` | `previous_workflow` | 默认（覆盖）                           |
| `additional_info`   | `additional_info`   | `merge_additional_info`（按 key 合并） |

**除了你的字段，框架还会塞进一批内部 channel**，这就是为什么 `checkpoint_blobs` 里会出现你没定义过的名字：

| 内部 channel       | 干什么                                                                                   |
| :----------------- | :--------------------------------------------------------------------------------------- |
| `__start__`        | 图的入口触发信号。用户输入时写一次，子图启动时也写一次                                   |
| `__pregel_tasks`   | 待执行任务队列。模型返回 `tool_calls` 时，工具调用被排到这里，下个 super-step 取出来执行 |
| `branch:to:<node>` | 路由信号。「下一步该执行哪个节点」写在这里                                               |
| `__interrupt__`    | 中断标记。`interrupt()` 被调用时写入                                                     |
| `__resume__`       | 恢复标记。`Command(resume=...)` 续跑时写入                                               |

**版本号决定「这个值要不要重算」**。节点执行前会比对 `versions_seen`（我见过哪些版本）和当前版本——见过了就跳过，没变就不重跑。这也是 `checkpoints` 里要存 `channel_versions` 的原因。

`branch:to:*` 这类 channel 有个特殊之处：它的值没有实际数据，只是「有值 / 没值」两种状态。所以 `checkpoint_writes` 里它是 `type=null`、`blob=0` 字节。

## 四之一、父子图之间怎么共享 State

状态共享的框架机制是**同名 channel**：父图调用子图时，只有两边 State schema 里同名的 key 会传递合并，独有字段互相看不见。三种模式构成选择空间：

| 模式               | 机制                        | 代价                                                |
| :----------------- | :-------------------------- | :-------------------------------------------------- |
| 同 schema 全量共享 | 父子图用同一个 State 类     | 零胶水、reducer 跨图生效；所有子图耦合到同一 schema |
| 部分重叠           | 只有同名 channel 传递       | 需保证 key 命名一致，其余字段各自独立               |
| 完全独立           | 父图节点手动做入参/出参映射 | 最解耦，但要写胶水代码                              |

本项目用的是**混合模式**，按数据性质分了三条通道：

- `chitchat` / `enrollment`：`StateGraph(InsuranceAgentState)` 同构全量共享。它们是父图逻辑的直接延伸，要读写 `chitchat_count` / `pending_enroll` / `enrollment_stage`；interrupt 恢复必须拿到同一份快照。
- 推荐子图：`create_agent` 未传 `state_schema`，只共享 `messages`。方案 id 留在 `ToolMessage` 里，由父图 `post_recommendation` 读取写回——让工具结果当事实来源，而不是子图直接改状态。
- `additional_info`：工具用 `get_stream_writer()` 发 SSE 事件，service 层在流结束后用 `aupdate_state` 按 AI 消息 id 写回。它是流式事实，要实时推前端；工具执行时拿不到最终消息 id，只能由 API 层用 `MessageStarted` 事件的 id 关联。

由此得到边界：子图在 `Command.update` 里返回的 `messages` **不会合并回父图**（源码注释标注为实测），所以 `load_plan_node` 不把回复塞进 Command，而让目标节点返回 dict 产出消息。共享哪些字段、怎么合并，由框架决定，不能想当然。

另一条约束：`checkpointer=True` 让子图复用父图的同一个 saver。图可以独立开发、独立封装，但**中断恢复依赖共享基础设施**——这是「图之间相对独立」之外的一层。

## 五、一次写入怎么变成 State 的新值

节点的 return 先落成**待应用写入**（`checkpoint_writes`），再由一个明确的合并动作变成 State。完整链路：

![写入合并链路](./Checkpointer-10写入合并链路.svg)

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
| `active_workflow` | 默认（无 reducer）      | 抛 `InvalidUpdateError`       |
| `additional_info` | `merge_additional_info` | 按 key 合并两个 dict          |

`LastValue` 收到多于一个值不会「取最后一个」，而是报 `INVALID_CONCURRENT_GRAPH_UPDATE`（`channels/last_value.py:56`）。「覆盖」只发生在跨 super-step：这一步写一次、下一步再写一次，后者覆盖前者。同一步内并行写两次，框架不会替写入方选一个。

**这就是为什么 `messages` 能累积，而并行分支汇合时共享的普通字段必须加 reducer**——不是框架区别对待，是 reducer 不同。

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

## 六、谁在写 State——两条容易混的路

最容易搞错的一点：

> **`writer()` 不能写 State。** 它只把数据塞进事件流，连 State 对象都拿不到。

```python
# tools.py —— 只写事件流
writer({"type": "additional_info", "data": sources})

# service.py —— 这才写 State
await self.agent.aupdate_state(config, {"additional_info": {...}})
```

两步之间**没有自动关联**——是 service 里 6 行代码把它们连起来的：

1. `stream_custom()` 收到事件，攒在局部变量 `additional_info`
2. 流结束后检查 `if final_message_id and additional_info`
3. 调 `aupdate_state` 写进 State
4. 框架把 State 拍快照存进 Checkpointer

**删掉这 6 行会怎样**：writer 照常推给前端，回答当下能看到引用；但 State 里永远没有 `additional_info`——刷新后引用全丢。

### 回放读的是 State，不是反解工具消息

这一点曾经记错过，代码事实是：

| 路径     | 实现                                                                     | 位置                                      |
| :------- | :----------------------------------------------------------------------- | :---------------------------------------- |
| **实时** | 流结束后 `aupdate_state` 写 `{final_message_id: sources}`                | `chat/service.py`                         |
| **回放** | `aget_state` 读 `snapshot.values["additional_info"]`，按 `message.id` 取 | `chat_thread/service.py` 的 `get_history` |

代码里还留着**另一版实现**：遍历消息时遇到 `ToolMessage`，用 `_extract_clause_sources()` 反解 `json.dumps(sources)` 的正文，再用 `setdefault` 按 `ref-xxx` 去重（后一次覆盖会让正文里的 `[ref-001]` 指错条款）。

它现在**整段被注释**。原因很直接：State 里已经有结构化来源，不必再从工具正文里猜。保留的价值是——哪天不走 `aupdate_state` 了，这条路还能兜底。

## 七、状态会越来越大吗

**会。thread_id 不变就是同一张白板，每轮往上写，不清零。**

| 字段              | 增长方式                                       | 影响                                 |
| :---------------- | :--------------------------------------------- | :----------------------------------- |
| `messages`        | 每轮追加用户 + AI 消息，工具轮还有 ToolMessage | 上下文越来越长，token 成本上升       |
| `additional_info` | 每轮多一个 `{消息id: sources}`                 | 按 id 精确取值没问题，但整份存档变大 |

保存时机（每个 super-step 一次、外加 `aupdate_state`）见 [checkpointer 篇](./checkpointer-四张表与保存时机.md)，这里不重复。

### 前端会不会收到一大堆

**不会。** 分两条路：

| 场景                      | 前端收到什么                | 会膨胀吗                     |
| :------------------------ | :-------------------------- | :--------------------------- |
| 正常对话（SSE）           | 本轮的 sources（比如 5 条） | ❌ 只发本轮                  |
| 刷新历史（GET /messages） | 按消息 id 拆好的 sources    | State 累积，但按 id 精确匹配 |

**一个已知缺口**：`additional_info` 按**整轮**存，一轮查了 3 个产品就存 15 条。前端点单个 `[ref-001]` 没问题，但要做"按 product_id 筛引用"就得前端自己过滤。更精细的结构应该是：

```python
additional_info: dict[message_id, dict[product_id, dict[ref_id, source]]]
```

这个要改 `merge_additional_info` 和前端解析，属于后续优化。

**消息裁剪**：长期还要处理 messages 无限增长——只保留最近 N 条 + 摘要，或归档旧消息。现在没做，客服场景几十轮以内可以先不管。

## 相关

- 存到哪、什么时候存：[checkpointer-四张表与保存时机](./checkpointer-四张表与保存时机.md)
- 事件流：[流式-事件流与双流合并](./流式-事件流与双流合并.md)
- 跨轮接力（active / previous）：入口分流篇（第 4 步生成）
- 源码：`app/agents/schemas.py`、`app/modules/chat/service.py`、`app/modules/chat_thread/service.py`
