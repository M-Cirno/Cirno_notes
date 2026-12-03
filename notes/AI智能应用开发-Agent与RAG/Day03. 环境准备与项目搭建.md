---
title: "Day03. 环境准备与项目搭建"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "部署"
  - "RAG"
  - "Agent"
outline: [2, 4]
---

# Day03. 环境准备与项目搭建

## 1. 本节要点

- 认识「安心保」在线保险商城项目：整体架构、技术栈与业务模块划分
- 用 Docker Compose 一键启动 PostgreSQL、Milvus 等基础设施，并验证连接
- 本地部署并运行 React 前端项目
- 初始化 agent-service 后端：基于 pydantic-settings 的统一配置管理、日志、启动类、数据库连接池与生命周期管理
- 基于 FastAPI 分层架构（router / service / repository / schemas / models）开发「查询产品列表」与「查询推荐候选产品」接口

## 2. 认识项目

「安心保」是一个在线保险商城，其中包含一个 AI 智能保险顾问，可以协助用户选购保险、理赔。

![image.png](图片/Day03/image%2032.png)

「安心保」是一个在线保险商城，集合了各大保险公司的保险产品，让你可以一站式构筑自己的保险组合方案。在商城中会展示大量不同类型的保险产品，例如：

- **百万医疗险**（“报销型”主力）：解决大病医疗费，社保报完剩下一万以上的部分，凭发票报销，最高能报几百万。主要担心的是“看不起病”。
- **重疾险**（“给付型”主力）：确诊合同约定的大病，直接赔一笔现金（比如买 50 万赔 50 万），这笔钱可以自由支配，用于还房贷、康复营养费或弥补收入损失。主要担心的是“养病没收入”。
- **寿险**（“责任型”主力）：在保障期内身故或全残，赔一笔钱给家人。主要防止家庭经济支柱突然倒下，房贷、子女教育、老人赡养无法维系。主要担心的是“走得太早，责任未尽”。
- **意外险**（“伤残型”主力）：保外来的、突发的、非本意的、非疾病的意外事故。核心作用是赔付伤残等级（按比例赔保额），并报销意外导致的医疗费。主要担心的是“残而不死”带来的长期经济负担。

普通用户对保险产品了解有限，面对众多保险产品会有很多疑问：

- 自己应该买哪几类保险？
- 每类保险选哪个产品？
- 这些保险条款是什么意思？
- 条款里哪些内容影响理赔？

因此，「安心保」商城还提供了 AI 智能保险顾问，可以协助用户选购保险、产品答疑、解释条款、指引理赔。

### 2.1 整体架构

整个系统包含两个部分：

- **frontend**：前端，提供一个保险商城页面，用户可以浏览产品、登录注册、进入智能客服。
- **agent-service**：后端，包含两部分内容：
  - 传统保险业务：例如用户认证、产品查询、保费试算模板、保险方案、订单、保单、理赔记录。
  - 保险顾问业务：例如意图路由、保险组合推荐、条款问答、理赔咨询。

详细说明：

- **frontend（前端）**——已就绪，你无需开发。基于 React + Ant Design，提供保险商城界面和客服对话框。你只需要关心它发给 agent-service 的请求格式。
- **agent-service（后端）——**未完成，需要你开发。基于 Python FastAPI 编写，负责传统后端工作以及 Agent 和 RAG 开发。
  - 业务部分：
    - 用户注册登录
    - 产品查询
    - 保费计算
    - 保单管理
    - 理赔记录
  - Agent 部分：
    - 接收用户消息，理解意图（想买保险？想理赔？还是随便聊聊？）
    - 检索保险条款知识库（RAG，后续章节实现）
    - 调用工具（查产品、算保费、生成方案）
    - 用大模型生成自然语言回复，流式推送给前端

### 2.2 技术栈

| 层         | 技术                                             |
| ---------- | ------------------------------------------------ |
| Web 框架   | FastAPI                                          |
| AI 编排    | LangGraph（状态图）+ LangChain（模型/工具/消息） |
| 大模型     | DeepSeek（通过 OpenAI 兼容接口）                 |
| 向量数据库 | Milvus 2.6                                       |
| 关系数据库 | PostgreSQL 16                                    |
| 前端       | React + Ant Design                               |
| 包管理     | uv                                               |
| 部署       | Docker Compose                                   |

## 3. 环境准备

项目中需要一些基础设施，包括：

- **PostgreSQL**：数据库，类似 MySQL、Sqlite、SqlServer、Oracle。
- **Milvus**：向量数据库。
  - **Etcd**：Milvus 的依赖，集群管理。
  - **MinIO**：Milvus 依赖，对象存储。
  - **attu**：Milvus 的图形化界面工具，方便你查看和管理 Milvus 数据。

> etcd 和 MinIO 是 Milvus 的依赖组件——etcd 存集群元数据，MinIO 存原始数据文件。你不需要单独操作它们。

### 3.1 部署说明

要部署的组件及其端口信息：

| 服务       | 端口      | 用途                                                                       |
| ---------- | --------- | -------------------------------------------------------------------------- |
| PostgreSQL | 5432      | 存储业务数据和对话历史，默认 DB：insurance，用户名：insurance/insurance123 |
| Milvus     | 19530     | 向量存储与检索                                                             |
| etcd       | 2379      | Milvus 依赖的元数据存储                                                    |
| MinIO      | 9000/9001 | Milvus 依赖的对象存储                                                      |
| attu       | 3000      | Milvus 的图形界面工具                                                      |

项目提供了部署材料和 docker-compose 脚本，一个命令全部启动。

### 3.2 部署物料

在课前资料【资料\04.课前代码】中找到提供的部署文件和源码：

![image.png](图片/Day03/image%2011.png)

其中有两部分：

![image.png](图片/Day03/image%209.png)

其中 deploy 目录中就是部署的脚本：

![image.png](图片/Day03/image%2036.png)

### 3.3 执行部署

#### 3.3.1 部署虚拟机

在 VMware 中打开课程资料提供的虚拟机：

![image.png](图片/Day03/image%205.png)

并做如下网段配置：

![企业微信截图_17903863504232.png](图片/Day03/企业微信截图_17903863504232.png)

部署前一定要确保防火墙关闭，如果忘了关闭请执行下面的命令：

```Shell
# 停止防火墙
systemctl stop firewalld

# 永久关闭防火墙
systemctl disable firewalld

# 重启Docker
systemctl restart docker
```

1）首先，上传物料

把课前资料提供的部署物料【资料\04.课前代码\hm-insurance\deploy】上传到虚拟机的 root 目录：

![image.png](图片/Day03/image%201.png)

2）接着，执行脚本

进入 `/root/depoly` 目录，执行命令：

```Shell
# 启动
docker compose up -d
```

结果：

![image.png](图片/Day03/image%2034.png)

### 3.4 验证

当所有服务都显示为 Healthy 或者 Started，证明启动成功。不过，这还不够，你还需要连接服务测试一下。

#### 3.4.1 数据库连接

使用的数据库是 PostgreSQL，类似于 MySQL，默认的连接信息如下：

- 数据库名：insurance
- 用户名：insurance
- 密码：insurance123

你可以使用数据库连接客户端来测试连接：

![image.png](图片/Day03/image%203.png)

连接信息这样填：

![image.png](图片/Day03/image%2012.png)

连接成功后，可以看到准备好的数据库表：

![image.png](图片/Day03/image%2020.png)

#### 3.4.2 Milvus 连接

Milvus 有一个 web 控制台，端口是 3000，在浏览器输入地址：`http://192.168.150.101:3000` 即可访问：

![image.png](图片/Day03/image%204.png)

首次访问，需要注册一个管理员的用户名和密码，密码必须 8 位以上，且必须有大写、小写、数字、下划线中的 3 个类型。例如：`admin/admin_123`。

注册后即可登录：

![image.png](图片/Day03/image%2018.png)

登录后，可以看到 Milvus 信息：

![image.png](图片/Day03/image%2033.png)

### 3.5 运行前端

课程提供了前端源码，是基于 nodejs 开发。为了方便你后续修改学习，提供的是源码，你需要在本地基于 nodejs 部署。

![image.png](图片/Day03/image%2017.png)

#### 3.5.1 拷贝源码

你需要把【04.课前代码/hm-insurance】源码拷贝到一个**非中文、不包含特殊字符**的目录中，方便后续开发：

![image.png](图片/Day03/image%2023.png)

#### 3.5.2 部署 frontend

前端项目基于 node，所以需要用 npm 来安装依赖，然后在本地启动。

进入 frontend 目录，执行命令，安装依赖：

```Python
npm install
```

如图：

![image.png](图片/Day03/image%2026.png)

然后运行命令，启动项目：

```Python
npm run dev
```

![image.png](图片/Day03/image%2025.png)

可以看到，前端端口是 5173，你要访问：`http://localhost:5173`

![image.png](图片/Day03/image%2015.png)

#### 3.5.3 VibeCoding 开发

如果你想要继续完善或拓展 frontend 的功能，可以使用 Claude Code，基于 VibeCoding 开发。

注意，不要在 `frontend` 目录，而是在 `hm-insurance` **目录启动 Claude Code**，这样它才能同时兼顾到前后端代码。

![image.png](图片/Day03/image%2014.png)

## 4. agent-service 初始化

### 4.1 项目结构

在实际项目开发中，业务会很复杂，业务领域也很多，为了方便管理，项目必须按照职责严格划分不同的包和模块。项目的职责主要可以分为：

- **core**：核心模块
- **infra**：基础设施模块
- **common**：通用模块
- **modules**：业务模块，主要是实现数据库的 CRUD 以及与前端对接。

业务模块再按照处理前端请求的流程划分。常见的项目结构有两种：

![image.png](图片/Day03/image%2022.png)

接下来，会按照**业务功能**来划分包结构。

### 4.2 项目初始化

接下来正式进入后端（agent-service）开发。本节会认识**项目结构**的组织方式、项目依赖，以及项目中的一些基础代码：

- **项目核心：**
  - config：全局配置
  - logging：全局日志
- **基础设施：**
  - database：数据库连接池配置
- **启动类：**
  - main.py：初始化 FastAPI

开发工具使用 `PyCharm`。

首先，在 `hm-insurance` 下创建一个新的项目，命名为 `agent-service`：

![image.png](图片/Day03/image%2035.png)

创建完成后，修改 `pyproject.toml` 文件，内容如下：

```TOML
[project]
name = "agent-service"
version = "0.1.0"
description = "Insurance AI agent service"
requires-python = ">=3.14"
dependencies = [
    "aiostream>=0.7.1",
    "asyncpg>=0.31.0",
    "beautifulsoup4>=4.15.0",
    "dashscope>=1.26.4",
    "fastapi>=0.139.2",
    "ipykernel>=7.3.0",
    "langchain>=1.3.14",
    "langchain-community>=0.4.2",
    "langchain-deepseek>=1.1.0",
    "langchain-mcp-adapters>=0.3.0",
    "langchain-milvus>=0.4.0",
    "langchain-ollama>=1.1.0",
    "langchain-text-splitters>=1.1.2",
    "langgraph-checkpoint-postgres>=3.1.0",
    "mineru-open-sdk>=0.2.5",
    "openai>=2.48.0",
    "psycopg[binary,pool]>=3.3.4",
    "pwdlib[argon2]>=0.3.0",
    "pydantic>=2.13.4",
    "pydantic-settings>=2.14.2",
    "pyjwt>=2.13.0",
    "pymilvus>=3.0.0",
    "pypdf>=6.14.2",
    "sqlalchemy[asyncio]>=2.0.51",
    "structlog>=26.1.0",
    "uvicorn>=0.51.0",
]


[[tool.uv.index]]
url = "https://mirrors.aliyun.com/pypi/simple/"
default = true
```

执行命令，下载依赖：

```TOML
uv sync
```

### 4.3 环境变量与配置管理

在之前的开发中，很多配置信息都是直接写死在代码中的，例如：

- 项目端口
- 项目名称
- DeepSeek 密钥
- DeepSeek 地址
- 数据库地址
- 数据库端口
- 数据库用户名
- 数据集密码
- 日志级别
- ...

虽然 DeepSeek 的密钥可以配置在系统环境变量。但是项目的配置不仅仅是 DeepSeek，还有很多其它配置，在系统环境变量中配置太麻烦，在代码中写死不方便管理，而且存在泄露风险。

所以，在开发过程中通常会在项目中用 `.env` 文件来配置项目关键参数，而在部署时才用系统环境变量、命令行参数来替换。企业开发时，系统环境变量、`.env` 文件、命令参数等配置，通常都会使用 `pydantic-settings` 来管理，它可以同时兼容以上所有配置方式。

依赖（已安装）：

```Shell
uv add pydantic-settings
```

#### 4.3.1 配置 .env

在项目根目录下新建一个普通文件，命名为 `.env`：

![image.png](图片/Day03/image%2021.png)

项目的环境变量统一定义到根目录下的 `.env` 中：

![image.png](图片/Day03/image%2027.png)

其中内容如下：

```Properties
# 应用配置
APP_NAME=安心保
APP_DEBUG=true
APP_HOST=0.0.0.0
APP_PORT=8001

# 日志配置
LOGGING_LEVEL=INFO

# 数据库配置
DB_HOST=192.168.150.101
DB_PORT=5432
DB_NAME=insurance
DB_USER=insurance
DB_PASSWORD=insurance123

# 模型配置
DEEPSEEK_API_KEY=your_deepseek_api_key
CHAT_MODEL=deepseek-v4-flash
```

需要注意的几个地方：

- `DEEPSEEK_API_KEY`：设置成你自己的 key。

#### 4.3.2 配置加载

配置好了 `.env` 文件，接下来就可以使用 `pydantic_settings` 做配置加载和管理。`pydantic_settings` 基于 `BaseModel` 来保存配置信息，它不仅可以加载配置，更可以做配置**校验**和**加工**。

在 `app.core` 包新建一个 `config.py` 文件：

![image.png](图片/Day03/image%2031.png)

内容：

```Python
from pathlib import Path

from pydantic import Field, computed_field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

# 以当前文件为基准，找向上2级的父目录，也就是项目的根目录
APP_ROOT = Path(__file__).resolve().parents[2]

class EnvSettings(BaseSettings):
    """公共settings，配置.env文件位置"""
    model_config = SettingsConfigDict(
        env_file=(APP_ROOT / ".env",),
        env_file_encoding="utf-8",
        extra="ignore",  # settings中未定义的字段被忽略
    )

class AppSettings(EnvSettings):
    """应用相关设置"""
    name: str = Field(alias="APP_NAME")
    host: str = Field(alias="APP_HOST", default="127.0.0.1")
    port: int = Field(alias="APP_PORT", default=8001)
    debug: bool = Field(alias="APP_DEBUG", default=True, description="是否开启FastAPI的DEBUG模式")

class DatabaseSettings(EnvSettings):
    """数据库相关设置"""
    host: str = Field(alias="DB_HOST", default="localhost")
    port: int = Field(alias="DB_PORT", default=5432)
    name: str = Field(alias="DB_NAME", default="insurance")
    user: str = Field(alias="DB_USER", default="insurance")
    password: str = Field(alias="DB_PASSWORD", default="insurance123")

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

class LLMSettings(EnvSettings):
    """模型相关配置"""
    api_key: str = Field(alias="DEEPSEEK_API_KEY")
    chat_model: str = Field(alias="CHAT_MODEL", default="deepseek-v4-flash")

class LoggingSettings(EnvSettings):
    """日志相关配置"""
    level: str = Field(alias="LOGGING_LEVEL", default="INFO")  # 可选值：DEBUG、INFO、WARNING、ERROR、CRITICAL

class Settings(BaseSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)

# 项目启动直接初始化
settings = Settings()
```

测试：在项目中新建一个 `notebooks` 目录，用来存放测试的 Notebook 代码。然后在 `notebooks` 下新建一个 `day03`，在 `day03` 新建一个 `01.测试settings.ipynb` 文件：

![image.png](图片/Day03/image%202.png)

写一个测试，访问 `settings`：

```Python
from app.core.config import settings

print(settings.app.name)

print(settings.model_dump_json(indent=2))
```

> **报错：Jupyter is not installed**
>
> **uv 安装命令（当前虚拟环境）**
>
> ```Plain Text
> uv add jupyter
> ```

#### 4.3.3 配置加载优先级

Pydantic Settings 支持多种不同的配置方式，包括：

- 命令行参数
- Settings 构造函数
- 系统环境变量（os.environ）
- .env 文件
- ...

如果上述配置同时存在，其加载顺序和优先级如下图：

![image.png](图片/Day03/image%2039.png)

**结论：**

- 系统环境变量优先级高于 .env 文件。
- 开发中用 `.env` 配置，方便调试。
- 生产环境通过系统环境变量、命令行参数注入，覆盖 `.env` 文件中的密钥等关键配置，更安全可靠。

### 4.4 日志

项目中日志需要统一配置，在 `app.core` 包下单独定义一个处理日志的文件 `logging.py`：

![image.png](图片/Day03/image%208.png)

内容：

```Python
from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(level: str = "INFO") -> None:
    """配置彩色控制台日志。"""
    log_level = _log_level(level)

    # 配置 Python 标准 logging
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.handlers.clear()

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(
        logging.Formatter("%(message)s")
    )

    root_logger.addHandler(console_handler)

    # 配置 structlog
    processors: list[Any] = [
        # 合并 request_id、conversation_id 等上下文变量
        structlog.contextvars.merge_contextvars,
        # 添加 Logger 名称
        structlog.stdlib.add_logger_name,
        # 添加日志级别
        structlog.stdlib.add_log_level,
        # 添加时间
        structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S", utc=False),
        # 允许添加占位符参数
        structlog.stdlib.PositionalArgumentsFormatter(),
        # 渲染 stack_info=True
        structlog.processors.StackInfoRenderer(),
        # 渲染异常堆栈
        structlog.processors.format_exc_info,
        # 彩色控制台渲染
        structlog.dev.ConsoleRenderer(colors=True),
    ]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # 控制第三方库日志数量
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO
        if log_level == logging.DEBUG
        else logging.WARNING
    )

    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """获取 structlog 日志器。"""
    return structlog.get_logger(name)

def _log_level(level: str) -> int:
    """将字符串日志级别转换为 logging 常量。"""
    return getattr(logging, level.strip().upper(), logging.INFO)
```

### 4.5 启动类

接下来，在 `app` 包写一个启动类 `main.py`：

![image.png](图片/Day03/image%2029.png)

在其中编写，初始化 FastAPI 和项目启动的入口：

```Python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
import uvicorn

# 初始化日志系统
configure_logging(settings.logging.level)
logger = get_logger(__name__)

app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
)

@app.get("/health", summary="健康检测接口")
async def health_check() -> dict[str, str]:
    logger.info("执行健康检查")
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False
    )
```

### 4.6 启动测试

启动项目，访问：`http://127.0.0.1:8001/docs`，可以看到 FastAPI 提供的文档：

![image.png](图片/Day03/image%2030.png)

### 4.7 数据库连接池

#### 4.7.1 补充连接池配置

首先，在 `app.core.config.py` 中添加数据库连接池相关参数：

```Python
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
    pool_recycle: int = Field(alias="DB_POOL_RECYCLE", default=1800)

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

#### 4.7.2 统一管理连接池

项目中，**数据库连接池**需要统一管理，然后通过依赖注入方式给每个用户请求分发连接，连接断开后自动释放连接。

新建一个 `app.infra` 包，然后新建一个 `database.py` 文件：

![image.png](图片/Day03/image%2037.png)

内容如下：

```Python
from collections.abc import AsyncGenerator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings
from app.core.logging import get_logger
logger = get_logger(__name__)

# 1. 数据库连接地址
if not settings.db or not settings.db.url:
    raise RuntimeError("db.url未配置，初始化数据库失败！")
DATABASE_URL = settings.db.url

# 2. 创建异步数据库引擎
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=settings.db.echo,                  # 是否打印SQL语句
    pool_size=settings.db.pool_size,        # 连接池中长期保留的连接数
    max_overflow=settings.db.max_overflow,  # 连接池满后，允许临时创建的额外连接数
    pool_recycle=settings.db.pool_recycle,  # 连接存活超过该时间后，在下次取出时重新创建
    pool_pre_ping=True,                     # 从连接池取出连接时，先检查连接是否有效
)

# 3. 创建异步 Session 工厂
AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    autoflush=False,        # 执行查询前不自动 flush
    expire_on_commit=False, # commit 后保留 ORM 对象中的属性值
)

# 4. 获取session的工具
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """ 为每个 FastAPI 请求创建独立的 AsyncSession，适用于依赖注入。"""
    async with AsyncSessionFactory() as session:
        yield session

# 5. 释放数据库连接池
async def close_database() -> None:
    """ 关闭数据库引擎并释放连接池中的连接。应在应用关闭时调用。"""
    await engine.dispose()
    logger.info("数据库连接池已关闭~")

# 6. 数据库健康检查
async def check_database() -> None:
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
    logger.info("数据库连接池初始化成功~✅️")
```

#### 4.7.3 生命周期管理

你需要在项目启动时初始化数据库连接池，在项目停止时关闭连接池。

由于连接池默认是懒加载，第一次访问时才会初始化。所以，你需要在项目启动时调用 `check_database`，测试并初始化连接，在项目停止时调用 `close_db`，关闭数据库连接池。

这些都需要通过 FastAPI 的生命周期管理，在 `main.py` 中实现。

修改 `app.main.py`，添加下面的逻辑：

```Python
from contextlib import asynccontextmanager

# 生命周期管理（预留）
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    try:
        await check_database()
        yield
    finally:
        logger.info("应用关闭中... ")
        await close_database()

app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan,
)
```

准备好数据库连接，接下来就可以正式开发业务功能了。

#### 4.7.4 补充：协程、Session、连接池与生命周期概念

数据库连接池属于项目的基础设施，需要全局统一配置，并在 FastAPI 中用生命周期来管理。

数据库连接池用于存放数据库连接。程序访问数据库时，需要先从连接池中获取连接，才能和数据库通信。

通过 session 完成和数据库的交互，session 底层会从数据库连接池中取出连接，支撑数据库访问。

**线程与协程**

线程是操作系统调度的最小执行单元。协程是运行在线程之内的一段可中断代码；由事件循环调度，在线程内部分配协程去使用 CPU。

FastAPI 应用会运行在主线程中。请求到达后，会为这个请求创建对应的协程来处理。当请求协程 A 拿到 session 执行数据库 IO 操作时，会遇到 IO 等待。遇到等待时，通过 `await` 主动让出 CPU 控制权。协程 A 让出 CPU 后，事件循环感知到该协程处于等待状态，就把 CPU 调度给就绪的请求协程 B 继续执行。

**完整处理流程**

请求协程执行 CRUD 业务逻辑，需要操作数据库时，通过 session 与数据库交互。session 底层会从数据库连接池中获取一条连接，用于本次数据库访问。请求处理完成后，session 并不会销毁底层连接，而是自动把连接归还回连接池，供后续请求复用。

连接池统一管理，借助 FastAPI 的 `lifespan` + `@asynccontextmanager` 生命周期钩子来管理：

- 应用启动阶段：
  1. 校验数据库连通性；
  2. 数据库连接池是懒加载机制，默认不会提前创建连接，所以执行 SQL 预唤醒，预先建立连接。
- 应用关闭阶段：主动销毁连接池、释放所有数据库连接，避免连接泄漏。

## 5. 业务开发

接下来正式开发业务功能。

### 5.1 开发规范

项目中采用的是前后端分离的架构模式。

> **什么是前后端分离？**
>
> 在前后端分离架构中，前端与后端各司其职：
>
> - **前端**：负责渲染页面，展示数据。
> - **后端**：负责提供前端展示所需的数据，例如商品信息、用户信息等。
>
> 也就是说：后端负责“生产原材料（数据）”，前端负责“把原材料做成成品（界面）”。

#### 5.1.1 接口文档

既然前后端分开了，前端要拿数据，就得知道去哪拿、怎么拿、拿到的数据长什么样。接口文档就是一份说明书，里面清清楚楚写着：

- 去哪拿（请求地址 URL）
- 怎么拿（请求方式，是 GET 还是 POST）
- 要带什么条件（请求参数，比如“查学号 001 的学生”）
- 拿到的是什么样（返回的数据格式，比如 `{"name":"张三"}`）

> **接口文档有什么用？**
>
> - 接口文档是前后端交互的标准，前后端参考同一份标准，同时开发，效率翻倍。
> - 只要前后端都遵循接口文档，前后端写好的代码一定可以正常交互。交互出错，也能快速定位是前端还是后端的责任。

在项目中，由于前端是基于接口文档提前写好的，因此开发后端时也**必须严格遵循接口文档**，这样就可以直接与前端交互，实现功能。

在线笔记提供了两份接口文档：

- [保险业务接口文档](https://my.feishu.cn/wiki/VCv6wzhr2i94KCkj7Bwc4GkdnNc)：与保险相关的业务接口，如登录、注册、保险商品查询等
- [智能客服接口文档](https://my.feishu.cn/wiki/XxdQwOlDpiaRRMk2thYcVEOKnte)：与 AI 智能客服相关接口，如会话管理、对话聊天等

完整的保险业务接口非常多，你并不需要全都开发，目前只需要做下面几个与保险产品（Product）有关的接口：

- 5.2. 查询产品列表：[保险业务接口文档](https://my.feishu.cn/wiki/VCv6wzhr2i94KCkj7Bwc4GkdnNc?fromScene=spaceOverview&wiki_all_space_view_source=space_sidebar#share-YzYmdZorLo7vDUxmJrqcobRxnAe)
- 5.3. 查询推荐候选产品

后续可以继续完成其它接口。

#### 5.1.2 开发流程

按照之前的项目结构说明，业务功能要放到 `app.modules` 包，并且给不同的业务创建子包，例如产品相关业务，就创建一个 `product` 包。如图：

![image.png](图片/Day03/image%2019.png)

在 `product` 下，又包含 `router`、`service`、`repository`、`schemas`、`models` 等模块，模块间关系如下：

- `router`、`service`、`repository` 之间是依赖关系，`router` 依赖于 `service`，`service` 依赖于 `repository`。
- `schemas` 是按照接口文档规范定义的请求和响应约束模型，`models` 是数据库表映射类，这两类数据在各层间传递，需要先定义出来。
- 开发业务时从底层的 `repository` 开始，逐层向上开发。

### 5.2 查询产品列表

目前访问前端首页，可以看到页面虽然出来了，但数据是没有的：

![image.png](图片/Day03/image%2013.png)

这就是缺少后端接口，查不到对应的数据，所以无法渲染。

#### 5.2.1 接口信息

对应的接口信息如下：

查询有效的保险产品，可以按产品分类过滤，接口直接返回产品列表。

| 请求方式 | 请求路径           | 是否需要登录 |
| -------- | ------------------ | ------------ |
| `GET`    | `/api/v1/products` | 否           |

**Query 参数**：

| 参数       | 类型   | 必填 | 默认值 | 说明                             |
| ---------- | ------ | ---- | ------ | -------------------------------- |
| `category` | string | 否   | 无     | 产品分类；不传时查询全部有效产品 |

**请求示例**：

```bash
curl "http://127.0.0.1:8001/api/v1/products?category=medical"
```

**响应字段**：

| 字段              | 类型        | 说明             |
| ----------------- | ----------- | ---------------- |
| `[]`              | array       | 产品列表         |
| `[].id`           | number      | 产品 ID          |
| `[].name`         | string      | 产品名称         |
| `[].clause_name`  | string      | 主条款文件名     |
| `[].category`     | string      | 产品分类         |
| `[].insurer`      | string      | 保险公司         |
| `[].image_url`    | string      | 产品图片地址     |
| `[].description`  | string      | 产品简介         |
| `[].min_premium`  | string/null | 最低年缴保费参考 |
| `[].max_premium`  | string/null | 最高年缴保费参考 |
| `[].target_group` | string/null | 适用人群         |
| `[].highlights`   | array       | 产品亮点         |
| `[].status`       | string      | 产品状态         |

**响应示例**：

```json
[
  {
    "id": 6,
    "name": "众安尊享e生百万医疗险2026版",
    "clause_name": "众安尊享e生百万医疗险2026版条款.pdf",
    "category": "medical",
    "insurer": "众安保险",
    "image_url": "https://files.huizecdn.com/file3/M00/B0/02/example.png",
    "description": "百万医疗险产品，覆盖住院、特殊门诊等医疗责任。",
    "min_premium": "255.00",
    "max_premium": "1420.00",
    "target_group": "30天-70周岁（1-6类职业）",
    "highlights": ["百万医疗", "医疗保障", "责任免除清晰"],
    "status": "active"
  }
]
```

接下来，按照这个接口文档要求来开发【**查询产品列表**】接口。

#### 5.2.2 Schemas

`schemas` 就是接口的请求参数和响应结果约束，严格按照接口文档要求定义即可。根据接口文档，请求参数是 `?` 拼接的参数，无需定义 `schemas`，只要定义响应结果 `schemas` 即可。

这个接口直接返回产品数组，因此不需要定义分页模型，只需要定义单个产品的响应模型 `ProductResponse`。

新建一个 `app.modules.product` 包，在其中新建一个 `schemas.py` 文件：

![image.png](图片/Day03/image%2038.png)

内容如下：

```python
from decimal import Decimal
from pydantic import BaseModel, field_validator


class ProductResponse(BaseModel):
    """保险产品响应结果"""

    id: int
    name: str
    clause_name: str
    category: str
    insurer: str
    image_url: str
    description: str
    min_premium: Decimal | None
    max_premium: Decimal | None
    target_group: str | None
    highlights: list[str]
    status: str
```

#### 5.2.3 Models

Schema 负责约束接口数据，Model 则负责描述数据库表。`products` 表结构如下：

```SQL
CREATE TABLE "products" (
    "id" SERIAL NOT NULL,
    "name" VARCHAR(200) NOT NULL,
    "clause_name" VARCHAR(300) NOT NULL,
    "category" VARCHAR(50) NOT NULL,
    "insurer" VARCHAR(120) NOT NULL,
    "image_url" TEXT NULL DEFAULT NULL,
    "description" TEXT NULL DEFAULT NULL,
    "min_premium" NUMERIC(14,2) NULL DEFAULT NULL,
    "max_premium" NUMERIC(14,2) NULL DEFAULT NULL,
    "target_group" VARCHAR(300) NULL DEFAULT NULL,
    "highlights" JSONB NULL DEFAULT NULL,
    "status" VARCHAR(30) NOT NULL DEFAULT 'active',
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY ("id")
);
```

只需要参考表结构定义 model 即可。

##### 统一基类和混入类

SqlAlchemy 的数据库表映射类都需要继承共同的**基类**：`Base`，不仅仅是 Product 业务需要，以后的其它业务模型都需要，所以属于公共父类，应该放到 `app.common` 包。

- **基类**：也就是 Base 类，标记当前类是 SqlAlchemy 的表相关实体类。
- **混入类**：就是提取一些表公共字段，其它表模型类继承了混入类，就省去了对应字段的编写，提高了复用性。

新建一个 `app.common` 包，然后新建一个 `models.py` 文件：

![image.png](图片/Day03/image%2024.png)

内容如下：

```Python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime
from sqlalchemy import DateTime, func

# SQLAlchemy的基类，所有数据库表模型都必须继承
class Base(DeclarativeBase):
    def __repr__(self) -> str:
        """通用的repr函数，用于控制台输出对象信息"""
        cls_name = self.__class__.__name__
        attrs = {}
        for key, val in vars(self).items():
            if key.startswith("_"):
                continue
            if isinstance(val, datetime):
                attrs[key] = val.strftime("%Y-%m-%d %H:%M:%S")
            else:
                attrs[key] = val
        return f"{cls_name}({attrs})"

# 通用的时间戳【混入类】，这样其它数据模型不用重复定义时间相关字段
class CreateAtMixin:
    # func.now() 会让数据库在插入时自动生成服务器时间（如 PostgreSQL 的 NOW()）
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class UpdateAtMixin:
    # onupdate=func.now() 会在每次数据行被 UPDATE 时，由 SQLAlchemy 自动更新该字段
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
```

`server_default=func.now()`：第一次数据库操作时，一次性写入数据库级别的实时时间。

`onupdate=func.now()`：第二次数据库操作时，实时更新值，实时更新数据库级别的实时时间。

##### Product 模型

然后是 Product 模型，在 `app.modules.product` 包中新建 `models.py`：

![image.png](图片/Day03/image%2016.png)

内容如下：

```python
from decimal import Decimal

from sqlalchemy import ARRAY, BigInteger, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.common.models import Base, CreateAtMixin, UpdateAtMixin


class Product(Base, CreateAtMixin, UpdateAtMixin):
    """保险产品"""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    clause_name: Mapped[str] = mapped_column(String(300))
    category: Mapped[str] = mapped_column(String(50))
    insurer: Mapped[str] = mapped_column(String(120))
    image_url: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    min_premium: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    max_premium: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    target_group: Mapped[str | None] = mapped_column(String(300))
    highlights: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        server_default="active",
    )
```

- `default="active"`：ORM 内存对象，内存层面默认值。
- `server_default="active"`：数据库表层面的默认值。

需要注意以下几点：

- `Product` 继承了 `CreateAtMixin` 和 `UpdateAtMixin`，因此这里不需要重复声明 `created_at` 和 `updated_at`。
- 金额字段在数据库中是 `NUMERIC(14, 2)`，Model 使用 `Decimal` 可以避免浮点误差。

#### 5.2.4 Repository

Repository 只负责数据库访问，不处理接口参数，也不组装响应对象。在 `app.modules.product` 包中新建 `repository.py`：

![image.png](图片/Day03/image.png)

内容如下：

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product


class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find_by_category(
        self,
        category: str | None = None,
    ) -> list[Product]:
        # 1.组装查询条件
        # 1.1.默认只查询active状态的产品
        conditions = [Product.status == "active"]
        # 1.2.如果有category，则添加category过滤
        if category:
            conditions.append(Product.category == category)

        # 2.查询产品列表
        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )
        return products.all()
```

查询只需要执行一条 SQL：根据可选的产品分类组装过滤条件，然后按产品 ID 升序返回全部符合条件的数据。接口仅展示有效产品，因此默认增加 `status == "active"` 条件。

#### 5.2.5 Service

Service 负责组织业务流程：开启事务（如果有必要的话）、调用 Repository，并把数据库 Model 转换为接口 Schema。在 `app.modules.product` 包中新建 `service.py`：

![image.png](图片/Day03/image%2010.png)

内容如下：

```python
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.repository import ProductRepository
from app.modules.product.schemas import ProductResponse


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)

    async def list_products(
        self,
        category: str | None = None,
    ) -> list[Product]:
        return await self.repository.find_by_category(category)
```

#### 5.2.6 Router

Router 只负责 HTTP 层：声明路径、接收并校验查询参数、注入数据库会话，然后把请求交给 Service。具体请求信息参考接口文档：

**基础信息：**

| 请求方式 | 请求路径           | 是否需要登录 |
| -------- | ------------------ | ------------ |
| `GET`    | `/api/v1/products` | 否           |

**Query 参数**：

| 参数       | 类型   | 必填 | 默认值 | 说明                             |
| ---------- | ------ | ---- | ------ | -------------------------------- |
| `category` | string | 否   | 无     | 产品分类；不传时查询全部有效产品 |

**响应格式**：`list[ProductResponse]`

在 `app.modules.product` 包中新建 `router.py`：

![image.png](图片/Day03/image%2028.png)

内容如下：

接口中 `response_model=list[ProductResponse]`，就是告诉 FastAPI，接口最终要返回给前端的数据是什么数据格式，必须是 `ProductResponse` schemas 模型组成列表。

`await service.list_products(category)` 会返回 `list[product]`，FastAPI 会自动转换，遍历 `list[product]` 里面每一个属性，最终转成 json 给到前端。

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from app.modules.product.schemas import ProductResponse
from app.modules.product.service import ProductService

#路由分组管理器，可以把同一业务类的接口放在一起管理
router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("", response_model=list[ProductResponse])
async def list_products(
    category: str | None = None,
    session: AsyncSession = Depends(get_session),
) -> list[ProductResponse]:
    # 1.获取Service
    service = ProductService(session)
    # 2.查询并返回产品列表
    return await service.list_products(category)
```

#### 5.2.7 注册路由与测试

最后在 `app.main` 中导入并注册产品 Router：

```python
from app.modules.product.router import router as product_router

# 创建 app 后注册路由
app.include_router(product_router)
```

启动服务后，访问 `http://127.0.0.1:8001/docs` 查看 FastAPI 自动生成的接口文档。

![image.png](图片/Day03/image%206.png)

#### 5.2.8 依赖注入

Router 中获取 service 的代码是手动创建对象，如果接口较多，每个接口都手动创建比较麻烦，可以将获取 service 的代码抽取为函数，通过依赖注入来获取：

```python
async def get_product_service(
    session: AsyncSession = Depends(get_session),
) -> ProductService:
    return ProductService(session)


@router.get("", response_model=list[ProductResponse])
async def list_products(
    category: str | None = None,
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    return await service.list_products(category)
```

- Router 依赖 Service，Service 依赖 Session，这些对象都可以通过依赖注入获取：
  - 定义 `get_product_service` 函数，通过依赖注入获取 `session`，再创建 `ProductService`。
  - 在 `list_products` 的参数列表中，通过依赖注入获取 `service`。

依赖注入流程图：

![image.png](图片/Day03/image%207.png)

### 5.3 查询推荐候选产品（作业）

保险推荐真实流程非常复杂，需要抽取所有保险产品的特征点，然后基于用户画像比较特征点来寻找合适方案。不过本案例采用简化版本，直接从数据库查询一批符合用户需求的，然后由 AI 来推荐。

推荐方案不能直接从全部产品中任意选择，而是要先按照**险种**和**预算**筛出一批候选产品，再交给后续推荐流程进行比较。本接口按险种分别查询，每个险种最多返回指定数量的有效产品。

例如：查询要求的保险类型（categories）有 `life`、`medical`，每个险种返回数量（`limit_per_category`）为 5，则查询的时候就根据 `life` 查询 5 个，根据 `medical` 查询 5 个，汇总到一起。

#### 5.3.1 接口信息

对应的接口信息如下：

按险种和保费条件查询可用于推荐的候选保险产品。

| 请求方式 | 请求路径                      | 是否需要登录 |
| -------- | ----------------------------- | ------------ |
| `GET`    | `/api/v1/products/candidates` | 否           |

**Query 参数**：

| 参数                 | 类型     | 必填 | 默认值 | 说明                         |
| -------------------- | -------- | ---- | ------ | ---------------------------- |
| `categories`         | string[] | 是   | 无     | 产品分类，可传多个           |
| `premium_min`        | number   | 否   | 无     | 只返回最低保费小于该值的产品 |
| `limit_per_category` | number   | 否   | `5`    | 每个险种最多返回数量         |

**请求示例**：

```bash
curl "http://127.0.0.1:8001/api/v1/products/candidates?categories=medical&categories=critical_illness&premium_min=2000&limit_per_category=5"
```

**响应格式**：`list[ProductResponse]`

响应是产品数组，数组元素字段与查询产品列表接口中的 `items[]` 完全一致，因此不需要再定义一套重复的 Schema。

```json
[
  {
    "id": 6,
    "name": "众安尊享e生百万医疗险2026版",
    "clause_name": "众安尊享e生百万医疗险2026版条款.pdf",
    "category": "medical",
    "insurer": "众安保险",
    "image_url": "https://files.huizecdn.com/file3/M00/B0/02/example.png",
    "description": "百万医疗险产品，覆盖住院、特殊门诊等医疗责任。",
    "min_premium": "255.00",
    "max_premium": "1420.00",
    "target_group": "30天-70周岁（1-6类职业）",
    "highlights": ["百万医疗", "医疗保障"],
    "status": "active"
  }
]
```

#### 5.3.2 Schemas 与 Models

该接口返回的仍然是保险产品，只是查询条件和返回数量不同，因此直接复用现有的 `ProductResponse` 和 `Product`，不需要新增 Schema 或 Model。

#### 5.3.3 Repository

修改 `app.modules.product.repository.py`，先导入 `Decimal`：

```python
from decimal import Decimal
```

然后在 `ProductRepository` 中添加产品查询方法，根据分类和保费查询，还可以限制查询数量：

```python
async def find_limited_by_category(
    self,
    category: str,
    premium_min: Decimal | None,
    limit: int,
) -> list[Product]:
    conditions = [
        Product.status == "active",
        Product.category == category,
    ]
    if premium_min is not None:
        conditions.append(Product.min_premium < premium_min)

    products = await self.session.scalars(
        select(Product)
        .where(*conditions)
        .order_by(
            Product.min_premium.asc().nullslast(),
            Product.id.asc(),
        )
        .limit(limit)
    )
    return products.all()
```

Repository 只负责数据库查询，不关心业务，所以只要接收 `category`、`premium_min` 和 `limit`，执行一条 SQL 并返回结果。至于要查询哪些险种、每个险种查询一次并最终汇总，这是候选产品筛选的业务流程，放到 Service 中处理。

#### 5.3.4 Service

修改 `app.modules.product.service.py`，先导入 `Decimal`，然后在 `ProductService` 中添加下面的方法：

```python
from decimal import Decimal

from app.modules.product.models import Product


async def list_candidates(
    self,
    categories: list[str],
    premium_min: Decimal | None,
    limit_per_category: int,
) -> list[Product]:
    candidate_products: list[Product] = []

    for category in dict.fromkeys(categories):
        products = await self.repository.find_limited_by_category(
            category=category,
            premium_min=premium_min,
            limit=limit_per_category,
        )
        candidate_products.extend(products)

    return candidate_products
```

Service 先利用 `dict.fromkeys()` 对险种去重，同时保留原有顺序；然后逐个险种调用 Repository，最后把每次查询得到的 `Product` 汇总到同一个列表中。这里直接返回 `list[Product]`，Router 声明的 `response_model` 会完成响应校验与序列化。

#### 5.3.5 Router

修改 `app.modules.product.router.py`，补充下面的导入：

```python
from decimal import Decimal
from typing import Annotated
from fastapi import APIRouter,Depends,Query
```

然后添加候选产品接口：

```python
@router.get("/candidates", response_model=list[ProductResponse])
async def list_candidates(
    categories: list[str] = Query(min_length=1),
    premium_min: Decimal | None = None,
    limit_per_category: int = 5,
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    return await service.list_candidates(
        categories=categories,
        premium_min=premium_min,
        limit_per_category=limit_per_category,
    )
```

说明：

- `categories` 没有默认值，因此至少要传一个险种；
- `premium_min` 必须大于 0；
- `limit_per_category` 限制在 1～10 之间，防止一次查询返回过多数据。
