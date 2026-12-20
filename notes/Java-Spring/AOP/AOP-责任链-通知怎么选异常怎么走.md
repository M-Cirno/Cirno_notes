---
title: "AOP 责任链：通知怎么选、异常怎么走"
date: 2026-12-12
description: "五种通知的能力边界与选择依据、责任链上异常如何冒泡、@Transactional 作为内置 Around 如何织入、AfterThrowing 的观察位角色。"
categories:
  - "技术笔记"
  - "AOP"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 9
top: true
---

# AOP 责任链：通知怎么选、异常怎么走

> 类型：机制讲解
> 一句话：先明确需求要什么信息或能力，再选能提供该能力的最轻通知；异常在责任链上被多层观察，但每一层做的是不同性质的事。

## 结论

**五种通知不是可互换的写法，是五种能力边界**——先看需求要什么（返回值？异常？控制执行？成对操作？），再选谁。这是"不为用而用"的判断主线。

**异常冒泡路径上，每一层做的是不同性质的动作**：回滚（内部状态修正）、告警（可观测性）、释放锁（资源清理）各做各的；`throw ex` 不是"再处理一次"，是让失败信号走完全程到调用方。

**链上有两个 Around**：你的分布式锁在最外，Spring 事务（`TransactionInterceptor`）在内——一外一内各管一件事。事务控制是 Spring 自动干的：`@Transactional` 是切点标记，事务 advisor 扫到它就在 IOC 第三阶段生成代理，运行时代理里的 Around 做 commit / rollback。

下面这张图信息密度最高，是全文的锚点——**把它看懂，后面各节都是展开**：

![总览含事务 Around](./AOP实战-总览含事务Around.svg)

图 1　五种通知 + Spring 事务 Around 的完整链：两个 Around 一外一内；④ 之后先 ⑤ 事务收尾（commit / rollback），再 ⑥ 观察层（AfterReturning / AfterThrowing 各自独立），最后 ⑦⑧ 收尾

完整顺序（进 → 出）：

**锁前 → Before → 事务前 → 目标方法 → 事务后 → AfterReturning / AfterThrowing → After → 锁后**

## 机制拆解

### 统一场景与选择依据

以 `OrderService.createOrder(OrderCmd cmd)` 贯穿全文。这一个方法有五个附加需求，每个恰好对应一种通知的能力边界：

| 附加需求 | 用哪种通知 | 为什么是这种 |
| :-- | :-- | :-- |
| 下单前权限校验 | `@Before` | 只需执行前判断、失败抛异常，不需改写参数或控制执行 |
| 同一用户并发下单加锁 | `@Around` | 必须前后成对加锁/释放，且要能决定是否 `proceed()` |
| 成功后记订单审计日志 | `@AfterReturning` | 唯一能拿到返回值（订单号）的通知 |
| 失败时发告警 | `@AfterThrowing` | 唯一能拿到异常对象的通知 |
| 无论成败清理 ThreadLocal | `@After` | finally 语义，不关心返回值和异常，只保证一定执行 |

![五种通知总览](./AOP实战-五种通知总览.svg)

图 2　初版总览：五种通知在 createOrder 上的位置（图 1 是它纳入事务 Around 后的完整版）

### 五种通知的写法与参数

**`@Before`**：`@Before("pointcut()")`，可接收 `JoinPoint`——提供 `getArgs()`、`getSignature()`、`getTarget()`。拿不到返回值，不能阻止执行（除非抛异常）。

```java
@Before("orderCreate()")
public void checkPermission(JoinPoint jp) {
    OrderCmd cmd = (OrderCmd) jp.getArgs()[0];
    if (!permissionService.canCreateOrder(cmd.getUserId()))
        throw new AccessDeniedException("用户无下单权限");
}
```

**`@Around`**：`@Around("pointcut()")`，必须有 `ProceedingJoinPoint` 参数、返回 `Object`、声明 `throws Throwable`。`ProceedingJoinPoint` 比 `JoinPoint` 多 `proceed()`——**调了目标方法才执行，不调就拦住**；还能改写入参 `proceed(newArgs)`、改写返回值、吞异常。

```java
@Around("orderCreate()")
public Object lockAndTime(ProceedingJoinPoint pjp) throws Throwable {
    String key = "order:lock:" + ((OrderCmd) pjp.getArgs()[0]).getUserId();
    if (!redisLock.tryLock(key, 5, TimeUnit.SECONDS))
        throw new BizException("下单太频繁");
    try {
        long t = System.currentTimeMillis();
        Object result = pjp.proceed();          // 必须调用，否则业务不执行
        log.info("下单耗时 {}ms", System.currentTimeMillis() - t);
        return result;
    } finally {
        redisLock.unlock(key);                  // 异常也释放
    }
}
```

![Around 包裹结构](./AOP实战-Around包裹结构.svg)

图 3　Around 的包裹结构：try 里 proceed、finally 释放锁、异常原样外抛；吞异常导致事务不回滚

**三条铁律**：`proceed()` 必须调、返回值原样传、异常原样抛。需要改写时才改：改入参用 `proceed(newArgs)`，改返回值才包一层结果对象。

**`@AfterReturning`**：`@AfterReturning(pointcut = "...", returning = "result")`，方法参数里声明同名参数接返回值；类型写具体类只匹配该类型，写 `Object` 匹配任意；方法返回 `void` 时参数为 `null`。

```java
@AfterReturning(pointcut = "orderCreate()", returning = "result")
public void audit(OrderResult result) {
    auditLogService.save(result.getOrderNo(), SecurityUtil.userId());
}
```

**`@AfterThrowing`**：`@AfterThrowing(pointcut = "...", throwing = "ex")`，同名参数接异常对象；写具体异常类只匹配该类型，写 `Exception` / `Throwable` 捕获更宽。

```java
@AfterThrowing(pointcut = "orderCreate()", throwing = "ex")
public void alert(Exception ex) {
    alertService.send("下单失败：" + ex.getMessage());
}
```

**`@After`**：`@After("pointcut()")`，无特殊参数，就是 finally 语义——拿不到返回值和异常，但保证一定执行。

```java
@After("orderCreate()")
public void cleanup() {
    TenantContext.clear();   // 防线程池复用时串租户数据
}
```

![三个后置通知](./AOP实战-三个后置通知.svg)

图 4　三个后置通知：AfterReturning 和 AfterThrowing 走分支、After 走汇合；能拿到什么决定用谁

### 责任链结构与两个 Around

`@Transactional` 的实现就是一个 Around 通知。链上因此有两个 Around：**你的锁在外层（`@Order(1)`），事务在内层**。

![责任链双层 Around](./AOP实战-责任链双层Around.svg)

图 5　责任链五层结构：锁 → Before → 事务 → 观察层 → 目标方法；异常从内往外冒泡

`pjp.proceed()` 的字面语义是"把控制权交给责任链上的下一个拦截器"——每调一次推进一层，最内层是目标方法；返回时逐层退，异常逐层往外冒。所以 Around 的 `try { pjp.proceed() }` 包围的不是目标方法一个点，而是**它后面的整条链**（事务、观察通知、业务方法）——catch 到的异常可以来自链上任何一层。

**Around 为什么必须重抛**：回滚、释放、抛异常是三件事——

| 动作 | 解决什么 | 谁做 |
| :-- | :-- | :-- |
| `rollback()` | 数据库状态回到事务前 | 事务的 Around（内层） |
| `unlock()` | 释放分布式锁 | 你的 Around 的 finally（外层） |
| `throw ex` | 告诉调用方"失败了" | 每一层继续往外抛 |

前两个是"内部收拾"，第三个是"对外报告"。catch 了不重抛，前两个已经做完，但调用方收到正常返回值——以为下单成功、继续发短信通知仓库，而数据库里没订单。这叫"假成功"，比报错难查得多。

### 异常只诞生一次，被三个位置观察

异常对象是唯一的，从目标方法往外冒：

```
异常对象（唯一）
   ├─ 事务 Around → rollback → 重抛（框架做的）
   ├─ @AfterThrowing → 告警（框架在回调后自动重抛）
   └─ 你的 Around → finally unlock → 你决定是否继续抛
```

三个动作、三个目的、一个异常对象——回滚管数据、告警管人、释放锁管资源，都不冗余。风险点只在最外层：你的 Around 如果吞掉异常，就把前面所有人的工作成果（回滚）隐藏了。

`@AfterThrowing` 的实现揭示了"框架自动重抛"：

```java
// AspectJAfterThrowingAdvice 的简化逻辑
try {
    return pjp.proceed();
} catch (Throwable ex) {
    afterThrowing(ex);   // 调你写的方法——告警
    throw ex;            // 框架自动重抛，不是你写的代码
}
```

你写的告警方法只是被回调一下，方法返回后框架自动把异常原样抛出去——**你无法吞异常**。这既是限制也是保护：观察逻辑再怎么写都不会改变异常传播。

![AfterThrowing 观察](./AOP实战-AfterThrowing观察.svg)

图 6　AfterThrowing 是"观察位"（框架自动重抛），Around 的 catch 是"决策位"（抛不抛在你）

### @Transactional 怎么触发代理

`@Transactional` 本身不含逻辑，只是"这个方法要事务"的标记——和 `@OperateLog` 性质一样。Spring 怎么知道？框架自带事务 advisor（`BeanFactoryTransactionAttributeSourceAdvisor`），用 `TransactionAttributeSource` 扫每个 bean 的方法，发现标记就匹配事务切点；`AbstractAutoProxyCreator` 在 IOC 第三阶段 BPP 后置把 bean 换成代理，织入 `TransactionInterceptor`。运行时调用方拿到的是代理：先开事务 → proceed 进业务 → 成功 commit / 异常 rollback → 原样重抛。

![Transactional 触发代理](./AOP实战-Transactional触发代理.svg)

图 7　@Transactional 从切点标记到生成代理的四步

这和你自己写 `@Aspect` 是同一套机制，只是切点匹配器和通知是框架内置的。

## 边界与反例

- **`proceed()` 不调**：业务完全不执行——Around 里最容易犯的错；
- **Around 的 catch 吞异常**：事务已回滚但调用方以为成功（假成功），告警也收不到信号；
- **`throwing` 参数类型写太宽**：写 `Throwable` 连 `Error` 和框架异常都告警，写具体业务异常更精准；
- **`@Transactional` 的代理边界**：自己 `new` 的对象、同类内部 `this.xxx()`、private / final 方法都绕过代理——注解等于没写，这是所有 AOP 注解共同的边界；
- **只为观察却用 Around**：多一层包裹就多一层吞异常、忘 proceed 的风险，纯观察用 `@AfterThrowing` 更安全。

## 验证方法

1. 在 `getEarlyBeanReference` 之外的 `pjp.proceed()` 处打断点，观察 Around 前后都有执行、Before 夹在中间；
2. 在 Around 里故意吞异常，观察事务是否回滚了但调用方拿到正常返回——复现"假成功"；
3. 把 `@AfterThrowing` 的 `throwing` 参数从 `Exception` 改成 `BizException`，观察框架异常是否不再触发告警；
4. 在同一个类里用 `this.createOrder()` 自调用，观察 `@Transactional` 是否失效；改为注入自身代理后恢复。

## 相关

- [AOP：原理、代理方式与通知顺序](./AOP-原理与通知顺序.md)：术语体系、JDK 与 CGLIB、代理怎么造
- [IOC 容器：初始化](../IOC容器/IOC容器-三初始化.md)：BPP 后置——AOP 织入的时机
- [IOC 容器：进入单例池](../IOC容器/IOC容器-四进入单例池.md)：一致性检查与提前代理
- [IOC 容器：三级缓存与提前代理深挖](../IOC容器/IOC容器-三级缓存与提前代理深挖.md)：循环依赖里的代理
- [回调：框架扩展点与三层调用链](../认证与扩展/回调-框架扩展点与三层调用链.md)：BPP 作为扩展点
