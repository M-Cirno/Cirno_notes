---
title: "AOP：原理、代理方式与通知顺序"
date: 2026-12-10
description: "AOP 解决横切关注点：五个术语、JDK 与 CGLIB 代理、五种通知顺序、完整切面示例与自调用坑。"
categories:
  - "技术笔记"
  - "AOP"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 7
top: true
---

# AOP：原理、代理方式与通知顺序

> 类型：机制讲解
> 一句话：AOP = 代理模式（谁来执行）+ 切点通知（增强什么、在哪增强）+ 织入时机（IOC 第三阶段）。

## 结论

AOP 不是新技术，就是**代理模式 + 一套"在哪里、做什么"的描述规则**。它解决的是横切关注点：事务、日志、权限、幂等、限流这类代码，每个业务方法都要写、和业务逻辑无关、散落在各处。散落的代价是三重的：改一处日志格式要动所有方法、忘写一个方法就漏掉、业务代码被基础设施代码淹没。AOP 把这些代码收进一个切面类，业务方法一个字不用改。

它和 IOC 是同一件事的两面：**IOC 负责把 bean 造出来，AOP 负责在 bean 交付前给它套一层代理**。套代理的时机就是 IOC 第三阶段 BPP 后置，`AbstractAutoProxyCreator` 遍历所有 bean 做切点匹配——这就是为什么"注入的 bean 不是 new 出来的那个类"。

## 机制拆解

### 五个术语，两个问题

AOP 术语多，但只回答两个问题：**在哪些方法上**（切点 Pointcut：`execution(...)` 或 `@annotation(...)`）、**做什么**（通知 Advice：Before / Around / After 等）。剩下三个是配角：

- **连接点 Joinpoint**：所有"能被增强的位置"，Spring AOP 里就是每个方法执行——它是**候选池**，切点是从里面**选中的那些**。理论上面调用、异常抛出、字段读写都能是连接点，但 Spring 只支持方法级，这是它和 AspectJ 的差别（AspectJ 编译期织入能增强字段、构造器；Spring 运行期代理只能方法）；
- **切面 Aspect**：切点 + 通知打包成一个类，就是 `@Aspect` 注解的那个类；
- **织入 Weaving**：把切面应用到目标、生成代理的动作——在 Spring 里就是 IOC 第三阶段的一次遍历。

![AOP 核心概念关系](./AOP-核心概念关系.svg)

图 1　连接点是候选、切点是选中、通知是动作、切面是打包、织入是造代理

记忆口诀：从候选里选中一些点，在点上插动作，然后造个代理让动作生效。

### 代理怎么造：JDK 还是 CGLIB

核心差别一句话：**JDK 造"兄弟"（实现同一接口的实现类），CGLIB 造"儿子"（目标的子类）**。

| | JDK 动态代理 | CGLIB 子类代理 |
| :-- | :-- | :-- |
| 原理 | 代理类实现目标接口 | 代理类继承目标类、覆盖方法 |
| 前提 | 目标必须 implements 接口 | 目标不能是 final、方法不能是 final/private |
| 注入类型 | 只能按接口注入 | 接口或具体类都行 |
| Spring Boot 默认 | 需设 `spring.aop.proxy-target-class=false` | **默认就是它**（2.x 起） |

![JDK 与 CGLIB 代理对比](./AOP-JDK与CGLIB.svg)

图 2　JDK 生成兄弟实现类、CGLIB 生成子类；Boot 3 默认 CGLIB

实务影响：

- CGLIB 代理下注入用具体类或接口都行；JDK 代理下只能用接口类型，且无法调用实现类特有方法；
- 强制 CGLIB 的场景：目标类没实现接口、要调用实现类特有方法、循环依赖里需要提前产代理；
- **final 类 / final 方法 / private 方法不能被增强**——CGLIB 靠继承 + 覆盖，final 不能继承或覆盖，private 子类看不见。自调用（`this.xxx()`）同理是绕过代理。

排查时打印 `this.getClass().getName()`：`$$SpringCGLIB$$` 是 CGLIB 代理，`$Proxy` 是 JDK 代理，原始类名说明压根没被代理。

**和 IOC 的呼应**：循环依赖里提前产代理靠 CGLIB 这条路径——`getEarlyBeanReference` 能提前生成代理的前提是能造出子类。所以 final 类不只是"事务不生效"，它在循环依赖场景下还会让一致性检查直接失败。

### 通知顺序：Around 是外壳

五种通知里，**`@Around` 是唯一能控制目标方法是否执行的**——它有 `ProceedingJoinPoint.proceed()`，调了才往下走，不调就拦住了。其他四种都是被动插入：Before 在前、AfterReturning/AfterThrowing 按结果分支、After 在 finally。

**正常路径**：Around 前半 → Before → 目标方法 → AfterReturning → After → Around 后半。

**异常路径**：AfterReturning 换成 AfterThrowing，After 照常执行。

![通知执行顺序](./AOP-通知执行顺序.svg)

图 3　正常与异常两条路径、Around 的包裹关系、多切面 @Order 顺序

**两个高频坑**：

1. **手写 `@Around` 时 catch 掉异常不重抛**——事务拦截器在更外层等异常信号，吞了异常等于告诉它"一切正常"，该回滚时不回滚。所以 Around 里要么不 catch，要么 catch 后 `throw` 出去；
2. **多个切面顺序用 `@Order`**：数值越小越靠外，像洋葱——先进入也最后退出。想让日志包住事务（日志能看到事务提交后的结果），就给日志更小的 Order。

### 完整切面示例

把上面的串起来，这是项目里写操作日志的标准形态：

```java
@Aspect
@Component
@Order(2)                          // 比事务(Order 1)靠内，日志在事务内记录
public class OperateLogAspect {

    @Pointcut("@annotation(op)")   // 在哪些方法上：标了 @OperateLog 的
    public void pointcut(OperateLog op) {}

    @Around("pointcut(op)")        // 做什么：环绕增强
    public Object around(ProceedingJoinPoint pjp, OperateLog op) throws Throwable {
        String user = SecurityUtil.userId();
        long start = System.currentTimeMillis();
        try {
            Object result = pjp.proceed();   // 必须调用，否则目标方法不执行
            log.info("操作={} 用户={} 耗时={}ms 结果=成功",
                     op.value(), user, System.currentTimeMillis() - start);
            return result;                   // 返回值原样传回，不篡改
        } catch (Throwable t) {
            log.warn("操作={} 用户={} 失败", op.value(), user, t);
            throw t;                         // 必须重抛，否则事务不回滚
        }
    }
}
```

三条关键点：`proceed()` 必须调、返回值原样传、异常必须重抛。守住这三条，切面基本不会把业务搞坏。

## 边界与反例

**自调用不生效**：代理是**另一个对象**（子类或兄弟），调用方拿到的是代理；类内部的 `this.xxx()` 调的是**目标对象自己**，不经过代理，切面拦不到。

对应到 IOC 阶段，`@PostConstruct` 里调本类事务方法不生效，根因不同——那时 BPP 后置还没执行、代理还不存在，`this` 就是裸对象。两种"不生效"要分清：自调用是代理存在但被绕过，`@PostConstruct` 是代理还不存在。

解法：把方法挪到另一个 bean（通过注入调用，走代理）、或注入自己的代理（`@Lazy` 避免循环依赖）、或用 `AopContext.currentProxy()`（需暴露代理，不推荐）。

## 验证方法

1. 在方法里打印 `this.getClass().getName()`，看是原始类名还是 `$Proxy` / `$$SpringCGLIB$$`——判断是否被代理；
2. 写两个切面分别标 `@Order(1)` / `@Order(2)`，打日志观察进入和退出的嵌套顺序；
3. 在 `@Around` 里 catch 异常不重抛，观察事务是否还回滚；
4. 把类标 `final` 或方法标 `private`，观察通知是否失效。

## 相关

- [IOC 容器四阶段总览](../IOC容器/IOC容器-四阶段总览.md)：AOP 织入发生在第三阶段 BPP 后置
- [IOC 容器：初始化](../IOC容器/IOC容器-三初始化.md)：代理生成的时机
- [IOC 容器：进入单例池](../IOC容器/IOC容器-四进入单例池.md)：提前代理与一致性检查
- [回调：框架扩展点与三层调用链](../认证与扩展/回调-框架扩展点与三层调用链.md)：BPP 作为扩展点
- [Spring AOP 失效场景与原因](./AOP-失效场景与原因.md)：自调用、无代理、签名受限、切点未匹配等全部失效场景
