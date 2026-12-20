---
title: "Spring Boot 常用注解速查"
date: 2026-12-17
description: "按十类功能梳理常用注解的定义、作用、实用场景与示例：启动配置、组件注册、依赖注入、请求处理、数据与序列化、配置读取、事务管理、条件注解、MyBatis 与 MyBatis-Plus、其他常用注解。"
categories:
  - "技术笔记"
  - "SpringBoot"
tags:
  - "Java"
  - "Spring Boot"
  - "注解"
---

# Spring Boot 常用注解速查

> 类型：框架与通用知识
> 一句话：按功能把常用注解分成十类，每类记住"解决什么问题、怎么用"；组合注解和派生注解是理解注解体系的两条主线。
> 来源：常耀斌《Spring Boot 中常用注解总结（AI工程化）》，CSDN，2026-03-22，原八类基础上补入异常处理、参数校验、数据序列化、MyBatis 与 Lombok 注解

## 结论

注解按功能分十类：启动配置、组件注册、依赖注入、请求处理、数据与序列化、配置读取、事务管理、条件注解、MyBatis 与 MyBatis-Plus、其他常用。这是速查清单，不展开原理——注解为什么生效属于处理器与容器的职责，见相关篇。

理解注解体系有两条主线：**组合注解**把多个注解合并成一个（@SpringBootApplication、@RestController），**派生注解**在基础注解上换一个语义名字（三个分层注解继承 @Component）。

请求处理一章里，@RestControllerAdvice + @ExceptionHandler 负责异常出口、@Valid 负责参数入口，和四类参数绑定注解一起构成完整的 Web 层链路。@JsonFormat 与 @DateTimeFormat 成对控制日期字段的出入参格式。MyBatis 系列注解属于持久层框架，和 Spring 注解混在实体与 Mapper 里，速查时要看清归属。

## 一、核心启动与配置注解

### 1. @SpringBootApplication

**定义**：Spring Boot 核心注解，是 @Configuration、@EnableAutoConfiguration、@ComponentScan 的组合注解。

**作用**：标记主类，触发自动配置、组件扫描和配置类加载。

**实用场景**：Spring Boot 项目的入口类必须添加此注解。

**示例**：

```java
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

// 核心启动注解，扫描当前包及子包下的所有组件
@SpringBootApplication
public class DemoApplication {
    public static void main(String[] args) {
        // 启动 Spring Boot 应用
        SpringApplication.run(DemoApplication.class, args);
    }
}
```

### 2. @Configuration

**定义**：标记类为配置类，替代传统 XML 配置文件，类中可定义 @Bean 方法。

**作用**：声明该类是配置类，Spring 会扫描并加载其中的 Bean 定义。

**实用场景**：自定义 Bean 配置（如第三方组件初始化）。

**示例**：

```java
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

@Configuration
public class AppConfig {
    // 定义一个线程池 Bean，名称为 "taskExecutor"
    @Bean(name = "taskExecutor")
    public ExecutorService taskExecutor() {
        return Executors.newFixedThreadPool(10);
    }
}
```

### 3. @EnableAutoConfiguration

**定义**：启用 Spring Boot 自动配置机制，根据类路径下的依赖自动配置 Bean。

**作用**：无需手动配置，Spring Boot 自动识别依赖并初始化相关组件（如引入 spring-boot-starter-web 则自动配置 Tomcat、Spring MVC）。

**实用场景**：配合 @SpringBootApplication 使用（无需单独声明），也可单独用于自定义自动配置范围。

**示例**：

```java
// 单独使用（一般不推荐，优先用 @SpringBootApplication）
@Configuration
@EnableAutoConfiguration
@ComponentScan(basePackages = "com.demo")
public class CustomConfigApplication {
    public static void main(String[] args) {
        SpringApplication.run(CustomConfigApplication.class, args);
    }
}
```

### 4. @ComponentScan

**定义**：指定 Spring 扫描组件的包路径（扫描 @Component、@Service、@Controller 等注解）。

**作用**：替代 XML 中的 `<context:component-scan>`，手动指定扫描范围。

**实用场景**：组件不在主类同级/子包下时，需手动指定扫描路径。

**示例**：

```java
@SpringBootApplication
// 扫描 com.other 包下的所有组件
@ComponentScan(basePackages = {"com.demo", "com.other"})
public class DemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }
}
```

## 二、组件注册注解

上一节的 @SpringBootApplication 把配置、自动配置、组件扫描组合成一个入口注解；本节看另一类组合关系——@RestController 合并控制器与响应体，三个分层注解则是在 @Component 基础上派生出来的。

![组合注解与派生关系](./SpringBoot注解-组合与派生关系.svg)

图 1　组合注解把多个注解并成一个，派生注解在 Component 基础上只换语义分层

### 1. @Component

**定义**：通用组件注解，标记类为 Spring 管理的 Bean。

**作用**：将普通类纳入 Spring IoC 容器管理，成为可依赖注入的 Bean。

**实用场景**：非分层（如工具类、通用组件）的普通类注册为 Bean。

**示例**：

```java
import org.springframework.stereotype.Component;

// 注册为 Spring Bean，默认名称为 "myUtils"（类名首字母小写）
@Component
public class MyUtils {
    public String format(String str) {
        return "[" + str + "]";
    }
}
```

### 2. @Controller

**定义**：MVC 控制器注解，继承 @Component。

**作用**：标记类为 Web 控制器，处理 HTTP 请求，返回视图或数据。

**实用场景**：Spring MVC 接口层（传统视图返回或配合 @ResponseBody 返回 JSON）。

**示例**：

```java
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ResponseBody;

@Controller
public class UserController {
    // 返回 JSON 数据（替代 @RestController）
    @GetMapping("/user")
    @ResponseBody
    public String getUser() {
        return "{'name':'张三'}";
    }
}
```

### 3. @RestController

**定义**：@Controller + @ResponseBody 的组合注解。

**作用**：标记类为 REST 控制器，所有方法返回值直接转为 JSON/XML，无需手动加 @ResponseBody。

**实用场景**：前后端分离的接口开发（RESTful API）。

**示例**：

```java
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

// 所有方法默认返回 JSON
@RestController
public class OrderController {
    @GetMapping("/order")
    public Order getOrder() {
        Order order = new Order();
        order.setId(1L);
        order.setName("手机");
        return order; // 自动转为 JSON
    }

    static class Order {
        private Long id;
        private String name;
        // 省略 getter/setter
    }
}
```

### 4. @Service

**定义**：业务层注解，继承 @Component。

**作用**：标记类为业务逻辑层 Bean，语义化区分分层。

**实用场景**：Service 层（业务逻辑处理）。

**示例**：

```java
import org.springframework.stereotype.Service;

@Service
public class UserService {
    public String getUserInfo(Long id) {
        return "用户ID：" + id + "，名称：张三";
    }
}
```

### 5. @Repository

**定义**：数据访问层注解，继承 @Component。

**作用**：标记类为数据访问层（DAO）Bean，支持异常转译（Spring 自动将 JDBC/Hibernate 异常转为 Spring 统一的 DataAccessException）。

**实用场景**：DAO 层（数据库操作、持久化处理）。

**示例**：

```java
import org.springframework.stereotype.Repository;

@Repository
public class UserRepository {
    public String findById(Long id) {
        return "从数据库查询用户：" + id;
    }
}
```

## 三、依赖注入注解

### 1. @Autowired

**定义**：自动依赖注入注解。

**作用**：按**类型**自动注入 Spring 容器中的 Bean，可用于字段、构造方法、setter 方法。

**实用场景**：依赖注入（如 Service 注入 Repository、Controller 注入 Service）。

**示例**：

```java
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class UserController {
    // 字段注入（简单场景）
    @Autowired
    private UserService userService;

    // 构造方法注入（推荐，支持不可变对象）
    /*
    private final UserService userService;
    @Autowired
    public UserController(UserService userService) {
        this.userService = userService;
    }
    */

    @GetMapping("/user/info")
    public String getUserInfo(Long id) {
        return userService.getUserInfo(id);
    }
}
```

### 2. @Resource

**定义**：JDK 自带的依赖注入注解（JSR-250）。

**作用**：默认按**名称**注入，也可指定类型，弥补 @Autowired 仅按类型注入的不足。

**实用场景**：需要按名称注入多个同类型 Bean 时。

**示例**：

```java
import javax.annotation.Resource;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderController {
    // 按名称注入（指定 name 属性）
    @Resource(name = "taskExecutor")
    private ExecutorService executorService;
    // 省略业务方法
}
```

### 3. @Qualifier

**定义**：配合 @Autowired 使用，指定注入 Bean 的名称。

**作用**：解决同类型多个 Bean 时的注入歧义问题。

**实用场景**：同类型多个 Bean（如多个数据源、多个线程池）。

**示例**：

```java
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class TestController {
    // 按名称注入名为 "taskExecutor" 的 Bean
    @Autowired
    @Qualifier("taskExecutor")
    private ExecutorService executor;
}
```

### 4. @Primary

**定义**：标记某个 Bean 为同类型 Bean 中的首选者。

**作用**：多个同类型 Bean 共存时，不指定名称就注入被标记首选的那个，免去每次都写 @Qualifier。

**实用场景**：默认实现加可选实现——如主数据源加只读数据源、默认邮件服务加备用服务，多数地方用默认，少数地方按名字指定。

**示例**：

```java
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

@Configuration
public class ExecutorConfig {
    // 默认线程池：同类型多个 Bean 时优先注入这个
    @Bean
    @Primary
    public ExecutorService taskExecutor() {
        return Executors.newFixedThreadPool(10);
    }

    @Bean
    public ExecutorService backupExecutor() {
        return Executors.newSingleThreadExecutor();
    }
}
```

@Primary 和 @Qualifier 是同类型多 Bean 消歧的两个方向：@Primary 定默认、调用方不改；@Qualifier 由调用方点名，更精确但每次都要写。

## 四、请求处理注解（Web 层）

### 1. @RequestMapping

**定义**：映射 HTTP 请求到控制器方法。

**作用**：指定请求路径、请求方法（GET/POST 等）、请求参数、响应类型等。

**实用场景**：通用请求映射（可用于类/方法）。

**示例**：

```java
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.RestController;

@RestController
// 类级别映射：所有方法前缀为 /api
@RequestMapping("/api")
public class ApiController {
    // 方法级别映射：仅处理 GET 请求，路径为 /api/hello
    @RequestMapping(value = "/hello", method = RequestMethod.GET)
    public String hello() {
        return "Hello Spring Boot";
    }
}
```

通用映射之上派生出四个方法专用注解，把 HTTP 方法写进注解名，配置更简、语义更清；参数绑定另有四个注解，各取请求的一段。

![请求映射派生关系](./SpringBoot注解-请求映射派生.svg)

图 2　四个方法专用映射由通用映射派生，四种参数绑定注解各取请求的一段

### 2. @GetMapping / @PostMapping / @PutMapping / @DeleteMapping

**定义**：@RequestMapping 的简化版，分别对应 GET/POST/PUT/DELETE 请求方法。

**作用**：简化请求方法配置，语义更清晰。

**实用场景**：RESTful API 开发（按 HTTP 方法区分增删改查）。

**示例**：

```java
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/users")
public class UserRestController {
    // GET 请求：查询用户
    @GetMapping("/{id}")
    public String getUser(@PathVariable Long id) {
        return "查询用户：" + id;
    }

    // POST 请求：创建用户
    @PostMapping
    public String createUser(@RequestBody User user) {
        return "创建用户：" + user.getName();
    }

    // PUT 请求：更新用户
    @PutMapping("/{id}")
    public String updateUser(@PathVariable Long id, @RequestBody User user) {
        return "更新用户 " + id + "：" + user.getName();
    }

    // DELETE 请求：删除用户
    @DeleteMapping("/{id}")
    public String deleteUser(@PathVariable Long id) {
        return "删除用户：" + id;
    }

    static class User {
        private String name;
        // 省略 getter/setter
    }
}
```

### 3. @PathVariable

**定义**：绑定 URL 路径参数到方法参数。

**作用**：获取 URL 中的动态参数（如 /users/{id} 中的 id）。

**实用场景**：RESTful API 中获取资源 ID。

**示例**：见上方 @GetMapping("/{id}") 示例。

### 4. @RequestParam

**定义**：绑定 HTTP 请求参数到方法参数。

**作用**：获取 URL 拼接参数（如 /users?name=张三）或表单参数。

**实用场景**：获取请求参数（支持必填、默认值配置）。

**示例**：

```java
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ParamController {
    // 获取 name 参数（非必填，默认值为 "未知"）
    @GetMapping("/param")
    public String getParam(@RequestParam(value = "name", defaultValue = "未知") String name) {
        return "参数值：" + name;
    }
}
```

### 5. @RequestBody

**定义**：绑定 HTTP 请求体（JSON/XML）到方法参数。

**作用**：接收前端传递的 JSON 数据，自动转为 Java 对象。

**实用场景**：POST/PUT 请求中接收复杂参数（如创建/更新对象）。

**示例**：见上方 @PostMapping 示例。

### 6. @RequestHeader

**定义**：绑定 HTTP 请求头到方法参数。

**作用**：获取请求头信息（如 Token、Content-Type）。

**实用场景**：鉴权（获取 Token）、解析请求头参数。

**示例**：

```java
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HeaderController {
    @GetMapping("/header")
    public String getHeader(@RequestHeader("Authorization") String token) {
        return "请求头 Token：" + token;
    }
}
```

### 7. @Valid / @Validated 与校验注解

**定义**：@Valid 是 JSR-303 规范的校验触发注解，@Validated 是 Spring 的增强版，支持分组校验；两者配合 `@NotNull`、`@NotBlank`、`@Size` 等约束注解使用。

**作用**：在方法参数上声明校验规则，框架在业务方法执行前自动校验，不通过直接返回错误，不用在每个方法开头手写判空。

**实用场景**：DTO 入参校验——用户名非空、手机号格式正确、备注长度受限。

**示例**：

```java
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

public class UserCreateDto {
    @NotBlank(message = "用户名不能为空")
    private String username;

    @Size(max = 20, message = "备注最多 20 字")
    private String remark;
    // 省略 getter/setter
}

@RestController
public class UserController {
    @PostMapping("/users")
    public String create(@Valid @RequestBody UserCreateDto dto) {
        // 进入方法时字段已校验通过
        return "创建成功";
    }
}
```

校验失败会抛 `MethodArgumentNotValidException`，和下一节的全局异常处理配合，统一转成可读的错误提示。@Validated 比 @Valid 多了分组校验能力——同一个 DTO 在新增和编辑时应用不同规则。

### 8. @RestControllerAdvice 与 @ExceptionHandler

**定义**：@RestControllerAdvice 是 @ControllerAdvice 与 @ResponseBody 的组合，声明一个全局异常处理类；@ExceptionHandler 标记类里的方法专门处理某一类异常。

**作用**：把散落在各处的 try-catch 收拢到一个类，按异常类型分派到对应方法，统一转成响应结构，避免堆栈信息直接暴露给前端。

**实用场景**：所有控制器共用的异常处理——参数格式错误返回 400、唯一键冲突返回"名称已存在"、未知异常返回 500。轻客管家的 `GlobalExceptionHandler` 就是这么做的。

**示例**：

```java
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    // 唯一索引冲突：把数据库字段名翻译成用户能看懂的提示
    @ExceptionHandler(DuplicateKeyException.class)
    public Result<Void> handleDuplicateKey(DuplicateKeyException e) {
        String msg = e.getMessage() == null ? "" : e.getMessage();
        if (msg.contains("uk_dept_name")) {
            return Result.error("部门名称已存在");
        }
        return Result.error("数据重复，请检查后重试");
    }

    // 请求参数类型或格式错误
    @ExceptionHandler({
            MethodArgumentTypeMismatchException.class,
            HttpMessageNotReadableException.class
    })
    public Result<Void> handleBadRequest(Exception e) {
        log.warn("请求参数格式错误：{}", e.getMessage());
        return Result.error("请求参数格式不正确");
    }
}
```

异常按语义分级翻译，是这类写法的价值所在——把数据库的 `uk_dept_name` 变成"部门名称已存在"，前端不用懂数据库字段名。@RestControllerAdvice 作用于所有控制器，一处定义全局生效。

### 9. @ResponseStatus

**定义**：指定处理方法的响应 HTTP 状态码。

**作用**：用在异常处理方法上时，把该异常的响应状态改成指定码，不必手动构造响应对象。

**实用场景**：配合 @ExceptionHandler，给不同类型的错误返回正确的 HTTP 语义——资源不存在 404、参数错误 400。

**示例**：

```java
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class NotFoundHandler {
    @ResponseStatus(HttpStatus.NOT_FOUND)
    @ExceptionHandler(NoResourceFoundException.class)
    public Result<Void> handleNotFound(NoResourceFoundException e) {
        return Result.error("资源不存在");
    }
}
```

## 五、数据与序列化注解

### 1. @JsonFormat

**定义**：Jackson 提供的注解，指定日期时间字段序列化成 JSON 时的格式与时区。

**作用**：控制日期字段出参的字符串样式，不用在每个返回点手动格式化。

**实用场景**：审计字段 `createTime`、`updateTime` 出参统一成 `yyyy-MM-dd HH:mm:ss`。

**示例**：

```java
import com.fasterxml.jackson.annotation.JsonFormat;
import java.util.Date;

public class Activity {
    // 出参统一成同一个日期时间格式
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createTime;
    // 省略 getter/setter
}
```

### 2. @DateTimeFormat

**定义**：Spring 提供的注解，指定日期时间字段反序列化时接受的字符串格式。

**作用**：控制入参字符串怎么转成日期对象，解决前端传日期字符串绑定失败的问题。

**实用场景**：和 @JsonFormat 成对使用——一个管入参解析、一个管出参格式，轻客管家的 DTO 里两个注解总是一起出现。

**示例**：

```java
import com.fasterxml.jackson.annotation.JsonFormat;
import org.springframework.format.annotation.DateTimeFormat;
import java.util.Date;

public class BusinessTrackDto {
    // 入参按这个格式解析，出参按同样的格式输出
    @DateTimeFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private Date trackTime;
}
```

两者分工：@DateTimeFormat 管请求参数绑定（字符串→日期），@JsonFormat 管 JSON 序列化（日期→字符串）。时间字段只加一个，容易出现另一个方向的格式错乱。

### 3. @JsonProperty

**定义**：Jackson 注解，指定属性序列化时使用的 JSON 字段名。

**作用**：Java 字段名和前端要求的 JSON 键不一致时做映射，不改 Java 字段名。

**实用场景**：字段重命名但不想动实体、或 Java 命名习惯与接口约定冲突。

**示例**：

```java
import com.fasterxml.jackson.annotation.JsonProperty;

public class UserVo {
    // JSON 里叫 user_name，Java 里叫 username
    @JsonProperty("user_name")
    private String username;
}
```

## 六、配置读取注解

### 1. @Value

**定义**：读取配置文件（application.properties/yml）中的值并注入到字段/方法参数。

**作用**：简化配置读取，支持 SpEL 表达式。

**实用场景**：读取单个配置项（如端口、数据库地址）。

**示例**：

```properties
# application.properties
app.name=demo-app
app.port=8080
```

```java
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ConfigController {
    // 注入单个配置项
    @Value("${app.name}")
    private String appName;

    // 注入配置项，指定默认值
    @Value("${app.version:1.0.0}")
    private String appVersion;

    @GetMapping("/config")
    public String getConfig() {
        return "应用名称：" + appName + "，版本：" + appVersion;
    }
}
```

### 2. @ConfigurationProperties

**定义**：批量绑定配置文件中的属性到 Java 类。

**作用**：替代多个 @Value，适合读取一组相关配置（如数据库、Redis 配置）。

**实用场景**：批量读取配置（如数据源配置、第三方服务配置）。

**示例**：

```properties
spring.datasource.url=jdbc:mysql://localhost:3306/test
spring.datasource.username=root
spring.datasource.password=123456
```

```java
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

// 批量绑定以 spring.datasource 为前缀的配置
@Component
@ConfigurationProperties(prefix = "spring.datasource")
public class DataSourceProperties {
    private String url;
    private String username;
    private String password;
    // 省略 getter/setter
    @Override
    public String toString() {
        return "DataSourceProperties{" +
                "url='" + url + '\'' +
                ", username='" + username + '\'' +
                ", password='" + password + '\'' +
                '}';
    }
}
```

### 3. @PropertySource

**定义**：加载自定义配置文件（非 application.properties/yml）。

**作用**：读取指定路径的配置文件（如 config/custom.properties）。

**实用场景**：配置文件拆分（如业务配置、第三方配置）。

**示例**：

```properties
# custom.properties（resources/config 目录下）
custom.key=123456
custom.desc=自定义配置
```

```java
import org.springframework.context.annotation.PropertySource;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

@Component
// 加载自定义配置文件
@PropertySource("classpath:config/custom.properties")
public class CustomConfig {
    @Value("${custom.key}")
    private String key;
    @Value("${custom.desc}")
    private String desc;
    // 省略 getter/setter
}
```

## 七、事务管理注解

### 1. @Transactional

**定义**：声明式事务注解，标记方法/类需要事务管理。

**作用**：自动管理事务（提交/回滚），支持配置隔离级别、传播行为等。

**实用场景**：数据库操作（增删改），保证数据一致性。

**示例**：

```java
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class OrderService {
    // 类级别：所有方法默认开启事务
    // @Transactional

    // 方法级别：仅该方法开启事务，发生异常时回滚
    @Transactional(rollbackFor = Exception.class) // 捕获所有异常回滚
    public void createOrder(Order order) {
        // 1. 插入订单表
        // 2. 更新库存表
        // 若任意一步抛异常，事务回滚
    }
}
```

## 八、条件注解（按需配置）

### 1. @ConditionalOnClass / @ConditionalOnMissingClass

**定义**：基于类路径是否存在指定类来决定是否加载配置。

**作用**：按需加载 Bean（如引入 Redis 依赖才加载 Redis 配置）。

**实用场景**：自定义 Starter、按需配置组件。

**示例**：

```java
import org.springframework.boot.autoconfigure.condition.ConditionalOnClass;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import redis.clients.jedis.Jedis;

// 仅当类路径存在 Jedis 类时，加载该配置
@Configuration
@ConditionalOnClass(Jedis.class)
public class RedisConfig {
    @Bean
    public Jedis jedis() {
        return new Jedis("localhost", 6379);
    }
}
```

### 2. @ConditionalOnProperty

**定义**：基于配置文件中的属性值决定是否加载配置。

**作用**：通过配置开关控制 Bean 是否生效。

**实用场景**：功能开关（如是否开启缓存、是否启用日志）。

**示例**：

```properties
app.redis.enabled=true
```

```java
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
// 仅当 app.redis.enabled=true 时加载该配置
@ConditionalOnProperty(prefix = "app.redis", name = "enabled", havingValue = "true")
public class RedisAutoConfig {
    // 省略 Bean 定义
}
```

## 九、MyBatis 与 MyBatis-Plus 注解

> 这组注解属于持久层框架，不是 Spring Boot 自身的注解；放在这里是因为它们和 Spring Boot 项目里的实体、Mapper 写在一起，速查时容易混淆归属。

### 1. @TableName

**定义**：MyBatis-Plus 注解，指定实体类对应的数据库表名。

**作用**：实体类名和表名不一致时建立映射，一致时可省略。

**实用场景**：实体类名与表名不同，或需要统一加表前缀。

**示例**：

```java
import com.baomidou.mybatisplus.annotation.TableName;

@TableName("activity")
public class Activity {
    // 实体映射到 activity 表
}
```

### 2. @TableId

**定义**：MyBatis-Plus 注解，标记实体里的主键字段，可指定主键生成策略。

**作用**：告诉框架哪个字段是主键、主键值怎么生成。

**实用场景**：主键列名不是默认的 `id`，或需要指定雪花算法、自增等策略。

**示例**：

```java
import com.baomidou.mybatisplus.annotation.TableId;

public class Activity {
    @TableId
    private Long id;
}
```

### 3. @TableField

**定义**：MyBatis-Plus 注解，描述字段与表列的映射关系及填充策略。

**作用**：处理列名与属性名不一致、字段不参与 SQL、审计字段自动填充等情况。

**实用场景**：`createTime`、`updateTime` 由处理器自动填入，不用每个业务方法手动 set。

**示例**：

```java
import com.baomidou.mybatisplus.annotation.FieldFill;
import com.baomidou.mybatisplus.annotation.TableField;

public class Activity {
    // 插入时自动填充
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;

    // 插入和更新时都自动填充
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updateTime;
}
```

自动填充的实现见《MyBatis-Plus核心能力》——注解只声明策略，真正的塞值逻辑在 `MetaObjectHandler` 里。

### 4. @Mapper

**定义**：MyBatis 注解，标记接口为 Mapper（数据访问接口）。

**作用**：让 Spring 扫描并把该接口注册成 Bean，无需为每个接口写 @MapperScan。

**实用场景**：Mapper 接口分散时逐个标记；集中管理时改用启动类上的 @MapperScan。

**示例**：

```java
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface ClueMapper extends BaseMapper<Clue> {
}
```

### 5. @Param

**定义**：MyBatis 注解，给方法参数命名，供 XML 或注解 SQL 里按名引用。

**作用**：多参数方法里区分各参数，XML 中用 `#{参数名}` 取值。

**实用场景**：Mapper 方法有多个入参，或 XML SQL 里需要引用具体参数。

**示例**：

```java
import org.apache.ibatis.annotations.Param;

List<Clue> selectByStatusAndOwner(
        @Param("status") Integer status,
        @Param("userId") Long userId);
```

对应 XML 里写 `WHERE status = #{status} AND user_id = #{userId}`。

### 相关

- [MyBatis-Plus核心能力](../MyBatis/MyBatis-Plus核心能力.md)：Wrapper 条件构造器、四个内置能力的挂载位置

## 十、其他常用注解

### 1. @Bean

**定义**：在配置类中声明 Bean，替代 XML 中的 `<bean>` 标签。

**作用**：将方法返回值注册为 Spring Bean，可指定名称、作用域。

**实用场景**：注册第三方组件（如线程池、数据源）、自定义 Bean。

**示例**：见上方 @Configuration 中的 taskExecutor 示例。

### 2. @Scope

**定义**：指定 Bean 的作用域。

**作用**：控制 Bean 的创建模式（单例、原型等）。

**实用场景**：需要多实例 Bean 时（如原型模式）。

**示例**：

```java
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Scope;

@Configuration
public class ScopeConfig {
    // 原型模式：每次获取 Bean 都创建新实例
    @Bean
    @Scope("prototype")
    public User user() {
        return new User();
    }
    static class User {}
}
```

### 3. @Lazy

**定义**：延迟加载 Bean。

**作用**：Bean 不在启动时初始化，首次使用时才创建。

**实用场景**：重量级 Bean（如数据库连接池），减少启动时间。

**示例**：

```java
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Lazy;

@Configuration
public class LazyConfig {
    @Bean
    @Lazy
    public HeavyService heavyService() {
        return new HeavyService();
    }
    static class HeavyService {}
}
```

### 4. Lombok 注解：@Data / @Slf4j / @NoArgsConstructor / @AllArgsConstructor

**定义**：Lombok 提供的编译期注解，在编译时自动生成样板代码，不产生运行时开销。

**作用**：`@Data` 生成 getter/setter、toString、equals、hashCode；`@Slf4j` 生成静态日志字段 `log`；后两个生成无参与全参构造方法。

**实用场景**：DTO、实体类、VO 里大量重复的属性访问代码，用注解代替手写。

**示例**：

```java
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@Data
@NoArgsConstructor
@AllArgsConstructor
@Slf4j
public class ActivityPageDto {
    private Long id;
    private String title;

    public void debug() {
        log.info("查询活动：{}", id);
    }
}
```

Lombok 严格说不是 Spring 注解，但因常和 Spring 的 DTO 写在一起，放在本节便于速查。注意 `@Data` 会生成所有字段的 setter，对需要不可变的对象要克制使用。

## 小结

- **核心注解**：@SpringBootApplication 是入口，@Configuration 用于配置类，@ComponentScan 控制组件扫描范围。
- **组件注册**：@Component 是通用注解，@Controller/@RestController（Web 层）、@Service（业务层）、@Repository（数据层）是语义化细分。
- **依赖注入**：@Autowired 按类型、@Resource 按名称、@Qualifier 点名消歧、@Primary 定默认。
- **Web 层**：请求映射 @GetMapping 等、参数绑定 @PathVariable 等四类、参数校验 @Valid、异常出口 @RestControllerAdvice 加 @ExceptionHandler。
- **数据与配置**：@JsonFormat 加 @DateTimeFormat 成对管日期出入参；@Value 读单个、@ConfigurationProperties 批量绑定、@PropertySource 加载自定义配置。
- **其余**：事务 @Transactional、条件注解按需装配、MyBatis 系列注解管实体与 Mapper 映射、Lombok 注解省样板代码。
- 缓存、异步、安全等专项注解按需再学。

## 相关

- [spring-boot 启动注解与配置类](./spring-boot-启动注解与配置类.md)：组合注解为什么生效、yml 与配置类的分工、启动时序
- [spring-boot 自动配置机制](./spring-boot-自动配置机制.md)：@EnableAutoConfiguration 背后的条件装配
