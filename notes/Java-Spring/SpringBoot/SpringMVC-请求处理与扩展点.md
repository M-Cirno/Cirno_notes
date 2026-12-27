---
title: "Spring MVC 请求处理与扩展点"
date: 2026-12-20
description: "Spring MVC 相对基础框架新增的组件与请求链路、Controller 作为 MVC 与三层的交界点、AOP 与 MVC 调用链的嵌套顺序、固定动作/反调空位/策略替换三类扩展的区分。"
categories:
  - "技术笔记"
  - "SpringBoot"
tags:
  - "Java"
  - "SpringBoot"
---

# Spring MVC 请求处理与扩展点

> 类型：机制讲解
> 一句话：MVC 在 Spring 基础上补出 Web 层——固定请求流程、留反调空位、策略可替换；Controller 是 MVC 调度与三层业务的交界点。

## 结论

Spring 基础框架管 Bean 的创建装配，不碰 HTTP；Spring MVC 在其上补出前端控制器与一组 Web 策略组件，把请求分发、参数绑定、响应渲染、异常出口四件共性工作从业务代码里抽走。

三条主线要分清：**固定动作**由框架写死（路由、绑定、调用、渲染），**反调空位**由框架留位置、业务填逻辑（拦截器三个时点、异常处理器），**策略替换**由业务提供实现类换掉框架默认部件（消息转换器、ViewResolver）。业务入口只有路由到 Controller 这一处是框架反调，其余扩展点多个。

## 一、相对基础框架新增了什么

### 新增的核心组件

| 组件 | 职责 | 解决的具体问题 |
| :-- | :-- | :-- |
| DispatcherServlet | 前端控制器，所有请求先到它 | 原本每个 Servlet 手写映射和分发，现在统一调度 |
| HandlerMapping | 根据请求 URL 找该调用哪个 Handler | 不用在代码里 if-else 判断路径 |
| HandlerAdapter | 按 Handler 类型选调用方式并统一执行 | Handler 可能是普通方法、注解方法、Legacy Controller，调用方式各异，这层抹平差异 |
| Controller | 执行业务逻辑，返回 ModelAndView 或数据 | 业务代码所在，只管业务不管分发 |
| ViewResolver | 逻辑视图名 → 实际视图对象 | 返回 "user/list" 不用关心渲染成 JSP 还是 Thymeleaf |
| HandlerExceptionResolver | 异常 → 错误视图或响应 | 异常出口统一，不散落在各控制器 |
| HandlerInterceptor | 执行前/后/渲染后三个时点的钩子 | 鉴权、日志、ThreadLocal 清理这类横切逻辑 |

**DispatcherServlet 自己不干业务**，只做调度——找谁处理、怎么调用、结果怎么渲染，都委托给策略组件。这些策略都是容器里的 Bean，可替换，这是它能被 Spring Boot 自动配置的原因。

![能力分层与新增组件](./SpringMVC-能力分层与新增组件.svg)

图 1　Spring 基础提供 IoC/AOP 但不碰 HTTP，MVC 补出 Web 层基础设施，业务代码仍是普通 Bean

### 请求处理流程

![请求处理链路](./SpringMVC-请求处理链路.svg)

图 2　请求经前端控制器调度到 Controller，返回分视图渲染与消息转换两路，异常走旁路

流程关键要点：

1. **参数绑定、类型转换、校验发生在 HandlerAdapter 调用 Controller 之前**——这是 `@PathVariable` 把字符串转 Long、`@Valid` 在进方法前拦住非法参数的原因。这些能力来自 Spring 基础框架的 ConversionService 和 Validator，MVC 只在调用链里触发它们。
2. **两条返回路径互斥**：返回视图名（ModelAndView）才走 ViewResolver；`@RestController` 由消息转换器直接写 JSON，**跳过 ViewResolver**。轻客管家的接口全是后者。
3. **异常路径是旁路**：任意环节抛异常不再往下走，转给 HandlerExceptionResolver——这就是 `@RestControllerAdvice` 插入的位置。
4. **拦截器三个时点**：preHandle（找完 Handler 后、调用前）、postHandle（Controller 返回后、渲染前）、afterCompletion（渲染完成）。轻客管家里 `UserContext` 的清理在 afterCompletion，保证视图渲染阶段也能拿到用户上下文。

### 与 Spring 基础能力的关系

![复用基础能力](./SpringMVC-复用基础能力.svg)

图 3　MVC 组件都是容器 Bean，参数绑定复用类型转换与校验，AOP 照常织入业务 Bean

- **MVC 组件本身是 Bean**——DispatcherServlet、HandlerMapping、ViewResolver 都实现框架接口、注册在容器里；Spring Boot 自动配置就是往容器里塞这些 Bean。所以可替换：换个 ViewResolver 实现，Controller 代码不动。
- **参数绑定复用基础服务**——`@PathVariable` 的 String→Long 靠 ConversionService，`@Valid` 靠 Validator，`@RequestBody` 的 JSON→对象靠消息转换器。三样都是 Spring 基础框架的能力。
- **AOP 照常织入**——Controller/Service 都是普通 Bean，脱敏切面、`@Transactional` 一样生效。MVC 不另建对象体系，这是它能和 Spring 无缝咬合的根本原因。

### 解决了什么问题

把 Web 开发的四件共性工作（请求分发、参数绑定、视图渲染、异常出口）从业务代码里抽走，交给框架和一组可替换的策略组件。没有 MVC 时每个 Servlet 都要手写 URL 判断、参数解析、响应拼接、逐个 try-catch；有了 MVC，Controller 只写业务，其余按约定完成。

## 二、Controller 是 MVC 与三层的交界点

常见理解是"通用工作固定流程、业务由三层架构实现、MVC 留一个回调点提供 Controller 入口"。方向正确——就是控制反转，和回调篇"三层架构里只有路由入口是框架回调"的结论一致。两处要收紧：

**第一处：MVC 和三层架构不是"各管一半"的并列关系**。要把"结果生成"拆开：

- 业务数据由三层产出：Controller → Service → Mapper，都是业务代码里的一行行普通 Java 调用；
- HTTP 响应的生成仍归 MVC：序列化成 JSON（消息转换器）或渲染视图（ViewResolver）这一步不在三层里。

Controller 是两者的**交界点**——既是 MVC 的 C，也是三层的表现层入口。准确说法是"Controller 把 MVC 流程和三层业务接起来"，接缝之后是三层的，接缝之前的调度和之后的响应呈现是 MVC 的。

**第二处："一个回调点"要分清入口和扩展点**：

- 业务入口只有一个：DispatcherServlet 查路由表找到 Controller 方法反射调用，这是唯一"框架调业务代码"的一段；
- 回调空位不止一个：拦截器三个时点、`@ExceptionHandler`、`@Valid` 校验失败处理、消息转换器，都是流程里写死的空位。

精确说法是**业务入口一个，扩展点多个**。

## 三、AOP 与 MVC 调用链的协同

AOP 是作用于 Bean 方法的零侵入扩展，与 MVC 调用链不冲突——两者作用粒度不同，是同心圆不是竞争关系。AOP 代理在 IOC 第三阶段生成，Controller 和 Service 都是容器 Bean，HandlerAdapter 反射调用时拿到的就是代理对象，通知自然生效，不用写适配代码。三处要收紧：

1. **"零侵入"是对业务方法，不是对流程**——切面要写、切点要匹配、代理要生成；业务方法体一个字不改，但调用链多了一层代理，控制流变隐式。这正是回调篇写的代价"控制流隐式、异常路径更绕"。
2. **顺序固定不是随意嵌套**：Filter → preHandle → 路由查询/参数绑定 → AOP 通知 → Controller 方法体 → AOP 收尾 → postHandle → 视图渲染 → afterCompletion。路由查询在 preHandle **之前**（先找到 Handler 才有拦截器链），参数绑定在 preHandle **之后**。多个切面次序由 `@Order` 决定——AOP 责任链篇"锁在外、事务在内"就是这么定的。
3. **三个真实边界**：同类方法自调用绕过代理；final/private 方法无法增强；通知抛异常不走 Controller 内 catch（异常发生在方法体外，一路传到 DispatcherServlet 交给异常解析器）。补充：postHandle 和 afterCompletion 执行时 Service 层事务早已提交，清理 ThreadLocal 是对的，但别指望在这里回滚事务。

![三层调用链嵌套](./SpringMVC-Filter-Interceptor-AOP嵌套.svg)

图 4　Filter、Interceptor、AOP 各守容器级/请求级/Bean 方法级一段，三层同心不竞争

## 四、固定动作、反调空位与策略替换

"逻辑由调用方提供、调用流程固定"的判断成立，但要分**三类**不是两类：

| 类别 | 具体环节 | 谁定流程 | 谁提供内容 |
| :-- | :-- | :-- | :-- |
| 框架固定动作 | 路由表查询、参数绑定、调用 Handler、视图渲染 | 框架写死 | 无人，不可插手 |
| 反调空位（填逻辑） | preHandle / postHandle / afterCompletion、`@ExceptionHandler`、校验失败处理 | 框架写死位置 | 调用方登记逻辑 |
| 策略替换（换部件） | HandlerMapping、ViewResolver、消息转换器、参数解析器 | 框架定接口 | 调用方提供实现类 |

第三类容易被误当成回调——它是回调篇里的"接口实现"方式：不是在固定空位填一段逻辑，而是**把整个部件换掉**。

顺序上精确一点：路由查询 → preHandle → 参数绑定 → Controller。preHandle 在参数绑定之前，所以它拿得到 HandlerMethod 却拿不到已绑定的参数对象。

## 五、策略替换在项目里的归属核查

**登录拦截器属第二类反调空位，不是第三类；轻客管家项目里第三类一次都没用到。**

判断标准不是"有没有实现接口"——回调篇写过，接口实现、lambda、注解只是交出逻辑的三种方式，形式相同结构不同。看结构：

- `LoginInterceptor implements HandlerInterceptor`：接口是框架定义的，三个方法是流程里写死的空位，填入逻辑；
- `WebConfig.addInterceptors(...)`：往框架的 `InterceptorRegistry` **登记**这个实现，框架在固定时机反过来调用它。

项目核查结果：

| 检查项 | 结果 |
| :-- | :-- |
| 自定义 HttpMessageConverter / ObjectMapper | 无 |
| ResponseBodyAdvice / 参数解析器 / Formatter | 无 |
| 自定义 ViewResolver / HandlerMapping | 无 |
| 自定义 Filter | 无 |
| 唯一的 @Bean | MybatisPlusInterceptor（分页插件，属持久层，不是 MVC） |

所以 Web 层所有定制都走第二类反调空位：`LoginInterceptor`、`GlobalExceptionHandler`、`WebConfig` 的路径排除。没替换框架默认部件。

**容易混淆的点**：`WebMvcConfigurer` 看着像"实现接口来扩展框架"，但 `addInterceptors` 是**登记**不是**替换**——登记是框架保留自己的流程和默认部件、走到空位调用登记的逻辑；替换是框架那个部件直接换成调用方的实现、默认行为整个失效。`MybatisPlusInterceptor` 也别误判：它是 MyBatis 插件链扩展（往内部拦截器链加分页插件），属持久层机制，和 MVC 三层调用链不是一回事。

这也解释了为什么 `@RestController` 返回 JSON 直接能工作——消息转换器用的是默认实现（MappingJackson2HttpMessageConverter），没换过，`@JsonFormat` 那些注解只是在序列化时影响格式。

## 相关

- [spring-boot 启动注解与配置类](./spring-boot-启动注解与配置类.md)：组合注解为什么生效、yml 与配置类的分工、启动时序
- [回调：框架扩展点与三层调用链](../认证与扩展/回调-框架扩展点与三层调用链.md)：空位、登记与业务入口的回调判定
- [AOP：原理与通知顺序](../AOP/AOP-原理与通知顺序.md)：代理方式、通知顺序与自调用边界
- [SpringBoot 常用注解速查](./SpringBoot常用注解速查.md)：`@RestControllerAdvice`、`@Valid`、消息转换相关注解的用法
