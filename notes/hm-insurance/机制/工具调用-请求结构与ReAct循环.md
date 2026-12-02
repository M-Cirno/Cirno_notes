---
title: "工具调用与 ReAct 循环"
date: 2026-11-26
description: "模型靠 API 的 `tools` 字段原生选工具，框架跑 ReAct 循环多次请求；工具的结果有两条出口——`return` 给模型、`writer()` 给前端。"
categories:
  - "安心保项目"
  - "机制"
tags:
  - "LangGraph"
  - "Python"
  - "Agent"
top: true
---

# 工具调用：请求结构、ReAct 循环、双出口

> 类型：机制讲解
> 日期：2026-11-26（原 2026-11-20 / 11-23）
> 一句话：模型靠 API 的 `tools` 字段原生选工具，框架跑 ReAct 循环多次请求；工具的结果有两条出口——`return` 给模型、`writer()` 给前端。
> 项目: hm-insurance
> 范围：工具在请求里长什么样、循环怎么转、结果怎么分流。流式通道怎么把事件送到浏览器，见 `流式-事件流与双流合并`（第 4 步生成）。
> 方法：结论来自本机实测（假模型拦请求 + 真实 API 抓 SSE + 读框架源码），不是凭文档记忆。

## 一、`tools` 与 `messages` 是平级字段

框架每次请求模型，工具定义**不是拼进 system prompt 的字符串**，而是走 API 原生字段。模型在训练时学会了"看到 tools 就输出结构化 tool_calls"，不需要提示词教它格式化。

![LLM 请求参数结构：messages 与 tools](./LLM请求参数结构.svg)

```json
{
  "model": "deepseek-chat",
  "messages": [
    /* Message 数组，按时间顺序 */
  ],
  "tools": [
    /* 工具的 JSON Schema 数组 */
  ],
  "tool_choice": "auto"
}
```

### messages 里都有哪些对象

| 对象                         | role      | 谁产生                  | 装什么                                                   | 为什么在                         |
| :--------------------------- | :-------- | :---------------------- | :------------------------------------------------------- | :------------------------------- |
| `SystemMessage`              | system    | 框架的 `system_prompt=` | SYSTEM_PROMPT（"你是安心保的智能保险顾问…"）             | 定角色与边界，每轮都在最前       |
| `HumanMessage`               | user      | 用户本轮输入            | "推荐医疗险，预算5000"                                   | 触发本轮对话                     |
| `AIMessage`（带 tool_calls） | assistant | **模型自己**            | `content` 文字 + `tool_calls` = [{name, args, id}]       | 模型说"我要调用 X"，参数已生成好 |
| `ToolMessage`                | tool      | **框架执行工具后**      | `content` = 工具 return 值；`tool_call_id` 对应上面的 id | 把结果喂回模型，它才能继续推理   |
| `AIMessage`（最终）          | assistant | 模型                    | 给用户的最终文字                                         | 本轮结束                         |

两个容易忽视的点：

- **一条 AIMessage 可以同时带 content 和 tool_calls**——不是"要么回复要么调用"。实测历史消息里 `content` 既有「好的，信息很清晰…我先帮你查询」也有 `tool_call` 项，模型边说边调。
- **assistant 的 tool_calls 后面必须跟齐对应的 ToolMessage**，否则 API 报 400——这就是那个 checkpoint 残缺 bug 的根源。`tool_call_id` 是配对凭据。

### schema 是怎么从函数长出来的

`@tool` 装饰器把函数转成 `{"type":"function","function":{name, description, parameters}}`。完整 schema 很长，需要时直接调 `tool.args_schema.model_json_schema()` 看，这里只记生成规则：

| 你写的代码                          | → schema 里的什么                                            |
| :---------------------------------- | :----------------------------------------------------------- |
| 函数 `__doc__`                      | `function.description`，完整保留包括 Args 段                 |
| 形参名 / 类型 / 默认值              | `parameters.properties` + `required`                         |
| Pydantic 模型嵌套                   | **递归展开**：plan → items → 每个字段                        |
| `Field(description=...)`            | 对应字段的 `description`                                     |
| `min_length / ge / default_factory` | `minLength / minimum / minItems / default`                   |
| `dict[str, Any]`                    | `type: object` + `additionalProperties: true`                |
| `Decimal \| None`                   | `anyOf: [number, string, null]`（JSON 无 Decimal，只能折中） |
| `runtime: ToolRuntime[...]`         | **完全不出现在 schema 里**                                   |

最后一行值得单独说：实测 `'runtime' in json.dumps(schema)` → `False`，但代码里 `runtime.context.user_id` 能拿到值。框架在调用工具时把注入参数偷偷塞了进去——**user_id 不靠模型传，所以模型无法伪造**。这是"身份从 context 注入"能成立的技术前提（决策 0005）。

## 二、一次交互 = 3 次模型请求

不是"一次调用"，也不是"3×工具数"。本例：Human → 模型(调 query) → 执行 query → 模型(调 save) → 执行 save → 模型(最终回复)。

![一次交互的请求与输出流程](./一次交互的请求与输出流程.svg)

| 轮次 | 模型看到什么                  | 模型输出                                                    | 框架动作                              |
| :--- | :---------------------------- | :---------------------------------------------------------- | :------------------------------------ |
| ①    | 系统提示 + 用户问题 + tools   | 文字「我先查一下」+ `tool_calls=[query_candidate_products]` | 执行 query → 产出 ToolMessage         |
| ②    | ①全部 + ToolMessage(产品列表) | 文字「给你推荐…」+ `tool_calls=[save_insurance_plan]`       | 执行 save → 产出 ToolMessage(plan_id) |
| ③    | ②全部 + ToolMessage(plan_id)  | 只有文字「保存成功」→ 无 tool_calls                         | 退出循环                              |

**为什么不能一次调用搞定**：存在数据依赖。save 的参数（产品 id、名称、保费）必须来自 query 的结果，模型在第 ① 轮还不知道有哪些产品。它必须走一步看一步——这就是 ReAct。

对照：问"你好"→ 不用工具 → **1 次**；问"今天天气"（只有查天气工具）→ **2 次**。次数 = 工具链深度 + 1。

## 三、框架怎么识别"在调工具"

**不是解析字符串，模型返回的就是结构化字段**：

```python
AIMessage(
    content="我先帮你查一下：",
    tool_calls=[{"name": "query_candidate_products",
                 "args": {"categories": ["medical"]},   # 已经是 dict
                 "id": "call_00_xxx"}]
)
```

流式阶段 `args` 是字符串分片（JSON 片段），合并后框架解析成 dict。**没有"识别关键字→切字符串→解析"这一步**——工具调用和普通回复是同一次响应的两个字段（`content` vs `tool_calls`）。

## 四、ReAct 循环就是一张图

![ReAct 图循环骨架](./ReAct图循环骨架.svg)

`create_agent` 内部构建的就是 LangGraph 图——两个节点 + 一个条件边：

```
START → model 节点 ──有 tool_calls──→ tools 节点 ──┐
            │                                      │
            └──无 tool_calls──→ END ←──────────────┘
```

- `model`：调 LLM，产出 AIMessage（可能带 tool_calls）
- 条件边：有 tool_calls → 走 `tools` 执行、产出 ToolMessage、写回状态、回到 `model`；无 → 结束
- 每绕一圈就是一次新的 LLM HTTP 请求；本项目绕 2 圈才退出

**退出条件是模型不再请求工具**，不是框架数调用次数。这是"达到目的后跳出"的机制。

## 五、流式 chunk：文字和工具调用是两种块

![流式 messages 实际内容与 v2/v3 通道对比](./流式messages实际内容.svg)

**chunk 怎么切由 DeepSeek 服务端决定**。框架只负责把每个原始 chunk 包成 `AIMessageChunk`，不决定切分。一次"文字 + 工具调用"响应的实测序列：

```
[1] AIMessageChunk  content='我先帮你查一下：'  .text=['我','先',...]  tool_calls=[]
[2] AIMessageChunk  content=''                .text=[]             tool_calls=[{name:'query',...}]
[3] AIMessageChunk  content=''                .text=[]             tool_call_chunks=[{args:'["medical"]}',...}]
[4] ToolMessage     content='[{"name":"测试产品"}]'  ← v2 路径才在 messages 里看到；v3 不在
[5] AIMessageChunk  content='查到结果了，这是推荐。'  .text=['查',...]
```

三个结论：

- **文字和工具调用是不同的 chunk**：`[1]` 只装文字，`[2][3]` 只装工具调用
- 工具调用 chunk 的 `content` 是空字符串——信息在 `tool_calls` 字段。**content 空不是被过滤，是它本来就没装文字**
- `.text` 属性只从 content 取文字，所以 `[2][3]` 的内层循环一次都不执行，前端收不到工具碎片

**三种形态的关系**：

| 形态             | 时机       | 结构                                         |
| :--------------- | :--------- | :------------------------------------------- |
| 原始 chunk       | 网络传输中 | DeepSeek 的 SSE 帧                           |
| `AIMessageChunk` | 流式消费时 | 一条条独立流过，content 与 tool_calls 分字段 |
| `AIMessage`      | 一轮结束后 | 所有 chunk **合并**成一条存 checkpoint       |

同一份数据的两种表示：chunk 是传输层，AIMessage 是存储层。

## 六、工具的两个出口：模型读 return，前端读 writer

`query_product_clause` 一个函数做四件事：

```python
@tool
async def query_product_clause(query: str, k: int, product_id: int) -> str:
    chunks = await retriever.retrieve(query, k, product_id)   # ① 检索
    if not chunks:
        return "没有查询到相关保险条款。"

    sources = {                                              # ② 编号
        f"ref-{i:03d}": {...} for i, chunk in enumerate(chunks, start=1)
    }

    writer = get_stream_writer()                             # ③ 旁路
    writer({"type": "additional_info", "data": sources})

    return json.dumps(sources, ensure_ascii=False)            # ④ 给模型
```

前两步是常规 RAG，后两步是引用溯源的核心——**同一个 `sources`，两条出口**。

![工具的两个出口](./工具两个出口.svg)

| 出口          | 变成        | 去哪        | 进上下文      |
| :------------ | :---------- | :---------- | :------------ |
| `return`      | ToolMessage | 模型        | ✅ 几千字全文 |
| `writer(...)` | custom 事件 | 前端（SSE） | ❌ 不进       |

### 为什么必须两个出口

模型能读 `return` 的 JSON，但它**只会输出自然语言**——不会把条款原文转述给前端。前端需要的是结构化映射（`ref-001` 对应哪条条款、在第几节）。三条替代路都不通：

| 做法                 | 问题                                                             |
| :------------------- | :--------------------------------------------------------------- |
| 让模型把来源写进回答 | 会编、会漏、格式每次不同；几千字原文塞不进回答                   |
| 让模型输出 JSON 块   | 输出不稳定，前端解析易崩，还污染正文                             |
| 前端读 ToolMessage   | v3 下 ToolMessage 不出现在 `stream.messages`；且那是给模型的消息 |

### 编号规则

模型要在回答里标 `[ref-001]`，得先有编号可用：`f"ref-{i:03d}"`。

| 设计        | 理由                                                 |
| :---------- | :--------------------------------------------------- |
| 前缀 `ref-` | 避免和正文里的普通数字（「180 天」「2.3.1 条」）混淆 |
| 补零到三位  | 位数统一，前端正则好匹配                             |
| 从 1 开始   | 符合阅读习惯，前端按出现顺序编号不会错位             |

字典形态里 `section_path` 是数组（父子块的章节链），前端可以拼成面包屑：

```python
{"ref-001": {"product_id": 8, "clause_name": "…条款.pdf",
             "section_path": ["5. 保险费的支付", "5.2 宽限期"],
             "content": "…自保险费约定支付日次日零时起60日为宽限期。"}}
```

### writer 的三个性质

**它不是返回值。** `writer(...)` 返回 `None`，它做的事是往当前图运行的 **custom 流**里推一条事件。

**只能在图内调用。** `get_stream_writer()` 从运行时上下文取 writer，脱离图直接 `await tool.ainvoke(...)` 会 `KeyError: '__pregel_runtime'`。

**写了不一定有人收。** 调 `astream_events` 时如果不传 `transformers=[CustomTransformer]`，custom 通道不会暴露，`stream.custom` 是空的，事件就丢了。

### 编号怎么被用起来

编号和 JSON 只是素材，模型得被提示词约束才会引用。系统提示词里有一条：

```
- 回答中的每个事实陈述必须紧跟[source_id]的引用标记。
  例如：这款产品的等待期为180天。[ref-001]
```

模型能看到工具返回的 JSON（键就是 `ref-001`），所以能学着标在事实后面。但前端此时**只知道有个 `ref-001` 字符串，不知道它是什么**——需要 service 侧把 custom 事件送到浏览器，再写进 State 供回放（见 state 篇第六节）。

## 七、工具即路由：docstring 就是提示词

推荐子图里没有单独的意图分类节点，也没有 `Intent` 枚举——三个工具就是三条路：

```
query_candidate_products  → 用户要推荐 / 按预算筛产品
query_product_clause      → 用户问某款产品的具体条款
save_insurance_plan       → 方案已确认，要落库
```

这和父图的意图路由是两套东西：父图用 `RouteResult` 做六选一分类（见 `入口分流` 篇），子图这里用工具选择做「下一动作」判断。前者选流程，后者选动作。

### 四种意图识别方案的取舍

| 方案             | 做法                                                            | 缺点                         | 适合               |
| :--------------- | :-------------------------------------------------------------- | :--------------------------- | :----------------- |
| 关键词 / 正则    | 命中「条款」「等待期」就查库                                    | 口语提问没有关键词，直接漏   | 意图极少、说法固定 |
| 分类模型         | 训练 BERT 之类的多分类器                                        | 要标注数据，意图变更要重训   | 意图封闭且稳定     |
| 路由 LLM         | 先问一次模型「该走哪个流程」                                    | 多一次调用，延迟翻倍         | 流程多、分支复杂   |
| **tool calling** | 工具 schema + docstring 进 prompt，模型自己决定调不调、传什么参 | 依赖模型能力，行为是概率性的 | 工具数量可控       |

选最后一个的理由：**工具的参数本身就是意图的一部分**。分类器只能回答「要不要查条款」，回答不了「查哪个产品的哪个词」。

### 模型在一次调用里做的三次判断

![意图识别的三个判断](./调优-03意图识别.svg)

| 判断           | 由什么决定                      | 例子                                             |
| :------------- | :------------------------------ | :----------------------------------------------- |
| ① 要不要调工具 | 工具 description 的「适用场景」 | 问「你好」不调；问「等待期」调                   |
| ② 调哪个产品   | 对话上下文里的指代              | 上一轮说了「尊享医疗」，这一轮「这个产品」就指它 |
| ③ 用什么词查   | `query` 参数的建议写法          | 「能保吗」→「承保范围 免责」                     |

### docstring 是提示词，不是注释

`@tool` 会把 docstring 原样塞进 `function.description`，所以它直接决定路由准确度。`query_product_clause` 的四句话各管一件事：

| docstring 内容                                                   | 作用                                  |
| :--------------------------------------------------------------- | :------------------------------------ |
| 「适用场景：保障范围、等待期、免责条款、理赔条件、续保规则」     | 划定边界，让模型知道什么该走这条路    |
| 「不要凭记忆回答条款问题，涉及条款时必须先调用本工具」           | 抑制「跳过工具直接答」的倾向          |
| 「query：建议用条款用语表述（如「等待期」「既往症 承保范围」）」 | 提高参数质量，直接影响召回            |
| 「k：通常取 3-5」                                                | 防止模型传一个大 k，把噪音灌进 prompt |

前两条管「路由对不对」，后两条管「参数好不好」。**改 docstring 就是在改意图识别的准确度**，比加一个分类器便宜得多。

### 实测：判断与重写是一起发生的

用户输入「得支气管炎和支原体肺炎能保吗」，模型实际传给工具的 `query`：

```
既往症 支气管炎 肺炎 承保范围 免责
```

三个动作同时完成：

| 动作         | 结果                            | 对哪一路有用               |
| :----------- | :------------------------------ | :------------------------- |
| 意图翻译     | 「能保吗」→「承保范围」「免责」 | 向量检索：与条款表述对齐   |
| 补全隐含概念 | 加上「既往症」                  | 向量检索：命中健康告知章节 |
| 保留实体词   | 支气管炎、肺炎                  | BM25：精确匹配病名         |

**工具调用不只是「选一个函数」，它还承担了 query 理解。** 直接拿原始问题检索，「能保吗」在条款里几乎不存在，在 BM25 里是纯噪音。

### 局限与兜底

| 局限             | 表现                                          | 兜底                                                            |
| :--------------- | :-------------------------------------------- | :-------------------------------------------------------------- |
| 模型可能不调工具 | 凭记忆答条款，答案看似合理但无出处            | 系统提示词第 4 条「必须先调用」；日志统计 tool_calls 为空的比例 |
| 产品指代不清     | 说「这个产品」但上下文没有，`product_id` 猜错 | 提示词要求信息不足先追问                                        |
| 参数不合理       | `k` 传 10、`query` 过于口语                   | docstring 给建议值；工具内可加校验                              |
| 没有硬约束       | 以上都是软提示，无法保证 100%                 | 工具内参数校验，或对回答做后置检查                              |

**要如实承认**：这套方案的可控性低于分类器——分类器能保证「只有 4 种输出」，tool calling 不能。换来的是开放性与零标注成本。三五个工具、意图边界清晰时，这笔交易划算；工具涨到十几个，就该考虑先做一层粗分类再进子图。

## 八、踩坑记录

1. **v2 与 v3 混用**：`astream(stream_mode="messages")` 里**会出现 ToolMessage**（`.text` 能流出工具 JSON 字符）；`astream_events(version="v3")` 的 `messages` 通道**只有模型输出**。早期把 v2 结论套到 v3 代码上，才有了"ToolMessage 被过滤"的错误说法——正确说法是"v3 通道根本不含 ToolMessage"。
2. **"一次调用"的歧义**：用户一次提问 ≠ 一次 LLM 调用，要说清"一次交互内部有 N 次模型请求"。
3. **重复保存假象**：实测数据库出现 3 条方案，是测试时重复发了 3 次请求，框架并无重复调用。但真实场景用户重复问同样问题，模型确实会每次重新保存——这是业务设计问题（该不该去重），不是框架 bug。
4. **AIMessage content 空的误解**：工具调用 chunk 的 content 空，是因为内容在 `tool_calls` 字段里。

## 相关

- 流式通道与双流合并：`流式-事件流与双流合并`（第 4 步生成）
- 引用怎么进 State：[state-字段与更新路径](./state-字段与更新路径.md)
- bug 记录《工具异常导致 checkpoint 消息残缺》：tool_calls 缺 ToolMessage 会导致后续 400
- 源码：`app/agents/node/insurance_advisor/tools.py`、`app/agents/node/insurance_advisor/prompts.py`
