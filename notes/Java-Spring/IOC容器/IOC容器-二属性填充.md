---
title: "Spring IOC 容器：属性填充"
date: 2026-12-10
description: "populateBean 四步流程、四种注入方式与多候选收敛规则、三级缓存解决循环依赖的时序，以及注解位置与解析策略的正交关系。"
categories:
  - "技术笔记"
  - "IOC容器"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 3
top: true
---

# Spring IOC 容器：属性填充

> 类型：机制讲解
> 一句话：对象已经在堆上但依赖字段还空着——属性填充解决三件事：怎么装、装哪个、互相要的时候怎么办。

## 结论

`populateBean()` 把对象从"有壳"变成"依赖就位"，但**不执行初始化代码、不生成代理**。循环依赖能在这个阶段被处理，恰恰因为"塞引用"不需要对象完全就绪——**先给引用、后补初始化**，是这套机制的核心让步。

![属性填充流程](./IOC容器-属性填充.svg)

图 1　populateBean 四步、三种注入方式落点、多候选收敛顺序、产出状态

## 机制拆解

### populateBean 的四步

1. **判断是否跳过**：先问所有 `InstantiationAwareBeanPostProcessor`：`postProcessAfterInstantiation` 返回 `false` 吗？返回 `false` 就整段跳过——给框架和扩展留的"否决权"；
2. **解析依赖**：进入 `postProcessProperties`，`@Autowired` / `@Resource` / `@Value` 在这里被解析；
3. **写入属性**：`applyPropertyValues` 统一写入——XML `<property>`、`BeanDefinition` 显式值、解析出的依赖引用都落到 `BeanWrapper`；
4. **产出**：依赖齐了，但 `@PostConstruct`、`afterPropertiesSet`、AOP 代理都还没发生。

构造器注入在上一阶段就完成了，这个阶段只处理字段和 setter 上的注入；全用构造器注入的类，`populateBean` 几乎什么都不做。

### 注入方式：位置决定方式，注解决定策略

| 标注位置 | 注入方式 | 发生阶段 |
| :-- | :-- | :-- |
| 字段上 | 字段注入（反射直接写 `Field`，不走 setter） | `populateBean` |
| setter 方法上 | setter 注入（调用该方法） | `populateBean` |
| 构造器上 | 构造器注入（解析参数、实例化时传入） | 实例化阶段 |
| 任意普通方法上（`@Autowired` 特有） | 方法注入（容器调用该方法并传入参数） | `populateBean` |

还有两类不走 `populateBean` 但同属"依赖从容器来"：`@Bean` 方法的参数由容器在调用工厂方法时传入；`@Lookup` 让单例每次调用都拿到新的 prototype 实例。

`@Resource` 与 `@Autowired` 的差别在解析语义，不在"是不是字段注入"：

| | `@Autowired` | `@Resource` |
| :-- | :-- | :-- |
| 默认策略 | 按类型（byType） | 按名称（byName，取字段名 / 属性名） |
| 找不到时 | `required=true` 直接报错；可设 `false` 跳过 | 按名称找不到，回退按类型再找 |
| 能否标构造器 | 能 | 不能（JSR-250 的 `@Target` 只有 `FIELD` / `METHOD`） |
| 来源 | Spring 自有 | JSR-250 标准 |

`@Autowired` 写在字段上才是字段注入，换个位置就是另一种注入方式——两者正交。

### 多候选怎么收敛

`resolveDependency` 按类型找候选，然后：

1. **0 个**：`required=true`（`@Autowired` 默认）抛 `NoSuchBeanDefinitionException`；`required=false` 跳过，字段保持 `null`；
2. **1 个**：直接用，不管名字；
3. **多个**：先看 `@Primary`（默认首选），再看 `@Qualifier`（显式点名），再看字段名 / 参数名是否恰好等于 bean 名，再比 `@Priority` / `@Order`；仍不唯一抛 `NoUniqueBeanDefinitionException`。

`@Qualifier` 比名字匹配可靠，名字匹配比"碰巧"可靠——**能用显式限定就别依赖命名巧合**。集合、`Map`、数组是例外：多候选全部注入，这时不报错，是"按类型聚合"。

### 循环依赖：三级缓存时序

![循环依赖三级缓存时序](./IOC容器-循环依赖.svg)

图 2　三张缓存表与 A、B 互相取引用的时序

三张表：

- **`singletonObjects`（一级）**：只放完全就绪的成品，`getBean` 命中直接返回；
- **`earlySingletonObjects`（二级）**：放已被拿走的早期引用，避免反复生成；
- **`singletonFactories`（三级）**：放 `ObjectFactory`，能按需产出早期引用。

时序：A 实例化后**立刻**把"能产出 A 早期引用"的工厂登记到三级缓存（在 `populateBean` 之前，这是整件事成立的前提）→ 填充 A 时发现需要 B，递归 `getBean(B)` → B 实例化、登记自己的工厂 → 填充 B 时发现需要 A，`getSingleton(A)` 命中三级缓存，调用工厂的 `getObject()` 拿到 A 的早期引用（A 需要 AOP 时代理**就在这一刻提前生成**），引用升到二级 → B 完成初始化进一级 → A 拿到 B 的成品，完成自己的初始化，也进一级。

**为什么必须是三级而不是两级**：如果只有二级，所有 bean 在实例化后都要立刻决定"要不要提前生成代理"，否则等循环发生时来不及；但绝大多数 bean 没有循环依赖，提前代理纯属浪费。三级缓存把"生成早期引用"延迟到**真的有人来取**的那一刻，没循环就永远不触发——惰性求值换性能。

## 边界与反例

- **构造器循环依赖无解**：对象还没造出来，没工厂可放；只有字段 / setter 注入的循环依赖能被三级缓存解决；
- **`prototype` 循环依赖无解**：不缓存，每次新建，检测到"创建中"直接失败；
- **`@Async` 会打破一致性**：早期引用是原对象、最终却被包装成代理，第四阶段的检查会拦下（详见 [Spring IOC 容器：进入单例池](./IOC容器-四进入单例池.md)）；
- **Spring Boot 2.6+ 默认禁止循环依赖**（`allow-circular-references=false`），要显式开启才允许这套自解机制生效——项目是 Boot 3，默认禁止；
- **早期引用是半成品**：字段注入的早期引用字段还空着；构造器注入的早期引用其实已完整。

## 验证方法

1. 写两个互相 `@Autowired` 字段依赖的 bean，开启 `allow-circular-references=true`，在两个 `@PostConstruct` 里互打日志，观察启动成功；
2. 把其中一个改成构造器注入，观察 `BeanCurrentlyInCreationException`；
3. 在 `getSingleton` 的三层查找处打断点，观察一级未命中、三级命中后引用升到二级的过程；
4. 同一接口注册两个实现，分别用 `@Primary`、`@Qualifier`、字段名匹配验证收敛顺序；都不加则观察 `NoUniqueBeanDefinitionException`；
5. 注入 `List<Xxx>` 验证多候选全部注入、不报错。

## 相关

- [Spring IOC 容器：四阶段总览](./IOC容器-四阶段总览.md)
- [Spring IOC 容器：实例化](./IOC容器-一实例化.md)：构造器注入为何属于上一阶段
- [Spring IOC 容器：初始化](./IOC容器-三初始化.md)：本阶段只填依赖不跑初始化
- [Spring IOC 容器：进入单例池](./IOC容器-四进入单例池.md)：一致性检查与提前代理
