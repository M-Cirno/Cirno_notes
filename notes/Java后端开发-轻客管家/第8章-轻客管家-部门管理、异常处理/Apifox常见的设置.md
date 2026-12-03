---
title: "Apifox常见的设置"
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

## 新建工程与模块

### 新建工程

- 找到主窗口

- 选择新建项目

- 给项目起名字

如下图所示:

![image.png](图片/ch08-Apifox常见的设置/image%203.png)

![image.png](图片/ch08-Apifox常见的设置/image%202.png)

### 新建模块

- 选择\+号

- 选择模块

- 给模块起名字

![image.png](图片/ch08-Apifox常见的设置/image%207.png)

## 新建接口

- 在对应的模块的接口一栏选择三个点

- 选择新建HTTP接口

- 设置接口的请求路径

- 设置接口请求方式

- 设置接口的请求参数

- 设置接口的响应结果

![image.png](图片/ch08-Apifox常见的设置/image%201.png)

![image.png](图片/ch08-Apifox常见的设置/image%2014.png)

![image.png](图片/ch08-Apifox常见的设置/image%204.png)

## 导出与导入接口

### 导出接口

- 选择要导出的模块, 点击右侧三个点

- 选择导出

- 一般选择 OpenAPI（Swagger）格式即可

- 一般导出该模块所有的接口

![image.png](图片/ch08-Apifox常见的设置/image%208.png)

![image.png](图片/ch08-Apifox常见的设置/image%209.png)

![image.png](图片/ch08-Apifox常见的设置/image.png)

### 导入接口

- 点击\+号

- 选择导入

- 选择文件的格式

- 将文档拖拽到窗口中完成导入

![image.png](图片/ch08-Apifox常见的设置/image%206.png)

![image.png](图片/ch08-Apifox常见的设置/image%2010.png)

![image.png](图片/ch08-Apifox常见的设置/image%205.png)

![image.png](图片/ch08-Apifox常见的设置/image%2012.png)

## 设置环境

我们每一个请求前面都加入http://localhost:8080 这样的前缀, 如果有天进入线上环境或者进入测试环境, 则每一个接口的请求这个前缀都要变化, 这个是一个不小的工作量, 而apifox可以通过设置环境, 设置统一前缀, 可以统一管理前缀问题, 方便切换环境

- 点击右上角的三条杠

- 选择配置的环境

- 配置统一请求前缀

- 保存

- 切换指定环境

![image.png](图片/ch08-Apifox常见的设置/image%2011.png)

![image.png](图片/ch08-Apifox常见的设置/image%2013.png)
