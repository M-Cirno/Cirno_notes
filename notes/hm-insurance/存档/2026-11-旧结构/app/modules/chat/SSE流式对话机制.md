# SSE 流式对话机制

> 类型：设计细节讨论
> 日期：2026-11-18
> 一句话：`async for` 是唯一动力源往下泵，token 从网络层往上推；你的代码只在最外层提取文本、组装 SSE。
> 主技术: FastAPI / LangGraph / LangChain
> 标签: SSE / astream_events / 事件流 / 背压
> 记录类型: 项目设计讨论
> 项目: hm-insurance
> 链: C01-04
> 范围：按 Day06 5.4 进度理解 `chat/service.py`，checkpoint 与上下文拼接另开笔记

## 问题与背景

从刚写的流式接口出发，回答四个问题：`astream_events` 之后的代码在干什么、双层循环分别迭代什么、四层各管什么、暂停消费会不会让模型继续推理。

依据项目实际代码（`chat/router.py`、`chat/service.py`、`agents/node/insurance_advisor/graph.py`）、课程 Day06，以及本机安装的 LangGraph / LangChain 源码。

## 一、`self.agent` 为什么也说它是 Graph

`agents/node/insurance_advisor/graph.py` 里：

```python
agent = create_agent(model=model, tools=[], system_prompt=..., checkpointer=...)
```

查 `langchain/agents/factory.py`，`create_agent` 的返回类型标注是：

```python
-> CompiledStateGraph[AgentState[Any], ...]
```

所以**变量名和语义上叫 agent，类型上就是 `CompiledStateGraph`（编译后的状态图）**。`service.py` 里的类型标注 `agent: CompiledStateGraph` 也是这么写的。

LangChain 1.x 起，agent 不是独立概念，而是"用 Graph 实现的一个带工具调用循环的程序"。叫 agent 是从用途说，叫 Graph 是从实现说，两个都对。

## 二、`astream_events` 那几行在干什么

```python
stream = await self.agent.astream_events(_input, config, version="v3")
async for message in stream.messages:
    async for text in message.text:
        yield ServerSentEvent(data=text, event="message")
yield ServerSentEvent(data="[DONE]", event="done")
```

**第 1 行**：`await` 拿到的不是结果，是一个流对象 `AsyncGraphRunStream`（传送带）。`version="v3"` 指定新版事件格式，才有后面 `stream.messages` / `message.text` 这种投影式访问。图还没真正跑。

**第 2 行（外层）**：`stream.messages` 是过滤后的子流，只剩 LLM 输出。每次迭代拿到一个 `ChatModelStream` 对象——**等于一次模型调用的整条回复的流**。

**第 3 行（内层）**：`message.text` 是当前这条回复的文字增量流，每次迭代拿到一个 `str` 片段（delta）。

**第 4 行**：`yield` 不是 `return`——丢一个包出去、函数挂起、下次继续。这正是 SSE"一次连接、多次推送"的实现。FastAPI 把 `ServerSentEvent(data="你", event="message")` 拼成：

```
event: message
data: 你

```

**第 5 行**：结束标记，前端监听 `done` 事件关闭连接、停 loading。`[DONE]` 是约定俗成的字符串。

**路由层那两行**：

```python
async for sse in service.chat_stream(user_id, request):
    yield sse
```

路由函数里出现 `yield` 就变成异步生成器；配合 `response_class=EventSourceResponse`，FastAPI 才知道按 `text/event-stream` 推送。

## 三、双层循环的确切含义

查本机源码得到的三条证据：

```python
# langgraph/stream/run_stream.py
class GraphRunStream:
    messages: StreamChannel[ChatModelStream]
```

```python
# langchain_core/language_models/chat_model_stream.py
class AsyncChatModelStream:
    """Asynchronous per-message streaming object for a single LLM response."""
    @property
    def text(self) -> AsyncTextProjection:
        """Text content — async iterable of `str` deltas"""
```

```python
# langgraph/pregel/_messages.py
def on_llm_new_token(self, token, chunk, run_id, ...):
    self._emit(meta, chunk.message)   # 每来一个 token 就 emit 一条消息事件
```

| 层次                   | 每次迭代拿到什么                                            | 通常循环几次                   |
| :--------------------- | :---------------------------------------------------------- | :----------------------------- |
| 外层 `stream.messages` | 一个 `ChatModelStream` = **一次模型调用产生的整条回复的流** | 一次运行里有几次模型调用就几次 |
| 内层 `message.text`    | 一个 `str` 片段（delta），如 `"你"`                         | 几十到几百次（按 token）       |

**两个常见误解**：

- "一个自然段一个 message" —— 错。message 按**模型调用次数**切，不按段落切。
- "内层就是所有回复的增量集合" —— 不完全对。内层只是**当前这一条回复**的增量，多条回复要等外层切到下一个 message 再迭代。

为什么要两层：外层回答"这是哪次调用产生的回复"，内层回答"这条回复吐到第几个字了"。一层拿不到这两个粒度。

![双层循环的层次结构](./双层循环解剖.svg)

图 1　双层循环的层次结构

**外层什么时候循环多次**：一次 Graph 运行里有多次模型调用时——① Agent 调工具后拿结果**再调一次模型**组织答案；② 路由到子图，子图里又调模型；③ 多个 Agent 串联，每个各自调模型。**你现在 `tools=[]` 的简单 Agent，一次提问外层基本就是 1 次**——结构是通用的，场景暂时只触发一次。做到 Day11 加了工具和多子图，外层自然多次。

一个坑：源码明确写了投影是**单消费者**——"iterating twice raises"。同一条流只能 `async for` 一遍。

## 四、四层分工：谁在干活

| 层               | 谁                     | 职责                                                                            |
| :--------------- | :--------------------- | :------------------------------------------------------------------------------ |
| ① 应用层         | 你的代码               | 抽水 + 提取文本 + 打包成 SSE。不决定模型何时调用                                |
| ② LangGraph      | `AsyncGraphRunStream`  | 调度：节点顺序、工具循环、子图路由。messages 通道每个元素是一次模型调用的流对象 |
| ③ LangChain core | `AsyncChatModelStream` | 翻译：网络 chunk → `AIMessageChunk` → text delta 推给 `.text` 投影              |
| ④ 网络           | DeepSeek SDK + HTTP    | 收发字节，不懂什么叫 messages                                                   |

**LangChain 为什么不在图结构里出现**：不是被略过，是它本来就不在图的结构里，而在**节点的执行过程里**。图的结构（节点、边、State）是 LangGraph 的；节点里面调模型那一步用的是 LangChain 的 ChatModel。创建时 `create_agent(model=model, ...)`，`model` 是 `init_chat_model()` 造的——它就待在 LLM 节点里。看工厂布局图当然看不到机器内部零件，但机器一直在干活。

## 五、控制往下泵，数据往上推

**控制方向（你驱动）**：

```
应用层 async for 开始迭代
  → 缓冲区空了就调用 pump，从图里 pull 一个事件
  → LangGraph 图往前走一步，走到 LLM 节点时触发模型调用
  → LangChain ChatModel 组装请求发出 HTTP（stream:true）
  → DeepSeek 收到请求才开始推理
```

源码注释：**"the caller's for loop is the pump"**——没有后台线程偷偷生产。你不迭代，图不走，节点不执行，请求不发。

![控制流：往下泵](./SSE控制流-往下泵.svg)

图 2　控制流：从应用层往下泵

**数据方向（框架推）**：

```
网络 SSE 文本行
  → LangChain 解析 JSON → ChatGenerationChunk → AIMessageChunk，push 进 .text 投影
  → LangGraph 的 StreamMessagesHandler 把 chunk 放进 messages 通道（deque 队列，单消费者）
  → 你的代码：text="你" → ServerSentEvent → service yield → router yield
  → 浏览器：event: message / data: 你 → 前端追加到页面
```

同一个「字」在每层换一种形态：网络层是字节，LangChain 是 str delta，LangGraph 是流对象，应用层是 SSE 包。

![数据流：往上推](./SSE数据流-往上推.svg)

图 3　数据流：从网络层往上推

**一句话**：你（应用层）负责抽水，LangGraph 负责调度，LangChain 负责翻译，网络只负责传输。

## 六、暂停消费会不会让模型继续推理

源码 `stream_channel.py` 的关键注释：

> **"Memory is bounded by caller pace: both sync and async use caller-driven pumps, so each cursor advance produces at most one event."**

`run_stream.py`：

> "No background thread is used — **the caller's for loop is the pump**."

**结论：LangGraph 层是拉取式（pull），停消费 = 停生产。** 你 `async for` 取一个，pump 才拉一个；你停在那里 `await` 别的事，pump 不转、图不走、节点不执行。不会无限堆积——源码明确说缓冲量由消费者节奏自然限制。

**但有一个边界**：模型服务端一旦收到请求、连接建立，DeepSeek 的推理是服务端行为，会按自己节奏生成。**如果 TCP 缓冲区满了，服务端会被流控（backpressure）**，不会无限吐。

所以准确表述：**你暂停消费，LangGraph 停止拉取新事件；已发出请求的那一轮，模型服务端推理可能还在继续，但数据卡在 SDK / TCP 缓冲区，受流控约束，不会无限堆积。** 管道下游堵了，上游被背压，不是无节制生产。

## 与其他笔记的分工

- 《用户身份传递设计》讨论**身份为什么走 Header 不走 Body**、本期模拟登录与真实认证的替换边界。
- 《FastAPI 参数注入机制》讨论**参数值从哪来**，含 `Annotated[int, Header(...)]` 与 `Request` 注入。
- 《分包逻辑与依赖方向》讨论**包怎么切、依赖方向**。
- 本篇讨论**一次流式请求的执行过程**：谁驱动、谁翻译、谁调度、数据怎么变形、背压如何生效。
- checkpoint 维护与历史上下文拼接**不在本篇**，另开笔记。

## 涉及文件与源码位置

| 位置                                                  | 作用                                                                      |
| :---------------------------------------------------- | :------------------------------------------------------------------------ |
| `app/modules/chat/router.py`                          | `response_class=EventSourceResponse`、路由层 yield                        |
| `app/modules/chat/service.py`                         | `astream_events`、双层循环、SSE 打包                                      |
| `app/modules/chat/schemas.py`                         | `ChatRequest`；`ChatResponse` 是 Day06 5.3 演示期遗留，流式改造后无人引用 |
| `app/agents/node/insurance_advisor/graph.py`          | `create_agent` 返回 `CompiledStateGraph`                                  |
| `langgraph/stream/run_stream.py`                      | `GraphRunStream.messages: StreamChannel[ChatModelStream]`、pump 注释      |
| `langgraph/stream/stream_channel.py`                  | 队列、单消费者、caller-driven pump                                        |
| `langgraph/pregel/_messages.py`                       | `on_llm_new_token` → `_emit`                                              |
| `langchain_core/language_models/chat_model_stream.py` | `AsyncChatModelStream.text`、producer task                                |
| `课程资料/Day06` 5.1–5.4                              | SSE 格式、`ServerSentEvent`、改造 Service                                 |
