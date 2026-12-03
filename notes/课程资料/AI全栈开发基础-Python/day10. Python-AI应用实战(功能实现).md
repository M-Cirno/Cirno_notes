---
title: "day10. Python-AI应用实战(功能实现)"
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

# day10. Python-AI应用实战(功能实现)

## 1. 本节要点

- 完善「AI 智能伴侣」项目功能：加载指定会话、删除会话、与 AI 交互的接口实现。
- 使用 Python 标准库 `logging` 模块替代 `print()` 记录日志，掌握日志级别、格式配置与关闭方式。
- 通过 FastAPI 全局异常处理器统一异常响应，避免异常直接抛给前端。
- 认识文件存储数据的不足（并发冲突、查询低效、维护困难等），理解引入数据库的必要性。
- 掌握数据库核心概念：DB（数据库）、DBMS（数据库管理系统）、SQL（结构化查询语言）及关系型数据库。
- 学习 MySQL 的安装、数据模型，以及 SQL 中 DDL 语句对数据库与表的操作（含约束、数据类型）。

## 2. 功能开发

### 2.1 加载指定会话

#### 2.1.1 分析

加载指定会话指在前端点击左侧会话名称后，右侧的消息展示区与伴侣信息展示区渲染该会话的数据。实现方式：根据会话名称找到对应的 `.json` 会话文件，读取其中数据并返回给前端。

![image.png](图片/day10/image%2037.png)

**接口文档如下：**

- **接口地址**: `/api/sessions/{session_name}`
- **请求方式**: `GET`
- **接口描述**: 获取指定会话的详细信息，包括聊天记录、伴侣设置等
- **请求参数**:
- **请求示例**: `/api/sessions/2026-05-25_10-47-15`
- **响应参数**:

**响应示例**:

```JSON
{
    "code": 200,
    "message": "获取会话信息成功",
    "data": {
        "nick_name": "小甜甜",
        "nature": "活泼开朗的东北姑娘，说话直爽，爱唠嗑，带点大碴子味儿，特别热情暖心",
        "session_name": "2026-05-25_10-47-15",
        "messages": [
            {
                "role": "user",
                "content": "你好呀"
            },
            {
                "role": "assistant",
                "content": "嗨~你来啦！今天想聊点啥呀？🌸"
            }
        ]
    }
}
```

#### 2.1.2 代码实现

根据接口文档，编写服务端接口。具体代码如下：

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
    session_name: str     #  会话名称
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

@app.get("/api/sessions/{session_name}", summary="获取指定会话信息", response_model=ApiResponse)
def get_session_message(session_name: str) -> ApiResponse:
    """获取指定会话信息"""
    print(f"获取会话信息: {session_name}")
    session_path = get_session_path(session_name)
    if not os.path.exists(session_path):
        return ApiResponse(code=404, message="会话不存在")
    else:
        with open(session_path, "r", encoding="utf-8") as f:
            session_data = json.load(f)
        return ApiResponse(code=200, message="获取会话信息成功", data=session_data)

# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

注意，前后端交互时，会话名称参数是通过路径传递的（称为路径参数）。前端请求时，URL 路径可以是 `/api/sessions/2026-06-05_12-02-06`，也可以是 `/api/sessions/2026-06-05_15-02-06`，会话名称不同、请求路径也不同。因此在服务端接收这类路径参数时，路径中需要通过占位符来通配所有数据，具体写法为：`/api/sessions/{session_name}`。

代码编写完毕后，启动服务即可测试。打开浏览器访问「AI 智能伴侣」项目，在左侧侧边栏点击对应会话名称，右侧即可看到对应的会话信息。

![image.png](图片/day10/image%2032.png)

### 2.2 删除会话

#### 2.2.1 分析

在历史会话列表右侧，每个会话名称后面都有一个 `x`，点击之后即可删除当前会话的历史数据。

![image.png](图片/day10/image%2030.png)

**接口信息如下：**

- **接口地址**: `/api/sessions/{session_name}`
- **请求方式**: `DELETE`
- **接口描述**: 删除指定的会话及其所有聊天记录
- **请求参数**:
- **请求示例**: `DELETE /api/sessions/2026-05-25_10-47-15`
- **响应参数**:
- **响应示例**:

  ```Python
  {
      "code": 200,
      "message": "删除会话成功",
      "data": null
  }
  ```

#### 2.2.2 代码实现

具体代码实现如下:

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
app = FastAPI(title="AI智能伴侣", version="1.0.0")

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

@app.get("/api/sessions/{session_name}", summary="获取指定会话信息", response_model=ApiResponse)
def get_session_message(session_name: str) -> ApiResponse:
    """获取指定会话信息"""
    print(f"获取会话信息: {session_name}")
    session_path = get_session_path(session_name)
    if not os.path.exists(session_path):
        return ApiResponse(code=404, message="会话不存在")
    else:
        with open(session_path, "r", encoding="utf-8") as f:
            session_data = json.load(f)
        return ApiResponse(code=200, message="获取会话信息成功", data=session_data)

@app.delete("/api/sessions/{session_name}", summary="删除指定会话", response_model=ApiResponse)
def delete_session(session_name: str) -> ApiResponse:
    """删除指定会话"""
    print(f"删除会话: {session_name}")
    session_path = get_session_path(session_name)
    if not os.path.exists(session_path):
        return ApiResponse(code=404, message="会话不存在")
    else:
        os.remove(session_path)
        return ApiResponse(code=200, message="删除会话成功")


# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

代码编写完毕后，启动服务即可测试。打开浏览器访问「AI 智能伴侣」项目，在左侧侧边栏点击对应会话名称后的删除按钮，即可删除指定会话数据。

![image.png](图片/day10/image%2039.png)

删除之后，页面左侧的会话列表中就不会再显示该会话数据了。

![image.png](图片/day10/image%2010.png)

### 2.3 日志记录

#### 2.3.1 介绍

「AI 智能伴侣」项目的基本功能已经实现。实现这些接口时，为了便于测试与追踪，代码中通过 `print()` 语句输出了大量日志，这些日志会直接打印到控制台。

![image.png](图片/day10/image%2011.png)

从功能层面看，这样实现并无问题，日志也能起到追踪程序运行过程的作用。但需要思考两个问题：

- 想关闭这些日志该怎么办？
- 日志在什么时间、由哪个文件的哪一行输出？

如果使用 `print()` 输出，是无法做到的，除非把代码注释掉或删除。要解决这两个问题，需要借助专业的日志记录工具——Python 标准库提供的 `logging` 模块。

**具体操作步骤分为三步：**

1. 导入 `logging` 模块
2. 配置 `logging` 的基础配置（日志级别、日志格式）
3. 记录日志

```python
from fastapi import FastAPI
import logging

logging.basicConfig(
     level=logging.INFO,
     format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
)

# 创建FastAPI实例
app = FastAPI()

# 定义路径操作函数
@app.get("/")
def root():
    logging.info("访问首页~")
    return FileResponse("static/index.html")
```

**日志级别：**

- 日志级别是日志信息贴上的「重要性标签」，常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）。
- 记录常规日志使用 INFO 级别即可；记录错误或异常日志使用 ERROR 级别。

#### 2.3.2 记录项目日志

将之前 `print()` 输出的日志改为基于 `logging` 模块记录。改造后的代码如下：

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
import logging

# 创建FastAPI实例
app = FastAPI(title="AI智能伴侣", version="1.0.0")
# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")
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
# 配置日志
logging.basicConfig(
    level=logging.INFO, # 只会输出当前日志级别及以上日志级别的日志
    format="%(asctime)s - %(levelname)s - [%(filename)s : %(lineno)d] - %(message)s"
)


if not os.path.exists(SESSIONS_DIR):
    os.mkdir(SESSIONS_DIR)

# ==================== 工具函数 ====================
def generate_session_name():
    """生成会话标识"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def get_session_path(session_name: str) -> str:
    """获取会话文件路径"""
    return os.path.join(SESSIONS_DIR, f"{session_name}.json")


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

@app.get("/")
async def root():
    # print("访问项目首页")
    logging.info("访问项目首页")
    return FileResponse("static/index.html")

@app.get("/api/presets", summary="获取预设伴侣信息列表", response_model=ApiResponse)
async def presets() -> ApiResponse:
    #print("获取预设列表")
    logging.info("获取预设列表")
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
    #print(f"创建会话: {request}")
    logging.info(f"创建会话: {request}")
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
    #print(f"与AI交互: {request.session_name} : {request.message}")
    logging.info(f"与AI交互: {request.session_name}:{request.message}")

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

    # print(f"----> 请求的会话信息: {messages}")
    logging.info(f"----> 请求的会话信息: {messages}")

    # 4. 调用DeepSeek API
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        stream=False
    )

    # 5. 获取响应的数据
    ai_response = response.choices[0].message.content
    # print(f"<---- AI大模型响应的数据: {ai_response}")
    logging.info(f"<---- AI大模型响应的数据: {ai_response}")

    # 6. 更新消息列表中的消息
    messages.pop(0)
    messages.append({"role": "assistant", "content": ai_response})
    session_data["messages"] = messages

    session_data["nature"] = request.nature
    session_data["nick_name"] = request.nick_name

    # print(f"更新后的会话信息: {session_data}")
    logging.info(f"更新后的会话信息: {session_data}")

    # 7. 保存会话信息到json文件中
    with open(session_path, "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

    # 8. 返回数据
    return ApiResponse(code=200, message="请求成功", data=ai_response)


@app.get("/api/sessions", summary="获取会话列表", response_model=ApiResponse)
def list_sessions() -> ApiResponse:
    """获取所有会话列表（按时间降序）"""
    # print("获取会话列表")
    logging.info("获取会话列表")
    session_list = []
    if os.path.exists(SESSIONS_DIR):
        for filename in os.listdir(SESSIONS_DIR):
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return ApiResponse(code=200, message="获取会话列表成功", data=session_list)

@app.get("/api/sessions/{session_name}", summary="获取指定会话信息", response_model=ApiResponse)
def get_session_message(session_name: str) -> ApiResponse:
    """获取指定会话信息"""
    # print(f"获取会话信息: {session_name}")
    logging.info(f"获取会话信息: {session_name}")
    session_path = get_session_path(session_name)
    if not os.path.exists(session_path):
        return ApiResponse(code=404, message="会话不存在")
    else:
        with open(session_path, "r", encoding="utf-8") as f:
            session_data = json.load(f)
        return ApiResponse(code=200, message="获取会话信息成功", data=session_data)

@app.delete("/api/sessions/{session_name}", summary="删除指定会话", response_model=ApiResponse)
def delete_session(session_name: str) -> ApiResponse:
    """删除指定会话"""
    #print(f"删除会话: {session_name}")
    logging.info(f"删除会话: {session_name}")
    session_path = get_session_path(session_name)
    if not os.path.exists(session_path):
        return ApiResponse(code=404, message="会话不存在")
    else:
        os.remove(session_path)
        return ApiResponse(code=200, message="删除会话成功")


# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

重启之后，控制台中输出的日志会按照指定格式显示，既包括日志输出的时间，也包括日志级别、输出文件、行号等信息。

![image.png](图片/day10/image%2014.png)

如果不想输出这些日志，无需删除或注释代码，只需在日志配置项中调整输出日志的级别。将日志级别调到最高（FATAL），常规日志就不会再输出。

```python
# 配置日志
logging.basicConfig(
    level=logging.FATAL,
    format="%(asctime)s - %(levelname)s - [%(filename)s : %(lineno)d] - %(message)s"
)
```

测试后查看服务端控制台，日志就没有了，只留下服务器端默认开启的访问日志。

![image.png](图片/day10/image%2027.png)

如果连访问日志也不需要，可以在启动 uvicorn 服务器时关闭访问日志。

```python
# 启动服务
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, access_log= False) # access_log = False, 关闭访问日志
```

### 2.4 异常处理

#### 2.4.1 自定义异常处理器

项目中的功能接口在开发时并未考虑异常处理。一旦程序运行出现异常，会发生以下现象：

1. 服务端报错

![image.png](图片/day10/image%208.png)

2. 响应给前端的不再是标准的统一响应结果，而是提示错误信息 `Internal Server Error`

![image.png](图片/day10/image%2031.png)

原因：项目中未对异常进行处理，异常被直接抛出，没有按预期的方式处理。

常见的异常处理方案有两种：

- 第一种：在所有功能接口中增加 `try... except ...` 捕获异常并处理。【不推荐、繁琐】
- 第二种：借助 FastAPI 的全局异常处理器统一处理异常。【推荐、一劳永逸】

![image.png](图片/day10/image%2042.png)

有了全局异常处理器之后，项目中抛出的异常会被对应的处理器捕获并处理，再向前端响应数据。

定义 FastAPI 全局异常处理器的代码如下：

```python
# 统一处理异常信息
@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(content={"code": 500, "message": "服务器内部错误"})
```

全局异常处理器声明好之后，启动项目再次测试。

![image.png](图片/day10/image%2017.png)

此时可以看到，一旦服务端运行出错，最终响应给前端的也是标准的统一响应结果。

#### 2.4.2 Request 对象说明

`request` 参数是 FastAPI 框架中 `Request` 类的实例对象，代表客户端发来的 HTTP 请求。所有与请求相关的信息都可以从该对象中获取，例如：

- `request.url`：获取完整的请求 URL 地址。
- `request.method`：HTTP 方法（如 `GET`、`POST`）。
- `request.headers`：请求头信息（如 `User-Agent`、`Authorization` 令牌）。
- `request.client`：客户端 IP 地址和端口（`host` 和 `port`）。
- `request.cookie`：获取 Cookie 信息。

在定义的路径操作函数中，都可以加上 `request` 参数。FastAPI 接收到请求后会自动创建本次请求的 `request` 对象并传入，从而可以基于该对象获取请求相关数据。例如：

```python
#3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
@router.get("/presets",summary="伴侣预设信息预览")
async def load_presets(request: Request, session: AsyncSession = Depends(get_session))->ApiResponse:

    logging.info(f"请求信息: {request.method}, 请求路径: {request.url}")

    #执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)
```

#### 2.4.3 当前案例问题分析

前面已完成「AI 智能伴侣」项目核心功能的开发及优化，但目前项目中的数据全部存储在文件中，包括伴侣性格的模板数据：

![image.png](图片/day10/image%206.png)

以及和 AI 大模型交互的消息：

![image.png](图片/day10/image%2023.png)

项目开发中将数据全部存储在文件中并不建议，存在以下问题：

- **并发冲突：**一个项目可能被多人同时访问，如果多个人同时操作同一份文件，可能引发并发冲突问题。
- **查询统计性能低下：**对文件中的数据进行统计、查询、分析，需要读取所有文件内容再逐步分析，效率非常低。
- **数据维护困难：**对数据进行增删改操作比较繁琐，数据难以维护。
- **数据不安全：**基于文件存储数据，文件的读写权限控制比较麻烦。
- **扩展受限：**要存储大量数据，单台服务器的存储容量有限，扩容直接基于文件存储的方案比较繁琐。

要解决这些问题，需要引入专业的数据库来存储和管理数据，这正是接下来要学习的数据库技术。

**数据库（DataBase，简称 DB）**：存储和管理数据的仓库。日常访问的电商网站、企业内部的 OA/ERP/CRM 系统、刷的头条抖音类 App，所看到的数据其实都存储在数据库中，最终只是通过浏览器或 App 展示出来。

![image.png](图片/day10/image%2043.png)

数据存储在数据库中，如何操作数据库及其中的数据？这涉及一个软件——数据库管理系统。

**数据库管理系统（DataBase Management System，简称 DBMS）**：操作和管理数据库的大型软件。只需操作这个软件，就可以通过它来操纵和管理数据库。

![image.png](图片/day10/image%204.png)

DBMS 如何知道要操作哪个数据库、哪条数据，是修改还是查询？需要给 DBMS 发送一条指令，告诉它要执行什么操作、操作哪条数据。这个指令就是 SQL 语句。

**SQL（Structured Query Language，简称 SQL）**：结构化查询语言，是操作关系型数据库的编程语言，定义了一套操作关系型数据库的统一标准。

![image.png](图片/day10/image%2024.png)

学习数据库开发，最重要的是学习 SQL 语句。关系型数据库后续会详细讲解，现阶段只需知道本课程学习的是关系型数据库即可。

**结论：**程序员向数据库管理系统（DBMS）发送 SQL 语句，再由 DBMS 操作数据库中的数据。

目前主流的数据库（截取排名前十）：

![image.png](图片/day10/image%201.png)

- Oracle：大型收费数据库，Oracle 公司产品，价格昂贵（通常不差钱的公司会选择）。
- MySQL：开源免费的中小型数据库。Sun 公司收购了 MySQL，Oracle 又收购了 Sun 公司。目前 Oracle 推出两个版本：社区版（开源免费）、商业版（收费）。
- SQL Server：Microsoft 公司推出的收费中型数据库，C#、.NET 等语言常用。
- PostgreSQL：开源免费的中小型数据库（占用率持续升高，很多大模型库都支持该数据库）。
- DB2：IBM 公司的大型收费数据库产品。
- SQLite：嵌入式微型数据库，Android 内置数据库采用的就是该数据库。
- MariaDB：开源免费的中小型数据库，是 MySQL 的另外一个分支、衍生产品，与 MySQL 有很好的兼容性。

无需学习所有数据库，只需要学习其中一个。本课程学习的是互联网公司开发使用最流行的 MySQL 数据库。

可能不会用到 MySQL 之外的数据库，但无需担心：这些数据库都属于关系型数据库，操作关系型数据库都通过 SQL 语句，而 SQL 是操作关系型数据库的统一标准。

**结论：**学会了 SQL 语句，就可以通过它操作 MySQL，也可以操作 Oracle 或 SQL Server。

本节先学习 MySQL 数据库的基础部分，后续课程再深入讲解。

## 3. MySQL 概述

### 3.1 安装

![image.png](图片/day10/image%2040.png)

官网：https://dev.mysql.com/

**MySQL 官方提供了两个版本：**

- 商业版本（MySQL Enterprise Edition）
  - 收费，可使用 30 天，官方提供对应的技术支持。
- 社区版本（MySQL Community Server）
  - 免费，但 MySQL 不提供任何技术支持。

本课程采用 MySQL 的社区版本（8.4.9）。

MySQL 安装包官网下载地址：https://dev.mysql.com/downloads/mysql/

![image.png](图片/day10/image%2026.png)

资料中已提供现成的安装包，无需自行下载。

![image.png](图片/day10/image%2012.png)

MySQL 具体的安装步骤，参考文档 [MySQL安装文档](https://heuqqdmbyk.feishu.cn/wiki/Wux5wNA8UierqZkzpcdcv3QFnne) 进行安装即可。

### 3.2 数据模型

介绍完 MySQL 的安装配置，再来了解 MySQL 中的数据模型，从而知道 MySQL 中到底如何存储和管理数据。

介绍 MySQL 的数据模型之前，需要先了解一个概念：关系型数据库。

#### 3.2.1 关系型数据库（RDBMS）

概念：建立在关系模型基础上，由多张相互连接的**二维表**组成的数据库。所谓二维表，指由行和列组成的表，如下图：

![image.png](图片/day10/image%2038.png)

二维表的优点：

- 使用表存储数据，格式统一，便于维护。
- 使用 SQL 语言操作，标准统一，使用方便，可用于复杂查询。

前面提到的 MySQL、Oracle、DB2、SQL Server 都属于关系型数据库，都基于二维表存储数据。

**结论：**基于二维表存储数据的数据库称为关系型数据库；不是基于二维表存储数据的数据库，就是非关系型数据库（如后面要学习的 Redis，就属于非关系型数据库）。

#### 3.2.2 数据模型

MySQL 是关系型数据库，基于二维表进行数据存储，具体结构如下：

![image.png](图片/day10/image.png)

- 通过 MySQL 客户端连接数据库管理系统 DBMS，再通过 DBMS 操作数据库。
- 使用 MySQL 客户端向 DBMS 发送一条 SQL 语句，由 DBMS 根据该指令去操作数据库中的表结构及数据。
- 一个数据库服务器中可以创建多个数据库，一个数据库中可以包含多张表，一张表中可以包含多行记录。

在 MySQL 数据库服务器中存储数据的步骤：

1. 创建数据库（可以创建多个，相互独立）
2. 在数据库下创建数据表（一个数据库下可以创建多张表）
3. 将数据存放在数据表中（一张表可以存储多行数据）

### 3.3 SQL 语句

SQL：结构化查询语言，一门操作关系型数据库的编程语言，定义了操作所有关系型数据库的统一标准。SQL 语句根据其功能分为四大类：DDL、DML、DQL、DCL。

![image.png](图片/day10/image%2034.png)

#### 3.3.1 DDL 语句

##### 数据库操作

进行数据库设计需要使用 SQL 分类中的 DDL 语句。

DDL（Data Definition Language，数据定义语言）用来定义数据库对象（数据库、表）。

DDL 中数据库的常见操作：查询、创建、使用、删除。

###### 查询数据库

- 查询所有数据库

```SQL
show databases;
```

命令行中执行效果如下：

![image.png](图片/day10/image%2025.png)

- 查询当前数据库

```SQL
select database();
```

命令行中执行效果如下：

![image.png](图片/day10/image%207.png)

要操作某个数据库，必须先切换到对应的数据库。通过指令 `select database()` 可查询当前所处的数据库。

###### 创建数据库

- 语法：

```SQL
create database [ if not exists ] 数据库名  [default charset utf8mb4];
```

创建数据库时可以不指定字符集，因为 MySQL 8 版本之后默认字符集就是 utf8mb4。

- 案例：创建一个 itcast 数据库。

```SQL
create database itcast;
```

命令行执行效果如下：

![image.png](图片/day10/image%2028.png)

注意：在同一个数据库服务器中，不能创建两个名称相同的数据库，否则会报错。

![image.png](图片/day10/image%2041.png)

可以使用 `if not exists` 来避免这个问题。

```SQL
-- 数据库不存在,则创建该数据库；如果存在则不创建
create database if not exists itcast;
```

命令行执行效果如下：

![image.png](图片/day10/image%2029.png)

###### 使用数据库

- 语法：

```SQL
use 数据库名 ;
```

要操作某个数据库下的表，需要通过该指令切换到对应的数据库，否则不能操作。

- 案例：切换到 itcast 数据库

```SQL
use itcast;
```

命令执行效果如下：

![image.png](图片/day10/image%2019.png)

###### 删除数据库

- 语法:

  ```SQL
  drop database [ if exists ] 数据库名 ;
  ```

  - 如果删除一个不存在的数据库，将会报错。
  - 可以加上参数 `if exists`，如果数据库存在再执行删除，否则不执行删除。

- 案例：删除 itcast 数据库

  ```SQL
  drop database if exists itcast; -- itcast数据库存在时删除
  ```

命令执行效果如下：

![image.png](图片/day10/image%2020.png)

**说明：上述语法中的 database，也可以替换成 schema**

- 如：`create schema db01;`
- 如：`show schemas;`

##### 图形化工具

###### 介绍

前面讲解的 DDL 中关于数据库操作的 SQL 语句，都是在命令行中完成的。在命令行中编写 SQL 存在以下 3 点不便：

1. 没有任何代码提示（全靠记忆，容易敲错字母造成执行报错）。
2. 操作繁琐，影响开发效率（所有功能操作都通过 SQL 语句完成）。
3. 编写过的 SQL 代码无法保存。

在项目开发中，通常为了提高开发效率，会借助现成的图形化管理工具来操作数据库。

目前 MySQL 主流的图形化界面工具有以下几种：

![image.png](图片/day10/image%2018.png)

DataGrip 是 JetBrains 旗下的一款数据库管理工具，是管理和开发 MySQL、Oracle、PostgreSQL 的理想解决方案。

官网：`https://www.jetbrains.com/zh-cn/datagrip/`

课程中直接使用 PyCharm 连接 MySQL 数据库，作为图形化界面工具即可。

###### 连接数据库

**1. 创建连接**

添加数据源，选择数据库类型为 MySQL。

![image.png](图片/day10/image%209.png)

下载驱动，并输入 MySQL 数据库的连接信息：包括 IP 地址、端口号（默认 3306）、用户名、密码。

![image.png](图片/day10/image%2021.png)

点击下载之后，即可联网下载驱动，根据网络情况耐心等待一会儿。**【记得联网】**

![image.png](图片/day10/image%2013.png)

**2. 测试连接**

下载完驱动之后，可以点击 `测试连接` 来测试是否可以正常连接数据库。

![image.png](图片/day10/image%202.png)

然后点击确定，即已连接上 MySQL 数据库。

默认情况下，连接上 MySQL 数据库之后，数据库并没有全部展示出来，需要选择要展示哪些数据库。具体操作如下：

![image.png](图片/day10/image%2022.png)

这四个数据库是 MySQL 安装完成后自带的数据库**【不要删除】**。

![image.png](图片/day10/image%2035.png)

##### 表操作

学习完 DDL 中关于数据库的操作，继续学习 DDL 中关于表结构的操作。表结构的操作同样包含四部分：创建表、查询表、修改表、删除表。

###### 创建

- 语法：

  ```SQL
  create table  表名(
          字段1  字段1类型 [约束]  [comment  字段1注释 ],
          字段2  字段2类型 [约束]  [comment  字段2注释 ],
          ......
          字段n  字段n类型 [约束]  [comment  字段n注释 ]
  ) [ comment  表注释 ] ;
  ```

  - 注意：`[ ]` 中的内容为可选参数；最后一个字段后面没有逗号。

- 案例：创建 tb_user 表
  - 对应的结构如下：

![image.png](图片/day10/image%205.png)

    - 建表语句：

    ```SQL
    create table tb_user (
        id int comment 'ID,唯一标识',
        username varchar(20) comment '用户名',
        name varchar(10) comment '姓名',
        age int comment '年龄',
        gender char(1) comment '性别'
    ) comment '用户表';
    ```

    - 数据表创建完成后，测试是否可以往这张表中存储数据。

    双击打开 tb_user 表结构，会发现里面没有数据：

![image.png](图片/day10/image%2036.png)

添加数据：

![9.gif](图片/day10/9.gif)

此时再插入一条数据：

![image.png](图片/day10/image%2015.png)

之前提到：id 字段是一行数据的唯一标识，不能有重复值。但现在数据表中有两个相同的 id 值，这是因为创建表结构时，id 字段只加了一个备注说明它是唯一标识，但在数据库层面并没有限制字段存储的数据。想要限制字段所存储的数据，需要用到数据库中的约束。

###### 约束

- 概念：约束是作用在表中字段上的规则，用于限制存储在表中的数据。
- 作用：保证数据库中数据的正确性、有效性和完整性（后续学习会验证）。
- MySQL 中提供了以下 5 种约束：

注意：约束作用于表中字段，可以在创建表 / 修改表时添加约束。

- 案例：创建 tb_user 表，对应的结构如下：

![image.png](图片/day10/image%203.png)

在上述表结构中：

- id 是一行数据的 **唯一标识**
- username 用户名字段 **非空** 且 **唯一**
- name 姓名字段 **不允许存储空值**
- gender 性别字段有 **默认值**，默认为男

建表语句：

```SQL
create table tb_user (
    id int primary key comment 'ID,唯一标识',
    username varchar(20) not null unique comment '用户名',
    name varchar(10) not null comment '姓名',
    age int comment '年龄',
    gender char(1) default '男' comment '性别'
) comment '用户表';
```

数据表创建完成后，测试表中字段上的约束是否生效：

![image.png](图片/day10/image%2033.png)

![image.png](图片/day10/image%2016.png)

id 字段下存储的值如果由自己维护会比较麻烦（必须保证值的唯一性）。MySQL 提供了关键字 `auto_increment`（自动增长）来解决这个问题。

**主键自增：auto_increment**

- 每次插入新的行记录时，数据库自动生成 id 字段（主键）的值。
- 具有 auto_increment 的数据列从正数序列开始增长（从 1 开始自增）。

```SQL
create table tb_user (
    id int primary key auto_increment comment 'ID,唯一标识', #主键自动增长
    username varchar(20) not null unique comment '用户名',
    name varchar(10) not null comment '姓名',
    age int comment '年龄',
    gender char(1) default '男' comment '性别'
) comment '用户表';
```

测试主键自增：

![10.gif](图片/day10/10.gif)

###### 数据类型

上面建表语句中指定字段数据类型时用到了 int、varchar、char，MySQL 中除了这些还有哪些常见数据类型？MySQL 中的数据类型主要分为三类：数值类型、字符串类型、日期时间类型。

**1. 数值类型**

- 示例:

```SQL
-- 年龄字段 ---不会出现负数, 而且人的年龄不会太大
   age tinyint unsigned

-- 分数 ---总分100分, 最多出现一位小数
   score double(4,1)
```

**2. 字符串类型**

char 与 varchar 都可以描述字符串。char 是定长字符串，指定长度多长就占用多少个字符，和字段值的长度无关；varchar 是变长字符串，指定的长度为最大占用长度。相对来说，char 的性能会更高些。

```SQL
示例：
    用户名 username ---长度不定, 最长不会超过50
    username varchar(50)

    手机号 phone ---固定长度为11
    phone char(11)
```

**3. 日期时间类型**

```SQL
示例:
    生日字段  birthday ---生日只需要年月日
    birthday date

    创建时间 createtime --- 需要精确到时分秒
    createtime  datetime
```

###### 表操作-其他操作

上面讲解了表结构的创建、数据类型、设计表的流程，接下来讲解表结构的查询、修改、删除操作。

- 查询数据库表的具体语法：

```SQL
-- 查询当前数据库的所有表
show tables;

-- 查看指定的表结构
desc 表名 ;   -- 可以查看指定表的字段、字段的类型、是否可以为NULL、是否存在默认值等信息

-- 查询指定表的建表语句
show create table 表名 ;
```

- 修改数据库表结构的具体语法：

添加字段

```SQL
-- 添加字段
alter table 表名 add  字段名  类型(长度)  [comment 注释]  [约束];

-- 比如：  为employee表添加字段, 字段信息: phone varchar(11), 备注 手机号
alter table employee add phone varchar(11) comment '手机号';
```

修改字段

```SQL
-- 修改字段类型
alter table 表名 modify  字段名  新数据类型(长度);

-- 比如： 为employee表修改字段, 将 phone 字段修改为 phone char(11) 类型, 备注 手机号
alter table employee modify phone char(11) comment '手机号';
```

```SQL
-- 修改字段名，字段类型
alter table 表名 change  旧字段名  新字段名  类型(长度)  [comment 注释]  [约束];

-- 比如： 为employee表修改字段, 将 phone 字段名修改为 mobile, 类型 char(11), 备注 手机号
alter table employee change phone mobile char(11) comment '手机号';
```

删除字段

```SQL
-- 删除字段
alter table 表名 drop 字段名;

-- 比如： 删除employee表中的 mobile字段
alter table employee drop mobile;
```

修改表名

```SQL
-- 修改表名
rename table 表名 to  新表名;

-- 比如: 将employee表名改为 emp
rename table employee to emp;
```

删除表结构

```SQL
-- 删除表
drop  table [ if exists ]  表名;

-- 比如：如果employee 表存在，则删除employee 表
drop table if exists employee ;  -- 在删除表时，表中的全部数据也会被删除。
```

**关于表结构的查看、修改、删除操作，工作中一般直接基于图形化界面操作。**
