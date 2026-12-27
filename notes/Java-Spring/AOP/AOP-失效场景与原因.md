---
title: "Spring AOP 失效场景与原因"
date: 2026-12-24
description: "Spring AOP 失效的总根因是增强织在代理层：自调用绕过代理、对象没被代理、方法签名无法增强、切点未匹配、跨线程上下文断裂，以及 @Transactional 的事务特有规则。"
categories:
  - "技术笔记"
  - "AOP"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
---

# Spring AOP 失效场景与原因

> 类型：机制讲解
> 一句话：增强逻辑织在"代理对象"这一层，凡是没经过代理的调用、或代理根本生成不了 / 没匹配上，通知就不触发。

## 结论

Spring AOP 失效的绝大多数场景可归到一个根因：**增强织在代理对象这一层**。按失效位置分四类——调用没过代理、代理生成不了、切面没匹配上、跨线程上下文断裂；另附 `@Transactional` 作为 AOP 的一种具体增强，其特有的事务规则失效。

## 机制拆解

### 最核心：同类内部自调用

`A` 类的 `methodA()` 里直接 `this.methodB()`，而 `methodB()` 挂了 `@Transactional` 或自定义通知：外部调 `proxy.methodA()` 时代理只拦到入口的 `methodA`，进入目标对象后 `this.methodB()` 是目标实例自己调自己，绕开代理 → 通知/事务失效。

![自调用绕过代理](./SpringAOP-自调用绕过代理.svg)

图 1　外部调用经代理、通知生效；this 自调用直连目标实例、绕过代理

解法：注入自身代理，或用 `AopContext.currentProxy()`（需 `exposeProxy=true`）。

### 目标对象没被代理（根本不存在代理）

| 场景 | 原因 |
| :-- | :-- |
| 自己 `new` 的对象 | 没经过 Spring IoC，不会被 BeanPostProcessor 包装成代理，AOP 无从介入 |
| 切面类本身没交给容器 | `@Aspect` 类漏 `@Component`，或不在组件扫描路径，切面未注册 |
| 未启用自动代理 | 纯 Spring（非 Boot）未配 `@EnableAspectJAutoProxy` / `<aop:aspectj-autoproxy/>`（Boot 默认已开） |

### 代理生成不了或增强不了（签名受限）

| 场景 | 原因 |
| :-- | :-- |
| 非 public 方法 | JDK 动态代理基于接口只能代理 public；Spring AOP 设计上只支持 public，private/protected/package 不生效 |
| final 方法 / final 类 | CGLIB 靠继承目标类、重写方法织入增强；final 方法不能重写、final 类不能被继承 |
| static 方法、构造方法 | 类级别或实例化阶段，不经过代理对象的实例方法调用，无法拦截 |
| JDK 代理下强转实现类 | 有接口时默认 JDK 代理，代理对象是接口实现而非目标类，强转具体实现类 `ClassCastException`（是报错非静默失效，应面向接口注入） |

### 切面配置问题（代理有，但没匹配上）

| 场景 | 原因 |
| :-- | :-- |
| 切点表达式写错 | 包路径、类/方法名、注解类型、参数匹配不对，切面未命中 |
| 环绕通知忘调 `proceed()` | `@Around` 未调用 `proceedingJoinPoint.proceed()`，目标方法不执行或后续通知不触发 |
| 通知顺序 / 异常被吞 | `@Order` 优先级不当，或前置抛异常、环绕吞异常，影响后续增强 |

### 跨线程（上下文断裂）

| 场景 | 原因 |
| :-- | :-- |
| `@Async` / 新线程内调用 | 新线程里调本类方法属自调用；事务等上下文存在 ThreadLocal，不传递到子线程 |
| 事务方法内开子线程写库 | 子线程连接不归属父事务，父事务回滚时子线程操作不回滚 |

### `@Transactional` 特有失效

严格说是"事务失效"，但根子也在 AOP/代理，常一起问：

- **异常被 `try-catch` 吞掉**：没抛给代理，事务拦截器感知不到，不回滚；
- **默认只回滚 `RuntimeException` 和 `Error`**：受检异常（如 `IOException`）默认不回滚，需 `rollbackFor = Exception.class`；
- **异常类型与 `rollbackFor` / `noRollbackFor` 配置不匹配**；
- **传播行为设为 `NOT_SUPPORTED` / `NEVER` 等**：主动挂起或禁用事务。

## 验证方法

打印 `bean.getClass().getName()`：含 `$$SpringCGLIB$$` 或 `$Proxy` 才是代理对象；若是原始类名说明没被代理。配合 `AopUtils.isAopProxy(bean)` 与 Advisor / 切点日志确认是否命中。

## 相关

- [AOP：原理、代理方式与通知顺序](./AOP-原理与通知顺序.md)：代理生成机制、五种通知顺序与自调用坑
- [AOP 责任链：通知怎么选、异常怎么走](./AOP-责任链-通知怎么选异常怎么走.md)：Around 责任链与 `@Transactional` 触发代理
- [线程上下文：ThreadLocal 与 UserContext](../并发/线程上下文-ThreadLocal与UserContext.md)：跨线程上下文不传递的原因
