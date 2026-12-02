# FastAPI 路由参数是怎么来的

> 类型：设计细节讨论
> 日期：2026-11-17
> 一句话：FastAPI 启动时读签名建依赖树，请求时按参数类型和默认值分派取值来源，最后用 `func(**kwargs)` 调用；只有 `Depends` 能注入任意对象。
> 主技术: FastAPI
> 标签: FastAPI / Depends / Annotated / 依赖注入 / 生命周期
> 记录类型: 项目设计讨论
> 项目: hm-insurance
> 链: C01-01

## 问题与背景

从 `app/modules/chat/router.py` 的实际代码出发，回答三个问题：

```python
@router.post("")
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service),
):
    response = await service.chat_stream(user_id, request)
    return response
```

1. 为什么 `request` 和 `service` 不用我们自己传，FastAPI 就帮我们传了？
2. 它凭什么能传？
3. 什么值都能传吗？

## 结论：不是「帮你传参」，是「读签名、凑 kwargs、调用你」

FastAPI 在**注册路由那一刻**就用 `inspect.signature(chat)` 把签名读了一遍，为每个参数建立一条「取值规则」，存成一棵依赖树。请求进来后，它按这棵树把值取齐，凑成一个 dict，最后执行：

```python
await chat(request=..., user_id=..., service=...)
```

所以它并没有魔法——**它只是把你函数形参的名字当作 key，去填一个字典**。

因为签名分析发生在启动时，**类型写错或漏了 `Depends` 会在服务启动时就报错**，不会等线上某个请求才炸。这是声明式框架的收益。

## 三个参数分别从哪里取值

| 参数                                                 | FastAPI 依据什么判断             | 值从哪里来                               |
| :--------------------------------------------------- | :------------------------------- | :--------------------------------------- |
| `request: ChatRequest`                               | 类型是 Pydantic 模型 → 请求体    | JSON 反序列化并校验，失败自动 422        |
| `user_id: Annotated[int, Header(alias="x-user-id")]` | 标量 + Header 标记 → 请求头      | 读 `x-user-id`，转成 int，缺失或非法 422 |
| `service: ChatService = Depends(get_chat_service)`   | **默认值是 Depends 实例** → 依赖 | 调用 `get_chat_service()` 的返回值       |

第三行是关键：**FastAPI 看的是默认值**。默认值是 `Depends` 对象，就意味着「不要从 body 里找这个参数，去调这个函数」。

如果去掉 `= Depends(...)`，FastAPI 会把 `ChatService` 当成请求体里的一个字段去解析，运行时报 422。`Depends` 就是那个切换取值路径的标记。

## 那个「request」其实有两个，不要混

这是最容易产生歧义的地方：

| 名字          | 是什么                                                                    | 怎么注入                                         |
| :------------ | :------------------------------------------------------------------------ | :----------------------------------------------- |
| `Request`     | Starlette 的**原始请求对象**（headers / cookies / client / url / stream） | 特殊类型，FastAPI **直接注入**，不需要 `Depends` |
| `ChatRequest` | 项目自己定义的 **Pydantic 模型**（`thread_id` + `message`）               | 从**请求体 JSON** 解析出来                       |

`chat()` 里的 `request` 是第二种。要拿 client IP 或原始 header 时，才写 `request: Request`。

### 依赖函数里的 `request: Request` 找的是谁

`get_chat_service` 的 `request` 没写 `Depends`，FastAPI 仍然给了值——因为 **`Request` 是框架内建的特殊类型**（和 `Response`、`BackgroundTasks`、`WebSocket` 一样）。FastAPI 看到这个标注就知道：不查 query、不查 header、不查 body，直接把**当前请求上下文里的 Request 对象**塞进去。

所以「找的谁」的答案是：**Starlette 在这个请求进来时创建的那个 Request 实例**。它不是 FastAPI 新建的，也不是全局单例——**每个请求一个**。同一请求内凡是声明 `Request` 的地方，拿到的都是同一个对象。

两个 `request` 虽然同名，但来源和用途完全不同：

| 位置                 | 类型          | 来源                                     | 用途                           |
| :------------------- | :------------ | :--------------------------------------- | :----------------------------- |
| `chat()`             | `ChatRequest` | 从**请求体 JSON** 解析校验出的**新对象** | 拿 `thread_id`、`message`      |
| `get_chat_service()` | `Request`     | **原始 Request 对象本身**，直接注入      | 拿 `request.app`，进而取 agent |

一个是「从请求里加工出来的业务数据」，一个是「请求本身」，同名纯属巧合。

**为什么依赖函数非要这个 Request**：

```python
# app/modules/chat/dependencies.py（实际代码）
def get_chat_service(request: Request, session=Depends(get_session)):
    agent = request.app.state.agent        # ← 全靠这一句
    return ChatService(session, agent)
```

依赖函数没有 `app` 参数可声明，而 Agent 挂在 FastAPI 应用实例上（`main.py` 的 lifespan 里 `app.state.agent = init_insurance_agent(...)`）。**`request.app` 是依赖函数唯一能碰到 app 的入口**。资源链是：

```
HTTP 请求 → Starlette Request → request.app（应用单例）
                                  → app.state.agent（lifespan 创建，全局唯一）
                                  → 传给 ChatService
```

**为什么这里不写 `Depends(get_request)`**：特殊类型由框架直接注入，不走依赖工厂。`Depends` 只负责「调函数」；框架内建对象走的是另一条路。对比四个参数：

| 参数写法                               | 取值路径               |
| :------------------------------------- | :--------------------- |
| `request: ChatRequest`                 | 从 body 解析           |
| `user_id: Annotated[int, Header(...)]` | 从请求头取             |
| `service: ChatService = Depends(...)`  | 调工厂函数             |
| `request: Request`（依赖里的）         | 框架直接给当前请求对象 |

**一个容易踩的坑**：依赖函数里若把类型写成 `ChatRequest` 而不是 `Request`，FastAPI 会当成「这个依赖需要请求体字段」去解析 body，GET 请求或 body 结构对不上就直接报错。判断标准很简单——要「请求本身的信息」（headers / client / app / cookies）用 `Request`；要「客户端提交的业务数据」用自定义 Pydantic 模型。

## 不是什么都能传

合法来源就这几类，超出这个集合**启动时报 `FastAPIError`**：

- 特殊类型：`Request`、`Response`、`BackgroundTasks`、`WebSocket`、`HTTPConnection`
- Pydantic 模型 → 请求体
- 标量配合 `Query` / `Path` / `Header` / `Cookie` / `Form` / `File` / `Body` → 各自对应的请求位置
- `Depends(...)` → 任意对象
- 有默认值 → 未传参时用默认值

所以「什么都能传」的准确说法是：**只有 `Depends` 能注入任意对象，因为它提供的不是值，是工厂。**

## Depends 为什么能注入任意对象：递归 + 请求内缓存

关键在于**递归解析**。`get_chat_service` 自己也有参数，FastAPI 会继续分析它：

```python
# app/modules/chat/dependencies.py（实际代码）
def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    agent = request.app.state.agent
    return ChatService(session, agent)
```

解析顺序：

1. 先解析 `get_session`——它是 `yield` 依赖
2. 把 session 传给 `get_chat_service`，同时注入 `Request`
3. 得到 `ChatService` 实例，交给 `chat()`

两个细节：

- **同一请求内默认只执行一次**（`use_cache=True`），多个依赖都要求 session 也不会创建两次
- **`yield` 之后的代码在响应发出后执行**（由 `asyncexitstack` 管理），这是连接能正确归还的原因

## 生命周期分层：Agent 是单例，Session 是每请求新建

路由的 docstring 说「Router 不需要知道 Agent 保存在哪里」。这背后是一个重要区分：

| 对象    | 生命周期                                   | 依据                                             |
| :------ | :----------------------------------------- | :----------------------------------------------- |
| Agent   | **应用级单例**，启动时创建，放 `app.state` | 贵：持有 HTTP 连接池、模型客户端，不能每请求重建 |
| Session | **请求级**，`get_session()` 每次新建       | 有状态：事务与身份映射，绝不能跨请求共享         |

```python
# app/main.py lifespan（实际代码）
checkpointer = await init_checkpointer()
app.state.agent = init_insurance_agent(checkpointer)
yield
```

依赖注入把这层差异藏起来了——路由只知道「我要一个 `ChatService`」，不关心这两个东西分别由谁管理。

## 测试价值：dependency_overrides

这套写法最大的收益是不用改路由代码就能替换实现：

```python
app.dependency_overrides[get_chat_service] = lambda: FakeChatService()
```

注意覆盖范围：`dependency_overrides` 只能覆盖**依赖图上的节点**。如果业务层自己 `new` 了仓储（如老代码 `service.py:11`），覆盖不到——这正是《依赖注入与分层设计》那篇讨论的问题。

## 两个实用细节

**`Annotated` 比旧写法好**：`user_id: int = Header(alias="x-user-id")` 语义一样，但类型检查器只能看到默认值 `Header(...)`，看不到 `int`。`Annotated` 让静态检查看到 `int`、FastAPI 看到完整元数据。

**为什么必须写 `alias`**：默认规则是把参数名 `user_id` 转成 `user-id`，而前端传的是 `x-user-id`，两者对不上。HTTP 头本身大小写不敏感。

## 涉及文件

| 文件                               | 作用                                          |
| :--------------------------------- | :-------------------------------------------- |
| `app/modules/chat/router.py`       | 路由签名、三个参数的来源声明                  |
| `app/modules/chat/dependencies.py` | 组装函数，从 `app.state` 取 Agent             |
| `app/modules/chat/service.py`      | 业务层，只接收 session 与 agent，不碰 FastAPI |
| `app/modules/chat/schemas.py`      | `ChatRequest` 模型定义                        |
| `app/infra/database.py`            | `get_session` yield 依赖、引擎与连接池        |
| `app/main.py`                      | lifespan 里创建 Agent、注册路由               |

## 注意事项

- 本篇基于实际源码只读核对，未发请求、未运行测试；「去掉 Depends 会报 422」「启动时报 FastAPIError」属静态推断。
- 参数来源的完整规则在 FastAPI 的 `params.py` / `dependencies/utils.py`，本机版本 0.162.4。
- 配置顶层实例化的时机与副作用，见《pydantic-settings 配置加载机制》；`Annotated[int, Header(...)]` 在流式接口里的实际用法，见《SSE 流式对话机制》；身份为何选 Header 而非 Body，见《用户身份传递设计》。

## 与《依赖注入与分层设计》的分工

- 那篇讨论**边界**：组装代码该放哪、依赖方向、`app.dependency_overrides` 覆盖不到什么。
- 这篇讨论**机制**：签名怎么被解析、参数值从哪来、`Depends` 为什么能注入任意对象、生命周期谁管。

两篇合起来才是完整的 DI 图景：前者是「该怎么摆」，后者是「框架凭什么做得到」。
