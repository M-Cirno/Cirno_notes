---
title: "checkpoint 消息残缺"
date: 2026-11-18
description: "工具抛异常让整轮运行中断，assistant 的 tool_calls 已写入 checkpoint，对应的 tool 消息缺失，后续对话必然 400。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "PostgreSQL"
  - "LangGraph"
  - "Python"
  - "Agent"
top: true
---

# 工具异常导致 checkpoint 消息残缺：tool_calls 没有 tool 响应

> 类型：bug 记录
> 日期：2026-11-18
> 一句话：工具抛异常让整轮运行中断，assistant 的 tool_calls 已写入 checkpoint，对应的 tool 消息缺失，后续对话必然 400。
> 主技术: LangGraph
> 标签: LangGraph / ToolNode / checkpoint / ToolErrorMiddleware
> 记录类型: 项目bug记录
> 项目: hm-insurance

## 现象

修完 `users` 表缺失后重启服务，同一个会话再发消息，报错换成了：

```text
openai.BadRequestError: Error code: 400 -
An assistant message with 'tool_calls' must be followed by tool messages
responding to each 'tool_call_id'. (insufficient tool messages following
tool_calls message)
```

请求根本没进模型推理就被 DeepSeek 拒了。

## 原因

上一轮 `save_insurance_plan` 抛 `NoReferencedTableError` 时：

1. 模型已经决定调用工具，assistant 消息（带 `tool_calls`）被写进 checkpoint；
2. 工具执行抛异常，整轮运行中断；
3. 对应的 `ToolMessage`（`tool_call_id` 匹配的响应）永远没有写进去；
4. checkpoint 里留下 `assistant(tool_calls)` 后面直接断档的残缺历史；
5. 之后每次对话都把这段历史发给 DeepSeek，服务端校验消息序列 → 400。

关键点：**代码怎么改都救不回这个会话**，坏的是已经落盘的历史。`GET /messages` 看着正常，是因为读取接口不校验工具消息配对。

## 根因

`create_agent` 默认不处理工具异常。工具抛错就向上冒泡、中断本轮，而不是把错误变成一条 tool 消息返回给模型。

看 `init_insurance_agent()` 当时的写法：

```python
agent = create_agent(
    model=model,
    tools=[query_candidate_products, save_insurance_plan],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer,
    context_schema=InsuranceAgentContext,
)
```

没有 `middleware`，工具异常没有任何兜底。

## 修复

LangChain 自带 `ToolErrorMiddleware`：工具抛异常时，把返回的内容包装成 `ToolMessage(status="error")`，消息序列保持完整。

```python
from langchain.agents.middleware import ToolErrorMiddleware

def handle_tool_error(exc: Exception, request) -> str:
    logger.error(
        f"工具 {request.tool_call.get('name')} 执行失败: {exc}",
        exc_info=True,
    )
    return (
        f"工具 {request.tool_call.get('name')} 执行失败（{type(exc).__name__}）。"
        "请简要告知用户这次操作没有成功，不要编造成功结果；"
        "如果是数据保存类操作，可以询问用户是否重试。"
    )

agent = create_agent(
    ...,
    middleware=[ToolErrorMiddleware(handle_tool_error)],
)
```

几点说明：

- `on_error` 返回字符串才转成错误消息，返回 `None` 会继续向上抛（可按异常类型选择性地暴露）；
- 参数绑定/校验错误由 `ToolNode` 在上游处理，本来就会转成错误消息，不会走到这里；
- 中间件只管转换、不重试；需要重试要叠 `ToolRetryMiddleware`（放在内层）。

## 已经被污染的会话怎么办

checkpoint 表里有三类记录，都按 `thread_id` 关联：

| 表                  | 作用                 |
| :------------------ | :------------------- |
| `checkpoints`       | 每轮的状态快照       |
| `checkpoint_writes` | 节点写入的中间结果   |
| `checkpoint_blobs`  | 大对象（消息内容等） |

坏掉的会话有两个选择：

1. **前端新建会话**（推荐）：新 `thread_id` 没有残缺历史，零风险；
2. **清掉该 thread 的 checkpoint**：三个表按 `thread_id` 删除，会话本身还在列表里，但 Agent 的历史记忆清零。

## 结论

1. 工具是**错误边界**：工具内部的异常不应该让整轮图运行崩溃，而要转成数据（错误消息）交回模型；
2. SSE 长连接 + checkpoint 的组合下，一次工具失败会污染持久化历史，影响是**持续**的，不是一次性的；
3. 排查这类"改完还报错"时，先看错误类型有没有变——这次从 `NoReferencedTableError` 变成 400，说明前一个修复已生效，是新的独立问题。
