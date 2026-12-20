---
title: "IOC 容器常见报错速查"
date: 2026-12-10
description: "按四阶段分类的 IOC 容器常见报错：异常类名定位阶段、现象根因排查入口、容易记混的几条。"
categories:
  - "技术笔记"
  - "IOC容器"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 6
---

# IOC 容器常见报错速查

> 类型：速查清单
> 一句话：出问题时先扫本篇定位阶段，再跳五篇深度笔记看机制。

## 怎么用

**通用第一步：先定阶段，再看栈。**

报错信息里**异常类名**就是阶段坐标：`BeanInstantiationException` 一定在实例化；`NoSuchBeanDefinitionException` / `NoUniqueBeanDefinitionException` 一定在属性填充；`BeanCreationException` 包装的往往是初始化方法抛的；`BeanCurrentlyInCreationException` 要看消息文本区分是构造器循环还是引用不一致。定完阶段，再看报错栈里**第一个属于你项目的帧**——它直接告诉你是哪个类、哪个方法触发的。

![IOC 容器常见报错速查](./IOC容器-常见报错速查.svg)

图 1　按实例化、属性填充、初始化、进入单例池四阶段分类，每条给出现象、根因与排查入口

## 速查表

### ① 实例化阶段：对象还没造出来

1. **`BeanInstantiationException: No default constructor found`**：类里写了两个带参构造器、都没标 `@Autowired`、又没有无参构造器。Spring 推断候选时找不到默认构造器，直接抛。修法是给其中一个加 `@Autowired`，或补无参构造器。注意 Spring 4.3+ 的"单构造器自动选"只适用于**只有一个构造器**的情况，两个就不行；
2. **构造器循环依赖 `BeanCurrentlyInCreationException`**：A 的构造器参数要 B，B 的构造器参数要 A。三级缓存要等实例化**完成**才能登记工厂，而构造器参数解析发生在实例化还没结束时——闭环打不开。修法只能拆依赖：把其中一个改成字段注入（让它走属性填充阶段，能享受三级缓存），或者抽中间层。**不要**试图靠开关解决，这个开关救不了构造器循环；
3. **构造器里 `@Autowired` 字段是 null**（静默不对，不是报错）：字段注入属于 `populateBean`，构造器执行时它还没发生。在构造器里用那个字段，结果就是 NPE 或用 null 值。修法是把依赖挪到构造参数上。

详细机制见 [IOC容器-一实例化](./IOC容器-一实例化.md)。

### ② 属性填充阶段：依赖找不到或选不出

1. **`NoSuchBeanDefinitionException`**：按类型找不到候选 bean。先确认那个 bean 是否真的被注册（有没有 `@Component` / `@Bean`、包有没有被扫描到），再看是不是 profile / 条件注解把它排除了。如果依赖本来就是可选的，加 `@Autowired(required = false)`；
2. **`NoUniqueBeanDefinitionException`**：同类型有多个实现，Spring 收敛不出来。按顺序加限定：`@Primary`（默认首选）→ `@Qualifier("beanName")`（显式点名）→ 字段名/参数名恰好等于 bean 名。别靠最后一条碰运气——改个字段名注入结果就变了；
3. **循环依赖启动失败（Boot 2.6+）**：字段注入的循环依赖本来能被三级缓存解决，但 Spring Boot 2.6 起默认 `spring.main.allow-circular-references=false`，容器直接拒绝。报错明确提示 "Turn on allow-circular-references"——但**先别急着开**，循环依赖本身是设计问题，能拆就拆。

详细机制见 [IOC容器-二属性填充](./IOC容器-二属性填充.md)。

### ③ 初始化阶段：你的代码和代理出问题

1. **`@Transactional` 不生效**（最常问）：三种原因按概率排序——① **自调用**，同一个类里 `a()` 调 `this.b()`，没经过代理；② **私有方法 / final 方法**，代理无法增强；③ 在 `@PostConstruct` 或 `initMethod` 里调用，那时 BPP 后置还没执行、代理不存在。确认方法：在方法里打印 `this.getClass().getName()`，输出原始类名而不是 `$Proxy` / `$$SpringCGLIB`，就是不生效；
2. **`@PostConstruct` 完全不执行**：Boot 3 / Spring 6 用 `jakarta.annotation.PostConstruct`，引了老的 `javax.annotation.PostConstruct` 会**静默不执行**——不报错、不警告，方法就像不存在。先看 import；
3. **`BeanCreationException` 导致启动中断**：初始化方法（`@PostConstruct` / `afterPropertiesSet` / `initMethod`）里抛了异常。Spring 不吞它，整个容器启动失败——刻意设计，让"依赖没就绪"在启动时暴露而不是运行时。看报错栈的 `Caused by` 最后一节，通常是配置校验或连接池建立失败。

详细机制见 [IOC容器-三初始化](./IOC容器-三初始化.md)。

### ④ 进入单例池：引用不一致或生命周期误解

1. **"Bean 被注入时是原始对象，最终却被包装了"**：`BeanCurrentlyInCreationException` 的另一种形态。循环依赖里 B 拿到了 A 的早期引用，而 A 走完后三步被包装成代理——两边对不上，容器拒绝交付。最常见组合是 `@Async` + 循环依赖：AsyncBPP 没有 `getEarlyBeanReference` 能力，早期引用只能是裸对象。解法是拆循环依赖或把 `@Async` 挪到另一个 bean。`allowRawInjectionDespiteWrapping=true` 能绕过检查，但 B 手里的裸对象异步永远不生效——别用；
2. **prototype 的 `@PreDestroy` 不执行**：不是 bug。prototype 不进单例池，容器创建完就撒手，不跟踪、不销毁。需要释放资源就自己在使用后调，或改用 singleton + 代理；
3. **注入的对象不是你 `new` 出来的那个类**：打印 `getClass()` 看到 `$Proxy` 或 `$$SpringCGLIB$$`，说明拿到的是 AOP 代理——事务、日志、`@Async` 都靠它，这是正常的。

详细机制见 [IOC容器-四进入单例池](./IOC容器-四进入单例池.md)。

## 容易记混的几条

- `@PostConstruct` 属于 BPP 前置（第②步），不是 `init-method`（第③步）——两者都叫"初始化"，但层级不同；
- `@Resource` 不能标构造器（JSR-250 的 `@Target` 只有 `FIELD` / `METHOD`），`@Autowired` 能；
- 注解本身不是"注入方式"，标注位置才是——`@Autowired` 写在字段上是字段注入，写在构造器上是构造器注入，后者没有三级缓存保护；
- 构造器注入的对象一出生就完整，字段注入的要等 `populateBean`——同一个循环依赖，前者无解、后者能解；
- 默认"启动时就创建"singleton，`@Lazy` 才推迟到首次 `getBean()`——不是"需要时再获取"。

## 报错对应动作

| 报错 / 现象 | 第一动作 |
| :-- | :-- |
| `BeanInstantiationException: No default constructor found` | 检查构造器数量与 `@Autowired` 标注 |
| `BeanCurrentlyInCreationException`（构造器循环文本） | 把其中一处构造器注入改成字段注入，或抽中间层 |
| `NoSuchBeanDefinitionException` | 确认 bean 是否被注册/扫描；可选依赖加 `required=false` |
| `NoUniqueBeanDefinitionException` | 加 `@Primary` 或 `@Qualifier` 收敛 |
| 循环依赖启动失败（Boot 2.6+） | 先拆依赖，别急着开 `allow-circular-references` |
| `@Transactional` 不生效 | 打印 `this.getClass().getName()` 看是否被代理；排查自调用/final/私有方法 |
| `@PostConstruct` 不执行 | 检查 import 是否为 `jakarta.annotation` |
| `BeanCreationException` 启动中断 | 看 `Caused by` 最后一节，通常是初始化方法里的配置校验/连接失败 |
| "Bean 被注入时是原始对象，最终却被包装了" | 拆 `@Async` 与循环依赖的组合，别开 `allowRawInjectionDespiteWrapping` |
| prototype 的 `@PreDestroy` 不执行 | 正常现象，prototype 不进池、容器不跟踪 |

## 相关

- [IOC 容器四阶段总览](./IOC容器-四阶段总览.md)
- [IOC 容器：实例化](./IOC容器-一实例化.md)
- [IOC 容器：属性填充](./IOC容器-二属性填充.md)
- [IOC 容器：初始化](./IOC容器-三初始化.md)
- [IOC 容器：进入单例池](./IOC容器-四进入单例池.md)
- [IOC 容器：三级缓存与提前代理深挖](./IOC容器-三级缓存与提前代理深挖.md)
