---
title: "混合检索第二次调用失败"
date: 2026-11-21
description: "`_remove_forbidden_fields()` 把 `self._vector_field` 的引用当副本用，`extend(['sparse'])` 就地污染，导致第二次检索时 ranker 权重数与实际请求数不匹配。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "Milvus"
  - "LangChain"
  - "混合检索"
  - "重排"
---

# langchain-milvus 0.4.0：混合检索第二次调用必失败

> 类型：bug 记录
> 日期：2026-11-21
> 一句话：`_remove_forbidden_fields()` 把 `self._vector_field` 的引用当副本用，`extend(['sparse'])` 就地污染，导致第二次检索时 ranker 权重数与实际请求数不匹配。
> 主技术: langchain-milvus / Milvus 混合检索
> 标签: Milvus / hybrid_search / WeightedRanker / 就地修改
> 记录类型: 项目bug记录
> 项目: hm-insurance
> 状态：**暂未处理**，写 Day09 retriever 时若再遇到按本文方案修

## 现象

RAG 入库完成后做检索验证，同一进程内：

- 第 1 次 `similarity_search(...)` 正常命中
- 第 2 次开始报错：

```text
MilvusException: (code=1100, message=the length of weights param mismatch with
ann search requests: invalid parameter[expected=2][actual=3])
```

`expected=2`（dense + sparse 两路检索），但 `actual` 每次 +1（3、4、5…）。

## 排查过程

一度误判为线程问题：第一次测试用 `asyncio.to_thread` 调 `similarity_search`，报 `actual=3`；改成同步调用后第一次成功，以为解决了。实际只是"第 1 次调用"恰好正常。

决定性一步：给 `_vector_field` 套一个重写 `extend/append` 的 list 子类打印堆栈，定位到：

```text
milvus.py:1832 similarity_search
  → 1903 similarity_search_with_score
    → 1792 _collection_hybrid_search
      → 2521 _get_output_fields
        → 2511 _remove_forbidden_fields   ← extend(['sparse'])
```

## 根因

`langchain_milvus/vectorstores/milvus.py:2506`：

```python
def _remove_forbidden_fields(self, fields: List[str]) -> List[str]:
    forbidden_fields = self._as_list(self._vector_field)   # ← 返回原 list 引用
    for builtin_function in self._as_list(self.builtin_func):
        if builtin_function.type == FunctionType.BM25:
            forbidden_fields.extend(                      # ← 就地改到 _vector_field 上
                self._as_list(builtin_function.output_field_names)
            )
    return [field for field in fields if field not in forbidden_fields]
```

`_as_list()` 的实现是 `return [value] if not isinstance(value, list) else value` —— **对 list 原样返回引用，不做拷贝**。于是 `forbidden_fields.extend(['sparse'])` 直接把 `'sparse'` 追加进了 `self._vector_field`：

```text
['dense','sparse'] → ['dense','sparse','sparse'] → ['dense','sparse','sparse','sparse'] ...
```

`default_ranker` 用 `len(self._as_list(self._vector_field))` 生成权重（`[1.0] * n`），n 随污染增长；而 `_collection_hybrid_search` 的 `AnnSearchRequest` 仍只有 2 个（dense、sparse），服务端校验权重数量与请求数量相等 → 报错。

**每次检索都会调用 `_get_output_fields()`，所以污染在第一次调用后就已发生，第二次调用暴露。**

## 影响

- 入库不受影响（只用 `add_documents`，不走检索）
- **不传 reranker 时**：同一进程内第二次检索必然失败（`weights mismatch`）
- **传 reranker（Function 类型）时不报错**：ranker 不参与 weights 数量校验，但 `_vector_field` 仍会持续增长（实测 2→3→4），属于"脏但无害"
- 报错信息只提权重数量，完全指不到 `_vector_field` 被污染这个真因，容易误判成 ranker 配置问题

> 2026-11-21 补充：接入 Milvus 模型重排（`reranker=Function(...)`）后，线上路径不再触发该报错，但字段污染依旧存在。若未来切回无重排路径，问题会立刻复现。详见《Milvus 重排 401：provider=ali 但服务端没配 DashScope 密钥》的"附带发现"。

## 临时绕过

每次检索前重置字段：

```python
store._vector_field = ["dense", "sparse"]
docs = store.similarity_search(query, k=3, expr=f"product_id == {pid}")
```

## 根治方向（需改代码，待定）

1. 升级 `langchain-milvus`（0.4.0 → 更高版本），确认该函数是否已改为拷贝
2. 在项目内包一层 VectorStore，检索前重置 `_vector_field`
3. 检索时显式传 ranker/param，绕开 `_get_output_fields` 的默认路径
4. 不用 `builtin_function`，改为 dense + sparse 两路手动 `hybrid_search`

## 涉及文件

- `agent-service/.venv/Lib/site-packages/langchain_milvus/vectorstores/milvus.py:2506`（`_remove_forbidden_fields`）
- `agent-service/.venv/Lib/site-packages/langchain_milvus/vectorstores/milvus.py:2448`（`_as_list` 返回引用）
- `agent-service/scripts/ingest_rag.py`（`create_vector_store()` 里 `vector_field=["dense","sparse"]`）
