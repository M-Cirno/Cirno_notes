---
title: "interrupt 的暂停与恢复"
date: 2026-11-24
description: "`interrupt()` 不是返回值，是让节点函数卡在那一行的暂停键；`Command(resume=...)` 让那一行「返回一个值」，然后从下一行继续——不是重跑节点，不是重新问模型。"
categories:
  - "安心保项目"
  - "机制"
tags:
  - "LangGraph"
  - "Python"
  - "Agent"
---

# interrupt 的重放语义：停在哪，resume 怎么续

> 类型：机制讲解
> 日期：2026-11-24
> 一句话：`interrupt()` 不是返回值，是让节点函数卡在那一行的暂停键；`Command(resume=...)` 让那一行「返回一个值」，然后从下一行继续——不是重跑节点，不是重新问模型。
> 范围：只讲中断的语义与恢复路径；断点存在哪张表、什么时候存，见 [checkpointer 篇](./checkpointer-四张表与保存时机.md)。
> 项目: hm-insurance

## 一、停在哪一行，怎么续

项目里中断挂在 `save_insurance_plan` **工具函数内部**：

```python
decision = interrupt({                      # ← ① 执行到这里，函数卡住
    "plan": plan.model_dump(mode="json"),
    "confirm_info": "是否确认保存这份保险推荐方案？",
    "action": ["approve", "reject"],
})
if decision.get("action") != "approve":     # ← ② 此刻根本没执行
    return {"message": f"用户取消保存..."}
...
plan_id = await service.create_plan(...)    # ← ③ 更没执行
return {"plan_id": plan_id}                 # ← ④ 没有 return
```

### 暂停时发生三件事

1. LangGraph 把「执行到哪一行了 + 中断数据」写进 Checkpointer——这就是"记住断点"（落在哪个 channel、哪张表，见 [checkpointer 篇](./checkpointer-四张表与保存时机.md)）
2. **整个 run 结束**，控制权回到 `chat_stream`，所以 `stream.interrupts()` 读得到中断
3. 工具函数**没有 return**，这一轮没有 ToolMessage，模型还在等工具结果

![中断与恢复](./中断与恢复机制.svg)

图 1　暂停点、resume 续跑路径、以及普通消息的后果

### resume 是「那一行返回一个值」

用户点确认后，前端传 `decision`，Service 里按有没有 `decision` 选择输入：

```python
if request.decision:
    _input = Command(resume=request.decision)
else:
    _input = {"messages": [HumanMessage(content=request.message)]}
```

`Command(resume=...)` 的效果：

> 从 Checkpointer 找到断点 → 第 ① 行的 `interrupt()` 这次**返回一个值**（就是 `request.decision`）→ 执行 ②③④。

**不是重跑节点，不是重新问模型**——是接着那一行往下走。函数的局部变量（`plan`、`runtime`）都还在，因为函数栈被完整保存了。

### 拒绝也必须 return

```python
if decision.get("action") != "approve":
    return {"message": f"用户取消保存保险方案, 原因:{decision.get('reject_reason')}"}
```

点「拒绝」时：`interrupt()` 返回 `{"action": "reject", ...}` → 条件成立直接 return → **没走到 `create_plan`，不落库** → 这个 return 变成 ToolMessage 回填给模型 → 模型生成"好的，已取消保存"。

这里必须 `return`。如果抛异常或什么都不返回，这个 tool_call 就没有 ToolMessage——正是「下一轮请求 400」那个 bug。

## 二、状态会在哪里被悄悄弄脏

有个反直觉的实测：**断点还在的时候，直接发一条普通消息，不报错**。

最小实验（InMemorySaver + 一个 interrupt 节点）的结果：

```
第 1 轮 保存        → interrupt #1 挂起
第 2 轮 继续聊别的   → 不报错，节点重新执行，messages 变成：
                       [human('保存'), human('继续聊别的')]
                       又触发 interrupt #2（id 变了）
最后 get_state:
  interrupts = (Interrupt(id='d996...'),)   ← 只有最新的，旧的被覆盖
  messages = [('human','保存'), ('human','继续聊别的')]   ← 两条连续 human，没有 AI 回复
```

三个后果：

| 后果                    | 说明                                                                                         |
| :---------------------- | :------------------------------------------------------------------------------------------- |
| **旧确认框消失**        | 断点 id 变了，`get_state` 只看最新一个；用户以为"发了新消息那个确认就没了"，其实方案仍未落库 |
| **messages 结构被污染** | 两条连续 HumanMessage，没有 AI 回复夹在中间，下轮意图识别看到会困惑                          |
| **节点重跑**            | `interrupt()` 之前的逻辑全部重执行——当前项目里意味着又调一次模型、又检索一次条款             |

**这类问题不报错，只是状态慢慢变脏**——父子图调试困难的典型：不是崩溃，是静默污染。

**正确做法**：前端在有待确认方案时**禁用输入框**，只显示确认/拒绝两个按钮，从源头杜绝发普通消息。

## 三、断点能活多久，该挂在哪

**刷新页面不影响，只要 `thread_id` 不变。** 断点存在 Checkpointer 里，跟页面没关系：

```python
g.get_state(cfg).interrupts   # (Interrupt(value={'q': '确认吗?'}, ...),)
```

刷新后前端用同一个 `thread_id` 发 `GET /messages`，后端能读到 pending interrupt。LangGraph 一直等 `Command(resume=...)`——不 resume，`interrupt()` 那行永远不返回，方案永远不落库。

**但不能把 interrupt 放到 router 开头。** 有人会想「既然要确认，不如每次对话开头就问」，不行：

1. **每次消息都会弹确认框**——包括「你好」，用户第一次对话就被拦住，什么业务都办不了
2. **router 没准备消费 resume 的返回值**——resume 后 `interrupt()` 返回的值得有人接，而 router 的语义是"判断意图"，不该关心"确认"这种业务

**设计原则：谁需要确认，谁挂起。** 所以 interrupt 在 `save_insurance_plan` 工具里是对的。

## 四、和「tool_calls 缺 ToolMessage」的关系

之前踩过一个 bug：`tool_calls` 没有对应 `ToolMessage` 会导致下一轮请求 400。

interrupt 暂停时工具没有 return，本质上也是「这个 tool_call 还没拿到 ToolMessage」。区别在于：

| 情况               | 性质     | 能否恢复          |
| :----------------- | :------- | :---------------- |
| 工具抛异常且没兜底 | 永久残缺 | ❌ 必崩，400      |
| interrupt 挂起     | 暂时残缺 | ✅ 等 resume 补上 |

两者在 Checkpointer 里的表现一样，所以框架对 resume 的处理才那么严格。

## 相关

- 跨轮状态：[state-字段与更新路径](./state-字段与更新路径.md)
- 核心顿悟：[父子图的两层结构](./父子图的两层结构.md)
- 源码：`app/agents/node/insurance_advisor/tools.py` 的 `save_insurance_plan`、`app/modules/chat/service.py` 的 `chat_stream`
