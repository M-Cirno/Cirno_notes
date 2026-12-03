---
title: "Day09.保险顾问RAG"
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

# Day09.保险顾问RAG

## 1. 本节要点

- 智能保险顾问要回答条款相关问题，必须依赖专业的保险条款知识库，本节能构建基于 RAG 的检索问答系统。
- 保险条款知识库遵循 RAG 标准流程：离线阶段完成「解析 → 切分 → 向量化 → 入库」，在线阶段完成「问题向量化 → 检索片段 → 生成答案」。
- 针对保险条款的特殊结构，采用「父子块」切分策略：父块（完整条款章节）存入 PostgreSQL，子块（小块）存入 Milvus 向量库，二者通过 `parent_id` 关联。
- 子块需带 `product_id` 字段做过滤查询，避免不同产品条款互相误召回。
- 知识库构建封装为 `RAGPipeline`（解析 PDF → 大模型优化 Markdown → 切分父子块 → 入库），随项目启动初始化一次。
- 检索封装为 `ParentChunkRetriever` 与 `query_product_clause` 工具，由 Agent 自主判断是否需要检索条款；进阶部分实现引用溯源，提升回答可信度。

## 2. RAG 流程与思路分析

智能保险顾问要回答用户与保险条款有关的问题，必须有专业的保险条款作为支持，这就需要用到 RAG 技术。本节学习如何构建复杂的保险条款知识库，实现基于 RAG 的检索问答。

### 2.1 RAG 总体流程

RAG 实现的整体流程如下：

构建知识库（离线阶段），主要分成四步：

- 解析保险条款 PDF 文档，转为 Markdown
- 切分文档，得到条款片段
- 将条款片段向量化
- 存入向量库

检索回答（在线阶段），分为三步：

- 用户问题向量化
- 根据问题向量检索知识片段
- 根据片段生成答案

由于保险条款本身的特殊性，知识库的构建和检索会复杂很多。

### 2.2 文档加载

保险条款都是复杂的 PDF 格式，在资料目录【`资料\08.保险条款\data\raw\kb`】中能看到这些条款：

![image.png](图片/Day09/image%207.png)

内容格式多以复杂表格形式出现：

![image.png](图片/Day09/image%204.png)

针对这些内容，必须使用像 **MinerU** 这样的高级 PDF 处理工具，把 PDF 处理为纯文本格式的 Markdown，再做进一步切分。

### 2.3 切分策略

保险条款结构复杂，切分策略也很特殊。

#### 2.3.1 文档结构切分

保险条款的标题本身就是条款的条例，属于专业词汇，具备重要意义，而标题下的内容通常就是条款内容。

![image.png](图片/Day09/image%2018.png)

因此，按 **标题结构** 来切分，每一块就是一个条款，语义完整性能够得到保证。

#### 2.3.2 父子块切分

在 [Day07. RAG](https://my.feishu.cn/wiki/LqLOw3bFailHRSkvcvxcnEHvnCg) 这一章讲过的文档切分矛盾性：

> 切块到底该切多大呢？这可不能随意，因为要考虑两点：
>
> - **检索精准度**：能精准找到与问题最相关的 chunk
> - **语义完整度**：检索到的 chunk 必须能覆盖回答用户问题的所有信息
>
> 而这两点是矛盾的，RAG 是根据 **整个 chunk 的语义生成一个向量**：
>
> - chunk 越大，噪音越多，语义越不精准，**检索精度就低**；但同时 **语义完整度就越高**
> - chunk 越小，噪音越少，**语义越精准，检索精度就高**；但同时 **语义完整度就越低**

需要注意的是，部分条款内容会很长：

![image.png](图片/Day09/image%2029.png)

如果把整个小节作为一个 chunk，语义完整度够高，但噪音太大，会导致 **检索精度** 下降。

![image.png](图片/Day09/image%2019.png)

针对这种情况，需要进一步利用 **递归切分** 策略来处理，把大块切成小块，但这些块之间还要 **共享同一个标题**，确保子块不丢失自己所属的条款信息。像这样：

![image.png](图片/Day09/image%2016.png)

此时，原本的完整条款大块称为 **父块**；切分得来的小块称为 **子块**。为了确保检索精度，避免块过大，真正存入向量库的是 **子块**。

不过，只检索到部分片段会导致条款语义不完整，最终答案可能产生巨大偏差。

> 是否把父块也存入向量库？

**方案 1（不采用）**：向量库设计一个父块字段，子块向量化存储稠密字段，检索稠密字段后输出父块字段。

**但是**：这样会导致向量库出现大量重复数据，影响检索精度，也增加了向量库的存储压力。

解决思路：

- 父块不存入向量库，而是存入普通数据库，比如 PostgreSQL
- 向量库中只保存子块数据，用于相似度检索，确保检索精度，同时记录 **子块的 `parent_id`**
- 从向量库检索出子块后，根据子块的 **`parent_id`** 去数据库查询其父块
- 把查询到的父块作为检索到的文档片段，交给 LLM 生成最终答案

总结：为保证保险条款检索的 **精准度** 和 **完整性**，把条款按节切作为父块存入数据库，再把父块切成更小的子块存入向量库。检索时去向量库检索出子块，再根据子块去数据库查询出父块：

- **子块**：小片段，存入向量库，保证检索精度
- **父块**：大片段，存入数据库，保证知识完整度

## 3. 数据结构

根据前面的分析，需要把父块、子块分别入库，必须先弄清楚父块与子块的数据结构。

父块和子块的作用：

- **父块**：存数据库，保存完整的条款内容，用来返回给模型作为生成回答的上下文
- **子块**：存向量库，用于向量检索，找出与问题相关的片段、父块 id

### 3.1 子块结构

子块用于向量检索，字段较简单：

- `id`：子块的唯一标识
- `parent_id`：子块所属的父块 id
- `content`：子块内容，用来生成稀疏和稠密向量

不过需要注意，保险商城包含的保险产品很多，每个产品都有条款：

![image.png](图片/Day09/image%2017.png)

而同类型产品，其保险条款会有很多相似内容。比如重疾险都有等待期条款、免责条款等。全都存在一个向量库中，很可能存在用户询问 A 产品却检索出 B 产品条款的情况。

例如：

用户问："达尔文 12 号重大疾病保险的等待期是多久？"

向量库里存了 3 款重疾险的条款，它们都有 "等待期" 这一节：

![image.png](图片/Day09/image%2013.png)

这三段文字语义非常接近，向量检索按相似度打分后，**很可能把三款产品的等待期条款全都召回**。但达尔文宝贝是 90 天、达尔文 12 号是 180 天 —— 数字不一样，LLM 拿到三份互相矛盾的条款，根本不知道该用哪个回答，答案就错了。

因此，必须保证用户询问产品 A，检索范围就必须是产品 A 的条款，这要靠过滤查询（filter）实现。所以必须给子块添加一个字段：`product_id`，当用户询问某个产品时，以产品的 `product_id` 作为过滤条件，避免检索到其他条款。

最终子块的结构为：

- `id`：子块的唯一标识
- `parent_id`：子块所属的父块 id
- `content`：子块内容，用来生成稀疏和稠密向量
- `product_id`：条款片段所属的产品 id

使用 LangChain 的 `Document` 保存子块信息：

```Python
# 子块 chunk 转 Document
Document(
    id=str(chunk.id),
    page_content=chunk.content,
    metadata={
        "parent_id": str(chunk.parent_id),
        "product_id": chunk.product_id,
    },
)
```

```JSON
{
    "pk": "id",
    "text": "page_content",
    "parent_id": "",
    "product_id": "",
    "dense": [],
    "sparse": []
}
```

稠密和稀疏向量由 LangChain 自动生成，无需干预。

### 3.2 父块结构

父块保存在数据库，需要有完整的内容，作用有两个：

- 一方面把文档片段内容给 LLM，让它生成答案
- 另一方面保留文档片段所属的保险条款信息，用于展示 RAG 的检索来源，让结果更可信

![image.png](图片/Day09/image%208.png)

- `id`：父块的唯一标识
- `content`：父块内容，是完整的条款章节信息
- `product_id`：条款片段所属的产品 id
- `clause_name`：条款名称
- `section_path`：章节路径

对应的数据库表已经创建好：

```SQL
CREATE TABLE "parent_chunks" (
        "id" UUID NOT NULL,
        "product_id" BIGINT NOT NULL,
        "section_path" TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
        "content" TEXT NOT NULL,
        "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
        "clause_name" VARCHAR(300) NOT NULL,
        PRIMARY KEY ("id")
)
```

将父块模型创建出来。所有 RAG 代码统一放到 `app.rag` 包，新建这个包，再新建 `models.py` 文件：

![image.png](图片/Day09/image%2020.png)

内容如下：

```Python
from uuid import UUID

from sqlalchemy import ARRAY, BigInteger, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.common.models import Base, CreateAtMixin


class ParentChunk(Base, CreateAtMixin):
    """父知识块"""

    __tablename__ = "parent_chunks"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
    )
    product_id: Mapped[int] = mapped_column(BigInteger)
    clause_name: Mapped[str] = mapped_column(String(300))
    section_path: Mapped[list[str]] = mapped_column(
        ARRAY(Text),
        default=list,
    )
    content: Mapped[str] = mapped_column(Text)
```

## 4. 构建知识库（离线阶段）

知识库构建的流程是固定的，就像一条 **流水线（Pipeline）**，如图：

由于使用了 `langchain-milvus` 提供的 VectorStore，上述过程可以被简化。先在 Notebook 中模拟这一过程，观察效果以及是否需要优化。

在 `notebooks/day09` 目录新建 `01.rag_pipeline.ipynb` 文件：

![image.png](图片/Day09/image%2028.png)

### 4.1 条款查询

要解析保险条款，必须先拿到保险条款文件，需要查询 products，拿到每个保险产品以及对应的条款。

在 Notebook 的第一个 Cell 中编写查询逻辑：

```Python
# 一、查询产品及条款
from app.infra.database import AsyncSessionFactory
from app.modules.product.service import ProductService

async with AsyncSessionFactory() as session:
    service = ProductService(session)
    # 查询20条
    products= await service.list_products()

# 取一个测试
product = products[0]
print(product)
```

结果：

```JSON
{
  "id": 1,
  "name": "达尔文宝贝计划12号",
  "clause_name": "信美相互星辰守护B款少儿重疾险条款.pdf",
  "category": "critical_illness",
  "insurer": "信美人寿相互保险社",
  "image_url": "https://files.huizecdn.com/file3/M00/91/12/rBYA3Gi1gZ2AXaFJxRhbPg411.png",
  "description": "117种重疾+28种中症+45种轻症，少儿重疾保障灵活。",
  "min_premium": "285.30",
  "max_premium": "2501.83",
  "target_group": "0-17周岁",
  "highlights": [
    "117种重疾",
    "少儿保障",
    "可选投保人豁免"
  ],
  "status": "active"
}
```

其中的 `clause_name` 属性就是保险条款的名称。

在资料目录【`资料\08.保险条款`】中有一个 `data` 目录，其中就是所有的保险条款文件：

![image.png](图片/Day09/image%203.png)

将其复制到你的项目根目录中：

![image.png](图片/Day09/image%2031.png)

后续代码就从这个目录加载保险条款文件，需要在 `clause_name` 前面拼接上路径，得到【`./data/raw/kb/{clause_name}`】这样的路径。

### 4.2 文档加载与解析

保险条款结构复杂，解析起来并不是简单用 MinerU 处理就行了。

#### 4.2.1 文档解析

PDF 文档解析依然使用前面学习过的 `mineru`，先在 Notebook 中试试看：

```Python
# 二、文档解析
from mineru import MinerU
from app.core.config import settings

# 创建客户端，Precision 模式，需要Token
client = MinerU(settings.rag.mineru_token)
# 解析文件
result = client.extract(f"../../data/raw/kb/{product.clause_name}")
```

解析结果如下：

![image.png](图片/Day09/image%202.png)

**原始 PDF**

![image.png](图片/Day09/image%2015.png)

**解析的 Markdown**

虽然解析成功了，但由于保险条款的结构是一个超大表格，跨越了数十页文档，而且所有标题隐藏在表格中第二列，导致解析过程中丢失了标题结构。这样将来做文档结构切分肯定会出问题。

为了解决这个问题，必须对 MinerU 生成的文档做进一步优化。

#### 4.2.2 文档优化

每个公司的保险条款都不一样，格式差异较大，解析出来的文档差异非常大，处理起来很困难。常见的解决方案有：

| 方案           | 处理方式                                                 | 优点                                             | 问题                                                   |
| -------------- | -------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------ |
| **人工修正**   | 逐份检查并手动调整标题、编号和表格                       | 结果最可控，适合少量文档                         | 耗时较长；条款增加或更新后需要重新处理                 |
| **规则清洗**   | 使用正则表达式或程序规则识别标题编号、删除噪声并修正格式 | 执行速度快、成本低，处理结果稳定                 | 只能处理预先考虑到的格式；规则容易随着特殊情况不断增加 |
| **模板化处理** | 针对不同保险公司或条款模板分别编写转换逻辑               | 同一模板下效果稳定，也便于精确控制               | 每出现一种新模板都要重新开发和维护，通用性较差         |
| **模型优化**   | 让大模型理解文档语义，重新整理标题层级、编号和段落结构   | 能够适应不同版式，对复杂和不规则结构的兼容性更好 | 会增加调用时间和成本，还要防止模型改写原始条款内容     |

综合比较后，选择使用大模型优化文档。保险条款的来源和版式并不统一，很多问题无法只根据固定字符判断，还需要结合上下文理解某一行究竟是标题、正文还是表格内容。相比持续增加清洗规则，让模型根据语义整理文档结构，代码更少，对不同条款的适应能力也更强。

需要注意的是，这里的目标不是让模型重新编写保险条款，而是只修正 Markdown 的标题层级、编号和段落结构。因此，提示词中必须明确要求模型保留原始条款内容。

在 Notebook 中写一个测试：

```Python
# 三、文档优化
from langchain.chat_models import init_chat_model

MARKDOWN_OPTIMIZATION_PROMPT = """
下面这份Markdown文档是从保险条款PDF解析得来，由于PDF中的各个小节是以表格形式存在，所以解析时出现错乱。你分析内容，帮我转为格式正确的Markdown，特别是标题编号要正确。
- 标题等级要从1级标题开始，逐层增加，目录和文档名不计入标题等级。
- 输出结果中不要包含正文开始之前的部分。
- 输出结果只包含Markdown正文，不要解释或代码围栏。
- 不要修改保险条款。
""".strip()

llm = init_chat_model(
    "deepseek-v4-flash",
    api_key=settings.llm.api_key,
    extra_body={'thinking': {'type': 'disabled'}},
    max_tokens=10000
)

response = llm.invoke([
    {"role": "system", "content": MARKDOWN_OPTIMIZATION_PROMPT},
    {"role": "user", "content": result.markdown},
])
markdown = response.content
```

试过后可以发现文档结构比之前好了很多：

![image.png](图片/Day09/image%209.png)

### 4.3 文档切分

有了格式正确的 Markdown 文档，接下来就是切分文档。按照之前的分析，需要：

- 优先采用 Markdown 结构感知切分，得到 **父块（parent_chunk）**
- 接下来使用递归切分处理父块，得到子块，每个父块至少要有 1 个子块（因为向量库只需要子块）
  - 如果发现 **父块太大（超过 chunk_size）**，会被递归切分，得到 **子块（child_chunk）**
  - 如果发现父块大小合适，则直接冗余一份父块，作为 **子块（child_chunk）**

![image.png](图片/Day09/image.png)

在 Notebook 中，基于上一节得到的 markdown 来测试：

```Python
# 四、文档切分
from uuid import uuid4
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from app.rag.models import ParentChunk

# 1.准备TextSpliter
# 1.1.markdown切分器，切父块
markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("#", "h1"),
                ("##", "h2"),
                ("###", "h3"),
                ("####", "h4"),
            ],
            strip_headers=True,
        )
# 1.2.递归切分器，切子块
child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "；", ";", "，", ","],
            keep_separator="end",
        )

# 2.先用markdown切分，得到父块小节信息
sections = markdown_splitter.split_text(markdown)
# 3.处理父子块
parent_chunks: list[ParentChunk] = []
child_chunks: list[Document] = []

# 3.1.遍历父块小节
for section in sections:
    # 3.1.生成章节路径，section.metadata就是每一级标题的字典，values刚好得到标题列表
    section_path = list(section.metadata.values())
    # 3.2.组织 parent_chunk
    parent = ParentChunk(
        id=uuid4(),
        product_id=product.id,
        content=section.page_content,
        section_path=section_path,
        clause_name=product.clause_name
    )
    parent_chunks.append(parent)

    # 3.3.重新组织section的metadata，会作为所有子块的metadata
    section.metadata = {
        "product_id": product.id,
        "parent_id": str(parent.id)
    }
    # 3.4.切分section，生成child的Document列表，并且沿用section的metadata
    children = child_splitter.split_documents([section])
    # 3.5.把父的section_path拼接到子content中，使信息完整
    section_path_header = "\n".join(section_path) + "\n"
    for c in children:
        c.page_content = section_path_header + c.page_content
    child_chunks.extend(children)
```

### 4.4 子块入向量库

直接使用 `langchain-milvus` 创建 `VectorStore`，然后用 `VectorStore` 自动创建 `Collection`，自动导入数据。

先用 Notebook 测试：

```Python
# 五、存入向量库
from langchain_ollama import OllamaEmbeddings
from langchain_milvus import Milvus, BM25BuiltInFunction
from app.core.config import settings

# 1.初始化向量模型
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  # 性价比高的模型
    dimensions=1024  # 可选：减少维度以节省存储
)

# 2、初始化 VectorStore，会自动创建Collection
vector_store = Milvus(
    embedding_function=embeddings,
    collection_name="insurance_collection",
    builtin_function=BM25BuiltInFunction(analyzer_params={"type": "chinese"}),
    vector_field=["dense", "sparse"],
    connection_args={"uri": settings.rag.milvus_url},
    auto_id=True,
)

# 3.删除旧文档
vector_store.delete(expr=f"product_id=={product.id}")
# 4.添加新文档
vector_store.add_documents(child_chunks)
```

运行代码后，访问 http://192.168.150.101:3000，应该能看到新创建的 Collection：

![image.png](图片/Day09/image%2027.png)

并且已经有数据了：

![image.png](图片/Day09/image%2022.png)

在控制台也可以做搜索，比如用稀疏检索（全文检索）：

![image.png](图片/Day09/image%2023.png)

### 4.5 父块入数据库

子块已经存入 Milvus，用来进行向量检索，而且每个子块的 `metadata` 中都记录了 `parent_id`。后续检索到子块后，就可以根据 `parent_id` 查询对应的父块，将上下文更完整的条款内容交给大模型。前提是先存储父块到数据库。

父块保存了更完整的条款内容，不需要参与向量检索，因此将它存入 PostgreSQL。与之前业务类型一样，同样封装一个数据库操作的 repository。

在 `app.rag` 包下新建 `repository.py`，专门负责父块的数据库操作：

![image.png](图片/Day09/image%2026.png)

在 `app.rag.repository.py` 中定义 `ParentChunkRepository`：

```Python
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.rag.models import ParentChunk


class ParentChunkRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def delete_by_product_id(self, product_id: int) -> None:
        await self.session.execute(
            delete(ParentChunk).where(
                ParentChunk.product_id == product_id
            )
        )

    def add_all(self, parent_chunks: list[ParentChunk]) -> None:
        self.session.add_all(parent_chunks)

    async def list_by_ids(self, ids: list[str]) -> list[ParentChunk]:
        result = await self.session.scalars(
        select(ParentChunk).where(ParentChunk.id.in_(ids))
    )
        return result.all()
```

**代码说明**：

- 构建知识库时，同一个产品可能会被重复处理。如果直接新增父块，数据库中就会出现重复数据。
- 因此，保存之前先根据 `product_id` 删除旧父块，再批量新增本次切分得到的父块。

在 Notebook 中测试一下：

```Python
# 六、父块入数据库
from app.infra.database import AsyncSessionFactory
from app.rag.repository import ParentChunkRepository

async with AsyncSessionFactory() as session:
    async with session.begin():
        repository = ParentChunkRepository(session)
        # 先删除旧数据
        await repository.delete_by_product_id(product.id)
        # 再添加新数据
        repository.add_all(parent_chunks)
```

删除和新增操作使用同一个 Session，最后统一提交事务。这样既能清理旧数据，也能保证当前产品的父块被完整替换。

运行代码后，查询 `parent_chunks` 表，可以看到父块已经保存到数据库中：

![image.png](图片/Day09/image%2014.png)

至此，子块和父块已经分别保存完成：子块存入 Milvus，负责检索；父块存入 PostgreSQL，负责补充完整上下文。二者通过 `parent_id` 建立关联。

### 4.6 Pipeline 封装

知识库构建的流程是固定的，就像一条 **流水线（Pipeline）**。刚才已经测试了流水线的每一个环节，接下来将这些环节组装，形成一个 Pipeline。

#### 4.6.1 定义 Pipeline

在 `app.rag` 包新建 `pipeline.py` 文件：

![image.png](图片/Day09/image%201.png)

内容如下：

```Python
from pathlib import Path
from uuid import uuid4

from langchain.chat_models import init_chat_model
from langchain_core.documents import Document
from langchain_milvus import Milvus
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from mineru import MinerU

from app.core.config import APP_ROOT, settings
from app.infra.database import AsyncSessionFactory
from app.modules.product.models import Product
from app.rag.models import ParentChunk
from app.rag.repository import ParentChunkRepository
from app.core.logging import get_logger
logger = get_logger(__name__)


MARKDOWN_OPTIMIZATION_PROMPT = """
下面这份 Markdown 文档是从保险条款 PDF 解析得来，由于 PDF 中的各个小节是以表格形式存在，所以解析时出现错乱。你分析内容，帮我转为格式正确的 Markdown，特别是标题编号要正确。
- 标题等级要从 1 级标题开始，逐层增加，目录和文档名不计入标题等级。
- 输出结果中不要包含正文开始之前的部分。
- 输出结果只包含 Markdown 正文，不要解释或代码围栏。
- 不要修改保险条款。
""".strip()


class RAGPipeline:
     #vector_store 随项目启动而启动，由外部传递
    def __init__(self, vector_store: Milvus) -> None:
        self._vector_store = vector_store

        # 1.初始化文档解析工具
        self._mineru = MinerU(settings.rag.mineru_token)

        self._model = init_chat_model(
            settings.llm.chat_model,
            api_key=settings.llm.api_key,
            extra_body={"thinking": {"type": "disabled"}},
            max_tokens=10000,
        )

        # 2.初始化文档切分工具
        self._markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("#", "h1"),
                ("##", "h2"),
                ("###", "h3"),
                ("####", "h4"),
            ],
            strip_headers=True,
        )
        self._child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "；", ";", "，", ","],
            keep_separator="end",
        )
        logger.info("RAG Pipeline 初始化完成✅️")

    async def ingest(self, product: Product) -> None:
        # 1.解析并优化保险条款
        markdown = self._parse_and_optimize(product.clause_name)

        # 2.切分父块和子块
        parent_chunks, child_chunks = self._chunk(markdown, product)

        # 3.子块存入Milvus
        self._save_child_chunks(product.id, child_chunks)

        # 4.父块存入PostgreSQL
        await self._save_parent_chunks(product.id, parent_chunks)

    def _parse_and_optimize(self, clause_name: str) -> str:
        # 1.使用MinerU解析PDF
        file_path = Path(APP_ROOT / "data" / "raw" / "kb" / clause_name)
        result = self._mineru.extract(str(file_path))

        # 2.使用大模型优化Markdown
        response = self._model.invoke(
            [
                {"role": "system", "content": MARKDOWN_OPTIMIZATION_PROMPT},
                {"role": "user", "content": result.markdown},
            ]
        )
        return response.content

    def _chunk(
        self,
        markdown: str,
        product: Product,
    ) -> tuple[list[ParentChunk], list[Document]]:
        # 1.按照Markdown标题切分父块
        sections = self._markdown_splitter.split_text(markdown)
        parent_chunks: list[ParentChunk] = []
        child_chunks: list[Document] = []

        # 2.遍历父块，继续切分子块
        for section in sections:
            section_path = list(section.metadata.values())
            parent = ParentChunk(
                id=uuid4(),
                product_id=product.id,
                clause_name=product.clause_name,
                section_path=section_path,
                content=section.page_content,
            )
            parent_chunks.append(parent)

            # 子块通过parent_id关联父块
            section.metadata = {
                "product_id": product.id,
                "parent_id": str(parent.id),
            }
            children = self._child_splitter.split_documents([section])

            # 把章节路径拼接到子块正文中，补充语义上下文
            section_header = "\n".join(section_path) + "\n"
            for child in children:
                child.page_content = section_header + child.page_content
            child_chunks.extend(children)

        return parent_chunks, child_chunks

    def _save_child_chunks(
        self,
        product_id: int,
        child_chunks: list[Document],
    ) -> None:
        # Collection存在时，先删除该产品的旧子块
        if self._vector_store.client.has_collection(
            self._vector_store.collection_name
        ):
            self._vector_store.delete(expr=f"product_id == {product_id}")
        # 再新增子块
        self._vector_store.add_documents(child_chunks)

    async def _save_parent_chunks(
        self,
        product_id: int,
        parent_chunks: list[ParentChunk],
    ) -> None:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                repository = ParentChunkRepository(session)
                # 删除旧父块
                await repository.delete_by_product_id(product_id)
                # 添加新父块
                repository.add_all(parent_chunks)

    def close(self):
        """关闭mineru连接"""
        self._mineru.close()
```

Pipeline 直接组织文档解析和切分逻辑，但不再负责创建 `VectorStore`，而是通过构造函数接收外部传入的 `Milvus` 实例。这样 Pipeline 只关注知识库构建流程，`VectorStore` 的初始化和生命周期由调用方管理。

#### 4.6.2 定义初始化脚本

Pipeline 写好之后，其作用有两个：

- **初始化脚本**：项目上线前，把所有保险条款经过 Pipeline 处理，初始化知识库（一次性任务）
- **增量更新**：以后新增保险产品、更新保险产品时，再次调用 Pipeline，更新知识库（不定期任务）

目前阶段先定义 **初始化脚本**，完成知识库的构建。初始化脚本要做的事情包括：

- 初始化 EmbeddingModel
- 初始化 VectorStore
- 初始化 Pipeline
- 查询保险条款信息
- 调用 Pipeline，生成 RAG 知识库

让 AI 帮写这个脚本，在 Claude 控制台这样描述：

```Plain Text
我已经在app.rag包写好了rag的pipeline了，你在scripts下写一个脚本ingest_rag.py，参考notebooks/day09/01.rag_pipeline.ipynb，初始化EmbeddingModel、Milvus VectorStore，然后初始化Pipeline，接着调用app.modules.product包下的service.py中的list_products方法，查询所有products，然后调用Pipeline，实现rag知识库构建。
```

最终得到的脚本在项目 `scripts` 文件夹（注意，不是包）：

![image.png](图片/Day09/image%2021.png)

内容如下：

```Python
import asyncio
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from langchain_milvus import BM25BuiltInFunction, Milvus
from langchain_ollama import OllamaEmbeddings

from app.core.config import settings
from app.core.logging import get_logger
from app.infra.database import close_database, AsyncSessionFactory
from app.modules.product.models import Product
from app.modules.product.repository import ProductRepository
from app.rag.pipeline import RAGPipeline


logger = get_logger(__name__)

#调用 asimilarity_search时,Milvus 会分别对 dense 和 sparse 两路检索，
#并且基于默认的 RRFRanker， 融合，最终返回融合后的候选列表。
def create_vector_store() -> Milvus:
    embeddings = OllamaEmbeddings(
        model="qwen3-embedding:0.6b",
        dimensions=1024,
    )
    return Milvus(
        embedding_function=embeddings,
        collection_name="insurance_collection",
        enable_dynamic_field=False,
        builtin_function=BM25BuiltInFunction(
            analyzer_params={"type": "chinese"}
        ),
        vector_field=["dense", "sparse"],
        connection_args={"uri": settings.rag.milvus_url},
        auto_id=True,
    )


async def find_all_products() -> list[Product]:
    async with AsyncSessionFactory() as session:
        repository = ProductRepository(session)
        return await repository.query_by_category()


async def main() -> None:
    vector_store = create_vector_store()
    pipeline = RAGPipeline(vector_store)

    try:
        products = await find_all_products()
        logger.info("开始构建RAG知识库", product_count=len(products))

        for index, product in enumerate(products, start=1):
            logger.info(
                "开始处理保险产品",
                progress=f"{index}/{len(products)}",
                product_id=product.id,
                product_name=product.name,
            )
            await pipeline.ingest(product)

        logger.info("RAG知识库构建完成", product_count=len(products))
    finally:
        pipeline.close()
        vector_store.client.close()
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())
```

脚本包含 `main`，可以直接运行，执行效果如图：

```YAML
01:30:53 [info] 开始构建RAG知识库   product_count=12
 01:30:53 [info] 开始处理保险产品    product_id=1 product_name=达尔文宝贝计划12号 progress=1/12
 01:31:57 [info] 开始处理保险产品    product_id=2 product_name=达尔文12号重大疾病保险 progress=2/12
 01:33:27 [info] 开始处理保险产品    product_id=3 product_name=复星联合医联有盟重疾险 progress=3/12
 01:35:29 [info] 开始处理保险产品    product_id=4 product_name=复星联合星相守2号长期医疗险（个人版） progress=4/12
 01:37:00 [info] 开始处理保险产品    product_id=5 product_name=复星联合星相守2号长期医疗险（转保版） progress=5/12
 01:38:01 [info] 开始处理保险产品    product_id=6 product_name=众安尊享e生百万医疗险2026版 progress=6/12
 01:39:34 [info] 开始处理保险产品    product_id=7 product_name=中英人寿福满佳C款（悦享版） progress=7/12
 01:40:41 [info] 开始处理保险产品    product_id=8 product_name=太保福有余2025 progress=8/12
 01:41:52 [info] 开始处理保险产品    product_id=9 product_name=新华人寿E增福优享版 progress=9/12
 01:42:38 [info] 开始处理保险产品    product_id=10 product_name=太平洋小蜜蜂6号综合意外险 progress=10/12
 01:43:17 [info] 开始处理保险产品    product_id=11 product_name=太平洋小蜜蜂6号玫瑰版综合意外险 progress=11/12
 01:43:43 [info] 开始处理保险产品    product_id=12 product_name=人保小学童2号Pro学平险 progress=12/12
 01:44:40 [info] RAG知识库构建完成   product_count=12
 01:44:40 [info] 数据库连接池已关闭~
```

## 5. 检索增强回答（在线阶段）

知识库构建完成，接下来就是知识检索。

### 5.1 思路分析

知识检索（RAG）的模式有两种：

- 2-Step 模式：不管问什么都去检索知识库
- Agentic 模式：把 RAG 检索封装为工具，交给模型去判断是否需要检索、如何检索

这里选择第二种模式（Agentic 模式），把 RAG 检索封装为工具，简单而且智能。

在 RAG 检索流程中，Milvus 已经帮我们实现了混合检索、重排的部分，需要完成：

- 调用 VectorStore 的混合检索，获得子块
- 调用 repository 查询数据库，根据子块查询父块

### 5.2 根据 id 查询父块

先在 repository 定义一个查询父块的方法。子块的 `parent_id` 就是父块的 `id`，所以根据子块的 `parent_id` 查询父块，就是根据 `id` 批量查询父块，逻辑很简单。

直接修改 `app.rag.repository.py` 文件，添加一个根据 id 批量查询 `ParentChunk` 的方法：

```Python
from collections.abc import Sequence

from sqlalchemy import select


async def list_by_ids(self, ids: list[str]) -> list[ParentChunk]:
    result = await self.session.scalars(
        select(ParentChunk).where(ParentChunk.id.in_(ids))
    )
    return result.all()
```

在 Notebook 中测试一下：

```Python
from app.infra.database import AsyncSessionFactory
from app.rag.repository import ParentChunkRepository

async with AsyncSessionFactory() as session:
    async with session.begin():
        repository = ParentChunkRepository(session)
        chunks = await repository.list_by_ids(["deb1e7d6-7ed0-4a7d-a549-bfd50fffc5ad"])

for c in chunks:
    print(c)
```

### 5.3 定义 Retriever

在 `app.rag` 包新建 `retriever.py` 文件：

![image.png](图片/Day09/image%205.png)

内容如下：

```python
from langchain_milvus import Milvus
from pymilvus import Function, FunctionType

from app.infra.database import AsyncSessionFactory
from app.rag.models import ParentChunk
from app.rag.repository import ParentChunkRepository
from app.core.logging import get_logger
logger = get_logger(__name__)


def create_reranker(query: str) -> Function:
    """milvus的reranker function，这里采用ali的重排模型"""
    return Function(
        name="dashscope_semantic_ranker",
        input_field_names=["text"],
        function_type=FunctionType.RERANK,
        params={
            "reranker": "model",
            "provider": "ali",
            "model_name": "gte-rerank-v2",
            "queries": [query],
            "max_client_batch_size": 5,
        },
    )


class ParentChunkRetriever:

    def __init__(self, vector_store: Milvus):
        self.vector_store = vector_store
        logger.info("RAG Retriever 初始化完成✅️")

    async def retrieve(self, query: str, k: int, product_id: int) -> list[ParentChunk]:
        # 1.在指定产品内混合检索并重排，得到子块
        child_chunks = await self.vector_store.asimilarity_search(
            query=query,
            k=k,
            fetch_k=10,
            expr=f"product_id == {product_id}",
            reranker=create_reranker(query),
        )

        # 2.提取parent_id，并按照召回顺序去重
        parent_ids = list(
            dict.fromkeys(  # 用dict.fromkeys对parent_id滤重
                child.metadata["parent_id"] for child in child_chunks
            )
        )
        if not parent_ids:
            return []

        # 3.根据parent_id批量查询父块
        async with AsyncSessionFactory() as session:
            repository = ParentChunkRepository(session)
            parent_chunks = await repository.list_by_ids(parent_ids)

        # 4.按照子块召回顺序组装父文档

        # 4.1.先组装dict[parent_id, parent_chunk]
        parent_chunk_map = {
            str(parent.id): parent
            for parent in parent_chunks
        }
        # 4.2.按照召回的parent_ids顺序遍历，再到dict中拿到parent
        return [
            parent_chunk_map[parent_id]  # 推导式的结果
            for parent_id in parent_ids  # 推导式数据来源
        ]
```

**说明**：

- 检索时必须通过 `expr` 在 Milvus 中限定 `product_id`，让 Top K 结果只来自当前产品。
- 随后从子块中提取 `parent_id` 并去重，再到 PostgreSQL 中批量查询父块。
- 数据库查询结果不保证顺序，因此最后需要按照 `parent_ids` 重新排列，保留向量检索与重排后的相关性顺序。

回到 Notebook，创建 Retriever 并测试检索：

```python
# 八、检索
from app.rag.retriever import ParentChunkRetriever

retriever = ParentChunkRetriever(vector_store)

parent_chunks = await retriever.retrieve(
    query="保险合同的等待期是多久？",
    k=5,
    product_id=product.id,
)

for parent_chunk in parent_chunks:
    print("="*80)
    print("product_id =", parent_chunk.product_id)
    print("clause_name =", parent_chunk.clause_name)
    print("section_path =", parent_chunk.section_path)
    print("content =", parent_chunk.content)
```

### 5.4 生命周期管理

RAG 组件开发完成，核心要对外提供的就是 Pipeline 和 Retriever：

- Pipeline 在每次新增或更新产品条款时都需要调用
- Retriever 则在 Agent 回答用户问题时可能要调用

这两个工具依赖很多连接资源，比如 MinerU、VectorStore，不能在每次请求到来时重复创建，而是应该随项目启动创建一次，并在项目关闭时销毁，由 FastAPI 管理其生命周期。

由于 Pipeline 和 Retriever 有共享资源（embedding、VectorStore），而且两者都属于 RAG 模块，所以把初始化代码（包含 embedding、VectorStore）放到 `app.rag.__init__.py` 中创建模块级 Pipeline 和 Retriever，其他模块按需导入使用；将来在 FastAPI 生命周期结束时关闭用到的资源即可。

![image.png](图片/Day09/image%206.png)

#### 5.4.1 \_\_init\_\_\.py

修改 `app.rag.__init__.py` 文件，在其中封装初始化的函数：

```python
from langchain_milvus import BM25BuiltInFunction, Milvus
from langchain_ollama import OllamaEmbeddings

from app.core.config import settings
from app.rag.pipeline import RAGPipeline
from app.rag.retriever import ParentChunkRetriever


# 1.初始化向量模型
from dotenv import load_dotenv
load_dotenv()
from langchain_community.embeddings import DashScopeEmbeddings

_embeddings = DashScopeEmbeddings(
    model="text-embedding-v4"
)

# 2.初始化VectorStore
_vector_store = Milvus(
    embedding_function=_embeddings,
    collection_name="insurance_collection",
    builtin_function=BM25BuiltInFunction(
        analyzer_params={"type": "chinese"}
    ),
    vector_field=["dense", "sparse"],
    connection_args={"uri": settings.rag.milvus_url},
    auto_id=True,
)

# 3.创建模块级Pipeline和Retriever
pipeline = RAGPipeline(_vector_store)
retriever = ParentChunkRetriever(_vector_store)


def close_rag() -> None:
    """关闭RAG组件"""
    pipeline.close()
    _vector_store.client.close()

__all__ = ['pipeline', 'retriever', 'close_rag']
```

**为什么把初始化代码放在 `__init__.py` 里？**

`__init__.py` 是 Python 包的入口文件。当 `app.rag` 这个包第一次被 import 时，这个文件里的顶层代码就会自动执行一次。利用这个特性，把 RAG 相关的重量级资源统一在这里初始化：

- `_embeddings`：加载 Embedding 模型
- `_vector_store`：建立 Milvus 连接
- `pipeline` 和 `retriever`：基于上面两个资源创建实例

这样做有两个关键好处：

- **全局只有一份**：Python 会缓存已经加载过的模块，不管后面有多少个文件 `from app.rag import retriever`，拿到的都是同一个实例。
- **资源不重复创建**：建立 Milvus 连接、加载模型都是有开销的，如果每个请求都 new 一遍，性能会很差。放在模块级别，整个应用生命周期里只初始化一次。

`__all__` 定义了模块的公开接口（public API）。当使用 `from app.rag import *` 进行通配导入时，只有列表中声明的名称会被导出，未声明的名称不会进入模块命名空间。

这样设计的原因在于：`_embeddings` 和 `_vector_store` 以单下划线开头，属于模块内部实现细节。外部业务代码只需通过 `pipeline`（入库）、`retriever`（检索）和 `close_rag()`（资源释放）这三个入口调用 RAG 能力，不应直接访问底层连接对象。

`__all__` 与下划线前缀共同明确了模块的对外边界：

- **对外公开（`__all__` 声明）**：`pipeline`（入库流程）、`retriever`（检索器）、`close_rag()`（资源释放）
- **内部私有（下划线前缀）**：`_embeddings`（向量模型实例）、`_vector_store`（向量库连接）

需要说明的是，`__all__` 仅对 `import *` 生效；显式导入（如 `from app.rag import _vector_store`）在语法层面仍然可行。二者结合是 Python 社区的封装约定：`__all__` 声明公开接口，下划线标识内部实现，引导使用者通过标准入口访问模块功能。

#### 5.4.2 生命周期钩子

修改 `app.main.py` 文件的 `lifespan` 函数，管理 rag 组件的生命周期：

```python
# 生命周期管理（预留）
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.rag import close_rag # 导入模块就会初始化
    try:
        # 1.检查业务数据库连接
        await check_database()
        # 2.初始化Checkpointer
        checkpointer = await init_checkpointer()
        # 3.初始化保险顾问Agent
        app.state.agent = init_insurance_agent(checkpointer)
        yield
    finally:
        logger.info("应用关闭中... ")
        # 4.关闭RAG资源
        close_rag()
        # 5.关闭Checkpointer连接池
        await close_checkpointer()
        # 6.关闭SQLAlchemy连接池
        await close_database()
```

### 5.5 RAG Tool

有了 Retriever，下一步就是把它封装成工具，交给保险顾问 Agent 使用。把 Retriever 封装成 Tool，让模型可以根据用户问题自主决定是否检索。

在 `app.agents.tools.py` 文件中添加一个工具：

```python
from app.core.logging import get_logger

logger = get_logger(__name__)


@tool
async def query_product_clause(
    query: str,
    k: int,
    product_id: int,
) -> str:
    """查询指定保险产品的条款内容。

    Args:
        query: 需要从保险条款中查询的问题。
        product_id: 保险产品ID。
    """
    from app.rag import retriever

    # 打印工具调用参数，重点观察 query 是否是模型重写后的专业语句
    logger.info(
        "工具调用 query_product_clause",
        query=query,
        k=k,
        product_id=product_id,
    )

    chunks = await retriever.retrieve(query, k, product_id)


    if not chunks:
        return "没有查询到相关保险条款。"

    return "\n\n".join(
        f"章节：{' > '.join(chunk.section_path)}\n"
        f"内容：{chunk.content}"
        for chunk in chunks
    )
```

### 5.6 实现 RAG Agent 并测试

RAG Tool 准备完成，接下来把它注册到保险顾问 Agent 中。Agent 拿到 Tool 后，遇到保障责任、等待期、免责条款等问题，就可以先查询条款再组织答案。

#### 5.6.1 注册 RAG Tool

修改 `app.agents.insurance_advisor.py` 文件：

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.agents.schemas import InsuranceAgentContext
from app.agents.tools import (
    query_candidate_products,
    query_product_clause
)
from app.core.config import settings
from app.core.logging import get_logger


logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
- 你需要使用专业、准确、容易理解的语言回答用户的保险问题。
- 当信息不足时，应先向用户追问，形成用户画像。
- 给用户推荐保险方案时，必须先查询候选产品，根据用户画像，推荐合适的保险组合，再调用工具保存方案。
- 回答保险产品的条款问题时，必须先调用query_product_clause查询对应产品的保险条款，再根据检索结果回答。
- 你的回答必须是基于检索到的保险条款，不要编造保险条款中没有的信息。如果没有相关条款，如实告知用户。
- 回答要简短、精确，不要长篇大论。
"""


def init_insurance_agent(checkpointer: AsyncPostgresSaver):
    """初始化保险顾问Agent"""
    # 1.初始化模型
    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="deepseek",
        api_key=settings.llm.api_key,
        extra_body={"thinking": {"type": "disabled"}},
    )

    # 2.创建Agent
    agent = create_agent(
        model=model,
        tools=[
            query_candidate_products,
            query_product_clause,
        ],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    logger.info("保险顾问Agent初始化成功~✅️")
    return agent
```

**注意**：系统提示词需要明确哪些问题必须查询保险条款，避免模型凭自身知识直接回答。

#### 5.6.2 测试 RAG Agent

重新启动服务后，访问 http://127.0.0.1:5173，与客服对话时针对某个保险产品的条款提问，例如：

![image.png](图片/Day09/image%2025.png)

从日志中应该能看到 Agent 调用 `query_product_clause`，并根据召回的条款内容生成回答。

## 6. RAG 的引用溯源（了解）

现在 Agent 已经可以根据保险条款回答问题，但仅生成答案、没有具体的条款原文，可信度不够。

回答保险条款问题时，如果能带上详细的条款来源信息，会让客服的回答更有说服力。如图：

![image.png](图片/Day09/image%2010.png)

### 6.1 思路分析

要实现这个功能，需要前后端配合：

- 后端：
  - 知识检索时，给每一个召回的文档片段设置一个唯一编号
  - LLM 回答时，需要给文档事实添加引用编号
  - Agent 除了返回 AI 的回复，还应该把每个引用编号以及对应的文档片段一起返回
- 前端：
  - 接收到 Agent 消息、引用编号以及引用文档
  - 给引用编号设置高亮和点击事件，点击时展示文档

### 6.2 给召回文档编号

回到 `app.agents.tools.py`，改造 `query_product_clause`。给每个父块生成 `source_id`，形成一个字典格式：

```Python
{
    "ref-001": {
        "section_path": "",
        "content": ""
    },
    "ref-002": {
        "section_path": "",
        "content": ""
    }
}
```

代码：

```python
@tool
async def query_product_clause(
    query: str,
    k: int,
    product_id: int,
) -> str:
    """查询指定保险产品的条款内容。

    Args:
        query: 需要从保险条款中查询的问题。
        k: 返回的文档数量。
        product_id: 保险产品ID。
    """
    from app.rag import retriever

    chunks = await retriever.retrieve(query, k, product_id)
    if not chunks:
        return "没有查询到相关保险条款。"

    # 把model转换字典数据
    sources = {
        # 给文档编号，最终格式 {"ref-001": {"content": ""}}
        f"ref-{i:03d}": {
            "product_id": chunk.product_id,
            "clause_name": chunk.clause_name,
            "section_path": chunk.section_path,
            "content": chunk.content,
        }
        for i, chunk in enumerate(chunks, start=1)
    }
    # 以JSON格式返回
    return json.dumps(sources, ensure_ascii=False)
```

### 6.3 答案引用编号

Tool 已经给召回片段添加了编号，但 Agent 生成的回答也必须引用编号才行，这需要靠提示词来约束。

修改 `app.agents.insurance_advisor.py` 中的系统提示词，要求模型在使用条款事实时标注对应编号：

```python
SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
- 你需要使用专业、准确、容易理解的语言回答用户的保险问题。
- 当信息不足时，应先向用户追问，形成用户画像。
- 给用户推荐保险方案时，必须先查询候选产品，根据用户画像，推荐合适的保险组合，再调用工具保存方案。
- 回答保险产品的条款问题时，必须先调用query_product_clause查询对应产品的保险条款，再根据检索结果回答。
- 你的回答必须是基于检索到的保险条款，不要编造保险条款中没有的信息。如果没有相关条款，如实告知用户。
- 回答中的每个事实陈述必须紧跟[source_id]的引用标记。例如：这款产品的等待期为180天。[ref-001]
- 回答要简短、精确，不要长篇大论。
"""
```

例如模型使用了 `ref-001` 中的等待期规定，就应该在相关答案后标注 `[ref-001]`。将来前端可以根据这个编号找到对应来源。

重启测试，可以看到前端确实能看到这些引用标记：

![image.png](图片/Day09/image%2012.png)

### 6.4 引用片段传递

现在，AI 生成的回答中已经包含了引用信息，像这样：

```JSON
关于**达尔文12号（复星联合优选K重大疾病保险）** 的等待期，条款明确如下：

**⏳ 等待期为180天**[ref-001]

详细说明：
- **180天内**，因非意外原因确诊重疾 → 退还已交保费，合同终止[ref-001]
- **180天内**，因非意外原因确诊中症/轻症 → 不再承担该项中/轻症责任，但**合同继续有效**[ref-001]
- **因意外导致**的保险事故 → **无等待期**[ref-001]

简单理解就是：投保后前180天，非意外导致的疾病不赔，但意外导致的直接赔，没有等待期限制。这个等待期在重疾险中属于**正常水平**，大部分重疾险都是90~180天。

您还想了解其他产品的细节吗？比如保障责任、免责条款等？😊
```

但最终需要把这些引用 `[ref-001]` 在前端转成可点击的超链接，点击后还要弹窗展示完整信息。然而现在前端根本不知道 `[ref-001]` 代表什么。

这就需要把工具生成的引用片段作为 SSE 事件发给前端，结构像这样：

```JSON
{
    "ref-001": {"content": "xxx", "section_path": ["2.2.xx", "2.2.1.xx"]},
    "ref-002": {"content": "xxx", "section_path": ["2.2.xx", "2.2.1.xx"]},
}
```

前端才能根据 `source_id` 找到引用的完整信息，渲染出来。

要知道 Tool 返回的信息是给 LLM 的，而 LLM 已经生成自然语言回复结果给前端了，不会把引用原文发过去。而且这些信息也不适合放到历史消息中，会影响记忆。

LangChain 的 Agent 支持自定义 stream 事件，把数据写到事件流中，这样在处理 `event_stream` 时就能拿到信息，返回给前端。

具体可参考文档：https://docs.langchain.com/oss/python/langchain/streaming#custom-updates

#### 6.4.1 发送 custom 事件

在 Tool 中，通过调用 `get_stream_writer()` 获取一个 writer，然后就可以写数据到 event_stream，生成一个 custom 事件。

修改 `app.agents.tools.py` 文件，修改 `query_product_clause` 工具：

```Python
from langgraph.config import get_stream_writer

@tool
async def query_product_clause(
    query: str,
    k: int,
    product_id: int,
) -> str:
    """查询指定保险产品的条款内容。

    Args:
        query: 需要从保险条款中查询的问题。
        product_id: 保险产品ID。
    """
    from app.rag import retriever

    chunks = await retriever.retrieve(query, k, product_id)
    if not chunks:
        return "没有查询到相关保险条款。"

    # 把model转换字典数据
    sources = {
        # 给文档编号，最终格式 {"ref-001": {"content": ""}}
        f"ref-{i:03d}": {
            "product_id": chunk.product_id,
            "clause_name": chunk.clause_name,
            "section_path": chunk.section_path,
            "content": chunk.content,
        }
        for i, chunk in enumerate(chunks, start=1)
    }

    # 把sources写到自定义事件中
    writer = get_stream_writer()
    writer({"type": "additional_info", "data": sources})

    # 以JSON格式返回
    return json.dumps(sources, ensure_ascii=False)
```

#### 6.4.2 捕获 custom 事件

接下来就是在调用 agent 时捕获 custom 事件流，然后遍历 v3 事件流，按事件类型分别处理：

- messages 事件继续返回回答文本
- custom 事件则转换为 `additional_info` 事件返回前端

需要注意的是，在异步的 `astream_events` 事件处理不能分开写两个 `async for`，必须在一个事件循环中处理。所以需要用 `aiostream` 库合并异步事件流：

```Python
uv add aiostream
```

分别定义 message 和 custom 处理函数，再用 `aiostream` 合并为一个 stream：

```Python
# 2.3.只读取消息中的文本增量
async def stream_messages():
    async for message in stream.messages:
        ...

# 2.4.判断是否有custom事件
async def stream_custom():
    async for event in stream.extensions['custom']:
        ...

# 2.5.合并Message处理和custom事件处理
merged = astream.merge(stream_messages(), stream_custom())
async with merged.stream() as streamer:
    async for event in streamer:
        ...
```

完整代码如下，修改 `app.modules.chat.service.py`：

```python
from collections.abc import AsyncIterator
from aiostream import stream as astream
from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.stream import CustomTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.schemas import InsuranceAgentContext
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
        context = InsuranceAgentContext(user_id=user_id)

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            context=context,
            version="v3",
            transformers=[CustomTransformer],
        )

        # 2.3.只读取消息中的文本增量
        async def stream_messages():
            async for message in stream.messages:
                async for text in message.text:
                    yield ServerSentEvent(data=text, event="message")

        # 2.4.判断是否有custom事件
        async def stream_custom():
            async for event in stream.extensions['custom']:
                if event.get('type') == 'additional_info':
                    yield ServerSentEvent(data=event.get('data'), event="additional_info")

        # 2.5.合并Message处理和custom事件处理
        merged = astream.merge(stream_messages(), stream_custom())
        async with merged.stream() as streamer:
            async for event in streamer:
                yield event

        # 2.6.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")
```

这样，前端既能收到模型的流式回答，也能收到引用编号与条款来源的映射，从而把答案中的引用编号渲染成可点击的引用标记。

### 6.5 测试引用溯源

重新发起一次条款问答，SSE 中应该收到对应的 `additional_info` 事件：

![image.png](图片/Day09/image%2024.png)

而且，前端也能正确渲染引用条款了：

![image.png](图片/Day09/image%2030.png)

点击任意引用索引，会弹出详细条款：

![image.png](图片/Day09/image%2011.png)

此时如果刷新页面，通过会话历史接口重新加载消息，引用信息会消失。原因是 custom 事件只负责实时传输，并没有进入 Agent 的会话状态。

等后面学习 LangGraph 后，再通过对自定义 State 把引用信息与 AI 消息关联起来，解决历史引用恢复问题。
