---
title: "products 表重复注册"
date: 2026-11-11
description: "同一个 models.py 被两个模块名各加载一次，products 表注册了两次。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "Python"
  - "FastAPI"
  - "RAG"
---

# products 表重复注册：双路径导入

> 类型：bug 记录
> 日期：2026-11-11
> 一句话：同一个 models.py 被两个模块名各加载一次，products 表注册了两次。
> 主技术: 无
> 标签: FastAPI / sys.path / 重复注册
> 记录类型: 项目bug记录
> 项目: hm-insurance

## 现象与背景

刚完成 product 列表模块，首次启动 agent-service 报错退出，退出码 1。运行方式是直接执行 `app/main.py`。初次通读项目时已把「导入路径三套混用」列为观察点，这次是它爆发。

```text
# 报错链路（关键行）
main.py:32    from app.modules.product.router import router
router.py:6   from app.modules.product.service import ProductService
service.py:5  from modules.product.models import Product   # ← 少了 app. 前缀

sqlalchemy.exc.InvalidRequestError:
    Table 'products' is already defined for this MetaData instance.
```

![双路径导入导致 products 表重复注册](图片/双路径导入示意图.svg)

图 1　双路径导入导致 products 表重复注册

## 根因与结论

### 同一个文件被加载了两次

问题不在 SQLAlchemy，也不在模型定义，而在 `service.py:5` 少写了一层 `app.` 前缀。执行顺序是：先导入 repository，以 `app.modules.product.models` 第一次加载 models；回到 `service.py:5`，又以 `modules.product.models` 第二次加载**同一个物理文件**。

```python
# Python 的模块缓存按「模块全名」键控，两个名字 = 两个独立键
sys.modules["app.modules.product.models"]   # 第一次执行，定义 Product，注册表
sys.modules["modules.product.models"]       # 第二次执行，又定义一次 Product，又注册一次
```

两次引用的都是 `app.common.models.Base` 这同一个全局 `MetaData` 单例，于是 `products` 表被注册两次，触发报错。

### 两条路径为什么能同时成立

因为 `agent-service/` 与 `agent-service/app/` 都在 `sys.path`：直接跑 `app/main.py` 让 `app/` 成为 `sys.path[0]`，uv / PyCharm 又把项目根加进 PYTHONPATH（`.idea/workspace.xml` 的工作目录设为 `$PROJECT_DIR$/app`）。只有一条路径时另一条 import 会直接报 `ModuleNotFoundError`，反而走不到表冲突。

### 与版本和绕过方式无关

与 SQLAlchemy 版本、模型定义、数据库 DDL 无关。`extend_existing=True` 只会让第二次定义静默合并，留下两个互相独立的 `Product` 类，属于掩盖症状。清 `__pycache__` 也非必需：冲突是同一进程内两次模块执行，与磁盘字节码缓存无关。

切换运行方式到项目根 `uvicorn app.main:app` 之前，要先把 `main.py:4-5` 补成 `app.core.*`，否则会先撞 `ModuleNotFoundError: No module named 'core'`。

## 处理方案

```python
# 已落地：service.py:5 补齐前缀（复核确认）
from app.modules.product.models import Product

# 待办：main.py:4-5 同样补齐，两种启动方式就都能用
from app.core.config import settings
from app.core.logging import ...
```

约定是同一物理文件全项目只用一种导入路径，新增模块一律 `app.*`；工作目录设为 `agent-service/`，不再把 `app/` 放进 PYTHONPATH。

### 顺带隐患

与本次报错无因果关系：`ProductResponse` 缺 `from_attributes=True`，返回 ORM 对象时可能 500（`schemas.py:2` 的 `field_validator` 也未使用）；schema 与模型可空性不一致的只有 `image_url` / `description` / `highlights` 三处，`target_group` 已是 `str | None`；`ARRAY(Text)` 是 PostgreSQL 专属，换 MySQL / SQLite 会建表失败；前端 `ProductCard.tsx` 同样假定这些字段非空。

## 涉及文件

| 文件                                    | 位置       | 作用                                                 |
| :-------------------------------------- | :--------- | :--------------------------------------------------- |
| `app/main.py`                           | 4-5、32    | 残留无前缀导入；路由注册触发点                       |
| `app/modules/product/router.py`         | 4-6        | 导入链入口                                           |
| `app/modules/product/service.py`        | 3、5       | 报错触发点（已修复）                                 |
| `app/modules/product/repository.py`     | 4          | 第一次加载 models 的正确路径                         |
| `app/modules/product/models.py`         | 6、9、12   | Product 类与 `products` 表；引用 `app.common.models` |
| `app/common/models.py`                  | 6          | Base / MetaData 全局单例                             |
| `app/modules/product/schemas.py`        | 2、5-18    | 顺带隐患                                             |
| `app/core/config.py`、`logging.py`      | —          | 被双风格引用                                         |
| `.idea/workspace.xml`、`pyproject.toml` | RunManager | 运行路径与 uv 项目根                                 |

## 验证情况

2026-11-11 18:26 静态复核（只读）：`service.py:5` 已修复；全局检索无前缀导入只剩 `main.py:4-5`；`schemas.py` 无 `model_config`，可空性差异仍在。

未运行程序（保持只读，运行会生成 `__pycache__`）：修复后启动是否成功、`/api/v1/products` 是否 200、schema 隐患是否触发 500，均未复现。用户侧反馈「解决了」，但具体运行验证结果未提供，不作「已验证通过」的断言。

## 注意事项

不要再用 `extend_existing=True` 绕过；避免再次激活 `modules.*` 路径。改成从项目根运行前，务必先处理 `main.py:4-5`。

`deploy/milvus/user.yaml`、`agent-service/.env` 含明文密钥，笔记只记键名、不摘录值。项目不是 git 仓库，改动无法回溯，动手前建议自行备份。
