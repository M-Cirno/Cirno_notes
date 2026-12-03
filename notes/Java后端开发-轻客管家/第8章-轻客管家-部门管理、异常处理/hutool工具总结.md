---
title: "hutool工具总结"
date: 2026-12-01
categories:
  - "课程资料"
  - "Java后端开发-轻客管家"
tags:
  - "Java"
  - "MySQL"
  - "异常处理"
  - "SpringBoot"
---

## 引入依赖

首先在pom\.xml引入

```XML
<dependency>
    <groupId>cn.hutool</groupId>
    <artifactId>hutool-all</artifactId>
    <version>5.8.44</version>
</dependency>
```

## 字符串与日期时间处理

### 字符串工具：StrUtil

**核心用途**：安全处理字符串，告别空指针、索引越界等新手高频坑，是开发中用得最多的工具类。

**高频方法**：

- `isBlank()/isNotBlank()`：判空（自动识别空格、制表符等空白，比原生 `isEmpty` 更实用）

- `sub()`：安全截取字符串（索引越界不会报错）

- `removePrefix()/removeSuffix()`：移除前缀 / 后缀

- `format()`：字符串模板拼接，比 `+` 拼接更优雅

**代码示例**：

```Java
import cn.hutool.core.util.StrUtil;

// 1. 安全判空（避免空指针异常）
boolean isEmpty = StrUtil.isBlank("  ");  // true
boolean hasContent = StrUtil.isNotBlank("hello"); // true

// 2. 安全截取（索引越界也不会报错）
String str = StrUtil.sub("abcdefg", 0, 3); // "abc"

// 3. 移除文件后缀
String fileName = StrUtil.removeSuffix("user_info.pdf", ".pdf"); // "user_info"

// 4. 模板字符串拼接
String result = StrUtil.format("用户：{}，年龄：{}", "张三", 20);
// 输出：用户：张三，年龄：20
```

### 日期时间工具：DateUtil

**核心用途**：替代原生笨重的 `Date`/`Calendar`，日期格式化、转换、计算一行代码搞定，SpringBoot 中做时间查询、数据展示高频使用。

**高频方法**：

- `date()`：获取当前时间

- `format()`：日期转字符串（指定格式）

- `parse()`：字符串转日期

- `offsetDay()/offsetMonth()`：日期加减天 / 月

- `between()`：计算两个日期的时间差

```Java
import cn.hutool.core.date.DateUtil;
import cn.hutool.core.date.DateUnit;
import java.util.Date;

// 1. 当前时间格式化（最常用）
String now = DateUtil.format(DateUtil.date(), "yyyy-MM-dd HH:mm:ss");
// 输出：2026-08-28 15:30:00

// 2. 字符串转日期
Date birthday = DateUtil.parse("2000-01-01", "yyyy-MM-dd");

// 3. 日期计算：3天后的时间
Date after3Days = DateUtil.offsetDay(DateUtil.date(), 3);

// 4. 计算两个日期相差多少天
long days = DateUtil.between(
    DateUtil.parse("2026-08-01"),
    DateUtil.parse("2026-08-28"),
    DateUnit.DAY
); // 27
```

## 集合与文件 IO 工具

### 集合工具：CollUtil

**核心用途**：集合判空、分页、过滤、合并，SpringBoot 中查询数据库返回 List 后几乎必用。

**高频方法**：

- `isEmpty()/isNotEmpty()`：集合判空（新手最容易忘判空导致空指针）

- `page()`：内存分页（小数据量分页不用写 SQL）

- `filter()`：按条件过滤集合

- `distinct()`：集合去重

```Java
import cn.hutool.core.collection.CollUtil;
import java.util.Arrays;
import java.util.List;

List<String> list = Arrays.asList("a", "b", "c", "a");

// 1. 安全判空
boolean empty = CollUtil.isEmpty(list); // false

// 2. 内存分页（第1页，每页2条）
List<String> pageList = CollUtil.page(1, 2, list);

// 3. 集合去重
List<String> distinctList = CollUtil.distinct(list); // [a, b, c]
```

### 文件 IO 工具：FileUtil / IoUtil

**核心用途**：文件读写、复制、删除、上传下载，自动关闭流，避免资源泄露，比原生 IO 简单 10 倍。

**高频方法**：

- `readUtf8String()`：读取文本文件内容

- `writeUtf8String()`：写入文本到文件

- `copyFile()`：复制文件

- `getSuffix()`：获取文件后缀名

**代码示例**：

```Java
import cn.hutool.core.io.FileUtil;

// 1. 一行读取整个文本文件
String content = FileUtil.readUtf8String("D:/test.txt");

// 2. 写入内容到文件
FileUtil.writeUtf8String("Hello Hutool", "D:/output.txt");

// 3. 获取文件后缀
String suffix = FileUtil.getSuffix("user_avatar.png"); // "png"
```

## 校验与 JSON 工具

### 正则校验工具：Validator

**核心用途**：接口参数校验，比如手机号、邮箱、身份证是否合法，不用自己写正则。

**高频方法**：

- `isMobile()`：校验手机号

- `isEmail()`：校验邮箱

- `isIdCard()`：校验身份证号

```Java
import cn.hutool.core.util.Validator;

// 校验手机号
boolean isMobile = Validator.isMobile("13800138000"); // true

// 校验邮箱
boolean isEmail = Validator.isEmail("test@163.com"); // true
```

### JSON 工具：JSONUtil

**核心用途**：JSON 和 Java 对象互转，比 SpringBoot 默认的 Jackson 上手更简单，调试、接口传参常用。

**高频方法**：

- `toJsonStr()`：对象转 JSON 字符串

- `toBean()`：JSON 字符串转 Java 对象

- `parseArray()`：JSON 数组转 List

```Java
import cn.hutool.json.JSONUtil;

// User 为本项目中的用户实体，需自行定义 id/username/age 字段
User user = new User(1L, "张三", 20);

// 1. 对象转JSON字符串
String json = JSONUtil.toJsonStr(user);
// 输出：{"id":1,"username":"张三","age":20}

// 2. JSON字符串转对象
User user1 = JSONUtil.toBean(json, User.class);
```

## Spring 上下文工具：SpringUtil

**核心用途**：在非 Spring 管理的类（比如工具类、普通实体类）中获取 Spring 容器里的 Bean。

存放在IOC容器里面的对象 称之为 bean spring 统一创建，统一查找

**代码示例**：

```Java
import cn.hutool.extra.spring.SpringUtil;

// 1. 最常用：按类型获取UserService
UserService userService = SpringUtil.getBean(UserService.class);
userService.getUserById(1L);

// 2. 按名称获取（多实现类场景用）
// 比如UserService有两个实现类：UserServiceImpl、AdminServiceImpl
UserService adminService = SpringUtil.getBean("adminServiceImpl");
```
