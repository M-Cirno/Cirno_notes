---
title: "Spring Boot 启动注解与配置类"
date: 2026-12-07
description: "@SpringBootApplication 是三个注解的组合；主类只是被读取的配置源，yml 给值、配置类给 bean，定义在前、创建在后。"
categories:
  - "技术笔记"
  - "SpringBoot"
tags:
  - "Java"
  - "SpringBoot"
  - "配置"
top: true
---

# Spring Boot 启动注解与配置类

> 类型：机制讲解
> 日期：2026-12-07
> 一句话：一个只有 `main` 的启动类之所以能拉起整个应用，是因为它同时背着"配置类身份、包扫描范围、自动配置开关"三件事。

## 结论

`SpringApplication.run(QkApplication.class, args)` 是模板方法，传进去的 `Class` 对象是**配置源（primary source）**，不是会被执行两遍的 `main` 代码，也不是 `QkApplication` 的实例。框架从这个类开始读注解、开始扫描，最终拼出一个完整应用。

`@SpringBootApplication` 干的活可以拆成三件：**给主类配置类身份、划出业务包扫描范围、打开自动配置开关**。三者凑齐，启动类才足以作为容器入口。而 yml 与配置类不是替代关系——**yml 供值，配置类供装配**；注解本身不执行任何功能，功能是"读注解的处理器"实现的。

![组合注解拆解](./spring-boot-组合注解拆解.svg)

图 1　@SpringBootApplication 的三个组合注解各管一段

## 一、三个注解分别做什么

**`@SpringBootConfiguration`** 是 `@Configuration` 的特化版，作用只有一个：让主类**按配置类规则被解析**——于是它身上的 `@ComponentScan`、`@Import`、`@Bean` 才会被认真对待。它不"实例化应用"；实例化应用的是 `SpringApplication` 创建容器 + `refresh()`。附带价值：`@SpringBootTest` 靠搜索这个注解定位应用入口。

**`@ComponentScan`** 默认只扫**主类所在包及其子包**，扫的是所有 `@Component` 及其派生注解——Controller、Service、切面、拦截器，以及自己写的 `@Configuration`。`QkApplication` 在 `com.qk` 下才能扫到兄弟包；挪进 `com.qk.config`，十四张 Controller 会全部消失，表现为接口 404 而不是启动报错。Mapper 是另一条入口：`@MapperScan` 把接口注册成 MyBatis 代理对象，`@ComponentScan` 管不到它。

**`@EnableAutoConfiguration`** 把外部 starter 提供的配置类按条件装进容器，是"引依赖即生效"的关键。它的完整机制（starter 清单、冲突处理、缺失补全）见[自动配置机制](./spring-boot-自动配置机制.md)。

三个注解是解析主类时**一次性读取、按解析器内部顺序处理**的：先确立配置类身份 → 处理 `@ComponentScan` → 处理 `@EnableAutoConfiguration` 背后的 `@Import`。不是"配置过程中又扫到某个注解"。

## 二、yml 给值，配置类给 bean

`application.yml` 写的是键值对——数据源地址、上传上限、OSS 密钥。它只能**修改已有对象的参数**，不会凭空造一个 bean。"造 bean"必须写代码：new 谁、往集合里挂什么、按什么条件分支。项目里的 `MybatisPlusConfig` 就是典型——创建一个 `MybatisPlusInterceptor`、再往里挂一个 `PaginationInnerInterceptor`，这个动作 yml 写不出来。

项目里的"真配置类"例子是 `OssProperties`：同时标 `@Configuration` 和 `@ConfigurationProperties("qk.oss")`，yml 写值、类负责绑定字段、`OssTemplate` 再使用。**yml 给值、类给对象**，分工在这个例子里一目了然。

![配置的两个来路](./spring-boot-配置两条来路.svg)

图 2　yml 只提供参数值，配置类提供 bean 定义；自动配置靠三层兜底

默认值写在**框架 jar 里的自动配置类**中，不在业务代码里；环境相关的值写在 yml 中，不写死在配置类里。两种载体各有取舍：yml 的内容是无类型字符串，配置错误到启动或运行时才暴露；配置类有编译期检查、IDE 补全，也能打断点。

## 三、注解为什么能生效：处理器才是执行者

注解是贴在类、方法、字段上的**元数据**，它自己不执行任何代码，也不是继承——继承是"是什么"（is-a），注解是"被标注了什么"（has-label），不改变类型体系、不能被重写。注解接口里那些"方法"（如 `@RequestMapping` 的 `value()`）不是业务方法，是**属性读取器**：编译后存的是键值对，运行时由 JVM 生成代理帮你读值。有个小例外 `@Inherited`，能让子类反射时"继承"父类注解，但仍不是类型继承。

`@Override` 能单独标在方法上却"没功能"，是因为它保留策略是 `SOURCE`——javac 用它做一次签名检查，检查完即弃，class 文件里根本不存；`@Component` 是 `RUNTIME`，被写进 class 文件，Spring 启动时去读。所以"驱动行为的注解必须有宿主、且必须有人读它"，`@SpringBootApplication` 的那三个注解正是靠 Spring 的解析器从主类这个入口读到的。

![注解为什么能生效](./spring-boot-注解为什么能生效.svg)

图 3　javac、启动扫描器、BeanPostProcessor 三类处理器读注解；没有处理器，注解等价于注释

三类处理器：编译期（javac 检查 `@Override`）、启动期扫描器（ASM 读元数据，注册 BeanDefinition）、运行期 BeanPostProcessor（读 `@Transactional` 生成代理）。**反射只在最后一步**——命中之后才实例化对象、调方法；注解的存在本身不产生任何对象。

## 四、启动时序：准备环境 → 解析配置源 → refresh 创建对象

精确流程五步：`run()` 先准备环境（读 yml、环境变量、启动参数）并创建 ApplicationContext，此时没有业务 bean；然后把主类当配置源解析，三个注解依次登记**定义**；这些全是登记，还没创建对象；最后 `refresh()` 按固定步骤执行——BeanFactory 后置处理器 → 注册 bean 后置处理器 → 实例化单例 → 调 Runner，**对象与代理在这一步才诞生**。

![启动时序三段](./spring-boot-启动时序三段.svg)

图 4　准备环境、解析配置源、refresh 创建对象；定义在前、创建在后

复述流程时有四处容易错：传的是 `Class` 对象不是实例；三个注解一次性读取而非"逐个扫到"；配置类身份不负责实例化应用；`@ComponentScan` 扫所有 `@Component` 派生而非只扫配置类。而"扫描先于自动配置处理"是链条上关键的一环——用户 bean 定义先登记了，`@ConditionalOnMissingBean` 才能看到"用户已经有了"，默认实现才会让位。

配置类身份换来三种资格，也就是图 1 里"主类按配置类规则解析"的具体含义：

| 资格 | 含义 | 普通类为什么不行 |
| :-- | :-- | :-- |
| 可扫 | 自身能被 `@ComponentScan` 发现；身上的 `@ComponentScan` 会被处理去扫别人 | 普通类的 `@ComponentScan` 不被解析 |
| 可 `@Import` | 身上的 `@Import` 会被处理，把别的类或 `ImportSelector` 拉进容器 | `@EnableAutoConfiguration` 本质就是 `@Import` |
| 可写 `@Bean` | 方法被当工厂方法调用，返回值注册成 bean；full 模式有 CGLIB 代理 | 普通类里的 `@Bean` 只是普通方法，没人调用 |

`@Bean` 有个 lite 模式边界：普通 `@Component` 类里的 `@Bean` 方法也会被当工厂方法，但没有代理——同类两个 `@Bean` 互调拿到的是**新对象**而不是容器里的单例。这正是 `@Configuration(proxyBeanMethods=true)` 要解决的问题，也是关掉它要接受的代价。

## 五、边界与常见坑

- 启动类放子包：兄弟包的 bean 全部扫不到，接口 404，不是启动报错；
- 再手写一个 `@ComponentScan`：两个扫描注解叠加容易改坏范围，要改范围就用 `@SpringBootApplication(scanBasePackages=...)`；
- 以为自动配置一定生效：缺依赖时静默跳过、不报错，表现为"注入不到某个 bean"；
- `proxyBeanMethods=false` 提速的代价：配置类内 `@Bean` 互调不再保证同一实例；
- 以为注解本身有功能：没有对应处理器，注解只是标签。

**Spring 与 Boot 要区分**：IoC / DI / AOP 是 Spring 内核的贡献；Boot 主要贡献是**自动配置 + starter + 约定默认值**，把原来手写的配置减到几乎为零。成熟的内核是 Spring 给的，Boot 是开箱即用的封装层。

## 六、验证方法

1. 临时加第二个 Service 实现类，复现 `NoUniqueBeanDefinitionException`，再用 `@Qualifier` / `@Primary` 验证解法；
2. 加 `--debug` 启动，看 Condition Evaluation Report 里哪些自动配置通过、哪些被筛掉；
3. 把启动类挪进子包，观察 Controller 是否还能被扫到；
4. 给某 bean 加 `@Lazy`，确认启动不再预实例化、首次调用才创建。

## 相关

- [回调：框架扩展点与三层调用链](../认证与扩展/回调-框架扩展点与三层调用链.md)：哪些代码由框架反调、三层里谁在真正调用谁
- [自动配置机制](./spring-boot-自动配置机制.md)：starter 清单、加载规则、冲突处理、缺失补全
- Spring Bean：扫描注入与作用域（已回滚至收件箱草稿，待改写）：Bean 的注册、注入与生命周期
- [线程上下文-ThreadLocal与UserContext](../并发/线程上下文-ThreadLocal与UserContext.md)：单例 Bean 保持无状态的具体做法
- [Spring Boot 常用注解速查](./SpringBoot常用注解速查.md)：八类注解的定义、场景与示例；本篇讲其中组合注解为什么生效
