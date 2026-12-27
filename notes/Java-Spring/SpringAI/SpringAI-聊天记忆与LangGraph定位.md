---
title: "Spring AI 聊天记忆：Redis 实现与 LangGraph 定位"
date: 2026-12-23
description: "Spring AI 只定义 ChatMemory 接口，项目手写 RedisChatMemoryService + Msg 中间类型实现持久化；Message 是接口无法直接反序列化，故需扁平 POJO 转换；与 LangGraph 四张表（图状态快照）不是同一维度。"
categories:
  - "技术笔记"
  - "SpringAI"
tags:
  - "Java"
  - "SpringBoot"
  - "Agent"
  - "配置"
---

# Spring AI 聊天记忆：Redis 实现与 LangGraph 定位

> 类型：机制讲解
> 一句话：Spring AI 只定义 `ChatMemory` 接口、把存储实现交给应用；手写 Redis 实现 + Msg 中间类型是教学写法，与 LangGraph 四张表（图状态快照）不在一个维度。

## 结论

Spring AI 的记忆机制由 `MessageChatMemoryAdvisor` 在前置拦截取历史、后置拦截存本轮，存储本身由应用实现 `ChatMemory` 接口决定——框架默认实现 `InMemoryChatMemory` 才是内存 Map。项目选 Redis 是若依脚手架的顺势复用（登录态、验证码、缓存本就在 Redis），并非 Spring AI 规定；Redis 支持 RDB/AOF 持久化，配了重启不丢，但项目未配 `chat:memory:` 的持久化/TTL，确有丢失风险。

`Message` 是接口、无无参构造且子类字段各异，Jackson 无法直接反序列化，因此需一个扁平 POJO（`Msg`）存 `messageType + text + metadata`，读回按类型 `switch` 还原。这是 Java 接口多态序列化的通病，也是手写版复杂度的来源；Spring AI 1.1.2 已提供 `ChatMemoryRepository` + `MessageWindowChatMemory` 官方实现，不必手写。

## 机制拆解

### 实现链路

| 文件 | 角色 |
| :-- | :-- |
| `ChatController.java` | `/ai/chat?prompt=&chatId=`，先 `chatHistoryService.save(userId, chatId)` 登记会话，再 `chatClient.prompt().user(prompt).advisors(a -> a.param(ChatMemory.CONVERSATION_ID, chatId)).stream().content()` |
| `SpringAIConfig.java` | `deepSeekChatClient` 配 `defaultTools(NursingProjectTool)`、`defaultSystem(SystemConstants.prompt)`、`defaultAdvisors(SimpleLoggerAdvisor, MessageChatMemoryAdvisor.builder(redisChatMemoryService).build())` |
| `RedisChatMemoryService.java` | `implements ChatMemory`，实现 `add/get/clear`，key 前缀 `chat:memory:` |
| `Msg.java` | 中间 POJO，字段 `messageType / text / metadata / createTime`，`Msg(Message)` 构造加创建时间，`toMessage()` 按类型 switch 还原 |
| `ChatHistoryServiceImpl.java` | 会话索引用 `chat:history:{userId}` 的 Set 存 chatId，`getHistory` 排序返回，`delChatHistory` 从 Set 移除 |

`ChatHistoryController` 提供 `/ai/history`（列会话）、`/ai/history/{chatId}`（调 `redisChatMemoryService.get` 转 `MessageVO` 返回）、`DELETE /ai/history/{chatId}`（同时调 `delChatHistory` 和 `clear`）。

![聊天记忆存储链路](./SpringAI-聊天记忆存储链路.svg)

图 1　Advisor 前置取历史拼 prompt、后置写回；Redis 两套结构：List 存消息、Set 存会话索引

### 为什么用 Redis、重启会不会丢

Redis 不是纯内存数据库，支持 RDB 快照 + AOF 日志两种持久化，配了重启不丢。Spring AI 里记忆实现根本没规定用 Redis——框架只定义 `ChatMemory` 接口，默认实现 `InMemoryChatMemory` 才是纯内存 Map（一关就没）。项目选 Redis 是复用若依现成设施（`login_tokens:{uuid}`、验证码、缓存都在 Redis），不为记忆单独引一套数据库。

但项目资源配置里没看到针对 `chat:memory:` 的持久化或 TTL 设置，默认内存优先，Redis 宕机可能丢；也没有数据库那种按用户统计、审计追溯、长期留存的能力。对客服问答可接受，对需留痕业务不行。

### Msg 中间类型与手写版缺陷

`Message` 是接口，有 `UserMessage`/`AssistantMessage`/`SystemMessage` 等子类，字段各异（media、properties、metadata）且无无参构造。Jackson 反序列化接口时不知道还原成哪个子类，所以必须有个扁平 POJO（`Msg`）存 `messageType + text + metadata`，读回按 `messageType` 用 `switch` new 回对应子类。

但这一复杂度来自课程写法而非 Spring AI 必然：Spring AI 1.1.2 已提供 `ChatMemoryRepository` 抽象 + `MessageWindowChatMemory`，官方自带 JDBC、Redis 实现，正常用法是配一个 repository bean，不必手写 `Msg` 和 `add/get/clear`。手写 `RedisChatMemoryService implements ChatMemory` 是为了教学演示接口与 Advisor 拦截原理。

手写版有两个真实缺陷：

- **无窗口截断**：`get()` 用 `range(0, -1)` 取全部历史全塞进 prompt；官方 `MessageWindowChatMemory` 默认只留最近 N 条。会话一长 token 会爆、费用涨。
- **chatId 无归属校验**：`get(chatId)` 直接读 `chat:memory:{chatId}`，不验证属于当前登录用户；`chat:history:{userId}` 的 Set 只用于列会话，读取时没做交叉校验，理论上知道别人 chatId 就能读其对话。

### 与 LangGraph 四张表的定位区别

| | 本项目（Spring AI 对话记忆） | LangGraph 四张表（Checkpointer） |
| :-- | :-- | :-- |
| 存什么 | 聊天消息列表（user/assistant 文本） | 图执行的完整状态快照（各 channel 值 + 待写入记录） |
| 解决什么 | 让模型记得前文，拼进下一次 prompt | 断点续跑、中断恢复、时间旅行、分支回滚、人机协同 |
| 表结构 | 无业务表，仅两个 Redis 结构：List 存消息、Set 存会话索引 | `checkpoint_migrations` / `checkpoints` / `checkpoint_blobs` / `checkpoint_writes` |
| 定位 | 对话上下文 | 工作流状态持久化引擎 |

LangGraph 四张表不是聊天记录表：`checkpoints` 存快照主表、`checkpoint_blobs` 存各 channel 序列化值、`checkpoint_writes` 存待应用写入、`checkpoint_migrations` 存 schema 版本（见 [Checkpointer 四张表与保存时机](../../hm-insurance/机制/checkpointer-四张表与保存时机.md)）。它服务的是"图跑到一半停了怎么从原状态继续、怎么回退到历史节点"，和"把最近几条对话塞给大模型"是两码事。

在图上编排复杂 AI 工作流、要状态回放/中断恢复这件事上，LangGraph checkpointer 是降维打击；在若依这类 Java 业务系统里快速接客服问答、复用已有 Redis 这件事上，Spring AI 这套够用且接入成本最低。项目选它的真实动机是教学 + 最小打通（教程第 03 章演示 ChatClient、Advisor、Tool Calling、ChatMemory、流式输出），不是生产级对话系统。佐证是 `ChatController.chat` 里 `chatHistoryService.save` 每次请求幂等登记、chatId 由前端生成传入，`ChatHistoryController` 四五个接口全围绕 Redis 两个 key 手写，没有一张业务表、没有一个 Mapper——与若依其他模块清一色 MySQL 三层形成鲜明对比。

## 相关

- [Spring AI 的 RAG 解耦、Advisor 执行流程与检索机制](./SpringAI-RAG与Advisor执行流程.md)：同项目的 Advisor 职责链与工具循环边界
- [星海智伴智能客服架构选型](../../星海智伴-项目/决策/0001-智能客服架构选型.md)：会话记忆选 Redis 的架构决策背景
