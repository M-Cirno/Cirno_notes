---
title: "0006 仓储不进依赖图"
date: 2026-11-27
description: "曾计划把 repository 也交给依赖图，实际没落地——现在 `service` 仍然自己 new 仓储。"
categories:
  - "安心保项目"
  - "决策"
tags:
  - "Python"
  - "RAG"
  - "Agent"
---

# 0006 仓储不进依赖图（评估未采纳）

> 状态：**已评估，未采纳** · 2026-11-27 复核代码仍是半程 DI
> 类型：决策记录
> code_refs：`app/modules/product/dependencies.py`、`app/modules/product/service.py`
> 一句话：曾计划把 repository 也交给依赖图，实际没落地——现在 `service` 仍然自己 new 仓储。

## 背景

product 模块最初是「半程 DI」：依赖图只管到 service 入口，仓储由业务层自己构造。

```python
# router 里
Depends(get_product_service) → Depends(get_session)
  → ProductService(session) → 内部 ProductRepository(session)
```

问题在于：`ProductService` 的构造函数里有 `new`，意味着换仓储实现必须改 service；单测也无法直接塞一个假仓储，只能塞假 session。

当时评估的改法是让三层都进依赖图：

```
Depends(get_product_service) → Depends(get_product_repository) → Depends(get_session)
  → ProductRepository(session) → ProductService(repository)
```

## 当前状态

**未落地。** 2026-11-27 核对实际代码：

```python
# app/modules/product/dependencies.py —— 只有一个工厂
async def get_product_service(session: AsyncSession = Depends(get_session)) -> ProductService:
    return ProductService(session)

# app/modules/product/service.py
def __init__(self, session: AsyncSession):
    self.repository = ProductRepository(session)      # 仍在这里 new
```

也就是说：`get_product_repository` 这个工厂**不存在**，service 仍在内部构造仓储。之前某篇笔记按「已改造」记录，属于把计划当成了现状——这也是本次复核要修正的地方。

## 当时为什么停在这里

下面三条是评估时认定的收益，但都不紧急：

| 收益                                                     | 强度                                      |
| :------------------------------------------------------- | :---------------------------------------- |
| 单测可以直接 `ProductService(FakeRepo())`                | 目前项目没有 service 层单测，只有接口验收 |
| `dependency_overrides` 能替换到仓储粒度                  | 现在替换 service 已经够用                 |
| repository 对 session 的依赖写在签名上，不藏在构造函数里 | 可读性问题，不是正确性问题                |

反过来，代价是实打实的：

| 代价                    | 说明                                                                                    |
| :---------------------- | :-------------------------------------------------------------------------------------- |
| **多一层 Depends 间接** | 读代码要跳三次才能看到 session 从哪来                                                   |
| **工厂定义顺序敏感**    | 被依赖的工厂必须先定义（默认参数在 `def` 执行时求值），顺序颠倒 import 就报 `NameError` |
| **收益需要场景支撑**    | 没有单测、没有多仓储组合，改造属于「为将来准备」                                        |

## 什么情况下重启这件事

满足任一条件就值得做：

1. **开始写 service 层单测**——假仓储比假 session 好造得多，收益立刻兑现
2. **一个 service 要组合多个仓储**（比如下单要同时读产品、方案、保单）——那时构造函数会变成 `__init__(self, session)` 里 new 三个仓储，耦合明显
3. **换存储实现**（例如把产品查询挪到检索服务）——有工厂才能只改装配

## 顺带记下的两处隐患

与本次决策无关，但复核时看到：

- 类型注解仍绑具体类 `ProductRepository`，没有抽 `Protocol` / `ABC`；`dependency_overrides` 能塞 duck-typed 对象，但静态类型不是面向接口
- `schemas.py` 缺 `from_attributes=True`，直接返回 ORM 对象时可能 500

## 这条记录的价值

ADR 不只记「选了什么」，也记「评估过但没选」。否则半年后会有人（可能是自己）重新提同样的改造，再花一遍时间论证为什么不做。
