---
title: "Day06. 保险顾问Agent"
date: 2026-11-18
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "RAG"
  - "Agent"
  - "Python"
outline: [2, 4]
---

# Day06. 保险顾问Agent

本节使用前面所学的 LangChain 知识，实现“安心保”保险顾问 Agent。完成后你将能够实现以下目标：

- 用 PostgreSQL 实现 Agent 的短期记忆（持久化 Checkpointer）
- 用 FastAPI 统一管理 Agent 与 Checkpointer 的生命周期
- 基于 SSE 实现前端的流式对话
- 用 Checkpointer 实现会话历史管理（查询与删除）
- 为 Agent 添加保险产品查询、方案生成与保存工具

## 1. 本节要点

- 用 `AsyncPostgresSaver` 替代 `InMemorySaver`，把 Agent 会话状态持久化到 PostgreSQL，服务重启后记忆不丢失。
- Checkpointer 连接池与 Agent 都是重量级资源，统一交给 FastAPI 的 `lifespan` 管理，并在 `app.state` 中保存全局唯一的 Agent 实例。
- 基础对话先用 `ainvoke()` 跑通链路（身份认证、会话归属、Checkpointer 记忆），再改造为 SSE 流式响应。
- SSE 通过 `EventSourceResponse` + `ServerSentEvent`，在生成第一个 Token 时就推送给前端，提升体验。
- 会话历史通过 `aget_state()` 读取最新快照、`adelete_thread()` 删除全部 Checkpoint，并封装为 FastAPI 接口。
- 用 `tool` 为 Agent 添加产品查询与方案保存能力，并用 `context_schema` 安全传入当前用户，避免大模型伪造用户身份。

## 2. PostgreSQL Checkpointer

### 2.1 为什么需要持久化 Checkpointer

在 LangChain 入门中，使用 `InMemorySaver` 保存 Agent 的会话状态。它适合学习和测试，但数据只保存在当前进程中，一旦服务重启，会话记忆就会丢失。

《安心保》保险顾问是一个需要长期运行的 Web 服务，因此本节将 Checkpointer 换成基于 PostgreSQL 的实现。与 `InMemorySaver` 相比，区别只是会话状态会被持久化到数据库中。

Checkpointer、会话状态与 `thread_id` 的作用不再重复介绍，可回顾 Day05 中的“会话记忆”部分。

### 2.2 安装依赖

LangGraph 的 PostgreSQL Checkpointer 不包含在 LangChain 的基础依赖中，需要单独安装。进入 `agent-service` 目录，执行下面的命令：

```bash
uv add langgraph-checkpoint-postgres "psycopg[binary,pool]"
```

两个依赖的作用如下：

- `langgraph-checkpoint-postgres`：提供 `PostgresSaver` 和 `AsyncPostgresSaver`；
- `psycopg[binary,pool]`：负责连接 PostgreSQL，并提供异步连接池支持。

当前项目基于 FastAPI 异步开发，因此后面使用的是 `AsyncPostgresSaver`。

### 2.3 配置数据库连接

项目中的 SQLAlchemy 使用 `asyncpg` 驱动，而 PostgreSQL Checkpointer 使用 `psycopg` 驱动。二者访问的是同一个数据库，但连接地址的协议不同：

| 使用位置                | 连接协议             | 示例                                                          |
| ----------------------- | -------------------- | ------------------------------------------------------------- |
| SQLAlchemy              | `postgresql+asyncpg` | `postgresql+asyncpg://insurance:***@localhost:5432/insurance` |
| PostgreSQL Checkpointer | `postgresql`         | `postgresql://insurance:***@localhost:5432/insurance`         |

因此不需要新增一套数据库环境变量，只要根据现有配置生成两种连接地址即可。

修改 **`app.core.config.py`** 中的 **`DatabaseSettings`**，先抽取一个创建连接地址的私有方法，再分别定义 `url` 和 `checkpoint_url`：

```python
class DatabaseSettings(EnvSettings):
    """数据库相关设置"""

    host: str = Field(alias="DB_HOST", default="localhost")
    port: int = Field(alias="DB_PORT", default=5432)
    name: str = Field(alias="DB_NAME", default="insurance")
    user: str = Field(alias="DB_USER", default="insurance")
    password: str = Field(alias="DB_PASSWORD", default="insurance123")
    echo: bool = Field(alias="DB_ECHO", default=False)
    pool_size: int = Field(alias="DB_POOL_SIZE", default=5)
    max_overflow: int = Field(alias="DB_MAX_OVERFLOW", default=10)
    pool_timeout: int = Field(alias="DB_POOL_TIMEOUT", default=30)
    pool_recycle: int = Field(alias="DB_POOL_RECYCLE", default=1800)

    def build_url(self, scheme: str) -> str:
        return PostgresDsn.build(
            scheme=scheme,
            host=self.host,
            port=self.port,
            username=self.user,
            password=self.password,
        ).encoded_string()

    @computed_field
    @property
    def url(self) -> str:
        return self.build_url("postgresql+asyncpg")

    @computed_field
    @property
    def checkpoint_url(self) -> str:
        return self.build_url("postgresql")
```

修改前：

```python
@computed_field
@property
def url(self) -> str:
    # 自动拼接URL路径
    return PostgresDsn.build(
        scheme="postgresql+asyncpg",
        host=self.host,
        port=self.port,
        username=self.user,
        password=self.password
    ).encoded_string()
```

### 2.4 初始化 PostgreSQL 连接池

创建 PostgreSQL 连接池：

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage

from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.core.config import settings
from dotenv import load_dotenv

load_dotenv()

# 创建连接池
checkpoint_pool = AsyncConnectionPool(
    conninfo=settings.db.checkpoint_url,
    min_size=1,  # 池最小连接数
    max_size=5,  # 池最大连接数
    kwargs={
        "autocommit": True,  # 自动提交事务
        "prepare_threshold": 0,  # 不做预准备sql
        "row_factory": dict_row,  # 查询结果以dict返回
    },
    open=False,  # 不自动创建连接
)
# 初始化连接
await checkpoint_pool.open()
# 等待连接池就绪
await checkpoint_pool.wait()

# 初始化checkpointer
checkpointer = AsyncPostgresSaver(checkpoint_pool)
# 自动建表（与checkpointer存储有关的表）
await checkpointer.setup()
```

**说明**：由于 `AsyncPostgresSaver` 底层采用的是 `psycopg` 驱动，与 SQLAlchemy 底层不一样，所以需要**一个独立的连接池**。

psycopg 连接池参数说明：

> **`prepare_threshold: 0`（不做预准备 sql）**：主要缓解数据库压力。
>
> sql 编译：就是把一条 sql 的结构做数据库解析、语法检查、生成执行计划。
>
> 预 sql 编译：就是 sql 编译的结果缓存起来，下次就不用再 sql 编译。

- `open=False` 表示创建对象时不立即连接数据库，随后通过 `open()` 显式打开连接池。
- `wait()` 会等待连接池中的最小连接数准备完成，数据库连接失败时可以在这里尽早发现问题。
- `autocommit=True` 和 `row_factory=dict_row` 是 PostgreSQL Checkpointer 的要求。
- `prepare_threshold=0` 则与官方连接方式保持一致。

`await checkpointer.setup()` 会在数据库中创建 Checkpointer 所需的表结构。该方法具有幂等性，重复执行不会重复创建表，因此可以在应用启动时调用。

**AsyncPostgresSaver** 就是 LangGraph 官方实现、符合 `BaseAsyncCheckpointSaver` 规范的异步 Postgres 持久化存储器（checkpointer）；它接收 `AsyncConnectionPool`，拿到一个连接池，随时拿连接池的连接去执行 SQL 把快照持久化到 PostgreSQL 数据库。它内部已经写好了全部（序列化快照、写表、查快照、删快照）的 SQL 逻辑，不需要手写 SQL。

### 2.5 用 FastAPI 管理 Checkpointer 生命周期

连接池是重量级资源，不应手动创建并关闭。每次请求创建数据库连接，底层都要做 TCP 握手、身份认证、权限校验、分配数据库服务端内存，这个过程消耗 CPU、网络耗时高。

在 Web 项目中，连接池什么时候启动、什么时候关闭，应该由 FastAPI 的生命周期统一管理。处理方式与项目中的 SQLAlchemy 数据库连接池相同：

- FastAPI 启动时，打开 Checkpointer 连接池并完成初始化；
- FastAPI 运行期间，所有 Agent 共用同一个 Checkpointer；
- FastAPI 关闭时，关闭连接池并释放数据库连接。

#### 2.5.1 封装 Checkpointer

Checkpointer 属于项目的基础设施，因此应该放在 `app.infra` 包中，而不是放在某个具体业务模块中。

在 `app.infra` 包中新建 `checkpointer.py` 文件：

![image.png](图片/Day06/image%205.png)

内容如下：

```python
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# 0.创建checkpointer专用连接池
checkpoint_pool = AsyncConnectionPool(
    conninfo=settings.db.checkpoint_url,
    min_size=1,  # 池最小连接数
    max_size=5,  # 池最大连接数
    kwargs={
        "autocommit": True,  # 自动提交事务
        "prepare_threshold": 0,  # 不做预准备sql
        "row_factory": dict_row,  # 查询结果以dict返回
    },
    open=False,  # 不自动创建连接
)


async def init_checkpointer() -> AsyncPostgresSaver:
    """初始化checkpointer"""

    # 1.初始化连接池
    await checkpoint_pool.open()  # 初始化连接
    await checkpoint_pool.wait()  # 等待连接池就绪

    # 2.创建checkpointer
    checkpointer = AsyncPostgresSaver(checkpoint_pool)
    await checkpointer.setup()
    logger.info("Checkpointer初始化成功~✅️")
    return checkpointer


async def close_checkpointer() -> None:
    """关闭Checkpointer连接池"""
    await checkpoint_pool.close()
    logger.info("Checkpointer连接池已关闭")
```

**说明**：

- 这里把连接池定义成模块级对象，是为了让整个应用只创建一份。而且这里 `open=False`，并不会立刻创建连接，而是在 `init_checkpointer` 中才利用 `open()` 初始化连接。
- `init_checkpointer()` 初始化连接并等待连接池就绪，然后返回初始化后的 Checkpointer，后面创建保险顾问 Agent 时会继续使用这个返回值，应该在项目启动时执行。
- `close_checkpointer()` 负责管理连接池，应该在项目停止前执行。

#### 2.5.2 管理生命周期

项目的 `app.main.py` 中已经定义了 `lifespan`，目前只管理 SQLAlchemy 数据库连接池。接下来把 Checkpointer 也加入其中。

修改 `app.main.py`，在文件开头导入 `sys` 和 `uvicorn`，然后导入 Checkpointer：

```python
import sys
from app.infra.checkpointer import (
    close_checkpointer,
    init_checkpointer,
)
```

然后修改 `lifespan()`：

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")

    from app.infra.database import check_database, close_database

    try:
        # 1.初始化pgsql数据库连接池
        await check_database()
        # 2.初始化Checkpointer连接池
        checkpointer = await init_checkpointer()
        yield
    finally:
        logger.info("应用关闭中... ")
        # 3.关闭Checkpointer连接池
        await close_checkpointer()
        # 4.关闭SQLAlchemy连接池
        await close_database()
```

到这里，Checkpointer 和底层连接池的生命周期也都交给 FastAPI 管理了。

#### 2.5.3 事件循环错误（Windows）

重启测试项目，控制台会出现以下错误信息：

```python
error connecting in 'pool-1': Psycopg cannot use the 'ProactorEventLoop' to run in async mode. Please use a compatible event loop, for instance by setting 'asyncio.set_event_loop_policy(WindowsSelectorEventLoopPolicy())'
```

当前 PostgreSQL Checkpointer 使用 `psycopg` 驱动。Psycopg 无法使用 `ProactorEventLoop` 在异步模式下运行。Windows 下 Psycopg 的异步连接不能运行在 `ProactorEventLoop` 上，必须使用 **`SelectorEventLoop`**。

而当前版本的 Uvicorn 会在 **Windows 下显式创建 `ProactorEventLoop`**，从而绕过全局事件循环策略。

所以，在启动 Uvicorn 时，需要判断当前系统是否为 Windows：

- 如果是 Windows，直接通过导入字符串 `asyncio:SelectorEventLoop` 指定事件循环类；
- Linux 环境继续使用 Uvicorn 的默认配置即可。

解决方案：修改 `app.main.py` 底部的启动代码。在 Windows 下通过导入字符串把 `SelectorEventLoop` 交给 Uvicorn，其他系统仍然使用默认配置：

```python
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )
```

**补充**：事件循环是用来管理异步协程的。当协程 A 注册到事件循环，并且在协程 A 里遇到 IO 等待时，它会通知事件循环：await 我现在在等待，我主动释放 CPU。此时事件循环会判断哪个协程可用；当某个协程 B 等待结束，就会通知事件循环，事件循环就让协程 B 占用 CPU。这就是事件循环调度的基本过程。

`ProactorEventLoop` 是 Windows 系统的事件循环。

**说明**：由于在 `app.main` 中设置了 `uvicorn` 的启动 `loop`，所以启动命令必须是通过：

`uv run python -m app.main` 来运行，不能是 `uvicorn app.main:app`。

### 2.6 启动测试

重新启动 `agent-service`，服务正常启动后，控制台应该依次出现数据库和 Checkpointer 初始化成功的日志：

```plain
数据库初始化成功~✅️
Checkpointer初始化成功~✅️
```

此时打开数据库，可以看到自动创建的表：

![image.png](图片/Day06/image%2019.png)

然后访问健康检测接口：

```bash
http://127.0.0.1:8001/health
```

响应结果：

```json
{
  "status": "ok"
}
```

最后停止服务，控制台会出现 Checkpointer 连接池关闭日志：

```plain
应用关闭中...
Checkpointer连接池已关闭
```

如图：

![image.png](图片/Day06/image%2024.png)

到这里，Checkpointer 已经完全交给 FastAPI 管理。下一步可以使用它创建项目中的保险顾问 Agent，并让 Agent 与应用保持相同的生命周期。

## 3. 初始化保险顾问 Agent

Checkpointer 已经交给 FastAPI 管理，接下来可以使用它创建项目中的保险顾问 Agent。

**Agent 在运行期间需要一直使用同一个 Checkpointer**。如果每次收到请求时都重新创建 Agent，不但会重复初始化模型和工具，**还容易让不同请求使用不同的运行时对象（Agent），导致同一个会话（`thread_id`）的状态（checkpoint）无法共享、历史记忆错乱。**

因此，本项目只在应用**启动时创建一次 Agent**，并把它保存到 **FastAPI 的 `app.state`** 中，**后续所有请求共同使用。**

### 3.1 定义保险顾问 Agent

Agent 属于应用的核心能力，需要为它建立独立的模块。在 `app` 包中新建 `agents` 包，并创建 `__init__.py` 和 `insurance_advisor.py` 文件：

![image.png](图片/Day06/image%204.png)

先定义保险顾问的系统提示词，并封装 Agent 初始化函数：

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.core.config import settings
from app.core.logging import get_logger
logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
你需要使用专业、准确、容易理解的语言回答用户的保险问题。
当信息不足时，应先向用户追问，不要编造保险产品或保障内容。
"""


def init_insurance_agent(checkpointer: AsyncPostgresSaver):
    """初始化保险顾问Agent"""

    # 1.初始化模型
    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="deepseek",
        api_key=settings.llm.api_key,
        extra_body={"thinking": {"type": "disabled"}},
    )

    # 2.创建Agent
    agent = create_agent(
        model=model,
        tools=[],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    logger.info("保险顾问Agent初始化成功~✅️")
    return agent
```

说明：

- 当前 Agent 暂时没有工具，只具备基础对话和会话记忆能力。后面实现保险产品查询、产品推荐和推荐方案生成时，再逐步把工具加入 `tools`。
- 这里显式传入 `settings.llm.api_key`，而不是等待 `init_chat_model()` 自己读取环境变量。原因是 Pydantic Settings 会读取 `.env` 并生成配置对象，但不会把配置自动写入系统环境变量，因此 `init_chat_model()` 不一定能够读取到配置。

### 3.2 交给 FastAPI 管理

修改 `app.main.py`，导入 Agent 初始化函数：

```python
from app.agents.insurance_advisor import init_insurance_agent
```

然后继续修改 `lifespan()`。在 Checkpointer 初始化完成后创建 Agent，并保存到 `app.state.agent`：

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")

    from app.infra.database import check_database, close_database

    try:
        # 1.检查业务数据库连接
        await check_database()

        # 2.初始化Checkpointer
        checkpointer = await init_checkpointer()

        # 3.初始化保险顾问Agent
        app.state.agent = init_insurance_agent(checkpointer)

        yield
    finally:
        logger.info("应用关闭中... ")

        # 4.关闭Checkpointer连接池
        await close_checkpointer()

        # 5.关闭SQLAlchemy连接池
        await close_database()
```

说明：

- `app.state` 是 FastAPI 的共享状态，用来保存与当前 FastAPI 应用实例共同存在的对象。
- 后面实现对话接口时，可以通过 `request.app.state.agent` 获取这里创建的 Agent，不需要重新初始化。

> `app.state` 是 FastAPI 提供给我们的属性容器，用来存放应用生命周期有且仅有一次初始化的全局实例。
>
> `app.state.agent`，这个属性容器中有 `agent` 属性，要把构建好的 Agent 实例保存到属性容器的 `agent` 属性中。
>
> **一切进入 FastAPI 的请求（Request）都共享这个 State 属性容器**，可以从中获取 `agent` 属性拿到 Agent 实例。
>
> 通过 `request.app.state.agent` 获取 Agent。

### 3.3 启动测试

重新启动 `agent-service`。应用启动成功后，控制台应该依次出现下面三条日志：

```plain
数据库初始化成功~✅️
Checkpointer初始化成功~✅️
保险顾问Agent初始化成功~✅️
```

![image.png](图片/Day06/image%2010.png)

到这里，保险顾问 Agent 已经与 FastAPI 保持相同的生命周期。

## 4. 基础对话

保险顾问 Agent 已经初始化完成，接下来实现项目中的基础对话功能。先使用 `ainvoke()` 获取完整回复，验证对话接口、身份认证、会话归属和 Checkpointer 记忆能够协同工作。等基础链路跑通以后，再把完整响应改造成 SSE 流式响应。

### 4.1 接口设计

本节参考《智能客服接口文档》中的对话接口实现。

需求：要指定用户、指定会话才能聊天。

| 请求方式 | 请求路径       | 是否需要登录 |
| -------- | -------------- | ------------ |
| `POST`   | `/api/v1/chat` | 是           |

**请求体字段**

| 字段        | 类型     | 必填 | 说明                          |
| ----------- | -------- | ---- | ----------------------------- |
| `thread_id` | `UUID`   | 是   | 通过会话管理接口创建的会话 ID |
| `message`   | `string` | 是   | 用户本轮发送的消息            |

**请求示例**

```json
{
  "thread_id": "11111111-1111-1111-1111-111111111111",
  "message": "我 30 岁，预算一年 8000，想配置保险"
}
```

《智能客服接口文档》约定该接口最终返回 SSE，并且还会支持 `decision` 和 `payload`，当前阶段先只实现普通消息，并用接口文档测试。

**响应：`string`**

### 4.2 创建对话模块

HTTP 对话接口属于聊天业务，而不是某个具体 Agent，所以放到 `app.modules` 模块中。

在 `app.modules` 包中新建 `chat` 包，并创建以下文件：

- `schemas.py`：定义请求和响应模型
- `service.py`：校验会话并调用 Agent
- `router.py`：定义 HTTP 接口

如图：

![image.png](图片/Day06/image%2018.png)

### 4.3 Schemas

在 `app.modules.chat.schemas.py` 中定义基础对话的请求模型：

```python
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """基础对话请求"""

    thread_id: UUID
    message: str = Field(min_length=1)
```

`thread_id` 既是业务会话 ID，也是调用 Agent 时传给 Checkpointer 的会话标识。相同的 `thread_id` 会读取同一份历史状态。

### 4.4 Service

Service 负责两件事情：先确认会话属于当前登录用户，再使用该会话 ID 调用 Agent。Agent 是 `ChatService` 的必要依赖，因此通过构造函数注入并保存，而不是在每次调用 `chat()` 时临时传入。

在 `app.modules.chat.service.py` 中编写：

```python
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schemas import ChatRequest
from app.modules.chat_threads.exceptions import ChatThreadNotFoundError
from app.modules.chat_threads.repository import ChatThreadRepository


class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def chat_stream(
        self,
        user_id: int,
        request: ChatRequest,
    ) -> str:
        # 1. 校验会话是否属于当前用户（user_id, thread_id）
        thread = await self.repository.find_owned(
            user_id,
            request.thread_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError

        # 2. thread_id 以及 message 用于支撑跟 ai 交互(调用 agent)
        # 2.1 构造好消息输入的字典
        requestFromUser = {"messages": [HumanMessage(content=request.message)]}

        # 2.2 封装 ThreadID 用于支持 checkpointer 快照记忆
        config = {"configurable": {"thread_id": str(request.thread_id)}}

        # 2.3. 调用
        result = await self.agent.ainvoke(requestFromUser, config)

        # 3. 取出最后一条 AI 消息
        ai_message = result["messages"][-1]
        return ai_message.content
```

说明：

- 这里直接复用了 `app.modules.chat_thread.repository.ChatThreadRepository` 和 `ChatThreadNotFoundError`，不需要在对话模块中重复实现会话查询和异常定义。
- 传给 `ainvoke()` 的数据分为两部分：
  - `messages`：本轮新增的用户消息
  - `config.configurable.thread_id`：Checkpointer 用来读取和保存会话状态的标识
- Agent 会自动把本轮消息与 Checkpointer 中的历史状态合并，因此不需要手动查询并拼接历史消息。

### 4.5 Router

在 `app.modules.chat.router.py` 中定义对话接口：

```python
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import APIRouter, Depends, Request, Header
from app.infra.database import get_session
from .schemas import ChatRequest
from .service import ChatService

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])


def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    # 1.创建ChatService
    agent = request.app.state.agent
    return ChatService(session, agent)

@router.post("")
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service)
):
    # 1.调用
    response = await service.chat_stream(user_id, request)
    # 2.返回
    return response
```

`get_chat_service()` 负责从 `app.state` 获取应用启动时创建的 Agent，并与数据库 Session 一起注入 `ChatService`。这样 Router 不需要知道 Agent 保存在哪里，只负责接收请求和调用 Service。

### 4.6 注册对话路由

修改 `app.main.py`，导入并注册对话路由：

```python
from app.modules.chat.router import router as chat_router
from app.modules.chat_thread.router import router as chat_thread_router
from app.modules.product.router import router as product_router

app.include_router(chat_router)
app.include_router(chat_thread_router)
app.include_router(product_router)
```

### 4.7 测试基础对话

当前对话接口尚未返回 SSE 事件流格式，不符合接口文档要求，可以用 Postman 模拟企业环境中的测试：

![image.png](图片/Day06/image%2023.png)

![image.png](图片/Day06/image.png)

![image.png](图片/Day06/image%208.png)

![image.png](图片/Day06/image%2015.png)

第一次请求应该返回保险顾问的完整回复：

![image.png](图片/Day06/image%202.png)

继续使用相同的 `thread_id` 发送第二条消息：

![image.png](图片/Day06/image%2025.png)

Agent 应该能够根据 PostgreSQL Checkpointer 中保存的历史消息回答“agao，18岁”。这同时证明身份认证、会话归属校验、Agent 调用和会话记忆已经连通。

不过，当前接口需要等待 Agent 生成完整回复后，才能一次性返回给前端，用户体验较差。下一步将使用流式调用，在 AI 返回第一个 Token 时就立刻返回给前端，实现流式对话。

在改造之前，先确认相同 `thread_id` 的两轮对话能够正确恢复历史消息。基础链路未跑通时，不要直接进入流式响应开发。

Checkpointer 自动建表后包含 `checkpoints` 表与 `checkpoint_blobs` 表，分别保存会话快照与快照附件。

## 5. SSE 流式对话

基础对话链路已经跑通，但 `ainvoke()` 会等待 Agent 生成完整回复后再一次性返回。回复内容较长时，用户需要等待较长时间才能看到结果。

为了提升用户体验，采用流式响应：第一次接收到 AI 响应结果时就立刻返回给前端，然后让 Agent 每生成一段文本就立即发送给前端。

### 5.1 什么是 SSE

SSE（**S**erver-**S**ent **E**vents）是一种让服务器主动向浏览器推送数据的通信协议。

普通接口返回 `application/json`。SSE 基于 **HTTP**，使用 `text/event-stream` 格式，前端可以通过 `EventSource` API 方便地接收。其核心特点是：服务器一次连接、多次推送，且前端可以自动重连，非常适合像大模型输出、Agent 逐步推理这类流式场景。

简单来说，就是**前端发起一次请求，服务端以 stream 方式不断推送新的数据给前端**，前端完成渲染，从而实现大模型的流式输出效果。

### 5.2 SSE 数据格式

在标准的 SSE 中，服务端返回的数据格式是纯文本格式，可以包含 `event`、`data`、`id`、`retry` 字段，每个字段后跟冒号和空格，并以 `\n` 结束，不同消息之间则以两个 `\n` 结束。

```python
[field]: [value]\n
[field]: [value]\n
\n\n
```

支持的字段：

| 字段    | 说明                                           | 示例             |
| ------- | ---------------------------------------------- | ---------------- |
| `event` | 指定事件类型（前端可监听特定事件）             | `event: message` |
| `data`  | 实际数据内容（可以是多行，多行会拼接）         | `data: Hello`    |
| `id`    | 消息 ID，客户端可用于断线重连                  | `id: 1`          |
| `retry` | 重连时间（毫秒），客户端断线后等待多久重新连接 | `retry: 3000`    |

示例：

- 纯数据消息

```python
data: 你好\n\n
```

- 带事件类型的消息

```python
event: message \n
data: {"content": "你好"}\n\n

event: message \n
data: {"content": "啊，"}\n\n

event: message \n
data: {"content": "有什么"}\n\n

event: message \n
data: {"content": "可以"}\n\n

event: message \n
data: {"content": "帮你 ？"}\n\n

event: done\n
data: "END"\n\n
```

**在 FastAPI 中提供了对于 SSE 的支持**，需要两步：

- 首先，**把 router 的响应类型 `response_class` 改为 `EventSourceResponse`**

> 告诉 FastAPI，这个接口是 SSE（Server-Sent Events）流式推送接口，FastAPI 会将响应头自动设置为 `Content-Type: text/event-stream`，并且适配生成器 `yield` 逐段下发数据给前端，保持长连接。

- 其次，**用 `ServerSentEvent` 封装返回值**

`ServerSentEvent` 的结构大概是这样：

```python
class ServerSentEvent(BaseModel):
    id: str
    event: str
    data: str
    retry: int
    # ...
```

只需要把结果封装为 `ServerSentEvent` 对象，FastAPI 即可帮我们以 SSE 需要的格式返回。

### 5.3 演示 SSE

修改 `app.modules.chat.schemas.py`，添加 `ChatResponse` 响应 schema：

```python
class ChatResponse(BaseModel):
    """SSE 流式对话的单条数据"""

    content: str = Field(default="", description="本次增量输出的文本内容")
    done: bool = Field(default=False, description="是否为本次对话的结束标记")
```

修改 `app.modules.chat.router.py`，模拟 SSE 返回数据：

```python
from fastapi import APIRouter, Depends, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlalchemy.ext.asyncio import AsyncSession
from app.infra.database import get_session
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
from app.modules.chat.schemas import ChatRequest, ChatResponse
from app.modules.chat.service import ChatService


router = APIRouter(prefix="/api/v1/chat", tags=["对话接口"])


async def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> ChatService:
    return ChatService(
        session=session,
        agent=request.app.state.agent,
    )
# text/event-stream
#
@router.post("", response_class=EventSourceResponse)
async def chat(
    data: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service),
):
    """AI对话接口"""

    # 用一个循环来模拟 sse 不断返回数据
    for i in range(10):
        yield ServerSentEvent(data=f"message_{i}", event="message")
    yield ServerSentEvent(data="[DONE]", event="done")
```

测试效果：

![image.png](图片/Day06/image%2012.png)

接下来，只要按照这种方式改造 Agent 调用，并把消息以 `ServerSentEvent` 返回即可。

### 5.4 改造 Service

修改 `app.modules.chat.service.py`。通过 `astream_events(version="v3")` 获取 Agent 的异步事件流，只读取其中的文本片段，并将每个片段封装成 FastAPI 原生的 `ServerSentEvent`：

```python
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository
from collections.abc import AsyncIterator
from fastapi.sse import ServerSentEvent

class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def chat_stream(
        self,
        user_id: int,
        request: ChatRequest,
    ) -> AsyncIterator[ServerSentEvent]:
        # 1.校验会话是否属于当前用户
        thread = await self.repository.find_owned(
            user_id,
            request.thread_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError
        # 2.校验通过后，调用Agent
        # 2.1.准备Agent输入
        _input = {"messages": [HumanMessage(content=request.message)]}
        config = {"configurable": {"thread_id": str(request.thread_id)}}
        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
        )
        # 2.3.只读取消息中的文本增量
        async for message in stream.messages:
            async for text in message.text:
                yield ServerSentEvent(data=text, event="message")
        # 2.4.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

`stream.messages` 是从 Agent 的事件流里过滤出来的消息子流，只包含大模型输出的消息对象，用来读取逐段增量文本。

> 它自动过滤掉工具调用、节点跳转、状态更新等其他事件，只聚焦 LLM 输出的消息对象。

`message.text` 表示当前消息持续生成的文本片段。每获得一个文本片段，就创建一个事件类型为 `message` 的 `ServerSentEvent`。FastAPI 会自动完成 JSON 编码和 SSE 格式化，不需要手动拼接 `event:`、`data:` 和空行。

`AsyncIterator[ServerSentEvent]` 是一条异步数据流，可以类比成高速公路通道。服务层内部通过 `yield ServerSentEvent`，一个一个往通道里放入消息包；上层路由用 `async for` 遍历这条通道，每过来一个包就取出来，继续向上 yield 交给 SSE 响应推送给前端。

```python
# 2.3.只读取消息中的文本增量
async for message in stream.messages:
    async for text in message.text:
        yield ServerSentEvent(data=text, event="message")
# 2.4.返回结束标识
yield ServerSentEvent(data="[DONE]", event="done")
```

`AsyncIterator[ServerSentEvent]` 异步数据流，支持 `async for` 遍历。`yield ServerSentEvent(...)` 负责持续产出 SSE 消息包，上层 route 可以 `async for` 遍历，逐条取出并向外推送。

### 5.5 改造 Router

修改 `app.modules.chat.router.py`，将路由的 `response_class` 设置为 FastAPI 原生的 `EventSourceResponse`，并在路径函数中逐个 `yield ServerSentEvent`：

```python
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import APIRouter, Depends, Request, Header
from fastapi.sse import EventSourceResponse, ServerSentEvent
from app.infra.database import get_session
from .schema import ChatRequest
from .service import ChatService

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])


def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    # 1.创建ChatService
    agent = request.app.state.agent
    return ChatService(session, agent)

@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service)
):
    # Generator, 用 yield 不断生成内容，形成动态列表
    async for sse in service.chat_stream(user_id, request):
        yield sse
```

`EventSourceResponse` 会自动设置 `text/event-stream`、`Cache-Control: no-cache` 和 `X-Accel-Buffering: no`，并在长时间没有消息时发送保活注释，不需要手动设置这些响应头。

![image.png](图片/Day06/image%203.png)

### 5.6 测试 SSE 对话

重启服务，chat 接口现已符合接口文档要求，可到页面测试。

访问 http://127.0.0.1:5173，登录并进入对话页面，可以看到对话效果：

![image.png](图片/Day06/image%2021.png)

看看返回数据格式：

![image.png](图片/Day06/image%2017.png)

至此，对话接口已经完成从 `ainvoke()` 完整响应到 SSE 流式响应的改造。后续新增工具时，仍然可以复用这条流式链路。

## 6. 会话历史管理

前面已经使用 Checkpointer 为 Agent 增加了会话记忆。用户在同一个会话中继续提问时，Agent 能够读取之前的消息并结合上下文回答。

不过，Agent 能记住历史并不代表前端能看到历史。用户刷新页面或重新打开一个旧会话时，前端仍然需要调用接口查询消息，再把用户和 AI 的历史对话重新渲染出来。删除会话时，也不能只删除 `chat_threads` 中的会话记录，还要清理 Checkpointer 保存的状态。

### 6.1 读取和删除会话状态

在编写接口之前，先回到 `notebooks.day06` 下的 `1.PostgreSQL Checkpointer.ipynb`，看看如何读取和删除 Checkpointer 中保存的会话状态。

![image.png](图片/Day06/image%201.png)

在这个 Notebook 示例中，已经使用同一个 `thread_id` 完成了两次对话，接下来看看如何访问对话历史、删除对话历史。

#### 6.1.1 读取 State 快照

之前学习会话记忆时说过，每一次与 AI 交互，都会产生一次 State 快照：

![image.png](图片/Day06/image%2027.png)

这些 State 的快照都属于同一个会话，因此有相同的 `thread_id`，而最新的快照包含最完整的历史消息。

在 Agent 中，提供了一个 `aget_state()`，可以读取该会话最新的 State 快照：

```python
snapshot = await agent.aget_state(config)
snapshot
```

返回值是一个 `StateSnapshot` 对象，结构大致如下：

```plain
StateSnapshot(
    values={"messages": [...]},
    next=(),
    config={...},
    metadata={...},
    created_at="...",
    parent_config={...},
    tasks=(),
    interrupts=(),
)
```

字段说明：

| 字段            | 说明                                                               |
| --------------- | ------------------------------------------------------------------ |
| `values`        | 当前 State 中保存的数据，Agent 的历史消息位于 `values["messages"]` |
| `next`          | 接下来等待执行的节点；Agent 本轮执行结束后通常为空                 |
| `config`        | 当前快照的配置，其中包含 `thread_id` 和 Checkpoint 标识            |
| `metadata`      | 快照的来源、执行步骤等元数据                                       |
| `created_at`    | 快照创建时间                                                       |
| `parent_config` | 上一个快照的配置，用于连接前后状态                                 |
| `tasks`         | 当前快照中的待执行任务                                             |
| `interrupts`    | 尚未处理的中断信息，后面实现人工确认时会用到                       |

![image.png](图片/Day06/image%2022.png)

`StateSnapshot` 保存的是 Agent 在某个时刻的完整状态。而历史消息则保存在 `values` 中。取出 `values["messages"]`，观察 Checkpointer 恢复出的历史消息：

```python
messages = snapshot.values.get("messages", [])

for message in messages:
    message.pretty_print()
```

输出结果：

```python
================================ Human Message =================================

我叫小明，今年30岁。
================================== Ai Message ==================================

你好，小明！很高兴认识你，30岁是一个充满活力和可能性的年纪。有什么我可以帮你的吗？无论是生活、工作、学习还是其他方面的疑问，尽管告诉我，我会尽力为你提供建议和信息。😊
================================ Human Message =================================

我今年多大？
================================== Ai Message ==================================

根据你之前提到的信息，你今年是30岁哦！不过，如果你现在过生日了，或者需要更准确的计算，可以告诉我具体出生日期，我来帮你重新确认～ 😊
```

可以看到前面两轮对话产生的 `HumanMessage` 和 `AIMessage` 都在其中。后面实现历史查询接口时，本质上就是读取这里的消息，再转换成前端需要的响应结构。

#### 6.1.2 删除会话状态

正如之前所示，会话在多轮交互中会产生很多快照：

![image.png](图片/Day06/image%2028.png)

`aget_state()` 是 Agent 提供的状态读取方法，只能拿到最新快照。

而要删除会话，就不是删最新的，而是要把所有的快照都删除，这就要由 Checkpointer 负责了。Checkpointer 中提供了 `adelete_thread()`，可以删除指定 `thread_id` 的全部 Checkpoint：

```python
thread_id = config["configurable"]["thread_id"]
await checkpointer.adelete_thread(thread_id)
```

删除后再次读取 State：

```python
snapshot = await agent.aget_state(config)
print(snapshot.values)
```

此时输出为空字典 `{}`，说明该会话的状态和历史消息已经被清理。接下来要实现的查询和删除接口，就是把 Notebook 中验证过的这两个操作封装到 FastAPI 中。

### 6.2 接口设计

根据《智能客服接口文档》，本节需要完善两个接口：

| 请求方式 | 请求路径                                    | 用途                         |
| -------- | ------------------------------------------- | ---------------------------- |
| `GET`    | `/api/v1/chat-threads/{thread_id}/messages` | 查询指定会话的历史消息       |
| `DELETE` | `/api/v1/chat-threads/{thread_id}`          | 删除会话及其 Checkpoint 状态 |

两个接口都必须先校验会话是否属于当前登录用户。这样既能防止用户读取别人的聊天记录，也能防止用户删除别人的会话。

查询会话历史：查询当前用户指定会话的历史消息（`thread_id` 在 `messages` 之前是因为会话包含消息）。

| 请求方式 | 请求路径                                    | 是否需要登录 |
| -------- | ------------------------------------------- | ------------ |
| `GET`    | `/api/v1/chat-threads/{thread_id}/messages` | 是           |

**响应参数**：

| 字段                 | 类型   | 说明                  |
| -------------------- | ------ | --------------------- |
| `thread_id`          | string | 会话 ID               |
| `messages`           | array  | 前端可展示的历史消息  |
| `messages[].role`    | string | `user` 或 `assistant` |
| `messages[].content` | string | 消息正文              |

**响应示例**：

```json
{
  "thread_id": "11111111-1111-1111-1111-111111111111",
  "messages": [
    {
      "role": "user",
      "content": "我想买保险，预算一年 8000"
    },
    {
      "role": "assistant",
      "content": "可以，我先给你规划一套医疗险、重疾险和意外险组合。"
    }
  ]
}
```

前端规则：

- 只展示 `role=user` 和 `role=assistant` 的消息。
- 不展示工具调用消息。

**错误响应**

| HTTP 状态码 | 错误码                  | 触发条件                   |
| ----------- | ----------------------- | -------------------------- |
| `404`       | `CHAT_THREAD_NOT_FOUND` | 会话不存在或不属于当前用户 |

### 6.3 定义历史消息 Schema

修改 `app.modules.chat_thread.schemas.py`，在已有会话 Schema 后面增加历史消息响应模型：

`Literal` 用来限制 `role` 实例属性只能取固定两个字符串（`"user"`、`"assistant"`），其他值 Pydantic 校验会报错。

```python
from typing import Any, Literal

from pydantic import BaseModel

# Literal用来限制role实例属性只能取固定两个字符串（"user", "assistant"），其他值pydantic校验报错
class ChatMessageResponse(BaseModel):
    """历史消息"""

    role: Literal["user", "assistant"]
    content: str


class ChatHistoryResponse(BaseModel):
    """会话历史响应"""

    thread_id: UUID
    messages: list[ChatMessageResponse]
```

历史消息只向前端返回 `user` 和 `assistant` 两种角色，工具调用消息不会展示。

### 6.4 为 Service 注入 Agent

会话元数据保存在业务表中，而历史消息保存在 Checkpointer 中，因此 `ChatThreadService` 同时需要 Session 和 Agent。先修改 `app.modules.chat_thread.service.py` 的构造函数：

```python
from langgraph.graph.state import CompiledStateGraph


class ChatThreadService:
    def __init__(
        self,
        session: AsyncSession,
        agent: CompiledStateGraph,
    ):
        self.session = session
        self.repository = ChatThreadRepository(session)
        self.agent = agent
```

### 6.5 Service 查询会话历史

在 `app.modules.chat_thread.service.py` 中新增查询历史方法：

```python
from uuid import UUID

from langchain_core.messages import AIMessage, HumanMessage

from app.modules.chat_threads.schemas import (
    ChatHistoryResponse,
    ChatMessageResponse,
)


# 查询会话历史
async def get_history(self, thread_id: UUID, user_id: int) -> ChatHistoryResponse:
    # 1. 校验会话归属（指定用户指定会话）
    chat_thread = await self.repository.find_owned(user_id, thread_id)
    if chat_thread is None:
        raise ChatThreadNotFoundError
    # 2. agent.aget_state(config) 去读取快照
    config = {"configurable": {"thread_id": str(thread_id)}}
    snapshot = await self.agent.aget_state(config)
    # 3. 解析快照结构
    messages = []
    for message in snapshot.values.get("messages", []):
        if isinstance(message, HumanMessage):
            role = "user"
        elif isinstance(message, AIMessage):
            role = "assistant"
        else:
            continue

        if message.text:
            messages.append(
                ChatMessageResponse(
                    role=role,
                    content=message.text
                )
            )
    # 4. 组装快照的数据返回
    return ChatHistoryResponse(thread_id=thread_id, messages=messages)
```

#### 补充：快照信息

`aget_state()` 会根据 `thread_id` 读取该会话最新的状态快照。状态中的 `messages` 不只有用户和 AI 消息，还可能包含工具调用结果，因此需要通过**消息类型进行筛选**。快照信息如图：

![image.png](图片/Day06/image%209.png)

`HumanMessage`：它继承自 `BaseMessage`，消息内容存在父类的 `content` 属性里。

源码里 `BaseMessage` 有一个 `@property` 装饰的 `text`，类型是 `TextAccessor`：

```python
@property
def text(self) -> TextAccessor:
    if isinstance(self.content, str):
        text_value = self.content
    else:
        blocks = [
            block
            for block in self.content
            if isinstance(block, str)
            or (block.get("type") == "text" and isinstance(block.get("text"), str))
        ]
        text_value = "".join(
            block if isinstance(block, str) else block["text"] for block in blocks
        )
    return TextAccessor(text_value)
```

逻辑两步：

1. 如果 `content` 是字符串，直接赋值；
2. 如果 `content` 是多模态列表，过滤出文本类型块，把所有文本拼接成完整字符串。

所以 `message.text` 本质就是对 `content` 做兼容处理，**不管是纯文本还是多模态数组格式，都能拿到拼接好的文本内容**，直接用 `.text` 读取即可。

### 6.6 Router 查询会话历史

修改 `app.modules.chat_thread.router.py` 中的依赖函数，从 `app.state` 取得 FastAPI 生命周期中创建的 Agent：

```python
from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

async def get_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> ChatThreadService:
    return ChatThreadService(
        session=session,
        agent=request.app.state.agent,
    )
```

这里没有重新创建 Agent，而是继续复用应用启动时初始化的同一个 Agent。接着修改 `app.modules.chat_thread.router.py`，新增查询接口：

```python
from app.modules.chat_threads.schemas import ChatHistoryResponse

@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
):
    """查询指定会话的历史消息"""
    return await service.get_history(thread_id, user_id)
```

### 6.7 测试会话历史

重启服务，访问 http://localhost:5173/advisor，可以看到会话历史查询出来了：

![image.png](图片/Day06/image%206.png)

点击删除，确实成功了：

![image.png](图片/Day06/image%2011.png)

### 6.8 删除会话历史（作业）

Day04 已经实现了删除会话接口，但当时还没有引入 Checkpointer，所以只删除了业务表中的会话记录。现在修改 `app.modules.chat_thread.service.py` 中的 `delete()` 方法：

```python
async def delete(
    self,
    thread_id: UUID,
    user_id: int,
) -> None:
    async with self.session.begin():
        # 1.校验会话归属
        thread = await self.repository.find_owned(thread_id, user_id)
        if thread is None:
            raise ChatThreadNotFoundError

        # 2.删除Checkpointer中的会话状态
        await self.agent.checkpointer.adelete_thread(str(thread_id))

        # 3.删除会话元数据
        await self.repository.delete(thread)
```

`adelete_thread()` 会删除该 `thread_id` 对应的全部 Checkpoint。原有 Router 不需要修改，仍然返回 `HTTP 204 No Content`。

## 7. 保险查询工具

目前的保险顾问 Agent 只能依靠大模型自身的知识回答问题，无法读取项目数据库中的真实保险产品。

接下来为 Agent 添加工具，让它在用户咨询具体产品或需要产品推荐时，先查询数据库中的候选产品，再根据查询结果组织回答。

### 7.1 创建工具文件

Agent 定义和工具实现的职责不同：

- `app.agents.insurance_advisor.py` 负责初始化并组装保险顾问 Agent；
- 具体工具单独放在 `app.agents.tools.py` 中，避免所有代码都堆积在 Agent 初始化文件中。

在 `app.agents` 包中新建 `tools.py`，项目结构如下：

![image.png](图片/Day06/image%207.png)

### 7.2 定义候选产品查询工具

Day03 已经实现了 `ProductService.list_candidates()`，它可以按照险种、最低保费条件和每个险种的返回数量查询候选产品。本节不重复编写产品查询逻辑，工具只负责调用已有 Service。

如果本地项目中还没有 `ProductService.list_candidates()`，请先完成 Day03“查询推荐候选产品”作业，再继续本节。

在 `app.agents.tools.py` 中编写：

```python
from decimal import Decimal

from langchain.tools import tool
from fastapi.encoders import jsonable_encoder

from app.infra.database import AsyncSessionFactory
from app.modules.product.models import Product
from app.modules.product.service import ProductService

@tool
async def query_candidate_products(
    categories: list[str],
    premium_min: Decimal | None = None,
    limit_per_category: int = 5
):
    """
    根据险种和保费条件查询可用于推荐的候选保险产品。当用户咨询具体保险产品或需要保险产品推荐时使用。

    Args:
        categories: 产品分类列表，可选值为 medical、critical_illness、life、accident。
        premium_min: 最低保费上限，可选参数，只返回最低保费小于该值的产品。
        limit_per_category: 每个险种最多返回的产品数量，可选参数，默认5。
    """

    async with AsyncSessionFactory() as session:
        # 1.初始化Service
        service = ProductService(session)
        # 2.调用Service，得到候选产品
        products: list[Product] = await service.list_candidates(
            categories,
            premium_min,
            limit_per_category
        )
        # 3.返回给AI，最好把Product处理成json返回
        return jsonable_encoder(products)
```

### 7.3 为 Agent 注册工具

工具定义完成后，还需要注册到 Agent。修改 `app.agents.insurance_advisor.py`，导入候选产品查询工具，并添加到 `create_agent()` 的 `tools` 参数中：

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.agents.tools import query_candidate_products
from app.core.config import settings
from app.core.logging import get_logger


logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
你需要使用专业、准确、容易理解的语言回答用户的保险问题。
当信息不足时，应先向用户追问，不要编造保险产品或保障内容。
"""


def init_insurance_agent(checkpointer: AsyncPostgresSaver):
    """初始化保险顾问Agent"""

    # 1.初始化模型
    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="deepseek",
        api_key=settings.llm.api_key,
        extra_body={"thinking": {"type": "disabled"}},
    )

    # 2.创建Agent
    agent = create_agent(
        model=model,
        tools=[query_candidate_products],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    logger.info("保险顾问Agent初始化成功~✅️")
    return agent
```

`tools` 接收工具列表。Agent 启动后，大模型能够看到 `query_candidate_products` 的名称、参数和说明，并在需要真实产品数据时自主调用它。

### 7.4 测试工具调用

重新启动服务，访问 http://localhost:5173/advisor，并创建一个新会话，测试保险咨询：

![image.png](图片/Day06/image%2014.png)

## 8. 生成并保存保险方案

候选产品查询工具已经能够为 Agent 提供真实产品数据。接下来让 Agent 根据用户画像和预算选择产品、分配预算、生成推荐理由，并把完整方案保存到数据库。

### 8.1 需求分析

#### 8.1.1 认识保险方案

在上一节的测试中，用户告诉 Agent：

> 我今年 32 岁，是程序员，预算 2 万以内。

Agent 查询候选产品后，结合用户画像，给出了由重疾险、医疗险和意外险组成的推荐结果，并说明了每款产品的推荐理由和预算：

![image.png](图片/Day06/image%2020.png)

这份完整的推荐结果就是一份**保险方案**。它不是某一款保险产品，而是 Agent 根据用户的年龄、职业、预算和保障需求，从多款产品中组合出来的一套配置建议。

现在生成的方案只存在于聊天消息中。用户关闭页面后，系统很难继续查询或使用它。因此，还要把方案转换成结构化数据并保存到数据库，为后续的方案确认、方案查询和投保功能做好准备。

#### 8.1.2 表结构

回顾上一节生成的内容，一份方案中既有用户画像、方案说明和总预算等整体信息，又包含多款推荐产品。每款产品还有自己的推荐理由、展示顺序和预算，因此不能只用一条记录保存全部内容。

使用两张表来保存：

| 数据表                 | 一条记录表示     | 主要记录内容                                                     |
| ---------------------- | ---------------- | ---------------------------------------------------------------- |
| `insurance_plans`      | 一份完整方案     | 方案属于哪个用户、用户画像、方案名称、整体说明、总预算和投保状态 |
| `insurance_plan_items` | 方案中的一款产品 | 所属方案、推荐产品、展示顺序、推荐理由、预算和投保状态           |

详细的表结构：

**insurance_plans**

| 字段                    | 含义                     |
| ----------------------- | ------------------------ |
| `id`                    | 方案 ID                  |
| `user_id`               | 方案所属用户             |
| `plan_name`             | 方案名称                 |
| `summary`               | 方案整体说明             |
| `insured_profile`       | 生成方案时使用的用户画像 |
| `annual_premium_budget` | 所有方案项的年缴预算合计 |
| `status`                | 整份方案的投保状态       |
| `created_at`            | 创建时间                 |
| `updated_at`            | 更新时间                 |

**insurance_plan_items**

| 字段                    | 含义                   |
| ----------------------- | ---------------------- |
| `id`                    | 方案项 ID              |
| `plan_id`               | 所属方案               |
| `product_id`            | 推荐的保险产品         |
| `priority`              | 产品在方案中的展示顺序 |
| `recommendation_reason` | 推荐理由               |
| `annual_premium_budget` | 分配给该产品的年缴预算 |
| `status`                | 该产品的投保状态       |
| `created_at`            | 创建时间               |
| `updated_at`            | 更新时间               |

这样，一份方案可以关联多个不同产品。保存时先写入 `insurance_plans` 得到方案 ID，再把每款产品分别写入 `insurance_plan_items`，并通过 `plan_id` 关联到同一份方案。

### 8.2 创建保险方案模块

数据库中已经存在 `insurance_plans` 和 `insurance_plan_items` 两张表，但项目中还没有对应的业务模块。在 `app.modules` 中新建 `insurance_plan` 包：

```plain
app/
├── agents/
│   ├── insurance_advisor.py
│   └── tools.py
└── modules/
    └── insurance_plan/
        ├── __init__.py
        ├── models.py
        ├── schemas.py
        ├── repository.py
        └── service.py
```

各文件职责如下：

- `models.py`：映射保险方案表和方案项表
- `schemas.py`：定义生成方案时需要的结构化参数
- `repository.py`：保存方案和方案项
- `service.py`：控制保存事务

### 8.3 定义 Models

在 `app.modules.insurance_plan.models.py` 中定义保险方案和方案项模型：

```python
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, ForeignKey, Integer, Numeric, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.common.models import Base, CreateAtMixin, UpdateAtMixin


class InsurancePlan(Base, CreateAtMixin, UpdateAtMixin):
    """用户保险方案"""

    __tablename__ = "insurance_plans"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    # ⚠️ 教程原写法：会报 NoReferencedTableError，注释保留对照
    # user_id: Mapped[int] = mapped_column(
    #     BigInteger,
    #     ForeignKey("users.id"),
    # )
    # 原因：users 表由外部 Java 业务服务创建（见 deploy/postgres/init/01-init-biz-schema.sql），
    # agent-service 里没有 User 模型；ORM 在 flush 时要按外键去 metadata 解析目标表，
    # 找不到 users 就抛 NoReferencedTableError。
    # 修正：只声明列类型，数据库侧的 insurance_plans_user_id_fkey 约束仍然生效。
    user_id: Mapped[int] = mapped_column(BigInteger)
    plan_name: Mapped[str] = mapped_column(String(120))
    summary: Mapped[str | None] = mapped_column(Text)
    insured_profile: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    annual_premium_budget: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2)
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default="uninsured",
        server_default="uninsured",
    )


class InsurancePlanItem(Base, CreateAtMixin, UpdateAtMixin):
    """保险方案项"""

    __tablename__ = "insurance_plan_items"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    plan_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("insurance_plans.id", ondelete="CASCADE"),
    )
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id"),
    )
    priority: Mapped[int] = mapped_column(
        Integer,
        default=1,
        server_default="1",
    )
    recommendation_reason: Mapped[str | None] = mapped_column(Text)
    annual_premium_budget: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2)
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default="uninsured",
        server_default="uninsured",
    )
```

### 8.4 定义 Schemas

在 `app.modules.insurance_plan.schemas.py` 中定义方案生成参数：

```python
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class InsurancePlanItemCreate(BaseModel):
    """保险方案项"""

    product_id: int
    product_name: str = Field(description="产品的名称")  # 用于方案展示
    category: str = Field(description="产品的险种类型")  # 用于方案展示
    priority: int = Field(default=1, ge=1)
    recommendation_reason: str | None = None
    annual_premium_budget: Decimal | None = Field(default=None, ge=0, description="该产品的最低保费")


class InsurancePlanCreate(BaseModel):
    """保险方案"""

    plan_name: str = Field(min_length=1, max_length=120)
    summary: str | None = None
    insured_profile: dict[str, Any] = Field(default_factory=dict)
    items: list[InsurancePlanItemCreate] = Field(min_length=1)
```

这里的 Schema 不只是普通接口参数，还会成为保存工具的参数结构。大模型必须按照这个结构生成方案，每个方案项都要引用候选查询返回的真实 `product_id`，并且至少选择一款产品。

方案总预算不需要大模型重复填写，Service 会根据所有方案项的 `annual_premium_budget` 自动求和，避免总预算与方案项预算不一致。

### 8.5 定义 Repository

在 `app.modules.insurance_plan.repository.py` 中保存方案和方案项：

```python
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.insurance_plan.models import (
    InsurancePlan,
    InsurancePlanItem,
)
from app.modules.insurance_plan.schemas import InsurancePlanCreate


class InsurancePlanRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        user_id: int,
        data: InsurancePlanCreate,
    ) -> InsurancePlan:
        # 1.计算方案年缴总预算
        item_budgets = [
            item.annual_premium_budget
            for item in data.items
            if item.annual_premium_budget is not None
        ]
        annual_premium_budget = (
            sum(item_budgets, Decimal("0"))
            if item_budgets
            else None
        )

        # 2.保存保险方案
        plan = InsurancePlan(
            user_id=user_id,
            plan_name=data.plan_name,
            summary=data.summary,
            insured_profile=data.insured_profile,
            annual_premium_budget=annual_premium_budget,
        )
        self.session.add(plan)
        await self.session.flush()

        # 3.保存方案项
        plan_items = [
            InsurancePlanItem(
                plan_id=plan.id,
                product_id=item.product_id,
                priority=item.priority,
                recommendation_reason=item.recommendation_reason,
                annual_premium_budget=item.annual_premium_budget,
            )
            for item in data.items
        ]
        self.session.add_all(plan_items)
        return plan
```

`flush()` 会把方案的 INSERT 发送给数据库，从而得到方案 ID，但不会提交事务。取得 `plan.id` 后，Repository 才能为每个方案项设置正确的 `plan_id`。

### 8.6 定义 Service

在 `app.modules.insurance_plan.service.py` 中控制事务：

```python
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.insurance_plan.repository import InsurancePlanRepository
from app.modules.insurance_plan.schemas import InsurancePlanCreate


class InsurancePlanService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = InsurancePlanRepository(session)

    async def create_plan(
        self,
        user_id: int,
        data: InsurancePlanCreate,
    ) -> UUID:
        try:
            plan = await self.repository.create(
                user_id=user_id,
                data=data,
            )
            await self.session.commit()
            return plan.id
        except Exception:
            await self.session.rollback()
            raise
```

方案和方案项必须作为一个整体保存：全部成功才提交，任何一步失败都回滚。否则可能出现方案已经保存，但方案项只保存了一部分的数据不一致问题。

### 8.7 自定义 Context

保存保险方案时必须知道方案属于哪个用户。但 `user_id` 不能定义成普通工具参数，否则大模型可以自行生成任意用户 ID，导致方案保存到错误用户。

在 LangChain 中，提供了 Context 用来向一次 Agent 调用传递外部环境信息，例如当前用户、权限等。它可以传递给 `tool`，并且不会作为工具参数暴露给大模型。

在 `app.agents.schemas.py` 中定义：

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class InsuranceAgentContext:
    """保险顾问Agent运行时上下文"""

    user_id: int
```

`frozen=True` 表示 Context 创建后不能修改，符合运行时上下文只提供外部信息、不保存任务中间状态的定位。

### 8.8 定义保存方案工具

修改 `app.agents.tools.py`，保留已有候选产品查询工具，并新增保存方案工具：

```python
from decimal import Decimal

from langchain.tools import ToolRuntime, tool

from fastapi.encoders import jsonable_encoder
from app.agents.schemas import InsuranceAgentContext
from app.infra.database import AsyncSessionFactory
from app.modules.insurance_plan.schemas import InsurancePlanCreate
from app.modules.insurance_plan.service import InsurancePlanService
from app.modules.product.service import ProductService


@tool
async def query_candidate_products(
    categories: list[str],
    premium_min: Decimal | None = None,
    limit_per_category: int = 5,
) -> list[dict]:
    """根据险种和保费条件查询可用于推荐的候选保险产品。

    当用户咨询具体保险产品或需要保险产品推荐时使用。

    Args:
        categories: 产品分类列表，可选值为 medical、
            critical_illness、life、accident。
        premium_min: 最低保费上限，可选参数，只返回最低保费小于该值的产品。
        limit_per_category: 每个险种最多返回的产品数量，可选参数，默认5。
    """

    async with AsyncSessionFactory() as session:
        service = ProductService(session)
        products = await service.list_candidates(
            categories=categories,
            premium_min=premium_min,
            limit_per_category=limit_per_category,
        )
    # 把结果转为JSON返回给LLM，方便LLM阅读
    return jsonable_encoder(products)

@tool
async def save_insurance_plan(
    plan: InsurancePlanCreate,
    runtime: ToolRuntime[InsuranceAgentContext],
) -> dict[str, str]:
    """
    保存当前用户的保险推荐方案。
    当你查询完候选产品后，根据用户画像、候选产品生成保险组合方案，保存到数据库
    """

    async with AsyncSessionFactory() as session:
        service = InsurancePlanService(session)
        plan_id = await service.create_plan(
            user_id=runtime.context.user_id,
            data=plan,
        )

    return {
        "plan_id": str(plan_id),
        "message": "保险方案保存成功",
    }
```

`runtime` 是 LangChain 自动注入的 `ToolRuntime`，不会出现在大模型看到的工具参数中。工具通过 `runtime.context.user_id` 取得后端传入的当前用户 ID。

保险方案数据则由大模型按照 `InsurancePlanCreate` 生成。这样用户身份由后端控制，方案内容由 Agent 根据用户需求和候选产品生成，两类数据的来源不会混在一起。

### 8.9 为 Agent 配置 Context 和工具

修改 `app.agents.insurance_advisor.py`，注册 Context Schema 和保存工具：

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.agents.schemas import InsuranceAgentContext
from app.core.config import settings
from app.core.logging import get_logger

from .tools import query_candidate_products, save_insurance_plan
logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
你需要使用专业、准确、容易理解的语言回答用户的保险问题。
当信息不足时，应先向用户追问，不要编造保险产品或保障内容。
给用户推荐保险方案时，必须先查询候选产品，根据用户画像，推荐合适的保险组合，再调用工具保存方案。
"""


def init_insurance_agent(checkpointer: AsyncPostgresSaver):
    """初始化保险顾问Agent"""

    # 1.初始化模型
    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="deepseek",
        api_key=settings.llm.api_key,
        extra_body={"thinking": {"type": "disabled"}},
    )

    # 2.创建Agent
    agent = create_agent(
        model=model,
        tools=[query_candidate_products, save_insurance_plan],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        context_schema=InsuranceAgentContext,    # Context约束
    )
    logger.info("保险顾问Agent初始化成功~✅️")
    return agent
```

`context_schema` 告诉 Agent 本次运行会接收哪种 Context。注册保存工具后，大模型可以先查询真实候选产品，再使用候选产品 ID 生成并保存结构化方案。

### 8.10 传递当前用户 Context

当前登录用户由 `ChatService.stream_chat()` 接收。修改 `app.modules.chat.service.py`，继续把 `user_id` 传给内部流式方法，并在调用 Agent 时创建 Context：

```python
from collections.abc import AsyncIterator

from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.schemas import InsuranceAgentContext
from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository


class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def stream_chat(
        self,
        user_id: int,
        request: ChatRequest,
    ) -> AsyncIterator[ServerSentEvent]:
        # 1.校验会话是否属于当前用户
        thread = await self.repository.find_owned(
            request.thread_id,
            user_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError

        # 2.校验通过后，调用Agent

        # 2.1.准备Agent输入
        _input = {"messages": [HumanMessage(content=request.message)]}
        config = {"configurable": {"thread_id": str(request.thread_id)}}
        context = InsuranceAgentContext(user_id=user_id)

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            context=context,
            version="v3",
        )

        # 2.3.只读取消息中的文本增量
        async for message in stream.messages:
            async for text in message.text:
                yield ServerSentEvent(data=text, event="message")
        # 2.4.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

### 8.11 测试方案保存

重启项目，访问 http://localhost:5173/advisor，与保险顾问对话，最终可以实现方案保存：

![image.png](图片/Day06/image%2016.png)

查看数据库，也能看到数据插入了：

![image.png](图片/Day06/image%2026.png)

![image.png](图片/Day06/image%2013.png)

当前版本会在大模型生成方案后立即写入数据库，用户还没有机会检查产品、预算和推荐理由。这是为了先验证保存链路而保留的临时实现，并不是最终业务方案。

更可靠的方式，是加入人工确认：Agent 生成方案后先暂停并把方案展示给用户，只有用户明确确认后才继续执行保存操作。
