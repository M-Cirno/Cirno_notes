---
title: "Bug分享"
date: 2026-12-01
categories:
  - "课程资料"
  - "Java后端开发-轻客管家"
tags:
  - "Java"
  - "面向对象"
  - "数据库"
---

# Bug分享

## java安装识别不到命令

由于目录层级配置错误

![image.png](图片/Bug分享/image%204.png)

## idea的快捷键失效

比如 快速格式化，跟QQ的冲突了，注意把其他软件的快捷键关了再重试

## 不知道具体需求要如何入手

![image.png](图片/Bug分享/image%2019.png)

- 如果要写代码，要清楚写在哪个项目

- 还有很多流程上的节点不清晰
  - 什么时候测试

  - 什么时候发预发布环境

  - 什么时候上线

- 还是就是需求不明确应该对接谁？业务逻辑不齐全应该对接谁？

## 数组越界异常

ArrayIndexOutOfBoundsException 数组越界异常

造成的原因

- 访问的下标 超过了数组的长度

![image.png](图片/Bug分享/image%205.png)

结果：

![image.png](图片/Bug分享/image.png)

修复方案

- 下标访问的时候，需要保证下标不要超过数组的长度

## 空指针异常

NullPointerException 空指针异常

造成的原因

- 对象为空，还调用空对象里面的成员变量或者成员方法，导致空指针异常

模拟一个空对象放进数组里面，再从数组获取到对象然后调用这个对象的方法，就会报空指针

![image.png](图片/Bug分享/image%2014.png)

```text
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "com.itheima.demo1.ArrayClass.getAge()" because "arrayClass1" is null
        at com.itheima.demo1.Demo2.main(Demo2.java:30)
```

解决方案

- 使用对象的成员变量或者方法，需要先判空

## 数据格式异常

NumberFormatException 比如 String 转 int ，输入了非法的字符，会报错

![image.png](图片/Bug分享/image%209.png)

## Stream只能用一次

如果多次使用，会报错，IllegalStateException

![image.png](图片/Bug分享/image%2010.png)

## 不可变的List添加元素

UnsupportedOperationException

```Java
List<String> arrList = arrStream.distinct().toList();
```

_如果直接调用 toList\(\) 方法，得到的结果是不可以修改的，不可以新增删除修改数据，如果执意要添加会报错 ：UnsupportedOperationException_

![image.png](图片/Bug分享/image%2023.png)

## 不支持克隆异常

CloneNotSupportedException

![image.png](图片/Bug分享/image%2015.png)

![image.png](图片/Bug分享/image%208.png)

![image.png](图片/Bug分享/image%2021.png)

拷贝的时候重写clone方法，类名后面没有实现接口implements Cloneable是不能调用clone\(\)的，如果直接运行代码会爆红, 如果加上throws CloneNotSupportedException会显示CloneNotSupportedException

而且如果是类名后面implements Cloneable了，但是main方法没有抛出CloneNotSupportedException，也会代码爆红并报错，如下面第一张图

![image.png](图片/Bug分享/image%202.png)

![image.png](图片/Bug分享/image%2018.png)

解决方法：

![image.png](图片/Bug分享/image%2012.png)

![image.png](图片/Bug分享/image%2022.png)

## 递归调用导致栈溢出

StackOverflowError

![image.png](图片/Bug分享/image%201.png)

如果方法内部自己调用自己，且没有正确的终止条件会递归调用导致栈溢出: StackOverflowError

![image.png](图片/Bug分享/image%207.png)

解决方法：

方案一针对这个问题：

调用父类/正确逻辑：浅拷贝时必须调用父类的底层方法，改为 `return super.clone();`

![image.png](图片/Bug分享/image%2011.png)

方案二针对常规递归调用栈溢出问题：

检查递归出口：任何递归方法（自己调自己）都必须在某个条件下 `return` 中断，否则一定会栈溢出。

注意点:

避免无终止的自我调用：递归操作必须具备向基准情形收敛的终止条件，且 `return` 必须返回有效数据（如 `super.clone()`），绝不可直接返回自身调用（`return clone();`），否则将导致无限递归与栈内存溢出。

## 项目模块不正常（不是深黑色）

![image.png](图片/Bug分享/image%2017.png)

![image.png](图片/Bug分享/image%2013.png)

![image.png](图片/Bug分享/image%206.png)

![image.png](图片/Bug分享/image%2016.png)

## xml无法执行

报BindingException

![3b541a7a-a321-454a-bf50-ba6afd08ec9e.png](图片/Bug分享/3b541a7a-a321-454a-bf50-ba6afd08ec9e.png)

排查思路

- 先排查mapper接口的方法，能否在xml中找到，比如说 selectByNameAndAge;如果能找到，继续排查

- 查看配置是否有配置mapper\-locations配置

![26259eb4-2e41-41da-8928-b9b648e2da5b.png](图片/Bug分享/26259eb4-2e41-41da-8928-b9b648e2da5b.png)

## 重复键问题

![image.png](图片/Bug分享/image%2020.png)

SQLIntegrityConstraintViolationException ： java\.sql

- 唯一键重复 ：`DuplicateKeyException`

- 数据权限 / 越权 ：`PermissionDeniedDataAccessException`

- 查询超时 ： `QueryTimeoutException`

- 连接失败 ： `CannotGetJdbcConnectionException`

![image.png](图片/Bug分享/image%203.png)
