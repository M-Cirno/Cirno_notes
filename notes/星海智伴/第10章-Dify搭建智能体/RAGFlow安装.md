---
title: "RAGFlow安装"
date: 2026-12-19
description: "RAGFlow 源码部署、与 Dify 的端口冲突处理及大模型接入。"
categories:
  - "课程资料"
  - "星海智伴"
tags:
  - "RAG"
  - "部署"
---

## 环境准备

注意：由于这几个镜像占用内存较大，建议把虚拟机的内存调大，8G 左右即可。

![image.png](./图片/RAGFlow安装/image%206.png)

## 下载github项目源码

https://github.com/infiniflow/ragflow.git

![image.png](./图片/RAGFlow安装/image%208.png)

然后解压 `ragflow-main.zip` 压缩包（当天资料中已提供，最好创建一个目录）：

```bash
unzip ragflow-0.24.0.zip
```

由于前面我们已经安装了 Dify 项目，这两个项目都依赖了 redis，且 web 端的端口都是默认 80 端口，因此，为了避免冲突，我们需要修改 ragflow-main 目录下的相关配置文件。

## 修改配置信息

修改 web 访问默认端口，修改文件位置：`ragflow-main/docker/docker-compose.yml` 文件

**原来的**

![image.png](./图片/RAGFlow安装/image%201.png)

**修改后的**

![image.png](./图片/RAGFlow安装/image%2011.png)

### 修改redis配置

修改 `ragflow-main/docker/.env` 文件

**原来的**

![image.png](./图片/RAGFlow安装/image%2014.png)

**修改后的**

![image.png](./图片/RAGFlow安装/image%2012.png)

修改 `ragflow-main/docker/docker-compose-base.yml` 文件（已完成）

**原来的**

![image.png](./图片/RAGFlow安装/image%2010.png)

**修改后的**

![image.png](./图片/RAGFlow安装/image%205.png)

## 启动服务

进入目录：`/ragflow_dev/ragflow-0.24.0/docker`，执行命令：

```bash
docker compose up -d
```

![image.png](./图片/RAGFlow安装/image%202.png)

时间比较久，需要耐心等待。

## 访问RAGFlow

由于前面我们把 web 端口设置为了 8800 端口，docker 镜像拉取后，等待容器启动完成，在浏览器输入 `192.168.100.128:8800` 即可访问：

![image.png](./图片/RAGFlow安装/image%204.png)

- 用户名：itheima@itcast.cn

- 密码：heima123

至此，ragflow 就安装完成了，注册完成后主页面如下：

![image.png](./图片/RAGFlow安装/image%207.png)

## 接入大模型

![image.png](./图片/RAGFlow安装/image%209.png)

![image.png](./图片/RAGFlow安装/image%203.png)

![image.png](./图片/RAGFlow安装/image%2013.png)

![image.png](./图片/RAGFlow安装/image.png)
