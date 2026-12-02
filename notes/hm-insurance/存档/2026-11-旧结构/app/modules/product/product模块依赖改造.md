# product 模块依赖改造

> 类型：设计细节讨论
> 日期：2026-11-13
> 一句话：session → repository → service 三层都进依赖图，路由只拿 service。
> 主技术: 无
> 标签: FastAPI / Depends / DI
> 记录类型: 项目设计讨论
> 项目: hm-insurance
> 链: C01-01

## 问题与背景

改造前（当日 17:57 基线）：`router.py` 内定义组装函数，返回 `ProductService(session)`；`ProductService.__init__` 内部构造仓储。组装只做到 service 入口，仓储仍由业务层 new，属于半程 DI。改造后新增 `dependses.py`，仓储的构造也交给依赖图。

| 项                        | 改造前                                                                        | 改造后                                                                              |
| :------------------------ | :---------------------------------------------------------------------------- | :---------------------------------------------------------------------------------- |
| 组装位置                  | `router.py` 内                                                                | `dependses.py` 独立装配模块                                                         |
| `ProductService.__init__` | 收 session、内部构造 repository                                               | 收 repository                                                                       |
| router 可见内容           | session / `get_session` / `ProductService` / 一个未使用的 `ProductRepository` | 只剩 `Depends`、`Query`、`ProductResponse`、`ProductService`、`get_product_service` |
| 接口                      | `GET ""`、`GET "/candidates"`                                                 | 不变，`/candidates` 链路未改动                                                      |

> 说明：本篇记录 2026-11-19 的改造现场，当时装配文件名写作 `dependses.py`；
> 该拼写后来已修正为 `dependencies.py`，此处保留当时的名字以免叙述与事实脱节。

![依赖改造前后对比](./依赖改造前后对比.svg)

图 1　依赖改造前后对比

## 结论与依据

### 依赖链贯通到仓储层

```text
# 改造前：半程 DI
Depends(get_product_service) → Depends(get_session)
  → ProductService(session) → 内部 new ProductRepository(session)

# 改造后：全程 DI
Depends(get_product_service) → Depends(get_product_repository) → Depends(get_session)
  → ProductRepository(session) → ProductService(repository)
```

`app.dependency_overrides[get_product_repository]` 可单独替换仓储，单测可直接 `ProductService(FakeRepo())`；service 不 import FastAPI / database、不碰 session、不构造依赖。组装知识收敛到 `dependses.py`，方向是 router → dependses → service → repository → infra。

### 生命周期与开销

三层都是请求级，统一由 `get_session` 的 yield 收尾。FastAPI 请求级缓存保证同一次请求 `get_session` 只解析一次，链路变长但开销不变。

### 与「只让 service 收 repository」的差别

功能等价；增量在于替换粒度细到仓储层，以及 repository 对 session 的依赖写在签名上，而不是藏在构造函数里。

### 还没做到的部分

类型注解仍绑具体类 `ProductRepository`，没抽 `Protocol` / `ABC`；`dependency_overrides` 能塞 duck-typed 对象，静态类型还不是面向接口。repository 仍依赖 `AsyncSession`，换存储要改仓储层。

### 落地时修掉的两处阻断

```python
# 1. 被依赖的工厂必须先定义：默认参数在 def 执行时求值
#    顺序颠倒会 import 即报 NameError
async def get_product_repository(...): ...
async def get_product_service(...): ...

# 2. dependses.py / router.py 的导入统一加 app. 前缀
from app.modules.product.dependses import get_product_service
```

依据：基线与两次只读复核、全项目导入检索、语言级最小复现。未启动应用、未发请求，接口行为与序列化结果未运行验证。

## 建议方案

```python
# 当前落地的装配：app/modules/product/dependses.py
async def get_product_repository(
    session: AsyncSession = Depends(get_session),
) -> ProductRepository:
    return ProductRepository(session)          # 框架解析 session 后构造仓储

async def get_product_service(
    repository: ProductRepository = Depends(get_product_repository),
) -> ProductService:
    return ProductService(repository)           # 组装好的仓储作为成品交给业务层
```

两个路由共用 `Depends(get_product_service)`。仍可考虑的：

### 启动方式

`main.py:4-5` 仍是无前缀导入，当前 PyCharm 以 `app/` 为工作目录可跑；改成从项目根 `uvicorn app.main:app` 前需统一为 `app.core.*`。

### 既有隐患

`schemas.py` 缺 `from_attributes=True`，返回 ORM 对象列表时可能 500；`service.py:1` 的 `AsyncSession` 已不再使用。都与本次改动无关。

### 规模变大后

以后一个 service 组合多个仓储时，逐层注入会让组装文件变长，可再按用例分组。

## 涉及文件

| 文件                                          | 作用                                                    |
| :-------------------------------------------- | :------------------------------------------------------ |
| `app/modules/product/dependses.py`            | 新增；两个依赖工厂，唯一组装点                          |
| `app/modules/product/router.py`               | 移除组装函数与 session 相关导入，只留路由映射           |
| `app/modules/product/service.py`              | `__init__` 改为接收 repository                          |
| `app/modules/product/repository.py`           | 未改动；`find_by_category` / `find_limited_by_category` |
| `app/modules/product/models.py`、`schemas.py` | 未改动                                                  |
| `app/infra/database.py`                       | 未改动；`get_session` 提供请求级 Session                |
| `app/main.py`                                 | 未改动；无前缀导入的遗留点                              |

## 注意事项

依赖工厂被引用的必须先定义：默认参数在 `def` 执行时求值。导入统一用 `app.*` 前缀；无前缀写法只在 `app/` 位于 `sys.path` 时能解析，会把运行方式绑死。

换存储实现时替换 `get_product_repository` 即可，不必改 service 或路由。项目不是 git 仓库，改动无法回溯；`deploy/milvus/user.yaml`、`agent-service/.env` 含明文密钥，笔记只记键名。
