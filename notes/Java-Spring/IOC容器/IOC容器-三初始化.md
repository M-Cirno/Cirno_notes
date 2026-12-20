---
title: "Spring IOC 容器：初始化"
date: 2026-12-10
description: "initializeBean 四步、手写与框架的差别、真实业务场景三环节代码、@Bean 与 @Component 辨析，以及广义初始化阶段与狭义初始化方法的区分。"
categories:
  - "技术笔记"
  - "IOC容器"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
sidebarSort: 4
---

# Spring IOC 容器：初始化

> 类型：机制讲解
> 一句话：初始化阶段不改变对象的数据，只改变对象的可用性——Aware 回灌信息、BPP 前置修整对象、初始化方法跑业务逻辑、BPP 后置包装成代理。

## 结论

初始化阶段是 `initializeBean()` 整体，包含四步：**Aware 回调 → BPP 前置 → 初始化方法 → BPP 后置**。四步按依赖关系排列，顺序不能换——分的不是步骤，是**扩展点的语义边界**。

![初始化四步](./IOC容器-初始化四步.svg)

图 1　四步按依赖关系排列：Aware 回灌 → BPP 前置改对象 → 初始化方法 → BPP 后置包装成代理

**必须先厘清一个术语**：广义的"初始化阶段"＝ `initializeBean()` 整个方法（四步全是）；狭义的"初始化方法"＝ 第③步 `invokeInitMethods()`，只包括 `InitializingBean.afterPropertiesSet()` 和 `initMethod`。`@PostConstruct` 在第②步 BPP 前置，属于初始化阶段但不属于初始化方法。

## 机制拆解

### 四步各自解决什么

| 步骤 | 要解决的问题 | 为什么必须在这个位置 |
| :-- | :-- | :-- |
| ① Aware 回调 | 对象要知道"我在哪个容器、我叫什么" | 依赖已装好、对象已存在，才有"我"可回灌 |
| ② BPP 前置 | 允许扩展在**原对象**上做修改、校验 | 必须在业务初始化前，否则校验的是半成品 |
| ③ 初始化方法 | 执行业务自己的启动逻辑 | 必须在依赖齐、对象被修正后，否则用不了依赖 |
| ④ BPP 后置 | 把对象**替换**成代理 | 必须最后，代理要包住"已完成初始化"的对象 |

**① Aware 回调**：`BeanNameAware`、`BeanFactoryAware`、`ApplicationContextAware`、`EnvironmentAware`——对象主动索要容器能力，代价是与容器耦合。能用注入拿到的能力（如 `ApplicationEventPublisher`、`Environment`），就别实现 Aware。主要出现在框架 / 中间件代码里。

**② BPP 前置**：`@PostConstruct` 在这里执行（由 `CommonAnnotationBeanPostProcessor` 调用），**不是 init-method**。这一步拿到的是原始对象，可以校验、补默认值、改字段，但还没有代理——所以 `@PostConstruct` 里调用本类 `@Transactional` / `@Async` 方法不生效。

**③ 初始化方法**：`InitializingBean.afterPropertiesSet()` 与 `@Bean(initMethod=...)`。业务初始化在这里：预热缓存、校验配置、建立连接；抛异常会让整个 bean 创建失败、启动中断。

执行顺序固定：**Aware → `@PostConstruct` → `afterPropertiesSet()` → `initMethod` → AOP 代理**。

| 子步骤 | 谁触发 | 落在这的注解 |
| :-- | :-- | :-- |
| Aware 回调 | 容器直接调 / BPP | `BeanNameAware`、`BeanFactoryAware`、`ApplicationContextAware` |
| BPP 前置 | `postProcessBeforeInitialization` | `@PostConstruct`、自定义 BPP 前置 |
| 初始化方法 | `invokeInitMethods()` | `InitializingBean.afterPropertiesSet()`、`@Bean(initMethod=...)` |
| BPP 后置 | `postProcessAfterInitialization` | `@Transactional`、`@Async`、AOP 代理 |

### 和不用框架的写法比

![手写与框架对比](./IOC容器-手写与框架.svg)

图 2　同样五步，手写靠人记，Spring 靠模板保证顺序

手写时也会做同样五件事：`new`、`set` 依赖、调 `init()`、决定要不要代理、返回。**框架没有多做什么**，它做的是：

1. **保证顺序**——手写时"先 set 再 init"靠自觉，漏了就是 NPE；Spring 写死在模板里；
2. **保证不漏**——每个 bean 走同一套流程，不会出现"这个类忘了初始化"；
3. **提供统一扩展点**——手写想让每个对象都加日志要改每个工厂；Spring 加一个 BPP，对所有 bean 一次性生效；
4. **复用**——单例只初始化一次，手写工厂每次 `new` 就反复执行。

代价是**控制反转**：顺序、异常处理、代理生成都归容器，你只能通过回调介入，不能改流程本身。

### 真实业务场景：订单服务的三个环节

![订单服务三环节](./IOC容器-业务场景.svg)

图 3　同一个 OrderService：前置预热路由表、初始化建连、后置生成事务与日志代理

场景：下单 `createOrder()` 需要（1）本地支付方式路由表提前备好、（2）第三方支付客户端提前建连、（3）方法自带事务和操作日志。三件事分别落在三个阶段。

**① BPP 前置——`@PostConstruct` 准备内部状态**（自己的类）：

```java
@Service
public class OrderService {
    @Value("${pay.secret}") private String paySecret;   // 依赖/配置已注入
    private final Map<String, String> route = new ConcurrentHashMap<>();

    @PostConstruct  // 时机：BPP 前置，依赖已装好、代理还没生成
    public void warmUp() {
        if (paySecret == null || paySecret.isBlank())
            throw new IllegalStateException("pay.secret 未配置，启动失败"); // 快速失败
        route.put("ALIPAY", "channel-a");   // 预热路由表，避免首次下单查库
    }
}
```

包是 `jakarta.annotation.PostConstruct`（Boot 3 / Spring 6）；此时调用本类 `@Transactional` 方法不走代理。

框架 / Starter 写法——自定义 BPP 统一处理一类注解，避免每个类写一遍校验：

```java
@Target({TYPE, FIELD}) @Retention(RUNTIME)
public @interface RequireConfig {}          // 标记「这个字段必须有值」

@Component
public class ConfigCheckBpp implements BeanPostProcessor, Ordered {
    @Override public int getOrder() { return HIGHEST_PRECEDENCE; } // 排在 @PostConstruct 的 BPP 之前

    @Override
    public Object postProcessBeforeInitialization(Object bean, String name) {
        for (Field f : bean.getClass().getDeclaredFields()) {
            if (!f.isAnnotationPresent(RequireConfig.class)) continue;
            f.setAccessible(true);
            try {
                Object v = f.get(bean);
                if (v == null || v.toString().isBlank())
                    throw new IllegalStateException(name + "." + f.getName() + " 未配置");
            } catch (IllegalAccessException e) { throw new RuntimeException(e); }
        }
        return bean;   // 返回的对象继续走后面的环节；返回 null 会中断链条
    }
}
```

**② 初始化方法——接入外部资源**（第三方类不能改源码）：

```java
@Configuration
public class PaymentConfig {
    @Bean(initMethod = "connect", destroyMethod = "close")
    // initMethod 属于第③步「初始化方法」；@Bean 本身是注册入口（第一阶段）
    // 时机：@PostConstruct 之后、BPP 后置之前；失败 → 整个启动中断
    public PaymentClient paymentClient(@Value("${pay.endpoint}") String endpoint) {
        return new PaymentClient(endpoint);
    }
}
```

自己的类等价写法是实现 `InitializingBean.afterPropertiesSet()`。初始化回调声明有三种写法：**`@PostConstruct` / `InitializingBean.afterPropertiesSet()` / `initMethod`（`@Bean` 属性或 XML `init-method`）**。`@Bean` 属于"注册方式"维度，`initMethod` 属性属于"初始化回调声明"维度，两者正交。

适用对象不同：自己的类用 `@PostConstruct`，框架内部接口用 `InitializingBean`，第三方类用 `initMethod`（这是注册注解上唯一属于初始化维度的属性）。

**③ BPP 后置——不改业务方法就赋予横切能力**：

```java
@Target(METHOD) @Retention(RUNTIME)
public @interface OperateLog { String value(); }     // 自定义审计注解

@Aspect @Component
public class OperateLogAspect {
    @Around("@annotation(op)")   // 底层由 BPP 后置生成代理，业务类无感知
    public Object log(ProceedingJoinPoint pjp, OperateLog op) throws Throwable {
        log.info("操作={}，操作人={}", op.value(), SecurityUtil.userId());
        try { return pjp.proceed(); }    // 真正进入 OrderService.createOrder()
        finally { /* 记录耗时 */ }
    }
}

@Service
public class OrderService {
    @Transactional          // 内置 BPP 后置生成事务代理
    @OperateLog("创建订单")  // 自定义 BPP 后置生成日志代理
    public Long createOrder(OrderCmd cmd) { /* 业务本体 */ }
}
```

不用 `@Aspect` 的原始形态是 `BeanPostProcessor.postProcessAfterInitialization` 返回代理替换原对象；实际项目直接用 `@Aspect` / `@Transactional`，写 Starter 做脱敏、限流时才直接 implements `BeanPostProcessor`。

### @Bean 与 @Component：两条注册入口，同一套生命周期

![Bean 与 Component](./IOC容器-Bean与Component.svg)

图 4　两条注册入口汇合到同一套生命周期

两者**最终效果相同**：都登记 BeanDefinition、走同一套四阶段、进同一个 `singletonObjects`，默认 singleton。`@Configuration` 被 CGLIB 增强（`proxyBeanMethods=true`），`@Bean` 方法互调不会真的再 new，而是从池里拿同一对象。

差别在发现方式和谁来 new：

| 维度 | `@Component`（含派生注解） | `@Bean`（配置类里的方法） |
| :-- | :-- | :-- |
| 发现方式 | `@ComponentScan` 扫描类路径 | 容器执行配置类，方法当工厂 |
| 实例化 | 容器推断构造器 + 反射 | 容器调方法，方法体里你 new |
| 依赖关系 | 类内字段 / 构造器标 `@Autowired` | 方法参数由容器注入 |
| 能否用于第三方类 | 不能 | 能 |
| 构造前逻辑 | 只能在构造器里 | 方法体里任意逻辑 |
| 多实例 | 一个类默认一个 bean | 同一类型可写多个方法、不同名字 |
| 返回类型 | 就是这个类 | 可返回接口 / 父类 |
| 生命周期声明 | 类内 `@PostConstruct` / `@PreDestroy` | `@Bean(initMethod=..., destroyMethod=...)` |

取用方式默认按类型，也能按名称：`getBean(PaymentClient.class)` / `@Autowired` 是 byType；`getBean("paymentClient")` / `@Resource(name=...)` / `@Qualifier` 是 byName。bean 名默认 = 方法名，多候选按 `@Primary` → `@Qualifier` → 名称匹配收敛。

"交给容器管理"指创建、方法参数注入、`initMethod` 调用、单例缓存、`destroyMethod` 都归容器。但**不是"需要时再获取"**——单例默认在 `refresh()` 阶段就预实例化进池，注入的是现成引用；只有 `@Lazy` 才推迟到首次 `getBean()`。

## 边界与反例

- **`@PostConstruct` 里调本类 `@Transactional` / `@Async` 方法不生效**：代理在 BPP 后置才生成，`this` 是原始对象；
- **`initMethod` 里的本类自调用同样绕过代理**；
- **`@Resource` 不能标构造器**：JSR-250 的 `@Target` 只有 `FIELD` / `METHOD`，它不存在构造器注入形态；
- **`jakarta.annotation.PostConstruct`**：Spring 6 / Boot 3 引错包（`javax.*`）会静默不执行，很隐蔽；
- **`@PostConstruct` 里做耗时操作**（全量预热几万条数据）会拖慢启动，该放 `ApplicationRunner` 或异步线程；
- **初始化方法抛异常** → `BeanCreationException`，整个容器启动失败，不是单个 bean 不可用；
- **单例初始化一次，`prototype` 每次 `getBean` 都执行**，且 prototype 不触发销毁回调。

## 验证方法

1. 在 `@PostConstruct`、`afterPropertiesSet()`、`initMethod` 里各打一行日志，验证执行顺序固定；
2. 在 `@PostConstruct` 里调本类 `@Transactional` 方法，观察事务是否生效；再通过另一个 bean 调用同一方法对比；
3. 用 `context.getBean("xxx")` 和 `@Autowired` 分别取同一个 bean，验证拿到的是同一代理对象；
4. 写 `@Bean(initMethod=..., destroyMethod=...)` 注册第三方客户端，观察容器关闭时 `close()` 是否被调用；
5. 同一类分别用 `@Component` 和 `@Bean` 注册，观察两者都进单例池、都走初始化四步。

## 相关

- [Spring IOC 容器：四阶段总览](./IOC容器-四阶段总览.md)
- [Spring IOC 容器：属性填充](./IOC容器-二属性填充.md)：本阶段只跑初始化、不填依赖
- [Spring IOC 容器：进入单例池](./IOC容器-四进入单例池.md)：BPP 后置生成的代理如何入池
- [Spring 框架模块架构](../SpringBoot/spring框架模块架构.md)：`spring-context` 与 `spring-aop` 的关系
- [回调：框架扩展点与三层调用链](../认证与扩展/回调-框架扩展点与三层调用链.md)：BPP 作为扩展点的位置
