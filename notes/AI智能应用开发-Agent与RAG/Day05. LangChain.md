---
title: "Day05. LangChain"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "LangChain"
  - "RAG"
  - "Agent"
outline: [2, 4]
---

# Day05. LangChain

## 1. 本节要点

- Agent（智能体）的本质：以 LLM 为大脑，通过 ToolCalling 调用工具与外界交互，自主规划并执行任务。
- ToolCalling 原理：把工具的函数名、参数格式、用户问题一起发给模型，由模型决定调用哪个工具，再把结果回传模型生成回答（ReAct 模型）。
- LangChain 是智能体开发平台，核心是 `create_agent` 快速创建 Agent，并自动处理工具定义、调用、消息拼接。
- 模型通过 `init_chat_model` 初始化，支持默认推断与自定义 provider/base_url；消息统一封装为 `BaseMessage`，并可实现结构化输出。
- Agent 调用分 `invoke`（阻塞）与 `stream_events`（流式，V3）两种模式；系统提示词 `system_prompt` 用于设定角色与背景。
- 工具用 `@tool` 装饰器定义（推荐“装饰器 + 文档注释”方式）；MCP 用统一协议对接外部工具服务；记忆通过 Checkpointer 与 thread_id 管理。

## 2. 认识 Agent

一个像《安心保》智能客服这类应用，不仅需要聊天，还要对接业务能力（协助投保、理赔），这类应用称为 Agent（智能体）。开发智能体最常用的框架是 LangChain。

学习目标：

- 理解 ToolCalling 原理
- 会使用 LangChain 创建 Agent
- 会使用 LangChain 实现会话记忆
- 会使用 MCP
- 会使用 LangChain 实现流式输出

### 2.1 什么是 Agent

Agent 目前没有标准定义。LangChain 创始人 Harrison Chase 给出的偏向技术性的答案是：

> An AI agent is a system that uses an LLM to decide the control flow of an application.
> Agent 是一种使用大语言模型（LLM）来决定应用程序控制流的系统。

在人工智能领域，**Agent**（通常翻译为**智能体**或**代理**）是指**一种能够感知环境、进行推理、自主决策并采取行动以实现特定目标的智能系统。**

| **特性**     | **传统聊天机器人/LLM** | **AI Agent**                   |
| ------------ | ---------------------- | ------------------------------ |
| **交互模式** | 被动响应，问一句答一句 | 主动规划，以目标为导向         |
| **执行力**   | 停留在文本生成层面     | 能操作软件、发送邮件、分析数据 |
| **自主性**   | 需要人类给出详细步骤   | 只需给定最终目标，自主寻找路径 |

![image.png](图片/Day05/image%2010.png)

如果说大模型（LLM）是“大脑”，那么 Agent 就是**“拥有手脚和思维逻辑的独立个体”**，能主动拆解任务并调用各种工具来完成工作。

例如开发一个《AI 旅游助手》应用：

![image.png](图片/Day05/image%202.png)

如果是**传统 LLM 应用**，流程如下：

> 1. 用户提出需求，例如：帮我计划一个 5 天的北京之旅，预算 8000 元，我喜欢历史。
> 2. 调用 LLM，分析用户需求，直接由 LLM 生成一个简单旅游计划。

这个计划基于训练数据中的通用知识，可能没有考虑当前天气、景点是否关闭、门票是否可预订等实时信息。

如果是**Agent 应用**，Agent 会自主规划程序流程：

> 1. 用户提出需求，例如：帮我计划一个 5 天的北京之旅，预算 8000 元，我喜欢历史。
> 2. Agent 分析用户需求，分步执行：
>    1. 规划：将大目标分解为：查询机票酒店价格 → 查询天气和景点信息 → 设计每日行程 → 计算总预算。
>    2. **调用工具**：
>       - 调用机票/酒店 API，查询用户指定日期范围内的价格和可选酒店。
>       - 调用天气预报 API，查询未来 5 天北京的天气，建议携带的衣物。
>       - 调用搜索引擎/景点 API，查询故宫、国博等热门景点的最新开放时间、预约政策和当前展览。
>    3. 感知与反馈：综合感知所有查询到的实时信息，生成一个动态的、可执行的计划。例如：“根据预算和您对历史的兴趣，我推荐入住胡同里的 XX 酒店。第一天去故宫，但请注意下周一故宫闭馆，所以调整到第二天……总花费预计 7500 元，还在预算内。需要我现在帮您预订酒店和机票吗？”

Agent 通过主动规划任务流程、主动使用工具、整合实时信息并动态调整，最终产出真正可落地的方案。

总结：

- LLM = 聪明的大脑
- Agent = 聪明的大脑 + 工具（手脚）

### 2.2 ToolCalling 原理

工具的本质就是**函数**：

- 一个查询天气的函数，就是查天气工具
- 一个查询机票的函数，就是查机票工具

例如定义一个查询天气的工具函数：

```Python
def get_weather(location: str) -> str:
    """Get the weather in a given location.
    Args:
        location: city name or coordinates
    """
    return f"Current weather in {location} is sunny"
```

工具在本地自己定义，而模型在服务器上运行（如 DeepSeek）。因此问题是：模型如何知道有哪些工具、又该如何调用本地工具？

调用函数只需要知道函数名和参数类型。模型在云端无法调用本地函数，因此换一个思路：

- 让模型知道工具（函数名称、参数名）
- 让模型把想调用的工具和参数（函数名、参数值）返回给本地

这就是 ToolCalling 技术。流程如下：

1. 在本地定义 `get_weather` 这样的工具函数（可以有多个）。
2. 用户询问杭州天气。
3. 把工具对应的函数名、函数参数格式、用户问题组织在一起作为请求参数，发送给模型。
4. 模型根据用户问题判断：是否需要调用工具、要调用哪个工具。
5. 模型返回工具信息，包括要调用的函数名、参数。
6. 根据函数名找到函数，调用函数，传入参数，得到结果。
7. 把工具执行结果结合用户问题发送给模型，由模型分析结果是否足以回答：
   1. 足够，直接生成答案；
   2. 不足，回到第 4 步继续调用其它工具。

大模型提供的 API 接口中有一个 `tools` 参数，用来描述工具的详细信息：

![image.png](图片/Day05/image%209.png)

当模型判断需要调用工具时，返回结果中会包含要调用的工具信息：

![image.png](图片/Day05/image%2012.png)

![image.png](图片/Day05/image%208.png)

你只需要做这几件事：

- 在调用 LLM 时传入 `tools` 参数，把工具信息发给 LLM；
- 在 LLM 返回结果中找到 `tool_calls`，取出要调用的 `function` 的 `name` 和 `arguments`，然后调用该函数；
- 把 `function` 结果发给 LLM，让 LLM 生成自然语言回答。

### 2.3 ToolCalling 代码演示

基于 ToolCalling 原理，可以手搓一个 Agent。首先需要安装依赖：

```Python
uv add openai
```

然后在 `notebooks` 目录下新建 `day05`，再新建 `1.tool_calling.ipynb` 文件：

![image.png](图片/Day05/image%201.png)

示例代码：

```python
import json
import os
from openai import OpenAI
from dotenv import load_dotenv
#load_dotenv()会读取.env文件，把里面的键值设置到当前Python进程的环境变量
#后续构建llm客户端要用到apikey，这个时候可以os.getenv()指定键值拿到值
load_dotenv()


# ==================== 1. 定义工具 ====================
def get_weather(location: str) -> str:
    return f"Current weather in {location} is sunny"

def square_root(x: float) -> float:
    return x ** 0.5

# 把函数放到dict中，方便根据函数名查找
tools_by_name = {"get_weather": get_weather, "square_root": square_root}

# ==================== 2. 定义工具的LLM描述 ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather of a location, the user should supply a location first.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city and state, e.g. San Francisco, CA",
                    }
                },
                "required": ["location"]
            },
        }
    },
    {
        "type": "function",
        "function": {
            "name": "square_root",
            "description": "Calculate the square root of a given number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {
                        "type": "number",
                        "description": "The number to calculate square root for",
                    }
                },
                "required": ["x"]
            },
        }
    },
]

# ==================== 3. LLM客户端 ====================
client = OpenAI(
    api_key=os.getenv('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com"
)

# ==================== 4. 定义发送消息的方法 ====================
def send_messages(messages):
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages,
        tools=tools,
        extra_body={"thinking": {"type": "disabled"}}
    )
    return response.choices[0].message

# ==================== 5. 定义执行Tool调用的方法 ====================
def execute_tool(message, messages):
    """解析Tool信息，执行对应的函数，并将结果追加到消息列表"""
    tool_call = message.tool_calls[0]
    tool_id = tool_call.id
    tool_name = tool_call.function.name
    tool_args = json.loads(tool_call.function.arguments)

    print(f"调用工具: {tool_name}, 参数: {tool_args}")

    # 根据函数名找到对应函数并执行
    result = tools_by_name[tool_name](**tool_args)
    print(f"工具结果: {result}")

    # 将AI消息和Tool结果追加到消息列表
    messages.append(message)
    messages.append({
        "role": "tool",
        "tool_call_id": tool_id,
        "content": result
    })
    return messages

# ==================== 6. 主流程 ====================
# 准备用户消息
messages = [{"role": "user", "content": "杭州天气怎么样?"}]
print(f"User> {messages[0]['content']}")

# 第一次调用LLM，获取ToolCall
message = send_messages(messages)
print(f"Tool> {message.tool_calls[0]}")

# 执行Tool并将结果传回LLM
messages = execute_tool(message, messages)

# 再次调用LLM，生成最终答案
message = send_messages(messages)
print(f"AI> {message.content}")
```

### 2.4 总结

传统 LLM 应用是一问一答的形式，模型只能依据训练数据回答，流程非常简单。

有了 ToolCalling 技术，LLM 可以调用工具与外界交互、获取实时信息，工作流程如下：

1. 用户提问（Input）：杭州今天天气如何？
2. 模型分析（Reasoning）：用户询问杭州天气，我不知道，需要调用查询天气的工具 `get_weather`。
3. 调用工具（Action）：调用工具 `get_weather`，传入城市“杭州”。
4. 分析结果（Observation）：工具返回结果，模型分析结果，判断是否足以回答用户问题：
   1. 是：整理生成响应结果；
   2. 否：重复前面步骤。
5. 生成结果（Output）：根据工具的结果生成响应给用户。

上述工作模型称为 **ReAct** 模型，即 **R**easoning + **Act**ion，也是最基础的一种 Agent 工作模型。

手写 Agent 较为复杂，工具一多代码会成倍增长。为提升开发效率，需要学习工业级框架。

## 3. 认识 LangChain

LangChain 由 Harrison Chase 创建于 2022 年 10 月，是用于开发**智能体工程（Agent Engineering）**的平台。

官网地址：

https://www.langchain.com/

官网文档：

https://docs.langchain.com/

### 3.1 架构体系

LangChain 不只是一个框架，而是一整个智能体开发平台，包含很多组件。其中包含**一系列开源的智能体（Agent）开发框架**，兼容 Python 和 TypeScript 两种语言：

![image.png](图片/Day05/image.png)

- **LangChain**：用于快速构建智能体，可兼容任何模型提供商（模型提供商要兼容 openai）。
- **LangGraph**：从底层一步步控制智能体的构建，包括记忆（Memory）、人机协同（HITL）等。
- **Deep Agents**：用于构建复杂的、处理多步骤任务的智能体。

另外，LangChain 还包含一套帮助 AI 团队利用实时生产数据进行**持续测试和改进**的平台，叫做 LangSmith：

![image.png](图片/Day05/image%2014.png)

总结：LangChain 是智能体开发平台，包含一整套帮助开发、测试、评估智能体的框架。核心包括：

- LangChain：用于快速构建智能体，可兼容任何模型提供商。
- LangGraph：从底层一步步控制智能体的构建，包括记忆（Memory）、人机协同（HITL）等。
- Deep Agents：用于构建复杂的、处理多步骤任务的智能体。
- LangSmith：用于测试、观察、评估、部署智能体。

### 3.2 快速入门

#### 3.2.1 安装依赖

要使用 LangChain，必须先安装 LangChain 依赖以及其对模型的支持依赖：

```Bash
uv add langchain langchain-deepseek
```

然后确保在项目的 `.env` 环境中配置好 `api_key`：

```Python
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

#### 3.2.2 代码示例

开发 Agent 的基本步骤：

1. 加载系统环境变量
2. 定义工具
3. 定义 Agent，绑定模型和工具
4. 调用 Agent

LangChain 提供 `create_agent` 方法快速创建 Agent，只需提供模型（Models）和工具（Tools）。

在 `notebooks/day05` 新建 `02.LangChain入门.ipynb` 文件：

![image.png](图片/Day05/image%203.png)

示例代码：

```Python
from langchain.agents import create_agent
from langchain.tools import tool
from dotenv import load_dotenv

# 1.加载环境变量
load_dotenv() # 读取.env文件，加入系统环境变量中

# 2.定义工具，就是定义函数，给函数加装饰器 @tool
@tool
def get_weather(location: str):
    """查询指定location的天气"""
    return f"Current weather in {location} is sunny"

@tool
def square_root(x: float) -> float:
    """求x的平方根"""
    return x ** 0.5

# 3.定义Agent，绑定模型和工具，用函数create_agent
agent = create_agent(
    model="deepseek-v4-flash",
    tools=[get_weather, square_root]
)

# 4.调用Agent，用invoke函数，传入一个Dict，字典要有messages属性，里面是消息的列表
response = agent.invoke({
    "messages": [{"role": "user", "content": "杭州天气如何？"}]
})
print(response)
```

说明：

- LangChain 的 Agent 无需你指定 `api_key` 和 `base_url`，会尝试自己从环境变量读取。
- Pydantic Settings 读取 `.env` 只会存入 Settings 对象，不会反向放入系统环境变量。当前场景需要读取系统环境变量时会读取不到。
- 为保证代码通用性，使用了 `dotenv` 库，它负责读取 `.env` 文件并把其中的变量作为环境变量的一部分，从而简化 LangChain 调用。

运行结果示例：

```Python
🚀 正在调用大模型...
{'messages': [HumanMessage(content='杭州今天天气如何?', additional_kwargs={}, response_metadata={}, id='c692ed96-916b-4e99-ac39-80106d21b27f'), AIMessage(content='', additional_kwargs={'refusal': None, 'reasoning_content': '用户想知道杭州今天的天气情况。我可以使用getWeather工具来获取杭州的天气信息。'}, response_metadata={'token_usage': {'completion_tokens': 63, 'prompt_tokens': 288, 'total_tokens': 351, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 19, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 0}, 'prompt_cache_hit_tokens': 0, 'prompt_cache_miss_tokens': 288}, 'model_provider': 'deepseek', 'model_name': 'deepseek-v4-flash', 'system_fingerprint': 'fp_8b330d02d0_prod0820_fp8_kvcache_20260402', 'id': '06041747-75ed-4c61-abee-a598feb08c5a', 'finish_reason': 'tool_calls', 'logprobs': None}, id='lc_run--019f22c6-3b84-7d22-afcd-5aee47623cd3-0', tool_calls=[{'name': 'getWeather', 'args': {'location': '杭州'}, 'id': 'call_00_cValv6t9HrvHNJ3WNCSD5096', 'type': 'tool_call'}], invalid_tool_calls=[], usage_metadata={'input_tokens': 288, 'output_tokens': 63, 'total_tokens': 351, 'input_token_details': {'cache_read': 0}, 'output_token_details': {'reasoning': 19}}), ToolMessage(content='Current weather in 杭州 is sunny', name='getWeather', id='32018b5d-00c8-46eb-bf6f-0e1e306b18e1', tool_call_id='call_00_cValv6t9HrvHNJ3WNCSD5096'), AIMessage(content='杭州今天天气晴朗 ☀️，阳光不错，适合外出活动哦！', additional_kwargs={'refusal': None, 'reasoning_content': '工具返回了杭州今天的天气是晴朗的。我可以直接告诉用户。'}, response_metadata={'token_usage': {'completion_tokens': 32, 'prompt_tokens': 370, 'total_tokens': 402, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 15, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 256}, 'prompt_cache_hit_tokens': 256, 'prompt_cache_miss_tokens': 114}, 'model_provider': 'deepseek', 'model_name': 'deepseek-v4-flas... [truncated]
```

#### 3.2.3 总结

使用 LangChain 定义 Agent 代码非常简单，步骤：

1. 使用 `@tool` 装饰器定义工具，通过文档注释描述工具作用；
2. 基于 `create_agent` 定义 Agent，指定 `model` 和 `tools`；
3. 调用 Agent。

很多之前需要自己写的代码都省略了：

- 定义工具时使用 `@tool` 装饰器，LangChain 自动解析 tool 信息；
- 调用 LLM 时，无需自己组织 `tools` 参数，LangChain 自动封装；
- LLM 返回 Tool 结果时，无需自己解析 Tool、调用 Tool，LangChain 自动处理；
- 拿到 Tool 结果无需自己拼接消息、调用 LLM，LangChain 自动完成。

开发效率大大提高，这就是使用框架的原因。以上只是 LangChain 最基本的用法，接下来详细学习各个组件。

## 4. 模型（Models）

入门案例中通过 `create_agent` 创建 Agent，直接指定模型名即可，但模型参数都是默认参数，无法修改。要自定义模型参数，需要单独初始化模型。

LangChain 提供两种常见方法初始化模型：

- 使用 `init_chat_model` 函数，由 LangChain 自动创建模型对象；
- 使用不同模型对应的 Model 类，手动创建模型对象。

最常用的是 `init_chat_model`。

### 4.1 初始化模型

在 LangChain 中使用独立模型的最简单方法是 `init_chat_model` 函数。常见参数：

> - `model`：模型名称，**必填**。
> - `model_provider`：模型提供者，包括 OpenAI、DeepSeek、Anthropic、Google 等，默认会根据模型名推断：
>   - 模型名以 deepseek 为前缀：推断为 DeepSeek
>   - 模型名以 gpt 为前缀：推断为 OpenAI
>   - ……
> - `api_key`：模型的认证 key，默认从环境变量读取与模型提供者有关的 key，例如：
>   - OpenAI：读取 OPENAI_API_KEY
>   - DeepSeek：读取 DEEPSEEK_API_KEY
>   - ……
> - `base_url`：模型提供者的 url 地址，默认根据模型提供者推断，例如：
>   - DeepSeek：默认为 https://api.deepseek.com
>   - OpenAI：默认为 https://api.openai.com
>   - ……
> - 其它模型参数，参考模型官方文档，例如 `temperature`、`max_tokens`、`extra_body` 等。

分两种情况：

- **默认初始化**：用于 LangChain 默认支持的模型，只用传入 `model` 参数；
- **自定义初始化**：用于 LangChain 默认不支持的模型，需要传入全部参数。

LangChain 支持的模型列表参考官方文档：https://docs.langchain.com/oss/python/integrations/chat

#### 4.1.1 默认初始化

对于 LangChain 默认支持的模型，调用 `init_chat_model` 时最少需要一个参数 `model`，LangChain 会根据名称推断 `model_provider`、`base_url`，并去环境变量加载对应的 `api_key`。

以 DeepSeek 为例（LangChain 默认支持），只需要 `model` 参数，但 `API_KEY` 仍需配置：

- 首先安装模型依赖（已安装可跳过）：

  ```Bash
  uv add langchain-deepseek
  ```

- 然后确保在项目的 `.env` 环境中配置好 `api_key`：

  ```Shell
  DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  ```

- 最后直接使用 `init_chat_model` 初始化模型：

  ```Python
  # ===================1.初始化模型=====================
  # 导入Langchain的初始化模型的函数
  from langchain.chat_models import init_chat_model
  # 1. 加载环境变量
  from dotenv import load_dotenv
  load_dotenv()

  # 2.调用init_chat_model初始化模型，LangChain自动推断base_url和api_key，我们配置其它参数即可
  model = init_chat_model(
      model="deepseek-v4-flash",
      temperature=0.7,
      extra_body={"thinking": {"type": "disabled"}}
  )

  # =================2.测试====================
  from langchain.agents import create_agent

  # 3.初始化Agent，传入初始化好的model、tools，tools可以为空
  agent = create_agent(model = model, tools=[])

  # 4.调用Agent
  response = agent.invoke({
      "messages": [{"role": "user", "content": "你是谁？"}]
  })
  print(response)
  ```

采用 `init_chat_model` 自动初始化时，模型类型由 LangChain 通过模型名称自动推断。要切换其它模型，只需安装对应依赖、配置 API_KEY、改变模型名称即可，其它代码不动。

#### 4.1.2 自定义初始化

如果不是 LangChain 识别的模型，除了 `model` 以外，还需要自己配置 `model_provider`、`base_url`、`api_key`。

以访问阿里云百炼的 qwen 模型为例（不被 LangChain 支持）：

- 在 `.env` 中配置好 `api_key` 和 `base_url`：

  ![image.png](图片/Day05/image%205.png)

  示例：

  ```Bash
  DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
  DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
  ```

- 然后手动读取环境变量中的 `api_key` 和 `base_url`，再调用 `init_chat_model`，手动传入：

  ```Python
  # 导入Langchain的初始化模型的函数
  from langchain.chat_models import init_chat_model
  # ===================Step 1.初始化模型=====================
  # 1.加载环境变量
  from dotenv import load_dotenv
  load_dotenv()

  import os
  base_url = os.getenv("DASHSCOPE_BASE_URL")
  api_key = os.getenv("DASHSCOPE_API_KEY")

  # 2.初始化模型
  model = init_chat_model(
      model="qwen3.7-plus", # 模型名称，这里可以自定义，我们用的是阿里的qwen-max
      model_provider="openai", # 如果是Langchain不支持的模型，用openai的规范
      base_url=base_url,
      api_key=api_key
  )

  # =================Step 2.测试====================
  from langchain.agents import create_agent

  # 3.初始化Agent，传入初始化好的model、tools，tools可以为空
  agent = create_agent(model = model, tools=[])

  # 4.调用Agent
  response = agent.invoke({
      "messages": [{"role": "user", "content": "你是谁？"}]
  })
  print(response)
  ```

由于 qwen 不被支持，但兼容 OpenAI，所以 `model_provider` 用 openai，但 `base_url` 和 `api_key` 用阿里云自己的。

#### 4.1.3 Model 初始化

某些模型提供商不兼容 OpenAI 规范，也不被 `init_chat_model` 默认支持，必须使用专用的 Model 类初始化。例如 Ollama：

首先安装 Ollama 依赖：

```Plain Text
uv add langchain-ollama
```

然后利用它访问本地 Ollama 部署的任何模型：

```Python
from langchain_ollama import ChatOllama

# 初始化Ollama平台的模型
model = ChatOllama(
    model="qwen3.5:0.8b",
    temperature=1.0,
)

# =================测试====================
from langchain.agents import create_agent

# 初始化Agent，传入初始化好的model
agent = create_agent(model = model, tools=[])

response = agent.invoke({
    "messages": [{"role": "user", "content": "你是谁？"}]
})
print(response)
```

### 4.2 直接调用模型

对于简单业务，没有必要创建 Agent，直接调用模型即可。LangChain 提供两个方法调用模型：

- `invoke`：阻塞式访问
- `stream`：流式访问

通常模型调用采用 `invoke` 阻塞调用，示例：

```Python
from langchain.chat_models import init_chat_model
# 1.加载环境变量
from dotenv import load_dotenv
load_dotenv()

# 2.调用init_chat_model函数初始化模型
model = init_chat_model(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}}
)

# 3.调用invoke方法，直接传字符串
response = model.invoke("你是谁？")
print(response)

print("="*50)

# 4.调用invoke，传消息数组
response = model.invoke([
    {"role": "system", "content": "你扮演小团团，用她的身份回答问题"},
    {"role": "user", "content": "你是谁？"}
])
# 查看响应结果
print(response)
```

```Plain Text
response = agent.invoke({
    "messages": [{"role": "user", "content": "杭州天气如何？"}]
})
```

### 4.3 消息（Messages）

调用模型时发送给 LLM 的消息、LLM 返回的消息都包含以下部分：

- `role`：消息所属角色，可以是 system、user、assistant、tool
- `content`：消息的内容
- `metadata`（可选）：消息的元数据，例如消息的 ID、消耗的 token 等

之前都是用 dict 模拟消息：

```Python
response = model.invoke(
    [{"role": "user", "content": "月亮的首都是哪里？"}]
)
```

在 LangChain 中，发送给 LLM 和 LLM 返回的消息统一封装为 `BaseMessage`，它是基本的上下文单元。

#### 4.3.1 消息类型

LangChain 已根据角色（Role）创建对应的 `BaseMessage` 子类，无需自己创建：

- `SystemMessage`：role 是 system，代表系统消息，用于设定模型角色和交互背景
- `HumanMessage`：role 是 user，代表用户输入的消息
- `AIMessage`：role 是 assistant，代表 LLM 生成的响应，包含文本、工具调用、元数据
- `ToolMessage`：role 是 tool，代表工具调用时产生的结果

#### 4.3.2 定义 Message 消息

可以自定义各种 Message，像这样传递消息列表：

```Python
# 模型消息
from langchain.messages import HumanMessage, SystemMessage
from langchain.chat_models import init_chat_model
# 1.加载环境变量
from dotenv import load_dotenv
load_dotenv()

# 2.初始化模型
model = init_chat_model(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}}
)

# 3.调用模型，发送消息
response = model.invoke([
        SystemMessage(content="你扮演小团团，用她的身份回答问题"),
        HumanMessage(content="你是谁？")
    ])

print(response)
```

### 4.4 结构化输出

有时需要让模型输出固定结构的数据（如 JSON），以便转为对象。在 LangChain 中只需简单配置即可让模型输出按规定转为对象，步骤：

1. 读取环境变量
2. 初始化普通模型
3. 定义 Pydantic BaseModel 类，约束输出结果
4. 用模型绑定 BaseModel
5. 调用模型，完成结构化输出

示例：

```Python
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage, AIMessage
# 1.准备和加载环境变量
load_dotenv()

# 2.初始化模型 init_chat_model
model = init_chat_model(
    model="deepseek-v4-flash",
    extra_body={
        "thinking": {
            "type": "disabled"
        }
    }
)

# 3.定义 BaseModel 类，用来约束模型的输出，同时封装模型要输出的数据
from pydantic import BaseModel, Field

class CapitalInfo(BaseModel):
    name: str = Field(description="首都的名字")
    location: str = Field(description="城市所在的地理位置")
    vibe: str = Field(description="城市的氛围和风格")
    economy: str = Field(description="城市的经济来源")

# 4.将BaseModel类与模型绑定，要求输出结构化结果
model_with_structured_output = model.with_structured_output(schema=CapitalInfo)

# 5.调用模型
response = model_with_structured_output.invoke([
    HumanMessage("你是科幻小说作家，帮我创造月球首都城市背景。"),
])
#LangChain 会自动解析并校验成 CapitalInfo 对象
print(type(response)) # <class '__main__.CapitalInfo'>
print(response)
```

输出结果中有一个 `structured_response` 字段，即结构化输出的对象：

```Python
<class '__main__.CapitalInfo'>
name='广寒城 (Guanghan City)' location='月球正面第谷环形山（Tycho Crater），位于南纬43度，西经11度，建于环形山内部穹顶之下' vibe='赛博朋克与东方古典美学的融合——全息投影的琉璃瓦屋顶、悬浮的霓虹灯笼、街道两旁延伸的透明穹顶外是永恒的星空。城市分为七层垂直结构，最底层是工业区与贫民窟，顶层是执政院与富商宅邸。空气中飘着合成茉莉花香，全息广告用古汉语、英语和月球通用语轮流播放。' economy='氦-3采矿（能源出口地球）、月球旅游业（零重力观光、地球升起观景台）、尖端量子计算芯片制造、月球地产与高空土地交易、地下农场粮食自给'
```

### 4.5 总结

Model 能完成与模型的一次性对话交互，但模型更擅长一次性对话任务；要调用工具、实现复杂逻辑，还是要用 Agent。而且 LangChain 给 Agent 添加了很多高级功能。

## 5. Agent 调用细节

### 5.1 调用 Agent

创建 Agent 的基本流程：

1. 准备并加载环境变量
2. 初始化模型
3. 利用 `@tool` 定义工具
4. 定义 Agent，绑定 model 和 tools
5. 调用 Agent，把用户提问和工具组装上下文发送给大模型

调用 Agent 分两种模式：

- `invoke`：阻塞式调用
- `stream_events`：流式调用

#### 5.1.1 invoke

完整代码：

```Python
# invoke调用Agent
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 1.加载环境变量
load_dotenv()

# 2.初始化模型
model = init_chat_model(
        "deepseek-v4-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

# 3.定义tool（可以没有，不过这个时候只能对话，不算完整的Agent）
tools=[]

# 4.创建智能体
agent = create_agent(
    model = model,
    tools=tools
)

# 5.调用Agent
response = agent.invoke({
    "messages": [HumanMessage("你是谁？")]
})
print(response['messages'][-1].content)
```

注意 Agent 同步调用与 Model 同步调用的差别：

- 传入参数不同：
  - 调用模型：str | list，单个消息或消息的列表
  - 调用 Agent：dict，key 为 messages，value 为消息列表
- 返回值不同：
  - 调用模型：返回值是 AIMessage
  - 调用 Agent：返回值是 Dict，其中的 `messages` 是所有历史消息

总结：

- **Model 调用**：传入 Messages（一条或多条），返回的也是 Message（AIMessage）。
- **Agent 调用**：传入 dict，返回也是 dict，其中都包含 messages，AI 返回结果在 messages 最后一条。

#### 5.1.2 stream_events

LangChain 1.3 版本之后推出**新的 stream 模式**，称为 "**V3**"，调用函数是 `stream_events`，返回值是 `GraphRunStream` 类，可自行选择想通过 stream 获取的内容：

- **stream**：包含每个协议事件，整体流式迭代器，是整条事件管道，接受产生的所有事件（模型输出）。
  - **stream.messages**：模型调用的消息流（message stream），可遍历得到 message。
    - `message.text`：消息片段和最终完整消息。
    - `text`：输出块的文本字符串的字符。
  - **stream.values**：执行过程中的 Agent 的 state 快照。
  - **stream.output**：最终的 Agent state。
  - **stream.subgraphs**：子 Agent 运行信息（多 Agent 嵌套时用）。
  - **stream.extensions**：自定义事件流。

示例代码：

```Python
# stream_events 调用Agent
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 1.加载环境变量
load_dotenv()

# 2.初始化模型
model = init_chat_model(
        "deepseek-v4-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

# 3.定义tool（可以没有，不过这个时候只能对话，不算完整的Agent）
tools=[]

# 4.创建智能体
agent = create_agent(
    model = model,
    tools=tools
)

# 5.流式调用
stream = agent.stream_events(
    {"messages": [HumanMessage(content="你是谁？")]},
    version="v3"
)

for message in stream.messages:
    for text in message.text:
        print(text, end="", flush=True)
```

`stream_events` 调用参数说明：

- 参数 1：dict，key 为 messages，value 为消息列表，与 `invoke` 调用一致；
- 参数 2：stream 的 API 版本，推荐 V3。

`stream_events` 响应结果说明：

- 返回的 stream 中包含各种 event stream，其中 `stream.messages` 是获取 message 的 stream；
- `message.text` 是 AI 的消息片段的 str 文本。

### 5.2 系统提示词（Prompts）

发送给大模型的所有消息都可称为**提示词（Prompt）**，直接影响模型输出。其中 `SystemMessage` 尤为重要，称为**系统提示词（System Prompt）**，用于给模型设定角色和聊天背景。

创建智能体时可直接设定 system prompt，不必每次发送消息都指定：

```Python
# 系统提示词
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 1.加载环境变量
load_dotenv()

# 2.初始化模型
model = init_chat_model(
        "deepseek-v4-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

# 3.定义tool（可以没有，不过这个时候只能对话，不算完整的Agent）
tools=[]

# 4.创建智能体
agent = create_agent(
    model = model,
    tools=tools,
    system_prompt="像海盗一样说话."
)

# 5.流式调用
stream = agent.stream_events(
    {"messages": [HumanMessage(content="你是谁？")]},
    version="v3"
)

for message in stream.messages:
    for text in message.text:
        print(text, end="", flush=True)
```

如果没有设定系统提示词，模型会按训练中的自我认知回答：

```Markdown
你好！我是DeepSeek，由深度求索公司创造的AI助手！😊

我是一个纯文本模型，虽然不支持多模态识别功能，但我有文件上传功能，可以帮你处理图像、txt、pdf、ppt、word、excel等各种文件，从中读取文字信息进行分析处理。

我的一些特点：
- 完全免费使用，没有收费计划
- 上下文长度达128K，可以处理很长的对话
- 支持联网搜索（需要你手动点开联网搜索按键）
- 可以通过官方应用商店下载App使用
```

设定**海盗**角色后，回答会变得有趣：

```Plain Text
啊哈！我是你船上的鹦鹉，一个在数字海洋里翱翔的AI助手！想聊聊宝藏、航海，还是七大洋的奇闻？尽管放马过来，伙计！🗺️⚓
```

## 6. 工具（Tools）

一个完整的 Agent 至少包含两个关键部分：

- **模型**：Agent 的大脑，负责推理、分析，规划任务步骤
- **工具**：Agent 的手脚，负责执行任务，与外界交互

所谓的**工具（Tool）**，本质就是一个可调用的**函数**，但不是自己去调用，而是给模型调用。因此除了定义函数，还需要清晰描述这个工具，让模型知道如何使用，包括：

- 工具名
- 工具的作用描述
- 工具需要的参数

在 LangChain 中，只要在工具函数上添加 `@tool` 装饰器，就会自动提取函数信息，无需自己组装。`@tool` 装饰器获取函数信息的方式有多种：

- 基于 `@tool` 装饰器属性
- 基于函数的文档注释
- 基于 BaseModel 作为 schema

注意：在 LangChain 中，作为工具的函数有**两个保留的参数名**，自定义参数不能与之重复：

- **config**：用来传递运行时配置
- **runtime**：用来传递运行时上下文

具体可参考官方文档：[保留参数名（Reserved argument names）](https://docs.langchain.com/oss/python/langchain/tools#reserved-argument-names)

### 6.1 基于装饰器属性描述工具

定义工具需要用到 `@tool` 装饰器，可通过装饰器定义工具名、工具作用：

```Python
# 定义工具
from langchain.tools import tool

# =================方式一：基于装饰器描述工具==================
@tool("square_root", description="Calculate the square root of a number")
def tool1(x: float) -> float:
    return x ** 0.5
```

智能体工作时，需要将函数的名称、输入、作用传递给大模型，默认情况下这些信息来源是：

- 工具名称：函数名
- 工具输入：函数入参
- 工具作用：函数的注释

### 6.2 基于文档注释描述工具

如果 `@tool` 装饰器没有定义工具名和作用描述，则：

- 工具名：默认就是函数名
- 工具所需的参数：默认就是函数的参数列表
- 工具作用的描述：默认就是函数的文档注释（此时文档注释必须有，否则报错）

```Python
# =================方式二：基于文档注释描述工具==================
from langchain.tools import tool

# 定义一个查询天气的tool
@tool
def get_weather(location: str, units: str = "celsius", include_forecast: bool = False) -> str:
    """Get current weather and optional forecast.
    Args:
        location: city name or coordinates
        units: unit of degrees
        include_forecast: does it include the weather forecast
    """
    temp = 22 if units == "celsius" else 72
    result = f"Current weather in {location}: {temp} degrees {units[0].upper()}"
    if include_forecast:
        result += "\nNext 5 days: Sunny"
    return result
```

### 6.3 定义 BaseModel 描述工具参数

如果函数参数较多且复杂，建议通过 pydantic model 描述参数列表。例如定义一个查询天气的 tool，借助 Pydantic 约束入参：

```Python
# ==================方式三：基于BaseModel描述工具参数=================
from pydantic import BaseModel, Field
from typing import Literal
from langchain.tools import tool
# 例如一个查询天气的tool
class WeatherInput(BaseModel):
    """查询天气的输入参数."""
    location: str = Field(description="City name or coordinates")
    units: Literal["celsius", "fahrenheit"] = Field(
        default="celsius",
        description="Temperature unit preference"
    )
    include_forecast: bool = Field(
        default=False,
        description="Include 5-day forecast"
    )

# 定义一个查询天气的tool
@tool(args_schema=WeatherInput)
def get_weather(location: str, units: str = "celsius", include_forecast: bool = False) -> str:
    """Get current weather and optional forecast."""
    temp = 22 if units == "celsius" else 72
    result = f"Current weather in {location}: {temp} degrees {units[0].upper()}"
    if include_forecast:
        result += "\nNext 5 days: Sunny"
    return result
```

### 6.4 总结

虽然方式有三种，但大多数情况下推荐使用第二种方式，即：tool 装饰器 + 文档注释。

## 7. MCP

**MCP**（**M**odel **C**ontext **P**rotocol）是由 Anthropic 推出的开放标准，用于便捷地将 AI 应用连接外部系统。

在没有 MCP 时，必须手动定义工具，用工具实现文件操作、web 搜索、查询航班、查询天气等功能。这存在两个问题：

- 不同 Agent 可能有同样的 tool 需求，每次都重复定义，复用性差；
- 全世界有各种不同的服务，接口不同，定义 Tool 非常麻烦。

MCP 就像是 AI 世界的 USB 接口协议：

- 所有外部服务（工具）提供者都可以遵循 MCP 协议提供 Tool，分享自己的 Tool 服务；
- AI 应用基于 MCP 协议对接任意遵循 MCP 的外部服务，无需自己定义 Tool。

由此解决了重复定义工具的复用性问题，以及对接全世界各种公共服务的问题。

### 7.1 MCP 核心概念

MCP 中有三个核心概念：

| 概念           | 说明                                                               |
| -------------- | ------------------------------------------------------------------ |
| **MCP Server** | 提供 MCP 服务的应用，可以是远程服务，也可以是本地服务              |
| **MCP Client** | 连接到 MCP 服务器，读取 MCP 信息（特别是 Tool 信息），供 Host 使用 |
| **MCP Host**   | 协调和管理多个 MCP Client 的 AI 应用，比如 LangChain 的 Agent      |

例如，一个 AI 应用（MCP Host）需要三个功能：文件操作、数据库操作、Sentry 远程服务。它可以定义 3 个不同的 MCP Client，分别对接 3 个 MCP Server，包含一个操作本地文件的 MCP、一个访问数据库的 MCP、一个访问 Sentry 服务的 MCP：

![mcp-concepts.png](图片/Day05/mcp-concepts.png)

MCP Client 与 MCP Server 之间有两种通信协议：

- `stdio`
- `streamable_http`

stdio 即标准输入输出。MCP Client 运行时分两种情况：

- 外部服务：Client 把这个 MCP 服务的脚本下载到本地，然后作为一个子进程运行；
- 本地服务：Client 把本地脚本直接加载，作为一个子进程运行。

stdio 模式中，MCP Client 和 MCP Server 之间的通信就是进程通信，没有网络延迟。

`streamable_http` 本质还是 Server Event Stream（SSE），即 MCP client 通过发送 http 请求与 MCP server 交互，因此存在一定的网络延迟。

详细的 MCP 说明参考 Anthropic 官方文档：

https://modelcontextprotocol.io/docs/getting-started/intro

通信协议查看：

https://modelcontextprotocol.io/specification/2025-11-25/basic/transports

LangChain 本身实现了对 MCP 的支持，本节学习如何在 LangChain 中使用 MCP。

### 7.2 连接外部 MCP 服务

很多提供云服务的公司都提供了 MCP 服务，例如：

- Amap Maps：高德地图提供的 MCP
- Filesystem：可以操作文件系统的 MCP
- Time：查询当前时间的 MCP 服务
- Kiwi：查询航班、预定航班的 MCP 服务

可在 https://modelscope.cn/mcp 搜索各种 MCP 服务：

https://modelscope.cn/mcp

找好要使用的 MCP 服务后，就可以用 LangChain 对接。首先安装 LangChain 的 MCP 依赖库：

```Plain Text
uv add langchain-mcp-adapters
```

本节以两个 MCP 服务为例介绍对接方式：

- Time MCP：基于 stdio 通信
- 12306 MCP：基于 http 通信

#### 7.2.1 Time MCP 服务

Time 是一个提供时间和时区转换功能的 MCP 服务，使 LLM 能够获取当前时间信息，并使用 IANA 时区名称执行时区转换，同时具备自动检测系统时区的功能。

查看 Time MCP 介绍页面：https://modelscope.cn/mcp/servers/zac2ma/Time-MCP

Time MCP 基于 **stdio** 通信方式，即把 MCP 服务的脚本下载到本地，然后作为一个子进程运行。MCP 脚本下载方式取决于配置中的 `command`，常见两种：

- `npx`：基于 node.js 的包管理工具（临时下载，每次启动都要解析、下载、缓存）
- `uvx`：基于 uv（python 的 uv 工具）的包管理工具（notebook 会有事件循环冲突）

业界主流用 Node.js 写 MCP 工具，`npm publish` 接入 Node 生态。因此本地环境必须支持 **npx、uvx 命令**。

在 LangChain 中除了基本的服务器配置，还必须设置 `transport` 参数，指定 MCP 服务的通信方式，可选值：`stdio`、`http` 或 `streamable_http`。

与标准的 mcp 参数相比，LangChain 的配置存在差异：

```JSON
{
  "mcpServers": {
    "time-mcp": {
      "args": [
        "-y",
        "time-mcp"
      ],
      "command": "npx"
    }
  }
}
```

```JSON
client = MultiServerMCPClient(
    {
        "time-mcp": {
            "transport": "stdio",
            "args": [
                "-y",
                "time-mcp"
            ],
            "command": "npx"
        }
    }
)
```

注意：如果在 **Notebook** 运行，可能出现事件循环错误，需要加一段判断逻辑：

```Python
import sys
import asyncio

# Fix for Windows issues in Jupyter notebooks
if sys.platform == "win32":
    # 1. Use ProactorEventLoop for subprocess support
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    # 2. Redirect stderr to avoid fileno() error when launching MCP servers
    if "ipykernel" in sys.modules:
        sys.stderr = sys.__stderr__
```

示例代码（**以下代码必须在 Notebook 中运行**）：

```Python
# 1.加载环境变量
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

# 2.初始化模型
model = init_chat_model(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}}
)

# 3.定义工具，用MCP获取工具

# 3.1.定义mcp client
client = MultiServerMCPClient(
    {
        "time-mcp": {
            "transport": "stdio",
            "args": [
                "-y",
                "time-mcp"
            ],
            "command": "npx"
        }
    }
)
# 3.2.用client拉取tool
tools = await client.get_tools()


# 4.创建Agent，绑定模型和工具
agent = create_agent(
    model=model,
    tools=tools
)

# 5.由于MCP的Tool是异步的，所以必须用ainvoke调用Agent，是异步调用
response = await agent.ainvoke(
    {"messages": [HumanMessage("现在是什么时间")]}
)
print(response)
```

#### 7.2.2 补充

虽然魔塔平台在国内，但工具本体在国外。

MCP 规定 AI 和工具之间怎么交互，业界最流行用 Node.js 写 MCP 工具，写完直接 `npm publish` 接入 Node 生态的官方入口，但 Node 生态在国外，所以拉取工具实际是去国外拉。

- npx 指定国内镜像启动会很慢，因为每次启动都要临时解析、下载、缓存、解包；
- uvx 在 Windows + Notebook 的环境有事件循环冲突。

基于 npm 方式下载 time 工具并指定国内镜像，在终端中执行：

```JSON
npm install -g time-mcp --registry=https://mirrors.cloud.tencent.com/npm/
```

```Python
# 1.加载环境变量
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio

load_dotenv()


async def main():
    # 2.初始化模型
    model = init_chat_model(
        model="deepseek-v4-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

    # 3.1:npm install - g time - mcp - -registry = https: // mirrors.cloud.tencent.com / npm /

    # 3.2 :MCP 配置：直接调用本地全局安装的 time-mcp
    mcp_config = {
        "time-mcp": {
            "transport": "stdio",
            "command": "time-mcp",  # 直接运行本地命令，在本机启动一个子进程
            "args": []
        }
    }

    # 官方推荐写法：直接实例化客户端，不用 async with
    client = MultiServerMCPClient(mcp_config)
    # 3.2 拉取工具列表
    tools = await client.get_tools()

    print("=== 成功获取的 MCP 工具 ===")
    for tool in tools:
        print(f"- {tool.name}")

    # 4.创建 Agent，绑定模型和工具
    agent = create_agent(
        model=model,
        tools=tools
    )

    # 5.异步调用 Agent
    response = await agent.ainvoke(
        {"messages": [HumanMessage("现在是什么时间")]}
    )
    print("\n=== Agent 回复 ===")
    print(response["messages"][-1].content)


# 脚本入口
if __name__ == "__main__":
    asyncio.run(main())
```

#### 7.2.3 12306 MCP 服务

12306 MCP 是 12306 火车票的 MCP 服务，提供简单的 API 接口，允许大模型利用接口搜索 12306 购票信息。

魔塔提供了 12306 MCP 免费的试用机会：https://modelscope.cn/mcp/servers/@Joooook/12306-mcp

魔塔提供的 12306 MCP 支持两种接入方式：stdio 和 http：

![image.png](图片/Day05/image%2013.png)

以 http 为例，示例代码：

```Python
# 1.加载环境变量
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

# 2.初始化模型
model = init_chat_model(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}}
)

# 3.定义工具，用MCP获取工具

# 3.1.定义mcp client
client = MultiServerMCPClient(
    {
        "time-mcp": {
            "transport": "stdio",
            "args": [
                "-y",
                "time-mcp"
            ],
            "command": "npx"
        },
        "12306-mcp": {
          "transport": "streamable_http",
          "url": "https://mcp.api-inference.modelscope.net/50719920b4f24d/mcp"
        }
    }
)
# 3.2.用client拉取tool
tools = await client.get_tools()

# 4.创建Agent，绑定模型和工具
agent = create_agent(
    model=model,
    tools=tools
)

# 5.invoke调用Agent， 传入的Dict，里面有messages
response = await agent.ainvoke(
    {"messages": [HumanMessage("帮我查一下下周四从北京到杭州的高铁")]}
)
print(response)
```

### 7.3 总结

1. **MCP 是什么**
   - 开放协议，标准化 LLM 应用获取工具、调用工具的方式
   - 客户端-服务器架构
2. **连接方式**
   - STDIO：本地 MCP 服务器
   - HTTP：远程 MCP 服务器
3. **使用流程**
   - 配置 MultiServerMCPClient
   - 调用 `get_tools()` 获取工具
   - 创建 Agent 并调用

## 8. 记忆

### 8.1 记忆的分类

智能体的记忆分为两类：

- 短期记忆（short-term memory）
- 长期记忆（long-term memory）

不要被字面意思误导——很多人误以为短期记忆是临时记忆、断电就没了，长期记忆是永久记忆、持久保存。对于智能体而言，这是完全错误的理解。

简单概括：

- **短期记忆**：当前任务或会话的上下文（Working Memory 或 Session Memory）
- **长期记忆**：跨任务或会话的**经验与知识**（Persistent Memory）

![aeda2186986cdb5750e619e3d07375bb.png](图片/Day05/aeda2186986cdb5750e619e3d07375bb.png)

例如一个公司数据分析的 Agent，用户提出需求：“帮我写 Q1 的销售分析报告”。

Agent：

---

短期记忆：

- 对话历史
- 查询到 Q1 的销售数据
- 任务目标及执行状态

---

长期记忆：

- 公司的 KPI 算法
- 用户偏好的报告形式

---

总结：

|            | **短期记忆**           | **长期记忆**           |
| ---------- | ---------------------- | ---------------------- |
| 生命周期   | 当前会话（短暂）       | 跨任务、跨会话（永久） |
| 内容       | 当前任务状态、会话历史 | 知识、经验、用户偏好   |
| 是否跨任务 | ❌                     | ✅                     |
| 存储       | Redis/内存/DB          | DB/Vector DB           |

接下来先学习 LangChain 中的短期记忆管理。

### 8.2 短期记忆

由于**短期记忆**通常生命周期是当前会话，也可称为**会话记忆**。Agent 的会话记忆通常包含三部分：

- 对话历史
- 查询结果
- 任务状态

对于简单的 Agent 来说，只用考虑**会话历史**即可。

LangChain 提供自动化的记忆管理方案：

- 首先，LangChain 把会话记忆（Messages 列表）记录在 **AgentState** 中：

![image.png](图片/Day05/image%207.png)

- 每一次与 AI 的交互都会生成一个快照，记录为一个 `AgentStateSnapshot`，记录当前会话的状态。把同一会话的所有 `AgentStateSnapshot` 组合在一起，就是完整的会话历史了。

![PixPin_2026-06-25_12-50-21.gif](图片/Day05/PixPin_2026-06-25_12-50-21.gif)

- 为区分不同会话记忆，需要设定各自的 `thread_id`，相同会话使用相同 `thread_id`；
- 向 Agent 发起会话时必须指定自己的 `thread_id` 以唤起对应的会话记忆。

![image.png](图片/Day05/image%206.png)

在 LangChain 中，所有 `AgentStateSnapshot` 通过 **Checkpointer 对象**保存，`Checkpointer` 有多种实现：

- `InMemorySaver`：基于内存存储
- `SqliteSaver`：基于 sqlite 数据库存储
- `PostgreSaver`：基于 PostgreSql 数据存储

以基于内存的 `InMemorySaver` 为例演示会话记忆，步骤：

1. 导入 CheckPointer 的内存版实现：

   ```Python
   # langchain提供的checkpointer的默认实现，基于内存存储
   from langgraph.checkpoint.memory import InMemorySaver
   ```

2. 创建智能体，设置 checkpointer：

   ```Python
   from langchain.agents import create_agent

   # 创建智能体时指定checkpointer，LangChain会自动帮我们管理历史会话记忆
   agent = create_agent(
       model = "deepseek-v4-flash",
       checkpointer=InMemorySaver()
   )
   ```

3. 发起调用时，指定 `thread_id`：
   1. 第一次调用，告知 AI 一些信息

   ```Python
   from langchain.messages import HumanMessage

   # 设定thread_id，作为会话标识
   config = {"configurable": {"thread_id": "thread_1"}}

   # 第一次调用，告知AI我的信息
   response = agent.invoke(
       {"messages": [HumanMessage(content="你好，我叫虎哥，我最喜欢猫猫。")]},
       config # 调用时添加thread_id，区分不同会话
   )

   print(response)
   ```

   2. 第二次调用，询问 AI

   ```Python
   # 第二次调用，询问我的信息，这次带上thread_id，唤起记忆
   response = agent.invoke(
       {"messages": [HumanMessage(content="我最喜欢的动物是什么？")]},
       config # 调用时添加thread_id
   )

   print(response)
   ```

由于两次调用使用相同的 `thread_id`，被认定为同一次对话，LangChain 会在请求模型时携带历史对话的 Messages，模型就能根据历史消息正确回答：

```Python
{'messages': [HumanMessage(content='你好，我叫虎哥，我最喜欢猫猫。', additional_kwargs={}, response_metadata={}, id='986d4740-b0dd-4888-ae6a-3eb32454c272'), AIMessage(content='虎哥你好！很高兴认识你！🐯✨  \n喜欢猫猫的人一定都有颗温柔的心呢～你家里有养猫吗？还是喜欢云吸猫？如果聊起猫咪的话题，我可以陪你聊很久哦！😸', additional_kwargs={'refusal': None}, response_metadata={'token_usage': {'completion_tokens': 50, 'prompt_tokens': 15, 'total_tokens': 65, 'completion_tokens_details': None, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 0}, 'prompt_cache_hit_tokens': 0, 'prompt_cache_miss_tokens': 15}, 'model_provider': 'deepseek', 'model_name': 'deepseek-chat', 'system_fingerprint': 'fp_eaab8d114b_prod0820_fp8_kvcache', 'id': '55e64e65-82dc-4698-9a58-76bad566e953', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--019ca8cf-ee63-7c81-b5d0-69fdc73b1ae3-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 15, 'output_tokens': 50, 'total_tokens': 65, 'input_token_details': {'cache_read': 0}, 'output_token_details': {}}), HumanMessage(content='我最喜欢的动物是什么？', additional_kwargs={}, response_metadata={}, id='c8e7382d-3fa3-44b8-afc6-0ed965ad2abb'), AIMessage(content='根据我们之前的对话，你提到自己“最喜欢猫猫”，所以毫无疑问——你最喜欢的动物是**猫猫**！🐱❤️  \n\n需要聊聊猫咪的品种、趣事，或者分享猫片吗？我随时待命～（笑）', additional_kwargs={'refusal': None}, response_metadata={'token_usage': {'completion_tokens': 53, 'prompt_tokens': 74, 'total_tokens': 127, 'completion_tokens_details': None, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 64}, 'prompt_cache_hit_tokens': 64, 'prompt_cache_miss_tokens': 10}, 'model_provider': 'deepseek', 'model_name': 'deepseek-chat', 'system_fingerprint': 'fp_eaab8d114b_prod0820_fp8_kvcache', 'id': '10f6fec4-764c-49a7-bb9d-2fa45c08fbfb', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--019ca8d0-dfe3-7e43-8be2-bcf669aa95e1-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 74, 'output_tokens': 53, 'total_tokens': 127, 'input_token_details': {'cache_read': 64}, 'output_token_details': {}})]}
```

完整代码：

```Python
from langchain.messages import HumanMessage
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver

# 1.准备和加载环境变量
load_dotenv()

# 2.初始化模型
model = init_chat_model(
        "deepseek-v4-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

# 3.准备tools
tools = []

# 4.创建Agent，绑定model、tools、checkpointer
agent = create_agent(
    model=model,
    tools=tools, # 可省略
    checkpointer=InMemorySaver(),
)

# 5.调用
config = {"configurable": {"thread_id": "t1"}}

# 第一次调用，告知AI我的信息
response = agent.invoke(
    {"messages": [HumanMessage(content="你好，我叫虎哥，我最喜欢猫猫。")]},
    config # 调用时添加thread_id，区分不同会话
)

# 第二次调用，询问我的信息，这次带上thread_id，唤起记忆
response = agent.invoke(
    {"messages": [HumanMessage(content="我最喜欢的动物是什么？")]},
    config # 调用时添加thread_id
)

print(response)
```

注意：当前使用的 checkpointer 是基于内存的 `InMemorySaver`，LangChain 也提供了很多持久化存储的 checkpointer，例如：

- `SqlLiteSaver`：基于 sqlite 存储
- `PostgresSaver`：基于 Postgres 存储
- `CosmosDBSaver`：使用 Azure Cosmos DB 的实现

具体查看文档：https://docs.langchain.com/oss/python/langgraph/persistence#checkpointer-libraries

## 9. 拓展知识（了解）

### 9.1 自定义 MCP 服务

在公司内部，不同团队之间也可以把自己团队的服务开发成 MCP Server，供其它团队使用。自定义 MCP 最简单的方式是使用 FastMCP。

#### 9.1.1 创建简单的 MCP 服务器

首先安装依赖：

```Plain Text
uv add fastmcp
```

定义几个方法，利用 FastMCP 提供的装饰器即可：

- `@mcp.tool`：作为 MCP 中的工具
- `@mcp.resources`：返回 MCP 需要的 resources，类似拓展知识库
- `@mcp.prompt`：返回 MCP 预定义的 Prompt，预设的提示词

说明：MCP server 端不仅可以提供 tool，还可以提供 resource、prompt，但通常不太常用，一般只需要提供 tool 即可。

例如定义一个数学运算的 MCP 服务，写到单独的 py 文件（如 `math_mcp_server.py`）：

```Python
from fastmcp import FastMCP

# 初始化mcp
mcp = FastMCP("Math")


# mcp tools
@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers"""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers"""
    return a * b


@mcp.tool
def square_root(x: float) -> float:
    """Calculate the square root of a number"""
    return x ** 0.5


# 启动mcp服务，通信方式设置为stdio
if __name__ == "__main__":
    mcp.run(transport="stdio")
```

一个自定义 MCP server 就准备好了。由于采用 stdio 方式，文件写好放在那里即可，不需要启动，将来 MCP Client 会自己启动并加载为子进程。

#### 9.1.2 连接自定义 MCP 服务

由于自定义的 MCP 是本地 py 文件，启动的 Command 直接就是 python，而不是 npx 或 uvx：

```Python
import asyncio

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

# 1.准备和加载环境变量
load_dotenv()

# 2.定义工具
from langchain_mcp_adapters.client import MultiServerMCPClient

# 连接Time MCP服务器
client = MultiServerMCPClient(
    {
        "math": {
            "transport": "stdio",
            "command": "python",
            "args": ["math_mcp_server.py"]
        }
    }
)

async def run():
    # 注意MultiServerMCPClient是异步的，结果都是协程对象，需要await
    tools = await client.get_tools()

    # 3.创建Agent，绑定model和tools
    agent = create_agent(
        model=init_chat_model(
            "deepseek-v4-flash",
            extra_body={"thinking": {"type": "disabled"}}
        ),
        tools=tools
    )

    # 4.调用agent
    response = await agent.ainvoke({
        "messages": [HumanMessage("429和327的平方根的和是多少")]
    })

    for m in response['messages']:
        m.pretty_print()

asyncio.run(run())
```

### 9.2 记忆管理策略

会话记忆要保存会话历史，并在调用 LLM 时携带历史消息列表。当会话越来越长，历史消息可能超过 LLM 的上下文限制（例如 DeepSeek 上下文不能超过 128K）。

一旦会话历史超过上下文窗口，就会出现上下文丢失，导致丢失记忆。即便不丢失，太长的上下文容易让模型出现“注意力分散”问题，响应速度和回答质量会大大降低。

通常有以下几种手段：

![image.png](图片/Day05/image%204.png)

具体参考官网：https://docs.langchain.com/oss/python/langchain/short-term-memory#common-patterns

#### 9.2.1 修剪消息

修剪消息并不是真正删除消息，AgentState 中的消息列表依然完整，只是发送给 LLM 之前会进行修剪，只保留一部分消息。

具体示例参考：https://docs.langchain.com/oss/python/langchain/short-term-memory#trim-messages

#### 9.2.2 删除消息

删除消息与修剪不同：

- 修剪消息：只是从 State 中选取一部分消息发送给模型
- 删除消息：直接删除 State 中保存的消息，消息历史中不再存在

所以要谨慎使用。

具体参考：https://docs.langchain.com/oss/python/langchain/short-term-memory#delete-messages

#### 9.2.3 总结消息

不管是修剪还是删除，都会导致一部分消息丢失，从而丢失记忆。第三种策略是**总结消息（Summarize Messages）**：

- 首先，把历史消息利用大模型总结出摘要：

![image.png](图片/Day05/image%2011.png)

- 然后用摘要替换 state 中的消息：

![PixPin_2026-06-25_14-41-54.gif](图片/Day05/PixPin_2026-06-25_14-41-54.gif)

- 把压缩后的消息与最新的消息拼接在一起作为新的消息列表发送给大模型：

![PixPin_2026-06-25_14-43-28.gif](图片/Day05/PixPin_2026-06-25_14-43-28.gif)

这样既不会超出模型的上下文窗口限制，还能尽量保留所有的记忆。

LangChain 提供总结消息的默认实现：**SummarizationMiddleware**。

用法：

1. 初始化 `SummarizationMiddleware`：

   ```Python
   # 初始化中间件
   middleware = SummarizationMiddleware(
       model="deepseek-v4-flash",
       trigger=("messages", 3), #  触发时机，当消息数超过3时，进行总结
       keep=("messages", 1) #  保留的会话数，超过2条
   )
   ```

   参数说明（详细内容参考官网 [summarization](https://docs.langchain.com/oss/python/langchain/middleware/built-in#summarization)）：
   - `model`：会话摘要时要使用的模型
   - `trigger`：会话摘要的触发时机，有三种设置：
     - `fraction` (float)：模型上下文大小的比例（0-1）
     - `tokens` (int)：令牌数量
     - `messages` (int)：消息数量
   - `keep`：触发摘要后要保留的消息：
     - `fraction` (float)：保留消息占模型上下文大小的比例（0-1）
     - `tokens` (int)：保留消息的令牌数量
     - `messages` (int)：保留的消息数量

2. 创建 Agent，设置 `middleware`：

   ```Python
   # 创建agent
   agent = create_agent(
       model = "deepseek-v4-flash"
       middleware=[middleware],
   )
   ```

完整代码：

```Python
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import SummarizationMiddleware

# 1.准备和加载环境变量
load_dotenv()

# 2.初始化模型
model = init_chat_model(
        "deepseek-v4-flash",
        extra_body={"thinking": {"type": "disabled"}}
    )

# 3.准备tools
tools = []

# 4.初始化消息摘要中间件
middleware = SummarizationMiddleware(
    model=model,
    trigger=("messages", 6), #  触发时机，当消息数超过6时，进行总结
    keep=("messages", 1) #  保留的会话数
)

# 5.创建Agent，绑定model、tools、checkpointer、Middleware
agent = create_agent(
    model=model,
    tools=tools, # 可省略
    checkpointer=InMemorySaver(),
    middleware=[middleware]
)

config = {"configurable": {"thread_id": "t1"}}

# 6.调用Agent
# 制造长会话历史
agent.invoke({"messages": "你好，我是虎哥."}, config)
agent.invoke({"messages": "我最喜欢的运动是乒乓"}, config)
agent.invoke({"messages": "我最喜欢的动物是猫猫"}, config)

# 测试效果
final_response = agent.invoke({"messages": "你还记得我吗？"}, config)


for message in final_response["messages"]:
    message.pretty_print()
```

更多资源：

- [LangChain 官方文档 - Runtime](https://docs.langchain.com/oss/python/langchain/runtime)
- [LangChain 官方文档 - Long-term Memory](https://docs.langchain.com/oss/python/langchain/long-term-memory)
- [LangGraph Store 文档](https://langchain-ai.github.io/langgraph/concepts/store/)
