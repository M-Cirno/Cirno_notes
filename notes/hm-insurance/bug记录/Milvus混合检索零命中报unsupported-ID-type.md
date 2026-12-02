---
title: "混合检索单路 0 命中"
date: 2026-11-23
description: "BM25 路 0 命中时 `hybrid_search` 在融合阶段抛 `code=5 unsupported ID type`，单路检索都正常；修法是捕获该错误后降级为 dense 单路。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "Milvus"
  - "Python"
  - "混合检索"
  - "重排"
top: true
---

# Milvus 3.0：混合检索某一路 0 命中时报 unsupported ID type

> 类型：bug 记录
> 日期：2026-11-23
> 一句话：BM25 路 0 命中时 `hybrid_search` 在融合阶段抛 `code=5 unsupported ID type`，单路检索都正常；修法是捕获该错误后降级为 dense 单路。
> 主技术: Milvus 3.0 / Hybrid Search / langchain-milvus
> 标签: Milvus / hybrid_search / BM25 / 空结果 / 降级兜底
> 记录类型: 项目bug记录
> 项目: hm-insurance
> 状态：**已修复**，`app/rag/retriever.py`（2026-11-23）

## 现象

重启服务后第一次对话就崩，报错：

```text
MilvusException: <MilvusException: (code=5, message=
service internal error: unsupported ID type)>
```

堆栈落在 `hybrid_search` 的融合阶段（不是网络、不是鉴权）。用户以为是引用溯源改动引起的，实际无关。

**关键特征**：不是每次都报。模型问 `product_id=10` 的「等待期」必报，问同一产品的「合同」却正常。

## 排查过程

### 1. 先排除引用溯源

刚改过的三个文件是 `tools.py` / `insurance_advisor.py` / `chat/service.py`，都在 SSE 和 prompt 层，没有碰检索参数。日志确认服务其实**启动成功了**（`Application startup complete`），报错发生在之后的 `POST /chat` 请求里——所以是「一对话就报错」，不是「启动失败」。

### 2. 拆两路对照实验

用原生 `pymilvus` 分别跑 dense / sparse：

| 场景                    | dense 路 | sparse 路  | hybrid_search |
| :---------------------- | :------- | :--------- | :------------ |
| product=6 + 「等待期」  | ✓ 3 条   | ✓ 20 条    | ✓ 成功        |
| product=10 + 「合同」   | ✓ 3 条   | ✓ 10 条    | ✓ 成功        |
| product=10 + 「等待期」 | ✓ 3 条   | ✓ **0 条** | ✗ 报错        |
| product=10 + 「分红」   | ✓ 3 条   | ✓ **0 条** | ✗ 报错        |

结论：**两路单查都正常，只有 BM25 返回 0 条时 hybrid 才报错**。

### 3. 排除「数据没入库」

一度怀疑是这些产品的子块没进 BM25 索引。查了 sql 和各产品的 sparse 命中：

- `parent_chunks` 里 product=10 有 30 条子块，数据齐全
- 用「保险」「合同」去查，product=10 的 sparse 命中 10 条，说明 BM25 索引正常

所以 0 命中是**正常的语义结果**（这款意外险条款里确实没有「等待期」「分红」这些词），不是索引缺失。

### 4. 复现稳定性

```
product=10 + 「等待期有多久」→ 连续 5 次全部报错
product=10 + 「合同」        → 成功
```

确定性与查询词相关：只要 sparse 路 0 命中就必报。

## 根因

Milvus 3.0 的 `hybrid_search` 在融合多路结果时，要求每一路都非空。某一路返回空结果集时，内部构造 ID 列表的类型推断失败，抛 `code=5 unsupported ID type`。这是 Milvus 侧的边缘情况，不是 langchain-milvus 或业务代码的问题。

## 修复：改了哪些代码

**只改一个文件：`app/rag/retriever.py`**，共三处。

### 改动 1：新增两个 import（第 1–3 行）

```python
from langchain_milvus import Milvus
from langchain_core.documents import Document      # 新增：构造降级结果用
from pymilvus import Function, FunctionType, MilvusException  # MilvusException 是新增
```

| 新增              | 作用                                                                     |
| :---------------- | :----------------------------------------------------------------------- |
| `Document`        | 降级路径要返回和正常路径同类型的对象，下游 `retrieve` 才能不改动地处理   |
| `MilvusException` | 捕获特定的 Milvus 错误；不导入就无法区分「空结果 bug」和「401 / 网络错」 |

### 改动 2：新增 `_dense_only` 私有方法

放在 `ParentChunkRetriever` 类里、`retrieve` 之前，约 35 行（含注释）：

```python
async def _dense_only(self, query: str, k: int, product_id: int) -> list[Document]:
    """降级检索：BM25 路 0 命中时，跳过 hybrid_search 只走向量检索。"""
    vec = await self.vector_store.embedding_func.aembed_query(query)
    hits = await self.vector_store.aclient.search(
        collection_name="insurance_collection",
        data=[vec],
        anns_field="dense",          # 只搜 dense，不参与 BM25 那一路
        limit=k,
        filter=f"product_id == {product_id}",
        output_fields=["parent_id"],
    )
    return [
        Document(page_content="", metadata={"parent_id": hit["entity"]["parent_id"]})
        for hit in hits[0]
    ]
```

**这段代码每一部分的用途：**

| 代码                                   | 为什么这么写                                                                           |
| :------------------------------------- | :------------------------------------------------------------------------------------- |
| `embedding_func.aembed_query(query)`   | query 向量无法预计算，必须现场算；用带 `a` 前缀的异步版避免阻塞事件循环                |
| `aclient`（不是 `client`）             | `self.vector_store.client` 是同步客户端，在 async 方法里调会阻塞；`aclient` 才是异步的 |
| `anns_field="dense"`                   | 显式指定只走向量字段，绕开出问题的 hybrid 融合                                         |
| `filter=f"product_id == {product_id}"` | 与正常路径保持同一检索范围，不能因为降级就跨产品召回                                   |
| `output_fields=["parent_id"]`          | 下游只用这个字段回查 PG，不取多余字段                                                  |
| `Document(page_content="")`            | 构造与正常路径同类型的返回对象；正文留空，因为父块正文由 PG 回查补齐                   |
| `hits[0]`                              | `client.search` 返回「一组 query → 一组 Hit」，这里只有一条 query                      |

### 改动 3：`retrieve` 里的检索调用包 try/except

原来直接调 `asimilarity_search`，现在：

```python
try:
    child_chunks = await self.vector_store.asimilarity_search(...)
except MilvusException as exc:
    if "unsupported ID type" not in str(exc):
        raise                       # 其他错误原样抛，不掩盖真故障
    logger.warning("BM25 路无命中，降级为向量单路检索",
                   product_id=product_id, query=query)
    child_chunks = await self._dense_only(query, k, product_id)
```

**这段代码的关键设计：**

| 代码                                              | 作用                                                                                                 |
| :------------------------------------------------ | :--------------------------------------------------------------------------------------------------- |
| `try` 包住的只有「拿子块」这一步                  | 后面的去重 → PG 回查 → 保序组装完全不动，降级路径复用原有下游逻辑                                    |
| `if "unsupported ID type" not in str(exc): raise` | **只吞这一个特征错误**。401 密钥错、网络超时等必须原样抛出，否则会被误判成「没查到」，把真故障藏起来 |
| `logger.warning(...)`                             | 记录降级事件，方便日后统计降级频率、评估影响面                                                       |
| `await self._dense_only(...)`                     | 用 dense 单路结果替代 hybrid 结果，类型一致                                                          |

**为什么用 try/except 而不是先探测 sparse 是否为空**：try/except 在正常路径零额外开销；先探测会让每次查询多一次往返。代价是依赖错误字符串判断，Milvus 升级后文案变了需要同步调整。

## 验证

### 1. 脚本级验证（新代码，旧服务进程）

```
✓ [等待期有多久] product=10: 5 父块   ← 之前必报
✓ [等待期有多久] product=8:  5 父块   ← 之前必报
✓ [合同]         product=10: 5 父块   ← 正常路径未受影响
✓ [等待期]       product=6:  5 父块   ← 正常路径未受影响
```

降级时日志出现 `BM25 路无命中，降级为向量单路检索`。

### 2. 服务重启 + SSE 全链路验证

启动命令（注意必须带 `PYTHONPATH=.`）：

```bash
cd agent-service
PYTHONPATH=. ./.venv/Scripts/python.exe app/main.py
```

> 不带 `PYTHONPATH=.` 会 `ModuleNotFoundError: No module named 'app'`——`main.py` 用 `from app.xxx` 导入，必须从项目根启动且让 `app` 在 sys.path 里。

测试结果：

| 请求                       | message 事件 | additional_info | done | 降级触发       |
| :------------------------- | :----------- | :-------------- | :--- | :------------- |
| `product=10 等待期有多久`  | 133          | 1               | 1    | 1 次           |
| `达尔文12号的等待期是多久` | 191          | 1               | 1    | 0 次（未增加） |

第一个请求的回答：

> 已查询到产品10为太平洋小蜜蜂6号综合意外险。关于"等待期"，在检索到的条款中没有找到等待期条款……如需确认，建议以保单载明的具体约定为准。

引用溯源 5 条 `[ref-001]` ~ `[ref-005]` 正常输出。**降级、引用溯源、流式输出三者都正常。**

## 一个重要的旁证：不是所有「查不到」都是 bug

排查中发现 product=6（众安尊享e生）的等待期条款只写：

> 四、等待期：指自本合同生效日起计算的一段时间，**具体天数由保险人和投保人在投保时约定并在本合同上载明**。

条款本身就没写天数，所以 Agent 回答「查不到具体天数」是**正确的**。另外发现释义章节（第 25 页有定义）没有入库——`parent_chunks` 里 product=6 有 0 个释义类父块。这是另一个独立的数据质量问题，与本次 bug 无关。

## 相关

- [Milvus 重排 401 缺 DashScope 密钥](./Milvus重排401缺DashScope密钥.md)——同类：服务端执行的功能报错
- [langchain-milvus 混合检索第二次失败](./langchain-milvus混合检索第二次失败.md)——同类：混合检索的边缘情况
- 混合检索与 Reranker 的设计讨论：[混合检索与Reranker](../机制/rag-在线检索.md)
