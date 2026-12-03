---
title: "Day08.Milvus"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "Milvus"
  - "RAG"
  - "Agent"
outline: [2, 4]
---

# Day08.Milvus

## 1. 本节要点

- Milvus 是企业级高性能开源向量数据库，提供 Lite、Standalone、Distributed 三种部署模式，覆盖从本地原型到大规模集群的场景。
- 核心概念与关系型数据库类似：Collection ≈ 表、Field ≈ 列、Entity ≈ 行，通过 Schema 定义结构、Index 加速检索。
- 向量分为稠密向量（语义检索）和稀疏向量（关键词检索，如 BM25），二者互补，构成混合检索。
- Collection 的创建分三步：定义 Schema（Field 约束）、定义 Index（索引）、创建 Collection。
- Entity 的三种常见操作：`insert`（新增）、`upsert`（新增或更新）、`delete`（按 id 删除）。
- Search 支持稠密检索、稀疏检索、混合检索，混合检索通过加权融合、RRF、Cross-Encoder 等方式重排。
- LangChain-Milvus 提供更高层封装（VectorStore），自动管理 Schema 与 Index，简化混合检索的使用。

## 2. 背景与学习目标

### 2.1 为什么使用 Milvus

此前使用的是 `InMemoryVectorStore` 这类测试用向量库，实际项目中需要使用企业级高性能向量库。Milvus 是企业中最常用的高性能向量库之一。

### 2.2 RAG 在线检索流程

RAG 的在线检索阶段通常包含以下步骤：

1. 用户问题向量化
2. BM25 稀疏检索
3. 稠密向量检索
4. RRF 重排

### 2.3 学习目标

- 能使用 Milvus 定义 Collection 的 Schema 约束
- 能使用 Milvus 定义 Collection 的稀疏和**稠密索引**
- 能使用 Milvus 创建 Collection
- 能使用 Milvus 保存数据
- 能使用 Milvus 混合检索
- 能实现查询结果重排

## 3. 什么是 Milvus

**Milvus** 由 Zilliz 开发，并即将捐赠给 Linux 基金会旗下的 LF AI & Data Foundation，现已成为全球领先的开源向量数据库项目之一。该项目采用 Apache 2.0 许可证发布，大多数贡献者来自高性能计算（HPC）领域的专家，专长于构建大规模系统和优化硬件感知代码。核心贡献者包括来自 Zilliz、ARM、NVIDIA、AMD、Intel、Meta、IBM、Salesforce、**阿里巴巴**和微软的专业人士。

Zilliz 的每个开源项目都以**鸟类命名**，象征**自由**、远见以及技术的敏捷演进。**Milvus** 是鹰科、鸢属的一种猛禽，以飞行速度快、视力敏锐和适应能力著称。

Milvus 提供三种部署模式，覆盖从 Jupyter Notebook 本地原型到管理数百亿向量的大型 Kubernetes 集群：

- **Milvus Lite**：Python 库，可轻松集成到应用程序中，适合在 Jupyter Notebook 中快速原型设计，或在资源有限的边缘设备上运行。[了解更多](https://milvus.io/docs/zh/milvus_lite.md)。
- **Milvus Standalone**：单服务器部署方案，所有组件打包到单个 Docker 镜像中，便于部署。[了解更多](https://milvus.io/docs/zh/install_standalone-docker.md)。
- **Milvus Distributed**：可部署在 Kubernetes 集群上，采用为数十亿量级甚至更大规模场景设计的云原生架构，确保关键组件的冗余性。[了解更多](https://milvus.io/docs/zh/install_cluster-milvusoperator.md)。

课程提供的部署环境中已部署好一套 Milvus Standalone，可直接使用。

## 4. 基本概念

Milvus 是向量数据库，与 MySQL 这类关系型数据库一样都用于存储数据，因此在概念上有很多相似之处。

### 4.1 Collection、Field、Entity

Milvus 中比较核心的概念有 3 个，与 MySQL 中的概念相似但不完全等价：

| Milvus     | MySQL  | 含义                                                         |
| ---------- | ------ | ------------------------------------------------------------ |
| Collection | Table  | 一组**结构相同**的**数据**集合                               |
| **Field**  | Column | 描述**数据**的某个**属性**，例如**标题**、**文本**、**向量** |
| **Entity** | Row    | Collection 中的一条完整数据                                  |

下图展示了一个包含 8 个 Field 和 6 个 Entity 的 Collection：

![image.png](图片/Day08/image%2013.png)

### 4.2 Schema

**Schema** 规定数据由哪些字段组成、各字段采用什么类型以及彼此如何组织的一套结构规则。

MySQL 中需要定义表结构，Milvus 中也需要定义 Collection 结构。在 Milvus 中，Collection 结构由 Schema 来控制。Schema 用来定义 Collection 中包含哪些 Field，以及每个 Field 的名称、数据类型和相关属性。

常见的 Schema 约束可以按使用场景分为以下几类：

| 适用场景 | 属性           | 说明                       |
| -------- | -------------- | -------------------------- |
| 通用     | `field_name`   | 字段名称                   |
|          | `datatype`     | 字段的数据类型             |
|          | `description`  | 字段说明                   |
| 主键     | `is_primary`   | 是否为主键                 |
|          | `auto_id`      | 是否由 Milvus 自动生成主键 |
| 字符串   | `max_length`   | 字符串字段的最大长度       |
| 向量     | `dim`          | 向量的维度                 |
| 数组     | `element_type` | 数组中元素的数据类型       |
|          | `max_capacity` | 数组最多可以保存的元素数量 |

![image.png](图片/Day08/image%2018.png)

以上属性并非每个字段都需要配置，而是根据具体的数据类型来选择。Milvus 支持的数据类型有很多，常见的有：

- `VARCHAR`：字符串，除通用属性外还需设置 `max_length`
- `INT32`、`INT64`：数字，通常设定通用属性即可
- `ARRAY`：数组，元素可以是其他类型，除通用属性外还需设定：
  - `element_type`：数组中元素类型
  - `max_capacity`：数组元素数量
- 向量类型：下一节再细讲

实际开发中，要根据文档的数据特点来选择合适的字段类型，例如官网给出的示例：

![image.png](图片/Day08/image%204.png)

### 4.3 Index

**Index**（索引）用来**提高数据检索速度**。根据字段的数据类型不同，Milvus 中常用的索引可分为三类：

| 数据类型             | 常见索引                            | 用途                       |
| -------------------- | ----------------------------------- | -------------------------- |
| 稠密向量             | `AUTOINDEX`、`HNSW`、**`IVF_FLAT`** | **加速向量相似度检索**     |
| 稀疏向量             | `SPARSE_INVERTED_INDEX`             | 加速稀疏向量检索           |
| 标量字段（普通字段） | `INVERTED`、`BITMAP`                | 条件过滤，缩减向量检索范围 |

例如，一个保险产品文档切片：

```json
{
  "product_name": "达尔文12号重大疾病保险",
  "category": "重疾险",
  "content": "等待期后，被保人首次确诊合同约定的重大疾病，保险公司按照基本保险金额给付重大疾病保险金。"
}
```

保存到 Milvus 时，这条文档可以同时包含下面几类数据：

| Field           | 示例数据                     | 数据类型 | 作用     |
| --------------- | ---------------------------- | -------- | -------- |
| `product_name`  | 达尔文12号重大疾病保险       | 普通字段 | 条件过滤 |
| `category`      | 重疾险                       | 普通字段 | 条件过滤 |
| `content`       | 等待期后，被保险人首次确诊…… | 普通字段 | 展示     |
| `dense_vector`  | `[0.12, -0.35, 0.67, ...]`   | 稠密向量 | 向量检索 |
| `sparse_vector` | `{1: 0.1, 3: 0.9, ...}`      | 稀疏向量 | 向量检索 |

其中：

- `content`：文档片段的原始内容，作用有两个——用来生成向量，以及作为查询结果返回（RAG 检索的文档原文）。
- `product_name`、`category`：文档原本的字段，用于条件过滤，类似数据库的 `where key = value`。
- `dense_vector`、`sparse_vector`：衍生字段，通常根据 `content` 内容向量化得来。

标量字段（普通字段）类似于 where 条件的过滤，比较简单。

#### 4.3.1 稠密向量

RAG 中使用 Embedding 模型将文本转换成向量，再根据向量相似度检索**语义相近**的文档，这里生成的就是**稠密向量**。

```python
[0.12, -0.35, 0.67, 0.28, ...]
```

稠密向量的维度是固定的，例如 `qwen3-embedding:0.6b` 生成的是 1024 维的向量，并且**大部分位置都有数值**，所以称为"稠密"。

稠密向量中的数值共同表示文本的语义，基于稠密向量的**相似度检索**就是根据**语义检索**。即使用户使用了不同的表达方式，只要含义相近，甚至写错字也可能检索到相关内容。

例如：

- 原始文档：`2.1.免责声明：遇到以下情形之一，不予理赔...`
- 用户问题：`什么情况下保险不能赔？`

两句话用词不同但语义接近，稠密向量检索通常能够找到对应文档。

#### 4.3.2 稀疏向量

**稠密向量是基于语义的检索**。例如，知识库中有两份保险条款：

> - 文档 A：本产品保障**甲状腺乳头状癌**。{5:0.8}
> - 文档 B：本产品保障**甲状腺髓样癌**。{6:0.9}

用户询问："**甲状腺髓样癌**是否可以赔付？"两份文档都包含"甲状腺"和"癌"，整体语义也非常接近。稠密向量检索可能认为它们都与问题高度相关，甚至把**错误的文档 A** 排在前面。

**稀疏向量**则是基于**关键词**的检索，会**重点关注"髓样癌"**这个关键词，使包含完全匹配词语的文档 B 获得更高分。

稠密向量擅长理解语义，但在产品名称、疾病名称、条款编号等需要精确匹配的场景中不一定稳定，特别是一些专业词汇，一字之差意思就完全不同。

稀疏向量通常会有一份人类语言的**词表**，即系统能够识别的所有词语集合，一个词表通常有几万到几十万词语，每个词语在向量中都有一个固定位置。例如下面这个简化的词表：

| 0      | 1      | 2      | 3      | 4      | 5      | 6        | 7    | 8        | 9    | ... | 100000 |
| ------ | ------ | ------ | ------ | ------ | ------ | -------- | ---- | -------- | ---- | --- | ------ |
| 医疗险 | 重疾险 | 意外险 | 被保人 | 等待期 | 保险金 | 投保年龄 | 保费 | 免责条款 | 续保 | ... | xxx    |

文档转为稀疏向量，就是把文档中出现的重要词语在词表对应位置上给**权重值**，其他位置则是 `0`。示例文档含有：_被保人_、_等待期_、_保险金_ 等词语，转换后的稀疏向量可以简化表示为：

```python
[0, 0, 0, 0.9, 0.6, 0.7, 0, 0, 0, 0]
```

**如何判断关键词是否重要？** `TF/IDF` 等算法是基于词频统计的稀疏检索算法。

**TF** = 当前这篇文档里这个词出现的次数。示例文档文本：

> `被保人需要留意等待期，被保人申请保险金。`

词频统计：

- 被保人：出现 2 次
- 等待期：出现 1 次
- 保险金：出现 1 次

对应权重：

- 被保人 → 0.9
- 等待期 → 0.6
- 保险金 → 0.7

其余所有词没有出现，权重 = 0。稀疏向量：`[0, 0, 0, 0.9, 0.6, 0.7, 0, 0, 0, 0]`

![image.png](图片/Day08/image%208.png)

**存储结构优化**

实际系统中的词表可能包含几万甚至几十万词语，因此稀疏向量的维度通常很高。但一段文档只会涉及词表中的少量词语，绝大多数位置都是 `0`，这就是"**稀疏**"的含义。

**为了节省存储空间，实际使用时不需要保存大量的 `0`，只需要记录非零位置和对应的权重**：

```python
{
    3: 0.9,
    4: 0.6,
    5: 0.7
}
```

比较稀疏向量相似度，就是看关键词的出现位置和权重等是否接近，所以**稀疏向量检索更擅长关键词的精确匹配检索**，例如地名、人名、医疗词汇等专有名词或者编号。

**说明**

稀疏向量的词条权重有两种获取方式：

- **统计式**：`BM25` 算法、`TF/IDF` 算法等都是基于词频统计的稀疏检索算法，需要的计算资源较少，速度快。
- **学习式**：`BGE-M3`、`SPLADE`，基于神经网络模型训练实现稀疏检索，需要的计算资源多（GPU），速度慢，但理解能力更强（带有一定的语义分析）。

参考资料：

- 官方文档：https://milvus.io/docs/zh/v2.6.x/sparse_vector.md
- 本地资料：《资料\09.拓展资料\BGE-M3：稀疏嵌入、密集嵌入.pdf》

#### 4.3.3 索引类型

由于稀疏向量、稠密向量、普通字段在数据格式上有很大差别，因此建立索引的方式也不同。

| 数据类型 | 保存的内容                 | 常见索引                        |
| -------- | -------------------------- | ------------------------------- |
| 稠密向量 | 文本的语义特征             | `AUTOINDEX`、`HNSW`、`IVF_FLAT` |
| 稀疏向量 | 关键词及其权重             | `SPARSE_INVERTED_INDEX`         |
| 普通字段 | 名称、分类、状态等业务数据 | `INVERTED`、`BITMAP`            |

实际检索时，三类索引可以配合使用：

- 先用普通字段索引过滤数据，缩小数据检索范围；
- 再用稠密向量索引匹配语义，稀疏向量索引匹配关键词。

稠密向量和稀疏向量不是替代关系，而是**互补**关系，实际中经常同时使用两种检索方式，也就是**混合检索**。

**说明**

- Milvus 中内置了 BM25 的稀疏向量实现，因此后续会直接使用基于 BM25 的稀疏向量来演示。
- 了解更多 Milvus 的索引信息，可参考官方文档：[Index Explained | Milvus Documentation](https://milvus.io/docs/zh/index-explained.md)

### 4.4 总结

Milvus 是面向向量检索的数据库。除了向量之外，它也可以保存字符串、数字、数组等**普通字段**，并支持对这些字段创建索引和进行**条件过滤**。

Milvus 的概念与 MySQL 很相似：

- MySQL 使用 Table 组织数据，Milvus 使用 **Collection**；
- MySQL 表有列（字段），Milvus 的 Collection 有 **Field**；
- MySQL 创建表时需要定义列，Milvus 通过 **Schema 定义 Field**；
- **MySQL** 和 **Milvus** 都可以通过**索引**提高检索效率，但 Milvus 需要根据**向量字段**和普通字段选择不同的 Index。

使用 Milvus 的步骤与使用 MySQL 类似：

1. 定义 Collection 的**字段结构**，也就是 Schema（MySQL 定义表中每一个列的约束）；
2. 配置**字段索引**，也就是 Index（MySQL 的字段索引）；
3. 根据 **Schema 和 Index** 创建 **Collection**（MySQL 创建表）。

## 5. 准备工作

正式开始演示 Milvus 用法之前，需要做以下准备工作：

- 安装 Milvus 依赖
- 配置环境变量
- 准备文档
- 初始化向量模型

### 5.1 安装依赖

```Python
uv add pymilvus
```

### 5.2 环境变量

Milvus 也是数据库，需要将其 URL 地址配置到环境变量中。

修改 `.env` 文件，添加下面的配置：

```Python
# milvus
MILVUS_HOST=192.168.150.101
MILVUS_PORT=19530
```

然后修改 `app.core.config.py` 文件，在 `RAGSettings` 中**追加**下面的配置：

```Python
class RAGSettings(EnvSettings):
    """RAG相关配置"""
    mineru_token: str = Field(alias="MINERU_TOKEN")
    milvus_host: str = Field(alias="MILVUS_HOST", default="127.0.0.1")
    milvus_port: int = Field(alias="MILVUS_PORT", default=19530)

    @computed_field
    @property
    def milvus_url(self) -> str:
        return f"http://{self.milvus_host}:{self.milvus_port}"
```

### 5.3 准备文档

先把要写入索引库的文档准备好。

在 `notebooks/day08` 下新建一个 `01.Milvus.ipynb` 文件，并拷贝前面的测试资源：

![image.png](图片/Day08/image%2010.png)

然后在 Notebook 中新建一个 Cell，把文档处理代码准备好：

```Python
from langchain_text_splitters import MarkdownHeaderTextSplitter

def prepare_docs():
    # =============1.准备文档================
    with open('./resources/评估.md', 'r', encoding='utf-8') as f:
        doc = f.read()

    # =============2.切分文档================
    # 切分依据，这里是按照三级标题
    headers_to_split_on = [
        ("#", "h1"),
        ("##", "h2"),
        ("###", "h3"),
    ]

    # 创建切分器
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on,
        strip_headers=False  # 在正文中是否去除标题，False，不去除
    )

    # 切分文档, 返回的是 list[Document]
    docs = markdown_splitter.split_text(doc)

    return docs

docs = prepare_docs()
```

切分好的文档结构是这样的：

```JSON
{
  "id": null,
  "metadata": {
    "h1": "第一章 教育概述",
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（一）教育学萌芽时期代表作"
  },
  "page_content": "# 第一章 教育概述  \n## 第一节 中外教育家及其教育思想  \n### （一）教育学萌芽时期代表作  \n国内：《学记》，世界最早，成文于战国末期，作者是乐正克。  \n国外：昆体良《雄辩术原理》/《论演说家的教育》。",
  "type": "Document"
}
```

### 5.4 向量模型

依然使用前面演示过的**本地部署**：`OllamaEmbedding`：

```Python
from langchain_ollama import OllamaEmbeddings

# 1.初始化向量模型，可以把文档转稠密向量
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  # 性价比高的模型
    dimensions=1024  # 可选：减少维度以节省存储
)
```

或者使用**阿里的云模型**：

```Python
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv
load_dotenv()

embeddings = DashScopeEmbeddings(
    model="text-embedding-v4"
)
```

## 6. Collection 操作

下面演示 Milvus 客户端如何操作 Collection。

创建一个 Collection 的操作分为 3 步：

- 定义 Schema，也就是 Field 约束；
- 定义 Index，也就是添加索引；
- 创建 Collection，调用 `client.create_collection`，传入：
  - `collection_name`：collection 名称
  - `schema`：前面定义的 schema 信息
  - `index_params`：前面定义的 index 信息

### 6.1 连接客户端

新建一个 Cell，初始化 Milvus 的客户端：

```Python
from pymilvus import MilvusClient
from app.core.config import settings

# 初始化客户端
client = MilvusClient(uri=settings.rag.milvus_url)

# Collection名称
collection_name = "my_collection_1"
```

### 6.2 创建 Collection

准备好的文档结构如下：

```JSON
{
  "id": 1,
  "metadata": {
    "h1": "第一章 教育概述",
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（一）教育学萌芽时期代表作"
  },
  "page_content": "# 第一章 教育概述  \n## 第一节 中外教育家及其教育思想  \n### （一）教育学萌芽时期代表作  \n国内：《学记》，世界最早，成文于战国末期，作者是乐正克。  \n国外：昆体良《雄辩术原理》/《论演说家的教育》。",
  "type": "Document"
}
```

**分析文档的 Schema，也就是需要的 Field：**

- `id`：文档唯一标识，`INT` 类型，一定需要，而且是主键；
- `metadata`：元数据，也就是标题信息，可以作为过滤字段，这里存储一个 `h2` 进去演示用，`VARCHAR` 类型；
- `page_content`：原始文档内容，`VARCHAR` 类型，稀疏和稠密向量都根据它生成。

除了这 3 个基本字段，还需存储稀疏和稠密向量，用于检索文档。这两个字段属于衍生字段，可以自定义：

- `dense`：稠密向量，类型是 `FLOAT_VECTOR`
- `sparse`：稀疏向量，类型是 `SPARSE_FLOAT_VECTOR`

![image.png](图片/Day08/image%205.png)

示例：

```Python
from pymilvus import Function, FunctionType, DataType

def create_collection():
    # 1.schema
    schema = client.create_schema(
        auto_id=False,  # 不自动生成id
        enable_dynamic_field=False,  # 是否允许动态字段，固定表结构，避免动态追加字段不可控
    )

    # 1.1.主键字段
    schema.add_field(field_name="id", datatype=DataType.INT64, is_primary=True)
    # 1.2.稠密向量字段
    schema.add_field(field_name="dense", datatype=DataType.FLOAT_VECTOR, dim=1024)
    # 1.3.稀疏向量字段
    schema.add_field(field_name="sparse", datatype=DataType.SPARSE_FLOAT_VECTOR)
    # 1.4.普通元数据字段，用来做数据过滤
    schema.add_field(field_name="h2", datatype=DataType.VARCHAR, max_length=128)
    # 1.5.原始文档内容，需要被向量化
    schema.add_field(
        field_name="content",
        datatype=DataType.VARCHAR,
        max_length=2048,
        enable_analyzer=True,  # 允许对该字段分词，转BM25稀疏向量
        analyzer_params={"type": "chinese"}  # 指定分词方式，这里选择中文分词
    )
    # 1.6.添加BM25函数，可以自动把原始文档转BM25向量存储
    bm25_function = Function(
        name="text_bm25_emb",  # Function name
        input_field_names=["content"],  #milvus中的content
        output_field_names=["sparse"],  # milvus中的sparse
        function_type=FunctionType.BM25,  # Set to `BM25`
    )
    schema.add_function(bm25_function)

    # 2.索引
    index_params = client.prepare_index_params()
    # 2.1.稠密向量索引
    index_params.add_index(
        field_name="dense",  # 字段名
        index_type="AUTOINDEX",  # 稠密向量索引方式
        metric_type="COSINE"  # 相似度计算方式，COSINE、IP
    )
    # 2.2.稀疏向量索引
    index_params.add_index(
        field_name="sparse",  # 字段名
        index_type="SPARSE_INVERTED_INDEX",  # 稀疏向量，采用倒排索引
        metric_type="BM25",  # 相似度计算方式，支持 BM25、IP
    )
    # 2.3.普通字段索引
    index_params.add_index(field_name="h2", index_type="AUTOINDEX")

    # 3.创建collection
    client.create_collection(
        collection_name=collection_name,
        schema=schema,
        index_params=index_params
    )

create_collection()
```

**说明**

这里比较特殊的是稀疏向量字段。不是手动把原始文档内容 `content` 转为稀疏向量，而是配置了 Milvus 内置的 `bm25_function`，其关键配置是：

- `input_field_names`：输入字段，即原始文档字段，本例中是 `content`
- `output_field_names`：输出字段，即保存稀疏向量的字段，本例中是 `sparse`

Milvus 会在存储阶段和检索阶段自动帮我们生成稀疏向量：

- 存储文档时，`bm25_function` 会自动根据 `content` 内容生成稀疏向量，存入 `sparse` 字段；
- 检索文档时，`bm25_function` 会自动根据用户问题生成稀疏向量，作为检索条件。

需要特别注意的是，`input_field_names` 指定的字段必须配置两个参数：

- `enable_analyzer=True`：允许对该字段分词，转 BM25 稀疏向量
- `analyzer_params={"type": "chinese"}`：指定分词方式，这里选择中文分词

### 6.3 查看 Collection

示例：

```Python
# 查看Collection
res = client.list_collections()

print(res)  # ['my_collection_1']
```

### 6.4 删除 Collection

示例：

```Python
# 删除Collection
client.drop_collection(collection_name=collection_name)
```

### 6.5 GUI

虚拟机中已安装 Milvus 的 GUI 工具，访问 http://192.168.150.101:3000 即可查看到控制台：

![image.png](图片/Day08/image%2019.png)

进入后，点击侧边栏的对应按钮，可以查看 Collection 信息：

![image.png](图片/Day08/image%2021.png)

## 7. Entity 操作

**Entity：Milvus 集合里面的一行记录，用字典 dict 来表示。多条 Entity 组成列表，批量写入。**

准备好 Collection 后，就可以开始写入文档数据，也就是 Entity。

Entity 有三种常见操作：

- `insert`：新增 Entity，Entity 格式为 `dict`，可以是单个，也可以是 `list`
- `upsert`：新增或更新，原理是先根据 id 删除旧的，再填入新的，如果 id 不存在则等同于新增
- `delete`：删除，根据 id 删除

### 7.1 insert

先把前面切分的文档向量化，**注意这里只有稠密向量，稀疏向量由 Milvus 的 BM25 函数自动生成**：

```Python
# 把文档向量化，要传入list[str]
vectors = embeddings.embed_documents([doc.page_content for doc in docs])
```

然后存入 Collection：

```Python
# milvus接收的是dict，所以先做数据转换
data = [
    {
        "id": i+1,
        "content": doc.page_content,
        "h2": doc.metadata.get("h2", ""),
        "dense": vectors[i],  # 稠密向量字段
    }
    for i, doc in enumerate(docs)
]
# 插入
res = client.insert(collection_name, data)
print(res)

#{'insert_count': 21, 'ids': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]}
```

在 GUI 中也能看到数据已经插入：

![image.png](图片/Day08/image%201.png)

### 7.2 upsert

upsert 会先根据 id 删除旧的，再新增一条数据：

- 如果 id 存在，等同于更新
- 如果 id 不存在，等同于新增

```Python
# 1.准备两条数据

# id为1的数据，修改其h2字段值，模拟更新
data1 = data[0]
data1['h2'] = "测试一下"

 # id为2的数据，将其id修改为88，模拟新增
data2 = data[1]
data2['id'] = 88

# 2.测试upsert
res = client.upsert(collection_name, [data1, data2])
print(res)# {'upsert_count': 2, 'ids': [1, 88]}
```

打开 GUI 控制台，可以看到 `id` 为 `1` 的数据其字段 `h2` 已经被修改：

![image.png](图片/Day08/image%2014.png)

翻到最后一页，可以看到新增一条 id 为 88 的数据：

![image.png](图片/Day08/image%2016.png)

> 注意：upsert 写在其他的 cell，跟新增逻辑解耦，否则会重复追加数据。

### 7.3 delete

```Python
# 根据id删除
res = client.delete(collection_name, ids=[88])
print(res) # {'delete_count': 1, 'cost': 0}
```

## 8. Search

`search` 方法是进行向量相似性搜索的核心接口。Milvus 的搜索采用了 ANN（近似近邻）算法，搜索效率很高。

ANN 和 k-Nearest Neighbors (kNN) 搜索是向量相似性搜索的常用方法。在 kNN 搜索中，必须将**向量空间**中的所有向量与**搜索请求中携带的查询向量**进行比较，然后找出最相似的向量，这既耗时又耗费资源。

与 kNN 搜索不同，ANN 搜索算法要求提供一个**索引**文件，记录**向量 Embeddings 的排序顺序**。当收到搜索请求时，可以使用索引文件作为参考，快速找到可能包含与查询向量最相似的向量嵌入的**子组**。然后，可以使用指定的度量类型来测量**查询向量与子组中的向量之间的相似度**，根据与查询向量的相似度对组成员进行排序，并找出前 K 个组成员。

Milvus 中 ANN 的索引方式有很多，比如最常用的：**IVF_FLAT** 算法：

![image.png](图片/Day08/image%2020.png)

### 8.1 参数速查

**查询参数**及核心作用总结如下：

| 参数名            | 类型/结构             | 作用与说明                                                                                                                                                                                                                                            | 是否必填     |
| ----------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| `collection_name` | `string`              | 指定要执行搜索的目标集合名称。                                                                                                                                                                                                                        | **是**       |
| `data`            | `list` / `list[list]` | 查询向量。可以是**单个向量**或包含**多个向量**的批量请求。                                                                                                                                                                                            | **是**       |
| `anns_field`      | `string`              | 指定集合中用于存储向量的字段名称。                                                                                                                                                                                                                    | **通常必填** |
| `limit`           | `int`                 | 返回与查询向量最相似的结果数量（即 **top-K**）。                                                                                                                                                                                                      | **是**       |
| `search_params`   | `dict`                | 配置搜索的详细参数。常用键值对示例：<br>- `"metric_type"`: 度量类型，如 `"COSINE"`（余弦相似度）、`"IP"`（内积）、`"L2"`（欧氏距离）。<br>- `"offset"`: 与 `limit` 配合实现分页，表示跳过的记录数。<br>- `"radius"`, `"range_filter"`: 用于范围搜索。 | 否           |
| `filter`          | `string`              | 在向量搜索前执行的**标量过滤**表达式（如 `"color == 'red'"`），用于缩小搜索范围。                                                                                                                                                                     | 否           |
| `output_fields`   | `list[string]`        | 指定搜索结果中需要返回的实体字段（如 `["id", "color", "price"]`）。                                                                                                                                                                                   | 否           |
| `order_by_fields` | `list[dict]`          | 允许按标量字段排序（如 `[{"field": "price", "order": "asc"}]`），覆盖默认的相似度排序。                                                                                                                                                               | 否           |
| `ids`             | `list[int]`           | 通过已存在的主键 ID 替代 `data` 来指定查询向量。**不可与 `data` 同时使用**。                                                                                                                                                                          | 否           |
| `timezone`        | `string`              | 为本次搜索临时设置 IANA 时区（如 `"America/Havana"`），用于处理 `TIMESTAMPTZ` 字段。                                                                                                                                                                  | 否           |

> **使用要点提醒**：
>
> - 分页时，`limit` 与 `offset` 的总和**不能超过 16384**。
> - `search_params` 中的 `metric_type` 必须与集合索引构建时使用的类型一致。
> - `ids` 与 `data` 是互斥的，只能提供其中一个。

类比 SQL 语句有助于理解：

```SQL
select id, name             # output_fields
from xxx                    # collection_name
where name like "%xx%"      # anns_field data
limit 10
```

### 8.2 稠密向量检索

先定义一个稠密检索的函数：

```Python
# 定义一个稠密检索的函数
def dense_search(query: str):
    # 1.先把问题向量化
    query_vector = embeddings.embed_query(query)

    # 2.然后搜索：
    res = client.search(
        collection_name=collection_name,    # Collection名称
        anns_field="dense",                 # 检索字段名（稠密）
        data=[query_vector],                # 问题向量（稠密）
        limit=3,                            # 查询文档最大数量
        search_params={"metric_type": "COSINE"},  # 向量相似度算法，必须和索引时一致
        output_fields=["content", "h2"]  # 要返回的字段名，默认只返回id和score
    )
    # 3.遍历结果
    for hits in res:
        for hit in hits:
            print(hit)
```

#### 8.2.1 语义相似查询

稠密检索擅长语义相似度查询，用户输入模糊信息也能检索到：

```Python
dense_search("是谁通过一问一答的方式教学生？")
```

#### 8.2.2 专有名词查询

如果用户搜索的内容是专有名称，就不一定能准确检索了：

```Python
# 测试，《给教师的建议》是书的名字，属于专业名词
dense_search("给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？")
```

结果：

```Python
{'id': 1, 'distance': 0.48752158880233765, 'entity': {'content': '# 第一章 教育概述  \n## 第一节 中外教育家及其教育思想  \n### （一）教育学萌芽时期代表作  \n国内：《学记》，世界最早，成文于战国末期，作者是乐正克。  \n国外：昆体良《雄辩术原理》/《论演说家的教育》。', 'h2': '第一节 中外教育家及其教育思想'}}
{'id': 6, 'distance': 0.45305097103118896, 'entity': {'content': '### （六）希腊三贤  \n**苏格拉底**：产婆术（谈话法），分三步：讽刺—定义—助产术。国外启发式教育第一人。  \n**柏拉图**：《理想国》提出普及教育的主张，教育目的是培养哲学王。  \n**亚里士多德**：提出自由教育，提倡对学生进行和谐全面发展的教育，灵魂说。', 'h2': '第一节 中外教育家及其教育思想'}}
```

### 8.3 稀疏向量检索

稀疏检索与稠密检索相反，擅长关键词匹配，而不擅长语义分析。

先定义一个稀疏检索函数：

```Python
# 定义稀疏检索函数
def sparse_search(query: str):
    # 1.直接检索，内置的bm25函数会自动把query转向量
    res = client.search(
        collection_name=collection_name,  # Collection名称
        data=[query],
        anns_field="sparse",  # 检索字段名（稀疏）
        limit=3,  # 查询文档最大数量
        output_fields=["content", "h2"]  # 要返回的字段名
    )
    # 2.打印结果
    for hits in res:
        for hit in hits:
            print(hit)
```

#### 8.3.1 语义相似查询

如果用户搜索内容与文档意思接近，但内容不同，往往检索不到：

```Python
# 测试模糊的语义搜索，稀疏检索不太擅长
sparse_search("是谁通过一问一答的方式教学生？")
```

#### 8.3.2 专有名词查询

如果用户搜索的内容是专有名称，恰好是稀疏检索擅长的：

```Python
# 专有名称查询：
sparse_search("给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？")
```

### 8.4 混合检索

正如前面所演示的，单一采用稀疏或稠密检索都会存在问题：

- **稀疏检索**：可以精确匹配专业名词，但会漏掉同义词或语义接近的内容。
- **稠密检索**：擅长检索语义接近的内容，但可能错过专业名词，甚至错过关键词。

因此，最佳方案是把两种方案结合，也就是**混合检索**。

#### 8.4.1 混合检索流程

混合检索流程如下：

1. **多路召回**：通过稀疏、稠密等多种方式分别查询文档列表，得到多个结果集。
2. **融合重排**：再将所有文档融合为一个列表，重新打分排序。

混合搜索结合了稠密、稀疏等方法，**既能提供广泛的语义理解，又能提供精确的术语查询**。混合搜索充分利用了每种方法的优势，克服了单独方法的局限性，为复杂查询提供了更好的性能。

![image.png](图片/Day08/image.png)

常见的融合重排方式有：

- **加权求和**：首先需要对**分数**归一化，然后给不同的召回方案设置不同权重，再合并**分数**。
- **RRF**：基于倒数**排名**求和，只与排名有关，与分数无关。公式：`1/(k + rank)`。
- **Cross-Encoder**：利用**神经网络模型**，对多路结果做精排。

#### 8.4.2 加权融合

**加权融合**就是给**多路**召回的文档分配不同的**权重**，然后将文档在每一路中的打分**加权求和**，重新排序。

##### 原理

例如，设定**稠密**与**稀疏**的权重比例为：`[0.6, 0.4]`，假设**同一篇**文档得分如下：

- 稠密检索得分：0.5
- 稀疏检索得分：0.8

最终得分就是：

```Python
0.5 * 0.6 + 0.8 * 0.4 = 0.62
─┬─   ─┬─   ─┬─   ─┬─
 │     │     │     │
 │     │     │     └──稀疏权重
 │     │     └──稀疏得分
 │     │
 │     └─稠密权重
 └─ 稠密得分
```

需要注意的是，由于不同的检索体系打分方式不同，分值差异可能较大：

| **检索器**         | **分数范围**     | **典型值**    |
| ------------------ | ---------------- | ------------- |
| **BM25**           | 通常 0 ~ 10+     | 0.5, 1.2, 5.0 |
| **向量余弦相似度** | 0 ~ 1（或 -1~1） | 0.85, 0.92    |

直接做加权求和没有意义，分数尺度大的检索器会主导结果。

通常，会把**分数归一化**，使所有分数分布到特定范围，比如 `[0,1]`，常见的归一化方法有：

- **Min-Max**：计算简单，值范围固定为 `[0,1]`，公式为 `(score - min) / (max - min)`。
- **Z-Score**：转为均值为 0、标准差为 1 的正态分布，公式是 `(s - avg) / 标准差`。
- **Softmax**：将分数转为概率分布，所有值在 0~1 之间，且总和为 1，分布均匀程度取决于 temperature。

整体流程如图：

![image.png](图片/Day08/image%206.png)

##### 实现

Milvus 默认支持混合检索，基本步骤如下：

- 创建多路请求，比如：稀疏、稠密；
- 配置融合策略，比如：加权、RRF；
- 发起请求。

先定义一个混合检索函数，融合重排策略作为参数传递：

```Python
from pymilvus import AnnSearchRequest
#混合检索通用模版
def hybrid_search(query:str,ranker):
    #1.创建稠密、稀疏请求
    #稠密
    query_dense_vector= embeddings.embed_query(query)
    dense_request = AnnSearchRequest(
        data=[query_dense_vector],
        anns_field="dense",
        param={"metric_type": "COSINE"},
        limit=3,
    )
    # 稀疏
    sparse_request = AnnSearchRequest(
        data=[query],
        anns_field="sparse",
        param={"metric_type": "BM25"},
        limit=3,
    )
    #2.把两路请求混合在一起通过[]方式
    reqs = [dense_request,sparse_request]
    #3.client.hybrid_search()
    res = client.hybrid_search(
        collection_name = collection_name,
        reqs = reqs,
        ranker = ranker,
        limit= 6,
        output_fields=["content","h2"]
    )
    #4.第三步召回的文档做一个打印
    for hits in res:
        print("TopK results:")
        for hit in hits:
            print(hit)
```

然后使用 Milvus 提供好的权重融合策略：

```Python
from pymilvus import  WeightedRanker

#定义加权融合策略的权重
ranker = WeightedRanker(0.5,0.5)
#调用混合检索
# hybrid_search("给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？",ranker)
hybrid_search("谁通过一问一答的方式教学生？",ranker)
```

#### 8.4.3 RRF

**RRF（Reciprocal Rank Fusion，倒数排名融合）** 是一种用于融合多个检索结果列表的算法，它与多路召回的**文档得分无关**，只关心**排名**。

|     | 稠密 | 稀疏 |
| --- | ---- | ---- |
| A   | 1    | 6    |
| B   | 4    | 3    |

**核心公式：** ${RRF}(d) = \sum_{r=1}^{n}\frac{1}{k + \text{rank}_r(d)}$

1. 示例（两路召回：稠密、稀疏）

- 文档 A：稠密排名 1，稀疏排名 6
  得分 = `1/(60+1) + 1/(60+6) = 1/61 + 1/66` ≈ 0.031545
- 文档 B：稠密排名 4，稀疏排名 3
  得分 = `1/(60+4) + 1/(60+3) = 1/64 + 1/63` ≈ 0.031498

规则：最终总分越高，排名越靠前。

| 符号               | 含义                                                      |
| ------------------ | --------------------------------------------------------- |
| $d$                | 某个文档                                                  |
| $k$                | **常量，通常是 60**                                       |
| $\text{rank}_r(d)$ | 文档 $d$ 在第 $r$ 个检索结果列表中的排名位置（从 1 开始） |
| $\text{RRF}(d)$    | 文档 $d$ 的最终融合得分                                   |

![image.png](图片/Day08/image%202.png)

RRF 的特点：

| 优点                           | 缺点                    |
| ------------------------------ | ----------------------- |
| 无需归一化，因为与**分数无关** | 对排名靠后的文档不敏感  |
| 对离群值不敏感（分数差距大）   | 无法处理得分/置信度信息 |
| 计算简单、效率高               | 所有检索源权重相同      |
| 可融合任意数量的检索列表       |                         |

Milvus 同样提供了默认的 RRF 融合策略，用法如下：

```Python
from pymilvus import AnnSearchRequest, RRFRanker

# 定义RRF融合策略
ranker = RRFRanker(k=60)
# 测试
hybrid_search("给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？",ranker)
hybrid_search("谁通过一问一答的方式教学生？",ranker)
```

#### 8.4.4 Cross-Encoder

**Cross-Encoder**，交叉编码，把用户问题和每个文档**一起**输入模型，精确打分。

与之相对的是：**Bi-Encoder**，并行编码，把用户问题、文档分别交给模型，转为向量，然后比较相似度。

Bi-Encoder 由于把文档和问题分开处理，所以可以把**文档向量化放在离线阶段，存入向量库**。检索时只需要把问**题向量化，然后与文档向量比较即可**，因此速度更快，能处理数以百万的文档，但精度略差，适合**初筛**。

Cross-Encoder 需要**实时把文档和问题一起计算**，效率较低，但精度较高，适合**精排**。

**工程标准流程**

前面所说的稀疏向量检索、稠密向量检索都属于 Bi-Encoder，相当于对文档做**初步筛选**。筛选后的结果再交给专业的 Cross-Encoder **模型**做**精排**，检索结果会更加精准。

Cross-Encoder 需要用专业的 **Reranker** 模型，比如：

| 模型名称               | 研发机构     | 发布时间 | 参数量          | 上下文长度 | 授权协议                   | 核心亮点                                                                                                    |
| ---------------------- | ------------ | -------- | --------------- | ---------- | -------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **Qwen3-Reranker-4B**  | 阿里通义     | 2025-06  | **4B**          | **32k**    | Apache 2.0                 | MMTEB-R 评分 **72.74**（高精度），支持 32K 长文本，中英文均衡适配，适合企业级高精度 RAG                     |
| mxbai-rerank-large-v2  | MixedBread   | 2025-07  | 1.5B            | 8k         | Apache 2.0                 | BEIR 18 项任务零样本 SOTA，完美适配德/英/西/法等多语言场景，泛化性强                                        |
| **bge-reranker-v2-m3** | BAAI         | 2024-03  | **567M** / 0.5b | 8k         | Apache 2.0                 | 中文社区主流选择，量化后体积 <200MB，中英文混合场景表现突出，**部署成本低**                                 |
| jina-reranker-v3       | Jina AI      | 202510   | 0.6B            | 默认 8k    | CC-BY-NC-4.0（商用需授权） | 支持 100+ 语言，专为 Agentic-RAG 场景微调，listwise 交叉交互机制，适配多轮检索决策                          |
| ms-marco-MiniLM-L6-v2  | Microsoft    | 2021     | 22M             | 512        | MIT                        | 超轻量架构，CPU/边缘端部署首选，英文通用场景标杆模型，推理速度快、集成成本低                                |
| ColBERT v2             | CMU/Stanford | 2021-12  | 110M            | 原生 512   | MIT                        | 预编码+后期交互架构，百万级文档低延迟重排，吞吐较传统模型提升 10 倍，适合大规模英文知识库，长文本需分块处理 |

##### 实现方案

Milvus 天然支持 Cross-Encoder 的重排序方案，不过由于 Cross-Encoder 方案依赖于 Rerank 模型，所以需要你有可访问的 Rerank 模型服务才行。

Milvus 的 Cross-Encoder 重排实现流程如下：

![image.png](图片/Day08/image%2012.png)

流程说明：

1. 初始查询：应用向 Milvus 发送查询请求。
2. 向量检索：Milvus 执行标准向量检索（可以是混合检索模式），以识别候选文档。
3. 候选召回：系统根据向量相似度，初步筛选出一组候选文档。
4. 模型评估：Rerank 模型（Model Ranker Function）对（**query-document**）**对**进行处理：
   - 将 Query 和 Document 发送至外部模型服务；
   - Rerank 模型评估 Query 与每个 Document 之间的语义相关性；
   - 每个 Document 基于语义理解获得一个相关性分数。
5. 智能重排：根据模型生成的相关性分数对文档重新排序。
6. 结果增强：应用收到的结果是按语义相关性排序的，而非仅依赖向量相似度。

Milvus 支持的外部模型有很多种，可以是自己**部署**的，也可以是**云服务的**：

| **提供商**       | 最适合                                                            | 特点                                                                                                                                                   |
| ---------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **vLLM**         | 需要深度语义理解和定制化的复杂应用                                | - 支持各种大型语言模型<br>- 灵活的部署选项<br>- 更高的计算要求<br>- 更大的定制潜力                                                                     |
| **TEI**          | 快速实施，资源利用率高                                            | - 针对文本操作进行优化的轻量级服务<br>- 部署更简便，资源需求更低<br>- 预优化重新排序模型<br>- 基础设施开销极低                                         |
| **Cohere**       | 优先考虑可靠性和集成便捷性的企业级应用                            | - 企业级可靠性和可扩展性<br>- 无需基础设施维护的托管服务<br>- 多语言重新排序功能<br>- 内置速率限制和错误处理                                           |
| **Voyage AI**    | 具有特定性能和上下文要求的 RAG 应用                               | - 专门针对重新排序任务训练的模型<br>- 针对不同文档长度的精细截断控制<br>- 针对生产环境工作负载优化的推理<br>- 多种模型变体（rerank-2、rerank-lite 等） |
| **SiliconFlow**  | 优先考虑成本效益的长文档处理应用                                  | - 支持可配置重叠度的先进文档分块技术<br>- 基于片段的评分<br>- 支持多种重新排序模型<br>- 提供标准版和专业版两种模型，性价比高                           |
| **DashScope**    | 使用阿里云或 Qwen 重新排序模型的应用程序（Milvus 3.x 版本才支持） | - 托管式 DashScope 重新排序 API<br>- 支持以下重新排序模型：`gte-rerank-v2`<br>- 基于 API 密钥的身份验证                                                |
| **Hugging Face** | 使用托管版 Hugging Face 句子相似度模型的应用程序                  | - 使用托管版 `hf-inference` 提供商<br>- 从 Hugging Face Hub 中选择模型<br>- 为每个候选项计算一个句子相似度分数<br>- 使用 API 密钥进行身份验证          |

有关各模型服务实现的详细信息，请参阅相关文档：

- [vLLM Ranker](https://milvus.io/docs/zh/vllm-ranker.md)
- [TEI Ranker](https://milvus.io/docs/zh/tei-ranker.md)
- [Cohere Ranker](https://milvus.io/docs/zh/cohere-ranker.md)
- [Voyage AI Ranker](https://milvus.io/docs/zh/voyage-ai-ranker.md)
- [SiliconFlow 排名器](https://milvus.io/docs/zh/siliconflow-ranker.md)
- [DashScope 排名系统](https://milvus.io/docs/zh/dashscope-ranker.md)
- [Hugging Face 排名器](https://milvus.io/docs/zh/hugging-face-ranker.md)

> **注意**：DashScope 的重排方案仅在 Milvus 3.0.x 的版本才开始支持，如果版本低于此，建议在企业中使用 vLLM 部署私有模型。

下面以 DashScope 为例说明这种重排方案的用法。

##### 配置密钥

不管使用哪种模型提供商，都需要在 Milvus 服务中配置授权密钥，也就是 `API_KEY`。

找到虚拟机中的 `deploy/milvus/user.yaml` 文件，将其中的 `credential.dashscope_apikey.apikey` 改成你自己的 DashScope 的 `API_KEY`：

```Python
credential:
  dashscope_apikey:
    apikey: sk-ws-H.PDYRXHI.8EEd.MEU
```

然后重新启动 milvus：

```Python
cd /root/deploy

docker compose restart milvus
```

##### 定义 RerankFunction

回到 Notebook，定义一个 Cross-Encoder 的 Function：

```Python
# cross-encoder rerank
from pymilvus import Function, FunctionType


def create_cross_encoder_ranker(queries: list[str]):
    return Function(
        name="dashscope_semantic_ranker",      # ranker名词，唯一即可
        input_field_names=["content"],          # 原始文档字段(milvus的content字段)
        function_type=FunctionType.RERANK,  # ranker类型，这里是固定值
        params={
            "reranker": "model",  # rerank类型，基于模型rerank，也就是cross-encoder
            "provider": "ali",  # rerank模型提供者
            "model_name": "gte-rerank-v2",  # rerank模型名称
            "queries": queries,  # 查询条件
            "max_client_batch_size": 5,  # 单批次中处理的文档最大数量
        },
    )
```

这段代码是**通用的代码**，将来模型提供商会变化，但这段代码基本不变。

Milvus 中 Cross-Encoder 这种策略的 Function 定义是固定代码，变化的仅仅是模型的提供商、模型的名称。核心代码参数是：

- `name`：ranker 名词，自定义，但要唯一
- `input_field_names`：用来存放原始文档的字段
- `params`：ranker 的核心参数
  - `reranker`：rerank 类型，支持 model、rrf、weight 等，model 就是 cross-encoder 模式
  - `provider`：模型的提供商
  - `model_name`：rerank 模型名称
  - `queries`：查询条件
  - `max_client_batch_size`：单批次中处理的文档最大数量

##### 基于 Cross-Encoder 的混合检索

最后，沿用之前的混合检索函数，传递 `create_cross_encoder_ranker` 即可：

```Python
def cross_encoder_hybrid_search(query: str):
    # 初始化一个cross-encoder的reranker
    cross_encoder_ranker = create_cross_encoder_ranker([query])
    # 混合检索
    hybrid_search(query, cross_encoder_ranker)

cross_encoder_hybrid_search("给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？")
# cross_encoder_hybrid_search("谁通过一问一答的方式教学生？")
```

### 8.5 过滤

除了向量搜索，Milvus **也支持普通字段过滤**。Milvus 收到携带过滤条件的搜索请求后，会将搜索范围限制在符合指定过滤条件的实体内，再进行向量检索，从而提高查询效率。

如图：

![image.png](图片/Day08/image%203.png)

Milvus 中的混合检索条件就是一个普通字符串，其语法与 MySQL 的 where 条件几乎一样：

```Python
filter = 'id == 1'

filter = 'id >= 1'

filter = 'title like "%重疾险%"'

filter = 'id in [11, 20, 30]'
```

具体语法参考官方文档：https://milvus.io/docs/zh/basic-operators.md

示例代码：

```Python
# RRF 混合检索
from pymilvus import AnnSearchRequest

def hybrid_search(query: str, ranker, filter_query: str = None):
    # 1.创建稠密、稀疏请求
    # 稠密
    query_dense_vector = embeddings.embed_query(query)
    dense_request = AnnSearchRequest(
        data=[query_dense_vector],
        anns_field="dense",
        param={"metric_type": "COSINE"},
        limit=3,
        filter=filter_query
    )
    # 稀疏
    sparse_request = AnnSearchRequest(
        data=[query],
        anns_field="sparse",
        param={"metric_type": "BM25"},
        limit=3,
        filter=filter_query
    )
    # 混合在一起
    reqs = [dense_request, sparse_request]

    # 2.设定融合策略，发送请求
    res = client.hybrid_search(
        collection_name=collection_name,
        reqs=reqs,
        ranker=ranker,
        limit=2,
        output_fields=['content', 'h2']
    )
    for hits in res:
        print("TopK results:")
        for hit in hits:
            print(hit)


from pymilvus import WeightedRanker

# 定义加权融合策略
ranker = WeightedRanker(0.5, 0.5)
# 测试
hybrid_search("教育的负面作用是什么", ranker, filter_query="h2 == '第一节 教育的功能'")
```

数组类型字段比较特殊，过滤条件语法也很特殊，详见文档：https://milvus.io/docs/zh/array_data_type.md

## 9. LangChain-Milvus

此前使用的都是 Milvus 的官方客户端，它的功能更全面，可以支持灵活定制，但使用起来有些麻烦，比较适合需要各种定制化功能的场景。

LangChain 也是支持 Milvus 的，相比官方客户端，LangChain 功能有一定的限制，比如：

- 混合检索仅支持**稀疏+稠密**两种模式
- 不支持多模态向量检索
- 不支持对普通字段加索引
- ……

不过，对于大多数场景已经够用了。下面学习 LangChain 的 Milvus 客户端。

### 9.1 准备工作

正式开始之前，先做准备工作。

#### 9.1.1 安装依赖

LangChain 提供了 Milvus 的特有依赖，需要单独安装：

```Python
uv add langchain-milvus
```

#### 9.1.2 准备文档

为了不与之前的 Milvus 测试冲突，会重新准备文档，创建新的 Collection。

在 `notebooks/day08` 下新建一个 `02.LangChain-Milvus.ipynb` 文件：

![image.png](图片/Day08/image%207.png)

在第一个 Cell 中读取文档：

```Python
# 一、准备文档
from langchain_text_splitters import MarkdownHeaderTextSplitter


def prepare_docs():
    # =============1.准备文档================
    with open('./resources/评估.md', 'r', encoding='utf-8') as f:
        doc = f.read()

    # =============2.切分文档================
    # 切分依据，这里是按照三级标题
    headers_to_split_on = [
        ("#", "h1"),
        ("##", "h2"),
        ("###", "h3"),
    ]

    # 创建切分器
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on,
        strip_headers=False  # 在正文中是否去除标题，False，不去除
    )

    # 切分文档, 返回的是 list[Document]
    docs = markdown_splitter.split_text(doc)

    # 为了方便查看，给每个Document加一个id，从1开始递增，但要注意的是LangChain的文档id要求是str
    for i, doc in enumerate(docs, start=1):
        doc.id = str(i)
    return docs

docs = prepare_docs()
```

**注意：**

- LangChain 写入 Milvus 的文档如果自定义 ID，则 ID 必须是字符串类型！
- 也可以不指定 ID，则 ID 由 Milvus 生成，为 INT64 类型。

#### 9.1.3 向量模型

与之前类似，使用 Ollama 的向量模型：

```Python
# 二、初始化向量模型
from langchain_ollama import OllamaEmbeddings

# 1.初始化向量模型
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  # 性价比高的模型
    dimensions=1024  # 可选：减少维度以节省存储
)
```

或者使用**阿里的云模型**：

```Python
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv
load_dotenv()

embeddings = DashScopeEmbeddings(
    model="text-embedding-v4"
)
```

准备工作完成。

### 9.2 VectorStore

**LangChain 中的操作是基于 VectorStore 的，初始化 VectorStore 时，它可以自动完成下列事情：**

- 自动根据 `Document` 中的数据生成 schema，有一些固定的字段：
  - `pk`：主键，如果提供了 id 就用你的 id 值，没有则由 Milvus 自动生成。
  - `text`：原始文本字段，存储的是 `Document` 的 `page_content` 值。
  - `向量字段`：会根据 `text` 值自动生成稠密和稀疏向量，名字可自定义。
  - `普通字段`：`Document` 的 `metadata` 会被展开，其中的每个字段都会成为 Collection 中的一个字段。
- 自动给向量字段加索引，但其它字段不会有索引。
- 初始化 Collection。
- 批量导入文档，也就是 Entity。

#### 9.2.1 初始化 VectorStore

示例代码：

```Python
# 三、初始化Collection，或者叫VectorStore
from langchain_milvus import Milvus, BM25BuiltInFunction
from app.core.config import settings

vectorstore = Milvus(
    embeddings,                             # 稠密向量模型
    collection_name="langchain_collection",  # collection名称
    enable_dynamic_field=False,
    builtin_function=BM25BuiltInFunction(   # 生成稀疏向量的函数
        analyzer_params={"type": "chinese"} # 指定中文分词
    ),
    vector_field=["dense", "sparse"],       # 向量字段，包括稠密和稀疏
    connection_args={
        "uri": settings.rag.milvus_url,     # milvus的uri路径
    },
    # index_params=[index_param],             # 可选，索引参数，必须与vector_field对应
    drop_old=True,                          # 是否删除旧的collection，避免重复创建
)
```

![image.png](图片/Day08/image%2017.png)

[RAG智能体补充](https://jcnexl65ylyy.feishu.cn/wiki/FJ4cwiipoiq3eikx85BcVjkUnae?create_from=create_doc_to_wiki&from=wiki)

**为什么不用 `enable_dynamic_field=True`**

开启后，追加的 source 字段**会塞到 Milvus 内置的 `$meta` 这个 JSONB 容器**，过滤语法是：`filter='$meta["source"] == "pdf"'`。

如果写成 `filter="source == 'pdf'"` 会报错。

#### 9.2.2 批量新增

新增调用 `add_documents()` 直接传入 `list[Document]` 即可，LangChain 会自动根据 Document 生成 Schema、Index、Collection，完全不用操心。

```Python
# 四、添加数据
vectorstore.add_documents(docs)
```

此时，查看 GUI 界面，会发现 Collection 创建完毕了：

![image.png](图片/Day08/image%2015.png)

而且数据页已经导入：

![image.png](图片/Day08/image%2011.png)

#### 9.2.3 删除

支持基于 id 的删除：

```Python
# 1.删除，传入id集合
vectorstore.delete([468439912009399490])
```

查看 GUI 界面，可以发现 id 为 `468439912009399490` 的文档已经没有了，总数量只有 20：

![image.png](图片/Day08/image%209.png)

### 9.3 检索

LangChain-Milvus 实现了 VectorStore 接口，所以用法与之前讲的 VectorStore 基本一样，并且也支持混合检索和融合策略。

以 `similarity_search_with_score` 为例，它接收参数：

- `query`：查询条件
- `k`：查询文档数量
- `ranker_type`：重排策略，目前只支持 `weighted`、`rrf` 两个值
- `ranker_params`：重排参数，`ranker_type` 不同，传入值也不同
  - `weighted`：传入 `{"weights": [0.4, 0.6]}`
  - `rrf`：传入 `{"k": 60}`

**注意**：一旦 Collection 设定了稀疏向量，LangChain 默认会自动开启**加权混合检索**，必须传入混合检索参数，否则会报错。

#### 9.3.1 基于权重的混合检索

```Python
# 五、基于权重的混合检索
query = "是谁通过一问一答的方式教学生的？"
# query = "给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？？"

# 带得分的相似度检索，返回值是list[tuple[Document, float]]
result = vectorstore.similarity_search_with_score(
    query,
    ranker_type="weighted",
    ranker_params={"weights": [0.4, 0.6]}
)

for doc, score in result:
    print(f"============score: {score}==============")
    print(doc.model_dump_json(indent=2))
```

#### 9.3.2 基于 RRF 的混合检索

```Python
# 六、基于RRF的混合检索
query = "是谁通过一问一答的方式教学生的？"
# query = "给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？？"

# 带得分的相似度检索，返回值是list[tuple[Document, float]]
result = vectorstore.similarity_search_with_score(
    query,
    ranker_type="rrf",
    ranker_params={"k": 60}
)

for doc, score in result:
    print(f"============score: {score}==============")
    print(doc.model_dump_json(indent=2))
```

#### 9.3.3 过滤搜索

LangChain 支持过滤检索，表达式与 Milvus 一样：

```Python
query = "是谁通过一问一答的方式教学生的？"
# query = "给教师的建议是谁写的，世界最早，成文于战国末期，作者是谁？？"

# 带得分的相似度检索，返回值是list[tuple[Document, float]]
result = vectorstore.similarity_search_with_score(
    query,
    ranker_type="rrf",
    ranker_params={"k": 60},
    expr='h3 like "%代表人物%"'
)

for doc, score in result:
    print(f"============score: {score}==============")
    print(doc.model_dump_json(indent=2))
```

#### 9.3.4 基于 Cross-Encoder 的混合检索

rrf 和加权是 LangChain 默认支持的重排方案，因此可以用 `ranker_type` 直接指定。

但 **LangChain 不支持 Cross-Encoder 混合检索，此时不能用 `ranker_type`，而是直接传递一个自定义的 `reranker`**。

以使用 DashScope 的重排模型为例：

1. 先定义生成 ranker 的函数

```Python
from pymilvus import Function, FunctionType
def create_cross_encoder_ranker(queries: list[str]):
    return Function(
        name="dashscope_semantic_ranker",  # ranker名词，唯一即可
        input_field_names=["text"],  # 原始文档字段（milvus的字段）
        function_type=FunctionType.RERANK,  # ranker类型，这里是固定值
        params={
            "reranker": "model",  # rerank类型，基于模型rerank，也就是cross-encoder
            "provider": "ali",  # rerank模型提供者
            "model_name": "gte-rerank-v2",  # rerank模型名称
            "queries": queries,  # 查询条件
            "max_client_batch_size": 5,  # 向模型发送请求时的批处理限制
        },
    )
```

2. 再定义混合检索函数：

```Python
def cross_encoder_hybrid_search(query: str, filter: str = ""):
    # 1.混合搜索
    _search_results = vectorstore.similarity_search_with_score(
        query,
        k=3,            # 最终返回的TopK
        fetch_k=5,      # 初筛时召回的文档的数量
        expr=filter,
        reranker=create_cross_encoder_ranker([query])
    )
    return _search_results
```

测试：

```Python
query = "教育的负面作用是什么"
results = cross_encoder_hybrid_search(query, 'h2 like "%教育的功能%"')
print(result)
```

结果：

```JSON
============score: 0.29470494389533997==============
{
  "id": null,
  "metadata": {
    "h1": "第二章 教育基本原理",
    "h2": "第一节 教育的功能",
    "h3": "（一）个体发展功能和社会发展功能",
    "pk": "15"
  },
  "page_content": "# 第二章 教育基本原理  \n## 第一节 教育的功能  \n### （一）个体发展功能和社会发展功能  \n教育的正向功能（积极功能）指教育有助于社会进步和个体发展的积极影响和作用。  \n教育的负向功能（消极功能）指阻碍社会进步和个体发展的消极影响和作用。  \n教育的显性功能是指教育活动依照教育目的，在实际运行中所出现的与之相吻合的结果。  \n教育的隐性功能指伴随显性功能所出现的非预期性的功能。",
  "type": "Document"
}
```
