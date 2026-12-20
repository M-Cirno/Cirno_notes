---
title: "Spring IOC 容器：实例化"
date: 2026-12-09
description: "实例化阶段的四条创建路径、构造器推断规则、两种实例化策略、BeanWrapper 产出，以及不同创建方式对对象初始状态的影响。"
categories:
  - "技术笔记"
  - "IOC容器"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 2
---

# Spring IOC 容器：实例化

> 类型：机制讲解
> 一句话：实例化只负责"把对象造出来"——选创建路径、挑构造器、解析参数、反射调用；它不装配、不初始化，但决定了后面所有阶段有没有东西可操作。

## 结论

实例化阶段内部不是"直接 new"，而是**先决定用什么方式造 → 再决定用哪个构造器 → 再解决构造器参数从哪来 → 最后才真正调构造器**。入口是 `AbstractAutowireCapableBeanFactory.createBeanInstance()`。

![IOC 容器：实例化内部流程](./IOC容器-实例化.svg)

图 1　按配方选创建路径、构造器推断、两种实例化策略、产出 BeanWrapper

这一步只回答"对象在哪"，不回答"对象可不可用"。离开实例化阶段时对象的字段是什么状态，取决于你选了哪种创建方式——但无论哪种，"Spring 负责的那部分注入"（字段上的 `@Autowired`）都还没做。

## 机制拆解

### 按配方选创建路径

容器读 `BeanDefinition`，按三个分支依次判断：

1. 配了 `Supplier`（如编程式注册）→ 直接 `obtainFromSupplier()` 拿对象，**跳过构造器推断**；
2. 配了 `factory-method`（静态工厂或实例工厂方法）→ `instantiateUsingFactoryMethod()`，参数解析逻辑和构造器类似；
3. 都没有 → 走构造器路径，业务 bean 绝大多数属于这种情况。

`@Bean` 方法注册的对象走 factory-method 分支——创建方式已由你写的代码定死，不经过构造器推断。

### 构造器推断：选哪一个、参数从哪来

这是最容易被忽略、坑最多的一步：

- `SmartInstantiationAwareBeanPostProcessor.determineCandidateConstructors()` 先让后置处理器参与候选筛选，`AutowiredAnnotationBeanPostProcessor` 在这里找出标了 `@Autowired` 的构造器——**这是 BPP 在实例化阶段的第一次介入**，比初始化阶段早得多；
- 有 `@Autowired(required=true)` 的构造器 → 直接选它；只有一个构造器 → Spring 4.3 之后直接选，不再要求加 `@Autowired`；
- 多个构造器且都没标注 → 找无参默认构造器；找不到抛 `BeanInstantiationException: No default constructor found`——这是"类里写了两个带参构造器却没写无参构造器"报错的来源。

选定后 `ConstructorResolver.resolveConstructorArguments()` 逐参数按**类型、再按名称**找候选 bean，多个候选靠 `@Primary` / `@Qualifier` 收敛，找不到就递归 `getBean()` 去造。

**关键**：构造器注入（`private final ClueService service`）发生在**实例化阶段**，不是属性填充阶段；`@Autowired` 字段注入才属于 `populateBean()`。

### 两种实例化策略

- **`SimpleInstantiationStrategy`**：`ReflectionUtils.makeAccessible()` + `ctor.newInstance(args)`，普通 bean 全走这里；
- **CGLIB 子类策略**：需要生成子类时启用，典型是 `@Configuration(proxyBeanMethods = true)`——配置类被 CGLIB 增强，配置类里 `@Bean` 方法互相调用时不会 new 出新对象，而是从容器拿同一个单例。这正是 lite / full 模式差异的底层实现。

### 产出：BeanWrapper 包住实例

实例化结束拿到的是 `BeanWrapper`（不是裸对象本身）——它包装实例，提供属性编辑器和类型转换能力，供下一阶段 `populateBean()` 使用。

此时对象的真实状态取决于创建方式：

| 创建方式 | 实例化结束时对象的状态 | Spring 后续还要做什么 |
| :-- | :-- | :-- |
| 无参构造器 + `@Autowired` 字段 | 字段全是 `null` / `0` / `false` | `populateBean` 逐个注入 |
| 构造器注入（单构造器或 `@Autowired` 构造器） | 构造参数在 `new` 之前已解析传入，构造器体执行完，依赖字段已有值 | 只处理类里其余的 `@Autowired` 字段 |
| 构造器体内自己赋值 | 已赋值，与 Spring 无关 | 无 |
| `@Bean` 工厂方法 | 方法体里 `new` + 赋值，返回时可能已经完整 | 后续 BPP 与初始化方法 |
| `Supplier` / `FactoryBean.getObject()` | 状态完全由函数 / 工厂决定 | 同上 |

**区分两个维度**：实例化结束时，"Spring 负责的那部分注入"还没做；但"对象自己的字段有没有值"，取决于创建方式。构造器注入与工厂方法把装配提前到了造对象里，所以看起来"出生即完整"，本质是你自己承担了装配。

## 边界与反例

- **构造器循环依赖无解**：三级缓存要等实例化完成后才能放早期引用，而构造器参数解析发生在实例化还没结束时，闭环打不开，直接抛 `BeanCurrentlyInCreationException`。字段注入的循环依赖才能被三级缓存解决；
- **字段注入的依赖在构造器里一定是 `null`**：构造器执行时 `populateBean` 还没开始；`@PostConstruct` 之所以安全，是因为它在属性填充之后执行；
- **`@Bean` 方法返回对象不经过构造器推断**：创建方式由方法体定死，方法参数由容器注入；
- **`lazy-init = true` 的 bean 不在启动时实例化**：推迟到首次 `getBean()`；单例默认在 `refresh()` 阶段预实例化；
- **工厂方法 / Supplier 是"出生即完整"的捷径**：代价是 Spring 对对象内部结构一无所知——只能管到"这是个对象"，管不到里面装配了什么。

## 验证方法

1. 在构造器第一行打断点，观察调用栈里是否经过 `ConstructorResolver.resolveConstructorArguments()`——确认构造器注入发生在实例化阶段；
2. 写两个带参构造器且都不加 `@Autowired`，启动时观察 `BeanInstantiationException: No default constructor found`；
3. 在构造器里打印一个 `@Autowired` 字段，结果为 `null`；在 `@PostConstruct` 里打印同一个字段，结果已注入；
4. 对 `@Configuration(proxyBeanMethods = true)` 里两个 `@Bean` 方法互调，验证返回的是同一实例；改成 `false` 后验证变成两个对象。

## 相关

- [Spring IOC 容器：四阶段总览](./IOC容器-四阶段总览.md)：本阶段在装配线中的位置
- [Spring IOC 容器：属性填充](./IOC容器-二属性填充.md)：字段注入与构造器注入的阶段差异
- [Spring IOC 容器：进入单例池](./IOC容器-四进入单例池.md)：构造器循环依赖为何救不了
- [Spring 框架模块架构](../SpringBoot/spring框架模块架构.md)：`spring-beans` 模块的职责
