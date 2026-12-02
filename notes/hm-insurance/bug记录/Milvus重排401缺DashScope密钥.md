---
title: "重排 401：服务端缺密钥"
date: 2026-11-21
description: "模型重排由 Milvus 服务端发起外部调用，密钥必须配在 Milvus 的 `user.yaml` 里，不是客户端 .env；换 embedding 模型不影响重排。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "Milvus"
  - "Python"
  - "重排"
  - "认证"
---

# Milvus 重排 401：provider=ali 但服务端没配 DashScope 密钥

> 类型：bug 记录
> 日期：2026-11-21
> 一句话：模型重排由 Milvus 服务端发起外部调用，密钥必须配在 Milvus 的 `user.yaml` 里，不是客户端 .env；换 embedding 模型不影响重排。
> 主技术: Milvus 3.0 / RERANK Function / DashScope
> 标签: Milvus / reranker / 401 / InvalidApiKey / 两阶段检索
> 记录类型: 项目bug记录
> 项目: hm-insurance

## 现象

Agent 调用 `query_product_clause` 工具时，Milvus `hybrid_search` 报错，整个 SSE 请求崩掉：

```text
工具调用 query_product_clause  k=5 product_id=2 query=等待期是多久
RPC error: [hybrid_search], <MilvusException: (code=2400,
  message=Map failed: call service failed,
  errs:[401 Unauthorized, {"code":"InvalidApiKey","message":"Invalid API-key provided."}]:
  function execution failed)>
```

注意这是 **Milvus 服务端**的错误（`Map failed` / `function execution failed`），不是客户端参数错误。

## 排查过程

先做对照实验，逐个排除调用路径：

| 调用方式                                                | 结果      |
| :------------------------------------------------------ | :-------- |
| 只查 dense 向量                                         | 命中 2 条 |
| 只查 sparse（BM25）                                     | 命中 2 条 |
| 原生 `hybrid_search` + `WeightedRanker`                 | 命中 2 条 |
| 原生 `hybrid_search` + `RRFRanker`                      | 命中 2 条 |
| 原生 `hybrid_search` + `ranker=None`                    | 命中 3 条 |
| langchain `asimilarity_search`（不带 reranker）         | 命中 3 条 |
| **`asimilarity_search(reranker=create_reranker(...))`** | **401**   |

只有带上模型重排 Function 才报错，其他全部通过 → 问题一定在 reranker。

## 根因

`app/rag/retriever.py` 的 `create_reranker()`：

```python
Function(
    name="dashscope_semantic_ranker",
    input_field_names=["text"],
    function_type=FunctionType.RERANK,
    params={
        "reranker": "model",
        "provider": "ali",              # ← 阿里云
        "model_name": "gte-rerank-v2",
        ...
    },
)
```

`provider: "ali"` 意味着 **Milvus 服务端**（192.168.150.101 上的容器）要主动调用 DashScope 的重排 API。密钥不在客户端 `.env`，而在 Milvus 服务端配置：

`/root/deploy/milvus/user.yaml` 的 `credential.dashscope_apikey.apikey`。该项未配置（或值无效）→ 阿里云返回 `InvalidApiKey` → Milvus 包装成 401。

## 关键认知：两个模型，两个位置

排查中最大的误解是"我换了本地 Ollama 为什么还报错"。因为换的是 **embedding**，不是 **reranker**：

![召回与重排两阶段](./图片/召回与重排两阶段.svg)

图 1　召回用 bi-encoder（粗筛），重排用 cross-encoder（精排）

![客户端与 Milvus 职责边界](./图片/客户端与Milvus职责边界.svg)

图 2　向量化在客户端完成，重排由 Milvus 发起外部调用

|        | embedding（Ollama `qwen3-embedding:0.6b`） | reranker（`gte-rerank-v2`）             |
| :----- | :----------------------------------------- | :-------------------------------------- |
| 干什么 | 文本 → 1024 维向量                         | (query, 候选) → 相关性分数              |
| 在哪跑 | **客户端**（你的主机）                     | **Milvus 服务端**发起的远程调用         |
| 影响谁 | 召回；不需要 Milvus 访问 Ollama            | 重排；需要 Milvus 能访问阿里云 + 配 key |

**推论**：`Milvus(embedding_function=...)` 不会把 embedding 模型告诉 Milvus。客户端算完向量才通过 gRPC 发过去，所以容器里的 Milvus 从来不需要访问主机的 Ollama——这也解释了为什么入库（680 条）一直是通的。

> 注：排查时用的 embedding 是 `qwen3-embedding:0.6b`，2026-11-22 已换成 `bge-m3`（同为 1024 维）。模型换了，但这条结论不变——**embedding 永远在客户端算，Milvus 只收向量**。

## 解决

在 Milvus 虚拟机执行：

```bash
cd /root/deploy/milvus
cp user.yaml user.yaml.bak.$(date +%Y%m%d_%H%M%S)

python3 - <<'EOF'
import re
p = '/root/deploy/milvus/user.yaml'
key = '<你的 DashScope API_KEY>'
s = open(p, encoding='utf-8').read()
new, n = re.subn(r'(dashscope_apikey:\s*\n\s*apikey:\s*)[^\s#]+',
                 lambda m: m.group(1) + key, s)
print('替换次数:', n)   # 应为 1
open(p, 'w', encoding='utf-8').write(new)
EOF

cd /root/deploy && docker compose restart milvus
```

用 `python re.subn` 而不是 `sed -i 's/apikey:.*/.../'`，是为了避免误伤其他 provider 的 apikey，并让替换次数可见（0 次说明键名不对）。

**要求**：Milvus ≥ 3.0.x 才支持 DashScope 重排；本项目服务端版本 3.0.0，符合。

## 验证

重启后连跑三个真实查询，全部成功，且重排效果明显：

| 查询             | 召回结果（第一条）      |
| :--------------- | :---------------------- |
| 等待期是多久     | **2.3.1 等待期** ✓ 精准 |
| 得过肝炎还能买吗 | 第九条 责任免除         |
| 住院保额上限     | 第七条（一）保险金额 ✓  |

对照：没有重排时「等待期」可能被「保险期间」「犹豫期」挤到后面，这正是 cross-encoder 的价值。

## 附带发现：污染 bug 在重排路径下不报错

之前记录的 `_vector_field` 被污染问题（见《langchain-milvus 混合检索第二次失败》）依然存在——实测带 reranker 连续调用两次后：

```text
调用前: ['dense','sparse']
第1次后: ['dense','sparse','sparse']
第2次后: ['dense','sparse','sparse','sparse']
```

**但不再报错**：因为 ranker 是 `Function`（RERANK 类型），Milvus 不做 weights 数量校验；只有用 `WeightedRanker`/`RRFRanker` 且不传 reranker 时，才会触发 `weights mismatch`。

结论：走 reranker 路径时该 bug 表现为"内存里列表持续变长但功能正常"，属于脏但无害；若哪天切回无重排路径，会立刻暴露。

## 涉及文件

- `agent-service/app/rag/retriever.py`（`create_reranker`，provider=ali）
- `agent-service/app/rag/__init__.py`（embedding 用 Ollama，与重排无关）
- 虚拟机 `/root/deploy/milvus/user.yaml`（`credential.dashscope_apikey.apikey`）
- 课程 `Day08.Milvus.md:1036`（服务端配置密钥的说明）
