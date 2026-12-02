---
title: "dns_project 项目问答（用户画像标签系统）"
date: 2026-11-16
description: "用模板方法 + 配置驱动把 17 个标签模型收进一条 pipeline，Spark 算、HBase 存"
categories:
  - "面试与算法"
  - "面试题"
tags:
  - "Python"
  - "面向对象"
  - "集合"
---

# dns_project 项目问答（用户画像标签系统）

> 主技术: Spark / HBase / Scala
> 标签: 面试题 / 项目 / 大数据
> 记录类型: 资料文档
> 项目: dns_project（用户画像标签系统，github.com/M-Cirno/dns_project）
> 日期: 2026-11-16
> 链: CMS-10
> 一句话: 用模板方法 + 配置驱动把 17 个标签模型收进一条 pipeline，Spark 算、HBase 存
> 拆分: 由《面试题-2026-11-16》项目追问准备扩写

## 0. 一分钟介绍稿（背下来）

> 这是一个**离线用户画像标签系统**，用 Spark + HBase 做用户打标签。
>
> 核心设计是**配置驱动**：17 个标签模型不写死数据源和规则，而是把"从哪读、怎么算、写到哪"这些配置存在 MySQL 的规则表里，每个模型对应一个 id。
>
> 执行时走一条固定的六步 pipeline——建 SparkSession、读规则、按规则选数据源读业务数据、调子类的 `handle` 算标签、按输出配置落库、关会话。子类只要实现 `handle` 一个方法，所以新增一个标签就是"写一个类 + 插一条规则"。
>
> 技术上有三块我自己比较有收获：一是用 Java SPI 给 Spark 写了个自定义的 HBase 数据源，能直接 `spark.read.format("hbase")` 读写；二是规则匹配用广播变量加 UDF，避免每行都去查 MySQL；三是 RFM 客户价值模型用 K-Means，K 值用肘部法则加轮廓系数验证。
>
> 不足也很明显：全量覆盖写、没有调度、没有增量，部分模型停在调试阶段只有打印没落库。这些是我后来复盘时最想补的。

这段话的作用：**30 秒把架构、亮点、不足全交代了**，面试官会顺着"配置驱动"或"HBase 数据源"往下问，而那两块你都准备好了。

## 1. 项目定位：一句话 + 数据流

**一句话**：把用户的行为数据（订单、日志）和多源业务数据，按可配置的规则算成标签，写回 HBase / Hive / MySQL，供上层做人群圈选和个性化。

数据流：

```
MySQL 规则表 tb_rule（id + 输入源 + 输出源 + 标签规则）
        │
        ├─ ① 按 id 查出这个模型的规则
        │
        ├─ ② 解析 inType → 从 HDFS / Hive / HBase / MySQL 读业务数据
        │
        ├─ ③ handle() 算标签
        │     ├─ 规则标签：广播 Map + UDF 精确匹配
        │     ├─ 统计标签：BETWEEN 范围匹配 / 窗口函数
        │     └─ ML 标签：K-Means 聚类 + 簇心关联等级
        │
        └─ ④ 解析 outType → 写回 HBase / Hive / MySQL
```

有个细节值得主动讲：项目名叫 dns_project，**最早是分析 DNS 日志的**——按 `client_ip` 分组统计上网次数取 Top10，再把 HDFS 上的 CSV 导入 Hive。后来才扩展成完整的用户画像标签体系。所以仓库里还留着 `dnsDailyRecord` 这个包。

## 2. 架构主线：三个设计点

这三块是"工程能力"的证据，比背 Spark API 有用得多。

### 2.1 模板方法：六步 pipeline

`AbstractModel` 把流程固定成六步，`execute(id)` 是唯一入口：

| 步骤                      | 做什么                                    | 谁实现                       |
| ------------------------- | ----------------------------------------- | ---------------------------- |
| ① `init()`                | 建 SparkSession，可选集成 Hive            | 父类                         |
| ② `get_RuleData(id)`      | 从 MySQL 读该模型的规则，`persist` 缓存   | 父类                         |
| ③ `getSourceData()`       | 解析 `inType`，路由到对应数据源读业务数据 | 父类                         |
| ④ `handle(bizDF, ruleDF)` | **算标签**                                | **子类唯一要实现的抽象方法** |
| ⑤ `saveDF()`              | 解析 `outType`，路由到对应目标写回        | 父类                         |
| ⑥ `close()`               | `finally` 里 `spark.stop`                 | 父类                         |

**为什么这么设计**：17 个模型如果各写一套，建会话、读规则、选数据源、落库这四段会重复 17 遍，而且改一处要改 17 个文件。抽出来之后，加一个标签只需要写 `handle` + 在规则表插一行。

**要能说出的话**：这是模板方法模式——父类定骨架、留钩子，子类只填变化点。好处是流程统一、不易漏步骤（比如 `finally` 里关会话这种容易忘的事，父类帮你做了）。

### 2.2 配置驱动：规则外置到 MySQL

规则表 `profile_tags.tb_rule` 有三类 text 字段，每行按 `key=value` 多行存储：

| 字段                 | 作用     | 示例                                                                             |
| -------------------- | -------- | -------------------------------------------------------------------------------- |
| `input_source_rule`  | 从哪读   | `inType=hbase` + `zkHosts=...` + `hbaseTable=...` + `selectFieldNames=id,gender` |
| `output_source_rule` | 写到哪   | `outType=hbase` + `hbaseTable=tbl_tag_users` + `family=detail` + `RowKey=userId` |
| `rule`               | 标签规则 | `1=小学` + `2=初中` + `3=高中`                                                   |

解析逻辑在 `ruleMapTools.GetRulesMap`，按 `\n` 切行、再按第一个 `=` 切键值。

**这里有个细节能体现你真读过代码**：

```scala
val result = line.trim.split("=")
val key = result(0)
val value = result.drop(1).mkString("=")   // 关键：value 里可能还有 =
```

因为 MySQL 的 JDBC URL 长这样 `jdbc:mysql://hadoop01:3306/?useUnicode=true&characterEncoding=UTF-8`，如果用 `split("=")(1)` 取值，URL 会被截断。用 `drop(1).mkString("=")` 把剩下的重新拼回去才对。

这个点很小，但面试官听到会知道你**不是背架构图，是真调过配置**。

### 2.3 策略 + 工厂：inType / outType 路由

- `readDataTools(RuleMap, spark)`：按 `inType` match 到 `readHdfs / readHive / readHbase / readMysql`
- `writeDataTools(resultDF, RuleMap)`：按 `outType` match 到 `writeHive / writeHbase / writeMysql`
- 每种数据源对应一个 Meta 对象（case class），companion object 里的 `getObject(RuleMap)` 负责把 `Map[String,String]` 解析成类型安全的参数

**为什么要 Meta 层**：如果把 `RuleMap("zkHosts")` 这种字符串取值散落在业务代码里，拼错 key 要运行期才炸。收进 case class 之后，字段名写错编译期就报错，而且 IDE 能提示。

**新增数据源的步骤**（说明扩展性）：Meta 层加一个 case class → tools 加一个方法 → 两个 match 各加一行。不改任何模型。

## 3. 技术深度点：挑一个讲透

面试时间有限，这三个点**不要全讲**。看面试官的反应挑一个：他问存储就讲 HBase 数据源，问计算就讲广播变量，问算法就讲 K-Means。

### 3.1 自定义 HBase DataSource（SPI 插件）

这是项目里最有含量的一块。Spark 原生不支持 HBase，常规做法是 `newAPIHadoopRDD` 手搓，但那样拿不到 DataFrame 的便利。我的做法是给 Spark 注册一个**外部数据源插件**，之后就能：

```scala
spark.read.format("hbase").option("zkHosts", "...").option("hbaseTable", "tbl").load()
df.write.format("hbase").option("rowKeyColumn", "userId").save()
```

三个关键类：

| 类              | 实现                                                                    | 作用                                                                  |
| --------------- | ----------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `DefaultSource` | `RelationProvider` + `CreatableRelationProvider` + `DataSourceRegister` | 入口，`shortName = "hbase"`                                           |
| `HbaseRelation` | `TableScan`                                                             | 读：`buildScan()` 返回 `RDD[Row]`                                     |
| 同上            | `InsertableRelation`                                                    | 写：`insert()` 把 DataFrame 转成 `RDD[(ImmutableBytesWritable, Put)]` |

**SPI 是怎么生效的**：在 `META-INF/services/org.apache.spark.sql.sources.DataSourceRegister` 里写一行 `dsy.spark.hbase.DefaultSource`。Spark 启动时用 `ServiceLoader` 扫所有 jar 的这个文件，把 `shortName` 注册进数据源表，所以 `format("hbase")` 能找到它。这就是 JDBC 驱动那套机制，只是 Spark 复用了一遍。

**读的实现要点**：

```scala
val scan = new Scan()
scan.addFamily(familyBytes)                    // 列族
fields.foreach(f => scan.addColumn(familyBytes, Bytes.toBytes(f)))  // 列裁剪
conf.set(TableInputFormat.SCAN, Base64.encodeBytes(ProtobufUtil.toScan(scan).toByteArray))
```

**为什么要 Base64 编码 Scan**：`TableInputFormat` 只认一个字符串配置项，而 Scan 对象是 protobuf 结构，只能序列化成字节再 Base64 塞进 conf。这是 HBase MapReduce 的标准做法。

**列裁剪**（`addColumn`）是实打实的优化——HBase 是列族存储，不指定列会把整个列族的所有列拉回来，标签表列多了 IO 差好几倍。

**写的实现要点**：

```scala
rowKey = Bytes.toBytes(row.getAs[String](rowKeyColumn))
put.addColumn(family, field, Bytes.toBytes(value))
rdd.saveAsNewAPIHadoopFile(path, classOf[ImmutableBytesWritable], classOf[Put],
                           classOf[TableOutputFormat[...]], conf)
```

**为什么写入前要把所有列 `cast(StringType)`**：HBase 只存字节数组，没有类型概念。schema 是 Spark 端定义的，所以干脆全转 String 统一处理。代价是读回来全是字符串，数值要自己转——这是简单性换类型信息的取舍。

**如果用 Phoenix 呢**（可能的追问）：Phoenix 在 HBase 上加了 SQL 层和二级索引，可以直接 `format("org.apache.phoenix.spark")`，省掉自己写 DataSource。但引入 Phoenix 要装协处理器、版本耦合紧，我这个场景只是按 rowkey 点查，自己写 60 行更轻。

### 3.2 广播变量 + UDF 做规则匹配

规则标签的核心是"把字段值翻译成标签名"，比如 `edu=5` → `本科`。最直觉的写法是 join 规则表，但我用的是广播变量 + UDF：

```scala
val ruleMap = GetRulesMap(mysqlDF, "rule")          // Map("1"->"小学", ...)
val bc = spark.sparkContext.broadcast(ruleMap)      // 广播到每个 executor
val udf = udf((field: String) => bc.value(field))   // 每行直接查本地 Map
df.select($"id".as("userId"), udf(col("edu")).as("edu"))
```

**为什么比 join 快**：

- join 要走 shuffle，把业务数据和规则数据按 key 重分布到同一批分区，网络和磁盘开销都大
- 广播变量是 driver 把 Map 发到每个 executor 的内存里（只发一次），之后每行是一次本地哈希查找，没有网络
- 规则表很小（几十行），完全放得下

**边界（一定要主动说）**：广播变量适合小表，Spark 的自动广播 join 阈值默认是 10MB。规则大了会撑爆 driver 和 executor 内存。如果标签规则有几十万条，就该改成 join 或者用 Bloom Filter 预筛。

**追问预演**：

> 问：UDF 有什么缺点？
> 答：① 是黑盒，Catalyst 没法优化，也没法做谓词下推；② 默认走 Java 序列化，每行都要序列化/反序列化，比原生函数慢。所以能不用就不用——像 `when/otherwise` 能表达的逻辑，我尽量用原生 Column（RFM 打分那段就是全用 `when`，没用 UDF）。

这个回答能同时展示"我知道 UDF 的代价"和"我在代码里确实做了区分"。

### 3.3 K-Means 怎么定 K，为什么先打分再聚类

**第一步：算 RFM 三个原始值**

```scala
.groupBy($"memberid").agg(
  max($"finishtime").as("max_finishtime"),   // R 的原料
  count($"ordersn").as("frequency"),          // F
  sum($"orderamount".cast(DecimalType(10,2))).as("monetary")  // M
)
```

R 用 `datediff(基准日, from_unixtime(最后消费时间))` 算"多久没来"。

**第二步：打分成 1-5 分（关键设计）**

| 维度 | 分段                                                    |
| ---- | ------------------------------------------------------- |
| R    | 1-3天=5分，4-6天=4分，7-9天=3分，10-15天=2分，≥16天=1分 |
| F    | 1-49=1分 … ≥200=5分                                     |
| M    | <1万=1分 … ≥20万=5分                                    |

**为什么不直接拿原始值聚类**：R 是天数（0-365）、F 是次数（1-500）、M 是金额（0-几百万），**量纲差了四个数量级**。欧氏距离里 M 会完全主导，聚类结果等于"只按消费金额分层"，R 和 F 白算了。先离散化到同一量纲，三个维度才等权。

这是这道题最该答出来的一句，很多人只会说"我用了 K-Means"。

**第三步：定 K**

- **肘部法则**：K 从 2 到 8 各训一次，算 WSSSE（簇内误差平方和）。WSSSE 一定随 K 增大而下降，要找"下降速度突然变缓"的拐点
- **轮廓系数**：`ClusteringEvaluator.evaluate()`，取值 -1 到 1，越大说明簇内越紧、簇间越开
- 业务约束：我要的是"高/中上/中/中下/超低"五档，所以最终 K=5

**第四步：簇关联标签**

K-Means 给的只是 0-4 的簇编号，没有语义。做法是：算每个簇心的 R+F+M 之和 → 按总分降序排名 → 排名 0 的对应规则表里的"高价值"、排名 4 的对应"超低价值"。

```scala
clusterCenters.zipWithIndex
  .map { case (v, i) => (i, v.toArray.sum) }   // 簇心三个分数求和
  .sortBy { case (_, score) => -score }        // 降序
  .zipWithIndex                                // 得到排名
```

**追问预演**：

> 问：K-Means 有什么缺点？
> 答：① 要预先指定 K；② 对初始中心敏感，容易局部最优（可以用 k-means++ 初始化，Spark 默认就是）；③ 只能发现球状簇，对长条形/密度不均的分布效果差；④ 对量纲和异常值敏感，所以要先标准化或打分。

> 问：WSSSE 是不是越小越好？
> 答：不是。K 等于样本数时 WSSSE 为 0，但那是过拟合。所以要配合肘部法则和轮廓系数看，最终还要业务可解释。

## 4. 我踩过的三个坑（最能加分）

面试官问"遇到过什么难题"，千万不要说"没什么难题"。也不要编"集群宕机"这种一听就假的故事。**这三个是真在代码里留下痕迹的，讲出来可信度极高。**

### 4.1 Spark JDBC 的 `where 1=0`

**现象**：想用 `dbtable` 传一个带 `WHERE id = 5` 的子查询直接捞规则，结果报 SQL 语法错误。

**原因**：Spark 读 JDBC 时会先探 schema，它把你的 `dbtable` 包成 `SELECT * FROM (<你的子查询>) WHERE 1=0`。子查询里带分号或者某些方言不兼容，这句就废了。

**解决**：改成读整表再 `DataFrame.where($"id" === id)` 过滤。代码里我留了注释说明为什么弃用 `configs.sql(id)` 这条路。

**如果面试官追问"读整表不是很浪费吗"**：是，规则表大了会浪费。更好的做法是 `dbtable` 传 `(SELECT * FROM tb_rule WHERE id = 5) t` 这种**带别名的子查询**（不能带分号），Spark 就只拉一行。我当时图快用了过滤，是个可以改进的点。

### 4.2 HBase 写入留下的临时目录

**现象**：每跑一次标签，HBase 表的父目录下就多一个 `output-<纳秒时间戳>` 的目录，越积越多。

**原因**：`saveAsNewAPIHadoopFile` 用 `TableOutputFormat` 写 HBase 时，会先往指定路径写临时文件（最终由 OutputFormat 提交到 HBase），路径我是用 `System.nanoTime()` 生成的保证唯一——结果就是每次都留一个空壳目录。

**解决方向**：写一个固定路径并复用、或者写完主动清理、或者改用 HBase 客户端 `BufferedMutator` 批量写（不经过 MapReduce 输出格式，也就没有临时目录）。

**这条能体现什么**：你会在跑完之后回头看"磁盘上多了什么"，而不是"能跑通就完事"。

### 4.3 shuffle 分区数与序列化

配置里两个值是有讲究的：

```properties
spark.sql.shuffle.partitions=4
spark.serializer=org.apache.spark.serializer.KryoSerializer
spark.kryo.classesToRegister=org.apache.hadoop.hbase.io.ImmutableBytesWritable,
                             org.apache.hadoop.hbase.client.Result,
                             org.apache.hadoop.hbase.client.Put
```

- **`shuffle.partitions=4`**：默认 200。本地模式跑几万行数据，200 个分区意味着 200 个 task 各处理几百行，调度开销比计算还大，而且写出 200 个小文件。调到 4 之后快很多。
- **Kryo + 显式注册**：Spark 默认用 Java 序列化，HBase 的 `Result` / `Put` 对象在 shuffle 里要反复序列化，体积大、速度慢。Kryo 体积小 3-10 倍，但**必须显式注册类**，否则它按类名全限定写进去，反而更大。

**这条能体现什么**：调优不是抄参数，是知道每个参数在什么场景下值得改。

## 5. 高频追问速查表

| 追问                              | 怎么答（要点）                                                                                                                                                                                                    |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 为什么用 HBase 存标签？           | 标签是**宽表 + 稀疏**（一个用户几百个标签，大部分为空），HBase 列族天然适合；按 rowkey 点查快、能水平扩展。MySQL 要纵表或频繁加列，海量下扩展难；ES 适合检索不适合当唯一数据源；Redis 适合在线 serving 但内存贵。 |
| RowKey 怎么设计的？               | 直接用 `userId`，因为查询模式就是"按用户点查"。**不足**：没加盐没哈希，userId 连续的话会热点集中到单个 RegionServer。改进是加盐前缀或反转 + 预分区。                                                              |
| 数据倾斜遇到过吗？                | 本地小数据没遇到。但我知道 `groupBy(memberId)` 在大客户订单极多时会倾斜，解法是加随机前缀两阶段聚合、提高并行度，或者 Spark 3 的 AQE 自动处理。                                                                   |
| 全量还是增量？                    | 全量覆盖。HBase 同 rowkey 覆盖写所以幂等，但每次都重算所有用户。改进：按天分区 + 只重算变化用户。                                                                                                                 |
| 怎么调度？                        | 没有调度系统，手动 `spark-submit` 或 `mvn exec:java`。生产要用 DolphinScheduler / Airflow，并且要编排依赖（先导数据再算标签）。                                                                                   |
| 数据量多大？跑多久？              | 老实说：教学规模的模拟数据，几万行订单、一千左右用户，本地模式几十秒。没在生产集群上跑过。                                                                                                                        |
| 为什么用 Spark 2.4 / Scala 2.11？ | 环境版本约束（那套集群是 Hadoop 2.7 + HBase 1.4 的组合）。Spark 3.x 有 AQE、更好的 ANSI 支持和 DataFrame API，我现在会选 3.x。                                                                                    |
| 这个项目你负责哪部分？            | 见下面 6.1 的诚实框架。                                                                                                                                                                                           |

## 6. 已知短板与诚实框架

### 6.1 如果被问"这是你独立做的吗/是课程项目吗"

**如实说**，然后立刻把话题接到技术细节上：

> 这个是我学大数据时跟着课程做的项目，整体骨架是课程给的，但我在上面做了扩展和排查——比如自定义 HBase 数据源那块我自己调通了 SPI 注册和 Scan 序列化，K-Means 的肘部法则和轮廓系数是我加的，写 HBase 留临时目录这个问题也是我自己发现的。

课程项目不是问题，**讲不出细节才是问题**。面试官问项目是为了找抓手往下问技术，不是查原创性。

### 6.2 代码里真实存在的五个短板（被问到就承认，别辩解）

| 短板                      | 事实                                                                                                                                                                | 怎么说                                                                                                                               |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| **部分模型没落库**        | `EduModel`、`RfmModel`、`ConsumeCycleModel`、`importLogsTbl`、`export_data` 的 `handle` 最后返回 `null`，pipeline 里 `saveDF` 有 `if (resultDF != null)` 判断会跳过 | "有几个模型我调试时改成了 `show` 打印、最后忘了改回 `resultDF`，所以只有打印没写回。pipeline 本身是通的，其余 12 个模型都正常落库。" |
| **EduModel 去重维度写错** | `partitionBy("edu")` 应该是 `partitionBy("userId")`，现在每个学历只保留 1 个用户                                                                                    | "这是个 bug。我本意是按用户去重，写成了按标签值分区，结果每个学历只剩一个用户。改成 userId 就对了。"                                 |
| **RFM 没产出标签**        | 打标签那段（`convertIndexMap` + UDF）被注释掉了，模型只输出聚类分析                                                                                                 | "RFM 我停在分析阶段——肘部法则、轮廓系数、簇心都打出来了，但最后关联标签那步注释掉了没接上。"                                         |
| **R 的基准日硬编码**      | `lit("2026-04-22")` 写死在代码里                                                                                                                                    | "应该传参数或者用 `current_date()`，写死是为了复现课程里的结果。"                                                                    |
| **规则匹配不健壮**        | UDF 里 `map(field)` 未命中会抛 `NoSuchElementException`；`get_RuleData` 用 `.head` 取第一行，id 不存在也抛异常                                                      | "缺 `getOrElse` 兜底和空结果判断，脏数据会直接让任务失败。"                                                                          |

**主动说 2-3 条就够，不要一次全交代**。挑和当前话题相关的说，态度是"我知道问题在哪、也知道怎么改"，而不是"我做得不好"。

### 6.3 一个必须马上处理的安全问题

`src/main/resources/config.properties` 里**明文写着 MySQL 密码**（`mysql.jdbc.password=lihan520`），而这个仓库是公开的。

不管面试有没有问到，建议今天就做两件事：

1. 如果这个密码在别的地方还在用，**立刻改掉**
2. 把配置里的密码换成占位符，改从环境变量读（`sys.env.get("MYSQL_PASSWORD")`），历史提交里的密码即使删了也还在 git 历史里

面试官如果逛你的 GitHub，看到一个明文密码的仓库，印象分是往下走的；反过来，如果你主动说"我发现仓库里配置有明文密码，已经改成读环境变量了"，这是加分项。

## 7. 和 AI 应用岗怎么连接（重要）

如果面的是 Python / AI 应用开发，面试官问这个 Spark 项目，潜台词往往是"这和我们岗位有什么关系"。**不要等他问，主动接**：

> 这两个项目其实是同一条数据链路的两端。dns_project 是**离线特征层**——把用户行为算成画像标签；我做的 AI 伴侣应用是**在线服务层**——FastAPI 接请求、调大模型、把会话落库。合起来就是"离线算特征 → 在线用特征"。
>
> 具体能接三个地方：
>
> 1. **个性化 Prompt**：把用户画像标签拼进 system prompt，让模型知道这个用户是谁、偏好什么，比纯靠对话历史推更稳
> 2. **RAG 的元数据过滤**：检索前先按画像筛范围（比如只在这个用户所在行业的知识库里检索），比纯向量召回准
> 3. **推荐/排序的特征输入**：标签本身就是特征，直接喂给排序模型

再补一句工程思维的迁移：

> 大数据这套"采集 → 清洗 → 特征 → 服务"的分层，和 RAG 的"文档 → 切分 → embedding → 检索"其实是同一种思路：都是把原始数据加工成可复用的中间产物，再让上层按需取用。所以我觉得这块经验不是只能用在离线数仓。

## 8. 明早速览

1. **定位**：离线用户画像标签系统，Spark 算、HBase 存，配置驱动
2. **架构**：模板方法六步 pipeline（init → 读规则 → 读数据 → handle → 落库 → close），子类只实现 `handle`
3. **配置**：规则存 MySQL 三字段（输入源/输出源/标签规则），解析时 `drop(1).mkString("=")` 保住 URL 里的等号
4. **路由**：`inType`/`outType` match 到四个读、三个写，Meta 层用 case class 做类型安全
5. **亮点**：Java SPI 注册自定义 HBase DataSource（`shortName="hbase"`），Scan 用 Base64+protobuf 传给 TableInputFormat，写路径 rowKey 由参数指定
6. **规则匹配**：广播变量 + UDF 替代 join，避免 shuffle；边界是 10MB，规则大了会 OOM
7. **算法**：RFM 先打分再聚类（解决量纲），K 用肘部法则 + 轮廓系数，簇心按总分排名关联等级标签
8. **踩坑**：Spark JDBC 会包 `WHERE 1=0` 探 schema；写 HBase 留临时目录；`shuffle.partitions` 默认 200 要按数据量调
9. **短板**：5 个模型返回 null 没落库、EduModel 去重维度写错、全量无增量无调度
10. **与 AI 岗**：离线特征层 ↔ 在线服务层；画像进 prompt、做 RAG 元数据过滤

---

**一句提醒**：这个项目最容易被问倒的地方不是技术，是"数据量多大""上线了吗""有没有调度"。这三个问题**如实答教学规模**就行，然后把话头引到"如果上生产我会怎么改"——那才是你能展开的地方。
