---
title: 保险项目面试
article: false
tags:
  - "Python"
  - "RAG"
  - "Agent"
---

## 重中之重!!!核心面试题：父子图架构与保险推荐RAG

本文按面试来自 Day09《保险顾问RAG》与 Day11《优化保险顾问Agent》两份课堂文档。标注【可补充】的内容是文档未覆盖、面试时可按通用工程思路补充的话术，不代表项目已经实现；文档原文有的内容均按原文口径表述。

> **阅读说明（2026-11-27 扩充）**：原文件 15 道题已按主题拆成三个分册并补充到 30 道，每道题配一张 A 版风格示意图。课堂文档口径与项目后续实现有差异的地方，用【项目现状】单独标出，不改写原文。
>
> | 分册                             | 主题                                       | 题号 |
> | :------------------------------- | :----------------------------------------- | :--- |
> | [架构篇](./01-架构篇.md)         | 父子图设计、状态流转、意图守卫、投保边界   | 1–10 |
> | [RAG 篇](./02-RAG篇.md)          | 检索链路、入库流水线、切分与映射、效果评估 | 1–11 |
> | [工程细节篇](./03-工程细节篇.md) | interrupt、流式、引用溯源、异常降级、性能  | 1–9  |
>
> 配图源文件在 `./配图/`，由 `generate.py` 按统一风格生成；图注格式统一为「图 N　说明」。

---

## 开场：项目与业务背景

项目是保险商城"安心保"的智能客服，后端服务叫 `agent-service`，技术栈是 Python + FastAPI。用户在某款产品页面上聊天，可能问保障责任、等待期、免责条款这类条款问题，也可能要保险推荐，或者走投保、理赔流程。

这里有两个绕不开的业务问题。第一，保险条款是跨几十页的复杂 PDF，大量内容是复杂表格，大模型自身训练数据里并没有这些产品条款，直接问一定会出现幻觉，所以必须上 RAG，先把条款查出来再组织答案。第二，客服要做的事情很多——闲聊、咨询、推荐、理赔、转人工，所有职责塞进一个 Agent 不现实，所以后面拆成了父子图。

> 一句话：这是一个 FastAPI 后端的保险智能客服，条款问答靠 RAG，多职责对话靠父子图编排。

---

## 业务设计：为什么拆成父子图

先盘业务能力：闲聊、产品咨询、保险组合推荐、产品投保、理赔咨询、人工兜底。每个流程都很复杂，理论上都该由独立智能体完成。为降低复杂度，职责简化成五类意图：`chitchat`（闲聊）、`recommendation_plan`（保险方案咨询和推荐）、`claim`（理赔咨询）、`human_handoff`（转人工）、`fallback`（意图无法识别）。

拆法是父图只做意图识别和工作流编排，具体业务交给不同的子 Agent 或子图。父图节点有 `route`（意图路由）、`chitchat`、`recommendation_plan`、`claim`、`human_handoff`、`fallback`；边是 `START → route`，各业务节点 → `END`，`route` 节点通过 `Command.goto` 做条件跳转。

这么拆的原因：职责隔离，每个子流程独立演进；各流程复杂、提示词和工具各不相同，放一起会让主图臃肿；意图识别逻辑单独抽到 `intent_router` 模块，主图里不写臃肿代码。落地范围上，项目先接入闲聊和保险顾问两个子 Agent，理赔 `claim` 是占位节点、留作作业，投保和理赔在文档里都是占位。

【项目现状】课堂文档之后，投保链路已补齐：`enrollment` 做成确定性子图（七个节点、不挂工具），出单只作为 service 方法、不注册成工具。详见架构篇第 8、10 题。

---

## 技术选型

- **LangGraph**：父图编排、`Command` 条件跳转、子图挂载、checkpointer 会话快照。

- **Milvus**：向量库，dense + sparse 双路检索；reranker 与 ranker 在 `langchain-milvus` 里二选一，项目走 `gte-rerank-v2`。

- **嵌入**：入库脚本和 Notebook 用 Ollama 本地 `qwen3-embedding:0.6b`，`dimensions=1024`；模块初始化改用 DashScope `text-embedding-v4`，没写维度。两处口径不一致，面试时如实说，不要掩盖。

- **重排**：`gte-rerank-v2`，阿里云，Milvus `FunctionType.RERANK` 自定义函数；密钥在 `deploy/milvus/user.yaml`，不在客户端 `.env`。

- **PDF 解析**：MinerU Precision 模式提取 Markdown，再交大模型优化 Markdown 标题层级与结构。

- **PostgreSQL**：存父块，同时作为 checkpointer 持久化会话快照。

- **接口层**：FastAPI + SSE 流式输出；对话模型用 DeepSeek，关闭 thinking。

---

## 技术实现（摘要）

### 父图意图识别

路由模型用 `with_structured_output(RouteResult)` 强制结构化返回，`RouteResult` 有 `intent`（五值 Literal）和 `reason` 两个字段。识别分两层：先用正则识别寒暄（greeting / thanks / goodbye），命中直接返回固定短句、不进 LLM；非寒暄才走模型分类。模型异常时降级到 fallback。

上下文拼装：State 里有 `messages`、`previous_workflow`、`active_workflow`。从消息列表取最近一条用户提问和最近一条有效 AI 回复（跳过带 `tool_calls` 的 AI 消息），拼成"上轮对话工作流 + 上轮对话AI回复"的 context，连同本轮消息发给模型。

命中寒暄时，route 节点把固定回复写回 `messages`、把 `active_workflow` 记为 `chitchat`，不带 `goto`，直接到 END；正常分支返回 `Command(update={previous_workflow, active_workflow}, goto=intent)`，同时写回 State 并跳转。

### 闲聊子图

闲聊子图是 `ChitChatAgent`，注册名 `chitchat`。系统提示词约束：只处理与保险无关的普通聊天，回复友好自然、最多两句话；不假装有个人经历、情感、实时信息或外部能力；不回答医疗、法律、投资等高风险专业建议；每次回复自然引导回保险产品、投保或理赔；超出能力范围如实说明。

轮次保护：`MAX_CHITCHAT_COUNT = 3`。从 State 取 `chitchat_count`；上一轮不是闲聊就清零；达到 3 轮不再调模型，返回固定收尾话术；否则把系统提示词加全量历史消息交给模型，回复后计数 +1 写回 State。

### 保险顾问子图

保险顾问子 Agent 就是原来的 `insurance_advisor`，本身是 `create_agent()` 生成的 Graph，可以直接挂成父图节点，编译时声明 `checkpointer=True` 继承父图检查点。课堂文档挂三个工具：`query_candidate_products`、`query_product_clause`、`save_insurance_plan`。

【项目现状】工具已扩展到四个：新增 `calculate_premium`，且它收 `product_name` 而非 `product_id`——曾有模型把「达尔文12号」猜成 `id=12`（学平险）算出 240 元的真实事故。见 RAG 篇第 11 题。

提示词约束：信息不足先追问用户基本信息形成画像；先查候选产品、按画像推荐组合；条款问题必须先调 `query_product_clause` 再回答；回答必须基于检索条款，不编造；每个事实陈述紧跟 `[ref-001]` 引用标记。

方案保存前用 `interrupt` 暂停，把方案交用户确认；确认后再 `Command(resume=decision)` 继续执行。

### RAG 链路

离线 `ingest` 四步：`_parse_and_optimize`（MinerU 解析 + 大模型优化 Markdown）→ `_chunk`（切父子块）→ `_save_child_chunks`（子块入 Milvus）→ `_save_parent_chunks`（父块入 PostgreSQL）。子块负责检索，父块负责补完整上下文，靠 `parent_id` 关联。

在线走 Agentic 模式：检索封装成工具，由模型自主判断是否检索、怎么检索，而不是不管问什么都先检索。

检索过程：Milvus 两路召回（dense 语义 + sparse BM25 中文分词）→ reranker 统一打分融合排序 → `product_id` 过滤 → 按 `parent_id` 回查 PostgreSQL 父块 → 按召回顺序重排后拼成条款文本。

【项目现状】原表述「RRF 融合后再挂 rerank 二次精排」与代码不符：`reranker` 和 `ranker`（RRF / WeightedRanker）在 `langchain-milvus` 里二选一。见 RAG 篇第 7 题。

引用与流式：召回片段从 `ref-001` 起编号，工具内 `get_stream_writer()` 写 custom 事件 `additional_info`；`astream_events` v3 事件按 namespace 冒泡到父图；流结束后把 `additional_info` 按最终 AI 消息 id 回写 State。

### 状态与会话持久化

State 字段：`messages`（跨工作流共享）、`previous_workflow`、`active_workflow`、`chitchat_count`（NotRequired）、`additional_info`（带 reducer，按 AI 消息 id 合并引用字典）。

主图用 `AsyncPostgresSaver` 持久化快照；同一 `thread_id` 下父子图共用 thread_id，靠 `checkpoint_ns` 隔离各自快照；子图不接收主 checkpointer 实例，`checkpointer=True` 运行时自动继承父图检查点。

---

## 踩过的坑与解决方案

- **条款 PDF 解析丢标题**：超大表格跨数十页、标题藏在表格第二列，MinerU 解析后标题结构丢失；再用大模型优化 Markdown，提示词只允许修标题层级、编号、段落结构，明确"不要修改保险条款"。

- **跨产品串召回**：同类重疾险都有等待期、免责条款，语义接近会一起召回，模型拿到互相矛盾的数字；子块带 `product_id`，检索时按产品过滤。

- **重复入库**：同一产品可能被重复处理；保存前先按 `product_id` 删旧数据再批量新增。Milvus 先 `delete` 再 `add_documents`；PostgreSQL 在同一 Session、同一事务里 `delete_by_product_id` + `add_all`。

- **DB 查询不保序**：`list_by_ids` 返回顺序不保证，按 `parent_ids` 召回顺序重排父块列表，保留相关性顺序。

- **DeepSeek 偶发不调用**：结构化输出返回 None，重试一次。

- **意图识别异常**：`except` 后记录日志，返回 `RouteResult(intent="fallback")`。

- **引用刷新丢失**：custom 事件不自动进 State，历史快照查不到 `additional_info`；流结束后手动 `aupdate_state` 回写，历史读取再按消息 id 回填。

- **v3 流式拿不到子图消息**：`stream.messages` 只能处理父图消息；推荐方案是不用官方 messages 投影，自定义按 `event.method` 分派，主图、子图事件统一处理。

- **闲聊刷爆模型调用**：3 轮封顶，超限回固定话术；上一轮非闲聊则重置计数。

- **rerank 401**：密钥在 `deploy/milvus/user.yaml`，不是客户端 `.env`；配错位置就报 Missing DashScope API Key。

索引类型、相似度度量、召回率与答案忠实度评测等指标，文档未展开，面试时按【可补充】口径回答；扩充版已在 RAG 篇第 9、10 题给出可落地的评估方案。

---

## 扩充说明

本次补充围绕八个方向：架构设计、知识组织、检索召回、推荐逻辑、效果评估、性能优化、异常排查、真实业务追问。共 30 道题，每道题配一张与题意对应的示意图。

课堂原文与项目实现有出入的地方，统一用【项目现状】标出，不改写原文口径。这些差异主要是后续迭代造成的：投保链路补齐、工具从三个变四个、RRF 与 reranker 的二选一关系、效果评估仍无标注集。

配图风格按笔记规范 §6 的 A 版：米白底、整块浅色填充分区、13px 紫色标题、9–10px 正文。图源可修改 `./配图/generate.py` 后重新生成。
