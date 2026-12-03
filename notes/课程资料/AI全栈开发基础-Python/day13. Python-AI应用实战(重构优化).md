---
title: "day13. Python-AI应用实战(重构优化)"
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

# day13. Python-AI应用实战(重构优化)

## 1. 本节要点

- 以《AI智能伴侣》案例为背景，理解为什么要把集中式代码重构为模块化结构
- 两种拆分方式：拆分模块（平铺多个 py 文件）与拆分包（用包归类管理），后者适合持续演进的项目
- 将数据库配置、ORM 模型、Pydantic 模型、工具函数、AI 交互配置按职责拆分到 `db`、`schemas`、`utils`、`ai` 四个包
- 使用 FastAPI 的 `APIRouter` 把路由函数从 `main.py` 拆分到 `routers` 包，主应用通过 `include_router` 挂载
- 使用 FastAPI 生命周期（Lifespan）控制数据库连接池的创建与销毁时机，避免过早创建或迟迟不释放
- 重构后 `main.py` 只负责创建实例、基础配置与启动，业务逻辑下沉到各包，遵循单一职责原则

## 2. 项目重构优化

在前面阶段的案例中，开发了《AI智能伴侣》这样一个小的 AI 应用，并实现了核心功能：加载伴侣预设信息、创建会话、与 AI 交互、加载会话列表、加载指定会话、删除会话等。

![image.png](图片/day13/image%201.png)

### 2.1 代码现状

在案例开发初期，因功能较少，没有考虑整体结构与可维护性，所有代码集中写在了一两个 Python 文件中。

以 `db.py` 为例，它存放 SQLAlchemy 的数据库连接信息与 ORM 模型映射：

```Python
from datetime import datetime
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase

# 1. 创建引擎(支持异步操作)
engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4", echo=True)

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

# 4. 获取会话对象session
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

`main.py` 则存放 FastAPI 的核心业务：实例创建、日志配置、Pydantic 模型、系统提示词与客户端、工具函数、API 接口、启动代码等。

```Python
import os.path
from datetime import datetime
from typing import Any
from fastapi import FastAPI, Request, Depends
from fastapi.encoders import jsonable_encoder
from openai import OpenAI
from pydantic import BaseModel
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录
from db import session_factory, AiSession, AiPreset, AiMessage, get_session

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,     # 日志级别 记录的是当前级别及以上级别的日志
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"   # 日志输出的格式
)
logging.getLogger("sqlalchemy.engine").propagate=False


#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")

# ------------------------Pydantic模型定义---------------------------------
# 统一响应的结果-封装
class ApiResponse(BaseModel):
    code:int =200  #状态码
    message:str ="操作成功"   #提示信息
    data:Any =None  #返回数据
#封装创建对话的数据信息
class CreateSessionModel(BaseModel):
    nick_name:str
    nature: str
#会话响应信息
class ChatRequestModel(BaseModel):
    session_name:str #会话名称
    message:str      #用户信息
    nick_name:str   #昵称
    nature:str    #性格



#------------------------------------------------------------------------
#声明会话名称
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

#-------------------------------------------------------------------------
# 创建OpenAI客户端
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")
# 系统提示词
SYSTEM_PROMPT = """
    你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。
    规则：
        1. 每次只回1条消息
        2. 禁止任何场景或状态描述性文字
        3. 匹配用户的语言
        4. 回复简短，像微信聊天一样
        5. 有需要的话可以用❤️🌸等emoji表情
        6. 用符合伴侣性格的方式对话
        7. 回复的内容, 要充分体现伴侣的性格特征
        8. 不要太肉麻（比如想你之类的，就日常聊天）
    伴侣性格：
        - %s
    你必须严格遵守上述规则来回复用户。
"""



#3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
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



@app.get("/api/presets",summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session))->ApiResponse:

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)


#4.创建会话>会话名称------>将该会话的数据信息，保存到文件中；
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


#5.与AI大模型交互
@app.post("/api/chat",summary="与AI大模型交互",response_model=ApiResponse)
async def chat(request:ChatRequestModel,session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"与AI大模型交互,{request.session_name}-{request.message}-{request.nick_name}-{request.nature}")

    # 1. 加载会话数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == request.session_name))
    ai_session = session_result.scalars().one()

    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    session_data=[{"role":i.role,"content":i.content}for i in ai_messages]

    #组装系统提示词
    system_prompt=SYSTEM_PROMPT % (request.nick_name,request.nature)

    #构建与AI交互的消息列表
    messages=[ {"role":"system","content":system_prompt}]    ##系统提示词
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



#6.加载历史会话列表
@app.get("/api/sessions",summary="加载历史会话列表")
async def load_sessions(session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info("加载历史会话列表")

    session_result = await session.execute(select(AiSession.session_name).order_by(AiSession.session_name.desc()))
    session_list = session_result.scalars().all()   # scalars 获取的就是第一列的数据

    return ApiResponse(code=200,message="加载历史会话列表成功",data=session_list)



#7.加载指定会话数据  --->/api/sessions/2026-06-24_08-52-27，/api/sessions/2026-06-24_08-56-09--->路径参数
@app.get("/api/sessions/{session_name}")
async def load_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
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

# 统一处理异常信息
@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(content={"code": 500, "message": "服务器内部错误"})


# 启动服务
if __name__ =='__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000) #access_log=False 禁用日志
```

在小案例中，把代码集中在一个文件里没有问题；但在真实的企业项目中，功能模块众多，多人协作时若都操作同一个文件，代码将变得混乱不堪、难以维护。解决方法是在项目设计阶段就按职责把项目拆分为多个模块。

### 2.2 优化思路

将案例代码（SQLAlchemy 配置、ORM 模型、FastAPI 实例、日志配置、Pydantic 模型、AI 交互配置与客户端、工具函数、API 接口、启动代码等）按作用与职责拆分。拆分有两种方式：平铺多个模块，或用包对模块归类。

#### 2.2.1 方式一：拆分模块

把大的 py 文件按职责拆分为若干 py 文件，每个文件各司其职：

```Python
ai_partner/
  ├── config.py          # 与AI交互配置信息
  ├── database.py        # SQLALchemy链接数据库信息
  ├── models.py          # 多个ORM模型挤在一起
  ├── schemas.py         # 多个Pydantic模型挤在一起
  ├── presets_route.py   # 伴侣预设信息处理的API接口
  ├── sessions_route.py  # 会话管理的API接口
  ├── chat_route.py      # 与AI交互的API接口
  └── main.py            # 程序运行的入口
```

这种方式看似简单，但存在模块膨胀、难以维护的问题。以 `models.py` 为例，目前只有 3 个模型，但将来可能扩展到几十个，一旦模型超过 5~6 个，单个文件就会难以维护。对于会随业务持续增长的结构，应使用包进行归类管理。

#### 2.2.2 方式二：拆分包

包本质就是一个文件夹，用来对多个 Python 模块归类管理，增强可维护性。案例可拆分为如下包结构：

```Python
ai_partner/
  ├── app
  |    ├── db                     # 该包存放数据库操作的代码
  |        ├── __init__.py
  |        ├── database.py        # SQLALchemy链接数据库信息
  |        └── models.py         # 定义ORM模型 (如果模型比较多, 就可以再次根据业务拆分为多个py文件)
  |    ├── routers                # 该包存放各个业务模块的API接口(路由)
  |        ├── __init__.py
  |        ├── presets.py        # SQLALchemy链接数据库信息
  |        ├── sessions.py        # 多个ORM模型挤在一起
  |        └── chat.py            # SQLALchemy链接数据库信息
  |    ├── schemas                # 该包存放各个业务模型对应的Pydantic模型
  |        ├── __init__.py
  |        └── schemas.py         # 定义Pydantic模型 (如果模型比较多, 就可以再次根据业务拆分为多个py文件)
  |    ├── utils                  # 该包存放工具函数
  |        ├── __init__.py
  |        └── commmon.py        # 通用的工具函数存放位置
  ├── static
  └── main.py                     # 程序运行的入口
```

每个包中都有一个 `__init__.py` 文件，用于标记包目录并描述包的信息。在该文件中可以定义对外暴露的功能（将来导入时简化写法），也可以控制外部 `import *` 的行为。

两种拆分方式在企业开发中都有使用，且并不互斥，适用于不同场景：平铺模块适合"一次性脚本"，包结构适合"持续演进的项目"（实际项目往往先按方式一拆，发现还不够用，再升级到方式二）。

### 2.3 代码实现

下面基于《AI智能伴侣》案例，讲解模块化的重构方案，先重构 SQLAlchemy 操作数据库的配置信息。

#### 2.3.1 SQLAlchemy 配置代码重构

1. 创建 `app` 目录，用于存放项目中的包与 Python 模块。

2. 在 `app` 目录下创建 `db` 包（包下需新建 `__init__.py`），用于存放 SQLAlchemy 配置信息（基本配置与 ORM 模型）。

![image.png](图片/day13/image.png)

3. 在 `db` 包下创建 `database.py`，仅存放 SQLAlchemy 基本配置。

```Python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# 1. 创建引擎(支持异步操作)
engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4", echo=True)

# 2. 声明模型类(父类)
class Base(DeclarativeBase):
    pass

# 3. 会话工厂(支持异步操作)
session_factory = async_sessionmaker(engine)

# 4. 获取会话对象session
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

4. 在 `db` 包下创建 `models.py`，仅存放与数据表映射的模型。

```Python
from datetime import datetime
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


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
    session_name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="会话名称")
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
```

该模块用到了同包下 `database.py` 的 `Base` 类，需将其导入（`from app.db.database import Base`，其中 `.` 表示当前目录）。

5. 在 `db` 包的 `__init__.py` 中，定义对外暴露的功能并控制 `import *` 行为。

```Python
# 定义对外暴露的功能
from .database import Base, get_session
from .models import AiPreset, AiSession, AiMessage

# 控制 import * 的导入行为
__all__ = ["Base", "get_session", "AiPreset", "AiSession", "AiMessage"]
```

6. 同步修改 `main.py` 的导入，改为从 `app.db` 包导入。

```Python
import os.path
from datetime import datetime
from typing import Any
from fastapi import FastAPI, Request, Depends
from fastapi.encoders import jsonable_encoder
from openai import OpenAI
from pydantic import BaseModel
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录

# from db import session_factory, AiSession, AiPreset, AiMessage, get_session
from app.db import get_session, AiPreset, AiSession, AiMessage


#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,     # 日志级别 记录的是当前级别及以上级别的日志
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"   # 日志输出的格式
)
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False


#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")
#挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")
```

完成本步后，可启动服务做功能测试；若所有功能正常运行，说明本次重构无误，再继续下一步。

#### 2.3.2 FastAPI 中 Pydantic 模型抽取重构

1. 在 `app` 目录下创建 `schemas` 包（包下需新建 `__init__.py`），用于存放 FastAPI 的 Pydantic 模型。

![image.png](图片/day13/image%208.png)

2. 在 `schemas` 包下创建 `schemas.py`，仅存放 Pydantic 模型（从 `main.py` 抽取而来）。

```Python
from typing import Any
from pydantic import BaseModel

# ------------------------Pydantic模型定义---------------------------------
# 统一响应的结果-封装
class ApiResponse(BaseModel):
    code:int =200           # 状态码
    message:str ="操作成功"   # 提示信息
    data:Any =None          # 返回数据

#封装创建对话的数据信息
class CreateSessionModel(BaseModel):
    nick_name:str
    nature: str

#会话响应信息
class ChatRequestModel(BaseModel):
    session_name:str    # 会话名称
    message:str         # 用户信息
    nick_name:str       # 昵称
    nature:str          # 性格
```

3. 在 `schemas` 包的 `__init__.py` 中定义对外暴露的功能与 `import *` 行为。

```Python
# 定义对外暴露的功能
from .schemas import ApiResponse, ChatRequestModel, CreateSessionModel

# 控制 import * 的导入行为
__all__ = ["ApiResponse", "ChatRequestModel", "CreateSessionModel"]
```

4. 同步修改 `main.py` 的导入，改为从 `app.schemas` 包导入。

```Python
import os.path
from datetime import datetime
from fastapi import FastAPI, Request, Depends
from fastapi.encoders import jsonable_encoder
from openai import OpenAI
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录

# from app.db.database import session_factory, AiSession, AiPreset, AiMessage, get_session
from app.db import get_session, AiPreset, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel, CreateSessionModel

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,     # 日志级别 记录的是当前级别及以上级别的日志
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"   # 日志输出的格式
)
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False


#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")
#挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")
```

完成本步后，同样启动服务做功能测试，确认无误再继续。

#### 2.3.3 工具函数抽取重构

1. 在 `app` 目录下创建 `utils` 包（包下需新建 `__init__.py`），用于存放工具函数。

![image.png](图片/day13/image%2010.png)

2. 在 `utils` 包下创建 `utils.py`，仅存放工具函数（从 `main.py` 抽取）。

```Python
from datetime import datetime

#生成会话名称
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
```

3. 在 `utils` 包的 `__init__.py` 中定义对外暴露的功能与 `import *` 行为。

```Python
# 定义对外暴露的功能
from .utils import generate_session_name

# 控制 import * 的导入行为
__all__ = ["generate_session_name"]
```

4. 同步修改 `main.py` 的导入，加入 `app.utils` 的导入。

```Python
import os.path
from datetime import datetime
from fastapi import FastAPI, Request, Depends
from fastapi.encoders import jsonable_encoder
from openai import OpenAI
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录

# from app.db.database import session_factory, AiSession, AiPreset, AiMessage, get_session
from app.db import get_session, AiPreset, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel, CreateSessionModel
from app.utils import generate_session_name

# 常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,     # 日志级别 记录的是当前级别及以上级别的日志
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"   # 日志输出的格式
)
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False


# 1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")
# 挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")
```

完成本步后，启动服务做功能测试确认。

#### 2.3.4 AI 交互基础信息抽取重构

1. 在 `app` 目录下创建 `ai` 包（包下需新建 `__init__.py`），用于存放与 AI 大模型交互的基础信息。

![image.png](图片/day13/image%205.png)

2. 在 `ai` 包下创建 `config.py`，仅存放与 AI 交互的基础信息（从 `main.py` 抽取）。

```Python
import os
from openai import OpenAI

# 创建OpenAI客户端
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

# 系统提示词
SYSTEM_PROMPT = """
    你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。
    规则：
        1. 每次只回1条消息
        2. 禁止任何场景或状态描述性文字
        3. 匹配用户的语言
        4. 回复简短，像微信聊天一样
        5. 有需要的话可以用❤️🌸等emoji表情
        6. 用符合伴侣性格的方式对话
        7. 回复的内容, 要充分体现伴侣的性格特征
        8. 不要太肉麻（比如想你之类的，就日常聊天）
    伴侣性格：
        - %s
    你必须严格遵守上述规则来回复用户。
"""
```

3. 在 `ai` 包的 `__init__.py` 中定义对外暴露的功能与 `import *` 行为。

```Python
# 定义对外暴露的功能
from .config import client, SYSTEM_PROMPT

# 控制 import * 的导入行为
__all__ = ["client", "SYSTEM_PROMPT"]
```

4. 同步修改 `main.py` 的导入，加入 `app.ai` 的导入。

```Python
from datetime import datetime
from fastapi import FastAPI, Request, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录

# from app.db.database import session_factory, AiSession, AiPreset, AiMessage, get_session
from app.db import get_session, AiPreset, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel, CreateSessionModel
from app.utils import generate_session_name
from app.ai import client, SYSTEM_PROMPT

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"
)
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False

#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")
#挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")
```

至此，《AI智能伴侣》案例的代码已按功能与职责拆分为 `ai`、`db`、`schemas`、`utils` 四个包：

![image.png](图片/day13/image%204.png)

后续若要新增工具函数，可直接在 `utils` 包扩充；要修改 LLM 配置，只需改 `ai` 包，无需在大的 Python 文件中来回查找。

此时 `main.py` 中仍保留大量与访问路径绑定的路径操作函数（路由函数），当前代码如下：

```Python
from datetime import datetime
from fastapi import FastAPI, Request, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录

# from app.db.database import session_factory, AiSession, AiPreset, AiMessage, get_session
from app.db import get_session, AiPreset, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel, CreateSessionModel
from app.utils import generate_session_name
from app.ai import client, SYSTEM_PROMPT

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"
)
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False

#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")
#挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")


#2.定义路径操作函数（路由函数）
@app.get("/")
async def root():
    logging.info("访问项目首页")
    return FileResponse("static/index.html")   ##响应的是一个文件


#3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
@app.get("/api/presets",summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session))->ApiResponse:

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)


#4.创建会话>会话名称------>将该会话的数据信息，保存到文件中；
@app.post("/api/sessions",summary="创建会话")
async def create_session(request: CreateSessionModel, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"创建会话,{request.nick_name}:{request.nature}")

    # 1.生成会话名称--->2026-06-23_14-50-09
    session_name = generate_session_name()
    ai_session = AiSession(session_name=session_name,nick_name=request.nick_name,nature=request.nature,create_time=datetime.now(),update_time=datetime.now())
    session.add(ai_session)
    await session.commit()  # 提交数据

    #3.返回
    return ApiResponse(code=200,message="创建会话成功",data=session_name)


#5.与AI大模型交互
@app.post("/api/chat",summary="与AI大模型交互",response_model=ApiResponse)
async def chat(request:ChatRequestModel,session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"与AI大模型交互,{request.session_name}-{request.message}-{request.nick_name}-{request.nature}")

    # 1. 加载会话数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == request.session_name))
    ai_session = session_result.scalars().one()

    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    session_data=[{"role":i.role,"content":i.content}for i in ai_messages]

    #组装系统提示词
    system_prompt=SYSTEM_PROMPT % (request.nick_name,request.nature)

    #构建与AI交互的消息列表
    messages=[ {"role":"system","content":system_prompt}]    ##系统提示词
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



#6.加载历史会话列表
@app.get("/api/sessions",summary="加载历史会话列表")
async def load_sessions(session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info("加载历史会话列表")

    session_result = await session.execute(select(AiSession.session_name).order_by(AiSession.session_name.desc()))
    session_list = session_result.scalars().all()   # scalars 获取的就是第一列的数据

    return ApiResponse(code=200,message="加载历史会话列表成功",data=session_list)



#7.加载指定会话数据  --->/api/sessions/2026-06-24_08-52-27，/api/sessions/2026-06-24_08-56-09--->路径参数
@app.get("/api/sessions/{session_name}")
async def load_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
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

# 统一处理异常信息
@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(content={"code": 500, "message": "服务器内部错误"})



if __name__ =='__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000) #access_log=False 禁用日志
```

本案例接口较少，影响不大；但在大型项目中接口可能有几十甚至几百个，若全部定义在 `main.py` 中，会极难维护。因此需要优化这部分代码，先了解 FastAPI 的路由机制。

## 3. FastAPI 路由

路由（Route）本质上是一个映射关系，把客户端发来的 HTTP 请求（URL + 方法）映射到后端对应的处理函数。当前 `main.py` 中的路由函数包括加载伴侣预设信息、与 AI 交互、会话管理三大块。后续新增业务时若继续往 `main.py` 添加路径操作函数，不利于管理与维护，需要对其进行优化。

### 3.1 基础代码拆分

1. 在 `app` 目录下创建 `routers` 包（包下需新建 `__init__.py`），用于存放各模块的路由函数。

![image.png](图片/day13/image%207.png)

2. 在 `routers` 包下创建 `presets.py`、`sessions.py`、`chat.py` 三个模块，分别存放对应的路由操作函数（从 `main.py` 抽取）。

- `presets.py`

```Python
from fastapi import Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, AiPreset
from app.schemas import ApiResponse


#3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
@app.get("/api/presets",summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session))->ApiResponse:

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)
```

- `sessions.py`

```Python
import logging
from datetime import datetime
from fastapi import Depends
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, AiSession, AiMessage
from app.schemas import ApiResponse, CreateSessionModel
from app.utils import generate_session_name


#4.创建会话>会话名称------>将该会话的数据信息，保存到文件中；
@app.post("/api/sessions",summary="创建会话")
async def create_session(request: CreateSessionModel, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"创建会话,{request.nick_name}:{request.nature}")

    # 1.生成会话名称--->2026-06-23_14-50-09
    session_name = generate_session_name()
    ai_session = AiSession(session_name=session_name,nick_name=request.nick_name,nature=request.nature,create_time=datetime.now(),update_time=datetime.now())
    session.add(ai_session)
    await session.commit()  # 提交数据

    #3.返回
    return ApiResponse(code=200,message="创建会话成功",data=session_name)


#6.加载历史会话列表
@app.get("/api/sessions",summary="加载历史会话列表")
async def load_sessions(session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info("加载历史会话列表")

    session_result = await session.execute(select(AiSession.session_name).order_by(AiSession.session_name.desc()))
    session_list = session_result.scalars().all()   # scalars 获取的就是第一列的数据

    return ApiResponse(code=200,message="加载历史会话列表成功",data=session_list)



#7.加载指定会话数据  --->/api/sessions/2026-06-24_08-52-27，/api/sessions/2026-06-24_08-56-09--->路径参数
@app.get("/api/sessions/{session_name}")
async def load_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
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

- `chat.py`

```Python
import logging
from datetime import datetime
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import SYSTEM_PROMPT, client
from app.db import get_session, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel


#5.与AI大模型交互
@app.post("/api/chat",summary="与AI大模型交互",response_model=ApiResponse)
async def chat(request:ChatRequestModel,session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"与AI大模型交互,{request.session_name}-{request.message}-{request.nick_name}-{request.nature}")

    # 1. 加载会话数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == request.session_name))
    ai_session = session_result.scalars().one()

    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    session_data=[{"role":i.role,"content":i.content}for i in ai_messages]

    #组装系统提示词
    system_prompt=SYSTEM_PROMPT % (request.nick_name,request.nature)

    #构建与AI交互的消息列表
    messages=[ {"role":"system","content":system_prompt}]    ##系统提示词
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

此时 `presets.py`、`sessions.py`、`chat.py` 中的路由函数会报错，因为找不到 `app` 这个 FastAPI 实例。可以通过 FastAPI 提供的 `APIRouter` 解决。

### 3.2 APIRouter

#### 3.2.1 介绍

`APIRouter` 是 FastAPI 官方推荐的"路由组织器"，用于将不同模块的接口拆分到独立文件中，最后像拼图一样整合到主应用，既保持代码整洁，又保留 FastAPI 的全部功能。

它拥有与主 `FastAPI` 实例几乎完全相同的功能（支持路径操作、依赖注入、响应模型、标签等），但它是为组织和管理路由而设计的，而不是为了启动服务器。

> 在项目初期，所有路由都写在 `main.py` 里确实很方便。但随着项目变大（比如有用户模块、日志模块、权限模块），`main.py` 会迅速膨胀、难以维护。
>
> `APIRouter` 的核心价值在于：
>
> - 模块化：将不同业务的路由拆分到不同的文件中（例如 `routers/users.py`、`routers/perms.py`），让代码结构一目了然。
> - 可复用：可以给一组路由统一添加前缀（`prefix`）、标签（`tags`）或依赖项（`dependencies`），无需在每个路由装饰器上重复声明。
> - 可插拔：这些路由模块最终可以像"插件"一样轻松挂载回主应用，实现"低耦合，高内聚"。

用法分为两步：创建 `APIRouter` 路由对象（用法与 FastAPI 基本一致），然后在主应用中包含该路由。

#### 3.2.2 创建 APIRouter 路由

在 `presets.py`、`sessions.py`、`chat.py` 三个子模块中，定义路由函数之前先创建 `APIRouter` 路由对象。

- `presets.py`

```Python
from fastapi import Depends, APIRouter
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, AiPreset
from app.schemas import ApiResponse

router = APIRouter(prefix="/api", tags=["伴侣预设信息"])

#3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
@router.get("/presets",summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session))->ApiResponse:

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)
```

- `sessions.py`

```Python
import logging
from datetime import datetime
from fastapi import Depends, APIRouter
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, AiSession, AiMessage
from app.schemas import ApiResponse, CreateSessionModel
from app.utils import generate_session_name

router = APIRouter(prefix="/api", tags=["会话信息"])

#4.创建会话>会话名称------>将该会话的数据信息，保存到文件中；
@router.post("/sessions",summary="创建会话")
async def create_session(request: CreateSessionModel, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"创建会话,{request.nick_name}:{request.nature}")

    # 1.生成会话名称--->2026-06-23_14-50-09
    session_name = generate_session_name()
    ai_session = AiSession(session_name=session_name,nick_name=request.nick_name,nature=request.nature,create_time=datetime.now(),update_time=datetime.now())
    session.add(ai_session)
    await session.commit()  # 提交数据

    #3.返回
    return ApiResponse(code=200,message="创建会话成功",data=session_name)


#6.加载历史会话列表
@router.get("/sessions",summary="加载历史会话列表")
async def load_sessions(session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info("加载历史会话列表")

    session_result = await session.execute(select(AiSession.session_name).order_by(AiSession.session_name.desc()))
    session_list = session_result.scalars().all()   # scalars 获取的就是第一列的数据

    return ApiResponse(code=200,message="加载历史会话列表成功",data=session_list)



#7.加载指定会话数据  --->/api/sessions/2026-06-24_08-52-27，/api/sessions/2026-06-24_08-56-09--->路径参数
@router.get("/sessions/{session_name}")
async def load_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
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



#8.删除指定会话数据
@router.delete("/sessions/{session_name}")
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

- `chat.py`

```Python
import logging
from datetime import datetime
from fastapi import Depends, APIRouter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import SYSTEM_PROMPT, client
from app.db import get_session, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel

router = APIRouter(prefix="/api", tags=["AI交互信息"])

#5.与AI大模型交互
@router.post("/chat",summary="与AI大模型交互",response_model=ApiResponse)
async def chat(request:ChatRequestModel,session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"与AI大模型交互,{request.session_name}-{request.message}-{request.nick_name}-{request.nature}")

    # 1. 加载会话数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == request.session_name))
    ai_session = session_result.scalars().one()

    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    session_data=[{"role":i.role,"content":i.content}for i in ai_messages]

    #组装系统提示词
    system_prompt=SYSTEM_PROMPT % (request.nick_name,request.nature)

    #构建与AI交互的消息列表
    messages=[ {"role":"system","content":system_prompt}]    ##系统提示词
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

`APIRouter` 的用法与 FastAPI 基本一致，可看作"迷你版的 FastAPI 类"。创建实例时指定了两个属性：

- `prefix`：前缀，把当前模块所有路由函数的相同路径前缀（如 `/api`）统一声明。
- `tags`：标签，标记接口分组，便于在接口文档中归类。

最后在 `routers` 包的 `__init__.py` 中定义对外暴露的功能与 `import *` 行为：

```Python
# 定义对外暴露的功能
from .presets import router as presets_router      # 由于几个子模块中的APIRouter对象都叫 router, 为便于区分, 这里起个别名
from .chat import router as chat_router            # 由于几个子模块中的APIRouter对象都叫 router, 为便于区分, 这里起个别名
from .sessions import router as sessions_router    # 由于几个子模块中的APIRouter对象都叫 router, 为便于区分, 这里起个别名

# 控制 import * 的导入行为
__all__ = ["presets_router", "chat_router", "sessions_router"]
```

#### 3.2.3 主应用包含路由

定义好子模块路由后，启动服务实际启动的是 `main.py` 中的 FastAPI 服务，因此需要在主应用 `main.py` 中通过 `include_router` 方法将其包含进来。`main.py` 最终代码如下：

```Python
from fastapi import FastAPI, Request
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import logging  # 日志记录

from app.routers import presets_router, chat_router, sessions_router

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(level=logging.INFO, format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s")
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False

#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣",description="AI智能伴侣演示的案例",version="V1.0")
#挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")


# 包含路由
app.include_router(presets_router)
app.include_router(chat_router)
app.include_router(sessions_router)


#2.定义路径操作函数（路由函数）
@app.get("/")
async def root():
    logging.info("访问项目首页")
    return FileResponse("static/index.html")   ##响应的是一个文件

# 统一处理异常信息
@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(content={"code": 500, "message": "服务器内部错误"})


if __name__ =='__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000) #access_log=False 禁用日志
```

重构后，`main.py` 仅负责创建 FastAPI 实例、基础配置与启动服务，所有业务逻辑与数据库操作下沉到不同包与模块中，每个模块职责单一（单一职责原则），后续功能开发与代码修改都能快速定位。

改造完成后运行 `main.py` 验证服务是否正常：

![image.png](图片/day13/image%202.png)

最终案例的代码结构如下：

![image.png](图片/day13/image%203.png)

## 4. FastAPI 生命周期

### 4.1 介绍

在完成《AI智能伴侣》的模块化重构后，还有一个关于数据库连接池初始化时机的问题。当前 `app/db/database.py` 的代码如下：

```Python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncEngine
from sqlalchemy.orm import DeclarativeBase

# 1. 创建引擎(支持异步操作)
engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4", echo=True)
# 2. 会话工厂(支持异步操作)
session_factory = async_sessionmaker(engine)

# 3. 声明模型类(父类)
class Base(DeclarativeBase):
    pass

# 4. 获取会话对象session
async def get_session():
    session = session_factory()
    try:
        yield session  #暂停函数,返回session
    except Exception as e:
        await session.rollback()
        raise
    finally:
        pass
        await session.close()
```

在模块被 `import` 时就会创建引擎与数据库连接池，存在以下问题：

- 导入顺序会影响创建引擎、连接池的时机。
- 导入时创建连接池时机过早，项目尚未启动就创建，可能浪费资源。
- 连接池中的连接要等到进程退出才被强制释放，退出时机太晚。

连接池应在项目"真正启动"和"真正关闭"时创建与销毁，因此需要使用 FastAPI 的生命周期（Lifespan）机制。

在 FastAPI 中，**生命周期（Lifespan）**指应用程序从启动到关闭的整个过程，可在两个关键时机执行自定义代码：

1. 启动时（Startup）：在应用程序开始接收请求之前执行。
2. 关闭时（Shutdown）：在应用程序停止接收请求之后执行。

> 实际场景：假设 AI 应用需要加载一个数 GB 的大型机器学习模型。如果每次处理请求都重新加载，响应时间会很长，且浪费内存与 CPU。正确做法是在应用启动时加载一次、在请求间共享，应用关闭时再释放资源。

### 4.2 入门程序

FastAPI 通过 `lifespan` 参数和异步上下文管理器实现生命周期管理。`lifespan` 参数接受一个异步上下文管理器，可用 `@asynccontextmanager` 装饰器创建。

```Python
@asynccontextmanager
async def start_and_stop(app: FastAPI):
    print("项目启动 ~ , 准备环境, 加载资源 ~")
    yield
    print("项目结束 ~ , 清理环境, 释放资源 ~")

#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣", description="AI智能伴侣演示的案例", version="V1.0", lifespan=start_and_stop)
#挂载HTML、CSS、JS这些静态文件的存放目录
app.mount("/static",StaticFiles(directory="static"),name="name")
```

`@asynccontextmanager` 将普通函数转换为异步上下文管理器，`yield` 之前的代码在项目启动时执行，`yield` 之后的代码在项目停止时执行。

### 4.3 案例优化

下面优化《AI智能伴侣》案例中数据库连接池的创建、销毁时机控制。

**1. 调整 `app/db/database.py`，定义初始化与销毁两个异步方法：**

```Python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# 1. 创建引擎(支持异步操作)
# print("创建引擎, 初始化数据库连接池 ...")
# engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4", echo=True)
# # # 2. 会话工厂(支持异步操作)
# session_factory = async_sessionmaker(engine)


engine = None
session_factory = None

# 初始化引擎, 数据库连接池
async def init_db():
    global engine, session_factory
    engine = create_async_engine("mysql+aiomysql://root:1234@localhost:3306/ai_partner_db", echo=True)
    session_factory = async_sessionmaker(engine)

# 销毁数据库连接池
async def close_db():
    global engine
    if engine:
        await engine.dispose()



# 3. 声明模型类(父类)
class Base(DeclarativeBase):
    pass

# 4. 获取会话对象session
async def get_session():
    session = session_factory()
    try:
        yield session  #暂停函数,返回session
    except Exception as e:
        await session.rollback()
        raise
    finally:
        pass
        await session.close()
```

**2. 在 `app/db` 包的 `__init__.py` 中，增加 `init_db`、`close_db` 的导入：**

```Python
from .database import Base, get_session, init_db, close_db
from .models import AiPreset, AiSession, AiMessage

__all__ = ["Base", "get_session", "AiPreset", "AiSession", "AiMessage", "init_db", "close_db"]
```

**3. 在 `main.py` 的 `start_and_stop` 函数中调用 `init_db`、`close_db`：**

```Python
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging  # 日志记录
from app.routers import presets_router, chat_router, sessions_router
from app.db import init_db, close_db

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"
)
# 禁用sqlalchemy的日志
logging.getLogger("sqlalchemy.engine").propagate=False

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    try:
        logging.info("初始化引擎、数据库连接池")
        await init_db()
        yield
    finally:
        logging.info("关闭数据库连接池")
        await close_db()

#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣", description="AI智能伴侣演示的案例", version="V1.0", lifespan=start_and_stop)

# 包含路由
app.include_router(presets_router)
app.include_router(chat_router)
app.include_router(sessions_router)

# 统一处理异常信息
@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(content={"code": 500, "message": "服务器内部错误"})

if __name__ =='__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000) #access_log=False 禁用日志
```

启动项目时可以看到，数据库连接池是在启动项目时才创建的，而不是在导入模块时：

![image.png](图片/day13/image%209.png)

停止项目运行时，连接池会被关闭销毁（连接池中的连接随之释放）：

![image.png](图片/day13/image%206.png)
