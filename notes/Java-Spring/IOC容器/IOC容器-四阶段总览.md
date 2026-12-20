---
title: "Spring IOC 容器：四阶段总览"
date: 2026-12-09
description: "从 BeanDefinition 到单例池的四阶段装配线：实例化、属性填充、初始化、进入单例池；每阶段的对象状态与不可换序的原因。"
categories:
  - "技术笔记"
  - "IOC容器"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 1
top: true
---

# Spring IOC 容器：四阶段总览

> 类型：机制讲解
> 一句话：容器把一张配方变成可用对象的过程分四步——造壳、填依赖、初始化、入池；每一步回答一个不同的问题。

## 结论

Spring 容器创建 Bean 的过程是一条四工位的装配线：**实例化 → 属性填充 → 初始化 → 进入单例池**。起点不是对象，是 `BeanDefinition`（配方）——记着类名、构造器、作用域、依赖、初始化方法。

![IOC 容器四阶段流程](./IOC容器-四阶段流程.svg)

图 1　四阶段逐步成型：实例化 → 属性填充 → 初始化 → 进入单例池

四个阶段各自回答一个问题，顺序由依赖关系锁死：

| 阶段 | 输入 → 输出 | 解决什么 |
| :-- | :-- | :-- |
| ① 实例化 | BeanDefinition → 裸对象 | 对象在哪、用哪个构造器造 |
| ② 属性填充 | 裸对象 → 依赖就位的对象 | 依赖从哪来、选哪个、怎么塞 |
| ③ 初始化 | 依赖就位 → 可交付对象 | 你的初始化代码与代理何时生效 |
| ④ 进入单例池 | 可交付对象 → 成品 | 怎么被全容器复用、生命周期谁管 |

**为什么顺序不能换**：本质是"对象从不完整到可用的递进"——没有壳就没法注入 → 没注入完就不能跑依赖逻辑 → 初始化没跑完就不能暴露给别的 bean → 没完全就绪就不能进池被复用。

## 机制拆解

### 入口：谁触发了这条装配线

`refresh()` 里的 `finishBeanFactoryInitialization()` 遍历所有 singleton 的 BeanDefinition，逐个调 `getBean()`。默认非懒加载的单例在容器刷新阶段就被全部创建——所以"容器启动完"意味着这批对象已经走完四阶段、进了单例池。

### ① 实例化：先造一个能装东西的壳

容器看配方决定怎么 `new`：有 `Supplier` 用 `Supplier`；有 `factory-method` 就调工厂方法；都不满足就推断构造器——被 `@Autowired` 标记的优先，剩下的按参数个数和类型挑，然后反射 `instantiateClass`。

这一步结束时对象的字段状态**取决于创建方式**：无参构造器 + 字段注入时全是默认值；构造器注入、工厂方法、Supplier 则可能在 new 的那一刻就已带值。"造出来"和"装配好"是两个维度——构造器注入与工厂方法把"装配"提前到了"造"里，所以看起来出生即完整，本质是你自己承担了装配。详见 [Spring IOC 容器：实例化](./IOC容器-一实例化.md)。

### ② 属性填充：把依赖塞进壳里

`populateBean()` 先给后置处理器插手机会（`postProcessAfterInstantiation` 返回 `false` 可整段跳过），然后 `AutowiredAnnotationBeanPostProcessor` / `CommonAnnotationBeanPostProcessor` 扫描 `@Autowired` / `@Resource` / `@Value`，按类型找候选、多候选按 `@Primary` / `@Qualifier` / 参数名收敛，找到后**递归调 `getBean()`** 造依赖——这条递归链正是循环依赖的来源。

打破闭环靠三级缓存：实例化完成后先把"能拿到早期引用"的工厂放进 `singletonFactories`，别的 bean 还没造完也能拿到引用。离开这阶段时依赖齐了，但初始化代码一行没跑。详见 [Spring IOC 容器：属性填充](./IOC容器-二属性填充.md)。

### ③ 初始化：你的代码和代理都在这里生效

`initializeBean()` 内部四小步：

1. **Aware 回调**：`BeanNameAware`、`BeanFactoryAware`、`ApplicationContextAware` 把容器信息回灌；
2. **后置处理器前置**：`applyBeanPostProcessorsBeforeInitialization`——`@PostConstruct` 是 `CommonAnnotationBeanPostProcessor` 在这一步调用的，**不属于 init-method**；
3. **初始化方法**：`InitializingBean.afterPropertiesSet()` 与配方里的 `init-method`；
4. **后置处理器后置**：`applyBeanPostProcessorsAfterInitialization`——**AOP 代理在这一步生成**，`AbstractAutoProxyCreator` 用 JDK 动态代理或 CGLIB 把原对象包起来。

从第 4 小步开始，容器里已经不是你 `new` 的那个对象，而是代理对象；事务、操作日志都是这一层贴上去的。详见 [Spring IOC 容器：初始化](./IOC容器-三初始化.md)。

### ④ 进入单例池：完全就绪才允许被长期复用

调 `addSingleton(beanName, bean)` 放进 `singletonObjects`（一级缓存），同时从二级 `earlySingletonObjects`、三级 `singletonFactories` 移除，并登记销毁回调。此后任何 `getBean()` 或注入命中一级缓存直接返回同一引用——这就是"单例只造一次"的实现。入池前还有一道一致性检查：早期引用与最终对象必须一致，否则抛 `BeanCurrentlyInCreationException`。详见 [Spring IOC 容器：进入单例池](./IOC容器-四进入单例池.md)。

### 并发与销毁

`getSingleton()` 对一级缓存加锁，配合 `singletonsCurrentlyInCreation` 集合，保证同一 bean 不被两个线程各造一次。单例的 `@PreDestroy` / `destroy-method` 只在容器关闭时按注册顺序倒序执行；`prototype` 不进池，每次 `getBean()` 重走四阶段，也不触发销毁回调。

## 边界与反例

- **`prototype` 只走前三阶段**：不进单例池，容器创建后不再跟踪，所以 prototype 的 `@PreDestroy` 永远不会触发；
- **`@Lazy` 单例不在启动时走四阶段**：推迟到首次 `getBean()`，之后照常进池；
- **构造器注入的循环依赖无解**：三级缓存要等实例化完成后才能放早期引用，而构造器参数解析发生在实例化还没结束时，闭环打不开；
- **`@Async` + 循环依赖可能失败**：早期引用是原对象、最终却被包装成代理，一致性检查拦下；事务代理则因为能提前生成而不受影响；
- **Boot 2.6+ 默认禁止循环依赖**（`allow-circular-references=false`），要显式开启这套自解机制才生效。

## 验证方法

1. 在四个阶段各打一个断点或日志：`createBeanInstance` / `populateBean` / `initializeBean` / `addSingleton`，观察同一个 bean 依次经过；
2. 写一个 `@PostConstruct` 方法打印 `this.getClass()`——注意此时通常还是原始类，不是 `$Proxy`；
3. 在两个互相依赖的 bean 的构造器里打日志，开启/关闭 `allow-circular-references` 对比异常栈；
4. 用 `context.getBean("xxx") == context.getBean("xxx")` 验证单例复用；对 prototype 验证结果为 `false`。

## 相关

- [Spring 框架模块架构](../SpringBoot/spring框架模块架构.md)：四个阶段在 `spring-beans` / `spring-context` 模块中的位置
- [Spring IOC 容器：实例化](./IOC容器-一实例化.md)
- [Spring IOC 容器：属性填充](./IOC容器-二属性填充.md)
- [Spring IOC 容器：初始化](./IOC容器-三初始化.md)
- [Spring IOC 容器：进入单例池](./IOC容器-四进入单例池.md)
