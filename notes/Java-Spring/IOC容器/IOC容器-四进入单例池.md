---
title: "Spring IOC 容器：进入单例池"
date: 2026-12-10
description: "addSingleton 的五件事、后续 getBean 的缓存命中、入池前一致性检查、提前代理避免早期引用不一致的机制与三种分支对照。"
categories:
  - "技术笔记"
  - "IOC容器"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 5
---

# Spring IOC 容器：进入单例池

> 类型：机制讲解
> 一句话：前三个阶段解决"怎么造出能用的对象"，第四阶段解决"怎么让它被全容器复用且生命周期可控"——入池前还有一道一致性检查兜底。

## 结论

`initializeBean()` 返回后，`doCreateBean()` 把最终对象交给 `addSingleton(beanName, bean)`。它在 `DefaultSingletonBeanRegistry` 里**整体包在 `synchronized(singletonObjects)` 中一次做完五件事**：放入一级缓存、清二三级缓存、记录注册顺序、登记销毁回调。

![IOC 容器：入池动作](./IOC容器-入池.svg)

图 1　addSingleton 的五件事、后续 getBean 查缓存、三类不进池的对象

但入池前还有一道**隐藏关卡**：如果这个 bean 曾暴露过早期引用，Spring 必须确认早期引用与最终对象是同一个，否则抛 `BeanCurrentlyInCreationException`。真正"避免不一致"的动作**不在第四阶段**，而在第二阶段（提前产代理）和第三阶段（避免重复代理）就完成了。

## 机制拆解

### 入池动作：一个加锁的原子操作

1. **成品放入 `singletonObjects`**——一级缓存，之后所有取用命中这里；
2. **清 `earlySingletonObjects`**——二级缓存的早期引用不再需要；
3. **清 `singletonFactories`**——三级缓存的工厂不再需要；
4. **`registeredSingletons` 记名**——记录注册顺序，容器关闭时**倒序销毁**（先创建的后销毁，符合依赖关系）；
5. **登记销毁回调**——`registerDisposableBeanIfNecessary` 把 `@PreDestroy` / `DisposableBean.destroy()` / `destroyMethod` 包装成 `DisposableBeanAdapter` 存进 `disposableBeans`。

**为什么加锁**：并发下两个线程同时 `getBean` 同一个名字，`synchronized` + `singletonsCurrentlyInCreation` 保证只有一个线程真正走四阶段，另一个等待或从缓存拿。没有这层锁，单例就不"单"了。

**后续取用走捷径**：`doGetBean()` 第一步 `getSingleton(beanName, true)` 查缓存，命中直接返回、四阶段一步不走。这就是"单例只造一次"的全部实现——不是判断"造过了吗"，而是**一级缓存命中率极高，绝大多数取用根本进不了创建流程**。未命中且不在创建中 → 走完整四阶段；创建中 → 查二、三级缓存拿早期引用。

### 入池前的隐藏关卡：一致性检查

![一致性检查](./IOC容器-一致性检查.svg)

图 2　早期引用与最终对象不一致就抛异常；@Transactional 提前一致，@Async 不提前所以报错

回到 `doCreateBean()`：如果之前发生过循环依赖，`getSingleton(beanName, false)` 会取出早期半成品引用，Spring 在此比较：

- **早期引用 == 最终对象**（`exposedObject == bean`）→ 把早期引用记为最终 bean；
- **早期引用 ≠ 最终对象，且这个类有依赖者** → 抛 `BeanCurrentlyInCreationException`：**"Bean 被注入时是原始对象，最终却被包装了"**。

**为什么必须检查**：B 在循环依赖里拿到 A 的裸对象，而 A 走完后三步被代理包装——B 攥着过期引用，事务 / 异步注解全不生效，运行时极难排查。不如启动时直接炸。

### "避免不一致"实际发生在第二、三阶段

![提前代理](./IOC容器-提前代理.svg)

图 3　三级缓存放的是"能产代理的工厂"；getEarlyBeanReference 提前生成代理；第三阶段避免重复

**关键设计：三级缓存放的不是裸对象，是工厂**。`addSingletonFactory()` 存的是 `() -> getEarlyBeanReference(beanName, mbd, bean)`。如果直接存裸对象，B 拿到的永远是裸对象、没救；存工厂，B 来取的那一刻容器有机会说"先问一圈有没有处理器想包它"。

**第二阶段——`getEarlyBeanReference()` 提前生成代理**：内部遍历所有 `SmartInstantiationAwareBeanPostProcessor`，其中 `AbstractAutoProxyCreator` 在这里同样执行 `wrapIfNecessary()` 判断并生成代理；同时把 A 记进 `earlyProxyReferences`（存的是**原始 bean**），意思是"这个 bean 我已提前代理过，后面别再包"。所以 B 在循环依赖里拿到的就是代理，事务注解从这一刻生效。

**第三阶段收尾——避免重复代理并认领**：`AbstractAutoProxyCreator.postProcessAfterInitialization()` 的实际逻辑：

```java
Object cacheKey = getCacheKey(bean.getClass(), beanName);
if (this.earlyProxyReferences.remove(cacheKey) != bean) {
    return wrapIfNecessary(bean, beanName, cacheKey);  // 二阶段没做过 → 这里才包装
}
return bean;  // 二阶段已提前代理 → 跳过，不生成第二个
```

传进来的仍是**原始对象**（不是代理），返回的也是原始对象；真正让它变成代理的是 `doCreateBean` 末尾：`exposedObject == bean` → `exposedObject = earlySingletonReference`（二阶段产出的代理）。于是最终入池的就是 B 手上那个代理。

**B 的字段从头到尾没被改过**：依赖注入是一次性反射写入，写进去的是代理 P，之后没有任何"把新代理塞回 B"的动作；Spring 改的是自己这边的 `exposedObject` 变量，让它和 B 手里的对齐。

### 三种分支对照

![三种分支](./IOC容器-三种分支.svg)

图 4　常规 / 循环依赖+AOP / 循环依赖+@Async 三条路径下代理生成时机与最终入池对象

| 分支 | 阶段二 | 阶段三 | 最终入池 |
| :-- | :-- | :-- | :-- |
| 常规 bean（绝大多数） | 工厂入三级缓存但无人取，未触发 | BPP 后置生成代理 | 阶段三生成的代理；`earlySingletonReference` 为 null，末尾不替换 |
| 循环依赖 + AOP | `getEarlyBeanReference` 提前生成代理 P，B 拿到 P | 查 `earlyProxyReferences` → 跳过重复；`exposedObject` 仍是原对象 | 末尾替换为 P；入池的是 P，B 手里也是 P——同一对象 |
| 循环依赖 + `@Async` | AsyncBPP 不参与，B 拿到裸对象 | 才包装异步代理 | `exposedObject`（代理）≠ bean 且有依赖者 → 一致性检查抛异常 |

**早期引用能不能当最终对象用，取决于产它的那个 BPP 有没有"提前代理"能力**——这是 `SmartInstantiationAwareBeanPostProcessor` 才有的能力，普通 `BeanPostProcessor` 没有。

## 边界与反例

- **`prototype` 不进池**：每次 `getBean` 新建，容器既不缓存也不调销毁回调——prototype 的 `@PreDestroy` 永远不触发；
- **`@Lazy` 单例不是不进池**：推迟到首次 `getBean()` 才走四阶段，之后照常进池；
- **request / session 作用域**：存在各自 scope 对象里，不进全局池；
- **构造器循环依赖无解**：对象还没造出来，没工厂可放，直接 `BeanCurrentlyInCreationException`；
- **`@Async` + 循环依赖会启动失败**：AsyncAnnotationBPP 只在后置包装、没有提前代理能力；解法是拆掉循环依赖（抽中间层 / 事件解耦）、把 `@Async` 挪到另一个 bean、或用 `ApplicationRunner` 延迟调用；
- **`allowRawInjectionDespiteWrapping=true` 是后门**：能关掉检查，但 B 拿到裸对象、异步静默失效——拿运行期正确性换启动成功，不推荐。

## 验证方法

1. 用 `context.getBean("xxx") == context.getBean("xxx")` 验证单例复用；对 prototype 验证结果为 `false`；
2. 写两个互相 `@Autowired` 字段依赖且带 `@Transactional` 的 bean，开启 `allow-circular-references=true`，验证启动成功且两边拿到同一代理；
3. 把其中一个的事务换成 `@Async`，观察 `BeanCurrentlyInCreationException` 及"最终却被包装"的报错文本；
4. 注册一个带 `@PreDestroy` / `destroyMethod` 的 bean，关闭容器时验证销毁顺序与注册顺序相反；
5. 在 `addSingleton` 处打断点，观察一、二、三级缓存的同时变化。

## 相关

- [Spring IOC 容器：四阶段总览](./IOC容器-四阶段总览.md)：本阶段在装配线中的位置
- [Spring IOC 容器：实例化](./IOC容器-一实例化.md)：构造器循环依赖为何从一开始就没救
- [Spring IOC 容器：属性填充](./IOC容器-二属性填充.md)：三级缓存的来龙去脉
- [Spring IOC 容器：初始化](./IOC容器-三初始化.md)：BPP 后置如何生成代理
