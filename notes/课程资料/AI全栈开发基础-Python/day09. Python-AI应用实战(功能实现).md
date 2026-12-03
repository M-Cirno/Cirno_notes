---
title: "day09. Python-AI应用实战(功能实现)"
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

# day09. Python-AI应用实战(功能实现)

## 1. 本节要点

- 《AI智能伴侣》项目：一个 Web 端的 AI 情感陪伴应用，由前端页面 + 服务端（FastAPI）+ 文件存储构成，浏览器访问即可使用。
- Web 项目的组成与访问流程：前端程序负责展示，服务端程序（基于 Python 的 FastAPI）负责业务逻辑，数据暂存于文件中。
- 环境准备分两步：前端用 Nginx 托管静态页面（端口 88），服务端用 FastAPI 提供接口（端口 8000）。
- 前后端交互流程：浏览器访问 Nginx，凡是以 `/api` 开头的请求都由 Nginx 转发到 FastAPI 处理。
- 接口遵循 RESTful 规范：用 URL 定位资源，用 HTTP 动词（GET/POST/PUT/DELETE）描述操作。
- 四类核心功能接口：预设伴侣信息加载、新建会话、与 AI 交互、会话列表；与大模型交互通过 OpenAI 客户端调用 DeepSeek，并用系统提示词塑造伴侣人设、用会话文件保存历史消息实现“记忆”。

## 2. 项目概述

本项目《AI智能伴侣》是一个基于人工智能的情感陪伴应用：通过 AI 大模型技术，为你打造专属的虚拟伴侣体验。你可以为 AI 伴侣设置昵称和性格，她/他会以对应的人设与你进行自然、温馨的对话，无论是分享日常、倾诉心事，还是闲聊打发时间，都能给你温暖的回应。

![image.png](图片/day09/image%2022.png)

这是一个 Web 项目，在浏览器端输入访问地址即可访问。回顾一下 Web 项目的组成部分与访问流程：

![image.png](图片/day09/image%203.png)

- **前端程序**：负责将数据以好看的样式呈现出来，即前端网页（HTML、CSS、JS）。
- **服务端程序**：负责业务逻辑的处理，即后端程序（基于 Python 的 Web 框架 FastAPI 开发）。
- **数据库**：负责数据的存储和管理（本项目暂时将数据存储在文件中，操作文件中的数据）。

前端程序可直接基于 Vibe Coding 开发；你需要重点关注的是服务端程序——如何基于 FastAPI 开发服务端接口，以及如何在服务端中与 AI 大模型交互。

## 3. 准备工作

![image.png](图片/day09/image%201.png)

由于这是一个涉及前端程序和服务端程序的 Web 项目，准备工作需要完成两步：前端环境准备、服务端环境准备。

![image.png](图片/day09/image%2024.png)

### 3.1 前端环境准备

准备前端程序的运行环境，需要将资料中提供的前端运行环境 `nginx-ai-partner.zip`，解压到一个**没有中文、不带空格的目录**下。

![image.png](图片/day09/image%2020.png)

![image.png](图片/day09/image%2012.png)

- **启动**：双击 `nginx.exe` 即可启动前端服务，启动后占用端口号为 88（端口号在 `conf/nginx.conf` 中配置）。
- **停止**：
  - 方式一：在 Nginx 解压目录下打开 cmd，执行命令 `nginx.exe -s stop`。

    ![image.png](图片/day09/image%2011.png)

  - 方式二：在任务管理器中找到对应的 nginx 进程，直接右键结束进程。

    ![image.png](图片/day09/image%2023.png)

> 该案例的前端 Nginx 服务不会开机自动启动，每次电脑关机重新打开后，都需要手动启动 Nginx。

前端服务启动完毕后，在浏览器地址栏直接访问 `http://localhost:88` 即可打开前端页面。

![image.png](图片/day09/image%2026.png)

由于此时服务端的 Python 程序尚未开发，你只能看到《AI智能伴侣》的页面，而页面中还没有展示具体数据。

### 3.2 服务端环境准备

**1. 创建一个新项目，命名为 `ai_partner`。**

![image.png](图片/day09/image%2017.png)

![image.png](图片/day09/image%205.png)

选择创建 FastAPI 项目后，IDE 会自动安装 `fastapi`、`uvicorn` 依赖库，并自动创建好 FastAPI 实例、准备好样例代码，如下：

![image.png](图片/day09/image%206.png)

**2. 将资料中的 `data` 目录拷贝到项目目录下。**

`data` 目录下存放的是基础数据。

![image.png](图片/day09/image%2021.png)

**3. 调整 FastAPI 实例的描述信息，并添加启动项目的代码。**

```python
from fastapi import FastAPI

app = FastAPI(title="AI智能伴侣", description="一款基于人工智能的情感陪伴应用", version="1.0.0")     # 创建FastAPI实例

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

启动项目后，在浏览器访问 `http://localhost:88` 即可访问到项目页面。

![image.png](图片/day09/image%2016.png)

此时你仅能访问到项目页面，具体功能尚未开发。接下来开始开发项目中的核心功能。

## 4. 交互流程

基本的准备工作完成之后，先梳理前端与服务端进行交互的流程（前端程序负责将数据以好看的样式呈现，服务端负责业务逻辑的处理）。

![image.png](图片/day09/image%204.png)

- 浏览器发起请求 `http://localhost:88` 访问前端服务；若端口号后未指定资源，默认访问 `index.html`，Nginx 将 `index.html` 响应给浏览器。
- 浏览器接收到 `index.html` 后解析、渲染，展示出项目页面效果。
- 前端程序在页面加载完毕后，自动发起请求获取伴侣预设信息，请求路径为 `http://localhost:88/api/presets`。
- 由于在 `conf/nginx.conf` 中做了如下配置，凡是以 `/api` 开头的请求都会自动转发给 `http://localhost:8000` 的服务器处理：

  ```python
  server {
          listen       88;
          server_name  localhost;

          location / {
              root   html;
              index  index.html;
          }

          location /api {
              proxy_pass http://localhost:8000;
          }
      }
  ```

- 服务端 Python 程序接收请求并处理，将结果响应给 Nginx，Nginx 再将数据响应给前端。
- 前端将数据渲染并展示在页面中。

前后端交互流程示意图如下：

![image.png](图片/day09/image%208.png)

示意图中浏览器发起了两次请求：

- `http://localhost:88/`：访问项目首页，未指定资源，默认访问 `index.html`。
- `http://localhost:88/api/presets`：前端页面加载完毕后自动发起，用于获取伴侣预设信息列表。

访问前端页面的路径为 `http://localhost:88/`，访问服务端 API 接口的路径为 `http://localhost:8000/`。要访问完整项目，应访问前端 `http://localhost:88/`，再由前端访问服务器端。

## 5. 开发规范

![image.png](图片/day09/image.png)

前端与服务端交互时，所有接口都遵循 RESTful 接口开发规范。

**RESTful** 指遵循 REST 架构风格的 API 接口服务。REST（**R**epresentational **S**tate **T**ransfer，表述性状态转换）是一种软件架构风格。

**传统 URL 风格如下：**

- `http://localhost:8080/user/getById?id=1` GET：查询 id 为 1 的用户
- `http://localhost:8080/user/saveUser` POST：新增用户
- `http://localhost:8080/user/updateUser` POST：修改用户
- `http://localhost:8080/user/deleteUser?id=1` GET：删除 id 为 1 的用户

传统 URL 定义较复杂，且将资源的访问行为对外暴露；不同开发人员的命名习惯各异（例如按 id 查询，可能命名为 `getById`、`selectById`、`queryById`、`loadById` 等），缺乏统一标准，项目难以维护。

**基于 REST 风格的 URL 如下：**

- `http://localhost:8080/users/1` GET：查询 id 为 1 的用户
- `http://localhost:8080/users` POST：新增用户
- `http://localhost:8080/users` PUT：修改用户
- `http://localhost:8080/users/1` DELETE：删除 id 为 1 的用户

总结为一句话：**通过 URL 定位要操作的资源，通过 HTTP 动词（请求方式）来描述具体的操作。**

在 REST 风格的 URL 中，通过四种请求方式来操作数据的增删改查：

- `GET`：查询
- `POST`：新增
- `PUT`：修改
- `DELETE`：删除

基于 REST 风格定义 URL，会更加简洁、规范、优雅。

**注意事项：**

- REST 是风格，是约定方式，约定不是规定，可以打破。
- 描述模块功能通常使用复数（加 s 的格式）来表示该类资源，而非单个资源。如：users、emps、books 等。

## 6. 功能开发

### 6.1 预设伴侣信息加载

#### 6.1.1 分析

![image.png](图片/day09/image%207.png)

- **需求**：进入项目后，请求服务端加载伴侣预设信息，并展示在前端页面上。
- **接口信息如下：**
  - **接口地址**：`/api/presets`
  - **请求方式**：`GET`
  - **接口描述**：获取所有 AI 伴侣预设数据，前端用于渲染预设选择下拉框
  - **请求参数**：无
  - **响应参数**：
  - **响应示例**：

    ```json
    {
      "code": 200,
      "message": "获取预设列表成功",
      "data": [
        {
          "id": 1,
          "name": "东北甜妹",
          "nick_name": "小甜甜",
          "nature": "活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心",
          "sort_order": 1
        },
        {
          "id": 2,
          "name": "温柔御姐",
          "nick_name": "诗涵",
          "nature": "温柔体贴的南方姑娘，知性优雅，说话轻声细语，善解人意，很会照顾人",
          "sort_order": 2
        }
      ]
    }
    ```

- 预设伴侣信息的数据来源于文件 `companion_presets.json`。

#### 6.1.2 代码实现

项目中所有功能接口响应给前端的数据格式都是统一的，如下：

```json
{
    "code": 200,
    "message": "获取预设列表成功",
    "data": ...
}
```

为便于复用和管理，定义一个统一响应的数据模型 `ApiResponse`：

```python
# 数据模型
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Any = None
```

加载预设伴侣信息接口的完整代码如下：

```python
import json
import os.path
from typing import Any
from fastapi import FastAPI
from pydantic import BaseModel
from starlette.responses import FileResponse

# 创建FastAPI实例
app = FastAPI(title="AI智能伴侣", description="一款基于人工智能的情感陪伴应用", version="1.0.0")

# 常量
PRESETS_FILE_PATH = "data/companion_presets.json"


# 数据模型
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Any = None



@app.get("/api/presets", summary="获取预设伴侣信息列表", response_model=ApiResponse)
async def presets() -> ApiResponse:
    print("获取预设列表")
    if not os.path.exists(PRESETS_FILE_PATH):
        return ApiResponse(code=500, message="预设文件不存在")
    else:
        with open(PRESETS_FILE_PATH, "r", encoding="utf-8") as f:
            presets_list = json.load(f)
        # 排序
        presets_list.sort(key=lambda x: x["sort_order"])
        return ApiResponse(code=200, message="获取预设伴侣信息成功", data=presets_list)


# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

代码编写完毕后，启动服务并测试。先打开 Swagger 接口文档 `http://localhost:8000/docs` 进行测试：

![image.png](图片/day09/image%2015.png)

通过接口测试可以看到数据已能正常查询出来，说明接口开发没有问题。接下来打开前端页面进行联调测试：

![image.png](图片/day09/image%202.png)

最终，预设模板可以正常加载并展示出来。

### 6.2 新建会话

#### 6.2.1 分析

![image.png](图片/day09/image%209.png)

访问项目后，如果当前页面中没有会话，前端会自动发起请求创建一个新的会话。创建会话时，前端将伴侣的基本信息（包括昵称、性格）传递给服务端，服务端需要将这个会话信息保存起来。

**接口信息如下：**

- **接口地址**：`/api/sessions`
- **请求方式**：`POST`
- **接口描述**：创建一个新的聊天会话，自动生成会话 ID
- **请求参数**：
- **请求示例**：

  ```python
  {
      "nick_name": "小甜甜",
      "nature": "活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心"
  }
  ```

- **响应参数**：
- **响应示例**：

  ```python
  {
      "code": 200,
      "message": "创建会话成功",
      "data": "2026-05-29_15-30-00"
  }
  ```

为了在后续访问中能看到之前与 AI 大模型交互的会话数据，需要将与 AI 大模型交互的会话数据保存起来。目前可保存在文件中，一个会话对应一个文件（如 `2026-05-29_15-30-00.json`），所有会话都保存到 `sessions` 目录中。

#### 6.2.2 代码实现

代码实现如下：

```python
import json
import os.path
from datetime import datetime
from typing import Any
from fastapi import FastAPI
from pydantic import BaseModel
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles

# 创建FastAPI实例
app = FastAPI(title="AI智能伴侣", description="一款基于人工智能的情感陪伴应用", version="1.0.0")

# 会话数据目录
SESSIONS_DIR = "sessions"
if not os.path.exists(SESSIONS_DIR):
    os.mkdir(SESSIONS_DIR)

# 常量
PRESETS_FILE_PATH = "data/companion_presets.json"

# ==================== 工具函数 ====================
def generate_session_name():
    """生成会话标识"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def get_session_path(session_name: str) -> str:
    """获取会话文件路径"""
    return f"{SESSIONS_DIR}/{session_name}.json"


# 数据模型
# 统一响应模型
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Any | None = None

# 新建回话请求模型
class CreateSessionRequest(BaseModel):
    nick_name: str
    nature: str



@app.get("/api/presets", summary="获取预设伴侣信息列表", response_model=ApiResponse)
async def presets() -> ApiResponse:
    print("获取预设列表")
    if not os.path.exists(PRESETS_FILE_PATH):
        return ApiResponse(code=500, message="预设文件不存在")
    else:
        with open(PRESETS_FILE_PATH, "r", encoding="utf-8") as f:
            presets_list = json.load(f)
        # 排序
        presets_list.sort(key=lambda x: x["sort_order"])
        return ApiResponse(code=200, message="获取预设伴侣信息成功", data=presets_list)


@app.post("/api/sessions", summary="创建新会话", response_model=ApiResponse)
def create_session(request: CreateSessionRequest) -> ApiResponse:
    """创建新会话"""
    print(f"创建会话: {request}")
    session_name = generate_session_name()
    session_data = {
        "nick_name": request.nick_name,
        "nature": request.nature,
        "session_name": session_name,
        "messages": []
    }
    with open(get_session_path(session_name), "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

    return ApiResponse(code=200, message="创建会话成功", data=session_name )



# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

新建会话时，前端传递给服务端的参数包含 `nick_name` 与 `nature` 两项，以 JSON 格式在请求体中传递。服务端通过一个实体对象接收即可，只需保证 JSON 中的 key 与实体对象的属性名一致。

代码编写完毕后，启动服务并测试。先打开 Swagger 接口文档 `http://localhost:8000/docs` 进行测试：

![image.png](图片/day09/image%2010.png)

通过接口测试确认数据已能正常返回。接下来打开前端页面进行联调测试：

![image.png](图片/day09/image%2013.png)

最终，进入项目后会自动创建一个新会话，并在页面中展示出会话名称。在服务端也可以看到，项目的 `sessions` 目录下多了一个 JSON 文件，即当前会话信息的存储文件：

![image.png](图片/day09/image%2019.png)

### 6.3 与 AI 交互

#### 6.3.1 分析

![image.png](图片/day09/image%2025.png)

创建完会话之后，即可与 AI 大模型交互。如果默认选中的伴侣信息不能满足需求，可在伴侣信息栏进行调整，然后在下方输入框中输入要提问的问题。

为了在后续操作中还能查看到历史会话数据，每次对话后都需要将会话信息保存进会话文件 `xxxx.json` 中。

为了让大模型具备会话记忆能力，每次与 AI 大模型交互时传递的消息都需要包含之前交互的会话数据（即会话消息“滚雪球”）。

因此，与 AI 大模型交互时的思路如下：

**接口文档如下：**

- **接口地址**：`/api/chat`
- **请求方式**：`POST`
- **接口描述**：与 AI 伴侣进行对话，服务端会自动加载该会话的历史消息，并调用 DeepSeek 大模型生成回复。每次对话会自动保存到会话文件中。
- **请求参数**：
- **请求示例**：

  ```json
  {
    "session_name": "2026-05-25_10-47-15",
    "message": "今天心情不太好",
    "nick_name": "小甜甜",
    "nature": "活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心"
  }
  ```

- **响应参数**：
- **响应示例**：

  ```python
  {
      "code": 200,
      "message": "请求成功",
      "data": "咋滴啦大兄弟？有啥不开心的跟姐说说，别憋着！🌸"
  }
  ```

#### 6.3.2 代码实现

与 AI 交互的代码实现思路与上述分析一致，具体代码如下：

```python
import json
import os.path
from datetime import datetime
from typing import Any
from fastapi import FastAPI
from pydantic import BaseModel
from starlette.responses import FileResponse
from openai import OpenAI


# 创建FastAPI实例
app = FastAPI(title="AI智能伴侣", description="一款基于人工智能的情感陪伴应用", version="1.0.0")
# 会话数据目录
SESSIONS_DIR = "sessions"
# 常量
PRESETS_FILE_PATH = "data/companion_presets.json"

# 系统提示词模板
SYSTEM_PROMPT_TEMPLATE = """你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。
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

# 初始化OpenAI客户端
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")


if not os.path.exists(SESSIONS_DIR):
    os.mkdir(SESSIONS_DIR)

# ==================== 工具函数 ====================
def generate_session_name():
    """生成会话标识"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def get_session_path(session_name: str) -> str:
    """获取会话文件路径"""
    return f"{SESSIONS_DIR}/{session_name}.json"

# 数据模型
# 统一响应模型
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Any | None = None

# 新建回话请求模型
class CreateSessionRequest(BaseModel):
    nick_name: str
    nature: str

class ChatRequest(BaseModel):
    session_name: str     #  会话标识
    message: str        #  用户消息
    nick_name: str      #  伴侣昵称
    nature: str         #  伴侣性格



@app.get("/api/presets", summary="获取预设伴侣信息列表", response_model=ApiResponse)
async def presets() -> ApiResponse:
    print("获取预设列表")
    if not os.path.exists(PRESETS_FILE_PATH):
        return ApiResponse(code=500, message="预设文件不存在")
    else:
        with open(PRESETS_FILE_PATH, "r", encoding="utf-8") as f:
            presets_list = json.load(f)
        # 排序
        presets_list.sort(key=lambda x: x["sort_order"])
        return ApiResponse(code=200, message="获取预设伴侣信息成功", data=presets_list)


@app.post("/api/sessions", summary="创建新会话", response_model=ApiResponse)
def create_session(request: CreateSessionRequest) -> ApiResponse:
    """创建新会话"""
    print(f"创建会话: {request}")
    session_name = generate_session_name()
    session_data = {
        "nick_name": request.nick_name,
        "nature": request.nature,
        "session_name": session_name,
        "messages": []
    }
    with open(get_session_path(session_name), "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

    return ApiResponse(code=200, message="创建会话成功", data=session_name)


@app.post("/api/chat", summary="与AI交互", response_model=ApiResponse)
def chat(request: ChatRequest) -> ApiResponse:
    """与AI对话"""
    print(f"与AI交互: {request.session_name} : {request.message}")

    # 1. 加载json文件中的会话数据
    session_path = get_session_path(request.session_name)
    with open(session_path, "r", encoding="utf-8") as f:
        session_data = json.load(f)

    # 2. 构建系统提示词
    system_prompt = SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)

    # 3. 构建消息列表
    messages = [{"role": "system", "content": system_prompt}]
    for msg in session_data["messages"]:
        messages.append(msg)
    messages.append({"role": "user", "content": request.message})

    print(f"----> 请求的会话信息: {messages}")

    # 4. 调用DeepSeek API
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        stream=False
    )

    # 5. 获取响应的数据
    ai_response = response.choices[0].message.content
    print(f"<---- AI大模型响应的数据: {ai_response}")

    # 6. 更新消息列表中的消息
    messages.pop(0)
    messages.append({"role": "assistant", "content": ai_response})
    session_data["messages"] = messages

    session_data["nature"] = request.nature
    session_data["nick_name"] = request.nick_name

    print(f"更新后的会话信息: {session_data}")

    # 7. 保存会话信息到json文件中
    with open(session_path, "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

    # 8. 返回数据
    return ApiResponse(code=200, message="请求成功", data=ai_response)



# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

代码编写完毕后，启动服务并测试。直接打开浏览器访问《AI智能伴侣》项目，即可与 AI 进行交互：

![image.png](图片/day09/image%2018.png)

### 6.4 会话列表

#### 6.4.1 分析

进入项目后，左侧需要展示会话历史列表，根据会话标识倒序排序展示在页面上。

![image.png](图片/day09/image%2027.png)

加载会话历史列表，实际上就是读取会话文件的文件名，再按会话名称倒序排序。

**具体的接口信息如下：**

- **接口地址**：`/api/sessions`
- **请求方式**：`GET`
- **接口描述**：获取所有会话列表，按时间降序排列（最新的会话排在最前）
- **请求参数**：无
- **请求示例**：`/api/sessions`
- **响应参数**：
- **响应示例**：

  ```json
  {
    "code": 200,
    "message": "获取会话列表成功",
    "data": ["2026-05-25_10-47-15", "2026-04-27_14-45-33", "2026-04-27_14-22-06"]
  }
  ```

#### 6.4.2 代码实现

该功能的具体代码实现如下：

```python
import json
import os.path
from datetime import datetime
from typing import Any
from fastapi import FastAPI
from pydantic import BaseModel
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles
from openai import OpenAI


# 创建FastAPI实例
app = FastAPI(title="AI智能伴侣", description="一款基于人工智能的情感陪伴应用", version="1.0.0")

# 会话数据目录
SESSIONS_DIR = "sessions"
# 常量
PRESETS_FILE_PATH = "data/companion_presets.json"
# 系统提示词模板
SYSTEM_PROMPT_TEMPLATE = """你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。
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

# 初始化OpenAI客户端
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")


if not os.path.exists(SESSIONS_DIR):
    os.mkdir(SESSIONS_DIR)

# ==================== 工具函数 ====================
def generate_session_name():
    """生成会话标识"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def get_session_path(session_name: str) -> str:
    """获取会话文件路径"""
    return f"{SESSIONS_DIR}/{session_name}.json"

# 数据模型
# 统一响应模型
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Any | None = None

# 新建回话请求模型
class CreateSessionRequest(BaseModel):
    nick_name: str
    nature: str

class ChatRequest(BaseModel):
    session_name: str     #  会话标识
    message: str        #  用户消息
    nick_name: str      #  伴侣昵称
    nature: str         #  伴侣性格

@app.get("/api/presets", summary="获取预设伴侣信息列表", response_model=ApiResponse)
async def presets() -> ApiResponse:
    print("获取预设列表")
    if not os.path.exists(PRESETS_FILE_PATH):
        return ApiResponse(code=500, message="预设文件不存在")
    else:
        with open(PRESETS_FILE_PATH, "r", encoding="utf-8") as f:
            presets_list = json.load(f)
        # 排序
        presets_list.sort(key=lambda x: x["sort_order"])
        return ApiResponse(code=200, message="获取预设伴侣信息成功", data=presets_list)


@app.post("/api/sessions", summary="创建新会话", response_model=ApiResponse)
def create_session(request: CreateSessionRequest) -> ApiResponse:
    """创建新会话"""
    print(f"创建会话: {request}")
    session_name = generate_session_name()
    session_data = {
        "nick_name": request.nick_name,
        "nature": request.nature,
        "session_name": session_name,
        "messages": []
    }
    with open(get_session_path(session_name), "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

    return ApiResponse(code=200, message="创建会话成功", data=session_name)


@app.post("/api/chat", summary="与AI交互", response_model=ApiResponse)
def chat(request: ChatRequest) -> ApiResponse:
    """与AI对话（非流式）"""
    print(f"与AI交互: {request.session_name} : {request.message}")

    # 1. 加载json文件中的会话数据
    session_path = get_session_path(request.session_name)
    with open(session_path, "r", encoding="utf-8") as f:
        session_data = json.load(f)

    # 2. 构建系统提示词
    system_prompt = SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)

    # 3. 构建消息列表
    messages = [{"role": "system", "content": system_prompt}]
    for msg in session_data["messages"]:
        messages.append(msg)
    messages.append({"role": "user", "content": request.message})

    print(f"----> 请求的会话信息: {messages}")

    # 4. 调用DeepSeek API
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        stream=False
    )

    # 5. 获取响应的数据
    ai_response = response.choices[0].message.content
    print(f"<---- AI大模型响应的数据: {ai_response}")

    # 6. 更新消息列表中的消息
    messages.pop(0)
    messages.append({"role": "assistant", "content": ai_response})
    session_data["messages"] = messages

    session_data["nature"] = request.nature
    session_data["nick_name"] = request.nick_name

    print(f"更新后的会话信息: {session_data}")

    # 7. 保存会话信息到json文件中
    with open(session_path, "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

    # 8. 返回数据
    return ApiResponse(code=200, message="请求成功", data=ai_response)


@app.get("/api/sessions", summary="获取会话列表", response_model=ApiResponse)
def list_sessions() -> ApiResponse:
    """获取所有会话列表（按时间降序）"""
    print("获取会话列表")
    session_list = []
    if os.path.exists(SESSIONS_DIR):
        for filename in os.listdir(SESSIONS_DIR):
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return ApiResponse(code=200, message="获取会话列表成功", data=session_list)



# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

代码编写完毕后，启动服务并测试。打开浏览器访问《AI智能伴侣》项目，在左侧侧边栏即可看到历史会话列表：

![image.png](图片/day09/image%2014.png)
