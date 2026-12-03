---
title: "day12. Python-AI应用实战"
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

# day12. Python-AI应用实战

## 1. 本节要点

- 复盘并优化课程已有案例，梳理其完整操作流程（必做）
- 基于 SQLAlchemy + MySQL 完成员工表（emp）的 12 项增删改查练习
- 将 AI 智能伴侣剩余功能改造为操作数据库（选做，下次课详解）
- 基于 FastAPI + SQLAlchemy + MySQL 开发书籍管理系统，包含查询 / 新增 / 删除接口与 nginx 前端部署（选做）

## 2. 课程案例优化改造【必须】

优化完成课程的案例优化改造，并梳理清楚其操作。

## 3. SQLAlchemy 员工表增删改查练习【必须】

创建数据库 `db_01`，导入表数据，基于 SQLAlchemy 完成如下增删改查操作。

```SQL
-- 员工表
create table emp (
  id int unsigned primary key auto_increment comment '主键',
  name varchar(10) not null comment '姓名',
  gender tinyint unsigned not null comment '性别, 1:男, 2:女',
  job tinyint unsigned comment '职位, 1:班主任, 2:讲师, 3:学工主管, 4:教研主管, 5:咨询师',
  salary int unsigned not null comment '薪资',
  entry_date date comment '入职日期',
  create_time datetime comment '创建时间',
  update_time datetime comment '更新时间'
)  comment '员工信息表';

INSERT INTO emp (id, name, gender, job, salary, entry_date, create_time, update_time) VALUES
       (1,'夫子',1,4,30000,'2005-08-19','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (2,'颜瑟',1,3,18000,'2010-03-22','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (3,'君陌',1,2,22000,'2015-09-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (4,'李慢慢',1,2,17000,'2018-12-25','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (5,'叶红鱼',2,2,21000,'2013-07-14','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (6,'柳白',1,2,13000,'2021-04-17','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (7,'余帘',2,2,14500,'2020-10-31','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (8,'宁缺',1,1,6800,'2022-06-11','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (9,'李渔',2,1,4500,'2024-02-28','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (10,'唐小棠',2,1,6000,'2017-05-09','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (11,'陈皮皮',1,1,4700,'2025-01-15','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (12,'桑桑',2,5,8000,'2023-08-08','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (13,'莫山山',2,5,6500,'2020-10-31','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (14,'隆庆',1,5,5500,'2016-09-22','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (15,'夏侯',1,5,7500,'2011-12-12','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (16,'曲妮',2,5,6800,'2024-06-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (17,'何明池',1,5,6200,'2019-03-19','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (18,'陆晨迦',2,5,5800,'2015-09-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (19,'唐王',1,5,6800,'2022-07-07','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (20,'卫光明',1,2,19000,'2009-11-11','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (21,'朝小树',1,2,18500,'2020-05-05','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (22,'夏天',2,1,5500,'2014-08-16','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (23,'钟大俊',1,1,5500,'2015-09-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (24,'柯浩然',2,2,21000,'2023-01-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (25,'齐四',1,1,6500,'2018-10-10','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (26,'叶苏',1,5,5200,'2025-03-03','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (27,'七念',2,5,5500,'2015-06-18','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (28,'程立雪',2,5,6000,'2012-09-09','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (29,'观主',1,2,21000,'2007-07-07','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (30,'熊初墨',1,5,7000,'2024-04-04','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (31,'水珠儿',1,2,5000,'2019-09-23','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (32,'徐崇山',1,NULL,13000,'2021-12-25','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (33,'司徒依兰',2,NULL,22500,'2013-03-21','2026-06-16 16:30:39','2026-06-16 16:30:39');
```

```Python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from sqlalchemy import create_engine, Integer, String, Date, DateTime, select, update, delete
from datetime import date, datetime

# 1. 创建引擎 - 管理数据库连接信息
engine = create_engine("mysql+pymysql://root:1234@localhost:3306/db_01", echo=True)  # 输出生成的SQL

# 2. 映射类与表的关系, 类中的属性与表中字段的关系 --> 所有映射类都需要继承Base
class Base(DeclarativeBase):
    pass

class Emp(Base):
    __tablename__ = "emp"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(10), nullable=False, comment="姓名")
    gender: Mapped[int] = mapped_column(Integer, nullable=False, comment="性别, 1:男, 2:女")
    job: Mapped[int] = mapped_column(Integer, nullable=True, comment="职位, 1:班主任, 2:讲师, 3:学工主管, 4:教研主管, 5:咨询师")
    salary: Mapped[int] = mapped_column(Integer, nullable=False, comment="薪资")
    entry_date: Mapped[date] = mapped_column(Date, nullable=True, comment="入职日期")
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=True, comment="创建时间")
    update_time: Mapped[datetime] = mapped_column(DateTime, nullable=True, comment="更新时间")

    def __repr__(self):
        return f"<Emp(id={self.id}, name={self.name}, gender={self.gender}, job={self.job}, salary={self.salary}, entry_date={self.entry_date}, create_time={self.create_time}, update_time={self.update_time})>"


if __name__ == '__main__':

    with Session(engine) as session:
        #  1. 查询所有姓"李"的员工记录
        #  2. 查询薪资高于20000的男性员工信息
        #  3. 查询同时满足 性别为女 且 职位是班主任 的员工
        #  4. 查询薪资在5000-8000之间的咨询师（job=5）姓名 和 薪资, 并且按照薪资倒序排序
        #  5. 显示所有 女性 员工的信息，按薪资从高到低排序, 如果薪资相同再按入门日期升序排序
        #  6. 查询 2010-01-01 年之后入职 并且 性别为女 并且 姓名为两个字的 员工姓名, 薪资, 职位
        #  7. 查询所有姓名为两个字, 并且薪资在 10000 到 20000 之间 的信息 , 并根据入职时间降序排序
        #  8. 查询性别为女 , 职位为班主任的员工信息, 并且根据入职时间升序排序, 入职时间相同, 再按照薪资降序排序
        #  9. 查询所有姓名为三个字, 并且入职时间在 '2010-01-01' 到 '2020-01-01' 之间入职 的信息 , 并根据入职时间降序排序
        #  10. 往表中插入2条数据 , 数据内容自己指定
        #  11. 修改id为 2,3,4,5,6 员工的数据, 将其职位调整为 '讲师', 入职时间调整为2026-01-01, 更新时间设置为当前时间 ;
        #  12. 删除id为 30, 31, 32, 33的员工信息
```

## 4. AI 智能伴侣改造为操作数据库【选做】

可以尝试着，完成 AI 智能伴侣剩下的功能改造，调整为操作数据库中的数据。（先尝试做，下次上课会详细讲解）

## 5. 书籍管理系统开发（FastAPI + SQLAlchemy + MySQL）【先不做】

### 5.1 需求

- **需求说明**：开发一个书籍管理系统，使用 Python + FastAPI + SQLAlchemy 搭建后端服务，配合着前端页面（nginx 部署）完成页面展示。书籍数据存储在 MySQL 数据库中。
- **最终效果**：浏览器访问 `http://localhost:99`，可以看到书籍列表，可以新增书籍、删除书籍。

![image.png](图片/day12/image.png)

- **目录说明**：

```Python
book-project/
  |-  db.py        # SQLAlchemy的基本配置信息
  └── main.py      # 后端核心代码（所有接口写在这一个文件里）
```

### 5.2 准备

- 在数据库中创建 `tb_book` 表，并导入如下测试数据：

```SQL
CREATE TABLE tb_book (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    title VARCHAR(100) NOT NULL COMMENT '书名',
    author VARCHAR(50) NOT NULL COMMENT '作者',
    publisher VARCHAR(100) NOT NULL COMMENT '出版社',
    total_pages INT NOT NULL COMMENT '总页数',
    price float(5,2) NOT NULL COMMENT '价格'
) COMMENT '书籍信息表';


INSERT INTO tb_book (id, title, author, publisher, total_pages, price) VALUES
    (1, 'Python入门', '龟叔', '人民大学出版社', 561, 38.80),
    (2, 'LangChain进阶', '利彭斯', '北京通讯出版社', 342, 89.90),
    (3, 'LangGraph', '王林', '浙江大学出版社', 453, 69.90),
    (4, 'Agent Skills实战', '虎咆', '教育出版社', 439, 59.80),
    (5, 'MCP-Servers指南', '韩立', '国家图书出版社', 328, 65.50),
    (6, 'C++从入门到大神', '李慕婉', '清华大学出版社', 653, 100.00);
```

- 在新项目中，安装相关依赖，执行命令：

```Python
uv add fastapi uvicorn sqlalchemy aiomysql cryptography
```

- `db.py` 中已经完成 SQLAlchemy 的基本配置【已提供】：

```Python
from sqlalchemy import Integer, String, Float
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# SQLAlchemy - 支持异步操作
# 创建引擎
engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/db002", echo=True)  # 输出生成的SQL

# 映射类与表的关系, 类中的属性与表中字段的关系
class Base(DeclarativeBase):
    pass
class TbBook(Base):
    __tablename__ = "tb_book"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="编号")
    title: Mapped[str] = mapped_column(String(100), nullable=False, comment="标题")
    author: Mapped[str] = mapped_column(String(100), nullable=False, comment="作者")
    publisher: Mapped[str] = mapped_column(String(100), nullable=False, comment="出版社")
    total_pages: Mapped[int] = mapped_column(Integer, nullable=False, comment="总页数")
    price: Mapped[float] = mapped_column(Float, nullable=False, comment="价格")

    def __repr__(self):
        return f"<Book(id={self.id}, title={self.title}, author={self.author}, publisher={self.publisher}, total_pages={self.total_pages}, price={self.price})>"

# 异步会话工厂
session_factory = async_sessionmaker(engine)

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

- `main.py` 中需要完成如下三个功能的开发，需要自己定义 Pydantic 模型、定义 API 接口：

```Python
import logging
from typing import Any
from fastapi import FastAPI, Depends
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_session, TbBook

# 配置日志基础信息
logging.basicConfig(
    level=logging.INFO,     # 级别, 控制日志开关 【 指定级别及以上级别的日志才会输出 】
    format="%(asctime)s - %(levelname)s - 【 %(filename)s:%(lineno)d 】 - %(message)s"
)

# 创建FastAPI实例
app = FastAPI(title="书籍管理", description="该项目用户管理书籍信息", version="V1.0")

# Pydantic 模型 - 统一响应结果 ApiResponse 、BookModel



# ==================== API接口-操作函数(绑定路径与函数) ====================
# 1. 查询全部书籍信息 --> GET  /api/books






# 2. 新增书籍 --> POST /api/books ; 请求参数: {"id": "BK001", "title": "...", "author": "...", "publisher": "...", "total_pages": 360, "price": 39.50}






# 3. 删除书籍 --> DELETE /api/books/7 , /api/books/8






# 启动FastAPI服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

### 5.3 需要实现的功能

如下功能，请严格根据提供的接口文档进行开发。

#### 功能一：查询全部书籍列表

- **接口地址**: `/api/books`
- **请求方式**: `GET`
- **接口描述**: 读取 JSON 文件，返回全部书籍，不需要查询条件
- **请求参数**: 无
- **请求示例**: `/api/books`
- **响应示例**:

```JSON
{
  "code": 200,
  "message": "请求成功",
  "data": [
    {
      "id": 1,
      "title": "Python入门",
      "author": "龟叔",
      "publisher": "人民大学出版社",
      "total_pages": 561,
      "price": 38.8
    },
    {
      "id": 2,
      "title": "LangChain进阶",
      "author": "利彭斯",
      "publisher": "北京通讯出版社",
      "total_pages": 342,
      "price": 89.9
    }
  ]
}
```

响应中的 `data` 是一个数组，每个元素是一条书籍记录。

#### 功能二：新增书籍

- **接口地址**: `/api/books`
- **请求方式**: `POST`
- **接口描述**: 新增一本图书信息，编号由用户录入
- **请求参数**: 无
- **请求示例**:

```JSON
{
    "title": "百年孤独",
    "author": "加西亚·马尔克斯",
    "publisher": "南海出版公司",
    "total_pages": 360,
    "price": 39.50
}
```

- **响应示例**:

```Python
{
    "code": 200,
    "message": "新增成功",
    "data": null
}
```

#### 功能三：根据 ID 删除书籍

- **接口地址**: `/api/books/{book_id}`
- **请求方式**: `DELETE`
- **接口描述**: 根据编号删除指定的书籍
- **请求示例**: `DELETE /api/books/15`
- **响应示例**:

```Python
{
    "code": 200,
    "message": "删除成功",
    "data": null
}
```
