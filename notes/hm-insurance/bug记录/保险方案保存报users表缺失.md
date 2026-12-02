---
title: "保存报 users 表缺失"
date: 2026-11-18
description: "`insurance_plans.user_id` 声明了指向 `users` 的 ORM 外键，但项目里没有 User 模型，flush 时解析不到目标表。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "Python"
  - "数据库"
  - "RAG"
---

# 保险方案保存报 users 表缺失：跨服务的 ORM 外键

> 类型：bug 记录
> 日期：2026-11-18
> 一句话：`insurance_plans.user_id` 声明了指向 `users` 的 ORM 外键，但项目里没有 User 模型，flush 时解析不到目标表。
> 主技术: SQLAlchemy
> 标签: SQLAlchemy / 外键 / metadata / 服务边界
> 记录类型: 项目bug记录
> 项目: hm-insurance

## 现象

day06 的最后一个工具 `save_insurance_plan` 一调用就 500，前面对话、查产品都正常。

```text
sqlalchemy.exc.NoReferencedTableError: Foreign key associated with column
'insurance_plans.user_id' could not find table 'users' with which to
generate a foreign key to target column 'id'
During task with name 'tools'
```

调用链：

```text
save_insurance_plan
  → InsurancePlanService.create_plan
  → InsurancePlanRepository.create
  → session.flush()          ← 第一次真正写库
  → SQLAlchemy 排序表以生成 INSERT
  → 解析 insurance_plans.user_id 的外键 → 找 users 表
  → metadata 里没有 users → NoReferencedTableError
```

这也解释了为什么只有这个工具炸：其他接口都不碰 `insurance_plans` 的写入，不会触发外键解析。

## 原因

`app/modules/insurance_plan/models.py` 里这样写：

```python
user_id: Mapped[int] = mapped_column(
    BigInteger,
    ForeignKey("users.id"),
)
```

`ForeignKey("users.id")` 是**字符串形式的延迟解析**声明：写代码时不要求目标表已存在，SQLAlchemy 把它记进 metadata，等 flush / `create_all()` / `metadata.sorted_tables` 这些真正需要表结构的时刻，再回 metadata 里找 `users`。

而整个项目里没有 User 模型：

- `grep __tablename__` 只有 `chat_threads`、`products`、`insurance_plans`、`insurance_plan_items`；
- `app/modules/auth/` 只有一个 `exceptions.py`，没有 models / repository / 登录逻辑。

`users` 表的真正来源是 `deploy/postgres/init/01-init-biz-schema.sql`：

```sql
CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    ...
```

脚本开头写着 `Extracted from the former Java business-service Flyway migrations`——**这张表归 Java 业务服务，agent-service 只是共用一个数据库**。

所以这是教程自身的不完整：它照搬了 Java 那边带外键的表设计，却没给 Python 侧的 User 模型。不是操作漏步。

## 复现方式（不连库也能复现）

```python
from app.common.models import Base
import app.modules.product.models, app.modules.insurance_plan.models

Base.metadata.sorted_tables      # 直接抛 NoReferencedTableError
```

连 SQL 都不执行就报错，说明问题在模型注册阶段，与数据无关。

## 修复

去掉 ORM 级外键，只保留列类型：

```python
# users 表由外部业务服务维护，本项目没有 User 模型，故不声明 ORM 级外键；
# 数据库侧的 insurance_plans_user_id_fkey 约束仍然存在。
user_id: Mapped[int] = mapped_column(BigInteger)
```

数据库里外键约束确实存在（`insurance_plans_user_id_fkey`），但它由 SQL 脚本创建，不依赖 ORM 声明。所以去掉声明后：

| 场景                 | 修复前                      | 修复后                      |
| :------------------- | :-------------------------- | :-------------------------- |
| ORM 生成 INSERT      | 需要 users 表参与排序，报错 | 正常生成                    |
| 插入不存在的 user_id | —                           | 数据库照样抛 IntegrityError |

验证：

```python
Base.metadata.sorted_tables          # ['insurance_plans', 'products', 'insurance_plan_items']
configure_mappers()                  # 通过
# 真实事务内构造 InsurancePlan(user_id=1) 并 flush → 成功拿到 UUID，随后回滚
```

## 备选方案与取舍

补一个最小 User 模型也能解决：

```python
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
```

不推荐：本服务从不查 `users` 表，映射别人的表会制造两个真相来源（users 加字段还得同步模型）。跨服务的表只存 ID、约束交给数据库，边界更清晰。

## 结论

1. ORM 外键声明和数据库外键约束是**两个层级**：前者要求 metadata 里有目标表，后者由 DDL 保证；
2. 跨服务的表不要在 ORM 里声明外键，除非真的需要 `relationship()`；
3. 判断"是不是我漏了步骤"时，先 `grep` 目标模型是否存在——这次确实不存在，是教程漏了。

> 补充：修复过程中文件被编辑器回滚过一次（PyCharm 内存里的旧版本自动保存覆盖磁盘），导致"改完重启仍报错"。排查时先 `sed` 确认磁盘上的真实内容，再看进程 PID 是否已重启。
