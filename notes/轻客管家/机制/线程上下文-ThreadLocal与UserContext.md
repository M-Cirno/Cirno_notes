---
title: "线程上下文：ThreadLocal 与 UserContext"
date: 2026-12-06
description: "静态 ThreadLocal 只是一把钥匙，数据存在各线程自己的 map 里；污染不来自并发，只来自线程复用没清理。DTO 也能隔离，但切面拿不到它。"
categories:
  - "轻客管家项目"
  - "机制"
tags:
  - "Java"
  - "并发"
  - "SpringBoot"
---

# 线程上下文：ThreadLocal 与 UserContext

> 类型：机制讲解
> 日期：2026-12-06
> 一句话：当前操作人这类请求上下文，隔离单位是线程而不是对象；用完必须清抽屉，否则线程池复用会串号。

## 结论

`UserContext` 用两个静态 `ThreadLocal` 存当前登录用户，登录拦截器写入、请求结束清理。它没有创建"上下文对象"，但隔离依然成立——**数据不在 ThreadLocal 对象里，而在每个线程自带的 map 里**。

污染不会来自并发请求，只会来自线程复用：Tomcat 工作线程归还线程池后，下一个请求可能拿到同一线程，抽屉里还留着上一个用户。所以 `afterCompletion` 里的 `clear()` 不是防并发，是防串号。

## 一、机制：钥匙与抽屉

`UserContext` 是静态工具类，静态的 ThreadLocal 实例全局只有一份，但**它只是钥匙**。每个 `Thread` 对象内部自带一张 `ThreadLocalMap`；调用 `set(1001)` 时，发生的是"当前执行这段代码的线程，往自己的 map 里放了一条 钥匙 → 1001"。

于是并发请求落在不同线程上，就是不同抽屉，互不可见；同一把钥匙，一百个线程开出一百个抽屉。这也解释了为什么"没创建对象"不等于"没有隔离"——隔离的载体从来不是 `UserContext`，而是每个线程的 map。

![ThreadLocal 隔离原理](./线程上下文-隔离原理.svg)

图 1　静态 ThreadLocal 是钥匙，数据在各线程自己的 map 里；污染源只有线程复用

## 二、为什么在 Web 请求里成立

Tomcat 加 Spring MVC 的模型是 **thread-per-request**：请求进来从工作线程池取一个线程，从解析请求、拦截器、Controller 到写响应，从头到尾同一个线程。线程池的意义不是多线程接力处理一个请求，而是服务完一个立刻服务下一个——两百个线程能扛住并发两百。

在这个模型下，拦截器写入、业务层读取天然同线程，`UserContext` 成立。失效场景有两个：Servlet 异步或 WebFlux（一个请求的处理会在线程间跳），以及业务代码自己开线程池做并行任务（子线程读不到父线程的抽屉）。

## 三、为什么不用 DTO 传参

DTO 每请求新建，写进去确实能隔离，显式传参本来就是正路。项目仍用 ThreadLocal，原因有三个：

**消费方不在参数链上。** 操作日志切面拦截的是任意 Controller 方法，参数五花八门（登录、分页、提交各不相同），切面不可能从某个统一 DTO 里拿 userId；深层 Service 取"当前操作人"也是同样问题。走 DTO 方案就得全项目每个方法签名多挂一个参数，从 Controller 一路扛到切面——基础设施需求污染业务签名。

**生命周期错位。** DTO 是 Spring MVC 在 Controller 入口做参数绑定时才生成的，而 token 解析发生在拦截器 `preHandle`，比 DTO 构造还早；DTO 里根本没有 userId 的来源。DTO 的身份是接口的数据契约，跟着接口走；ThreadLocal 的身份是运行时上下文容器，跟着线程走。

**Spring 自己走这条路。** `@RequestScope` 与 `RequestContextHolder` 底层就是 ThreadLocal——请求对象绑定在工作线程上。`UserContext` 是官方机制的缩小版，不是偏方。

![DTO 与 ThreadLocal 取用路径](./线程上下文-DTO与ThreadLocal取用路径.svg)

图 2　DTO 是行李要扛过整条链且切面拿不到；ThreadLocal 是环境，任意层伸手即得

## 四、边界与反例

**异步跳线程。** `@Async` 方法里 ThreadLocal 断线，要 TaskDecorator 在提交时快照上下文，或用 TransmittableThreadLocal；DTO 也得显式传参才能进去。跨线程任务里，显式传参反而唯一可靠——参数跟着任务对象走，不依赖线程。

**忘记清理。** 池化线程复用，不清就串号；`clear()` 必须放在 `afterCompletion`，而不是 `postHandle`（异常路径也要执行）。

**虚拟线程。** Java 21 开启虚拟线程后仍是一请求一线程，ThreadLocal 可用，但百万级线程各背一张 map 有内存顾虑；JDK 的继任者是 `ScopedValue`（作用域限定、随代码块失效），新项目可关注。

**拦截器提前返回。** token 为空或非法时 `preHandle` 直接返回 401，此时尚未 `set`，不会留下脏数据；但如果以后在写入之后还有校验分支，失败路径也要清理。

## 五、验证方法

1. 用两个不同 token 交替并发请求，检查操作日志的操作人是否与各自 token 一致；
2. 临时注释 `clear()`，复现串号，确认清理的必要性；
3. 在 `@Async` 方法里读取上下文，确认断线现象，再用 TaskDecorator 修复；
4. 压测后检查线程池线程数稳定，无 `ThreadLocalMap` 膨胀（堆 dump 抽查）。

## 六、相关

- [spring-bean-扫描注入与作用域](./spring-bean-扫描注入与作用域.md)：单例 Bean 为什么必须保持无状态
- [状态管理-后端与Agent差异](../../hm-insurance/机制/状态管理-后端与Agent差异.md)：事实共享、上下文隔离的通用判据
