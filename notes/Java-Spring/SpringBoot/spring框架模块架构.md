---
title: "Spring 框架模块架构"
date: 2026-12-09
description: "Spring Framework 按依赖层次分成六层：核心容器、AOP、数据访问、Web、测试与消息，Boot 与 Cloud 在其上；上层依赖下层，核心容器不依赖任何上层模块。"
categories:
  - "技术笔记"
  - "SpringBoot"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
top: true
---

# Spring 框架模块架构

> 类型：机制讲解
> 日期：2026-12-09
> 一句话：Spring 的模块划分按依赖层次切——容器管对象，AOP 管横切，数据层管持久化，Web 层管入口，测试层管验证，Boot 管装配。

## 结论

Spring Framework 是一组按**依赖层次**分层的模块，从下往上依次是：核心容器 → AOP 与设备支持 → 数据访问与集成 → Web 与远程调用 → 测试与消息 → 框架之上的生态。箭头方向就是依赖方向：**上层依赖下层，核心容器不依赖任何上层模块**。

这张图是定位 Spring 知识的主索引——IoC、DI、代理、MVC 分发、事务这些机制，都能在上面找到属于哪一层。Spring Boot 不在这六层之内，它只是把这套模块开箱即用的封装层。

![Spring 框架模块架构](./spring框架模块架构.svg)

图 1　六层自下而上：核心容器 → AOP 与设备支持 → 数据访问与集成 → Web 与远程调用 → 测试与消息 → 框架之上的生态

## 一、核心容器 Core Container：底座

| 模块 | 职责 |
| :-- | :-- |
| `spring-core` | 最底层的工具类：ASM 字节码封装、`Resource` 资源抽象（classpath/file/url 统一访问）、`ResolvableType` 泛型推断；其他模块都站在它上面 |
| `spring-beans` | `BeanFactory`、`BeanDefinition`、Bean 的创建与装配——IoC 的内核 |
| `spring-context` | `ApplicationContext`，在 BeanFactory 之上加事件传播、国际化、资源加载、环境 Profile、AOP 集成。"上下文"就是指它 |
| `spring-context-support` | 对 context 的可选扩展集成：缓存（EhCache/Caffeine）、邮件（JavaMail）、调度（Quartz）、模板引擎（FreeMarker/Velocity） |
| `spring-expression` | SpEL 表达式语言，运行时查询和操作对象图，`@Value` 和安全表达式里的 `#{...}` 就是它 |

## 二、AOP 与设备支持

| 模块 | 职责 |
| :-- | :-- |
| `spring-aop` | 代理机制（JDK 动态代理 + CGLIB）、Advice / Pointcut / Advisor，把横切逻辑织进调用链 |
| `spring-aspects` | 与 AspectJ 集成，提供 `@AspectJ` 注解风格切面支持和编译期/加载期织入 |
| `spring-instrument` | 类级 instrumentation，配合应用服务器的 instrumentable classloader 做加载期增强，平时很少直接用 |

## 三、数据访问与集成

| 模块 | 职责 |
| :-- | :-- |
| `spring-jdbc` | `JdbcTemplate`、DataSource 抽象、把各家数据库的 `SQLException` 统一转成 `DataAccessException` |
| `spring-tx` | `PlatformTransactionManager` 事务抽象，支撑 `@Transactional` 声明式事务和 `TransactionTemplate` 编程式事务 |
| `spring-orm` | 与 ORM 框架集成：JPA / Hibernate / MyBatis 等，把 ORM 的 SessionFactory 纳入 Spring 管理 |
| `spring-oxm` | Object/XML Mapping：Jaxb、Castor、JiBX 等对象与 XML 互转 |
| `spring-jms` | Java Message Service：`JmsTemplate` 和消息监听容器，做异步消息收发 |

## 四、Web 与远程调用

| 模块 | 职责 |
| :-- | :-- |
| `spring-web` | Web 基础设施，被 MVC 和 WebFlux **共用**：HTTP 客户端、multipart 上传、Servlet 监听器、`WebApplicationContext` |
| `spring-webmvc` | Servlet 版 MVC：`DispatcherServlet`、HandlerMapping、ViewResolver、`@Controller` / `@RestController`——**项目用的就是它** |
| `spring-webflux` | 响应式 Web，基于 Reactor + Netty，支持函数式路由和 `WebClient`；与 WebMVC 并列，不是替代 |
| `spring-websocket` | WebSocket / SockJS / STOMP，服务端与浏览器双向通信 |

## 五、测试与消息

| 模块 | 职责 |
| :-- | :-- |
| `spring-test` | `TestContext` 框架、`MockMvc`、`@SpringBootTest` 支持、测试事务自动回滚 |
| `spring-messaging` | 消息抽象（`Message` / `MessageChannel`）、STOMP 协议支持，被 websocket 和 Spring Integration 使用 |

## 六、框架之上：生态与落地

`Spring Boot` 用 starter + 自动配置把上面这套模块开箱即用；`Spring Cloud` 在其上做配置中心、服务注册、熔断、网关。业务三层架构（Controller / Service / Mapper）是跑在这套框架上的**应用代码**，不属于 Spring 自身的模块——它依赖 `spring-webmvc` 做入口分发、依赖 `spring-beans` 做对象管理、依赖 `spring-tx` 做事务。

## 边界与反例

- **WebFlux 不是 WebMVC 的替代品**：两者并列，前者响应式、后者基于 Servlet，看项目模型选，不是升级关系；
- **`spring-context-support` 不是核心容器的必需件**：缓存、邮件、调度是可选项，没有这些需求就不引入；
- **"框架之上"三层容易混淆**：Boot 管装配（零配置启动）、Cloud 管分布式治理、业务代码管需求——三者职责不同，别把业务三层架构说成 Spring 的模块；
- **分层不等于包依赖的全部细节**：这是职责分层的概貌，具体 jar 的传递依赖以项目 pom 为准。你的项目在 `qk-entity` 引 `mybatis-plus-spring-boot3-starter`、在 `qk-management` 引 `spring-boot-starter-web/aop`，架构层面对应数据访问层和 Web 层。

## 验证方法

1. 打开项目的 `pom.xml`（`qk-parent` 及子模块），把每个依赖对照到图里的层，看是否覆盖 Web、数据、AOP 三层；
2. 用 `mvn dependency:tree` 看传递依赖，确认 starter 带进来的底层模块（webmvc 带 core/beans/context）；
3. 在 IDE 里点开 `ApplicationContext` 和 `BeanFactory` 的包路径，确认它们分别属于 `spring-context` 和 `spring-beans`；
4. 看到 `WebClient` 与 `@RestController` 并存时，确认前者来自 WebFlux、后者来自 WebMVC，不是同一套东西。

## 相关

- [spring-boot-启动注解与配置类](./spring-boot-启动注解与配置类.md)：核心容器之上的启动机制
- [spring-boot-自动配置机制](./spring-boot-自动配置机制.md)：starter 如何把模块变成默认配置
- [回调：框架扩展点与三层调用链](../认证与扩展/回调-框架扩展点与三层调用链.md)：AOP 与扩展点在调用链上的落点
