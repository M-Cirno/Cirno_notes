# 工具里写 custom 事件：引用编号与旁路传递

> 类型：设计讨论
> 日期：2026-11-23
> 一句话：`query_product_clause` 把检索结果编号后 return 给模型，同时用 `get_stream_writer()` 把同一份 sources 走 custom 旁路推给前端——模型读一份，前端读一份。
> 主技术: LangGraph / custom 通道
> 标签: tools.py / custom 事件 / 引用编号 / get_stream_writer
> 记录类型: 项目技术笔记
> 项目: hm-insurance
> 对应源文件：`app/agents/node/insurance_advisor/tools.py` → `query_product_clause`

## 一、这个函数做四件事

```python
@tool
async def query_product_clause(query: str, k: int, product_id: int) -> str:
    chunks = await retriever.retrieve(query, k, product_id)   # ① 检索
    if not chunks:
        return "没有查询到相关保险条款。"

    sources = {                                              # ② 编号
        f"ref-{i:03d}": {...}
        for i, chunk in enumerate(chunks, start=1)
    }

    writer = get_stream_writer()                             # ③ 旁路
    writer({"type": "additional_info", "data": sources})

    return json.dumps(sources, ensure_ascii=False)            # ④ 给模型
```

前两步是常规 RAG，后两步是引用溯源的核心——**同一个 `sources`，两条出口**。

### 编号规则怎么定

模型要在回答里标 `[ref-001]`，得先有编号可用：

```python
f"ref-{i:03d}"     # → ref-001、ref-002 ...
```

| 设计        | 理由                                                 |
| :---------- | :--------------------------------------------------- |
| 前缀 `ref-` | 避免和正文里的普通数字（「180 天」「2.3.1 条」）混淆 |
| 补零到三位  | 位数统一，前端正则好匹配；超过 999 条也不至于断裂    |
| 从 1 开始   | 符合人的阅读习惯，前端按出现顺序编号时不会错位       |

字典形态：

```python
{
  "ref-001": {
    "product_id": 8,
    "clause_name": "太保福有余2025终身寿险分红型条款.pdf",
    "section_path": ["5. 保险费的支付", "5.2 宽限期"],
    "content": "除另有约定外，分期支付保险费的……自保险费约定支付日次日零时起60日为宽限期。"
  }
}
```

`section_path` 是数组（父子块的章节链），前端渲染时可以拼成面包屑。

## 二、为什么需要两个出口

模型能读 `return` 的 JSON，但它**只会输出自然语言**——不会把条款原文转述给前端。而前端需要的是结构化映射（`ref-001` 对应哪条条款、在第几节）。

三条替代路都不通：

| 做法                 | 问题                                                             |
| :------------------- | :--------------------------------------------------------------- |
| 让模型把来源写进回答 | 会编、会漏、格式每次不同；几千字原文塞不进回答                   |
| 让模型输出 JSON 块   | 输出不稳定，前端解析易崩，还污染用户看到的正文                   |
| 前端读 ToolMessage   | v3 下 ToolMessage 不出现在 `stream.messages`；且那是给模型的消息 |

所以要多开一个出口：

![工具的两个出口](./工具两个出口.svg)

图 1　return 给模型，writer 给前端

| 出口          | 变成        | 去哪        | 进上下文      |
| :------------ | :---------- | :---------- | :------------ |
| `return`      | ToolMessage | 模型        | ✅ 几千字全文 |
| `writer(...)` | custom 事件 | 前端（SSE） | ❌ 不进       |

### writer 的三个性质

**它不是返回值。** `writer({"type": "additional_info", "data": sources})` 的返回值是 `None`，它做的事是往当前图运行的 **custom 流**里推一条事件。

**只能在图内调用。** `get_stream_writer()` 从 LangGraph 的运行时上下文取 writer，所以：

```python
await query_product_clause.ainvoke({"query": "等待期", "k": 3, "product_id": 8})
# KeyError: '__pregel_runtime'
```

脱离图直接调工具会报这个错，必须通过 `agent.astream_events(...)` 跑。

**写了不一定有人收。** 调用 `astream_events` 时如果不传 `transformers=[CustomTransformer]`，custom 通道不会暴露，`stream.custom` 是空的，写进去的事件就丢了。

### 模型侧怎么被约束着用编号

编号和 JSON 只是「素材」，模型得被提示词约束才会引用。`app/agents/node/insurance_advisor/prompts.py` 的系统提示词里有一条：

```
- 回答中的每个事实陈述必须紧跟[source_id]的引用标记。
  例如：这款产品的等待期为180天。[ref-001]
```

模型能看到工具返回的 JSON（键就是 `ref-001`），所以能学着把编号标在事实后面，正文里就出现：

```
等待期为 180 天，意外伤害无等待期。[ref-001]
```

但前端此时**只知道有个 `ref-001` 字符串，不知道它是什么**——需要 service 侧把 custom 事件送到浏览器，见 [custom 事件捕获与流合并](../modules/chat/custom事件捕获与流合并.md)。

## 相关

- 工具调用的完整链路（请求参数、ReAct 循环、chunk 形态）：[工具调用机制与流式消息](./工具调用机制与流式消息.md)
- 检索侧怎么拿到父块：[在线检索实现](../rag/在线检索实现.md)
