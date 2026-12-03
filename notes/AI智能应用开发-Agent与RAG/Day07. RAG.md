---
title: "Day07. RAG"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "RAG"
  - "Python"
  - "LangChain"
  - "混合检索"
outline: [2, 4]
---

# Day07. RAG

## 1. 本节要点

- RAG（Retrieval-Augmented Generation，检索增强生成）的原理：通过检索外部知识作为上下文，增强 LLM 的回答，缓解知识局限、时间局限与幻觉问题。
- 知识库构建四步流程：文档加载 → 文本切分 → 向量化 → 存入向量库（离线阶段）。
- LangChain 提供的核心组件：Document Loader、Text Splitter、Embeddings 接口、VectorStore 接口。
- 语义检索依赖文本向量化与向量相似度，借助向量数据库（Milvus、Chroma、FAISS 等）高效召回。
- 切分策略需在“检索精准度”与“语义完整度”之间权衡，递归字符切分是通用首选。
- RAG 在线阶段三种架构：2-Step RAG、Agentic RAG、Hybrid，核心是“检索 + 增强生成”。

## 2. 认识 RAG

### 2.1 LLM 的局限性

大型语言模型（LLMs）功能强大，但存在几个关键局限性：

- **知识局限性**：模型的回答都来自训练数据，对于完全未接触过的专业领域，无法给出正确答案。
- **时间局限性**：训练数据来自历史数据，例如 DeepSeek 的训练数据截止于 2026 年，无法回答实时问题。

要解决这些问题，就需要用到 RAG 技术。本节学习 RAG 技术的原理，以及在 LangChain 中如何实现 RAG。

### 2.2 什么是 RAG

**RAG**，即 **R**etrieval-**A**ugmented **G**eneration（检索增强生成），指通过检索加载**额外的知识作为上下文信息**，来增强 LLM 的生成回答。

### 2.3 幻觉与外挂知识库

以某保险公司的智能客服为例：受限于知识局限性，LLM 对该公司的产品、理赔条款完全不知道，若强行回答只会“一本正经地胡说八道”，即所谓**幻觉**。

按照 RAG 的思想，可以把 LLM 不知道的知识作为提示词的一部分发送给他，LLM 就能根据提示词中的知识来回答用户问题。例如：AI 保险客服不知道保险合同条款，当用户提问时，把保险公司的所有保险条款和用户问题都作为提示词一起给模型，模型拿到完整的保险条款文档后即可据以回答。

但现实存在两个问题：

- 模型的上下文窗口有限，目前最大也就 1M token。而保险商城的条款文档总数据量可能达到 GB 级别，远超上下文窗口。
- 即便上下文没超出，每次提问都输入 1M token 的上下文也非常浪费，token 越多收费越贵。

### 2.4 知识切分

要让模型回答超出其训练数据的问题，必须在请求模型时**携带额外知识数据（知识库）**。但知识库太大时存在两个问题：可能超出模型上下文限制、浪费大量 Token 导致成本高。

解决思路：知识库虽大，但回答用户问题只需要其中**相关的一小部分**。可以把知识库切分成一个个**知识片段（chunk）**，当用户提问时，**只携带与问题相关的知识片段**。

仍以保险商城智能客服为例，可按照规则切分：

- 按保险产品切分，每个产品一个条款文档。
- 按条款内容切分，例如：投保范围、保险责任、受益人、保费缴纳、免赔策略等。

切分后，当用户提问时找到相关知识块拼入提示词即可，从而：

- 知识片段体积小，不会超出上下文限制。
- 知识片段 Token 少，成本低。

新的问题随之出现：切分后知识片段那么多，如何知道哪个片段与用户问题有关？

### 2.5 知识检索

知识库切分成无数知识片段后，面临一个难题：如何从海量片段中找到与用户问题相关的那一个？

一种朴素想法是把知识片段存入 Elasticsearch，基于全文检索算法搜索。这能解决一部分问题，但无法保证每次都检索到正确答案。例如用户问“我得过肝炎，能买这款产品吗”，语义上是在问**承保范围**，但用关键字全文检索很难命中对应条款，必须从**语义分析**来检索。

用户问题、知识片段都是文字，需要一种办法判断两端文字语义是否接近。

#### 2.5.1 向量相似度

模型理解人类语言的方式是 **Word Embedding（词嵌入）**，即把词转为多维向量，这些向量映射到多维空间时，不同方向、大小就具备不同的语义。（embedding 在人工智能和机器学习中通常指把文本、图片等内容转换为能够反映其特征或语义关系的数值向量。）

想了解词向量原理可查看视频：

https://www.bilibili.com/video/BV178w1z7EHQ/?p=4&share_source=copy_web&vd_source=852a7cd7a68e9348360777cc48463710

![image.png](图片/Day07/image%2011.png)

![image.png](图片/Day07/image%207.png)

知识检索时，不是把每个词转为向量，而是把用户的问题（一句话）转为向量、把知识片段（一段话）转为向量，然后比较**向量相似度**来判断两者含义是否接近。

衡量向量相似度（以二维向量为例）的常见方法：

- **余弦相似度（Cosine similarity）**：两个向量之间的夹角。
- **欧氏距离（Euclidean distance）**：两点之间的直线距离。
- **点积（Dot product）**：一个向量在另一个向量上的投影量。

![image.png](图片/Day07/image.png)

![image.png](图片/Day07/image%2012.png)

通常，两个向量之间**距离越近**，相似度越高（距离值越小，相似度越高）。把文本转为向量后，就可以通过向量距离来判断文本的相似度。

好的**向量模型**要尽可能让含义相似的文本在空间中距离更近：

![image.png](图片/Day07/image%206.png)

阿里云百炼平台提供了很多用于知识检索的向量模型：

https://bailian.console.aliyun.com/cn-beijing?tab=doc#/doc/?type=model&url=2842587

![image.png](图片/Day07/image%204.png)

仅有向量模型还不够：若知识切分后有成千上万的知识块，每块都有自己的向量值，要在这么多块中找出相关的向量需要大量计算。此时需要向量数据库。

#### 2.5.2 向量数据库

向量数据库的两个主要作用：

- 存储向量数据（知识片段）。
- 基于相似度检索向量数据（知识片段）。

LangChain 支持市面上常见的各种向量数据库，具体可查看官方文档：

https://docs.langchain.com/oss/python/integrations/vectorstores

企业常用向量数据库可分为三类：

- **专用的向量数据库**：从底层专为向量检索设计，在高并发、低延迟、海量数据场景下表现最佳。
- **传统数据库集成向量功能**：通过插件或新增模块支持向量检索，优点是复用现有运维能力和生态。
- **云原生向量数据库**：运维成本较低。

新兴专用向量数据库：

| 数据库名称 | 核心特点                                                     | 典型企业场景                                           |
| ---------- | ------------------------------------------------------------ | ------------------------------------------------------ |
| Pinecone   | 全托管、无需运维、索引优化强                                 | 适合不希望管理基础设施的 SaaS 公司、初创企业。         |
| Milvus     | 最流行的开源向量数据库，功能全面（支持多种索引、混合查询）。 | 适合有数据安全要求、需要自建或私有化部署的中大型企业。 |
| Qdrant     | 用 Rust 编写，性能极高，支持丰富的过滤条件（Payload）。      | 适合需要复杂元数据过滤的场景（如电商、社交推荐）。     |
| Weaviate   | 内置 ML 模型（可直接向量化数据），支持 GraphQL 接口。        | 适合希望简化数据预处理流程、使用 GraphQL 的团队。      |
| Chroma     | 轻量级、嵌入式使用（类似 SQLite），与 LangChain 集成最紧密。 | 适合原型验证、AI 应用快速开发、个人/小团队项目。       |

传统数据库新增向量功能：

| 产品名称                   | 向量功能特点                                                | 常见用途                                         |
| -------------------------- | ----------------------------------------------------------- | ------------------------------------------------ |
| **Elasticsearch**          | 通过 `dense_vector` 字段和 `knn` 查询支持向量搜索。         | 已有 ES 集群的企业、日志+向量混合搜索场景。      |
| Pgvector (PostgreSQL 扩展) | 最流行的关系型数据库向量扩展，简单稳定，支持精确/近似搜索。 | 技术栈以 PostgreSQL 为主、不想引入新组件的企业。 |
| **Redis**                  | 通过 RediSearch 模块提供向量相似度搜索。                    | 需要超低延迟（缓存级）、实时推荐场景。           |
| ClickHouse                 | 通过余弦/欧氏距离函数支持向量检索                           | 大规模数据分析+向量检索结合的 OLAP 场景。        |

企业开发首推 **Milvus**（性能最好，开源免费）。个人测试可用 Milvus Lite（不支持 Windows）或 Chroma，二者都支持本地嵌入（类似 SQLite）。

### 2.6 最终蓝图：RAG 核心流程

至此，RAG 所需的核心技术和原理已清晰，也能理解 RAG 名字的由来：

- **检索（Retrieval）**：利用向量相似度检索知识片段。
- **增强（Augmented）**：用检索到的知识片段增强模型，减少幻觉。
- **生成（Generation）**：模型基于知识片段生成答案。

综上所述，RAG 分为两大阶段：

- **离线阶段**：负责构建知识库
  1. **知识加载**：读取各种来源的知识库数据，解析、清洗数据，形成文档（Documents）。
  2. **知识切分**：把清洗后的知识文档切分成一个个知识片段（Chunks）。
  3. **向量化**：利用向量模型将知识片段转为向量，使语义相近的文本在向量空间中彼此邻近。
  4. **存储向量**：将处理好的向量及对应知识片段存入向量数据库。
- **在线阶段**：负责检索知识，生成回答
  1. **问题向量化**：利用向量模型（必须与离线阶段同一个模型）将用户问题转为向量。
  2. **知识召回**：在向量数据库中检索与问题向量最相似的文档 TopN。
  3. **生成回答**：把检索到的知识片段与用户提问组织为新提示词，发给大模型，生成回答。

### 2.7 LangChain 的 RAG 组件

LangChain 为简化 RAG 开发提供了大量组件，覆盖每个流程：

- **离线阶段**
  1. **知识加载**：`Document Loader` 组件。
  2. **知识切分**：`Text Splitter` 组件。
  3. **向量化**：`Embeddings` 接口，兼容各类向量模型。
  4. **存储向量**：`VectorStore` 接口，兼容各类向量数据库。
- **在线阶段**
  1. **问题向量化**：同样基于 `Embeddings` 接口。
  2. **知识召回**：`VectorStore` 组件，简化知识片段的检索操作。
  3. **生成回答**：拼接召回知识片段和用户问题，调用模型即可。

### 2.8 RAG 代码预览

下面先了解 LangChain 实现 RAG 的代码流程，建立整体认知。

首先安装依赖：

```Python
uv add langchain-ollama langchain-text-splitters langchain-community pypdf
```

在 `notebooks` 下新建 `day07` 目录，再新建 `01.RAG预览.ipynb` 文件：

![image.png](图片/Day07/image%201.png)

课前资料【**资料/04.课前代码/resources**】中有一些待处理的文档：

![image.png](图片/Day07/image%209.png)

将其复制到 `notebooks/day07/resources`：

![image.png](图片/Day07/image%2014.png)

`01.RAG预览.ipynb` 的完整代码如下：

````Python
from langchain_text_splitters import CharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore
from langchain.chat_models import init_chat_model
from langchain_ollama import OllamaEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from dotenv import load_dotenv

load_dotenv()
# ===============一、构建知识库阶段====================
# =============1.加载文档===============
loader = PyPDFLoader(file_path="resources/贵州茅台研报.pdf", mode="single")
docs = loader.load()

# =============2.切分文档===============
# 创建递归切分器
splitter = CharacterTextSplitter(separator="\n", chunk_size=800, chunk_overlap=150)
# 切分文档
chunks = splitter.split_documents(docs)
print(f"分块数量：{len(chunks)}")

# =============3.向量化===============
# 向量模型，这里用阿里云的向量模型
embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b", dimensions=1024)
# =============4.存入向量库===============
# 创建向量库，需要指定向量模型，存储文档时会自动调用向量模型完成向量化
vectorstore = InMemoryVectorStore.from_documents(chunks, embeddings)

# ==============二、在线问答阶段================
model = init_chat_model(
    "deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}}
)


def try_rag(query: str):
    # 1.检索文档（VectorStore会自动把问题向量化，召回相关知识片段）
    retrieved_docs = vectorstore.similarity_search(query, k=2)
    # 2.拼接上下文提示词
    content = "\n\n".join(doc.page_content for doc in retrieved_docs)
    prompt = f"""你基于我提供的报告回答用户问题，报告中没提及的就说不知道，不要自己编造答案.
    report: ```{content}```
    query: {query}"""
    # 3.调用模型，生成答案
    response = model.invoke(prompt)
    return response.content


# ================三、测试=================
print(try_rag("茅台收盘价多少"))
print('=' * 100)
print(try_rag("茅台2025年的市盈率和市净率是多少"))
````

测试：

```C++
print(try_rag("茅台收盘价多少"))
```

回答：

```Python
根据您提供的报告，贵州茅台的收盘价为1458.49元。
```

简单问题 RAG 可以正常回答，但复杂一点就会出问题：

```C++
print(try_rag("茅台2025年的市盈率和市净率是多少"))
```

回答：

```Python
根据您提供的报告，其中提及了贵州茅台2025年的市盈率（PE）为22.2倍（见表格2“2025A/E”列），但报告中未提及2025年的市净率（PB）数据。因此，无法回答市净率的问题。
```

文档中明明有相关信息，回答却没有，说明该 RAG 系统在知识检索上存在问题。

可见，LangChain 提供的组件虽能帮助快速搭建 RAG 系统，但要想开发稳定、可靠的 RAG 系统，仍有许多需要优化的地方。

接下来分为两个阶段学习这些 RAG 组件的用法及优化细节：

- **第 1 节. 构建知识库**：核心关注离线阶段每个组件的用法及企业优化方案。
- **第 2 节. RAG Agent**：核心关注如何利用 LangChain 构建 RAG Agent，实现在线阶段的知识检索和问答。

## 3. 构建知识库

知识库构建的完整流程如图，主要包含 4 个步骤：

- 文档加载
- 文档切分
- 向量化
- 存入向量库

下面逐一学习每个步骤对应的工具。

### 3.1 准备文档资源

课前资料中已准备了一些资源文档：

![image.png](图片/Day07/image%202.png)

将其复制到 `notebooks/day07` 目录中：

![image.png](图片/Day07/image%2010.png)

### 3.2 文档加载（Document Loaders）

企业真实业务场景中需要加载的文档类型多样：PDF、Word、Text、CSV、Html 等。这些来源的数据格式、文档结构差异很大，PDF 中还可能有扫描件。而 RAG 系统更擅长处理普通文本，因此不管哪种来源，都需要处理成普通文本才能存入向量库。

LangChain 提供了丰富的**文档加载器（Document Loaders）**，支持从各种来源加载文档：

- **Webpages**：将网页内容加载为 Document，例如 WebBaseLoader。
- **PDFs**：将 PDF 文件加载为 Document，例如 PyPDF、OpenDataLoader PDF。
- **CommonFiles**：各种常见文件类型加载为 Document，例如 TextLoader、CSVLoader。
- **Social platforms**：从社交媒体加载文档，例如 Twitter、Reddit。
- **Messaging services**：从消息平台加载文档，例如 Telegram、WhatsApp、Discord。
- **Productivity tools**：从生产力工具加载文档，例如 Figma、Github、Slack。

更多文档加载器参考 LangChain 官网：

https://docs.langchain.com/oss/python/integrations/document_loaders#all-document-loaders

#### 3.2.1 BaseLoader 和 Document

LangChain 提供的所有加载器都继承了 `BaseLoader`，因此都具有通用的文档加载方法：

- `load()`：一次性加载所有文档。

`BaseLoader` 的部分源码如下：

```Python
class BaseLoader(ABC):  # noqa: B024
    """Interface for document loader. """

    def load(self) -> list[Document]:
        """Load data into `Document` objects.

        Returns:
            The documents.
        """
        return list(self.lazy_load())

    # ... 略
```

`load()` 方法加载数据后返回 `list[Document]`，`Document` 是 LangChain 中表示文档片段的对象，包含两个核心字段：

- `page_content`：文档内容。
- `metadata`：元数据（如来源、页码等）。

下面以 PDF 文档加载为例，了解 LangChain 的 Document Loader 用法。

#### 3.2.2 PyPDFLoader

PyPDFLoader 用于加载 PDF 文件，依赖 pypdf，由 LangChain 的 Community 社区提供支持。

**注意**：langchain-community 不再被 LangChain 官方维护，也不再推荐使用，这里只做演示，不做推荐。

先安装对应依赖：

```Python
uv add langchain-community pypdf
```

PyPDF 支持两种模式：

- `single`：整个文档作为一个 Document，可自定义文档页与页之间的分隔符。
- `page`：每页作为一个 Document。

它可把 PDF 加载为多种格式：json、Markdown、html、文本等。

示例：

```Python
from langchain_community.document_loaders import PyPDFLoader

# 初始化并配置文档加载器
loader = PyPDFLoader(
    file_path='resources/贵州茅台研报.pdf',
    mode="page"  # single: 整个文件作为1页文档. page：按PDF分页
)

# 加载PDF文件，得到list[Document]
docs = loader.load()
print(f'文档数量:{len(docs)}')

# 遍历，得到每一个Document，都包含page_content和metadata两个属性
for i, doc in enumerate(docs):
    print(f"==============Doc_{i}=================")
    print("metadata = ", doc.metadata)
    print("page_content = ", doc.page_content)
```

把文档保存到本地看看：

```Python
# 写到本地看看
with open("./resources/r1.md", "w", encoding="utf-8") as f:
    f.write(docs[0].page_content)
```

会发现整篇文档格式混乱，pypdf 处理复杂 PDF 并不拿手。

#### 3.2.3 MinerU

某些行业的 PDF 结构非常复杂，可能包含左右分栏、复杂表格、图文混排、图片扫描件等情况，需要文档结构识别模型、多模态模型、表格处理、OCR 等专用工具。用 LangChain 默认的 PDF 加载工具无法满足。

市面上有很多专业工具已实现这些功能。

**常见 PDF 处理工具**

| 维度                 | Docling (IBM)                                                  | Marker                                                         | MinerU (上海AI实验室)                                               | Unstructured                                              |
| -------------------- | -------------------------------------------------------------- | -------------------------------------------------------------- | ------------------------------------------------------------------- | --------------------------------------------------------- |
| 核心定位             | 企业级多格式文档处理与 AI 集成平台                             | 轻量、快速的 PDF/图像转 Markdown 工具                          | 高精度中文及复杂文档解析专家                                        | 非结构化数据的通用 ETL 预处理平台                         |
| 开发背景             | IBM 苏黎世研究院，现为 Linux 基金会项目                        | 个人开发者 Vik Paruchuri 创建，后获商业支持                    | 上海人工智能实验室 (OpenDataLab)                                    | Unstructured Technologies Inc. (商业公司)                 |
| **开源协议**         | MIT (极其宽松，商用友好)                                       | GPL-3.0 / 商业授权 (商用受限)                                  | Apache-2.0 (商用友好)                                               | Apache-2.0 (核心库开源，高级功能闭源)                     |
| **多格式支持**       | 极强。原生支持 PDF、Word、PPT、Excel、HTML、图片等             | 专注于 PDF 及部分图片                                          | 原生支持 PDF、Word、PPT、Excel、HTML、图片等                        | 全能型。支持数十种文件格式（Epub, EML, Docx 等）          |
| **公式识别 (LaTeX)** | 支持（通过内置模型解析）                                       | 极强。专门针对论文公式进行了大量黑盒优化                       | 顶级。内置专门的公式识别模型，学术论文还原度极高                    | 较弱，通常只做普通文本提取或依赖第三方                    |
| **表格提取能力**     | 优秀（采用 IBM 专门的 Table Transformer 模型）                 | 良好                                                           | 极强。能精准识别复杂表格并转为 HTML/Markdown                        | 良好（但开源版本较基础，高级提取需付费 API）              |
| **多栏/复杂排版**    | 极强（对多栏阅读顺序的恢复非常精准）                           | 优秀（基于启发式规则和模型结合）                               | 极强。对双栏、多栏论文的去页眉页脚及版面分析极佳                    | 良好（依赖分区模型，但在极端复杂排版下可能错序）          |
| **性能与速度**       | 综合性能均衡，一篇学术基准论文中表现最优（RAG 准确率达 94.1%） | 速度最快，在 H100 GPU 批处理模式下可达 25 页/秒，单页约 0.6 秒 | 处理速度较快，约为 200 页/分钟，私有化部署下 200 页文档解析需 18 秒 | 速度一般，但通过 API 和多种分割策略，可在速度与质量间权衡 |
| **RAG 生态对接**     | 原生深度集成 LangChain 和 LlamaIndex                           | 需要手动处理输出的 Markdown                                    | 适合作为预处理流，生态对接需自行封装                                | 管道（Pipeline）生态极其成熟，原生适配各种向量数据库      |

> RAG Flow（RAG 的服务器）—> DeepDoc

商业友好的开源产品有三款：Docling、MinerU、Unstructured。其中文档处理能力最强的两个是 Docling 和 MinerU。而 MinerU 是国人开发，处理速度和精度都非常优秀，推荐使用。

MinerU 和 Docling 都可以本地部署使用，追求最佳性能需要本地 GPU 加速、部署本地视觉模型、OCR、Cuda 工具，对数据隐私要求高的用户可选择本地部署。

MinerU 提供公共 API 服务、桌面客户端、SDK 等工具，每天可免费处理 5000 个不超过 200 页的文档，小于 20 页的文档不限数量，对数据隐私要求不高且希望降低运维成本的企业非常友好。

**注册 MinerU**

MinerU 的公共 API 服务提供两种模式：

- 🎯 精准解析 API — 需申请 Token，支持单文件/批量、表格/公式/多格式输出，限制页数 ≤ 200。
- ⚡ Agent 轻量解析 API — 免登录，IP 限频防滥用，专为 AI Agent 工作流设计，限制页数 ≤ 20。

使用**精准解析**模式必须注册账号、开通 API Token（无需收费）。

注册地址：https://mineru.net/

登录后访问【**API**】页面，点击【**API 管理**】菜单，再点击【**创建 Token**】按钮即可生成 Token，它是你的访问凭证。

![image.png](图片/Day07/image%2013.png)

**配置 TOKEN**

为方便使用，把注册得到的 TOKEN 配置到项目的 `.env` 中：

```Python
# MinerU
MINERU_TOKEN=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

然后修改 `app.core.config.py` 文件，添加一个 RAG 相关配置类，加入 `mineru_token` 配置项：

```Python
class RAGSettings(EnvSettings):
    """RAG相关配置"""
    mineru_token: str = Field(alias="MINERU_TOKEN")

class Settings(BaseSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    jwt: JWTSettings = Field(default_factory=JWTSettings)
    rag: RAGSettings = Field(default_factory=RAGSettings)
```

**使用 MinerU**

MinerU 的 API 基于 HTTP 协议，理论上可直接基于 HTTP 请求调用，但较为麻烦。MinerU 还提供多种访问方式：基于 Skills 和 MCP、基于 CLI、基于 SDK（支持 Python、JS、TS、GO）、基于 RAG 框架（LangChain、Dify、RAGFlow、LlamaIndex 等）等。详见官方文档：https://mineru.net/ecosystem?tab=cli

重点说两种：

- **SDK**：原生 SDK，兼容性最好，可自由处理 MinerU 解析好的 markdown、images、json。
- **LangChain**：完美适配 LangChain，但解析 PDF 时只能得到 markdown，其它内容无法获取。

MinerU 其它用法参考官方教学文档：[03 课：MinerU 在线 API 实战教程](https://aicarrier.feishu.cn/wiki/GtAmwcXKWivnGRk4nghcXaiNnrg)
MinerU 本地部署参考：[02 课：MinerU 多环境部署实践：从开源容器化到信创生态适配](https://aicarrier.feishu.cn/wiki/B8EpwqoGyi2RpbkYIZGcRdJ6nng)

官方 SDK 更灵活，下面学习官方 SDK 的用法。

**SDK 用法**

先安装依赖：

```Plain Text
uv add mineru-open-sdk
```

Flash 模式（无需 Token）：

```Python
from mineru import MinerU

# 创建客户端，Flash 模式，无需Token
client = MinerU()
# 解析文件
result = client.flash_extract("./resources/sample.pdf")

# 获取markdown
print(result.markdown)
# 保存到本地
result.save_markdown("./resources/r2.md")
```

Precision 模式（需要 Token）：

```Python
from mineru import MinerU
from app.core.config import settings

# 创建客户端，Precision 模式，需要Token
client = MinerU(settings.rag.mineru_token)
# 解析文件
result = client.extract("./resources/sample.pdf")

# 获取markdown
print(result.markdown)
# 输出到本地
result.save_markdown("./resources/r3.md", with_images=True)
```

**OCR 功能**

对于扫描件类型的 PDF，MinerU 处理也毫不费力，只需把 OCR 参数改为 True：

```Python
from mineru import MinerU
from app.core.config import settings

# 创建客户端，Precision 模式，需要Token
client = MinerU(settings.rag.mineru_token)
# 解析文件，支持各种自定义参数，例如：ocr
result = client.extract('./resources/small_ocr.pdf', ocr=True)

# 获取markdown
print(result.markdown)
# 输出到本地
result.save_markdown('./resources/output/r4.md')
```

MinerU 不仅能处理 PDF，也能处理 Html、ppt、pptx、doc、docx、xls、xlsx、图片等多种格式，理论上有这一种加载器就能满足 99% 的企业需求，且免费。

![image.png](图片/Day07/image%203.png)

### 3.3 文本切分（Text Splitters）

LLM 的上下文窗口有限，不能把加载的整个文档直接扔进去，需要切分成合适大小的块（chunk）。切分大小要考虑两点：

- **检索精准度**：能精准找到与问题最相关的 chunk。
- **语义完整度**：检索到的 chunk 必须能覆盖回答用户问题的所有信息。

这两点是矛盾的，因为 RAG 是根据**整个 chunk 的语义生成一个向量**：

- chunk **越大**，噪音越多，语义越不精准，检索精度低；但语义完整度高。
- chunk **越小**，噪音越少，语义越精准，检索精度高；但语义完整度低。

总结：

- **太大**：包含过多无关信息，检索精度下降。
- **太小**：丢失上下文，语义不完整。

常见文档切分策略：

| 策略名称         | 核心原理                                                                    | ✅ 优点                                  | ❌ 缺点                                              | 适用场景                                           |
| ---------------- | --------------------------------------------------------------------------- | ---------------------------------------- | ---------------------------------------------------- | -------------------------------------------------- |
| **固定长度切分** | 按预设字符数或 Token 数切分                                                 | 实现简单，速度快，可预测。               | 易在句子中间截断，严重破坏语义完整性，或出现超大块。 | **日志**、代码等结构不敏感文本；或作为性能基线。   |
| **递归切分**     | 按优先级分隔符（如段落 `\n\n` > 句子 `。`）逐级递归分割，直至满足大小要求。 | 尊重文档结构，语义完整性好，能动态调整。 | 对无标准分隔符的文本效果下降。                       | **通用首选**，适用于报告、文章等大多数规范文档。   |
| **语义切分**     | 用嵌入模型计算相邻句子相似度，在低于阈值时切分，识别主题转折点。            | 最大限度保持语义连贯性，分块质量高。     | 计算成本高，依赖嵌入模型精度。                       | 对语义完整性要求极高的场景，如学术论文、法律文件。 |
| **结构感知切分** | 利用文档元数据（如 Markdown/HTML 标题）识别逻辑区块进行切分。               | 天然符合文档组织逻辑，**结构清晰准确**。 | 需要格式良好的文档，灵活性受限。                     | Markdown、网页等有清晰原生结构的文档。             |
| **滑动窗口切分** | 固定窗口，通过高重叠率（如 20%）滑动生成连续分块，保留上下文。              | 上下文连接紧密，避免信息断裂。           | 冗余度高，存储和计算开销大。                         | 可以与其它策略结合                                 |

LangChain 对常见切分策略都有支持，下面逐一学习。

#### 3.3.1 TextSplitter 接口

先安装 `langchain-text-splitters` 依赖：

```Python
uv add langchain-text-splitters
```

LangChain 提供统一的接口 `TextSplitter`，其部分源码如下：

```Python
class TextSplitter(BaseDocumentTransformer, ABC):

    @abstractmethod
    def split_text(self, text: str) -> list[str]:
        """ Split text.
        Args:
            text: The text to split.

        Returns:
            A list of text chunks.
        """

    def split_documents(self, documents: Iterable[Document]) -> list[Document]:
        """Split documents.
        Args:
            documents: The documents to split.

        Returns:
            A list of split documents.
        """
        # ... 略
```

最常用的两个函数：

- `split_text`：接收普通文本，返回切分好的文本列表。
- `split_documents`：接收 `Document` 列表，返回切分后的 `Document` 列表。

大部分切分器都实现了 `TextSplitter` 接口，提供这两个方法，虽然**切分规则不同，但用法大同小异**。

#### 3.3.2 固定长度切分（不推荐）

最简单的固定长度切分，LangChain 提供了两个实现：按字符大小切分、按字节大小切分，都用到 `CharacterTextSplitter`。

**CharacterTextSplitter - 按字符切分**

常见三个参数：

- `separator`：分隔符，以此作为分隔的基本单元。
- `chunk_size`：每一块的理想大小。
- `chunk_overlap`：下一块与上一块重叠的大小（滑动窗口切分）。

先准备一段文本：

```Python
# 准备一段较长的文本
doc = """
大型语言模型是近年来人工智能领域最令人瞩目的突破性技术之一。GPT-3、GPT-4、BERT、T5等模型的出现，彻底改变了自然语言处理领域的研究范式。这些模型基于深度学习架构。通过在海量文本数据上进行预训练，学习到了丰富的语言知识和世界知识。检索增强生成是近年来兴起的一种重要技术范式，它通过将大型语言模型与外部知识检索系统相结合，有效解决了模型知识更新困难、事实性错误、缺乏专业领域知识等问题。在这种范式中，当用户提出一个问题时，系统首先从外部知识库中检索相关的文档片段，然后将这些片段与用户问题一起作为输入传递给大型语言模型进行答案生成。这种方法不仅提高了模型回答的准确性，还增强了模型的可解释性和可控性。文本分割是构建检索增强生成系统的关键预处理步骤，因为检索的对象通常是文本片段，而分割的质量直接影响后续检索的精确度和召回率。如果分割策略不合理，会带来一系列严重的问题，比如当分割过于粗粒度时检索到的内容可能包含大量无关信息，当分割过于细粒度时则可能丢失关键的上下文信息。

LangChain提供了多种文本分割器实现。CharacterTextSplitter使用指定的单个分隔符对文本进行分割，实现简单高效。RecursiveCharacterTextSplitter则持有一个分隔符优先级列表，能够递归地尝试不同粒度的分隔符。这个分割器因此在处理结构复杂、格式多样的文本时表现更佳，也是LangChain官方推荐的默认分割器。在实际的工程实践中，选择合适的文本分割策略需要综合考虑文本本身的特征和下游任务的具体需求。

通过合理的实验设计和评估，开发者可以找到最适合特定场景的分割策略。
"""
```

示例：

```Python
from langchain_text_splitters import CharacterTextSplitter

# 创建字符切分器
text_splitter = CharacterTextSplitter(
    separator="。",        # 分隔符，空就是任意位置都可分隔
    chunk_size=200,        # 每块最大200字符
    chunk_overlap=40,      # 块之间重叠40字符
)

# 切分文本
chunks = text_splitter.split_text(doc)

print(f"原始文本长度: {len(doc)} 字符")
print(f"切分为 {len(chunks)} 个块:\n")
for i, chunk in enumerate(chunks):
    print(f"--- Chunk {i+1} ({len(chunk)}字符) ---")
    print(chunk)
    print()
```

**CharacterTextSplitter - 按 Token 切分**

使用 OpenAI 开源的 tiktoken 计算 token 数量，按 token 数量切分，更精确地控制发送给 LLM 的 token 数。

```Python
from langchain_text_splitters import CharacterTextSplitter

# 创建字符切分器
# 使用from_tiktoken_encoder，LangChain自带，无需额外安装tiktoken
token_splitter = CharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base",    # token分词器编码名
    chunk_size=200,                 # 每块最多200 token
    chunk_overlap=40,               # 块之间重叠40 token
)

chunks = token_splitter.split_text(doc)

print(f"原始文本长度: {len(doc)} 字符")
print(f"切分为 {len(chunks)} 个块:\n")
for i, chunk in enumerate(chunks):
    print(f"--- Chunk {i+1} ({len(chunk)}字符) ---")
    print(chunk)
    print()
```

#### 3.3.3 递归字符切分（推荐）

LangChain 提供 `RecursiveCharacterTextSplitter` 类实现递归字符切分，是官方推荐的通用文本切分器，在不超过目标块大小的前提下，尽可能保持段落和句子的完整性。

关键参数：

| 参数              | 作用                                                                                             | 默认值（通常情况）             |
| ----------------- | ------------------------------------------------------------------------------------------------ | ------------------------------ |
| `chunk_size`      | 目标块大小（以字符/token 计）。分割器努力让每个块的文本长度不超过这个值。                        | `4000`                         |
| `chunk_overlap`   | 块间重叠长度。保留共同上下文，避免在关键信息处被切断。                                           | `200`                          |
| `separators`      | 自定义分隔符**优先级列表**。这是控制分割行为的核心，可根据文档格式（如代码、Markdown）调整顺序。 | **`["\n\n", "\n", "。", ""]`** |
| `length_function` | 长度计算函数。决定用何种方式测量文本长度（如 `len` 计字符数，或 `tiktoken` 计 token 数）。       | `len`                          |

切割流程：

1. 输入：原始长文本 `T`，目标块大小 `size`，有序分隔符列表 `separators`（如 `["\n\n", "\n", "。", " ", ""]`，优先级从高到低）。
2. 第一步：用当前优先级最高的分隔符（如 `\n\n`）尝试将 `T` 分割成若干块。
3. 检查与判断：遍历每个块。若长度 ≤ `chunk_size`，保留为最终文本块；若 > `chunk_size`，则不能接受。
4. 递归降级：对所有超大块，放弃当前分隔符，改用下一个优先级更低的分隔符再次分割。
5. 重复第 3、4 步，直到所有块都 ≤ `chunk_size`。
6. 最终手段：若尝试所有分隔符仍有块 > `chunk_size`，则在最后一级分隔符（通常是空字符串 `""`，即按字符切分）上强制按 `chunk_size` 长度硬截断。

![image.png](图片/Day07/image%205.png)

示例代码：

```Python
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 创建递归切分器
recursive_splitter = RecursiveCharacterTextSplitter(
    chunk_size=30,
    chunk_overlap=10,
    separators=["\n\n", "。", ","]  # 优先级从高到低
)

# 切分文档
chunks = recursive_splitter.split_text(doc)

print(f"切分为 {len(chunks)} 个块:\n")
for i, chunk in enumerate(chunks):
    print(f"--- Chunk {i+1} ({len(chunk)}字符) ---")
    print(chunk)
    print()
```

#### 3.3.4 结构感知切分

**结构感知切分**利用文档元数据识别文档本身的逻辑区块进行切分，例如 Markdown 中的多级标题、JSON 结构中的字段、Html 中的标签等。

LangChain 提供对应不同文档类型的结构感知切分器，例如：MarkdownHeaderTextSplitter、RecursiveJsonSplitter、HTMLHeaderTextSplitter、RecursiveCharacterTextSplitter.from_language() 等。下面以 Markdown 为例演示。

示例代码：

```Python
from langchain_text_splitters import MarkdownHeaderTextSplitter

# 准备一段较长的文本
with open('./resources/评估.md', 'r', encoding='utf-8') as f:
    doc = f.read()

# 切分依据，这里是按照三级标题
headers_to_split_on = [
    ("#", "Header 1"),
    ("##", "Header 2"),
    ("###", "Header 3"),
]

# 创建切分器
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on,
    strip_headers=False  # 文本中是否携带标题
)

# 切分文档，接收str，返回值是list[Document]
chunks = markdown_splitter.split_text(doc)

for chunk in chunks:
    print(chunk.model_dump_json(indent=2))
```

![image.png](图片/Day07/image%208.png)

**注意**：

- `MarkdownHeaderTextSplitter` 并未实现 `TextSplitter` 接口，只有一个 `split_text` 方法。
- `split_text` 方法只接收字符串，返回值一定是 `list[Document]`。

#### 3.3.5 总结

没有绝对正确的文档切分方式，一定要根据具体文档具体判断。

若采用 MinerU 这样的文本加载器，其输出格式通常是 Markdown，有严谨的文档结构，建议的切分方式是：

- 优先采用 Markdown 的**文档结构切分**，语义完整度高，且能记住自己所处的章节。
- 当基于文档结构切分的块太大时，对超过目标 size 的块采用**递归字符切分**，但要保留 header 到每一个分块。

即可以**把多种切分器混合使用**。

### 3.4 向量化（Embeddings）

文档切分成块后，下一步是文本向量化。向量化是将文本转换为高维向量的过程，语义相似的文本在向量空间中距离更近，这是语义检索的基础。

目前比较常见的**小规模、开源**文本向量模型：

| 模型                          | 参数量 | 维度 | 最大长度 | 核心特点                                                                        |
| ----------------------------- | ------ | ---- | -------- | ------------------------------------------------------------------------------- |
| Qwen3-Embedding-0.6B          | 0.6B   | 1024 | 32K      | MTEB 多语言榜 64.34 分，支持 MRL 维度压缩，多语言能力强                         |
| jina-code-embeddings-0.5B     | 0.5B   | 896  | 32K      | 代码检索 SOTA，MTEB Code 平均 78.72%，支持 15+ 编程语言，Last-token 池化        |
| jina-embeddings-v5-omni-nano  | ~1.0B  | 768  | 8K       | 全模态（文本/图像/音频/视频/PDF），冻结底座仅训练 0.35% 参数，支持 MRL 维度压缩 |
| jina-embeddings-v5-omni-small | ~1.6B  | 1024 | 32K      | 全模态四模态平均 53.93 分，文本侧与 v5-text 逐字节兼容，MMTEB 文本 67.0 分      |
| jina-code-embeddings-1.5B     | 1.5B   | 1536 | 32K      | 代码检索 AVG 79.04%，匹配 voyage-code-3 闭源模型，支持 GGUF 量化                |
| BGE-M3                        | 0.56B  | 1024 | 8K       | 支持稠密+稀疏+多向量混合检索，MIT 协议，多语言表现优异                          |
| all-MiniLM-L6-v2              | ~0.08B | 384  | 512      | 纯英文优化，仅 80M 参数，推理速度比 12 层快 50%，STS 英文表现优                 |

参数规模大一点的向量模型，性能更强：

| 模型名称                      | 开发方              | 参数量 | 维度 | 最大长度 | 权威基准表现 (MTEB)           | 核心特点与适用场景                                                                      |
| ----------------------------- | ------------------- | ------ | ---- | -------- | ----------------------------- | --------------------------------------------------------------------------------------- |
| Llama-Embed-Nemotron-8B       | NVIDIA              | 8B     | 4096 | 32K      | MMTEB 排名第 1 (截至 2025.10) | 当前的性能之王。基于 Llama-3.1-8B，采用创新注意力池化机制，多语言和跨语言任务表现极佳。 |
| Qwen3-Embedding-8B            | 阿里通义            | 8B     | 4096 | 32K      | MMTEB 排名第 3 (70.58 分)     | 综合性能极强，开源社区最流行、最成熟的顶级模型之一。                                    |
| C2LLM-7B                      | 蚂蚁集团 & 上海交大 | 7B     | -    | -        | MTEB-Code 榜单第 1 (80.75 分) | 代码检索专用，专为代码理解和检索设计。                                                  |
| gte-Qwen2-7B-instruct         | 阿里达摩院          | 7B     | 3584 | 8K       | 优秀 (62.51 分)               | 阿里上一个世代代表作，性能强劲且成熟稳定。                                              |
| Gemini Embedding 2            | Google DeepMind     | 未公开 | -    | -        | MMTEB 69.9 分 (纯文本)        | 谷歌官方多模态王牌，原生支持文本、图像、视频、音频统一向量化。                          |
| OpenAI text-embedding-3-large | OpenAI              | -      | 3072 | 8K       | MTEB 约 64.8 分               | 商业 API 首选，性能强大稳定，按量付费。                                                 |

开源模型可本地部署，也可使用模型平台提供的服务。LangChain 支持多种 Embedding 模型平台：

| 模型                    | 提供方       |
| ----------------------- | ------------ |
| `OpenAIEmbeddings`      | OpenAI       |
| `DashScopeEmbeddings`   | 阿里云百炼   |
| `HuggingFaceEmbeddings` | 本地开源模型 |
| `OllamaEmbeddings`      | 本地开源模型 |

更多参考官方文档：https://docs.langchain.com/oss/python/integrations/embeddings

**注意**：生产中本地模型通常采用 vLLM 部署，但 vLLM 只支持 Linux，本地暂时用 Ollama 代替。

#### 3.4.1 Ollama Embeddings

Ollama 只是模型服务，关键是所部署的模型是什么。例如采用阿里提供的 `qwen3-embedding:0.6b`，在小模型中效果较好，Huggingface 和 Ollama 都支持下载部署。

先安装依赖：

```Plain Text
uv add langchain-ollama
```

使用示例：

```Python
from langchain_ollama import OllamaEmbeddings

# 创建Embedding模型
ollama_embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  # 性价比高的模型
    dimensions=1024  # 可选：减少维度以节省存储
)

# 向量化单条文本
text = "我爱上班"
vector = ollama_embeddings.embed_query(text)

# 批量向量化
texts = ["我要躺平", "我爱工作", "拒绝加班"]
vectors = ollama_embeddings.embed_documents(texts)
print(f"\n批量向量化: {len(vectors)} 条, 维度: {len(vectors[0])}")

print('==============衡量相似度===============')
import numpy as np


def cosine_similarity(vec1, vec2):
    """余弦相似度函数"""
    dot = np.dot(vec1, vec2)
    return dot / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# 比较向量相似度
for i, v in enumerate(vectors):
    similarity = cosine_similarity(vector, v)
    print(f"{texts[i]}:", similarity)
```

输出结果：

```Python
Cosine Similarity: 0.40952704102474247
Cosine Similarity: 0.8738909040875059
Cosine Similarity: 0.42264466004701556
```

效果不错，“我爱工作”与“我要上班”的相似度值 0.8738909040875059 最高。

#### 3.4.2 阿里云 Embedding

阿里云百炼平台也提供了很多文本向量化模型，如 qwen 的 `text-embedding-v3`、`text-embedding-v4`。注册并配置阿里云 API_KEY 后即可使用。

LangChain 社区（langchain-community）提供对阿里云模型的支持，引入依赖：

```Python
uv add langchain-community dashscope
```

**注意**：langchain-community 不再被 LangChain 官方维护，不做推荐，这里只做演示。

示例代码：

```Python
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv

load_dotenv()

# 初始化DashScopeEmbeddings，只需要指定模型名，会自动取.env读取DASHSCOPE_API_KEY
embeddings = DashScopeEmbeddings(
    model="text-embedding-v4"
)

# 向量化单条文本
text = "我爱上班"
# 向量化后返回的是 list[float]
vector = embeddings.embed_query(text)

print(f"文本: {text}")
print(f"向量维度: {len(vector)}")
print(f"向量前5维: {vector[:5]}")

# 批量向量化
texts = ["我要躺平", "我爱工作", "拒绝加班"]
# 批量向量化，返回 list[list[float]]
vectors = embeddings.embed_documents(texts)

print(f"\n批量向量化: {len(vectors)} 条, 维度: {len(vectors[0])}")

print('==============衡量相似度===============')
import numpy as np


def cosine_similarity(vec1, vec2):
    """余弦相似度函数"""
    dot = np.dot(vec1, vec2)
    return dot / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# 比较向量相似度
for i, v in enumerate(vectors):
    similarity = cosine_similarity(vector, v)
    print(f"{texts[i]}:", similarity)
```

### 3.5 向量库（Vector Stores）

向量库用于存储和检索向量化后的文档。LangChain 支持多种向量库：

| 向量库                | 特点               | 适用场景   |
| --------------------- | ------------------ | ---------- |
| `InMemoryVectorStore` | 内存存储，零配置   | 测试学习   |
| `Chroma`              | 轻量级，支持持久化 | 中小规模   |
| `FAISS`               | 高性能，支持 GPU   | 大规模检索 |
| `Milvus`              | 高性能，支持 GPU   | 大规模检索 |

更多参考官方文档：https://docs.langchain.com/oss/python/integrations/vectorstores

LangChain 提供统一的 `VectorStore` 接口，可用统一方式调用任意向量库：

- `add_documents`：添加文档到向量库（不必自己做文本向量化，提供好向量模型即可）。
- `delete`：根据 id 删除某个文档。
- `similarity_search`：基于相似度检索与用户问题有关的文档。

也就是说，`VectorStore` 把向量数据库与 EmbeddingModel 合并在一起：存储文档时自动转向量写入；检索文档时自动把问题转向量再去搜索。

下面以 `InMemoryVectorStore` 为例讲解用法。

#### 3.5.1 准备文档

先准备好要存入向量库的文档：

```Python
from langchain_text_splitters import MarkdownHeaderTextSplitter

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

for i, doc in enumerate(docs, start=1):
    doc.id = f'doc_{i}'
```

#### 3.5.2 初始化 VectorStore

`InMemoryVectorStore` 是 LangChain 提供的用于测试的轻量级向量库，基于内存实现，使用非常简单。只需两步：初始化向量模型、初始化 `InMemoryVectorStore` 并传入向量模型。

示例：

```Python
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings

# 1.初始化向量模型
ollama_embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  # 性价比高的模型
    dimensions=1024  # 可选：减少维度以节省存储
)

# 2.初始化向量数据库
vector_store = InMemoryVectorStore(embedding=ollama_embeddings)
```

#### 3.5.3 添加/删除文档

- `add_documents`：接收 `list[Document]`，可批量添加文档。
- `delete`：接收 `list[str]`（id 集合），可按 id 批量删除文档。

示例代码：

```Python
# 保存文档到向量数据库
ids = vector_store.add_documents(docs)

print(ids)
```

删除文档：

```Python
# 删除旧文档
vector_store.delete(["doc_1", "doc_2"])
```

#### 3.5.4 检索文档

`VectorStore` 提供多个检索方法，例如：

- `search`：通用搜索方法，支持最多样化的参数。
- `similarity_search`：基于相似度的搜索。
- `similarity_search_with_relevance_scores`：基于相似度搜索，并返回相似度得分。

大多数情况使用 `similarity_search`，它与 `similarity_search_with_relevance_scores` 参数基本一致。

`similarity_search` 实现文档相似度检索，核心参数：

- `query`：查询条件（用户的问题）。

其它参数（并非所有向量库都支持）：

- `k`：要返回的文档最大数量（默认值 4）。
- `score_threshold`：相似度打分的最小阈值，低于该分值的文档会被丢弃。
- `filter`：按文档元数据（metadata）筛选。

**相似度检索**

`similarity_search` 只返回文档，没有得分，返回值类型是 `list[Document]`：

```Python
# 用户问题
query = "论语中教育的目的是什么"

# 相似度检索，返回值是list[Document]
results = vector_store.similarity_search(
    query=query,
    k = 5,
)

# 打印结果
for doc in results:
    print(doc.model_dump_json(indent=2))
```

结果：

```JSON
{
  "id": "doc_3",
  "metadata": {
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（三）孔子及《论语》主要思想",
    "h1": "第一章 教育概述"
  },
  "page_content": "### （三）孔子及《论语》主要思想  \n**教育作用**：庶、富、教；性相近，习相远。  \n**教育对象**：“有教无类”，教育民主思想。  \n**教育目的**：以完善人格为教育的首要目的，培养士和君子。  \n**教学内容**：文、行、忠、义。  \n**教学过程**：学、思、习、行。  \n**教学原则**：因材施教、启发诱导、学思结合、谦虚笃实。  \n**教师观**：其身正，不令而行；其身不正，虽令不从。",
  "type": "Document"
}
{
  "id": "doc_4",
  "metadata": {
    "h3": "（四）孟子主要思想",
    "h1": "第一章 教育概述",
    "h2": "第一节 中外教育家及其教育思想"
  },
  "page_content": "### （四）孟子主要思想  \n**人性论**：人性本善，人先天具有仁、义、礼、智四个“善端”。  \n**教育作用**：发扬善端，培养道德完人，得天下英才而教育之。  \n**教学原则**：循序渐进，专心有恒。",
  "type": "Document"
}
{
  "id": "doc_5",
  "metadata": {
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（五）荀子主要思想",
    "h1": "第一章 教育概述"
  },
  "page_content": "### （五）荀子主要思想  \n**人性论**：性恶论，化性起伪，善德是后天习得的，重视教育的作用。  \n**教学原则**：学以致用，锲而不舍。",
  "type": "Document"
}
```

**带相似度得分的检索**

若希望返回结果带上得分，使用 `similarity_search_with_score`。注意：

- `similarity_search` 返回值是 `list[Document]`。
- `similarity_search_with_score` 返回值是 `list[tuple[Document, float]]`。

示例代码：

```Python
# 相似度搜索并返回分数，结果是list[tuple[Document, float]]
results = vector_store.similarity_search_with_score(
    query,
    k = 5,
)

# 遍历结果
for doc, score in results:
    print(f"==========score: {score}=============")
    print(doc.model_dump_json(indent=2))
```

结果中不仅有文档，还有分数：

```JSON
==========score: 0.6077842937433189=============
{
  "id": "doc_3",
  "metadata": {
    "h1": "第一章 教育概述",
    "h3": "（三）孔子及《论语》主要思想",
    "h2": "第一节 中外教育家及其教育思想"
  },
  "page_content": "### （三）孔子及《论语》主要思想  \n**教育作用**：庶、富、教；性相近，习相远。  \n**教育对象**：“有教无类”，教育民主思想。  \n**教育目的**：以完善人格为教育的首要目的，培养士和君子。  \n**教学内容**：文、行、忠、义。  \n**教学过程**：学、思、习、行。  \n**教学原则**：因材施教、启发诱导、学思结合、谦虚笃实。  \n**教师观**：其身正，不令而行；其身不正，虽令不从。",
  "type": "Document"
}
==========score: 0.48631210300679806=============
{
  "id": "doc_4",
  "metadata": {
    "h3": "（四）孟子主要思想",
    "h1": "第一章 教育概述",
    "h2": "第一节 中外教育家及其教育思想"
  },
  "page_content": "### （四）孟子主要思想  \n**人性论**：人性本善，人先天具有仁、义、礼、智四个“善端”。  \n**教育作用**：发扬善端，培养道德完人，得天下英才而教育之。  \n**教学原则**：循序渐进，专心有恒。",
  "type": "Document"
}
==========score: 0.4439771109641514=============
{
  "id": "doc_5",
  "metadata": {
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（五）荀子主要思想",
    "h1": "第一章 教育概述"
  },
  "page_content": "### （五）荀子主要思想  \n**人性论**：性恶论，化性起伪，善德是后天习得的，重视教育的作用。  \n**教学原则**：学以致用，锲而不舍。",
  "type": "Document"
}
```

### 3.6 总结

**知识库构建核心组件：**

| 组件            | 作用             | 常用选择                                          |
| --------------- | ---------------- | ------------------------------------------------- |
| Document Loader | 加载原始文档     | MinerU, Docling                                   |
| Text Splitter   | 切分文档为 chunk | RecursiveCharacterTextSplitter                    |
| Embeddings      | 文本转向量       | DashScopeEmbeddings, BGE-M3, qwen3-embedding:0.6b |
| Vector Store    | 存储和检索向量   | InMemory(开发), Chroma(中小), Milvus(大规模)      |

关键参数建议：

- **chunk_size**：建议 200~1000，取决于文档类型和模型上下文长度。
- **chunk_overlap**：建议 chunk_size 的 10%~20%。
- **k（检索数量）**：建议 3~10，太少可能遗漏，太多可能引入噪声。

## 4. RAG 知识检索

前面学习了 RAG 的第一阶段——**构建知识库**。有了知识库，下一步是**知识检索**：找出与用户问题最相关的知识，发送给模型，生成增强答案。

### 4.1 RAG Agent 架构

RAG 检索的基本流程：每次调用模型前多了“知识检索”的步骤。

示例代码：

````Python
# 在线阶段
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv()

# 1.用户提问
query = "论语中教育的目的"

# 2.根据问题检索知识片段
documents = vector_store.similarity_search(query)

# 3.把知识片段与问题拼接，形成提示词
# 3.1.获取知识片段上下文
context = "\n".join([doc.page_content for doc in documents])
# 3.2.拼接提示词
prompt = f"""
你是一个教资考试专家，你需要根据提供的上下文回答用户的问题，不能自己编造答案。答案要简短，直接引用原文。
context: ```{context}```
query: ```{query}```
"""

# 4.调用模型，生成答案
model = init_chat_model(
    "deepseek-v4-flash",
    extra_body = {"thinking": {"type": "disabled"}}
)

response = model.invoke(prompt)
print(response.text)
````

实际开发中并不是每次回答都需要知识检索——用户打招呼、询问简单问题可由模型直接回答。因此 RAG 系统有三种常见架构：

| 架构            | 介绍                                       | 可控性    | 拓展性    | 延迟        | 场景                           |
| --------------- | ------------------------------------------ | --------- | --------- | ----------- | ------------------------------ |
| **2-Step RAG**  | 每次调用模型前都做知识检索，流程简单、可控 | ✅ High   | ❌ Low    | ⚡ Fast     | FAQs, 文档问答机器人           |
| **Agentic RAG** | 由 LLM 来思考何时进行知识检索              | ❌ Low    | ✅ High   | ⏳ Variable | 绑定了很多工具的研究助手       |
| **Hybrid**      | 结合两种方式的特点，并加入答案验证环节     | ⚖️ Medium | ⚖️ Medium | ⏳ Variable | 对回答质量要求非常高的特殊领域 |

下面重点学习前两种架构。

### 4.2 2-Step RAG（了解）

2-Step 架构非常简单，严格遵循 RAG 流程，把流程固化为两步：

1. **Retrieve**：检索知识库，返回知识片段。
2. **Generate**：增强生成，基于知识片段增强 Prompt 和用户问题，调用模型生成答案。

即每次发送请求给 LLM 之前，都修改提示词，拼接检索到的知识片段。

示例代码：

```Python
from langchain.chat_models import init_chat_model
from app.core.config import settings

# 1.初始化模型
model = init_chat_model(
    "deepseek-v4-flash",
    api_key=settings.llm.api_key,
    extra_body={'thinking': {'type': 'disabled'}}
)

# 2.定义RAG函数
def rag_chat(user_input: str):
    # 1.拿到用户问题
    print("================User Message================")
    print(user_input, "\n")

    # 2.检索知识片段, list[Document]
    docs = vector_store.similarity_search(user_input, k=2)
    context = "\n\n".join(doc.page_content for doc in docs)
    print('=============== Context ====================')
    print(context, "\n")

    # 3.拼接新提示词
    prompt = f'''
    你是一个教资考试专家，你根据文档回答用户问题，文档中没有的不要编造，直接说不知道。
    回答直接引用文档中原文，不要自己发挥！
    context: {context}
    query: {user_input}
    '''

    # 4.调用模型
    result = model.invoke(prompt)
    print("=================AI Message================")
    print(result.content)

# 测试
rag_chat("论语中教育的目的是什么？")
```

结果：

```Markdown
================User Message================
论语中教育的目的是什么？

=============== Context ====================
### （三）孔子及《论语》主要思想
**教育作用**：庶、富、教；性相近，习相远。
**教育对象**：“有教无类”，教育民主思想。
**教育目的**：以完善人格为教育的首要目的，培养士和君子。
**教学内容**：文、行、忠、义。
**教学过程**：学、思、习、行。
**教学原则**：因材施教、启发诱导、学思结合、谦虚笃实。
**教师观**：其身正，不令而行；其身不正，虽令不从。

### （四）孟子主要思想
**人性论**：人性本善，人先天具有仁、义、礼、智四个“善端”。
**教育作用**：发扬善端，培养道德完人，得天下英才而教育之。
**教学原则**：循序渐进，专心有恒。

=================AI Message================
根据文档内容，**教育目的**：以完善人格为教育的首要目的，培养士和君子。
```

再次调用，只打招呼：

```Python
rag_chat("你好？")
```

运行结果：

```JavaScript
================User Message================
你好？

=============== Context ====================
### （二）经济与教育的关系
经济发展对教育的影响：经济发展的规模和速度制约着教育发展的规模和速度；经济发展水平制约着教育事业发展的结构和布局；经济发展通过对人才和知识的需求制约着教育目标的设定；经济发展水平制约着学校的教育内容、方式方法手段和教学组织形式；经济发展制约着教育事业发展的基础。
教育在经济发展中的作用表现为：教育为经济的发展提供良好基础；教育再生产劳动力；教育是科学技术再生产的手段。

## 第二节 教育的定义
### （一）教育的定义
广义的教育是指一切有目的地增进人的知识和技能，发展人的智力和体力，影响人的思想品德的社会活动，具有目的性和社会性。广义教育包括社会教育、家庭教育、学校教育。广义的教育是人类社会有史以来就有的教育活动。
狭义的教育就是指学校教育。
教育的要素：教育者、受教育者、教育影响（主要是教育内容）。

=================AI Message================
你好！我是教资考试专家。根据您提供的文档，目前没有关于“你好？”的相关内容。请问您有什么关于教资考试的问题需要咨询？
```

可见，即便发送简单问候“你好”，2-Step RAG 仍会执行完整流程、检索大量文档回来，纯属浪费时间和资源。

### 4.3 Agentic RAG

Agent 自主决定**何时检索、检索什么、用不用其他工具**。实现方式是将检索器包装为 Tool，Agent 可自主判断合适地调用工具来获取文档，甚至多次检索、多轮迭代。

**适用**：研究助手、复杂多步问答——需要灵活组合多种能力的场景。

优缺点：

| ✅ 好处                                                                        | ⚠️ 缺点                                                                   |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------------------- |
| **只在需要时搜索**——LLM 可处理问候、跟进和简单查询，不会触发不必要的搜索。     | **两次 LLM 调用**——执行搜索时，一个调用生成查询，另一个调用生成最终响应。 |
| **上下文搜索查询**——通过将检索作为“查询”工具，LLM 可根据会话上下文自定义查询。 | **可能失控**——LLM 可能在实际需要时跳过搜索，或不必要时发出额外搜索。      |
| **允许多次搜索**——LLM 可执行多个搜索来寻找答案。                               |                                                                           |

示例：

```Python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from app.core.config import settings

# 1.初始化模型
model = init_chat_model(
    "deepseek-v4-flash",
    api_key=settings.llm.api_key,
    extra_body={'thinking': {'type': 'disabled'}}
)

# 2.定义工具
@tool
def retrieve_docs(query: str):
    """检索知识库，获取知识片段"""
    # 检索知识片段, list[Document]
    docs = vector_store.similarity_search(query, k=2)
    # 拼接返回，不需要我们组织提示词，tool结果会直接给模型
    return "\n\n".join(doc.page_content for doc in docs)

# 3.初始化Agent，绑定模型和工具
agent = create_agent(
    model=model,
    tools=[retrieve_docs],
    system_prompt='''
    你是一个教资考试专家，你**调用工具检索文档回答用户问**题，文档中没有的不要编造，直接说不知道。
    回答直接引用文档中原文，不要自己发挥！
    '''
)
# 4.调用Agent
query = "论语中教育的目的是什么？"
response = agent.invoke({'messages': [HumanMessage(content=query)]})

for message in response['messages']:
    message.pretty_print()
```

输出：

```Plain Text
================================ Human Message =================================

论语中教育的目的是什么
================================== Ai Message ==================================
Tool Calls:
  retrieve_docs (call_00_DR796WqUSbaUH30KiWky4118)
 Call ID: call_00_DR796WqUSbaUH30KiWky4118
  Args:
    query: 论语 教育目的
================================= Tool Message =================================
Name: retrieve_docs

### （三）孔子及《论语》主要思想
**教育作用**：庶、富、教；性相近，习相远。
**教育对象**：“有教无类”，教育民主思想。
**教育目的**：以完善人格为教育的首要目的，培养士和君子。
**教学内容**：文、行、忠、义。
**教学过程**：学、思、习、行。
**教学原则**：因材施教、启发诱导、学思结合、谦虚笃实。
**教师观**：其身正，不令而行；其身不正，虽令不从。

### （四）孟子主要思想
**人性论**：人性本善，人先天具有仁、义、礼、智四个“善端”。
**教育作用**：发扬善端，培养道德完人，得天下英才而教育之。
**教学原则**：循序渐进，专心有恒。

### （五）荀子主要思想
**人性论**：性恶论，化性起伪，善德是后天习得的，重视教育的作用。
**教学原则**：学以致用，锲而不舍。
================================== Ai Message ==================================

根据文档记载，**《论语》中教育的目的是**：**以完善人格为教育的首要目的，培养士和君子。**
```

测试仅问候：

```Python
# 检索
query = "你好"

response = agent.invoke({'messages': [HumanMessage(content = query)]})

for message in response['messages']:
    message.pretty_print()
```

输出：

```Python
你好！有什么可以帮助你的吗？
```

Agentic RAG 可以自主思考，只在必要的时候调用 RAG。
