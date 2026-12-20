---
title: "Spring Boot 自动配置机制"
date: 2026-12-07
description: "starter 提供候选清单，条件注解决定谁生效，用户定义永远优先；自动配置只补没登记的 bean 和没写的属性值，不修补用户自己造的对象。"
categories:
  - "技术笔记"
  - "SpringBoot"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
---

# Spring Boot 自动配置机制

> 类型：机制讲解
> 日期：2026-12-07
> 一句话：清单决定"谁有资格"，条件决定"谁真正生效"，用户定义优先于自动配置——但这份优先级只以 bean 定义为单位。

## 结论

`@EnableAutoConfiguration` 把外部 starter 提供的配置类按条件装进容器，这是"引依赖即生效"的关键。**约定优于配置不是"不用写配置"，而是"不写有兜底，写了优先"**：starter 决定候选，自动配置类里写默认值，yml 和自定义 bean 负责覆盖。

自动配置的让位与兜底都以 **bean 定义**为单位——有你自己的同类型 bean 就让位，没写属性就用默认值；它从不合并、也不修补你手动创建的对象。自己接管一个 bean，就等于接管了它的全部配置责任。

## 一、starter：依赖聚合 + 自动配置清单

starter 是一份"功能套餐"的依赖描述。引一个 Maven 坐标，两件事同时发生：

1. **带依赖**：`spring-boot-starter-web` 本体几乎是空 jar，pom 里串着 spring-webmvc、Jackson、嵌入式 Tomcat——你不用知道该引哪几个、版本怎么对齐；
2. **带清单**：jar 里 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`（Boot 2.7 前是 `spring.factories`）列出这个功能的自动配置类，Boot 启动时读清单、过条件、装配成 bean。

![starter 的本质](./spring-boot-starter的本质.svg)

图 1　引一个坐标 = 依赖聚合 + 自动配置清单；没有 starter 的库自己写配置类

**starter 与普通依赖的区别不在 jar 大小，而在有没有这张清单**：有清单 → Boot 能按条件自动装配；没清单 → 你写代码把它接进容器。

| 项目依赖 | 是不是 starter | 带来什么 |
| :-- | :-- | :-- |
| `spring-boot-starter-web` | 是 | spring-webmvc + Jackson + Tomcat → WebMvcAutoConfiguration 等 |
| `spring-boot-starter-aop` | 是 | aspectjweaver → AopAutoConfiguration，操作日志切面才能生效 |
| `mybatis-plus-spring-boot3-starter` | 是（第三方） | MyBatis-Plus + JDBC → MybatisPlusAutoConfiguration |
| `mysql-connector-j` | 否 | 只是运行时 JDBC 驱动，没有清单 |
| `jjwt-api` / `jjwt-impl` | 否 | 纯库，`JwtUtil` 是自己写的工具类 |

没有 starter 的库，如阿里云 OSS SDK，就没有自动配置帮你造 `OssTemplate`——只能自己写 `OssProperties`（`@ConfigurationProperties` 读 `qk.oss.*`）加 `OssTemplate` 两个 bean。分辨技巧：名字带 `starter`，或 jar 里有 `AutoConfiguration.imports` / `spring.factories`。

## 二、清单里的加载规则

清单只是一串类名，不是配置值。读进来后走四步：

1. **收集候选**：读所有 starter 的 imports，去重、排除显式 `exclude`；
2. **排序**：按 `@AutoConfigureOrder`、`@AutoConfigureBefore` / `@AutoConfigureAfter`——数据源必须在 MyBatis-Plus 之前，因为后者要用前者造出的 DataSource；
3. **逐个过条件**：`@ConditionalOnClass`（类路径有才生效）、`@ConditionalOnMissingBean`（容器里没有才生效）、`@ConditionalOnProperty`、`@ConditionalOnWebApplication` 等，全过才解析；
4. **注册定义**：通过的类里的 `@Bean` 方法登记成 BeanDefinition，`refresh()` 才实例化。

条件判断发生在**注册阶段**、依据是已有的 BeanDefinition——组件扫描先跑完，用户 bean 已经登记，所以让位机制成立。条件注解默认**按类型判断**：你登记过同类型 bean，哪怕名字不同，默认实现也会让位；要按名字判断得显式写 `@ConditionalOnMissingBean(name = "...")`。

![加载规则与冲突处理](./spring-boot-自动配置加载规则与冲突.svg)

图 2　清单给候选、条件定生效、用户定义优先

## 三、冲突怎么办：四种情况四条路

| 冲突场景 | 处理机制 | 结果 |
| :-- | :-- | :-- |
| 你定义了同类型 bean，自动配置也想造 | `@ConditionalOnMissingBean` | 自动配置跳过那个 bean，你说了算 |
| 不想要整套自动配置 | `@SpringBootApplication(exclude = XxxAutoConfiguration.class)` | 候选资格都没有 |
| 两个 bean 同名 | Boot 2.1+ 默认禁止覆盖 | `BeanDefinitionOverrideException`（fail fast） |
| 注入时同类型多个实现 | `@Primary` / `@Qualifier` / 集合注入 | 属于 DI 阶段，与自动配置阶段不同 |

"定义不全"还有个细分：条件注解是**逐个 `@Bean` 方法**标的，不是整个配置类一刀切。你只定义了部分 bean（比如自定义 `SqlSessionFactory` 但没定义 DataSource），自动配置把缺的那几个补上——不是"用户有任意一个就整套退出"。

## 四、配置不全：默认值兜底，必需项硬失败

- **有默认值的**（大多数）：端口 8080、multipart 1MB、Hikari 池参数写在自动配置类或 `*Properties` 类字段里。yml 只覆盖部分项，混合着来，不报错。项目里 `application.yml` 把 multipart 从默认 1MB 改成 5MB，就是覆盖默认值的实证；
- **必需项缺失的**：自动配置负责装配、不负责填业务值。DataSource url 没给又没有内嵌数据库，直接 `Failed to configure a DataSource` 启动失败。

配置值优先级：**命令行参数 > 环境变量 > application.yml > 类内默认值**。

**究竟加载了什么**，最准的办法不是背清单：启动加 `--debug`（或 `debug: true`），控制台打印 Condition Evaluation Report——`Positive matches` 是生效的自动配置及命中条件，`Negative matches` 是被筛掉的及原因。

## 五、补缺失的边界：不修补你自己造的对象

"缺失"有两种，别混为一谈：**缺 bean 定义**，还是**bean 里的字段缺值**。三种情况要分清：

| 情况 | 机制 | 结果 |
| :-- | :-- | :-- |
| 你没定义某类型的 bean（只定义了别的类型） | 自动配置造缺失的那个 | 补 bean；不同类型不冲突 |
| 你没定义 bean，yml 只写了部分属性 | `DataSourceProperties` 类字段默认值补没写的项 | 补属性值 |
| 你定义了同类型 bean 但不完整 | `@ConditionalOnMissingBean` 判定"已有" | **不补**：不会把 url 塞进你的对象，也不检查对不对 |

![补缺失的边界](./spring-boot-自动配置补缺失的边界.svg)

图 3　自动配置只补"没登记的 bean"和"没写的属性值"，不补"你自己造的对象里的字段"

第三种是容易踩的坑：你写了一个 MySQL 配置类，`@Bean` 方法造 DataSource 却忘了 url，这个 bean 定义已经登记，`@ConditionalOnMissingBean` 判定"已有"→ 整条 DataSource 自动配置让位。Spring 只检查"有没有这个 bean"，不检查"配得对不对"；后果通常到运行时连库才暴露。**"挤掉默认的"不是配置类本身，而是你那个 `@Bean` 方法登记的类型定义。**

想自定义又复用绑定逻辑，注入框架已经绑定好的属性对象：

```java
@Bean
@ConfigurationProperties("spring.datasource")
public DataSource dataSource(DataSourceProperties props) {
    return DataSourceBuilder.create().build();
}
```

更省事的是别自定义 DataSource bean，只在 yml 改参数（换连接池类型就改 `spring.datasource.hikari.*`）——这也正是约定优于配置的本意。

## 六、边界与反例

- 以为自动配置一定生效：缺依赖时静默跳过，最后表现为"注入不到 bean"；
- 先拍阈值、先写全套配置：应该先跑基线再定，先用真实 badcase 让集子长大；
- 自己接管 bean 却指望框架补齐字段：接管即全责；
- 把环境相关的值写进配置类：应该用 `@ConfigurationProperties` 从外部喂；
- 全局放开 bean 覆盖来"解决"同名冲突：掩盖问题，应该让启动失败暴露。

## 七、验证方法

1. 加 `--debug` 启动，读 Condition Evaluation Report 的 Positive / Negative matches；
2. 打开 starter 的 jar，确认 `META-INF/spring/...AutoConfiguration.imports` 里的类名；
3. 临时自定义一个同类型 bean，看默认实现是否让位；
4. 去掉 yml 的 DataSource url，复现启动失败，确认"必需项"边界；
5. 打开 `~/.m2/repository` 里对应 jar 的清单文件，核对实际候选。

## 相关

- [启动注解与配置类](./spring-boot-启动注解与配置类.md)：三个组合注解、配置类身份、yml 与配置类分工、启动时序
- Spring Bean：扫描注入与作用域（已回滚至收件箱草稿，待改写）：Bean Definition 注册、DI 与作用域
- [评测集-指标建立与RAG专测](../../hm-insurance/机制/评测集-指标建立与RAG专测.md)：把"凭感觉"变成可回归的评测思路
