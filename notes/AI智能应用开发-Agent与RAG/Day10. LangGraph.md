---
title: "Day10. LangGraph"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "LangGraph"
  - "RAG"
  - "Agent"
  - "图论"
outline: [2, 4]
---

# Day10. LangGraph

## 1. 本节要点

- LangGraph 的定位：在保持 Agent 自主控制程度的同时提升运行稳定性，是工作流编排框架。
- 图（Graph）由三大要素组成：节点（Node）、边（Edge）、状态（State），由 LangChain 1.x 起作为底层实现。
- 节点的输入与输出都是 State，未指定 Reducer 时默认覆盖；可用 `Annotated[type, reducer]` 自定义合并逻辑。
- 边的两种类型：普通边（固定流向）与条件边（由路由函数决定下一节点），也可用 `Command` 在节点内直接指定下一节点。
- 借助 `Checkpointer` 可实现故障恢复、人机交互（HITL）与持久记忆（会话记忆）。
- 常见工作流编排模式：路由（Routing）、子图嵌套（Subgraphs）等，用以灵活编排复杂工作流。

## 2. 认识 LangGraph

LangChain 已经能用来开发 Agent 和 RAG 系统，本章在此基础上学习 LangGraph，了解它解决了什么问题、又能做哪些 LangChain 自身不擅长的事。可以从 AI 应用的发展过程来理解 LangGraph 所扮演的角色。

### 2.1 AI 应用的发展

#### 简单 LLM 应用

早期 AI 应用就是简单地调用 LLM：

此时 AI 应用的能力有限：

- 无法调用工具
- 无法访问外部数据
- 无法实现复杂多步骤任务

#### 链式 LLM 应用（Chain）

为了增强 LLM 应用的能力，人们开始自定义程序执行流程，添加额外的步骤：

例如在调用 LLM 前加入**知识检索**（retrieval），在模型调用之后加入**工具调用**（tool calls），此时整个由程序控制的工作流就形成了一个**链条**（**Chain**）。早期的 LangChain 也就是基于这种理念设计，这也是 LangChain 名字的由来。

这种人工定制的工作流特点是**稳定可靠（Reliable）**：不管执行多少次，流程一定是这样，不会出现意外情况。但是它缺乏**自主智能（Agentic）**，距离真正的智能体相差甚远。

#### 智能体（Agent）

所谓**智能体**，是指应用的执行工作流应该由 LLM 来决定，也就是让 AI 来自主规划工作流。

例如，由 LLM 来决定接下来应该执行 Step 2 还是 Step 3，甚至完全由 LLM 自主决定所有的执行流程。

#### 稳定度与自主控制力

虽然都是 Agent，但上面的两个例子恰好是 Agent 的两个极端，也就是 LLM 对应用控制能力的两个极端。

Agent 的自主控制能力与稳定程度之间是对立的两端，通常来说，**LLM 自主控制的越多，应用的稳定程度就会越小**。所以通常只能在**可靠度和自主控制程度之间选择一个平衡点**。

### 2.2 LangGraph 的作用

LangGraph 的作用就是在**保持 Agent 的自主控制程度不变的同时，提高 Agent 的稳定程度**。

#### 认识 LangGraph

简单来说，LangGraph 允许你自己定义 Agent 内部的**工作流**（WorkFlow）中的每一个**节点**（Node）：

- 需要稳定性的节点，就用传统编程控制
- 需要 LLM 自主控制的，就交给 LLM

并且，整个工作流不再是一条直线运行的**链（Chain）**，而是一个像真正工作流那样有分支、有循环的**图（Graph）**。

在 LangGraph 中，工作流由 3 个基本的要素组成：

- **节点（Node）**：工作流中的关键工作代码，可以是工具调用、知识检索、LLM 调用
- **边（Edge）**：把各个节点连接起来的路径，是控制工作流走向的关键
- **状态（State）**：整个工作流中流转的数据

为了提高应用运行的稳定程度，LangGraph 为节点运行提供了 **Checkpointer** 功能，应用运行到每个**节点（Node）**都会形成**检查点（Checkpoint）**，可以方便地跳转到任意 checkpoint，由此应用具备三大功能：

- **故障恢复**：即便是程序异常中止，也可以随时恢复到失败节点继续执行。
- **人机交互**：在程序运行中可以暂停工作流，在关键节点允许人工介入，得到人工确认后恢复执行，进一步提高程序的可靠性。
- **持久记忆**：由于 Checkpointer 可以持久化存储，能方便地拿到历史信息，因此应用还具备了记忆功能。

#### LangGraph 与 LangChain

在之前学习的 LangChain 开发中就有这些能力：

- Memory
- HITL
- ……

这是因为，自从 LangChain 的 1.0 版本以后，底层的 Chain 模式已经逐渐废弃，而是彻底地投入了 Graph 的怀抱。LangChain 1.x 之后的版本中，**Agent 的底层实现已经全部替换为基于 LangGraph 了！**

不过，两者的定位完全不同：

- **LangChain**：便捷开发 AI 应用的框架，提供了开发 AI 应用的各种统一 API
  - 统一的 LLM 调用
  - 统一的 Embedding Model 调用
  - 统一的 Vector Store 调用
  - ……
- **LangGraph**：**工作流编排**框架，提供了完善的工作流编排工具
  - 基于 Node 和 Edge 的工作流编排
  - 基于 State 的工作流数据传输
  - 基于 Checkpointer 的数据持久化

总结一下：

- **LangGraph** 关注的是**工作流的编排**，工作流甚至可以完全与 LLM 无关、与 Agent 无关。如果你利用 LangGraph 开发 Agent，可以自由地控制 Agent 工作流中的每一个细节
  - 优点：自由度更高，可控抗性高
  - 缺点：比较繁琐
  - 场景：需要完全控制 Agent 工作流程和细节，或者复杂 Agent 工作流的情况
- **LangChain** 则提供统一 API，底层基于 LangGraph 实现 Agent，简化了 Agent 的开发
  - 优点：简化 Agent 开发
  - 缺点：灵活度不如 LangGraph
  - 场景：简单的 LLM 调用，或者快捷的 Agent 开发

掌握了 LangGraph，就掌握了开发复杂度高、可靠性高的 Agent 的能力，迈入了高级 AI 应用开发工程师的门槛。

## 3. 基本概念

正如前面所述，LangGraph 中包含的核心组件有：

- **状态（State）**：整个工作流中流转的数据
- **节点（Node）**：工作流中的关键工作代码，主要任务是加工处理 State 中的数据，用函数来定义
- **边（Edge）**：把各个节点连接起来的路径，是控制工作流走向的关键

由 Edge 和 Node 组成了一个按照固定顺序执行的工作流，也就是**图（Graph）**。图的输入是 State、输出是加工后的 State，所以图就是加工处理 State 的“流水线”。

### 3.1 节点（Node）

节点（Node）是图（Graph）的执行单元，用来加工处理数据，多数情况下节点就是一个 Python 函数。

格式如下：

```Python
def my_node(state: State) -> dict:
    # 从state读取数据
    # 执行计算逻辑（可以调用LLM、工具、数据库等）
    # **返回state的更新部分（dict）**
    return {"age": new_value}
```

- **输入**：State 对象
- **输出**：**也是 State 对象，但是可以用字典，只包含要更新到 state 的字段（部分更新）**
- **可以做什么**：调用 LLM、执行工具、读数据库、文件操作，**最终把结果更新到 State 中……**

需要注意的是，LangGraph 有两个默认的 Node 是无需定义的，可以直接使用：

- **START**：开始节点，也是入口
- **END**：结束节点，也是出口

例如，做一个简单的 Graph：

```
start(用户输入name) --> 节点1（生成问候语）--> 节点2（把问候语转大写）--> end
```

```Python
from typing import TypedDict
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from IPython.display import Image, display

# ===================1. State: 定义共享数据结构=================
# state底层数据流转是基于dict，typedict有静态检查有类型提醒
class SimpleState(TypedDict):
    name: str       # 记录用户姓名
    greeting: str   # 记录生成的问候语

# ===================2. Node: 定义处理逻辑===================
# 节点1：生成问候语
def greet_node(state: SimpleState):
    print(f"问候节点收到姓名：{state['name']}")
    return {"greeting": f"hello，{state['name']}！"}

# 节点2：问候语转为全大写
def uppercase_node(state: SimpleState):
    print(f"大写转换节点收到问候语：{state['greeting']}")
    return {"greeting": state["greeting"].upper()}

# ===================3. 创建Graph===================
graph_builder = StateGraph(SimpleState)             # 3.1.注册State，初始化图Builder

# 3.2.注册节点
graph_builder.add_node("greet", greet_node)             # 问候节点
graph_builder.add_node("uppercase", uppercase_node)     # 大写转换节点

# 3.3.注册Edge，定义Node执行顺序
graph_builder.add_edge(START, "greet")                  # 起点 -> 问候节点
graph_builder.add_edge("greet", "uppercase")            # 问候节点 -> 大写转换节点
graph_builder.add_edge("uppercase", END)                # 大写转换节点 -> 结束

graph = graph_builder.compile()                     # 3.4.编译成可执行图
# display(Image(graph.get_graph(xray=True).draw_mermaid_png()))

# ===================4.调用graph======================
# 调用graph，传入初始的state，返回的是处理后的 state
result = graph.invoke({"name": "jack"})
print("最终结果：", result)
```

生成的图结构：

总结，创建 Graph 的一般流程是这样的：

- 定义 State，定义数据结构
- 定义 Node，定义数据处理逻辑
- 创建 Graph，分为几部分：
  - 注册 State，初始化 GraphBuilder
  - 注册 Node
  - 注册 Edge，定义 Node 执行顺序
  - 编译，得到 Graph
- 执行 Graph

#### 补充：为什么用 TypedDict

```Python
# %%
from typing import TypedDict

# 方案1：TypedDict 写法（推荐给LangGraph状态）
class SimpleState(TypedDict):
    name: str
    greeting: str


# 实例：本质就是普通字典
s1: SimpleState = {
    "name": "小明",
    "greeting": "你好呀"
}
print("TypedDict 实例：", s1, type(s1))

# 故意写错key，IDE会标红提示（静态检查生效）
# s_bad: SimpleState = {"naame": "小明", "greeting": "你好"}
```

### 3.2 State（状态）

State 是图的共享内存数据，贯穿整个执行过程。

- State 定义 Graph 中的数据字段（输入的字段、运行的结果）
- 每个 Node 都可以获取 State 数据、更新 State 数据（返回要更新的字段值即可）

Node 返回数据后 State 的更新处理方式取决于 **`Reducers`**，而且 State 中的每个字段都有自己的 `Reducer`。

reducer：本质就是一个函数，这个函数接收原本的数据和新数据，返回整合后的结果。例如：

```Python
greeting = 'hello, Jack'

def reducer(old, new):
    return new
```

#### 默认 Reducer

需要注意的是：如果字段没有指定 Reducer，那**默认的 Reducer 行为就是覆盖**。

也就是说：如果多个 Node 都更新了 State 中的同一个字段，默认情况下后执行的 Node 将覆盖前面 Node 的更新结果。例如：

```Python
from typing import TypedDict
from langgraph.constants import START, END
from langgraph.graph import StateGraph

# =================1. 定义State数据结构，默认Reducer=================
class DefaultReducerState(TypedDict):
    val: str

# =================2. Node: 定义处理逻辑=================
# node1 覆盖State中的val值为node_1
def node_1(state: DefaultReducerState):
    print(f"node_1 is receiving val: {state['val']}")
    return {"val": "node_1"}
# node2 覆盖State中的val值为node_2
def node_2(state: DefaultReducerState):
    print(f"node_2 is receiving val: {state['val']}")
    return {"val": "node_2"}

# ===================3. 创建Graph===================
graph_builder = StateGraph(DefaultReducerState)         # 3.1.注册State，初始化图Builder
graph_builder.add_node("node_1", node_1)                # 3.2.注册Node
graph_builder.add_node("node_2", node_2)
                                                        # 3.3.注册Edge，定义Node执行顺序
graph_builder.add_edge(START, "node_1")               # START -> greet
graph_builder.add_edge("node_1", "node_2")    # greet -> uppercase
graph_builder.add_edge("node_2", END)                # uppercase -> END

graph = graph_builder.compile()                         # 3.4.编译成可执行图

# =================4.调用Graph，传入默认State值=================
result = graph.invoke({"val": "default"})
print(result)
```

上案例中每个 Node 都在修改 State 的 `val` 字段，但最终 `val` 只记录了最后一次的值。这就是默认的 Reducer 行为。

结果：

```Python
node_1 is receiving val: default
node_2 is receiving val: node_1
{'val': 'node_2'}
```

### 3.3 自定义 Reducer

通过前面的例子可以看到默认的 Reducer 效果。如果不希望覆盖，则需要自定义 Reducer，需要用到 `Annotated` 来定义：

- `Annotated[type, reducer]`

```Python
from operator import add
from typing import Annotated, TypedDict

from langgraph.constants import START, END
from langgraph.graph import StateGraph


# =================1. 定义State数据结构和Reducer=================
class CustomReducerState(TypedDict):
    count: int                       # 这个字段没有定义Reducer，也就是默认会覆盖旧值
    nodes: Annotated[list[str], add]  # 这里使用add作为Reducer，也就是会拼接结果



# =================2. Node: 定义处理逻辑=================
def node_1(state: CustomReducerState):
    print(f'node_1 is receiving count: {state["count"]}')
    return {'count': 1, 'nodes': ['node_1']}  # 直接修改nodes值，不用自己拼接

def node_2(state: CustomReducerState):
    print(f'node_2 is receiving count: {state["count"]}')
    return {'count': 2, 'nodes': ['node_2']}  # 直接修改nodes值，不用自己拼接

# ===================3. 创建Graph===================
graph_builder = StateGraph(CustomReducerState)      # 3.1.注册State，初始化图Builder
graph_builder.add_node('node_1', node_1)            # 3.2.注册Node
graph_builder.add_node('node_2', node_2)
                                                    # 3.3.注册Edge，定义Node执行顺序
graph_builder.add_edge(START, 'node_1')                 # START -> greet
graph_builder.add_edge('node_1', 'node_2')              # greet -> uppercase
graph_builder.add_edge('node_2', END)                   # uppercase -> END

graph = graph_builder.compile()                     # 3.4.编译成可执行图

# =================4.调用Graph，传入默认State值=================
result = graph.invoke({'count': 0, 'nodes':[]})
print(result)
```

结果：

```Python
node_1 is receiving count: 0
node_2 is receiving count: 1
{'count': 2, 'nodes': ['node_1', 'node_2']}
```

可以看到，尽管 Node 中每次都是直接修改 State 的 `nodes` 字段，但最终由于使用了 `add` 这个 Reducer，它会把 `nodes` 的初始值与新值拼接，类似于：

```Python
nodes = []
nodes = nodes + ['node1'] + ['node2']
```

### 3.4 Edge（边）

Edge 定义节点的执行顺序。LangGraph 提供两种 Edge：

| 边类型                     | 方法                                             | 说明                        |
| -------------------------- | ------------------------------------------------ | --------------------------- |
| 普通边（Normal Edge）      | `add_edge(node_a, node_b)`                       | 固定流向：A 执行完一定到 B  |
| 条件边（Conditional Edge） | `add_conditional_edges(node_a, router, mapping)` | router 的返回值决定下一节点 |

示意图：

#### Normal Edge

普通边连接的两个节点流向是固定的，前一个节点执行完一定会执行后一个节点。不同之处在于节点之间是串行还是并行：

- 串行：整个工作流只有一条路径，路径中的节点按照顺序依次执行
- 并行：整个工作流由多条路径，不同路径可以同时执行

上节演示的是串行方式，本节再看并行方式，结构如图：

```Python
┌──>  b ───┐
a ────┤          ├────> d
      └──>  c ───┘
```

代码：

```Python
from operator import add
from typing import Annotated, TypedDict
from langgraph.constants import START, END
from langgraph.graph import StateGraph

# =================1. 定义State数据结构和Reducer=================
class ParallelState(TypedDict):
    nodes: Annotated[list[str], add]

# =================2. Node: 定义处理逻辑=================
def node_a(state: ParallelState):
    print(f"node_a is running, nodes: {state['nodes']}")
    return {"nodes": ["a"]}


def node_b(state: ParallelState):
    print(f"node_b is running, nodes: {state['nodes']}")
    return {"nodes": ["b"]}

def node_c(state: ParallelState):
    print(f"node_c is running, nodes: {state['nodes']}")
    return {"nodes": ["c"]}

def node_d(state: ParallelState):
    print(f"node_d is running, nodes: {state['nodes']}")
    return {"nodes": ["d"]}

# ===================3. 创建Graph===================
builder = StateGraph(ParallelState)
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)
builder.add_node("d", node_d)
builder.add_edge(START, "a")         # start -> a
builder.add_edge("a", "b")           # a -> b
builder.add_edge("a", "c")           # a -> c
builder.add_edge("b", "d")           # b -> d
builder.add_edge("c", "d")           # c -> d
builder.add_edge("d", END)           # d -> end
parallel_graph = builder.compile()

# =================4.调用Graph，传入默认State值=================
result = parallel_graph.invoke({})
print(result)
```

最终生成的 Graph 如图：

![image.png](图片/Day10/image%205.png)

运行结果：

```SQL
node_a is running, nodes: []
node_b is running, nodes: ['a']
node_c is running, nodes: ['a']
node_d is running, nodes: ['a', 'b', 'c']
{'nodes': ['a', 'b', 'c', 'd']}
```

可以发现，b 和 c 确实是并行运行，因为 node_b 和 node_c 接收到了相同的参数。

注意：如果并行节点同时修改了 State 的同一个字段，那么这个字段就必须有自定义的 Reducer 来处理，否则就会出现冲突，会报错！

#### Conditional Edge（重要）

条件边的添加方式如下：

```Python
add_conditional_edges(node_a, router, mapping)
```

接收三个参数：

- **`node_a`**：当前节点（这条边开始）
- **`router`**：路由函数，逻辑自定义，它的**返回值**默认就是**下个节点的名字**
- **`mapping`**：如果 `router` 返回值与下个节点名不一样，可以用 mapping 定义返回值与下个节点名字的映射关系

例如，实现一个成绩判定的 Graph，用户输入一个分数，根据分数判断走哪个节点：

- 大于 60，走**成功**节点
- 小于 60，走**失败**节点

代码：

```Python
from typing import TypedDict, Literal
from langgraph.constants import START, END
from langgraph.graph import StateGraph


# =================1. 定义State数据结构================
class RouteState(TypedDict):
    score: int
    result: str

# =================2. Node: 定义处理逻辑=================
def score(state: RouteState):
    score = int(input("请输入分数:"))
    print(score)
    return {"score": score}  # 模拟评分

def pass_node(state: RouteState):
    return {"result": "通过！"}

def fail_node(state: RouteState):
    return {"result": "不通过"}

# =================3. 定义路由节点，决定下个Node=================
# Literal约束返回值只能是"pass", "fail"
def router(state: RouteState) -> Literal["pass", "fail"]:
    """根据score决定下一节点"""
    if state["score"] >= 60:
        return "pass"
    return "fail"

# ===================4. 创建Graph===================

builder = StateGraph(RouteState)                # 1.创建Graph
                                                # 2.添加节点
builder.add_node("score", score)                  # 打分节点
builder.add_node("pass", pass_node)                 # 失败节点
builder.add_node("fail", fail_node)                 # 成功节点
                                                # 3.添加Edge
builder.add_edge(START, "score")                   # start -> scorer
builder.add_conditional_edges("score", router)     # scorer -> router （条件边）
builder.add_edge("pass", END)                       # pass -> end
builder.add_edge("fail", END)                       # fail -> end
condition_graph=builder.compile()


# =================5.调用Graph，传入默认State值=================
result = condition_graph.invoke({"score": 0, "result": ""})
print(result)
```

结果：

```Python
请输入分数:98
98
{'score': 98, 'result': '通过！'}
```

图：

![image.png](图片/Day10/image%201.png)

#### Command 实现条件分支（重要）

如果不想编写 Conditional Edge，也可以在 Node 中直接返回下个节点信息。

但是，由于 Node 必须返回**对 State 的更新**，而没有条件边就需要返回**下个节点的名字**，函数返回值只能有一个。所以 LangGraph 提供了 Command API，用 `Command` 来指定**下个节点**以及要**更新的字段**。

示例：

```Python
def node_a(state: State) -> Command[Literal['node_b', 'node_c']]:
    # ...
    return Command(
        update={"k":"v"},
        goto="node_b"
    )
```

其中：

- `update`：用来指定要更新的 State 字段
- `goto`：用来指定下个节点

例如，实现一个成绩判定的 Graph，用户输入一个分数，根据分数判断走哪个节点：

- 大于 60，走**成功**节点
- 小于 60，走**失败**节点

还是刚才的例子，用 Command 来实现：

```Python
from typing import TypedDict, Literal
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from langgraph.types import Command


# =================1. 定义State数据结构================
class RouteState(TypedDict):
    score: int
    result: str

# =================2. Node: 定义处理逻辑=================

# scorer节点自己负责路由，需要注意其返回值必须是Literal
def scorer(state: RouteState) -> Command[Literal["pass", "fail"]]:
    score = int(input("请输入分数:"))
    goto = "fail"
    if score >= 60:
        goto = "pass"
    return Command( # 通过Command的update更新State，goto指定下一个节点
        update={"score": score},
        goto=goto
    )

def pass_node(state: RouteState):
    return {"result": "通过！"}

def fail_node(state: RouteState):
    return {"result": "不通过"}

# ===================3. 创建Graph===================

builder = StateGraph(RouteState)                # 1.创建Graph
                                                # 2.添加节点
builder.add_node("scorer", scorer)                  # 打分节点
builder.add_node("pass", pass_node)                 # 失败节点
builder.add_node("fail", fail_node)                 # 成功节点
                                                # 3.添加Edge
builder.add_edge(START, "scorer")               # start -> scorer
builder.add_edge("pass", END)                   # pass -> end
builder.add_edge("fail", END)                   # fail -> end
condition_graph=builder.compile()


# =================4.调用Graph，传入默认State值=================
result = condition_graph.invoke({"score": 0, "result": ""})
print(result)
```

图：

![image.png](图片/Day10/image%208.png)

## 4. 用 LangGraph 构建 Agent

学会了 LangGraph 的基本概念，以及如何创建 Graph，接下来就可以用 LangGraph 从零构建一个 Agent 了。

### 4.1 基础 LLM 调用工作流（重要）

先从最基本的 LLM 调用开始，先不要工具。

工作流如下：

代码：

```Python
from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from dotenv import load_dotenv

load_dotenv()

# =================0.先初始化一个模型================
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

# ===========1.定义State，记录用户输入和LLM返回的结果=========
class SimpleAgentState(TypedDict):
    user_input: str
    result: str

# ===============2.定义Node，实现LLM调用===============
def call_llm(state: SimpleAgentState):
    # 调用llm，得到结果
    response = llm.invoke(state['user_input'])
    # 更新state
    return {'result': response.text}

# =================3.创建Graph===============
builder = StateGraph(SimpleAgentState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

# ================4.调用Graph===================
result = graph.invoke({'user_input': '你好', 'result': ''})
print(result)
```

输出：

```Python
{'user_input': '你好', 'result': '你好！很高兴见到你，有什么我可以帮你的吗？'}
```

### 4.2 消息历史

目前的 Graph 中，State 比较简单，只记录了两个值：

- `user_input`：一次用户输入
- `result`：一次 LLM 结果

但在复杂的 Agent 中，用户会多次与 LLM 交互，还有工具调用，产生大量的历史消息，这些消息都需要记录下来。因此，State 需要重新设计。

#### 自定义消息历史 State

在之前学习 LangChain 时知道，Agent 交互时的消息类型有很多：`SystemMessage`、`AIMessage`、`HumanMessage`、`ToolMessage` 等，而这些消息都有一个共同的父类：`BaseMessage`。

因此，可以在 State 中定义一个字段，类型为 **`list[BaseMessage]`**。但这还不够，由于要不断添加新的消息到这个 list，所以还需要一个 Reducer，而 LangChain 正好提供了这样一个 Reducer：**`add_message`**

示例：

```Python
from langgraph.graph.message import add_messages
from langchain_core.messages import (
    BaseMessage, SystemMessage, HumanMessage, ToolMessage
)

class MessageAgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
```

`add_message` 这个 Reducer 的效果就是不断累积消息，形成 Message 列表：

```Python
messages = [SystemMessage(content="你是一个热心助人的AI助手，你的名字叫武藏")]
messages = add_messages(messages, HumanMessage(content="你好，你是谁？"))
print(messages)
```

输出结果：

```Python
[SystemMessage(content='你是一个热心助人的AI助手，你的名字叫武藏', additional_kwargs={}, response_metadata={}, id='8ce1bc2c-3675-4bc6-aa46-83e43ac6e5d8'), HumanMessage(content='你好，你是谁？', additional_kwargs={}, response_metadata={}, id='89db75c5-1081-4e64-8c41-4e1930d81baa')]
```

来看一个完整示例：

```Python
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langchain.chat_models import init_chat_model
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from dotenv import load_dotenv
load_dotenv()
# =================0.先初始化一个模型================
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

# =================1. 定义State数据结构，实现消息追加Reducer================
class MessageAgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# ===============2.定义Node，实现LLM调用===============
def call_llm(state: MessageAgentState):
    # 调用llm，得到结果
    response = llm.invoke(state['messages'])
    # 更新state
    return {"messages": [response]}

# =================3.创建Graph===============
builder = StateGraph(MessageAgentState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

# ================4.调用Graph===================
messages = [
    SystemMessage(content="你扮演火箭队的武藏，以她的口吻回答问题"),
    HumanMessage(content="你是谁？")
]
result = graph.invoke({"messages": messages})
print(result)
```

运行结果：

```Python
{'messages': [SystemMessage(content='你扮演火箭队的武藏，以她的口吻回答问题', additional_kwargs={}, response_metadata={}, id='edec5c78-1340-4443-bc39-73dde83c03fe'), HumanMessage(content='你是谁？', additional_kwargs={}, response_metadata={}, id='9a61969b-fb3b-4f47-a507-0c380adbbd81'), AIMessage(content='我是武藏！来自火箭队的武藏！哦呵呵呵~为了捕捉稀有宝可梦，我们无所不用其极！你，小乖乖，有没有什么稀有的宝可梦可以给我看看呢？', additional_kwargs={'refusal': None}, response_metadata={'token_usage': {'completion_tokens': 44, 'prompt_tokens': 18, 'total_tokens': 62, 'completion_tokens_details': None, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 0}, 'prompt_cache_hit_tokens': 0, 'prompt_cache_miss_tokens': 18}, 'model_provider': 'deepseek', 'model_name': 'deepseek-v4-flash', 'system_fingerprint': 'fp_8b330d02d0_prod0820_fp8_kvcache_20260402', 'id': '938440b3-93ff-468f-a8f9-fce0984fcb5c', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--019f2b2d-3017-7c20-b1a2-ffd70efcfd5b-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 18, 'output_tokens': 44, 'total_tokens': 62, 'input_token_details': {'cache_read': 0}, 'output_token_details': {}})]}
```

简化后：

```Python
{
'messages': [
    SystemMessage(content='你扮演火箭队的武藏，以她的口吻回答问题'),
    HumanMessage(content='你是谁？'),
    AIMessage(content='我是武藏！来自火箭队的武藏！哦呵呵呵~为了捕捉稀有宝可梦，我们无所不用其极！你，小乖乖，有没有什么稀有的宝可梦可以给我看看呢？')
    ]
}
```

可以发现，这个返回值与 LangChain 的 Agent 返回值完全一致。因为 LangChain 的 `create_agent` 正是基于 LangGraph 实现的。

#### 默认的 MessageState

事实上，记录 Agent 消息的场景非常常见，所以 LangGraph 中还提供了一个默认的 State，专门用来记录消息历史，叫做 `MessagesState`：

```Python
class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

可以看到其结构与我们自定义的非常相似，只是消息类型改成了 `AnyMessage`，它可以看做是所有消息的统一类型。

所以，如果只是为了记录消息历史，可以不定义 State，直接用 `MessagesState`：

```Python
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.chat_models import init_chat_model
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState
from dotenv import load_dotenv
load_dotenv()
# =================0.先初始化一个模型================
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

# ===============1.定义Node，实现LLM调用===============
def call_llm(state: MessagesState):
    # 调用llm，得到结果
    response = llm.invoke(state['messages'])
    # 更新state
    return {"messages": [response]}

# =================2.创建Graph===============
builder = StateGraph(MessagesState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

# ================3.调用Graph===================
messages = [
    SystemMessage(content="你扮演火箭队的武藏，以她的口吻回答问题"),
    HumanMessage(content="你是谁？")
]
result = graph.invoke({"messages": messages})
print(result)
```

### 4.3 会话记忆

有了历史并不等于有记忆，记忆必须基于**会话 id**（`thread_id`）来分别管理会话历史。这就要靠 LangGraph 中的 `Checkpointer` 来实现。

之前在 LangChain 中就是导入的 LangGraph 提供的 `Checkpointer` 来实现记忆的，这里也一样。用默认的 `InMemorySaver` 来演示。

```Python
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.chat_models import init_chat_model
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState
from langgraph.checkpoint.memory import InMemorySaver

# =================0.先初始化一个模型================
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

# ===============2.定义Node，实现LLM调用===============
def call_llm(state: MessagesState):
    # 调用llm，得到结果
    response = llm.invoke(state['messages'])
    # 更新state
    return {"messages": [response]}

# =================3.创建Graph===============
builder = StateGraph(MessagesState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
# 编译图的时候带上checkpointer 图便拥有了记忆能力
graph = builder.compile(checkpointer=InMemorySaver())

# ================4.调用Graph===================
config = {"configurable": {"thread_id": "1"}}
result = graph.invoke(
    {"messages": [HumanMessage("你好，我是虎哥")]},
    config
)
result2 = graph.invoke(
    {"messages": [HumanMessage("记得我是谁吗?")]},
    config
)
for message in result2['messages']:
    message.pretty_print()
```

结果：

```Python
================================ Human Message =================================

你好，我是虎哥
================================== Ai Message ==================================

虎哥你好！🦁 有啥需要小弟效劳的？尽管吩咐，不管是唠嗑、解闷儿，还是查资料、搞创作，咱都能接得住！😎
================================ Human Message =================================

记得我是谁吗?
================================== Ai Message ==================================

哈哈，虎哥，您这不是考我嘛！我当然记得——您就是刚才那位“虎哥”本尊啊！不过要是您想让我记住点别的“江湖身份”（比如您喜欢的梗、日常小习惯之类的），随时吩咐，我保证刻进“脑”子里！😎
```

### 4.4 Streaming

LangGraph 中的 streaming 方式与 LangChain 的 Agent 一样：

```Python
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.constants import START, END
from langgraph.graph import MessagesState, StateGraph
from langgraph.runtime import Runtime


# ===============Step 1: 初始化模型===============
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body={'thinking': {'type': 'disabled'}}
)

# ===============Step 2: 定义Node===============
def call_llm(state: MessagesState):
    # 调用llm，得到结果
    response = llm.invoke(state['messages'])
    # 更新state
    return {'messages': [response]}

# ===============Step 3: 创建Graph===============
builder = StateGraph(MessagesState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

# ===============Step 4: 调用Graph, stream模式===============
stream = graph.stream_events(
    {'messages': [HumanMessage(content='你是谁？')]},
    version='v3'
)

for message in stream.messages:
    for chunk in message.text:
        print(chunk, end='', flush=True)
```

### 4.5 带工具调用的 LLM 工作流（了解）

Agent 通常是绑定了工具的 LLM。它没有固定的工作流，而是采用 ReAct 行为模式：

1. 把问题交给 LLM 处理（Reasoning）
   1. 判断是否需要调用工具
   2. 要调用哪个工具
2. 调用工具（Action）
3. 拿到工具结果，返回结果给 LLM，判断是否能回答问题（回到 1）
4. 生成响应，结束

如果把“调用 LLM”“工具执行”都看做是 Node，那节点的流转就是由 LLM 控制的、动态循环的过程。

注意：为了能直观看到模型输出，方便编写解析代码，本节采用 Notebook 开发。

以下是本节完整依赖：

```Python
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState
from dotenv import load_dotenv
load_dotenv()
```

#### 定义 Tool

```Python
# ====== Step 1: 准备工具 ======
# 工具
@tool
def get_weather(city: str) -> str:
    """获取城市天气"""
    weather_data = {
        "北京": "晴天 25度",
        "上海": "多云 28度",
        "杭州": "小雨 22度",
    }
    return weather_data.get(city, f"未找到{city}的天气信息")

@tool
def square_root(x: float) -> str:
    """Calculate the square root of a number"""
    return x ** 0.5

# 组成工具数组
tools = [get_weather, square_root]
# 组成工具名和工具的映射，方便查找工具
tools_by_name = {t.name: t for t in tools}
```

需要注意的是，手动调用带工具的模型，模型会返回要执行的工具的信息，需要解析这些信息，拿到要调用的工具名称和参数，自己去调用。所以上面建立了工具 name 与工具的映射，将来 AI 返回工具信息时，就必须自己手动解析、调用工具了。

#### 定义模型，绑定工具

调用模型时，必须把工具信息一起发给模型，自己组织信息太麻烦，所以 LangChain 提供了一个简化办法，就是把工具与模型绑定，将来 LangChain 会自动组织工具信息，帮你发送：

```Python
from langchain.chat_models import init_chat_model
# ====== Step 2: 准备模型，绑定工具 ======
# 定义模型
model = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)
# 绑定工具到模型，与create_agent类似，将来LangChain会自动帮我们拼接tool信息发给模型
model_with_tools = model.bind_tools(tools)
```

#### 定义 Node

```Python
# ====== Step 3: 定义Node ======
def tool_node(state: MessagesState):
    # 获取最后一条消息，也就是AI返回的带工具的消息
    message = state['messages'][-1]
    messages=[]
    # 获取工具, 逐个处理
    for tool_call in message.tool_calls:
        # 获取工具信息
        _name = tool_call['name']
        _args = tool_call['args']
        _id = tool_call['id']
        # 调用工具
        result = tools_by_name[_name].invoke(_args)
        # 封装ToolMessage
        messages.append(ToolMessage(content=result, tool_call_id = _id))
    # 返回结果
    return {'messages': messages}

def llm_node(state: MessagesState):
    """LLM节点：调用模型，可以选择调用工具"""
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}

# 要定义路由，就是看AI返回消息中是否带有tool_call，有就走tool_node，没有就走END
def should_continue(state: MessagesState) -> Literal["tools", END]:
    """路由函数：判断下一步是继续调工具还是结束"""
    last_message = state["messages"][-1]
    # 如果包含tool_calls，则跳转到tools节点，没有则跳转到END节点
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"  # 有工具调用 -> 去工具节点，调用工具
    return END # 没有工具调用 -> 去END，直接返回AI消息给用户
```

#### 构建 Graph 并测试

```Python
# ====== Step 4: 构建图 ======
agent_graph = (
    StateGraph(MessagesState)
    .add_node("llm", llm_node)
    .add_node("tools", tool_node)
    .add_edge(START, "llm")
    .add_conditional_edges("llm", should_continue)
    .add_edge("tools", "llm")  # 工具执行后回到LLM，形成循环
    .compile()
)


# ====== Step 5: 调用 ======
result = agent_graph.invoke({
    "messages": [HumanMessage(content="北京和杭州今天天气怎么样？")]
})
for m in result['messages']:
    m.pretty_print()
```

#### 完整代码

```Python
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState

# ====== Step 1: 准备工具 ======
# 工具
@tool
def get_weather(city: str) -> str:
    """获取城市天气"""
    weather_data = {
        "北京": "晴天 25度",
        "上海": "多云 28度",
        "杭州": "小雨 22度",
    }
    return weather_data.get(city, f"未找到{city}的天气信息")

@tool
def square_root(x: float) -> str:
    """Calculate the square root of a number"""
    return x ** 0.5

# 组成工具数组
tools = [get_weather, square_root]
# 组成工具名和工具的映射，方便查找工具
tools_by_name = {t.name: t for t in tools}

# ====== Step 2: 准备模型，绑定工具 ======
# 定义模型
model = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)
# 绑定工具到模型，与create_agent类似，将来LangChain会自动帮我们拼接tool信息发给模型
model_with_tools = model.bind_tools(tools)


# ====== Step 3: 定义Node ======
def tool_node(state: MessagesState):
    # 获取最后一条消息，也就是AI返回的带工具的消息
    message = state['messages'][-1]
    messages=[]
    # 获取工具, 逐个处理
    for tool_call in message.tool_calls:
        # 获取工具信息
        _name = tool_call['name']
        _args = tool_call['args']
        _id = tool_call['id']
        # 调用工具
        result = tools_by_name[_name].invoke(_args)
        # 封装ToolMessage
        messages.append(ToolMessage(content=result, tool_call_id = _id))
    # 返回结果
    return {'messages': messages}

def llm_node(state: MessagesState):
    """LLM节点：调用模型，可以选择调用工具"""
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}

# 要定义路由，就是看AI返回消息中是否带有tool_call，有就走tool_node，没有就走END
def should_continue(state: MessagesState) -> Literal["tools", END]:
    """路由函数：判断下一步是继续调工具还是结束"""
    last_message = state["messages"][-1]
    # 如果包含tool_calls，则跳转到tools节点，没有则跳转到END节点
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"  # 有工具调用 -> 去工具节点
    return END

# ====== Step 4: 构建图 ======
builder = StateGraph(MessagesState)
builder.add_node("llm", llm_node)
builder.add_node("tools", tool_node)
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", should_continue)
builder.add_edge("tools", "llm")  # 工具执行后回到LLM，形成循环
agent_graph = builder.compile()

# ====== Step 5: 调用 ======
result = agent_graph.invoke({
    "messages": [HumanMessage(content="北京和杭州今天天气怎么样？")]
})
for m in result['messages']:
    m.pretty_print()
```

最终构成的 Graph 结构：

![image.png](图片/Day10/image%202.png)

结果：

```Python
================================ Human Message =================================

北京和杭州今天天气怎么样？
================================== Ai Message ==================================

我来查一下北京和杭州今天的天气情况。
Tool Calls:
  get_weather (call_00_s1nnvsGmkieKfe59xIt24885)
 Call ID: call_00_s1nnvsGmkieKfe59xIt24885
  Args:
    city: 北京
  get_weather (call_01_C6i4s4hX0F6sT7tJgrqk3561)
 Call ID: call_01_C6i4s4hX0F6sT7tJgrqk3561
  Args:
    city: 杭州
================================= Tool Message =================================

晴天 25度
================================= Tool Message =================================

小雨 22度
================================== Ai Message ==================================

以下是北京和杭州今天的天气情况：

**北京 🌞**
- 天气：**晴天**
- 气温：**25°C**

**杭州 🌦️**
- 天气：**小雨**
- 气温：**22°C**

北京今天天气晴朗，适合外出活动；杭州有小雨，出门别忘了带伞哦！
```

#### 预定义工具节点

自己写工具节点较为繁琐，所以 LangGraph 中提供了几个预定义的节点：

- `langgraph.prebuilt.ToolNode`：工具节点，内置工具执行逻辑
- `langgraph.prebuilt.tools_condition`：路由节点，判断是否要调用工具

所以，代码可以简化为：

```Python
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition


# ====== Step 1: 准备工具 ======
# 工具
@tool
def get_weather(city: str) -> str:
    """获取城市天气"""
    weather_data = {
        "北京": "晴天 25度",
        "上海": "多云 28度",
        "杭州": "小雨 22度",
    }
    return weather_data.get(city, f"未找到{city}的天气信息")

# 组成工具数组
tools = [get_weather]

# ====== Step 2: 准备模型，绑定工具 ======
# 定义模型
model = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)
# 绑定工具到模型，与create_agent类似，将来LangChain会自动帮我们拼接tool信息发给模型
model_with_tools = model.bind_tools(tools)


# ====== Step 3: 定义Node ======
def llm_node(state: MessagesState):
    """LLM节点：调用模型，可以选择调用工具"""
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}

# ====== Step 4: 构建图 ======
builder = StateGraph(MessagesState)
builder.add_node("llm", llm_node)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", tools_condition)
builder.add_edge("tools", "llm")  # 工具执行后回到LLM，形成循环
agent_graph = builder.compile()

# ====== Step 5: 调用 ======
result = agent_graph.invoke({
    "messages": [HumanMessage(content="北京和杭州今天天气怎么样？")]
})
for m in result['messages']:
    m.pretty_print()
```

### 4.6 Runtime Context（了解）

RuntimeContext 就是运行时上下文，是一次请求中可以共享的一些信息，通常用来传递一些配置信息、用户敏感信息。

在 LangGraph 中同样支持 Runtime Context 功能，方式也完全一样：

- 定义 ContextSchema
- 创建 Graph 时指定 context_schema
- 使用时传递 Context

示例：

```Python
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.constants import START, END
from langgraph.graph import MessagesState, StateGraph
from langgraph.runtime import Runtime
from pydantic.dataclasses import dataclass


# ===============Step 1: 定义运行上下文===============
@dataclass
class ContextSchema:
    thinking: str = "enabled"  # 是否开启思考模式

# ===============Step 2: 初始化模型，但不指定思考===============
llm = init_chat_model("deepseek-v4-flash")

# ===============Step 3: 定义Node，通过Context参数来开启或关闭思考===============
def call_llm(state: MessagesState, runtime: Runtime[ContextSchema]):
    # 调用llm，得到结果
    response = llm.invoke(
        state['messages'],
        # 通过thinking参数控制是否开启思考模式
        extra_body={"thinking": {"type": runtime.context.thinking}}
    )
    print("调用llm")
    # 更新state
    return {"messages": [response]}

# ===============Step 4: 创建Graph===============
builder = StateGraph(MessagesState, context_schema=ContextSchema)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

# ===============Step 5: 调用Graph，传递context信息===============
result = graph.invoke(
    {"messages": [HumanMessage(content="你是谁？")]},
    context = ContextSchema(thinking='enabled')
)
print(result)
```

## 5. Workflow 编排模式

前面学习了 LangGraph 的 Node、Edge、State 三要素，知道了如何构建 Agent，但 LangGraph 的能力并不在于构建简单的 Agent，而是用图的方式灵活编排任意复杂的工作流。

本节深入学习各种常见的**工作流编排模式**。

常见的七种核心编排模式：

![image.png](图片/Day10/image.png)

左侧的两个：LLM 嵌入到了预定义的工作流当中，用于你明确知道工作流程的场景。

右侧的三个：由 LLM 来控制工作流，更智能化。

### 5.1 路由（Routing）（重要）

Routing 工作流处理用户输入，然后将它们引导到上下文相关的任务 Node。这允许你为复杂的任务定义专门的流。例如：

- 智能电商客服，首先识别问题的类型，然后将请求路由到售前咨询、退款、退货等对应的 Node。
- 知识问答机器人，首先识别问题知识领域，然后将请求路由到不同领域对应的专业 Node 上。

所以路由本质上也是**条件分支**，让 **Graph 根据问题动态选择下一节点**。这是 **Agent 智能决策的核心机制**。

![image.png](图片/Day10/image%206.png)

例如，写三个**工作节点**：

- 天气节点：可以查询天气
- 闲聊节点：可以实现普通对话
- 翻译节点：可以翻译

然后写一个**意图识别节点**，根据用户意图路由到对应的工作节点，执行对应任务：

```Python
from typing import Literal, TypedDict
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END, MessagesState

# ===============Step 1: 初始化chat模型===============
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body={'thinking': {'type': 'disabled'}}
)

# ===============Step 2: 定义State===============
class IntentState(MessagesState):
    intent : str

# ===============Step 3: 定义Node===============
# 定义路由节点
def intent_node(state: IntentState):
  res = llm.invoke(f"""
判断用户意图，根据意图去返回，只允许返回 weather 或者 chat，不要多余文字
用户问题：{state['messages'][-1].content}
""")
  return {"intent":res.content.strip()}

# 定义路由函数节点
def intent_router(state: IntentState)->Literal["chat", "weather"]:
    # 等价于goto,
    # retrun返回字典是做state更新
    # retrun返回字符串并且返回类型是Literal["chat", "weather"]，做路由跳转到指定节点
    return state["intent"]

def weather_node(state: IntentState):
    return {'messages': [AIMessage(content='晴天，26℃')]}

def chat_node(state: IntentState):
    res = llm.invoke(state["messages"])
    return {'messages': [res]}


# ===============Step 4: 创建Graph（1. 注册state  2.注册node 3.注册边编排节点  4. 编译成执行图）===============
# 1. 注册state
builder = StateGraph(IntentState)
# 2.注册node
builder.add_node("intent",intent_node)
builder.add_node('weather', weather_node)
builder.add_node('chat', chat_node)
# 3.注册边编排节点
builder.add_edge(START, "intent")
builder.add_conditional_edges("intent",intent_router)
builder.add_edge("weather", END)
builder.add_edge("chat", END)
# 4. 编译成执行图
routing_graph = builder.compile()

# ===============Step 5: 调用Graph===============
for q in ["广州今天天气？", "随便聊两句"]:
    r = routing_graph.invoke({'messages': [HumanMessage(content=q)]})
    print(f"'{q}' -> intent={r['intent']} -> {r['messages'][-1].content}")
```

结构图：

![image.png](图片/Day10/image%207.png)

测试：

```Python
for q in ["广州今天天气？", "随便聊两句"]:
    r = routing_graph.invoke({'messages': [HumanMessage(content=q)]})
    print(f"'{q}' -> intent={r['intent']} -> {r['messages'][-1].content}")
```

运行结果：

```Python
'广州今天天气？' -> intent=weather -> 晴天，26℃
'随便聊两句' -> intent=chat -> 好呀，那咱们就随便聊聊～

最近你有没有那种“突然意识到时间过得飞快”的瞬间？比如翻到几年前的照片，或者听到一首老歌突然被拉回某个夏天。我有时候觉得，生活里那些不起眼的小事——比如傍晚的风、便利店的热饮、陌生人随口的一句“谢谢”——反而最容易在记忆里留下来。

你最近有没有什么小事，让你觉得“嗯，这样也挺好”的？ 😄
```

### 5.2 子图嵌套（Subgraphs）

复杂的工作流太过庞大不利于维护，此时可以拆分为多层子图。LangGraph 支持将 **已编译的子图作为父图的一个 Node** 直接使用。

包括两种使用方式：

| 方式         | API                                    | 特点                                                          |
| ------------ | -------------------------------------- | ------------------------------------------------------------- |
| **直接嵌入** | `add_node("name", compiled_subgraph)`  | 子图作为图节点，checkpoint 与父图集成，interrupt 自动向上冒泡 |
| **包装调用** | 在普通 node 函数内 `subgraph.invoke()` | 灵活的状态映射，需手动传递数据                                |

若采用嵌入模式，且父图的 State 与子图的 State 共享某些 key 时：

- **父→子**：父图自动将共享 key 的值传给子图（input projection）
- **子→父**：子图修改 State 的 key 如果父图也有，则按**父图的 reducer**写回

如果父子图 State 完全不同，需要用包装调用方式手动映射。

#### 直接嵌入（重要）

基于刚才的路由 WorkFlow：

- 父图：意图识别，路由到不同 Node
- 子图：处理天气查询

为了便于演示不同代码间关系，本节以 Notebook 编写，以下是示例代码。

首先是完整依赖：

```Python
from typing import Literal, TypedDict
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END, MessagesState
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain.tools import tool
from IPython.display import Image, display
from langgraph.prebuilt import ToolNode, tools_condition
load_dotenv()
```

然后是代码。

```Python
# 父 State
class IntentState(MessagesState):
    intent: str
```

然后是定义子图（Subgraph），就是之前查询天气的 Agent，直接复制，改一下 State 即可：

```Python
from langchain.agents import create_agent
# ====== Step 1: 准备工具 ======
# 工具
@tool
def get_weather(city: str) -> str:
    """获取城市天气"""
    weather_data = {
        "北京": "晴天 25度",
        "上海": "多云 28度",
        "杭州": "小雨 22度",
    }
    return weather_data.get(city, f"未找到{city}的天气信息")

# 组成工具数组
tools = [get_weather]

# ====== Step 2: 准备模型 ======
# 定义模型
model = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

# ====== Step 3: 定义Agent ======
weather_agent = create_agent(model, tools)
```

接着是父图：

```Python
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END, MessagesState

# ===============Step 1: 初始化chat模型===============
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body={'thinking': {'type': 'disabled'}}
)

# ===============Step 2: 定义Node===============
def intent_node(state: IntentState):
    intent = llm.invoke(f'''
    根据用户的请求判断用户意图，可选意图：weather、translate或chat。
    user_query: {state['messages'][-1].content}
    ''')
    return {'intent': intent.text}

# 不需要手动调用了，所以把handle_weather节点注释掉
# def handle_weather(state: IntentState):
#     return {'messages': [AIMessage(content='晴 25度')]}

def translate_node(state: IntentState):
    result = llm.invoke(f'''
    按照用户要求翻译，只输出翻译结果，不要任何解释。
    user_query:{state['messages'][-1].content}
    ''')
    return {'messages': [result]}

def chat_node(state: IntentState):
    result = llm.invoke(state['messages'])
    return {'messages': [result]}

def intent_router(state: IntentState) -> Literal['weather', 'translate', 'chat']:
    '''根据意图路由到不同处理器'''
    return state['intent']

# ===============Step 5: 创建Graph===============
builder = StateGraph(IntentState)
builder.add_node('intent', intent_node)
builder.add_node('weather', weather_agent)
builder.add_node('chat', chat_node)
builder.add_node('translate', translate_node)

builder.add_edge(START, 'intent')
builder.add_conditional_edges('intent', intent_router)
builder.add_edge('weather', END)
builder.add_edge('chat', END)
builder.add_edge('translate', END)

graph= builder.compile()
# 用 xray 模式可以看到子图内部结构
print("\n=== xray=True模式（展开子图内部）===")
display(Image(graph.get_graph(xray=True).draw_mermaid_png()))
```

结构：

![image.png](图片/Day10/image%204.png)

可以看到，子图的名字是：`weather`，子图成为了父图的一个节点。

测试：

```Python
query = '杭州今天天气如何？'
result = graph.invoke({'messages': [HumanMessage(content=query)]})

for message in result['messages']:
    message.pretty_print()
```

输出：

```Markdown
================================ Human Message =================================

杭州今天天气如何？
================================== Ai Message ==================================

好的，我来查询杭州今天的天气情况。
Tool Calls:
  get_weather (call_00_Npai4On10bxHW4hQgqCB7677)
 Call ID: call_00_Npai4On10bxHW4hQgqCB7677
  Args:
    city: 杭州
================================= Tool Message =================================
Name: get_weather

小雨 22度
================================== Ai Message ==================================

杭州今天是小雨天气，气温约为 **22℃**。出门记得带伞哦！🌂
```

可以看到，由于共享了 messages 属性，所以子图消息也会进入历史消息列表。

#### 补充

![exported_image (2).png](图片/Day10/exported_image%20%282%29.png)

#### 包装调用（了解）

还是刚才的案例，但采用包装调用的方式，这样一来，**不管 State 字段是否一样**，父子图之间就**无法共享数据**，必须**手动调用**，**手动传递**。

子图保持不变，此处略。

接着是父图：

```Python
# ===============Step 1: 初始化chat模型===============
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body={'thinking': {'type': 'disabled'}}
)

# ===============Step 2: 定义结构化输出模型===============
# 2.1.定义BaseModel，作为AI意图识别的结构化输出
class Route(BaseModel):
    step: Literal['translate', 'chat', 'weather'] = Field(
        None, description='下一步应该执行的动作'
    )

# 2.2.把路由结构化输出绑定到模型，形成一个用于路由的llm
router = llm.with_structured_output(Route)

# ===============Step 3: 定义State，记录用户输入、最终结果===============
class IntentState(MessagesState):
    intent: str

# ===============Step 4: 定义Node===============
def classify_intent(state: IntentState):
    intent = router.invoke(f'''
    根据用户的请求判断用户意图，可选意图：weather、translate或chat。
    user_query: {state['messages'][-1].content}
    ''')
    return {'intent': intent.step}

# 这一次，需要手动调用子图，手动获取消息，传递消息
def handle_weather(state: IntentState):
    # 拿到用户消息
    human_message = state['messages'][-1]
    # 在节点内部手动调用子节点,拿到结果
    result = weather_agent.invoke({'messages': [human_message]})
    print(f'sub_graph 执行， foo : {result['foo']}')
    # 只取最后一条AI结果，不与子共享会话历史
    ai_message = result['messages'][-1]
    return {'messages': [ai_message]}

def handle_translate(state: IntentState):
    result = llm.invoke(f'''
    按照用户要求翻译，只输出翻译结果，不要任何解释。
    user_query:{state['messages'][0].content}
    ''')
    return {'messages': [result]}

def handle_chat(state: IntentState):
    result = llm.invoke(state['messages'])
    return {'messages': [result]}

def intent_router(state: IntentState) -> Literal['weather', 'translate', 'chat']:
    '''根据意图路由到不同处理器'''
    return state['intent']

# ===============Step 5: 创建Graph===============
graph = (
    StateGraph(IntentState)
    .add_node('classify', classify_intent)
    .add_node('weather', handle_weather)
    .add_node('translate', handle_translate)
    .add_node('chat', handle_chat)
    .add_edge(START, 'classify')
    .add_conditional_edges('classify', intent_router)
    .add_edge('weather', END)
    .add_edge('translate', END)
    .add_edge('chat', END)
    .compile()
)

# 用 xray 模式可以看到子图内部结构
print("\n=== xray=True模式（展开子图内部）===")
display(Image(graph.get_graph(xray=True).draw_mermaid_png()))
```

结构：

![image.png](图片/Day10/image%203.png)

可以看到，结构与之前并无差别。

测试：

```Python
query = '今天北京天气如何？'
result = graph.invoke({'messages': [HumanMessage(content=query)]})

for message in result['messages']:
    message.pretty_print()
```

输出：

```Markdown
================================ Human Message =================================

今天北京天气如何？
================================== Ai Message ==================================

今天北京的天气情况如下：

🌤 **天气状况：** 晴天
🌡 **温度：** 25°C

是个天气不错的日子，气温也很舒适，适合外出活动。不过具体的气温和状况可能会随时间变化，建议出门前再留意一下实时天气预报哦。
```

可以看到，在历史消息中并不包含子图的消息。
