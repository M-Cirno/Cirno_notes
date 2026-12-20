---
title: "MyBatis-Plus 核心能力"
date: 2026-12-16
description: "只增强不改变：Wrapper 条件构造器、单表与复杂 SQL 的三种落点、逻辑删除/乐观锁/自动填充/代码生成器四类内置能力的挂载位置。"
categories:
  - "技术笔记"
  - "MyBatis"
tags:
  - "Java"
  - "MyBatis-Plus"
  - "框架"
---

# MyBatis-Plus 核心能力

> 类型：机制讲解
> 一句话：MyBatis-Plus 只增强不改变，核心是 Wrapper 条件构造器加插件体系；它的内置能力各自挂在执行链的不同环节，所以配置方式看起来各不相同。

## 结论

MyBatis-Plus 是 MyBatis 的增强工具，**只做增强、不做改变**。它依赖 MyBatis 而非替代——把 MyBatis 里"每次都要手写"的部分自动化了。真正的核心不是 CRUD 封装，而是 Wrapper 条件构造器和插件体系。

SQL 的落点有三处：单表 CRUD 走 BaseMapper、带条件的单表查询走 Wrapper、多表复杂 SQL 走自定义方法加 XML。判断"复杂"的边界是：只有多表 join、子查询、聚合才必须 XML；带条件的单表查询用 Wrapper 就够。

## 定位：叠加而非替换

三条设计理念：

1. **约定优于配置**——表名映射类名、字段映射属性名，单表 CRUD 按约定直接生成 SQL；
2. **把重复劳动收敛成 API**——单表操作抽成 BaseMapper 通用方法，条件拼装抽成 Wrapper，分页、逻辑删除、乐观锁抽成插件；
3. **不侵入 MyBatis**——它是 MyBatis 的观察者，通过拦截器和 SQL 注入器在原有流程上挂东西，原有 XML、Mapper、配置照常用，迁移成本近乎为零。

这解释了它为何能同时做到"单表零 SQL"和"复杂 SQL 照旧写 XML"——它是叠加，不是替换。

![三层演进定位](./MyBatis-Plus-三层演进定位.svg)

图 1　三层是叠加不是替换：JDBC 全手动、MyBatis 分离 SQL 与映射、MyBatis-Plus 在 MyBatis 之上增强

| 维度 | JDBC | 原生 MyBatis | MyBatis-Plus |
| :-- | :-- | :-- | :-- |
| SQL | 硬编码在 Java 里 | XML / 注解，与代码分离 | 单表自动生成，复杂仍写 XML |
| 结果映射 | 手动 ResultSet 取值 | 半自动映射 | 同 MyBatis |
| 单表 CRUD | 每个都手写 | 每个都写 SQL | BaseMapper 直接调 |
| 条件拼装 | 字符串拼接 | `<if>` 动态标签或手写 | Wrapper 链式构造 |
| 分页 | 手写 limit | 手写或 PageHelper | 插件自动，对象式 |
| 逻辑删除 | 自己改 UPDATE | 自己写 | 注解 + 配置自动 |

## Wrapper 条件构造器

Wrapper 按用途分查询与更新两支，按列名写法分字符串与 Lambda 两版。业务代码优先用 Lambda 版——字段名改动时编译期报错，字符串版列名拼错要到运行时抛 Unknown column。字符串版只在动态列名等少数场景用。

![Wrapper家族与选型](./MyBatis-Plus-Wrapper家族与选型.svg)

图 2　Wrapper 按用途分两支、按列名写法分两版，推荐 Lambda 版

### 三个核心机制

**condition 重载**——几乎每个方法都有两版：`eq("name", name)` 无条件拼接；`eq(name != null, "name", name)` 只在条件为真时拼接。第一个参数是布尔条件，为假时这行不生成任何 SQL 片段，是 MyBatis 里 `<if test="...">` 的替代品，但写在 Java 里、有 IDE 补全。实战一律用带 condition 的重载，把判空显式写在条件位。

**空值不进条件**——`eq("name", null)` 默认拼出 `name = NULL`，几乎肯定不是想要的。判空必须自己用 condition 控制，或用 `isNull` 显式表达"我要查空值"。这是最常见的坑。

**Lambda 版类型安全**——方法引用被序列化后解析出字段名（存缓存），所以改字段名时 IDE 直接编译报错。

![Wrapper条件方法体系](./MyBatis-Plus-Wrapper条件方法体系.svg)

图 3　条件方法分六类，全部收敛到拼接片段进 WHERE

条件方法分比较、范围、模糊、空值、逻辑组合、收尾六类。嵌套条件用 `nested` 生成一对括号表达优先级，默认 and/or 是平铺拼接。复杂查询建议每段嵌套单独抽成方法，别在一个链式调用里堆十几行。

动态列表查询的标准写法：`select` 限定列、每个条件带 condition 让前端没传的参数自动跳过、最后传 Page 给 `selectPage`。

## SQL 的三种落点

![SQL三种落点](./MyBatis-Plus-SQL三种落点.svg)

图 4　一条 SQL 三种落点：BaseMapper、Wrapper、自定义方法加 XML

Mapper 接口和 XML 不是二选一，而是同一个东西的两半：接口定义方法签名，XML 定义 SQL 语句，靠 namespace 指向接口全限定名、id 对应方法名来绑定。继承 BaseMapper 后通用 CRUD 不需要 XML（SQL 注入器启动时自动生成），只有自定义方法才需要 XML 或注解提供 SQL。

复杂 SQL 的优先级：

1. 能用 Wrapper 就别写 XML——单表加条件、排序、部分列查询，链式 API 足够；
2. 短 SQL 用注解，省掉 XML 文件切换，但动态 SQL 不好写；
3. 多表 join、子查询、聚合报表走 XML，动态部分仍可用 `<if>` / `<foreach>`，两边能混用——XML 里照样能接收 Wrapper 参数；
4. 很复杂的报表拆成多步单表查询在 Java 里组装，别硬塞进一条 SQL。

## 四个内置能力

四个能力的共同本质是**横切逻辑自动化**：逻辑删除改 SQL 模板、乐观锁改 SQL 语句、自动填充改参数对象、代码生成器在启动前生成代码。理解各自"挂在执行链哪一环"，就明白为何配置方式不同。

![四大内置能力挂点](./MyBatis-Plus-四大内置能力挂点.svg)

图 5　四类能力挂在执行链不同位置，配置方式随之不同

**逻辑删除**——解决物理删除误删无法恢复、审计无痕。表加 `deleted` 字段，实体加 `@TableLogic` 或全局配置，配置删除值与未删除值。之后 `deleteById` 自动变成更新标记，所有查询自动追加未删除条件。坑：唯一索引必须带删除标记字段，否则删除后插同值冲突；想查已删除数据要写自定义 SQL；XML 手写的关联查询不会自动加逻辑删除条件，要自己补。

**乐观锁**——解决并发更新丢失。表加 `version` 字段、实体加 `@Version`、注册乐观锁拦截器。更新时自动带版本号条件，影响行数为 0 说明版本不匹配。更新失败不抛异常，必须检查返回值自己重试。只对 `updateById` 和带实体的更新生效；高冲突场景改用悲观锁或分布式锁。

**自动填充**——解决审计字段每个 insert/update 都要手动 set 的啰嗦与遗漏。字段标填充策略，写 `MetaObjectHandler` 交给 Spring 管理。机制是在 MyBatis 的参数对象上做文章，不改 SQL 模板。用 `strictInsertFill` 而非直接设值，前者会检查字段是否声明了填充策略。填充只在自带方法里触发，自己写的 XML 不走这个逻辑。

**代码生成器**——解决新加一张表要手写六七个结构相似类的问题。五种配置组装成生成器：数据源、全局、包名、策略、模板（可选）。这是离线脚手架，不是运行时依赖——生成完把 generator 从生产依赖去掉或设 test scope；生成代码纳入正常管理，别每次改表都重新生成覆盖手工修改。模板自定义成团队规范才是它真正的价值。

## 整合与常见坑

Spring Boot 整合四件事缺一不可：

- 只加 `mybatis-plus-boot-starter`（已含 MyBatis 与 JDBC starter），别重复引入导致版本冲突；
- Mapper 扫描：启动类加 `@MapperScan`，或每个接口标 `@Mapper`；
- 插件注册：配置类注入 `MybatisPlusInterceptor`，按需加入分页、乐观锁等内部拦截器——插件不注册就不生效，这是"功能怎么没反应"的最常见原因；
- 全局配置：`mapper-locations` 指向 XML、`type-aliases-package` 指实体包、逻辑删除字段与值、主键策略（默认雪花算法）。

分页是最容易被低估的能力：它是物理分页，靠拦截器改写 SQL 追加 LIMIT，不是查出全部再内存截断。坑是插件不注册时 `selectPage` 退化成查全表，以及每次 count(*) 在大表深分页时慢。

其余常见坑：字符串列名拼错运行时才报错；`updateById` 只更新非 null 字段，想清空必须显式处理；逻辑删除字段没进唯一索引；代码生成器当黑盒用、模板堆积。

最佳实践：Mapper 统一继承 BaseMapper，Service 层继承 IService；一律用 Lambda Wrapper；条件构造抽成私有方法复用；插件集中在一个配置类注册；逻辑删除加自动填充作为项目规范；XML 只留给真正复杂的 SQL。

## 相关

- [持久层优化与 resultMap 映射](./持久层优化与resultMap映射.md)：本项目里的折叠、聚合与分页协作
- [锁与锁升级](../并发/锁与锁升级.md)：并发下共享资源的保护手段
