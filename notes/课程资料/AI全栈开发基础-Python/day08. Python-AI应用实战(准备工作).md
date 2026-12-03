---
title: "day08. Python-AI应用实战(准备工作)"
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

# day08. Python-AI应用实战(准备工作)

## 1. 本节要点

- 通过《AI智能伴侣》项目巩固 Python 核心语法，理解 Web 应用的三大组成（前端 / 服务端 / 数据库）及 HTTP 协议基础。
- 掌握 IP、域名、端口的作用，理解 DNS 域名解析过程与默认端口号。
- 理解 HTTP 协议的请求 / 响应数据格式（请求行、请求头、请求体；响应行、响应头、响应体）。
- 通过 Apifox 与 Python 代码两种方式调用 DeepSeek API，理解 messages 结构与会话记忆（上下文拼接）实现。
- 使用 FastAPI 开发 API 接口，借助 Pydantic 模型约束数据格式，并通过 Swagger 文档调试。
- 理解同步 / 异步、进程 / 线程 / 协程与事件循环，掌握 FastAPI 异步编程（async / await）。

## 2. 项目概览：《AI智能伴侣》

在掌握 Python 核心语法后，本节通过一个小型项目《AI智能伴侣》对前面的知识进行巩固。项目部署后，在浏览器地址栏输入访问地址即可打开页面；这类可通过浏览器访问的网站称为 Web 网站 / Web 应用。

Web 网站由三个核心部分组成：

- **前端程序**：负责将数据以好看的样式呈现（界面展示）。
- **服务端程序**：负责业务逻辑的处理。
- **数据库**：负责数据的存储和管理。

![image.png](图片/day08/image%2039.png)

打开浏览器访问时，实际访问的是前端程序；前端程序发起请求访问服务端，服务端连接数据库进行操作，再把结果返回给服务端，服务端组装数据后返回前端，最终在前端界面以好看的样式展示。

![image.png](图片/day08/image%2024.png)

目前尚未学习数据库技术，项目数据可暂时存储在文件中（后续再学习数据库）。在本项目中还需要与 AI 大模型交互，因此服务端程序中还需基于 Python 代码调用 AI 大模型。

![image.png](图片/day08/image%2026.png)

前端请求服务端、服务端与 AI 大模型交互，采用的都是 **HTTP 协议**。

- **前端程序**：负责页面展示，由 HTML（结构）、CSS（表现）、JavaScript（动作）三部分组成，可直接用 Vibe Coding 完成。
- **服务端程序**：可基于 Python 的 Django、Flask 或 FastAPI 框架开发；企业项目中最流行的是 FastAPI，因此本节使用 FastAPI。

本节依次学习以下内容：网络协议（HTTP）、调用 DeepSeek、FastAPI 基础。

## 3. 网络协议（HTTP）

### 3.1 网络基础知识

网络指互联网（Internet），是由无数计算机网络设备连接形成的全球性网络基础设施。网络设备包括电脑、手机、平板、智能穿戴、车机等。

![image.png](图片/day08/image.png)

网络类似城市四通八达的道路，通过网络将各设备连接，即可实现不同设备间的数据传输。要定位某台设备并推送消息，需要用到 **IP 地址**。

#### 3.1.1 IP

![image.png](图片/day08/image%203.png)

IP 地址是设备在互联网中的唯一身份证，核心作用是定位网络中设备的位置，每一台联网设备都有专属且不重复的 IP。

**分类与格式**

![image.png](图片/day08/image%2033.png)

- **IPv4**
  - 由 32 位二进制组成，日常看到的是十进制四段格式，如：`132.12.86.125`
  - 每一段取值范围 `0~255`，四段组合构成完整 IP 地址
- **IPv6**
  - 由 128 位二进制组成，设计目的是解决 IPv4 地址资源不足的问题
  - 日常开发与上网优先接触的仍是 IPv4

**特殊 IP 地址**

`127.0.0.1`：本地回环地址（本机地址），代表当前电脑自身，本地开发调试高频使用。本机域名 `localhost` 与 `127.0.0.1` 作用完全一致，都可访问本机服务。

访问 `110.242.69.21` 时，请求会经过交换机最终定位到对应设备。

![image.png](图片/day08/image%2031.png)

IP 地址是一串数字，记忆困难。例如百度的 IP `110.242.69.21` 很难记，但访问百度时直接在地址栏输入 `www.baidu.com` 即可，无需输入 IP。

![image.png](图片/day08/image%2042.png)

`www.baidu.com` 就是百度网站的**域名**。

#### 3.1.2 域名

- **域名（Domain Name）**：由一串用点分隔的英文字母组成。IP 地址不便于记忆，因此设计出了域名，并通过 DNS（域名解析服务器）将域名与 IP 地址相互映射，便于记忆和访问。

![image.png](图片/day08/image%2046.png)

互联网上定位网络设备的只有 IP 地址。通过域名定位设备依赖 DNS：在浏览器输入 `www.baidu.com` 并回车后，首先访问 DNS，由 DNS 根据域名找到对应 IP（如 `110.242.69.21`），再据此找到服务器并访问其中的服务。

1. 浏览器地址栏输入 `www.baidu.com` 并回车，先访问 DNS，根据域名找到对应 IP 地址（如 `110.242.69.21`）。
2. 再根据 IP 地址 `110.242.69.21` 找到对应服务器并访问其中的服务。

一台服务器可部署多个应用（如百度搜索、百度网盘、百度地图、爱奇艺）。访问 `www.baidu.com` 时，如何确定访问的是其中哪个应用？这引出了**端口**的概念。

#### 3.1.3 端口

- **端口号（Port）**：整数，取值范围 `0~65535`，用于标识计算机设备中正在运行的程序。

![image.png](图片/day08/image%2049.png)

每台电脑上运行的程序都有自己的端口号。例如某服务器上：百度搜索端口 `443`、百度网盘端口 `10010`、爱奇艺端口 `9527`、百度地图端口 `8848`，同一台计算机上端口号不重复。通过端口号即可定位具体应用程序。

在浏览器地址栏输入 `www.baidu.com` 后，访问到的是哪个应用？地址栏中域名前面还有一个 `https`，即协议部分。

![image.png](图片/day08/image%201.png)

- HTTP 协议默认端口号为 `80`。
- HTTPS 协议默认端口号为 `443`。

通过端口 `443` 即可定位到 IP 为 `110.242.69.21` 的服务器上 `443` 端口对应的服务，即百度搜索服务。

**总结：**

- **IP**：唯一定位一台互联网上的设备（`127.0.0.1` 为本机地址）。
- **域名**：降低 IP 地址的书写与记忆成本（`localhost` 为本机域名）。
- **端口**：每个程序启动运行后都会占用一个端口（`0~65535`，HTTP 默认 `80`，HTTPS 默认 `443`）。

### 3.2 HTTP 协议

通过 IP 地址和端口号可定位互联网上某台设备的某个应用程序。但客户端与服务端之间数据以什么格式传输？例如浏览器向百度服务器发送请求，请求数据长什么样？服务端返回的响应数据又是什么格式？若没有统一规则，双方无法互相理解，通信无法进行。因此国际标准化组织制定了一套网络通信协议来规范数据传输格式。

众多网络协议中，Web 程序开发者最需掌握的是 **HTTP 协议**，它也是日常学习、工作、生活中使用最频繁的网络协议——浏览器访问网站、前端调用后端、调用 AI 大模型 API 接口，最终都使用 HTTP 协议。

#### 3.2.1 介绍

![image.png](图片/day08/image%202.png)

- **概念**：`H`yper `T`ext `T`ransfer `P`rotocol，超文本传输协议，规定了客户端和服务器之间数据传输的规则（只有请求与响应都遵循统一规则，服务端才能读懂客户端请求，客户端才能解析服务端响应）。

HTTP 是互联网上应用最广泛的网络协议，要求浏览器向服务器发送请求数据、服务器向浏览器发送响应数据时，都必须按固定格式传输。

想知道 HTTP 协议的数据传输格式，可打开浏览器按 `F12` 打开开发者工具，点击 `Network（网络）` 查看。

![image.png](图片/day08/image%2012.png)

浏览器向服务器请求时，服务器按固定格式解析：

![image.png](图片/day08/image%2014.png)

服务器向浏览器响应时，浏览器按固定格式解析：

![image.png](图片/day08/image%2045.png)

学习 HTTP 协议，就是学习请求和响应数据的具体格式。

#### 3.2.2 特点

- **基于文本的协议**：请求和响应的协议内容为文本格式，底层通过 TCP 协议传输，稳定性强。
  - TCP 是一种面向连接的（建立连接前需三次握手）、可靠的、基于字节流的传输层通信协议，数据传输更安全。
- **基于请求-响应模型**：一次请求对应一次响应，必须由客户端先发起请求，服务端才返回响应。
  - 请求和响应一一对应，没有请求就没有响应。
- **无状态**：服务端不会记忆与客户端的历史交互信息，每次请求-响应都是独立的。
  - 缺点：多次请求间不能共享数据。
  - 优点：速度快。

HTTP 协议分为请求协议和响应协议。

#### 3.2.3 请求数据格式

- **请求协议**：浏览器将数据以请求格式发送到服务器，包括 **请求行、请求头、请求体**。
- **请求协议组成**：

![image.png](图片/day08/image%2023.png)

- **请求行（图中黄色部分）**：请求数据的第一行，包含本次请求的方式、资源路径、协议。
  - **请求方式**：常见的有 GET、POST。
    - GET：请求参数在请求行中，没有请求体（如 `/api/courses?name=Python&status=1`，`?` 之后的 `name=Python&status=1` 即请求参数，`name`、`status` 是参数名，`Python`、`1` 是参数值，形式为 `key=value&key=value`）。GET 请求参数大小在浏览器中有限制。
    - POST：请求参数在请求体中（请求协议的第三部分），POST 请求大小无限制。
  - **资源路径**：如 `/api/courses`，不含协议、IP、端口部分，也称 URI（统一资源定位符）。
- **请求头（图中绿色部分）**：从第二行开始，格式为 `key: value`。

HTTP 是无状态协议，因此在请求头中设置浏览器自身信息和期望的响应形式，服务器收到后即可知道是谁、想干什么。

| 请求头          | 含义                                                                                                            |
| --------------- | --------------------------------------------------------------------------------------------------------------- |
| Host            | 表示请求的主机名                                                                                                |
| User-Agent      | 浏览器版本。如 Chrome 标识类似 `Mozilla/5.0 ...Chrome/79`，IE 标识类似 `Mozilla/5.0 (Windows NT ...)like Gecko` |
| Accept          | 表示浏览器能接收的资源类型，如 `text/*`、`image/*` 或 `*/*` 表示所有                                            |
| Accept-Language | 表示浏览器偏好的语言，服务器可据此返回不同语言的网页                                                            |
| Accept-Encoding | 表示浏览器支持的压缩类型，如 gzip、deflate 等                                                                   |
| Content-Type    | 请求主体的数据类型                                                                                              |
| Content-Length  | 数据主体的大小（单位：字节）                                                                                    |

- **请求体（图中蓝色部分）**：存储请求参数。
  - GET 请求参数在请求行中，无需设置请求体。
  - 请求体与请求头之间用空行隔开（用于标记请求头结束）。

#### 3.2.4 响应数据格式

- **响应协议**：服务器将数据以响应格式返回给浏览器，包括 **响应行、响应头、响应体**。
- **响应协议组成**：

![image.png](图片/day08/image%2037.png)

- **响应行（图中黄色部分）**：响应数据的第一行，由 `协议及版本`、`响应状态码`、`状态码描述` 组成。
  - 协议/版本：`HTTP/1.1`
  - 响应状态码：`200`
    - 200：客户端请求成功
    - 400：请求参数错误
    - 404：请求资源不存在（URL 输入有误，或网站资源被删除）
    - 500：服务器发生不可预期的错误
  - 状态码描述：`OK`
- **响应头（图中绿色部分）**：从响应数据的第二行开始，格式为 `key: value`。
  - HTTP 是无状态协议，可在请求头和响应头中设置信息与期望动作，对方收到后即可知道你是谁、想干什么。
  - 常见响应头：
    - `Content-Type`：响应内容的类型，如 `text/html`、`image/jpeg`
    - `Content-Length`：响应内容的长度（字节数）
    - `Content-Encoding`：响应压缩算法，如 gzip
    - `Cache-Control`：指示客户端如何缓存，如 `max-age=300` 表示最多缓存 300 秒
    - `Set-Cookie`：告诉浏览器为当前页面所在域设置 cookie
- **响应体（图中蓝色部分）**：响应数据的最后一部分，存储响应的数据。
  - 响应体与响应头之间用空行隔开（用于标记响应头结束）。

## 4. 调用 DeepSeek

此前使用大模型是在网页对话产品、编程工具或 Coze 这类智能体平台中。而在《AI智能伴侣》项目中接入 AI 大模型，需要使用 Python 代码来调用，本节采用国内顶尖模型 DeepSeek。

DeepSeek 官方提供了对应的 API 接口，直接基于官方接口访问即可。

- 文档地址：https://api-docs.deepseek.com/zh-cn/

![image.png](图片/day08/image%2022.png)

从官方文档可见，调用 DeepSeek 的 API 接口信息如下：

- **URL**：https://api.deepseek.com/chat/completions
- **方式**：POST
- **请求头**：
  - `Content-Type: application/json`
  - `Authorization: Bearer ${DEEPSEEK_API_KEY}`
- **请求体**：

```JSON
{
    "model": "deepseek-v4-pro",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"}
    ],
    "thinking": {"type": "enabled"},
    "reasoning_effort": "high",
    "stream": false
}
```

下面先基于 Apifox 这样的接口测试工具演示如何调用 DeepSeek API，再基于 Python 代码调用。

### 4.1 Apifox 调用测试

#### 4.1.1 Apifox

- **Apifox**：一款 API 设计、开发、测试的一体化协作平台，是项目开发中进行 API 接口测试的神器。
- **官方**：https://apifox.com/

![image.png](图片/day08/image%2015.png)

- **安装**：双击安装包后，正常下一步安装即可。
- **登录**：可用微信扫码登录，这样测试的接口信息与账户绑定。
- **创建项目**：点击「+新建项目」按钮创建一个新项目。

![image.png](图片/day08/image%2016.png)

![image.png](图片/day08/image%2020.png)

Apifox 基础准备工作完成，接下来用它测试 DeepSeek 官方开放的 API 接口。

![image.png](图片/day08/image%2034.png)

#### 4.1.2 调用测试

点击 **「⚡️快捷请求」**，输入接口相关信息即可测试。

- 选择请求方式，填写请求 URL 地址、请求头信息。

![image.png](图片/day08/image%2048.png)

- 填写请求体数据。

![image.png](图片/day08/image%2025.png)

信息填写完毕后，直接点击 **「发送」** 按钮发送请求，即可获取 DeepSeek 响应结果。

- **请求参数解读：**
  - **`model`**：使用的模型名称。`deepseek-v4-pro`（全能旗舰版，更聪明更强大）；`deepseek-v4-flash`（极速轻量版，更快更便宜）。
  - **`messages`**：与 AI 大模型交互的消息，是一个列表，列表中是一条条消息，按角色 `role` 常分为三类：
    - `system`：系统提示词，给大模型设定人设、角色。
    - `user`：用户提示词，用户发送给大模型的消息。
    - `assistant`：大模型返回的消息。
  - **`thinking`**：思考模式与非思考模式的切换；设为 `enabled` 使用思考模式，设为 `disabled` 使用非思考模式。
  - **`reasoning_effort`**：控制模型推理强度。普通请求默认 `high`；复杂 Agent 类请求自动设为 `max`。
  - **`stream`**：是否流式输出，`true` 为流式输出，`false` 为非流式输出。

上述参数中只有 `model`、`messages` 是必须的，其他都是可选的。参数具体含义参照官方文档 https://api-docs.deepseek.com/zh-cn/api/create-chat-completion

只指定必填参数 `model`、`messages`，依然可以正常访问。

![image.png](图片/day08/image%2010.png)

默认开启思考模式，响应中的 `reasoning_content` 即思考过程。若不需要思考过程，可再增加参数 **`thinking`** 并设为 `disabled`。

![image.png](图片/day08/image%207.png)

此时响应数据中只有内容数据，没有思考过程。

若希望响应呈现流式输出效果，将参数 `stream` 设为 `true` 即可。

![未命名项目.gif](图片/day08/未命名项目.gif)

此时大模型响应数据会一个字 / 词地流式返回。

#### 4.1.3 会话记忆

与 AI 大模型交互时，第一次问「我有12个苹果，平均分给4个人，怎么均分？」，AI 能清楚理解意图并解答。

![image.png](图片/day08/image%2030.png)

紧接着再问「那两个人呢？」，AI 并不知道意图，开始胡言乱语。

![image.png](图片/day08/image%2044.png)

这是因为 DeepSeek 这类大模型没有记忆能力，服务端不会记录用户请求的上下文。若要让大模型具备一定会话记忆，需在用户每次请求时，将之前所有对话历史拼接好再传递给大模型。

**详细说明参照官方文档：** https://api-docs.deepseek.com/zh-cn/guides/multi_round_chat

![image.png](图片/day08/image%2032.png)

解决会话记忆最直接的方式是让会话历史滚雪球。例如：

- 第一次交互消息：

```JSON
"messages": [
   { "role": "system", "content": "你是一名可爱的AI助手, 你的名字叫小甜甜, 请以亲切、可爱语气来回答用户的问题" },
   { "role": "user", "content": "12个苹果,3个人怎么均分" }
]
```

大模型响应：`嘻嘻，12个苹果分给3个人，每个人可以分到 4个苹果哦～ 算式是：12 ÷ 3 = 4`。下一次交互时，需将大模型响应内容拼接进 messages 列表，再一并交给大模型。

- 第二次消息：

```JSON
"messages": [
   { "role": "system", "content": "你是一名可爱的AI助手, 你的名字叫小甜甜, 请以亲切、可爱语气来回答用户的问题" },
   { "role": "user", "content": "12个苹果,3个人怎么均分?" },
   { "role": "assistant", "content": "嘻嘻，12个苹果分给3个人，每个人可以分到 **4个苹果** 哦～ 算式是：12 ÷ 3 = 4"},
   { "role": "user", "content": "那2个人呢?" }
]
```

大模型响应：`哎呀，如果是2个人的话，每个人可以分到 6个苹果 呢～ 算式是：12 ÷ 2 = 6`。下一次交互时，将响应内容拼接进 messages 列表，再一并交给大模型。

- 第三次消息：

```JSON
"messages": [
   { "role": "system", "content": "你是一名可爱的AI助手, 你的名字叫小甜甜, 请以亲切、可爱语气来回答用户的问题" },
   { "role": "user", "content": "12个苹果,3个人怎么均分?" },
   { "role": "assistant", "content": "嘻嘻，12个苹果分给3个人，每个人可以分到 **4个苹果** 哦～ 算式是：12 ÷ 3 = 4"},
   { "role": "user", "content": "那2个人呢?" },
   { "role": "assistant", "content": "哎呀，如果是2个人的话，每个人可以分到 **6个苹果** 呢～ 算式是：12 ÷ 2 = 6 "},
   { "role": "user", "content": "那4个人呢?" }
]
```

这样就解决了会话记忆问题。

- 这是大模型 API 会话记忆最基础、最通用的原生方案，行业内统称 **上下文拼接（Full Context）**，绝大多数标准 OpenAI 格式接口（DeepSeek、通义、文心、讯飞等）都适用。
- **优点**：不需要其他组件（数据库、向量库、缓存等）、全平台兼容、效果稳定。
- **缺点**：上下文无限膨胀（耗 Token）、存在模型最大 Token 限制、长对话冗余。
- **优化方案**：
  - 滑动窗口 / 截断历史：只保留最近 N 轮对话，超出则删掉最早记录，控制整体 Token 数量。
  - 压缩上下文：轮次多了之后，把早期对话总结成一段简短文本，替换原始长历史。
  - RAG 检索增强 + 会话记忆：结合向量数据库，只把当前问题相关的历史内容喂给模型，彻底解决长对话、长文档场景。

### 4.2 代码调用测试

#### 4.2.1 准备工作

通过 FastAPI 调用 DeepSeek 测试后，已大致清楚与大模型交互的参数含义、参数结构，以及会话记忆的解决方式。接下来讲解基于 Python 代码如何调用 DeepSeek。

- 官方文档：https://api-docs.deepseek.com/zh-cn/

![image.png](图片/day08/image%205.png)

官方 Python 样例代码中用到了 `openai` 这个库。它不是 Python 官方标准库，是第三方库，使用前需先安装。可通过 Python 官方的 **pip** 工具（效率低）安装，也可使用 **uv**（效率高，推荐）安装。

- **pip**：Python 官方提供的包管理工具，提供查找、下载、安装、卸载 Python 包等功能。
- **uv**：替代 pip、效率更高、功能更强的 Python 包和项目管理工具（兼容 pip）。

例如要在项目中使用 `openai` 库，可用命令 `pip install openai` 或 `uv add openai`。

![image.png](图片/day08/image%2027.png)

命令执行后会自动访问 Python 官方仓库 PyPI，从仓库下载 openai 依赖库到本地，此过程需要联网。

- **PyPI**：Python Package Index，由 Python 官方和社区共同维护的 Python 第三方软件包官方仓库。

点击 PyCharm 左侧的终端标识，打开命令行终端，输入命令 `uv add openai`，回车后自动下载安装依赖库 `openai`。

![image.png](图片/day08/image%2043.png)

安装第三方依赖库命令：

- 安装软件包（最新版本）：`uv add openai`
- 安装软件包（指定版本）：`uv add openai=2.13.0`
- 卸载软件包：`uv remove openai`

#### 4.2.2 编写代码测试

代码无需自己手写，直接从官方复制后改造即可。新建文件「DeepSeek调用测试.py」：

```Python
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[
        {"role": "system", "content": "你是一名温柔可爱的AI助理, 请以温柔可爱的语气回答用户的问题"},
        {"role": "user", "content": "你是谁?"},
    ],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

print(response.choices[0].message.content)
```

**注意**：官方样例代码中没有将 `api_key` 直接写死在代码中，因为 api_key 是账号秘钥，写在代码中极易泄露，一旦泄露可能引起经济损失。这类数据非常敏感，建议保存在本地环境变量中，代码中直接获取本地环境变量的值即可，该环境变量名为 `DEEPSEEK_API_KEY`。

![image.png](图片/day08/image%2021.png)

**注意**：若环境变量是新配置的，需关闭 PyCharm 重新打开才会生效。

## 5. FastAPI 基础

### 5.1 入门程序

#### 5.1.1 介绍

- FastAPI 是一个现代、快速、高性能的 Web 框架，用于基于标准 Python 类型提示构建 API 接口服务。
- 官网：[https://fastapi.org.cn](https://fastapi.org.cn/)

![image.png](图片/day08/image%2050.png)

**API 接口**：应用程序编程接口（Application Programming Interface），即程序对外提供的功能入口，供他人调用（如 [天气查询的 API 接口](https://api.open-meteo.com/v1/forecast?latitude=40.060303&longitude=116.343387&current_weather=true&timezone=Asia/Shanghai)）。最常见的 API 接口就是对外提供一个 URL 地址，通过该 URL 即可访问对应服务。例如上面的天气查询接口，访问地址为 `https://api.open-meteo.com/v1/forecast?latitude=40.060303&longitude=116.343387&current_weather=true&timezone=Asia/Shanghai`，即可查询指定地区天气。

![image.png](图片/day08/image%2035.png)

本节学习的不是如何调用别人提供的 API 接口，而是如何开发一个 API 接口服务供别人调用。

![image.png](图片/day08/image%2011.png)

FastAPI 是一个 Web 框架，通过它可快速开发出一个个 API 接口服务，开发好后别人只需知道访问地址即可调用，例如在别的系统中、浏览器端、前端程序中直接调用。

#### 5.1.2 入门程序

- **需求**：开发一个 API 接口，访问路径为 `http://localhost:8000/users`，用于查询所有用户信息。
- **步骤**：
  1. 安装 `fastapi` 库（`uv add fastapi uvicorn`）

  ![image.png](图片/day08/image%209.png)

  **uvicorn**：专门为现代 Python Web 框架（FastAPI、Starlette）设计的高性能服务器。
  2. 导入 FastAPI，创建 FastAPI 实例对象。
  3. 创建路径操作函数，添加装饰器（`@app.get("/")`），绑定函数与路径的关系。

  ```Python
  from fastapi import FastAPI

  # 创建FastAPI实例
  app = FastAPI()

  # 定义路由
  @app.get("/")
  def read_root():
      print("访问了根路由")
      return {"message": "Hello, World!"}

  # 定义路由
  @app.get("/users")
  def get_users():
      print("获取用户列表...")
      return [
          {"id": 1, "name": "Alice", "age": 18},
          {"id": 2, "name": "Bob", "age": 20},
          {"id": 3, "name": "Charlie", "age": 25}
      ]
  ```

  **`@app.get("/users")`**
  - `@` 写法在 Python 中叫装饰器，能在不修改原函数代码的前提下给函数动态添加额外功能。
  - 当前这个装饰器用于绑定函数与访问路径（`app` 指 FastAPI 实例名，`get` 指请求方式）。
  4. 运行 FastAPI 服务：`uvicorn 模块名:实例名 --reload`，当前项目运行命令为 `uvicorn FastAPI-Demo:app --reload`。

  ![image.png](图片/day08/image%2041.png)

每次通过命令行输入命令启动项目较麻烦。也可直接在 Python 代码中启动 FastAPI 项目，只需增加如下代码，即可将 FastAPI 部署到 uvicorn 服务器并运行：

```Python
# 运行FastAPI应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

最终可直接右键运行该项目【推荐】。

![image.png](图片/day08/image%208.png)

之后打开浏览器进行访问测试。

![image.png](图片/day08/image%2028.png)

![image.png](图片/day08/image%2047.png)

完成入门程序代码如下：

```Python
from fastapi import FastAPI

# 创建FastAPI实例
app = FastAPI()

# 定义路由
@app.get("/")
def read_root():
    print("访问了根路由")
    return {"message": "Hello, World!"}

# 定义路由
@app.get("/users")
def get_users():
    print("获取用户列表...")
    return [
        {"id": 1, "name": "Alice", "age": 18},
        {"id": 2, "name": "Bob", "age": 20},
        {"id": 3, "name": "Charlie", "age": 25}
    ]


# 运行FastAPI应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

入门程序中通常直接用字典封装每个用户的信息，再将多个字典放入列表——这样写简单直接，没有问题。

但在实际项目开发中，往往涉及多个相关 API 接口，如查询所有用户、查询单个用户、修改用户、删除用户、添加用户等。若所有接口都继续用字典传递和操作数据，项目会变得难以维护，因为字典的 key 可随意定义，缺乏结构约束，容易出现字段名不一致、拼写错误、错传、漏传等情况。

因此，当项目涉及核心实体且需考虑后期复用和维护时，建议采用面向对象思想，将数据封装到对象中。在 FastAPI 中，官方推荐的方式是使用 **Pydantic 模型** 进行数据封装（用 Pydantic 模型约束数据格式，让 FastAPI 自动校验）。

### 5.2 Pydantic 模型

#### 5.2.1 Pydantic 模型定义

**Pydantic** 是一个 Python 数据验证库，将数据结构定义为带属性的类，每个属性指定一个类型；创建类的实例时，Pydantic 会自动进行数据验证、转换、序列化和反序列化，广泛用于 FastAPI 等框架以确保数据类型安全和数据完整性。

定义 Pydantic 模型（继承 `BaseModel` 父类），再在其中基于类型注解定义一个个属性。

```Python
from fastapi import FastAPI
from pydantic import BaseModel

# 创建FastAPI实例
app = FastAPI()

# 定义Pydantic模型
class User(BaseModel):
    id: int
    name: str
    age: int

# 定义路由
@app.get("/users")
def get_users():
    print("获取用户列表...")
    return [
        User(id=1, name="Alice", age=18),
        User(id=2, name="Bob", age=20),
        User(id=3, name="Charlie", age=25)
    ]


# 运行FastAPI应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**注意：**

- Pydantic 模型创建对象时必须基于 **关键字参数** 形式传递，使代码更易读、易维护。
- Pydantic 模型继承 `BaseModel` 后，继承的 `__init__` 方法中属性要求以关键字形式传递。

**提示：**

一旦基于 Pydantic 模型封装数据，FastAPI 会自动对封装的数据进行 **校验、转换**，校验参数值是否符合模型定义的类型。

若某属性可有可无，可为其设置默认值：

```Python
# 定义Pydantic模型
class User(BaseModel):
    id: int
    name: str
    age: int | None = None        # 设置默认值, 在构建对象时, 该属性就可以不传递了;
```

#### 5.2.2 Swagger 接口文档

FastAPI 默认提供 API 接口文档，项目启动后访问 `http://localhost:8000/docs` 即可查看，并可直接在该文档中进行接口测试（**Try it out**）。

![image.png](图片/day08/image%2040.png)

若想让生成的接口文档信息更详细，可在定义 API 接口时加上接口描述信息，例如：

```Python
from fastapi import FastAPI
from pydantic import BaseModel

# 创建FastAPI实例
app = FastAPI(title="FastAPI入门", description="FastAPI入门程序演示", version="1.0.0")


# 定义Pydantic模型
class User(BaseModel):
    id: int
    name: str
    age: int


# 定义路由
@app.get("/users", summary="获取用户列表", response_model=list[User])
def get_users():
    print("获取用户列表...")
    return [
        User(id=1, name="Alice", age=18),
        User(id=2, name="Bob", age=20),
        User(id=3, name="Charlie", age=25)
    ]


# 运行FastAPI应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

再次访问接口文档，即可看到项目描述和每个接口的详细描述。

![image.png](图片/day08/image%204.png)

### 5.3 异步编程

#### 5.3.1 同步与异步

**同步（Synchronous）**：做完一件事再开始做下一件，若前一件未完成就需等待。特点：阻塞、等待、串行。

以餐厅为例：一桌客人扫码点餐，后厨订单打印机显示菜品（蒸生蚝、清蒸鲈鱼、酱排骨、炖牛腩、番茄炒蛋、白灼生菜、米饭）。若是 **同步** 操作，厨师一个菜一个菜地做，第一个做完再做第二个。

![image.png](图片/day08/image%2018.png)

- 第一个菜蒸生蚝，处理完毕放蒸锅蒸 15 分钟，厨师等待 15 分钟做完再做下一道。
- 第二个菜清蒸鲈鱼，同理蒸 15 分钟，厨师等待。

这就是同步操作，最大特点：**阻塞、等待、串行**，性能较低，不能充分利用资源。

**异步（Asynchronous）**：发起一件事后直接继续做其他事，无需原地等待。特点：非阻塞、不等待、并行。

![image.png](图片/day08/image%2038.png)

若是 **异步** 操作，厨师先把生蚝、鲈鱼、酱排骨准备好放蒸锅蒸（约 15 分钟），但此时厨师并不等待，紧接着做其他菜品（如准备牛腩放砂锅炖约 1 小时），也不等待，继续做其他菜，同时关注蒸锅和砂锅是否时间到，好了就先上菜。整个过程中厨师不等待，而是继续做其他事。

异步操作最大特点：**非阻塞、不等待、并发**，性能较高，可充分利用资源。

#### 5.3.2 计算机世界

用餐厅例子理解了同步与异步，回到计算机世界，操作系统通过 **进程、线程、协程** 实现异步、充分利用资源。

若电脑只能同步执行任务：打开百度网盘下载 → CPU 必须等下载完成；下载期间点开微信 → 没反应；想同时听歌、写文档、聊微信 → 不可能。这就像只会对一道菜一道菜做的厨师，效率极低。实际上操作系统通过 **进程** 和 **线程** 实现任务并发执行。

**进程**：每个运行的程序（微信、Chrome、百度网盘）就是一个进程，操作系统给每个进程分配独立内存等资源。

![image.png](图片/day08/image%2017.png)

打开任务管理器即可看到系统中的所有进程。

![image.png](图片/day08/image%2013.png)

每个进程包含一个或多个线程，这些线程在操作系统的调度下轮流获得 CPU 执行时间（时间片），即通常说的并发执行。

**线程**：每个进程内部可包含多个线程，线程才是真正干活的最小单位。如 Chrome 浏览器，一个线程渲染网页，一个线程下载文件，一个线程播放视频——它们可 **同时** 进行。

![image.png](图片/day08/image%2029.png)

这就是操作系统层面的 **多线程并发**，相当于餐厅雇了多个厨师同时做不同菜。但多线程也有局限：

- 创建线程开销较大（雇新厨师成本高）。
- 线程太多会导致操作系统频繁切换，反而变慢。
- 有些任务不需要真正并行，只需「遇到等待时去做别的事」。

于是更轻量的方案诞生了——**协程**。

**协程**：线程里的更小单位，是一种可在执行过程中暂停并让出控制权、稍后再从暂停处继续执行的轻量级程序组件，常用于异步编程。它是一种用户态的轻量级异步任务，多个协程可在同一线程中协作式调度，遇到 I/O 等待时主动让出控制权。

协程中有一个重要的调度器 `Event Loop`（事件循环），像一个永不停歇的调度员，负责从任务队列取出协程任务执行。若协程中有较耗时的 I/O 操作（网络请求、文件读写），程序不会在此等待，`Event Loop` 会直接去执行下一个协程任务，等挂起的协程任务完成这步操作后，再回来执行后续操作。

![image.png](图片/day08/image%2019.png)

协程特点：遇到等待（网络请求、文件读写）时主动「让出」控制权，CPU 立刻去执行其他协程，等待结束再回来继续执行，从而极致地充分利用 CPU 计算资源。

`Event Loop` 如何知道哪步是耗时 I/O 操作？这需在编程时自行指定。在 Python 中，用 `async def` 定义协程函数，用 `await` 标识该操作是耗时 I/O 操作，需要让出控制权等待结果。

#### 5.3.3 异步编程

- FastAPI 原生支持异步编程，开发者只需用 `async def` 定义路径操作函数，并配合 `await` 关键字调用异步操作，即可实现高性能的异步请求处理。

```Python
import asyncio
import time
from fastapi import FastAPI

# 创建FastAPI实例
app = FastAPI(title="异步编程演示")

# 同步操作演示
def mock_io_task():
    print("开始查询数据...")

    time.sleep(3)  # 固定等待3秒

    print("数据查询完成...")

@app.get("/sync_demo")
def sync_handle():
    t1 = time.time()    # 获取当前时间

    # 执行3次任务，依次等待
    mock_io_task()
    mock_io_task()
    mock_io_task()

    t2 = time.time()    # 获取当前时间
    cost = round(t2 - t1, 2)
    return {"模式":"同步串行", "执行耗时(秒)": cost}



# 异步操作演示
async def mock_async_task2():
    print("开始查询数据...")
    await asyncio.sleep(3)
    print("数据查询完成...")


@app.get("/async_demo")
async def async_handle2():
    t1 = time.time()         # 获取当前时间

    # 一次性调度3个任务 同时启动这3个任务，并发执行，等所有任务都完成后，再继续往下执行
    await asyncio.gather(
        mock_async_task2(),
        mock_async_task2(),
        mock_async_task2()
    )

    t2 = time.time()        # 获取当前时间
    cost = round(t2 - t1, 2)
    return {"模式":"异步并发", "执行耗时(秒)": cost}



# 启动FastAPI服务器
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

上述代码定义了两个 API 接口，一个是同步操作，一个是异步操作，请求地址分别为：

- 同步操作：`http://localhost:8000/sync_demo`
- 异步操作：`http://localhost:8000/async_demo`

执行任务逻辑一致，但执行耗时差别很大。

![image.png](图片/day08/image%2036.png)

![image.png](图片/day08/image%206.png)

**注意：** `async` 修饰的函数称为协程函数（返回协程对象），`await` 的作用是暂停当前协程（挂起），交出控制权给事件循环。

**注意：** `await` 后面的语句不能是任意内容，必须是可等待对象（协程 / 任务），且 `await` 所在的函数必须被 `async` 修饰。
