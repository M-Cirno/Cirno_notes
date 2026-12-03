---
title: "day12. Python-AI应用实战(SQLAlchemy)"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI全栈开发基础-Python"
tags:
  - "Python"
  - "FastAPI"
  - "Agent"
  - "RAG"
outline: [2, 4]
---

# day12. Python-AI应用实战(SQLAlchemy)

## 1. 本节要点

- SQLAlchemy 是 Python 主流的 ORM 框架，由 Core 和 ORM 两部分组成，可用操作对象的方式完成数据库增删改查，并保留原生 SQL 的灵活性。
- 使用 SQLAlchemy 操作数据库的基本流程：创建引擎（Engine）→ 声明模型基类与映射类 → 通过 Session 执行增删改查。
- `create_engine` 创建的 Engine 承担方言适配、配置管理与连接池三大职责，默认启用连接池以提升性能。
- ORM 增删改查：以 `add` / `select` / `where` / `update` / `delete` 配合 `scalars` / `mappings` 控制结果格式，并支持条件、排序、分页等查询。
- 项目实战采用异步引擎（`aiomysql` + `create_async_engine`）与会话工厂（`async_sessionmaker`）提升并发性能。
- 通过 FastAPI 的依赖注入（`Depends`）+ `yield` 生成器统一管理 Session 的获取与释放，消除重复的样板代码。

## SQLAlchemy介绍

在 Python 中操作 MySQL 等关系型数据库的主流方案有两种：PyMySQL（底层驱动）和 SQLAlchemy（ORM 框架）。SQLAlchemy 是目前最流行的 ORM 框架，本节使用 SQLAlchemy 操作数据库。

### 介绍

**SQLAlchemy** 是 Python 中功能最丰富的数据库工具库，由底层的 Core（SQL 表达式语言、连接池、事务管理）和上层的 ORM（对象关系映射）两部分组成。借助 ORM，你可以用操作 Python 对象的方式来处理数据库的增删改查，大幅减少手写 SQL 的重复工作，同时保留在复杂场景下直接使用原生 SQL 的灵活性，兼顾开发效率和性能调优。

| **数据库世界** | **Python世界**    |
| -------------- | ----------------- |
| 表（Table）    | 类（Class）       |
| 行（Row）      | 对象（Object）    |
| 字段（Column） | 属性（Attribute） |

### 入门程序

通过一个入门程序快速感受基于 SQLAlchemy 如何操作数据库。

**1. 准备数据库表，安装依赖库**

```sql
create table ai_message (
  id int primary key auto_increment comment '主键',
  session_id int not null comment '会话id',
  role varchar(20) not null comment '角色',
  content varchar(500) not null comment '消息内容',
  create_time datetime not null comment '创建时间'
) comment '交互消息表';


insert into ai_message values (1,1,'user','你好','2026-06-25 17:57:45'),
        (2,1,'assistant','你好，有什么我可以帮助你的吗？','2026-06-25 17:57:45'),
        (3,1,'user','你叫什么名字？','2026-06-25 17:57:45'),
        (4,1,'assistant','我叫chatgpt，一个基于openai gpt-3的聊天机器人。','2026-06-25 17:57:45'),
        (5,1,'user','你喜欢吃什么？','2026-06-25 17:57:45'),
        (6,1,'assistant','我喜欢吃各种类型的食物','2026-06-25 17:57:45');
```

```bash
uv add sqlalchemy pymysql
```

**2. 创建引擎：管理数据库连接**

**3. 声明模型基类、定义映射类：映射 Python 类 → 数据库表**

**4. 执行操作**

```python
from datetime import datetime
from sqlalchemy import create_engine, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase, Session

# 1. 创建SQLAlchemy引擎, 管理数据库连接、配置信息
engine = create_engine("mysql+pymysql://root:1234@localhost:3306/db02", echo=True)  # echo=True : 由连接产生的 SQL 语句, 会输出在日志中;

# 2. 声明模型父类, 定义与数据库表映射的模型类 (ORM --> 对象关系映射 : 类 ---> 表)
class Base(DeclarativeBase):
    pass

class AiMessage(Base):
    __tablename__ = "ai_message"    # 指定表名

    # 格式 --> 属性名: Mapped[对象属性类型] = mapped_column(类型(SQLALchemy中的类型), 是否为空, 是否主键, 字段注释)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment='主键')
    session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def __repr__(self):
        return f"<AiMessage(id={self.id}, session_id={self.session_id}, role={self.role}, content={self.content}, create_time={self.create_time})>"

# 自动创建表
# Base.metadata.create_all(engine)

if __name__ == '__main__':
    # 3. 执行操作 - 新增数据
    # 3.1 获取操作数据库的会话对象session
    session = Session(engine)

    # 3.2 执行操作
    session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
    session.add(AiMessage(session_id=1, role="user", content="就是好笑呀", create_time=datetime.now()))
    session.commit()

    # 3.3 释放session
    session.close()
```

**第一步：**调用 `create_engine` 函数，创建 SQLAlchemy 引擎，管理数据库连接、配置信息。

数据库访问 URL 的格式为：

```
mysql+pymysql://root:1234@localhost:3306/db02
```

| 组成部分        | 含义          |
| --------------- | ------------- |
| `mysql+pymysql` | 数据库 + 驱动 |
| `root` / `1234` | 用户名 / 密码 |
| `localhost`     | 主机          |
| `3306`          | 端口          |
| `db02`          | 数据库名      |

**第二步：**声明模型父类，定义与数据库表映射的模型类。通过 `__tablename__` 属性指定该类映射的表名。

```python
id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment='主键')
```

类中的属性与表中的字段一一对应，类型注解通过 `Mapped[...]` 描述（括号内为 Python 类型）；`mapped_column` 则描述字段信息，包括字段类型、是否主键、是否自增、注释、是否允许为空等。

**第三步：**执行增删改查。无论执行哪一项操作，都需先获取数据库操作的会话对象 `Session`，再执行操作；操作完毕后需释放 `Session` 资源（调用 `close` 方法）。

第三步可以通过前面学习的 **with 上下文管理器** 优化（执行完毕后自动调用 `close` 释放资源）：

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 1. 执行操作 - 新增数据
        session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
        session.add(AiMessage(session_id=1, role="user", content="就是好笑呀", create_time=datetime.now()))
        session.commit()
```

全程无需编写 SQL 语句，只需要基于面向对象的方式操作。SQLAlchemy 底层在运行时会自动生成对应的 SQL 语句，将对象中封装的数据插入数据库。通过运行时命令行输出的日志，即可看到最终执行的 SQL 语句。

![image.png](图片/day12/image%205.png)

### 入门程序剖析

入门程序让你快速感受了 SQLAlchemy，并掌握了操作数据库的基本步骤。关于 `create_engine` 创建的引擎 Engine，其作用并不只"管理数据库连接、提供操作入口"，它实际承担三个职责：

- **方言适配器（Dialect）**：适配不同的数据库。不同关系型数据库存在方言差异（例如分页查询），SQLAlchemy 通过方言适配器屏蔽这些语法差异。
- **配置信息**：管理数据库连接的 URL、参数、日志等配置信息。
- **管理数据库连接池（Pool）**：基于连接池技术管理数据库连接。

#### 数据库连接

先了解客户端连接数据库服务器时，一次数据库连接创建的过程：

- 第一步：基于 TCP 网络协议进行三次握手，确认连接建立。
- 第二步：进行数据库认证请求，校验用户名和密码。
- 第三步：MySQL 服务器为当前连接分配内存、线程等资源。

每创建一个连接都需要上述操作，耗时在网络环境不同时基本在 30~100ms（网络差时更久）。在大项目中，每分钟操作数据库可能达成千上万次，因此创建连接是一个不容忽视的耗时操作。

如果每次请求都新建连接、操作完即销毁，性能会很低，不推荐。解决方案是使用数据库连接池。

#### 数据库连接池

数据库连接池的思路是提前创建好一批连接（存放连接的池子即连接池），用完后不销毁，而是归还给连接池留作下次复用。

SQLAlchemy 默认采用数据库连接池技术提升性能。创建引擎时底层已经使用了连接池：

```python
engine = create_engine("mysql+pymysql://root:1234@localhost:3306/db02", echo=True)
```

也可以在创建引擎时显式指定连接池信息：

```python
engine = create_engine("mysql+pymysql://root:1234@localhost:3306/db02", echo=True, pool_size=5, max_overflow=10, pool_recycle=3600)
```

参数含义：

- `pool_size = 5`：核心连接数，常驻连接池（用完后自动归还）。
- `max_overflow = 10`：溢出连接数，用完即关（临时工，不再复用）。
- `pool_recycle = 3600`：连接最大存活时间为 3600 秒，超时则销毁重建，防止 MySQL 主动断开导致连接不可用。
- `pool_pre_ping = True`：获取连接前检查连接是否还存活。

不配置也可，默认值：`pool_size = 5`、`max_overflow = 10`、`pool_recycle = -1`（永远有效）。如有特殊需求再额外配置。

## SQLAlchemy基本操作

### 新增

添加数据时，调用会话对象的 `add()` 方法即可。

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 1. 执行操作 - 新增数据
        session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
        session.add(AiMessage(session_id=1, role="user", content="就是好笑呀", create_time=datetime.now()))
        session.commit()
```

### 查询

查询操作包含基本查询、条件查询、分组查询、排序查询、分页查询等。

#### 基本查询

从指定表中查询返回指定字段，每一条记录会封装到一个 `sqlalchemy.engine.row.Row` 对象中，可调用 `_asdict()` 方法转为字典。

`Row` 对象支持属性访问（`row.column_name`）、索引访问（`row[0]`、`row[1]`）和序列解包（类似元组），兼顾可读性与便利性。

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 1. 新增数据
        # session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
        # session.add(AiMessage(session_id=1, role="user", content="就是好笑呀", create_time=datetime.now()))
        # session.commit()

        # 2. 基本查询 - 查询返回所有消息  ---> select * from ... 【查询的每一条数据封装到Row --> 序列 , 类似元组结构】
        # st = select(AiMessage)        # 构造查询对象
        # results = session.execute(st).all()        # 执行查询操作

        # 合并为一步
        # results = session.execute(select(AiMessage)).all()
        results = session.execute(select(AiMessage)).scalars().all()
        for message in results:
            print(message)

        # 2. 基本查询 - 查询所有的 role, content 字段的值 ---> select role, content from ... 【查询的每一条数据封装到Row --> 序列 , 类似元组结构】
        results = session.execute(select(AiMessage.role, AiMessage.content)).all()    # 映射成Row对象 (支持索引访问, 也支持基于属性名(字段名)访问)
        for message in results:
            print(message[0], " : " , message.content)

        results = session.execute(select(AiMessage.role, AiMessage.content)).mappings().all() # 映射成字典
        for message in results:
            print(message)
```

- `select()` 是 SQLAlchemy 中构建 `select` 语句的核心函数，用于以 Python 代码的方式构建查询，最终生成并执行对应 SQL。
- `select(AiMessage)` → 生成的 SQL：`SELECT id, session_id, role, content, create_time FROM ai_message`
- **注意：`select` 函数是 SQLAlchemy 提供的，使用前需 `import` 导入。**

`scalars()` 和 `mappings()` 是控制查询结果格式的两个重要方法：

- **`scalars()`**：将查询结果扁平化，直接返回单个列的值（封装成一个个 `AiMessage` 对象），而非包含整行的 Row 对象。
  - 适用：查询单个字段想直接获取字段值列表；查询 ORM 对象想直接获取对象列表而非 Row 包裹。
- **`mappings()`**：将查询结果的每一行转换为字典（实际是 RowMapping 对象），可通过列名访问数据。
  - 适用：需要以字典形式处理数据（如返回 JSON 响应）。

![image.png](图片/day12/image%208.png)

#### 条件查询

**1. 单条件查询**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 3. 条件查询 - 查询id为1的数据
        result = session.execute(select(AiMessage).where(AiMessage.id == 1)).scalars().one()
        print(result)

        # 3. 条件查询 - 查询content中包含 '好' 字的数据
        results = session.execute(select(AiMessage).where(AiMessage.content.like('%好%'))).scalars().all()
        for message in results:
            print(message)
```

`where()` 用于构建查询条件，同样采用面向对象的方式。`one()` 用于返回单条数据，`all()` 用于返回多条数据（封装为列表）。

**2. 多条件查询（and）**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 3. 条件查询 - 查询 session_id 为1 , 并且 role 为 'user' 的消息
        # 方式一: 默认多个条件就是and连接
        results = session.execute(select(AiMessage).where(AiMessage.session_id == 1, AiMessage.role == 'user')).scalars().all()  # 映射成字典
        for message in results:
            print(message)

        # 方式二: 可以使用and_函数来组装多个条件
        results = session.execute(select(AiMessage).where(and_(AiMessage.session_id == 1, AiMessage.role == 'user'))).scalars().all()  # 映射成字典
        for message in results:
            print(message)
```

![image.png](图片/day12/image%201.png)

**注意：**`and_` 是 SQLAlchemy 提供的函数，使用前需导入：`from sqlalchemy import and_`

**3. 多条件查询（or）**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 3. 条件查询 - 查询 id 为8 , 或者 role 为 'user' 的消息
        results = session.execute(select(AiMessage).where(or_(AiMessage.session_id == 1, AiMessage.role == 'user'))).scalars().all()  # 映射成字典
        for message in results:
            print(message)
```

**注意：**`or_` 是 SQLAlchemy 提供的函数，使用前需导入：`from sqlalchemy import and_, or_`

#### 排序查询

排序查询在查询条件之后跟上 `order_by(...)` 并指定排序字段与方式：

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 4. 排序查询 - 查询 id 为8 , 或者 role 为 'user' 的消息, 并根据创建时间进行倒序排序, 创建时间相同, 再根据id升序排序
        results = session.execute(select(AiMessage).where(or_(AiMessage.session_id == 1, AiMessage.role == 'user'))
                    .order_by(AiMessage.create_time.desc(), AiMessage.id.asc())).scalars().all()  # 映射成字典
        for message in results:
            print(message)
```

运行后可在控制台查看生成的 SQL。

![image.png](图片/day12/image%204.png)

#### 分页查询

分页查询需调用两个方法：

- `offset`：指定起始位置（偏移量）。
- `limit`：指定每页展示记录数。

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 8. 分页查询 - 查询 id 为8 , 或者 role 为 'user' 的消息, 返回第一页数据, 每页展示5条记录. ---> limit 0,5 ---> offset(起始索引).limit(每页展示记录数)
        results = session.execute(
            select(AiMessage).where(or_(AiMessage.session_id == 1, AiMessage.role == 'user')).offset(0).limit(5)).scalars().all()
        for message in results:
            print(message)
```

执行后可在控制台查看最终生成的分页查询 SQL。

![image.png](图片/day12/image%209.png)

### 修改

修改一般根据条件更新，例如更新 id 为 1 的消息，将内容更新为 "你好"。

**方式一：**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 5. 修改操作 - 更新id为1的消息，将内容更新为 "你好"
        # 关键字传参, 一个参数一个参数传递
        session.execute(update(AiMessage).where(AiMessage.id == 1).values(content="你好", create_time=datetime.now()))

        # 位置参数, 直接将要更新的字段值, 以字典形式传递
        session.execute(update(AiMessage).where(AiMessage.id == 3).values({'content': 'Hello', 'create_time': datetime.now()}))
        session.commit()
```

执行后可在控制台查看执行的 SQL。

![image.png](图片/day12/image%202.png)

**场景：**适用于根据条件批量更新数据（只操作一次数据库，性能更高）。

**方式二：**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 5. 修改操作 --> 需求: 将ID为2的消息, content修改为 "Hello"
        ai_message = session.get(AiMessage, 2)
        print(ai_message)

        ai_message.content = 'Hello'
        ai_message.create_time = datetime.now()
        session.commit()    # 执行commit的时候, 会自动的将ai_message对象中变更的属性信息, 更新到数据库并提交事务
```

执行后可在控制台查看执行的 SQL。

![image.png](图片/day12/image%206.png)

**场景：**单条记录根据主键更新（需查询一次、更新一次，性能较低）。

### 删除

**1. 根据 id 删除单条记录**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 6. 删除操作 --> 需求: 删除id为10的数据
        session.execute(delete(AiMessage).where(AiMessage.id == 10))
        session.commit()
```

**2. 根据 id 批量删除**

```python
if __name__ == '__main__':
    with Session(engine) as session:
        # 6. 删除操作 --> 需求: 删除掉id为8,9的数据 ----> id in (7,9)
        session.execute(delete(AiMessage).where(AiMessage.id.in_([7, 9])))
        session.commit()
```

## SQLAlchemy案例优化

掌握 SQLAlchemy 基本操作后，下面改造之前的《AI 智能伴侣》项目，将项目中的数据交由 MySQL 数据库存储和管理。

### 准备工作

**1. 在 MySQL 中创建项目数据库（`ai_partner_db`）及表结构**

```sql
create table ai_preset (
  id int primary key auto_increment comment '主键',
  name varchar(50) not null comment '预设名称',
  nick_name varchar(50) not null comment '伴侣昵称',
  nature varchar(500) not null comment '伴侣性格描述',
  sort_order int not null comment '排序顺序',
  create_time datetime not null comment '创建时间'
) comment '伴侣信息预设表';

insert into ai_preset values (1,'东北甜妹','小甜甜','活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心',1,'2026-05-22 22:32:29'),
                               (2,'温柔御姐','诗涵','温柔体贴的南方姑娘，知性优雅，说话轻声细语，善解人意，很会照顾人',2,'2026-05-22 22:32:29'),
                               (3,'傲娇萝莉','萌萌','傲娇又可爱的小萝莉，嘴硬心软，喜欢撒娇卖萌，偶尔会闹点小脾气',3,'2026-05-22 22:32:29'),
                               (4,'霸道总裁','皓辰','高冷霸道的霸道总裁，说话简洁有力，带有占有欲，偶尔会展现温柔的一面',4,'2026-05-22 22:32:29'),
                               (5,'阳光暖男','阳阳','阳光开朗的大男孩，幽默风趣，喜欢运动，充满正能量，总能让人开心',5,'2026-05-22 22:32:29'),
                               (6,'知性姐姐','雅琴','成熟知性的大姐姐，阅历丰富，善于倾听，能给你很好的建议和安慰',6,'2026-05-22 22:32:29'),
                               (7,'痞帅少年','小宇','有点痞帅的少年，爱开玩笑，有点小坏但心地善良，喜欢逗你开心',7,'2026-05-22 22:32:29'),
                               (8,'古风美人','若曦','温柔婉约的古风美人，谈吐优雅，喜欢诗词歌赋，充满古典韵味',8,'2026-05-22 22:32:29'),
                               (9,'理工直男','阿杰','理性耿直的理工男，说话直接，逻辑清晰，虽然有点木讷但很真诚',9,'2026-05-22 22:32:29'),
                               (10,'甜酷女孩','酷儿','又甜又酷的女孩，外表酷炫内心柔软，喜欢新鲜事物，个性十足',10,'2026-05-22 22:32:29');



create table ai_session (
  id int primary key auto_increment comment '主键',
  session_name varchar(50) not null comment '会话名称',
  nick_name varchar(50) not null comment '伴侣昵称',
  nature varchar(500) not null comment '伴侣性格',
  create_time datetime not null comment '创建时间',
  update_time datetime not null comment '更新时间'
) comment '会话信息表';

INSERT INTO ai_session VALUES (1,'2026-05-22_22-36-30','小甜甜','活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心','2026-05-22 22:36:30','2026-05-22 22:48:40'),
                              (2,'2026-05-22_22-48-41','小甜甜','活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心','2026-05-22 22:48:42','2026-05-22 22:49:07'),
                              (3,'2026-06-19_16-39-44','小甜甜','活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心','2026-06-19 16:39:44','2026-06-19 16:39:44');


create table ai_message (
  id int primary key auto_increment comment '主键',
  session_id int not null comment '会话id',
  role varchar(20)  not null comment '消息角色：user-用户，assistant-ai',
  content varchar(500)not null comment '消息内容',
  create_time datetime not null comment '创建时间'
) comment '交互消息表';

INSERT INTO `ai_message` VALUES (1,1,'user','你好','2026-05-22 22:47:58'),
    (2,1,'assistant','哎呀！你可算来了，我都想死你啦！今天咋样，吃没吃好饭呀？','2026-05-22 22:47:58'),
    (3,1,'user','有呢','2026-05-22 22:48:18'),
    (4,1,'assistant','那就好那就好！我可担心你一天光顾着忙活，把吃饭这事给忘了。对了对了，我今儿包了饺子，猪肉大葱的，明儿给你送点儿去呗？','2026-05-22 22:48:18'),
    (5,1,'user','不用了,不爱吃','2026-05-22 22:48:29'),
    (6,1,'assistant','哎呦喂，咋又不爱吃了呢？上回你不是还说挺香的吗？得得得，那你想吃啥直说，姐给你安排！我这儿最近新学了道红烧排骨，可香了！','2026-05-22 22:48:29'),
    (7,1,'user','行吧, 那就排骨吧','2026-05-22 22:48:40'),
    (8,1,'assistant','好嘞！包在我身上！明天一准儿给你送过去，保准让你吃了直呼过瘾！你爱吃甜口还是咸口？我给你整得恰到好处！','2026-05-22 22:48:40'),
    (9,2,'user','你好, 在吗?','2026-05-22 22:48:48'),
    (10,2,'assistant','在呢在呢！想我啦？嘿嘿我刚吃完晚饭，正刷手机呢～你吃了吗？','2026-05-22 22:48:48'),
    (11,2,'user','是的呢','2026-05-22 22:48:53'),
    (12,2,'assistant','哎呦喂，你一说想我我都不好意思了！那啥，要不咱俩出去溜达溜达？今儿个月亮老圆了🌸','2026-05-22 22:48:53'),
    (13,2,'user','去呀,去哪儿呢','2026-05-22 22:49:04'),
    (14,2,'assistant','走走走，去咱常去那个小公园呗！那儿的烧烤摊老板今儿个给我发微信说进了新品种的小龙虾，老好吃了！我请客！','2026-05-22 22:49:04'),
    (15,2,'user','好的.','2026-05-22 22:49:07'),
    (16,2,'assistant','那咱赶紧收拾收拾，你在楼下等我啊！我换件衣裳马上就下来～晚上风大，你多穿点别感冒了，我可心疼了❤️','2026-05-22 22:49:07'),
    (17,3,'user','你好','2026-06-19 17:49:11'),
    (18,3,'assistant','诶呀，这不我家宝贝嘛！今儿个咋样？我正搁这儿琢磨晚上整啥好吃的呢！','2026-06-19 17:49:11'),
    (19,3,'user','烤鱼','2026-06-19 17:51:07'),
    (20,3,'assistant','哎妈呀，你这口味跟我一样儿一样儿的！我知道街角那家烤鱼店刚开张，味儿老正了，要不咱晚上去尝尝？','2026-06-19 17:51:08'),
    (21,3,'user','是吗','2026-06-19 17:57:54'),
    (22,3,'assistant','可不咋地！我昨儿个路过闻着那香味儿，馋得我差点儿没管住腿！去不去？保证不让你后悔！','2026-06-19 17:57:54');
```

**2. 在《AI 智能伴侣》项目中引入 `db.py`（配置 SQLAlchemy 基本信息）**

```python
from datetime import datetime
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase

# 1. 创建引擎(支持异步操作)
engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/ai_partner_db", echo=True)

# 2. 声明模型类
class Base(DeclarativeBase):
    pass

class AiPreset(Base):
    """伴侣预设表"""
    __tablename__ = "ai_preset"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="预设名称")
    nick_name: Mapped[str] = mapped_column(String(50), nullable=False, comment="伴侣昵称")
    nature: Mapped[str] = mapped_column(String(500), nullable=False, comment="伴侣性格描述")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, comment="排序顺序")
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="创建时间")

    def __repr__(self):
        return f"AiPreset(id={self.id}, name={self.name}, nick_name={self.nick_name}, nature={self.nature}, sort_order={self.sort_order}, create_time={self.create_time})"


class AiSession(Base):
    """会话表"""
    __tablename__ = "ai_session"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    session_name: Mapped[str]= mapped_column(String(50), unique=True, nullable=False, comment="会话名称")
    nick_name: Mapped[str] = mapped_column(String(50), nullable=False, default="小甜甜", comment="伴侣昵称")
    nature: Mapped[str] = mapped_column(String(500), nullable=False, default="活泼开朗的东北姑娘", comment="伴侣性格")
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="创建时间")
    update_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="更新时间")

    def __repr__(self):
        return f"AiSession(id={self.id}, session_id={self.session_name}, nick_name={self.nick_name}, nature={self.nature}, create_time={self.create_time}, update_time={self.update_time})"


class AiMessage(Base):
    """消息表"""
    __tablename__ = "ai_message"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    session_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="会话ID")
    role: Mapped[str] = mapped_column(String(20), nullable=False, comment="消息角色：user-用户，assistant-AI")
    content: Mapped[str] = mapped_column(String(500), nullable=False, comment="消息内容")
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="创建时间")

    def __repr__(self):
        return f"AiMessage(id={self.id}, session_id={self.session_id}, role={self.role}, content={self.content}, create_time={self.create_time})"

# 3. 会话工厂(支持异步操作)
session_factory = async_sessionmaker(engine)
```

**注意：**引入 `db.py` 后，需把其中配置的数据库用户名、密码、数据库名改为你自己的。

**异步操作说明：**项目中对数据库的增删改查可能较耗时，为提升处理效率，采用异步操作。入门程序使用 `pymysql` 驱动与 `create_engine`（同步），如需支持异步，需将 `pymysql` 换成 `aiomysql`、`create_engine` 换成 `create_async_engine`。

**会话工厂说明：**基本操作中每次都基于 `Session(engine)` 实例化一个 Session。项目中推荐使用 SQLAlchemy 提供的会话工厂创建 Session，通过 `session_factory = async_sessionmaker(engine)` 获取会话工厂，再从中获取 Session（预配置、无需重复传参、统一配置管理所有会话）。

**3. 安装 MySQL 异步操作客户端依赖**

```bash
uv add aiomysql cryptography
```

### 代码优化

#### 加载预设伴侣列表

改造加载伴侣信息列表功能：删除之前从文件加载数据的代码，改为从数据库加载，分三步：

- 获取 Session
- 基于 Session 操作数据库，执行查询
- 关闭 Session

```python
@app.get("/api/presets",summary="伴侣预设信息预览")
async def load_presets()->ApiResponse:
    logging.info("获取伴侣预设信息列表")
    # 获取session
    session = session_factory()

    # 执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    # 释放资源
    await session.close()

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)
```

**注意：**异步编程中，`await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc())).scalars().all()` 不能直接链式调用 `.scalars().all()` 获取结果。因为 `await` 只作用于紧跟其后的第一个表达式，而 `session.execute` 返回的是协程对象（没有 `scalars` 方法）。需先等待协程执行完毕拿到结果，再调用 `.scalars().all()`。

改造后重启服务即可测试，左侧预设模板可正常展示，控制台也会输出访问页面时最终执行的 SQL。

![image.png](图片/day12/image%207.png)

#### 操作优化

##### 问题分析

完成加载预设伴侣信息列表后，回头看代码，核心就是三步：获取 session、执行业务操作、关闭 session。

![image.png](图片/day12/image%203.png)

其中"获取 session"和"关闭 session"在所有涉及数据库操作的功能中都是固定且重复的。也就是说，每个功能接口在访问路由函数前后都需要获取并关闭 session，会存在大量重复代码。

##### 解决方案 Depends

可通过 FastAPI 提供的依赖注入 **`Depends`** 解决这个问题。

**Depends 是 FastAPI 的依赖注入（Dependency Injection）机制，用于在路由处理函数执行前自动获取所需资源或执行初始化逻辑，实现"声明式依赖"。**

**简单说：你只需声明"我需要什么"，FastAPI 负责"怎么拿"。**

具体操作分两步：

**1. 定义一个函数，负责管理 session（可定义在 `db.py` 模块中）**

```python
# 定义函数: 获取会话对象session
async def get_session():
    session = session_factory()
    try:
        yield session  #暂停函数,返回session
    except Exception as e:
        await session.rollback()
        raise
    finally:
        await session.close()
```

**2. 在业务接口中，基于 Depends 注入资源**

```python
@app.get("/api/presets",summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session))->ApiResponse:

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list = jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)
```

**执行流程：**

1. 请求到达 `/api/presets`
2. FastAPI 看到 `session: AsyncSession = Depends(get_session)`，先调用 `get_session()`
3. `get_session()` 返回一个数据库 `AsyncSession` 对象
4. FastAPI 把该对象注入到 `session` 参数中
5. 路由函数才真正开始执行
6. 执行完毕后，再执行 `get_session()` 中 `finally` 块的关闭 session

**Depends = "我需要这个，先帮我准备好"。它把"获取资源"和"使用资源"分离，让路由函数专注业务逻辑，框架负责资源（DB 连接、鉴权、日志等）的自动装配。**

##### 生成器 yield

- **生成器（Generator）** 是一种特殊的迭代器（基于 `yield`），不会一次性生成所有数据，而是记住当前执行位置，每次请求时才计算下一个值。

```python
def my_generator():
    print("开始执行")
    yield 1          # 暂停，返回1
    print("继续执行")
    yield 2          # 暂停，返回2
    print("结束执行")
    yield 3

gen = my_generator()  # 此时函数并未执行，只是创建了生成器对象
print("获取到结果: ", next(gen))
print("获取到结果: ", next(gen))
print("获取到结果: ", next(gen))
```

最终运行输出：

![image.png](图片/day12/image.png)

**yield 生成器的核心机制：**`yield` 就像函数的"暂停按钮"。

| **关键字** | **行为**                                         | **函数状态** |
| ---------- | ------------------------------------------------ | ------------ |
| `return`   | 返回值，函数结束，所有局部变量销毁               | 死亡         |
| `yield`    | 返回值，函数暂停，保留所有局部变量和当前执行位置 | 挂起         |

**yield 生成器的优势：**惰性执行，按需计算，占用内存小。

在 `get_session` 函数中使用 `yield` 生成器：

```python
# 定义函数: 获取会话对象session
async def get_session():
    session = session_factory()
    try:
        yield session  #暂停函数,返回session
    except Exception as e:
        await session.rollback()
        raise
    finally:
        await session.close()
```

由于 `session.close()` 写在 `finally` 代码块中，无论程序是否报错，`session.close()` 都一定会执行，资源可正常关闭。

"yield 是函数的'暂停键'。return 是'关门走人'，yield 是'把东西递出去，人还留在屋里'。"

##### 补充：链式依赖注入

**链式依赖注入：一个函数可以依赖另一个函数，形成依赖链。例如：A 函数 → B 函数 → C 函数 → D 函数。**

运行流程：

- 运行 A 函数时发现依赖 B 函数，会在 A 之前先执行 B。
- 运行 B 函数时发现依赖 C 函数，会在 B 之前先执行 C。
- 运行 C 函数时发现依赖 D 函数，会在 C 之前先执行 D。
- 最终先运行 D，再 C、再 B，最后执行 A（类似俄罗斯套娃）。FastAPI 的 Depends 支持这种链式依赖。

**演示代码：**

```python
def req_info(request:Request):  # 执行中, FastAPI 自动把当前请求的 Request 对象传给 req_info
    return { "url": request.url, "method": request.method }

# 4. 获取会话对象session
async def get_session(info: dict[str, str] = Depends(req_info)):
    print(f"本次操作数据库对应的请求信息为: {info}")
    session = session_factory()
    try:
        yield session  # 暂停函数,返回session
    except Exception as e:
        await session.rollback()
        raise
    finally:
        await session.close()

 #3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
@router.get("/presets",summary="伴侣预设信息预览")
async def load_presets(request: Request, session: AsyncSession = Depends(get_session))->ApiResponse:

    logging.info(f"请求信息: {request.method}, 请求路径: {request.url}")

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)
```

具体执行流程：

![image.png](图片/day12/image%2010.png)

#### 获取会话列表

用相同的改造思路改造获取会话列表功能：

```python
#6.加载历史会话列表
@app.get("/api/sessions",summary="加载历史会话列表")
async def load_sessions(session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info("加载历史会话列表")

    session_result = await session.execute(select(AiSession.session_name).order_by(AiSession.session_name.desc()))
    session_list = session_result.scalars().all()   # scalars 获取的就是第一列的数据

    return ApiResponse(code=200,message="加载历史会话列表成功",data=session_list)
```

#### 创建会话

改造 `create_session`，创建会话的逻辑：

```python
@app.post("/api/sessions",summary="创建会话")
async def create_session(request: CreateSessionModel, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"创建会话,{request.nick_name}:{request.nature}")

    # 1.生成会话名称--->2026-06-23_14-50-09
    session_name=generate_session_name()

    ai_session = AiSession(session_name=session_name,nick_name=request.nick_name,nature=request.nature,create_time=datetime.now(),update_time=datetime.now())
    session.add(ai_session)
    await session.commit()  # 提交数据

    #3.返回
    return ApiResponse(code=200,message="创建会话成功",data=session_name)
```

#### 加载指定会话

```python
@app.get("/api/sessions/{session_name}")
async def load_session(session_name: str , session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"加载指定会话数据:{session_name}")

    #获取会话基本数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == session_name))
    ai_session = session_result.scalars().one()

    #获取会话信息
    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    #3.组装数据
    session_data={
        "nick_name":ai_session.nick_name,
        "nature":ai_session.nature,
        "session_name":ai_session.session_name,
        "messages":[{"role":i.role,"content":i.content} for i in ai_messages]
    }
    return ApiResponse(code=200,message="加载指定会话数据成功",data=session_data)
```

#### 删除会话

删除会话时需删除两部分数据：该会话对应的所有消息数据，以及该会话本身的数据。

```python
#8.删除指定会话数据
@app.delete("/api/sessions/{session_name}")
async def delete_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"删除指定会话数据:{session_name}")

    #查询基本信息 拿到id
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == session_name))
    ai_session = session_result.scalars().one()

    #删除该条对应的会话信息
    await session.execute(delete(AiMessage).where(AiMessage.session_id == ai_session.id))

    #删除基本信息
    await session.execute(delete(AiSession).where(AiSession.id == ai_session.id))

    # 提交事务
    await session.commit()

    return ApiResponse(code=200,message="删除指定会话数据成功",data=None)
```

#### 3.2.7 与AI交互

```python
@app.post("/api/chat",summary="与AI大模型交互",response_model=ApiResponse)
async def chat(request: ChatRequestModel, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"与AI大模型交互,{request.session_name}-{request.message}-{request.nick_name}-{request.nature}")

    # 1. 加载会话数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == request.session_name))
    ai_session = session_result.scalars().one()

    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    session_data=[{"role": msg.role,"content": msg.content} for msg in ai_messages]

    #组装系统提示词
    system_prompt=SYSTEM_PROMPT % (request.nick_name,request.nature)

    #构建与AI交互的消息列表
    messages=[ {"role":"system","content":system_prompt}]    #系统提示词
    for msg in session_data: #历史会话信息
        messages.append(msg)
    messages.append({"role":"user","content":request.message}) #用户最新消息

    logging.info(f"------------->请求的会话信息:{messages}")
    #调用deekseek
    response=client.chat.completions.create(
        model="deepseek-v4-pro",
        messages = messages,
        stream = False,
        reasoning_effort = "high",
        extra_body = {"thinking": {"type": "disabled"}}
    )
    #获取响应数据
    ai_response_data=response.choices[0].message.content  #ai的回复


    #插入两条信息 user和assistant
    session.add(AiMessage(session_id=ai_session.id,role="user",content=request.message, create_time=datetime.now()))        # type:ignore
    session.add(AiMessage(session_id=ai_session.id,role="assistant",content=ai_response_data, create_time=datetime.now()))  # type:ignore

    # 更新性格,昵称
    ai_session.nature = request.nature
    ai_session.nick_name = request.nick_name

    # 提交数据
    await session.commit()

    #响应数据到前端
    return ApiResponse(code=200,message="操作成功",data=ai_response_data)
```

至此，《AI 智能伴侣》项目中的所有数据都已交由数据库存储和管理，项目全部功能实现完毕。
