---
title: "Spring AI 的 RAG 解耦、Advisor 执行流程与检索机制"
date: 2026-12-23
description: "RAG 与知识库 CRUD 只共享 VectorStore Bean；Advisor 链在 ChatModel 调用最外层前后各走一遍，真正循环的是模型请求与工具执行；QuestionAnswerAdvisor 默认原样取用户问题向量检索，无 LLM 判断。"
categories:
  - "技术笔记"
  - "SpringAI"
tags:
  - "Java"
  - "SpringBoot"
  - "RAG"
  - "Agent"
---

# Spring AI 的 RAG 解耦、Advisor 执行流程与检索机制

> 类型：机制讲解
> 一句话：Advisor 链包在 ChatModel 调用最外层、整次对话前后各走一遍，工具循环在模型内部；QuestionAnswerAdvisor 默认原样取用户问题检索，无 LLM 参与检索决策。

## 结论

RAG 问答与知识库 CRUD 基本解耦，只共享 `VectorStore` 一个 Bean：知识库侧写向量、RAG 侧通过 `QuestionAnswerAdvisor` 读向量，彼此不 import 对方的类，但靠 MySQL 记录 `remark` 字段存的 `documentIds` 形成删除时的隐藏耦合。Advisor 链是 around 拦截的有序职责链，包在 `ChatModel` 调用最外层，**整次对话前后各走一遍、不进工具循环**；真正循环的是模型返回 `tool_call` → 执行工具 → 回填 `ToolResponseMessage` → 再调模型。检索词来自默认 `DefaultQueryTransformer` 原样取 `userText()`，不判断要不要检索、不改写查询词、不解决多轮指代，LLM 只在检索完成后调一次。

## 机制拆解

### 实现现状

| 文件 | 角色 |
| :-- | :-- |
| `SpringAIConfig.java` | `deepSeekChatClient` 配 `defaultTools(NursingProjectTool)`、`defaultSystem(SystemConstants.prompt)`、`defaultAdvisors(SimpleLoggerAdvisor, MessageChatMemoryAdvisor, QuestionAnswerAdvisor)`；`QuestionAnswerAdvisor` 用 `SearchRequest(similarityThreshold=0.7, topK=10)`；另有 `TokenTextSplitter(chunkSize=500)` |
| `RedisVectorConfig.java` | `VectorStore` Bean = `RedisVectorStore`（Redis Stack，index `spring-ai-index`，prefix `doc:`，`initializeSchema=true`，`TokenCountBatchingStrategy`），依赖 `JedisPooled("192.168.100.168", 6378)` + `EmbeddingModel` |
| `KnowledgeBaseController.java` / `KnowledgeBaseServiceImpl.java` | 知识库 CRUD + `/upload`（存 OSS 返回 `https://{bucket}.{endpoint}/{objectName}`）；新增时 `PagePdfDocumentReader` 按页读 → `TextSplitter` 分块 → 每块 metadata 加 filename → 每 10 条 `vectorStore.add(batch)`，块 id 列表存进 `remark`；删除时按 `remark` 的 ids 调 `vectorStore.delete(ids)` + 删 OSS + 删 MySQL |
| `SystemConstants.java` | prompt 含"如果需要查询护理项目时，要调用 find_project_tool 工具" |
| `NursingProjectTool.java` | 唯一工具 `@Tool(name="find_project_tool") findAllProjectVo()` |
| `xhzb_ui/.../knowledgeBase/index.vue` | `handlePreview` = `window.open(url, '_blank')`，`url` 取自 `row.documentUrl`（OSS 外链） |

### RAG 与知识库 CRUD 的解耦与接缝

两者只共享 `VectorStore` Bean：知识库侧 `vectorStore.add/delete`（写），RAG 侧通过 `QuestionAnswerAdvisor` 检索（读），彼此不 import 对方的类。但有一处隐藏耦合：`KnowledgeBaseServiceImpl.deleteKnowledgeBaseById` 靠 MySQL 记录 `remark` 字段存的 `documentIds`（JSON 数组）去 `vectorStore.delete(ids)`，为删文档时同步清向量做冗余关联。另外 `updateKnowledgeBase` 只改 MySQL 不动向量库，所以修改知识库记录不会同步更新已向量化内容。

与之前 LangGraph 做法的差别在于 RAG 挂载位置：本项目把 `QuestionAnswerAdvisor` 织入 ChatClient、每轮强制前置执行，且只有纯向量相似度（无混合检索、无重排）；LangGraph 做法是把 RAG 封装成 tool，由 agent 在图循环里自主决定调不调。

### Advisor 边界与工具循环

Advisor 链包在 `ChatModel` 调用的最外层，整次对话只走一遍（前置一次、后置一次），**不在工具循环里**。真正循环的是 `ChatModel` 内部的"模型请求 ↔ 工具执行"：模型返回 `tool_call` → 执行 `@Tool` → 回填 `ToolResponseMessage` → 再调模型，直到不再要工具才输出最终回答。

因此 RAG 上下文与历史只在进入循环前注入 1 次，循环内累加的是 `tool_call` 和工具回填消息，不重新触发检索。由此带出一个结构性差别：若模型在工具循环里才意识到需要知识库内容，Advisor 已跑完，检索结果不会补进来——这正是"Advisor 式 RAG"相比"把 RAG 做成工具让 agent 按需调"的差别。

![工具循环与Advisor边界](./SpringAI-工具循环与Advisor边界.svg)

图 1　Advisor 链在外层整次调用前后各 1 遍；红色闭合回路是 ChatModel 内部的模型↔工具循环

Advisor 扩展点有三层：自定义 `Advisor`（改 prompt/后处理）、实现 `ChatMemory`（换记忆存储，见 [Spring AI 聊天记忆](./SpringAI-聊天记忆与LangGraph定位.md)）、实现 `VectorStore`（换向量库）。

### 检索词怎么来、无 LLM 判断

"Advisor 只走一遍"指单次请求内不随工具循环重复执行，不是整个会话只检索一次；**每一轮用户输入都会触发一次 Advisor 前置检索，检索的是当轮用户原话**。

`QuestionAnswerAdvisor` 未配 `queryTransformer`，走默认 `DefaultQueryTransformer`——直接取 `advisedRequest.userText()` 原样作为检索 query，embedding 后 `RedisVectorStore.similaritySearch`（topK=10、阈值 0.7），命中文档拼成 `context` 注入 prompt，之后才第一次调用 DeepSeek。三个"要不要"都不做：不判断要不要检索（"你好"也检索 10 条）、不改写查询词（多轮指代"它多少钱"直接拿原话搜）、不决定检索策略（固定纯向量，无关键词无重排）。LLM 只在检索完成后调一次生成回答，不参与检索决策。

![Advisor检索无LLM判断](./SpringAI-Advisor检索无LLM判断.svg)

图 2　原话经默认 QueryTransformer 原样向量化检索，LLM 只在最后出现一次

作为生产级 RAG 这套确实简陋，等于最朴素的"query 向量化 → topK → 塞 prompt"；但简陋来自"项目没配"而非"框架做不到"，Spring AI 提供了对应扩展点：

| 想要的能力 | Spring AI 扩展点 |
| :-- | :-- |
| LLM 改写查询、解决多轮指代 | 自定义 `QueryTransformer`（或 `RewriteQueryTransformer`/`CompressionQueryTransformer`） |
| 按需检索 | 把 RAG 做成 `@Tool`，或换 `RetrievalAugmentationAdvisor` 编排 |
| 混合检索 + 重排 | 自定义 `VectorStore` 实现融合，或加 DocumentPostProcessor 重排 |

`QuestionAnswerAdvisor` 是开箱即用的最简版，一行 `builder(vectorStore).build()` 就能跑，代价是灵活性低——与教程第 03 章"最小打通、演示核心抽象"的定位一致。

### 文件预览为何不调接口

`handlePreview` 直接 `window.open(row.documentUrl, '_blank')` 打开阿里云 OSS 外链：上传时 `OSSAliyunFileStorageService.store` 返回 `https://{bucket}.{endpoint}/{objectName}`，前端存进 `documentUrl` 随记录写库，点预览时浏览器直连 OSS 发 GET，PDF 在内置查看器打开、下载也从 OSS 拉，全程不经过后端。`KnowledgeBaseController` 只有 `/upload` 和 CRUD，没有 download 端点。隐含前提是 OSS bucket/文件公网可读，用公开读换掉了接口鉴权；另外 `el-upload` 限制 2MB 但提示文案写 10MB，对不上。

## 相关

- [Spring AI 聊天记忆：Redis 实现与 LangGraph 定位](./SpringAI-聊天记忆与LangGraph定位.md)：同项目的 Advisor 记忆拦截
- [星海智伴智能客服架构选型](../../星海智伴-项目/决策/0001-智能客服架构选型.md)：RAG 挂载位置、Redis Stack 选型与 OSS 冗余存储的架构决策
