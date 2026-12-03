---
title: "Day11.优化保险顾问Agent"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "RAG"
  - "Agent"
  - "Python"
outline: [2, 4]
---

# Day11.优化保险顾问Agent

## 1. 本节要点

- 用 LangGraph 的 Node / Edge / State 思想重构保险顾问 Agent，由统一编排者（Orchestrator）按意图路由到不同工作流。
- 主 Graph 只负责意图识别与编排，闲聊、保险顾问等子 Agent 以子图方式接入，并共享父图的 Checkpointer。
- 意图识别采用「正则寒暄匹配 + LLM 结构化输出（RouteResult）」双层实现，并保留 fallback 兜底。
- 闲聊子图负责开放式对话并统计轮次、引导回业务；子图消息流需通过 `stream.subgraphs` 或自定义 stream 处理才能统一输出。
- 引用溯源信息需手动写入主 Graph 的 State 才能持久化；保险方案保存通过 `interrupt()` 交用户确认。

## 2. LangGraph 设计思路（Thinking in LangGraph）

开发一个 LangGraph 的 Agent，必须以 LangGraph 的思维来思考、分析业务。LangGraph 的组成包括：

- **Node**：节点
- **Edge**：边，连接节点
- **State**：数据

Node 和 Edge 取决于业务流程：你需要梳理业务流程，按照业务边界划分职责，形成一个个 Node，再按业务流程顺序定义节点的执行顺序，这就是 Edge。只要分析清楚了业务流程，Node 和 Edge 就确定了。

### 2.1 业务流程分析

保险智能客服的职责很多，包括：

| 能力         | 说明                                                                    |
| ------------ | ----------------------------------------------------------------------- |
| 闲聊         | 用户与 AI 顾问聊天，但最终要引导到保险产品上                            |
| 产品咨询     | 用户与 AI 顾问对话，询问保险产品信息，了解产品                          |
| 保险组合推荐 | AI 根据用户年龄、预算、职业和需求，不断与用户沟通，最终确定保险组合方案 |
| 产品投保     | 用户从方案中的某个产品进入传统投保流程，逐步完成投保演示                |
| 理赔咨询     | AI 查询用户保单、解释条款、说明理赔流程、查询理赔进度                   |
| 人工         | 一些复杂问题最终还是要由人工来解决                                      |

以上每一种功能对应的工作流都不同，每个流程都很复杂，理论上都应该由独立的智能体来完成。因此，当用户请求进入 agent-service 时，需要先判断用户意图，再交给不同的工作流去处理。

### 2.2 Graph 结构

由于保险客服的职责比较多，把所有功能全都写入一个 Agent 不太现实，所以要把职责划分清楚，再由一个统一的编排者（**Orchestrator**）来分配工作给不同的工作流。

为了降低复杂度，可以把职责简化为五类：

- 闲聊
- 保险方案咨询和推荐
- 理赔咨询
- 人工
- fallback

主 Graph 的节点包括：

- **Route**：意图识别路由节点
- **RecommendationPlan**：保险方案推荐节点
- **Claim**：理赔咨询节点
- **ChitChat**：闲聊节点
- **human_handoff**：转人工
- **fallback**：意图无法识别的节点

这些业务节点既可以是普通函数，也可以是 LangChain Agent 或 LangGraph 子图。本项目先接入闲聊和保险顾问两个子 Agent，理赔 Agent 留作作业。

### 2.3 State 设计

State 包含的内容通常是 Agent 工作过程中的任务状态。

对于父 Graph 来说，记录整个 Graph 的**历史消息**是必须的，然后其核心任务是**意图识别**，而意图识别还需要知道上一轮激活的工作流是哪一个。因此，父 Graph 至少需要这些信息：

- `messages`：跨工作流共享的会话消息
- `previous_workflow`：上一轮对话的工作流（前置工作流）
- `active_workflow`：本轮对话的工作流

要记录上一轮会话工作流，就必须记录本轮对话工作流，否则无法得知上一轮会话的工作流（因为本轮对话的工作流到了下一次会话就是上一轮会话的工作流）。即：把上一轮当前工作流 `active_workflow` 作为当前轮的前置工作流 `previous_workflow`。

![图片.png](图片/Day11/图片.png)

## 3. 主 Graph 实现

按照前面的分析，在现有 `app.agents` 包中定义主 Graph。主 Graph 只负责意图识别和工作流编排，具体业务由不同的子 Agent 或子 Graph 完成。

### 3.1 定义 State（schemas.py）

在 `app.agents.schemas.py`，补充意图类型、路由结果和主 Graph 的 State：

```Python
from dataclasses import dataclass
from typing import Literal

from langgraph.graph import MessagesState
from pydantic import BaseModel, Field

# 路由意图常量
Intent = Literal[
    "chitchat",
    "recommendation_plan",
    "claim",
    "human_handoff",
    "fallback",
]


class RouteResult(BaseModel):
    """意图识别结果"""

    intent: Intent = Field(description="本轮消息应该进入的工作流")
    reason: str = Field(description="判断该意图的理由")


class InsuranceAgentState(MessagesState):
    """保险顾问主Graph状态"""

    previous_workflow: Intent #前置工作流
    active_workflow: Intent #当前工作流
```

**为什么要 RouteResult？`previous_workflow` 和 `active_workflow` 是怎么流转的？**

下面用一个最小可运行示例演示意图识别节点如何读取上一轮工作流、更新本轮工作流并完成跳转：

```Python
from typing import Literal
from langgraph.graph import MessagesState, StateGraph, START, END
from langgraph.types import Command
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel


# 合法意图：值必须和 add_node 的节点名完全一致
Intent = Literal["chat_node", "plan_node"]


# 自定义状态：保存上一轮、本轮工作流
class InsuranceAgentState(MessagesState):
    """保险顾问主Graph状态"""
    previous_workflow: Intent
    active_workflow: Intent


# RouteResult：模型临时结构化输出
class RouteResult(BaseModel):
    intent: Intent
    reason: str


def intent_node(state: InsuranceAgentState) -> Command[Intent]:
    # 获取上一轮记录的 active_workflow（作为前置工作流）
    prev_wf = state.get("active_workflow", "chat_node")
    user_input = state["messages"][-1].content.strip()
    confirm_words = {"好的", "确定", "确认", "嗯"}

    # ========== 核心判断逻辑 ==========
    # 如果前置是方案流程，并且用户输入是确认词 → 继续plan_node
    if prev_wf == "plan_node" and user_input in confirm_words:
        res = RouteResult(
            intent="plan_node",
            reason="前置工作流是plan_node，用户确认，继续方案流程"
        )
    else:
        # 首次提问走这里
        res = RouteResult(
            intent="plan_node",
            reason="用户想要保险方案，匹配方案推荐流程"
        )

    print(f"\n==== 意图识别日志 ====")
    print(f"前置工作流 previous_workflow: {prev_wf}")
    print(f"识别后本轮 active_workflow: {res.intent}")
    print(f"识别原因：{res.reason}")

    # Command：更新状态 + 指定跳转节点
    return Command(
        update={
            "previous_workflow": prev_wf,
            "active_workflow": res.intent
        },
        goto=res.intent
    )


def plan_node(state: InsuranceAgentState):
    print("✅ 执行：plan_node 保险方案节点")
    return {}


def chat_node(state: InsuranceAgentState):
    print("✅ 执行：chat_node 闲聊节点")
    return {}


builder = StateGraph(InsuranceAgentState)
builder.add_node("intent_node", intent_node)
builder.add_node("plan_node", plan_node)
builder.add_node("chat_node", chat_node)

builder.add_edge(START, "intent_node")
builder.add_edge("plan_node", END)
builder.add_edge("chat_node", END)

# ✅ in开头：InMemorySaver
memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)

# 固定同一个线程id，保证会话状态连续
thread_config = {"configurable": {"thread_id": "demo_001"}}

# ---------------- 测试演示 ----------------
print("========== 第一轮：用户说【给我保险方案】 ==========")
graph.invoke(
    {"messages": [("user", "给我保险方案")]},
    config=thread_config
)

print("\n\n========== 第二轮：用户说【好的】 ==========")
graph.invoke(
    {"messages": [("user", "好的")]},
    config=thread_config
)


# notebook绘图
from IPython.display import Image, display
display(Image(graph.get_graph().draw_mermaid_png()))
```

### 3.2 搭建 Graph 骨架（orchestrator.py）

按照之前的分析，主 Graph 结构包含节点：route、recommendation、claim、chitchat、handoff、fallback。

在 `app.agents` 包中新建 `orchestrator.py`：

![image.png](图片/Day11/image%204.png)

先搭建主 Graph 骨架：

```Python
from typing import Literal

from langchain_core.messages import AIMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from app.agents.schemas import (
    InsuranceAgentState,
    RouteResult,
    Intent
)

# 一、定义节点

# 1.路由节点-router
async def route_node(
        state: InsuranceAgentState
) -> Command[Intent]:
    """意图识别节点，后续再完善"""
    # 1. 获取上一轮的当前工作流，作为当前轮次的前置工作流
    previous_workflow = state.get("active_workflow", "")

    # 组装前置工作流以及上一轮ai回复的消息以及最新用户提问就可以发给llm做意图识别
    intent = "chitchat"
    # 拿到大模型识别的意图后，就可以跳转了
    # 跳转的时候把当前大模型识别的工作流初始化了
    return Command(
        update={
            "previous_workflow": previous_workflow,
            "active_workflow": intent
        },
        goto=intent
    )

# 2.闲聊节点-chitchat
async def chitchat_node(state: InsuranceAgentState) -> dict:
   # 这里模拟大模型闲聊，固定回复，属于占位(假)节点
   # 因为chitchat_node是end节点不需要跳转其他节点，所以直接返回字典从而更新State的值，把ai回复的消息也追加到messages列表
    return {"messages":[AIMessage("你好，今天想聊点什么？")]}

# 3.保险推荐节点-recommendation_plan
async def recommendation_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("保险推荐工作流暂未接入。")]}

# 4.理赔节点-claim
async def claim_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("理赔工作流暂未接入。")]}

# 5.人工节点-human_handoff
def human_handoff_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("已记录转人工请求，后续可接入人工客服系统。")]}

# 6.fallback节点
def fallback_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("我还不能确定你的需求，请说明是想咨询保险、推荐方案还是办理理赔。")]}

# 二、定义主Graph把节点通过边串起来
def init_insurance_orchestrator(
    checkpointer: AsyncPostgresSaver
):
    """初始化保险顾问主Graph"""
    builder = StateGraph(InsuranceAgentState)
    # 1. 注册节点
    builder.add_node("route",route_node)
    builder.add_node("chitchat",chitchat_node)
    builder.add_node("recommendation_plan",recommendation_node)
    builder.add_node("claim",claim_node)
    builder.add_node("human_handoff",human_handoff_node)
    builder.add_node("fallback",fallback_node)

    # 2. 编写边把节点串起来
    builder.add_edge(START,"route")
    builder.add_edge("chitchat",END)
    builder.add_edge("recommendation_plan",END)
    builder.add_edge("claim",END)
    builder.add_edge("human_handoff",END)
    builder.add_edge("fallback",END)

    # 3. 编译主图并带上checkpointer
    return builder.compile(checkpointer=checkpointer)
```

主图的工作流已经搭好，接下来完善其中的细节。

### 3.3 生命周期管理（main.py）

之前保险顾问对接的是 `insurance_advisor`，但现在有了主 Graph，`insurance_advisor` 只是其中一个子 Agent。你需要把主 Graph 交给 FastAPI 管理，注入 `app.state` 中，这样对话接口就会以主 Graph 作为 Agent 入口。

修改 `app.main.py` 中的生命周期函数：

```Python
from app.agents.orchestrator import init_insurance_orchestrator



# 生命周期管理（预留）
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.rag import close_rag
    try:
        # 1.检查业务数据库连接
        await check_database()
        # 2.初始化Checkpointer
        checkpointer = await init_checkpointer()
        # 3.初始化保险顾问Agent
        app.state.agent = init_insurance_orchestrator(checkpointer)
        yield
    finally:
        logger.info("应用关闭中... ")
        # 3.关闭RAG资源
        close_rag()
        # 4.关闭Checkpointer连接池
        await close_checkpointer()
        # 5.关闭SQLAlchemy连接池
        await close_database()
```

`app.modules.chat.router.py` 和依赖注入逻辑不需要修改。它们只依赖 `request.app.state.agent` 是一个可运行的 Graph，并不关心内部节点如何实现。

重启服务后，已经可以实现基本的对话调用了（此时回复消息都是占位假数据）。

## 4. 意图识别

意图识别是让模型根据之前的聊天信息和用户这一次的提问，判断接下来应该做什么。不过，万一模型识别出错了（例如网络故障），还需要做好兜底方案。

常见的意图识别方案有：

- **寒暄识别**：匹配到寒暄类对话，直接返回固定的结果
- **本地小模型**：交给本地小模型去做意图识别
- **兜底方案**：如果意图识别模型故障，改用备用模型或传统规则识别

> 说明：在企业中，为了降低成本，意图识别会使用微调过的本地小模型，不过本项目暂时都用 DeepSeek 代替。

### 4.1 意图识别工具（基础版：LLM 意图识别）

因为意图识别包含着模型调用意图识别以及后续的正则表达式寒暄识别返回固定回复，所以不应该在主 Graph 中写臃肿逻辑，而是把意图识别逻辑作为工具模块抽离出来。

在 `app.agents` 包中新建 `intent_router.py` 文件：

![image.png](图片/Day11/image%201.png)

```Python

import re
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage

from app.agents.schemas import RouteResult
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是保险商城智能客服的意图识别节点，请判断用户消息应该交给哪个工作流。

intent只能从以下选项中选择：
- recommendation_plan：保险产品咨询、产品条款、保险推荐、方案管理和投保咨询
- claim：报案、理赔责任、理赔材料、理赔流程和理赔进度
- human_handoff：投诉、高风险问题或用户明确要求人工服务
- chitchat：与保险业务无关的普通聊天
- fallback：无法判断用户意图

注意：你必须通过工具调用返回结构化结果，禁止直接以文本形式回答。
""".strip()

class IntentRouter:

    def __init__(self):
        model = init_chat_model(
            model=settings.llm.chat_model,
            model_provider="deepseek",
            api_key=settings.llm.api_key,
            extra_body={"thinking": {"type": "disabled"}},
        )
        self.model = model.with_structured_output(RouteResult)

    async def route(
        self,
        message: str, #用户本轮的提问
        context: str #历史对话上下文（上一轮工作流名称、上一轮ai回复的消息）
    ) -> RouteResult:
            prompt = [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(f"历史对话信息：{context}\n用户本轮消息：{message}\n"),
            ]
            result = await self.model.ainvoke(prompt)
            # DeepSeek偶尔会不调用，此时结构化输出返回None，重试一次
            if result is None:
                logger.warning("意图识别未返回结构化结果，重试一次")
                result = await self.model.ainvoke(prompt)
            return result

intent_router = IntentRouter()
```

**修改主 Graph**：意图识别工具准备完成后，修改 `app.agents.orchestrator.py` 中的 `route_node()` 路由节点，把识别结果写入主 Graph 的 State，并跳转到对应工作流：

```Python
from langchain_core.messages import AIMessage, HumanMessage, BaseMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from app.agents.schemas import InsuranceAgentState, Intent
from .intent_router import intent_router


# 一、定义节点
# 1.路由节点
async def route_node(
    state: InsuranceAgentState,
) -> Command[Intent]:
    """意图识别节点"""
    # 1. 获取上一轮工作流标识
    previous_workflow = state.get("active_workflow", "")
    messages = state.get("messages", "")

    # 2.组装前置工作流以及上一轮ai回复的消息以及最新用户提问就可以发给llm做意图识别
    # 2.1最新的用户的消息
    latest_human_message = find_latest_human_message(messages)
    # 2.2最新的ai消息
    latest_ai_message = find_latest_ai_message(messages)
    # 3. 拼接上下文
    context = f"上轮对话工作流:{previous_workflow}\n上轮对话AI回复:{latest_ai_message}"

    # 4. 意图识别，传入拿到的最新人类提问
    result = await intent_router.route(latest_human_message , context)

    # 4.2 返回RouteResult对象，正常路由
    return Command(
        update={
            "previous_workflow": previous_workflow,
            "active_workflow": result.intent
        },
        goto=result.intent,
    )


def find_latest_ai_message(messages: list[BaseMessage]) -> str:
    """全量遍历消息列表，找到【整个消息列表中】最后一条可展示、非工具调用的AI消息"""
    for message in reversed(messages):
        if not isinstance(message, AIMessage):
            continue
        # 跳过带工具调用的AI消息
        if message.tool_calls:
            continue
        # 有文本内容就直接返回
        if message.text:
            return message.text
    return ""


def find_latest_human_message(messages: list[BaseMessage]) -> str:
    """全量遍历消息列表，找到【整个消息列表中】最后一条人类消息"""
    for message in reversed(messages):
        if not isinstance(message, HumanMessage):
            continue
        if message.text:
            return message.text
    return ""


# 2.闲聊节点
async def chitchat_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("你好，今天想聊点什么？")]}


# 3.保险推荐节点
async def recommendation_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("保险推荐工作流暂未接入。")]}


# 4.理赔节点
async def claim_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("理赔工作流暂未接入。")]}


# 5.人工节点
def human_handoff_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("已记录转人工请求，后续可接入人工客服系统。")]}


# 6.fallback节点
def fallback_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("我还不能确定你的需求，请说明是想咨询保险、推荐方案还是办理理赔。")]}


# 二、定义主Graph
def init_insurance_orchestrator(
    checkpointer: AsyncPostgresSaver,
):
    """初始化保险顾问主Graph"""

    builder = StateGraph(InsuranceAgentState)
    builder.add_node("route", route_node)
    builder.add_node("chitchat", chitchat_node)
    builder.add_node("recommendation_plan", recommendation_node)
    builder.add_node("claim", claim_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)

    builder.add_edge(START, "route")
    builder.add_edge("chitchat", END)
    builder.add_edge("recommendation_plan", END)
    builder.add_edge("claim", END)
    builder.add_edge("human_handoff", END)
    builder.add_edge("fallback", END)

    return builder.compile(checkpointer=checkpointer)
```

### 4.2 迭代：正则寒暄识别 + LLM 意图识别

#### 4.2.1 正则表达式识别寒暄

在 `app.agents` 包中修改 `intent_router.py` 文件，加入基于规则的正则寒暄识别：

```Python

import re
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage

from app.agents.schemas import RouteResult
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是保险商城智能客服的意图识别节点，请判断用户消息应该交给哪个工作流。

intent只能从以下选项中选择：
- recommendation_plan：保险产品咨询、产品条款、保险推荐、方案管理和投保咨询
- claim：报案、理赔责任、理赔材料、理赔流程和理赔进度
- human_handoff：投诉、高风险问题或用户明确要求人工服务
- chitchat：与保险业务无关的普通聊天
- fallback：无法判断用户意图

注意：你必须通过工具调用返回结构化结果，禁止直接以文本形式回答。
""".strip()

class IntentRouter:
    # 1.初始化模型
    def __init__(self):
        model = init_chat_model(
            model=settings.llm.chat_model,
            model_provider="deepseek",
            api_key=settings.llm.api_key,
            extra_body={"thinking": {"type": "disabled"}},
        )
        self.model = model.with_structured_output(RouteResult)

    # 2.调用模型
    async def router(
        self,
        message: str, #用户本轮的提问
        context: str #历史对话上下文（上一轮工作流名称、上一轮ai回复的消息）
    ) -> RouteResult | str:
        # 1.寒暄识别（是寒暄吗？）
        social_intent = match_social_intent(message)

        # 注意： 如果寒暄就直接返回string类型的固定回复，如果不是寒暄走model意图识别，llm返回结构化输出RouteResult将其返回给调用方
        if social_intent:
          return response_by_social_intent(social_intent)

        # 2.model意图识别
        try:
            prompt = [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(f"历史对话信息：{context}\n用户本轮消息：{message}\n"),
            ]
            result = await self.model.ainvoke(prompt)
            # DeepSeek偶尔会不调用，此时结构化输出返回None，重试一次
            if result is None:
                logger.warning("意图识别未返回结构化结果，重试一次")
                result = await self.model.ainvoke(prompt)
            return result
        except Exception:
            logger.error("意图识别出错")
            return RouteResult(intent="fallback", reason="意图识别出错")

# 基于规则的识别是否为寒暄

# 寒暄类型枚举
SocialIntent = Literal["greeting", "thanks", "goodbye"]
# 寒暄的匹配规则
SOCIAL_PATTERNS = {
    "greeting": (
        r"(你|您)?好(呀|啊|哦)?",
        r"嗨",
        r"哈喽",
        r"hello",
        r"hi",
        r"在吗",
    ),
    "thanks": (
        r"谢谢(你|您)?",
        r"多谢(你|您)?",
        r"感谢(你|您)?",
        r"辛苦了",
    ),
    "goodbye": (
        r"再见",
        r"拜拜",
        r"先这样",
        r"没事了",
    ),
}
# 寒暄的固定回复
SOCIAL_RESPONSES = {
    "greeting": "您好，我是您的保险顾问，可以帮您咨询产品、推荐方案或办理理赔。",
    "thanks": "不客气，后续有保险问题可以随时问我。",
    "goodbye": "好的，后续需要帮助时随时联系我。",
}

def normalize_message(message: str) -> str:
    """格式化消息，去掉无效字符"""

    return re.sub(r"[\s，。！？、,.!?~～]", "", message).lower()


def match_social_intent(message: str) -> SocialIntent | None:
    """基于规则匹配的路由"""

    normalized = normalize_message(message)
    for intent, patterns in SOCIAL_PATTERNS.items():
        if any(re.fullmatch(pattern, normalized) for pattern in patterns):
            return intent
    return None

def response_by_social_intent(intent: SocialIntent):
    """根据规则识别出的意图返回固定回复"""

    return SOCIAL_RESPONSES.get(intent)

intent_router = IntentRouter()
```

#### 4.2.2 主 Graph 适配正则返回的 string

意图识别工具准备完成后，修改 `app.agents.orchestrator.py` 中的 `router_node()` 意图识别节点，兼容两种返回格式（string 固定回复 / RouteResult 结构化结果）：

```Python
from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, BaseMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from .intent_router import  intent_router

from app.agents.schemas import (
    InsuranceAgentState,
    RouteResult,
    Intent
)

# 一、定义节点
# 1.路由节点-router
async def router_node(state: InsuranceAgentState) -> Command[Intent]:
    """意图识别节点，后续在完善"""
    # 1.调用llm做意图识别，入参（1. 前置工作流 2. ai最新回复 3.用户最新提问）
    # 上一轮的当前工作流就是本轮的前置工作流
    previous_workflow = state.get("active_workflow","")

    # 2.1组装前置工作流以及上一轮ai回复的消息作为context
    # 2.2组装最新用户提问
    # 2.3 调用router入参context和message 可以发给llm做意图识别

    messages = state.get("messages","")
    latest_ai_message = find_latest_ai_message(messages)
    latest_human_message = find_latest_human_message(messages)

    # 2.1组装context
    context = f"上轮对话工作流：{previous_workflow}\n 上轮对话ai回复:{latest_ai_message}"

    # 2.3调用router
    result = await intent_router.router(latest_human_message,context)

    # 当前result有两种返回格式，一种是string固定回复
    if isinstance(result,str):
        return Command(
           update={
                "messages": [AIMessage(content=result)],
                "previous_workflow" : previous_workflow,
                "active_workflow": "chitchat"
           }
        )

    # 这里result返回的只有意图和识别该意图原因，没有ai回复的消息所以不需要追加messages列表中
    # 拿到大模型识别的意图后，就可以跳转了
    # command支持跳转并修改state,修改state时候把当前大模型识别的工作流作为当前工作流
    return Command(
        update={
            "previous_workflow": previous_workflow,
            "active_workflow": result.intent
        },
        goto = result.intent
    )

def find_latest_ai_message(messages: list[BaseMessage]) -> str:
    """全量遍历消息列表，找到【整个消息列表中】最后一条可展示、非工具调用的AI消息"""
    for message in reversed(messages):
        if not isinstance(message, AIMessage):
            continue
        # 跳过带工具调用的AI消息
        if message.tool_calls:
            continue
        # 有文本内容就直接返回
        if message.text:
            return message.text
    return ""

def find_latest_human_message(messages: list[BaseMessage]) -> str:
    """全量遍历消息列表，找到【整个消息列表中】最后一条人类消息"""
    for message in reversed(messages):
        if not isinstance(message, HumanMessage):
            continue
        if message.text:
            return message.text
    return ""

# 2.闲聊节点-chitchat
async def  chitchat_node(state: InsuranceAgentState) -> dict:
   # 这里模拟大模型闲聊，固定回复，属于占位(假)节点
   # 因为chitchat_node是end节点不需要跳转其他节点，所以直接返回字典从而更新State的值，把ai回复的消息也追加到messages列表
    return {"messages":[AIMessage("你好，今天想聊点什么？")]}

# 3.保险推荐节点-recommendation_plan
async def recommendation_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("保险推荐工作流暂未接入。")]}

# 4.理赔节点-claim
async def claim_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("理赔工作流暂未接入。")]}

# 5.人工节点-human_handoff
def human_handoff_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("已记录转人工请求，后续可接入人工客服系统。")]}

# 6.fallback节点
def fallback_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("我还不能确定你的需求，请说明是想咨询保险、推荐方案还是办理理赔。")]}


# 二、定义主Graph把节点通过边串起来
def init_insurance_orchestrator(checkpointer: AsyncPostgresSaver):
    """初始化保险顾问主Graph"""
    builder = StateGraph(InsuranceAgentState)
    # 1. 注册节点
    builder.add_node("router", router_node)
    builder.add_node("chitchat", chitchat_node)
    builder.add_node("recommendation_plan", recommendation_node)
    builder.add_node("claim", claim_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)

    # 2.编写边把节点串起来
    builder.add_edge(START,"router")
    builder.add_edge("chitchat",END)
    builder.add_edge("recommendation_plan", END)
    builder.add_edge("claim", END)
    builder.add_edge("human_handoff", END)
    builder.add_edge("fallback", END)

    # 3. 编译主图并带上checkpointer
    return builder.compile(checkpointer=checkpointer)
```

**寒暄的固定回复，怎么传输到前端的？**

![image.png](图片/Day11/image%207.png)

![image.png](图片/Day11/image%202.png)

## 5. 闲聊子 Agent

### 5.1 为什么需要闲聊节点

前面有了寒暄，为什么还要闲聊节点？路由节点负责意图判定，闲聊节点负责实际对话处理，**二者分工不同**。前者在意图识别阶段用正则识别用户大量无关问题并返回固定短句；后者处理需要大模型生成的开放式非业务对话，并且**最终要引导到保险产品上**。路由节点识别出闲聊意图后，仍需专门的闲聊节点完成回复生成。两者互相配合：

> 正则命中寒暄 → 直接在 `route_node` 生成固定回复，不走 `chitchat_node`，直接 `goto=END`
>
> 正则**没有命中寒暄** → 交给 LLM 做意图识别；LLM 判定为 `chitchat` → 才会跳转到 `chitchat_node`，由大模型自由生成开放式闲聊回复

当识别出用户意图是与业务无关的开放式闲聊时，不能浪费宝贵的 Agent 资源，所以通常只给一些礼貌性的回复即可。比较常见的做法是：

- **开放式闲聊**：交给模型回复，但在 Prompt 中限定身份、长度和服务边界，并要求自然地引导回业务。
- **闲聊中出现业务意图**：不要继续闲聊，路由到产品咨询、理赔、投保等对应工作流。
- **轮次统计**：统计闲聊轮次，超过一定轮次后回复固定模版，不再模型回复。**如果上一轮不是闲聊，则重置次数**。

### 5.2 State 设计

由于闲聊工作流需要记录闲聊轮次，还需要根据上一轮工作流判断是否要重置闲聊次数，因此需要信息包括：

- `chitchat_count`：闲聊次数
- `previous_workflow`：上一轮工作流

`previous_workflow` 在主 Graph 的 State 中已经记录，子 Agent 只需要使用父 Graph 的 State 即可，无须重复定义。这里在父图 State 中追加 `chitchat_count`：

修改 `app.agents.schemas.py`：

```Python
from typing import NotRequired
class InsuranceAgentState(MessagesState):
    """保险顾问主Graph状态"""

    previous_workflow: Intent
    active_workflow: Intent
    # 闲聊计数放在主图状态：跨轮持久化靠主图checkpointer，子图靠共享键自动读写
    # NotRequired[int]：允许值为空，不为空则必须是int类型
    chitchat_count: NotRequired[int]
```

### 5.3 Chitchat 工作流

在 `app.agents` 包中新建 `chitchat.py`：

![image.png](图片/Day11/image%205.png)

Chitchat 是一个独立的子 Graph，因此拥有自己的 State 和 Graph。它与主 Graph 共享消息、工作流字段和闲聊次数。

![image.png](图片/Day11/image%203.png)

内容如下：

```Python
from typing import NotRequired

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, SystemMessage
from langgraph.graph import StateGraph

from app.agents.schemas import InsuranceAgentState
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

SYSTEM_MESSAGE = """
你是保险智能客服，负责处理与保险业务无关的普通聊天。

要求：
1. 回复友好、自然，最多两句话。
2. 不假装有个人经历、情感、实时信息或外部能力。
3. 不回答医疗、法律、投资等高风险专业建议。
4. 每次回复都自然引导用户回到保险产品、投保或理赔业务。
5. 超出能力范围时，如实说明无法提供。
""".strip()

MAX_CHITCHAT_COUNT = 3


class ChitChatAgent:

    def __init__(self):
        self.model = init_chat_model(
            model=settings.llm.chat_model,
            model_provider="deepseek",
            api_key=settings.llm.api_key,
            extra_body={"thinking": {"type": "disabled"}},
        )

    async def handle_chitchat_node(
            self,
            state: InsuranceAgentState,
    ) -> dict:
        count = state.get("chitchat_count", 0)

        # 上一轮不是闲聊，重新开始计数
        if state.get("previous_workflow") != "chitchat":
            count = 0

        logger.info(f"处理闲聊消息，chitchat_count:{count}")

        if count >= MAX_CHITCHAT_COUNT:
            return {
                "messages": [
                    AIMessage("买点保险吧哥，别聊了！")
                ]
            }

        # messages 里面已经存好了一轮轮用户、AI 的完整消息，这里不去做解析逐个HumanMessage、AIMessage 消息对象直接，全量拼接在
        # 是列表解包把 messages 这个消息列表里面所有的消息对象摊开，并组包到新列表
        response = await self.model.ainvoke(
            [SystemMessage(content=SYSTEM_MESSAGE), *state["messages"]]
        )
        return {
            "messages": [response],
            "chitchat_count": count + 1,
        }

    def build(self):
        builder = StateGraph(InsuranceAgentState)
        # 注册节点时：仅注册节点名称与对应处理函数handle_chitchat，图运行时自动调度执行，无需手动调用handle_chitchat（）
        builder.add_node("handle_chitchat", self.handle_chitchat_node)
        builder.set_entry_point("handle_chitchat")
        builder.set_finish_point("handle_chitchat")

        # 使用父Graph提供的Checkpointer，保存子图私有状态
        return builder.compile(checkpointer=True)


# 不写在类逻辑里面，写在最左边，目的：创建当前当前子类调用build构造子图
def init_chitchat_agent():
    return ChitChatAgent().build()
```

子 Agent 不再接收主 Checkpointer 实例，而是声明 `checkpointer=True`，使用父 Graph 提供的 Checkpointer 保存自己的状态：

![用LangGraph完善保险顾问Agent (2).jpeg](图片/Day11/用LangGraph完善保险顾问Agent%20%282%29.jpeg)

**补充：父子图都是同一个 thread_id 同一个 checkpoint，快照不会混乱？**

`checkpoint_ns` 用来在同一个 `thread_id` 下，隔离父子图、不同子图的快照，在同一会话 id 下，避免状态互相覆盖。

![image.png](图片/Day11/image.png)

### 5.4 嵌入主 Graph

最后修改 `app.agents.orchestrator.py`：初始化闲聊子 Agent，并用它替换原来的临时闲聊节点。

- 意图识别完了要更新主 Graph 的 state，记录当前 workflow 和上一次的 workflow
- Graph 中的 chitchat 节点现在改为子图，而不是一个函数

```Python
from app.agents.chitchat import init_chitchat_agent

# 注释掉闲聊节点,用闲聊子图代替他
# 2.闲聊节点-chitchat
# async def  chitchat_node(state: InsuranceAgentState)->dict:
#    # 这里模拟大模型闲聊，固定回复，属于占位(假)节点
#    # 因为chitchat_node是end节点不需要跳转其他节点，所以直接返回字典从而更新State的值
#     return {"messages":[AIMessage("你好，今天想聊点什么？")]}

def init_insurance_orchestrator(
    checkpointer: AsyncPostgresSaver,
):
    """初始化保险顾问主Graph"""

    builder = StateGraph(
        InsuranceAgentState,
        context_schema=InsuranceAgentContext,
    )
    builder.add_node("route", route_node)
    builder.add_node("chitchat", init_chitchat_agent())
    builder.add_node("recommendation_plan", recommendation_node)
    builder.add_node("claim", claim_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)

    builder.add_edge(START, "route")
    builder.add_edge("chitchat", END)
    builder.add_edge("recommendation_plan", END)
    builder.add_edge("claim", END)
    builder.add_edge("human_handoff", END)
    builder.add_edge("fallback", END)

    return builder.compile(checkpointer=checkpointer)
```

### 5.5 处理子图消息流（stream）

需要注意的是，`astream_events` 的 v3 模式中，**`stream.messages` 只能处理父 Graph 的消息流，无法处理子 Graph 的消息流**。

有两种解决方案：

- 使用 `stream.subgraphs`
- 自定义 stream 处理逻辑

#### 5.5.1 方案一（了解）：stream.subgraphs

要处理子 Graph 的消息流必须用 `stream.subgraphs` 来获取。也就是说，需要分别从 `stream` 中获取不同类型的事件，按事件类型分别 `async for` 处理：

- `messages`：父 Graph 消息流
- `subgraphs`：子 Graph 消息流

不过，分开写两个 `async for` 会导致产生两个事件循环，当第一个事件循环执行完时，所有事件都没了，第二个事件循环拿不到任何数据。所以必须让两个 `async for` 在一个事件循环中处理。

用一个库来合并异步事件流：

```bash
uv add aiostream
```

分别定义 message 和 subgraph 处理函数，再用 aiostream 合并为一个 stream，示例：

```Python
# 2.3.只读取消息中的文本增量
async def stream_messages():
    async for message in stream.messages:
        ...

# 2.4.判断是否有custom事件
async def stream_subgraphs():
    async for event in stream.subgraphs:
        ...

# 2.5.合并Message处理和custom事件处理
merged = astream.merge(stream_messages(), stream_subgraphs())
async with merged.stream() as streamer:
    async for event in streamer:
        ...
```

修改 `app.modules.chat.service.py`，完整代码如下：

```Python
from collections.abc import AsyncIterator
from aiostream import stream as astream
from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository
from app.core.logging import get_logger
logger = get_logger(__name__)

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

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
        )

        # 2.3.只读取消息中的文本增量
        async def stream_messages():
            async for message in stream.messages:
                async for text in message.text:
                    yield ServerSentEvent(data=text, event="message")

        # 2.4.判断是否有subgraphs事件
        async def stream_subgraphs():
            async for sub_stream in stream.subgraphs:
                async for message in sub_stream.messages:
                    async for text in message.text:
                        yield ServerSentEvent(data=text, event="message")

        # 2.5.合并Message处理和subgraphs事件处理
        merged = astream.merge(stream_messages(), stream_subgraphs())
        async with merged.stream() as streamer:
            async for event in streamer:
                yield event

        # 2.6.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

#### 5.5.2 方案二（推荐）：自定义 stream 处理

如果觉得这个方案麻烦，还有第二种方案，就是不使用官方的 `stream.messages`，而是自定义 `stream` 的处理逻辑。

stream 的数据格式比较复杂，核心信息有：

```Python
# messages类型event
{
    "method": "messages",
    "params": {
        "namespace":"chitchat",
        "timestamp": 1787117130112,
        "data": ( # message类型事件，data是tuple格式
            # tuple的第一个位置可能是dict，也可能是AIMessage（手动返回AIMessage的情况）
            {"event": "content-block-delta", "delta": {"type": "text-delta", "text": "你好"}},
            {"thread_id": "973773a6-4e67-48f1-973a-6592bbff464b", ...}
        ),
    },
    "seq": 416,
    "type": "event"
}

# custom类型event
{
    "method": "custom",
    "params": {
        "namespace":"chitchat",
        "timestamp": 1787117130112,
        "data": {}, # custom类型事件，data格式由事件发起者决定，不确定类型
    },
    "seq": 416,
    "type": "event"
}
```

自定义 stream 处理需要手动解析 `event` 信息，判断 `event` 的 `method` 类型，根据类型处理不同类型数据。这种做法的好处是不管是主 Graph 还是子 Graph 的 event 都可以统一处理。

修改 `app.modules.chat.service.py`，完整代码如下：

```Python
from collections.abc import AsyncIterator
from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.stream import CustomTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository
from app.core.logging import get_logger
logger = get_logger(__name__)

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

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
        )
        async for event in stream:
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                # 消息内容有两种返回格式，一种AIMessage的content，一种是把消息内容在data的delta中封装
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.text, event="message")
                elif data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")

        # 2.6.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

**补充：子图嵌套时事件流的 namespace 冒泡**

![用LangGraph完善保险顾问Agent (1).jpeg](图片/Day11/用LangGraph完善保险顾问Agent%20%281%29.jpeg)

下面的最小示例演示子图内部节点产生的消息事件如何带着 namespace 冒泡到父图，以及 `checkpointer=True` 如何自动继承父图 checkpointer：

```Python
from typing import Literal
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.types import Command


# ============ 1. 构建子图（模拟 chitchat 闲聊子图） ============
def build_child_graph():
    """子图：内部节点产生的消息事件，会带着 namespace 冒泡到父图"""

    def child_node(state: MessagesState):
        """子图业务节点：模拟 LLM 回复，替换为 model.invoke 即可接入真实大模型"""
        reply = AIMessage(content="哈哈讲个冷笑话：程序员最怕榴莲，因为会「留栈」")
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node("answer", child_node)
    builder.add_edge(START, "answer")
    builder.add_edge("answer", END)

    # 关键：checkpointer=True 不绑定实例，运行时自动继承父图的 checkpointer
    return builder.compile(checkpointer=True)


# ============ 2. 构建父图（顶层编排图） ============
def build_parent_graph(checkpointer):
    def route_node(state: MessagesState) -> Command[Literal["chitchat"]]:
        """固定路由：强制跳转子图，保证100%进入子图，演示确定性"""
        print(f"[route 节点] 收到用户消息: {state['messages'][-1].content!r} → goto='chitchat'")
        return Command(goto="chitchat")

    builder = StateGraph(MessagesState)
    builder.add_node("route", route_node)
    builder.add_node("chitchat", build_child_graph())  # 子图直接作为父图的一个节点
    builder.add_edge(START, "route")
    builder.add_edge("chitchat", END)

    return builder.compile(checkpointer=checkpointer)


# ============ 3. 演示：事件流 + namespace 冒泡 ============
def main():
    # 父图绑定内存检查点，子图会自动继承
    graph = build_parent_graph(InMemorySaver())

    _input = {"messages": [HumanMessage("讲个笑话")]}
    config = {"configurable": {"thread_id": "demo_01"}}

    print("=" * 70)
    print("同步事件流 v3：stream_events不能，观察子图事件的 namespace 冒泡")
    print("=" * 70)
    # 方式2：stream_events
    stream2 = graph.stream_events(
        _input, config, version="v3"
    )
    print("=" * 40, "方式2a：run.messages（根级投影）", "=" * 40)
    root_msg_count = 0
    for msg in stream2.messages:
        root_msg_count += 1
        print("打印msg:", repr(msg))
    print(f"run.messages 共产出 {root_msg_count} 条 —— 子图的 LLM 消息被 namespace 层级过滤排除了")

    # 最后打印完整会话状态，验证消息持久化
    print("\n" + "=" * 70)
    print("✅ 本轮结束完整会话状态（checkpointer 已持久化）")
    print("=" * 70)
    final_state = graph.get_state(config)
    for msg in final_state.values["messages"]:
        print(f"  [{msg.type}] {msg.content}")


# Notebook 直接执行即可，无需 asyncio.run
main()
```

**补充：RAG 子图内部可以有自己的多节点流程**

RAG 子图内部可以有自己的多节点流程：输入 query → 检索（embedding + 向量库）→ 重排 → LLM 生成 → 输出 answer + 引用来源，每一步都是子图里的一个节点。

接入方式与文档中的闲聊子图相同：在主图里 `builder.add_node("rag", init_rag_agent())` 即可，子图编译时声明 `checkpointer=True`，不绑定实例，运行时自动继承父图的 Checkpointer 保存自己的状态。

## 6. 接入保险推荐 Agent

保险产品咨询、条款问答和方案推荐都由现有 `app.agents.insurance_advisor.py` 负责。它本身就是 `create_agent()` 生成的 Graph，可以直接作为主 Graph 的子节点。

先修改 `app.agents.insurance_advisor.py`。子 **Agent 不再接收主 Checkpointer 实例，而是声明 `checkpointer=True`，使用父 Graph 提供的 Checkpointer 保存自己的状态**：

```Python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from app.agents.tools import (
    query_candidate_products,
    query_product_clause,
)
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。你可以帮助用户推荐保险，回答用户保险条款问题。
- 当信息不足时，应先询问用户基本信息，形成用户画像。
- 然后查询候选产品，根据用户画像，推荐合适的保险组合，与用户确认后，调用工具保存方案。

- 用户询问保险产品的条款问题时，调用query_product_clause查询对应产品的保险条款，再根据检索结果回答。
- 你的回答必须是基于检索到的保险条款，不要编造保险条款中没有的信息。如果没有相关条款，如实告知用户。
- 回答中的每个事实陈述必须紧跟[source_id]的引用标记。例如：这款产品的等待期为180天。[ref-001]
- 回答要简短、精确，不要长篇大论。
"""


def init_insurance_advisor():
    """初始化保险咨询与推荐子Agent"""

    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="deepseek",
        api_key=settings.llm.api_key,
        extra_body={"thinking": {"type": "disabled"}},
    )
    return create_agent(
        model=model,
        tools=[
            query_candidate_products,
            query_product_clause,
            save_insurance_plan,
        ],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=True,
    )
```

然后修改 `app.agents.orchestrator.py`，用保险顾问子 Agent 替换临时的 `recommendation_node`：

```Python
from app.agents.insurance_advisor import init_insurance_agent


def init_insurance_orchestrator(
    checkpointer: AsyncPostgresSaver,
):
    builder = StateGraph(
        InsuranceAgentState,
        context_schema=InsuranceAgentContext,
    )
    builder.add_node("route", route_node)
    builder.add_node("chitchat", init_chitchat_agent())
    # 注意此时节点不是前面写死的recommendation_plan函数，而是直接绑定agent
    # 所以前面recommendation_plan函数去掉
    builder.add_node("recommendation_plan", init_insurance_agent())
    builder.add_node("claim", claim_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)

    builder.add_edge(START, "route")
    builder.add_edge("chitchat", END)
    builder.add_edge("recommendation_plan", END)
    builder.add_edge("claim", END)
    builder.add_edge("human_handoff", END)
    builder.add_edge("fallback", END)

    return builder.compile(checkpointer=checkpointer)
```

## 7. 完善保险推荐 Agent

主 Graph 和闲聊子 Agent 已经完成，接下来把前面实现的保险顾问 Agent 作为 `recommendation_plan` 工作流接入，并解决两个遗留问题：

- 查询消息历史时看不到引用信息
- 保险推荐方案没有人工确认

### 7.1 保存引用信息

Day09 中实现了引用溯源功能，其中会把查询的法律条款通过 `custom` 事件以 `additional_info` 把引用片段实时发送给前端。

但 `custom` 事件不会自动进入 Graph 的 State，也就无法持久保存。因此在查询消息历史时，无法从 `StateSnapshot` 中查询 `additional_info`，导致刷新页面后无法在页面展示条款引用来源。

因此，必须手动把 `additional_info` 保存到 State 中。

#### 7.1.1 扩展主 Graph State

由于 `additional_info` 是在主 Graph 的 stream 调用中获取，所以 `additional_info` **必须记录在主 Graph 中**。

而且，在一个会话中可能会有多次条款问题，每一次 AI 回答条款问题时都会查询并产生 `additional_info`，为了区分不同 AIMessage 的 `additional_info`，需要以 dict 形式存储，字典的 key 是 AI 消息 id，value 是该消息使用的 `additional_info`：

修改 `app.agents.schemas.py`，定义字典合并 Reducer：

```Python
from typing import Annotated, Any


AdditionalInfo = dict[str, Any]


def merge_additional_info(
    left: dict[str, AdditionalInfo],
    right: dict[str, AdditionalInfo],
) -> dict[str, AdditionalInfo]:
    """按照AI消息id合并引用信息"""
    if not left:
        return right
    return left.update(right)

class InsuranceAgentState(MessagesState):
    """保险顾问主Graph状态"""

    active_workflow: Intent     # 本轮对话激活的工作流
    previous_workflow: Intent   # 上一轮对话激活的工作流
    additional_info: Annotated[ # 记录AI回答中的引用来源信息
        dict[str, AdditionalInfo],
        merge_additional_info
    ]
```

#### 7.1.2 适配子图自定义事件流

引入子 Agent 后，模型消息和 Tool 的 custom 事件位于子 Graph 中。根 Graph 的 `messages` 和 `custom` 只能读取根层事件。所以，这里推荐自己处理 stream 的 event 事件，而不是调用 `stream.messages` 和 `stream.subgraphs`。

修改 `app.modules.chat.service.py`。处理流式事件时同时记录最终 AI 消息 id 和引用信息，流结束后再调用 `aupdate_state()` 写入 State：

```Python
from collections.abc import AsyncIterator
from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.stream import CustomTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.schemas import AdditionalInfo
from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository
from app.core.logging import get_logger
logger = get_logger(__name__)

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

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
            transformers=[CustomTransformer],
        )

        # 2.2.1.记录AIMessage的ID和引用信息
        final_message_id: str | None = None
        additional_info: AdditionalInfo = {}

        async for event in stream:
            logger.info(event)
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.content, event="message")
                elif data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")
                elif data.get('event') == 'message-start' and data.get('id'):
                    # 第一个消息片段会传递Message的id
                    final_message_id = data.get('id')

            if method == 'custom':
                data = event["params"]["data"]
                if isinstance(data, dict) and data.get("type") == "additional_info":
                    additional_info = data.get("data", {})
                    yield ServerSentEvent(data=additional_info, event="additional_info")

        if final_message_id and additional_info:
            # 将additional_info更新到state中
            await self.agent.aupdate_state(
                config,
                {"additional_info": {final_message_id: additional_info}}
            )
        # 2.6.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

根 Graph 自己生成的 fallback、转人工等回复从 `stream.messages` 读取；保险顾问和闲聊子 Agent 的回复从 `subgraph.messages` 读取。这样才能继续保持真正的逐字流式输出。

#### 7.1.3 恢复历史引用

查询历史消息时，从 State 中取出 `additional_info`，再根据每条 AI 消息的 id 找到对应引用。修改 `app.modules.chat_thread.service.py` 中的 `get_history()`：

```Python
async def get_history(
    self,
    thread_id: UUID,
    user_id: int,
) -> ChatHistoryResponse:
    thread = await self.repository.find_owned(thread_id, user_id)
    if thread is None:
        raise ChatThreadNotFoundError

    config = {"configurable": {"thread_id": str(thread_id)}}
    snapshot = await self.agent.aget_state(config)
    additional_infos = snapshot.values.get("additional_info", {})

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
                    content=message.text,
                    additional_info=additional_infos.get(message.id),
                )
            )

    return ChatHistoryResponse(
        thread_id=thread_id,
        messages=messages,
    )
```

### 7.2 人工确认保险方案

保险推荐方案会写入数据库，属于有业务影响的操作，不能仅凭模型判断直接保存。这里使用 LangGraph 的 `interrupt()` 暂停 Agent，把方案交给用户确认。

#### 7.2.1 在 Tool 中发起中断

修改 `app.agents.tools.py` 中的 `save_insurance_plan()`：

```Python
from langgraph.types import interrupt


@tool
async def save_insurance_plan(
    plan: InsurancePlanCreate,
    runtime: ToolRuntime[InsuranceAgentContext],
) -> dict[str, str]:
    """请用户确认后，保存当前保险推荐方案。"""

    decision = interrupt(  # 中断执行，把方案发给用户看看
        {
            "plan": plan.model_dump(mode="json"),
            "confirm_info": "是否确认保存这份保险推荐方案？",
            "action": ["approve", "reject"],
        }
    )
    # 如果用户拒绝，则拒绝向下执行
    if decision.get("action") != "approve":
        return {"message": f"用户取消保存保险方案, 原因:{decision.get('reject_reason')}"}

    async with session_scope() as session:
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

#### 7.2.2 接收确认结果

对话接口既可能接收新的用户消息，也可能接收对上一次中断的确认结果。修改 `app.modules.chat.schemas.py`：

```Python
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """基础对话请求"""

    thread_id: UUID
    message: str | None = Field(default=None, min_length=1)
    decision: dict[str, Any] | None = None
```

然后修改 `app.modules.chat.service.py` 中准备 Graph 输入的部分：

```Python
from collections.abc import AsyncIterator
from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.stream import CustomTransformer
from langgraph.types import Command
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.schemas import AdditionalInfo
from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository
from app.core.logging import get_logger
logger = get_logger(__name__)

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
        if request.decision:
            _input = Command(resume=request.decision)
        else:
            _input = {"messages": [HumanMessage(content=request.message)]}

        config = {"configurable": {"thread_id": str(request.thread_id)}}

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
            transformers=[CustomTransformer],
            context = {"user_id": user_id}
        )

        # 2.2.1.记录AIMessage的ID和引用信息
        final_message_id: str | None = None
        additional_info: AdditionalInfo = {}

        async for event in stream:
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.content, event="message")
                elif data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")
                elif data.get('event') == 'message-start' and data.get('id'):
                    # 第一个消息片段会传递Message的id
                    final_message_id = data.get('id')

            if method == 'custom':
                data = event["params"]["data"]
                if isinstance(data, dict) and data.get("type") == "additional_info":
                    additional_info = data.get("data", {})
                    yield ServerSentEvent(data=additional_info, event="additional_info")

        interrupts = await stream.interrupts()
        for item in interrupts:
            yield ServerSentEvent(data=item.value, event="interrupt")

        if final_message_id and additional_info:
            await self.agent.aupdate_state(
                config,
                {"additional_info": {final_message_id: additional_info}}
            )
        # 2.6.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

#### 7.2.3 查询会话历史的 interrupt

查询会话历史时也需要把 interrupt 查出来，以防用户未处理完成 interrupt 就意外终止了对话。

修改 `app.modules.chat_thread.service.py` 中的 `get_history()`：

```Python

class ChatThreadService:

    # ...略

    async def get_history(
        self,
        thread_id: UUID,
        user_id: int,
    ) -> ChatHistoryResponse:
        # 1.校验会话归属
        thread = await self.repository.find_owned(thread_id, user_id)
        if thread is None:
            raise ChatThreadNotFoundError

        # 2.读取Agent最新状态
        config = {"configurable": {"thread_id": str(thread_id)}}
        snapshot = await self.agent.aget_state(config)

        # 3.读取additional_info
        additional_infos = snapshot.values.get("additional_info", {})

        # 4.处理消息历史
        messages = []
        for message in snapshot.values.get("messages", []):
            # 4.1.只保留用户消息和AI消息
            if isinstance(message, HumanMessage):
                role = "user"
            elif isinstance(message, AIMessage):
                role = "assistant"
            else:
                continue

            # 4.2.组装信息
            if message.text:
                messages.append(
                    ChatMessageResponse(
                        role=role,
                        content=message.text,
                        additional_info=additional_infos.get(message.id),
                    )
                )

        # 5.处理interrupt
        interrupts = None
        if hasattr(snapshot, 'interrupts') and snapshot.interrupts:
            interrupts = snapshot.interrupts
        elif hasattr(snapshot, 'tasks') and snapshot.tasks:
            for task in snapshot.tasks:
                if hasattr(task, 'interrupts') and task.interrupts:
                    interrupts = task.interrupts
                    break


        return ChatHistoryResponse(
            thread_id=thread_id,
            messages=messages,
            interrupt = interrupts[0].value if interrupts else None
        )
```

## 8. 测试

启动服务后，与客服对话，当确认方案后，会看到 AI 的方案确认框：

![image.png](图片/Day11/image%206.png)
