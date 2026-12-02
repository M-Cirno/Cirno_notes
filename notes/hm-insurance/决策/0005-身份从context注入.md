---
title: "0005 身份注入方式"
date: 2026-11-27
description: "`user_id` 只从 Header 进、经 Runtime 注入工具，模型既看不到也改不了。"
categories:
  - "安心保项目"
  - "决策"
tags:
  - "Python"
  - "RAG"
  - "Agent"
---

# 0005 身份从 context 注入，不走参数

> 状态：已采纳 · 2026-11-26
> 类型：决策记录
> code_refs：`app/modules/chat/router.py`、`app/agents/schemas.py`（`InsuranceAgentContext`）、`app/agents/node/enrollment/graph.py`
> 一句话：`user_id` 只从 Header 进、经 Runtime 注入工具，模型既看不到也改不了。

## 背景

所有操作都要知道「这是谁的数据」：查方案、出单、看保单。身份来源有三个候选：

| 来源                           | 问题                                                                                             |
| :----------------------------- | :----------------------------------------------------------------------------------------------- |
| 让模型在工具参数里传 `user_id` | 模型可以编一个，等于没有鉴权；提示词注入一句话就能越权                                           |
| 放在请求体里                   | `GET /chat-threads`、`DELETE` 没有 body，得为它们破例（改 POST 或另开 query 参数），规则立刻分裂 |
| 放在 HTTP Header               | 每个接口都能用，GET/DELETE 也成立                                                                |

## 选择

一条链路，三段职责：

```
前端 api.ts              统一带 x-user-id: 1（本期假登录）
   ↓
chat/router.py           user_id: Annotated[int, Header(alias="x-user-id")]
   ↓
ChatService              user_id 作为普通参数往下传
   ↓
graph 调用时              context={"user_id": user_id}
   ↓
InsuranceAgentContext    @dataclass(frozen=True)，context_schema 声明
   ↓
工具                       runtime: ToolRuntime[InsuranceAgentContext] → runtime.context.user_id
```

关键点：`runtime` 这个参数**不出现在工具的 JSON Schema 里**（实测 `'runtime' in json.dumps(schema)` → `False`），但函数里能取到值。框架在调用工具时注入，模型既不知道有这个东西，也没有字段可以填。

## 代价

| 代价                   | 说明                                                                               |
| :--------------------- | :--------------------------------------------------------------------------------- |
| **前端必须统一带头**   | 漏一个请求就 422；本期恒为 `1`，等于没有真实身份                                   |
| **`alias` 不能省**     | 不写 `alias="x-user-id"` 时 FastAPI 按参数名找 `user-id`，与前端不一致直接 422     |
| **换真实认证要改一层** | 从「Header 直接取 int」改成「依赖函数解析 token 产出 user_id」，业务层与仓储层不动 |

## 为什么这个代价可接受

身份是**横切关注点**，不是业务数据。`ChatRequest` 里只有 `thread_id` 和 `message`——那是「你要干什么」；「你是谁」每个接口都要用。放进 body 意味着五个 Schema 都要加字段，重复、易漏，业务模型里还混进鉴权信息。

更重要的是：一旦身份变成工具参数，安全边界就从「代码保证」退化成「提示词保证」。本项目所有不可逆操作（出单）都依赖这条边界，不能退。

## 什么情况下推翻

- 接入真实登录后，Header 换成 `Authorization: Bearer <token>`，由依赖函数解析——「注入而非传参」这条不变
- 如果出现跨用户场景（代理人替客户投保），需要两个身份（操作者 / 数据归属），那时 context 要扩成两个字段，且必须由服务端校验代理关系，不能靠模型传
