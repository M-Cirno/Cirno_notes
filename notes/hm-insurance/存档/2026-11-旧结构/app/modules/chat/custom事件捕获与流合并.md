# custom 事件捕获与流合并：SSE 怎么同时推文本和来源

> 类型：设计讨论
> 日期：2026-11-23
> 一句话：`chat_stream` 把输出拆成两条异步生成器（文本 / custom 事件），用 `aiostream.merge` 合成一路 SSE——两路并发消费，谁先有数据谁先推。
> 主技术: LangGraph v3 / aiostream / SSE
> 标签: chat/service.py / merge / 投影 / 单次消费
> 记录类型: 项目技术笔记
> 项目: hm-insurance
> 对应源文件：`app/modules/chat/service.py` → `ChatService.chat_stream`

## 一、改造后的结构：两条投影合并成一路

改造前只处理文本：

```python
stream = await self.agent.astream_events(...)
async for message in stream.messages:
    async for text in message.text:
        yield ServerSentEvent(data=text, event="message")
yield ServerSentEvent(data="[DONE]", event="done")
```

改造后拆出第二条流，再合并：

```python
stream = await self.agent.astream_events(..., version="v3", transformers=[CustomTransformer])

async def stream_messages(): ...   # 2.3 文本
async def stream_custom():   ...   # 2.4 custom 事件

merged = astream.merge(stream_messages(), stream_custom())   # 2.5
async with merged.stream() as streamer:
    async for event in streamer:
        yield event
```

关键变化只有两点：**多读一条投影**、**把两条流合并**。`astream_events` 的调用本身没变（除了必须传 `CustomTransformer`）。

### stream 上挂的是什么

`astream_events(version="v3")` 返回的不是普通异步生成器，而是一个**带多个投影**的流对象：

![两个平级投影](./两个平级投影.svg)

图 1　`stream.messages` 与 `stream.custom` 是平级属性

源码依据：

```python
class CustomTransformer(StreamTransformer):
    _native = True          # 标了 native，投影会被挂到 stream 上
    """Native transformer — `run.custom` is a direct attribute."""

# AsyncGraphRunStream.__init__
for key in mux.native_keys:
    setattr(self, key, mux.extensions[key])
```

所以两种写法指向同一个对象：

```python
stream.custom                    # 直接属性（平级）
stream.extensions['custom']      # 字典路径（课程写法，对任意 transformer 通用）
```

**它们是平级的，不是父子关系**——容易误以为「custom 是 messages 的子集」。

### 三段代码各干什么

```python
# 2.3 模型说的话
async def stream_messages():
    async for message in stream.messages:     # 每条消息（AIMessageChunk）
        async for text in message.text:       # 拆成 token 级增量
            yield ServerSentEvent(data=text, event="message")

# 2.4 工具写的便条
async def stream_custom():
    async for event in stream.custom:
        if event.get('type') == 'additional_info':     # 只转发这一类
            yield ServerSentEvent(data=event.get('data'), event="additional_info")

# 2.5 合成一条
merged = astream.merge(stream_messages(), stream_custom())
async with merged.stream() as streamer:
    async for event in streamer:
        yield event
```

| 细节                                        | 为什么                                                                      |
| :------------------------------------------ | :-------------------------------------------------------------------------- |
| `if event.get('type') == 'additional_info'` | custom 是通用旁路，以后可能承载别的业务事件；不加判断会把无关数据也推给前端 |
| `yield` 的是 `ServerSentEvent` 对象         | Router 拿到直接写连接，不需要再包装                                         |
| 内层 `async for text in message.text`       | 一条 chunk 含多个 token，`.text` 又是异步迭代器                             |

## 二、执行从哪一行开始

![三段代码执行流程](./三段代码执行流程.svg)

图 2　准备阶段不执行，`async with` 才开始

**前三步一行都没真正跑**：

- `await agent.astream_events(...)` 只是拿到流对象，图还没开始
- `async def` 只是造生成器函数
- `astream.merge(a, b)` 只是包装

**执行从 `async with merged.stream()` 开始**：两个生成器并发启动，各自从投影拉数据，`async for event in streamer` 拿到的顺序就是事件实际发生的顺序。

## 三、为什么不能写成两个 for

![串行与并行对比](./串行与并行对比.svg)

图 3　串行时 custom 等到最后，并行时紧跟工具执行

```python
# ✗ 错误写法
async for message in stream.messages:
    yield ...
async for event in stream.custom:      # 等上面全部结束才轮到
    yield ...
```

| 问题               | 后果                                                                          |
| :----------------- | :---------------------------------------------------------------------------- |
| **时序**           | 第一个 for 跑完整轮（约 9 秒），引用信息晚到，角标无法实时渲染                |
| **单次消费**       | `messages` 和 `custom` 是同一个底层事件流的两个投影，读完就没了，第二遍读不到 |
| **手动并发也不行** | `asyncio.gather` 要等两个都结束才返回列表，不是流式                           |

`merge` 恰好是这三点的反面：并发拉取、交替产出、单次消费。它等价于起两个 task 往同一个 `asyncio.Queue` 塞、主协程从队列取——aiostream 封装了这套。

## 四、收尾与输出

**`async with` 负责收尾。** 进入时启动两个子生成器，退出时关闭它们。客户端中途断开（关页面、网络掉线）时，`__aexit__` 负责清理；只写裸 `async for` 的话，底层任务和 HTTP 连接会挂着泄漏。

一轮对话的 SSE 事件序列大致是：

```
event: additional_info        ← 工具执行完立刻发（来自 custom 通道）
data: {"ref-001": {...}, "ref-002": {...}}

event: message                ← 文本增量，几十上百条
data: "等待期"

event: message
data: "为"

...

event: done
data: [DONE]
```

前端消费四步：

```tsx
// 1. 累积到当前 assistant 消息
onAdditionalInfo: raw => attachInfoToLastAssistantMessage(normalizeAdditionalInfo(raw));

// 2. 用正文里的 [ref-001] 建映射
const sources = extractClauseSources(message.additionalInfo);
const sourceRefs = buildSourceRefs(message.content, sources);

// 3. 按出现顺序渲染成角标
// 4. 点击时按 source_id 查回来源，弹窗展示
```

字段契约：

| 前端字段       | 后端来源             |
| :------------- | :------------------- |
| `source_id`    | `sources` 字典的键   |
| `clause_name`  | `chunk.clause_name`  |
| `section_path` | `chunk.section_path` |
| `content`      | `chunk.content`      |

## 五、刷新后来源丢失：一个反面案例

现象：

- 聊天时：SSE 推 `additional_info` → 来源面板正常 ✅
- 刷新后：走 `GET /api/v1/chat-threads/{id}/messages` → **响应里没有来源字段** → 退化成只剩 `[ref-001]` 文本

**一度以为 custom 事件存在 Checkpointer 里，实测否定**。遍历某个会话的 65 个 checkpoint：

```
channel_values:       ['messages', '__pregel_tasks']
checkpoint_writes:    ['messages', '__pregel_tasks', 'branch:to:model']
```

没有任何 custom 相关 channel。**custom 事件是纯流式的，用完即弃，不落盘。**

真正的数据源在 **ToolMessage**：`query_product_clause` 的返回值就是 `json.dumps(sources)`，它作为工具消息留在快照里：

```json
{"ref-001": {"product_id": 10, "clause_name": "...", "section_path": [...], "content": "..."}}
```

所以修法改成「遍历时反解 ToolMessage」，一行表结构都不用动：

1. `ChatMessageResponse` 加 `additional_info: dict[str, Any] | None`
2. `get_history` 遇到 ToolMessage 就尝试 `json.loads`，校验通过后累积到本轮
3. 挂到本轮最终回答上，挂完清空

三个关键约束：

| 约束                   | 原因                                                                             |
| :--------------------- | :------------------------------------------------------------------------------- |
| 键必须全部 `ref-` 开头 | 排除产品列表（list）与方案结果（dict），只认引用溯源格式                         |
| 用 `setdefault` 合并   | 一轮多次检索时 ref 编号会重复，保留先到的，避免后一次覆盖前一次导致角标指错条款  |
| 旧会话降级为空         | 改造前的 ToolMessage 是「章节：xxx 内容：xxx」纯文本，解析不出，前端按无来源渲染 |

实测：改造后的会话第 1 轮恢复 5 条、第 2 轮 3 条；旧会话全部为空，不报错。

课程 Day09 只讲到「SSE 传 custom 事件」，**没覆盖历史回放**——这块要自己补。

custom 事件是工具写的，不是模型发的：见 [工具里写 custom 事件](../../agents/node/insurance_advisor/工具写custom事件与引用编号.md)。

## 相关

- SSE 的双层循环与背压：[SSE流式对话机制](./SSE流式对话机制.md)
- 工具调用链路与 chunk 形态：[工具调用机制与流式消息](../../agents/node/insurance_advisor/工具调用机制与流式消息.md)
