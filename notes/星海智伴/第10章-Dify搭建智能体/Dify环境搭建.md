---
title: "Dify环境搭建"
date: 2026-12-19
description: "Dify 源码部署、启动初始化与通义千问等大模型接入。"
categories:
  - "课程资料"
  - "星海智伴"
tags:
  - "Agent"
  - "部署"
---

## 安装Dify环境

### 下载Dify项目压缩包

GitHub 地址：https://github.com/langgenius/dify/tree/main

![image.png](./图片/Dify环境搭建/image%207.png)

对应源码包已提前放在当天资料中。

### 解压源码包

```bash
cd /root
mkdir dev
```

把 dify 源码上传到服务器中，还可以放到 `/root/dev` 目录中：

![image.png](./图片/Dify环境搭建/image%208.png)

解压缩 zip 包：

```bash
# 解压 dify-main.zip 文件
unzip dify-main.zip
```

然后进入 `dev/dify-main/docker` 目录中：

![image.png](./图片/Dify环境搭建/image%205.png)

### .env文件重命名

在 `docker` 目录中找到 `.env.example` 隐藏文件，改名为 `.env`

![image.png](./图片/Dify环境搭建/image%209.png)

```bash
# 可以查看目录中所有的文件，包括隐藏文件
ls -a 

# 改名 .env.example  --->  .env
mv .env.example .env
```

### 运行docker环境

检查 docker compose 是否安装：

```bash
# 检查是否安装，如果查不到版本说明没有安装
 docker compose version
 # 如果没有安装，下载 docker compose
 yum install --downloadonly --downloaddir=. docker-compose-plugin
 # 安装docker compose
 yum localinstall *.rpm
```

在 `/root/dev/dify-main/docker` 目录中执行命令：

```bash
docker compose up -d
```

![image.png](./图片/Dify环境搭建/image%203.png)

> 卸载容器，在这个目录中执行：`docker compose down`

## 启动Dify

在浏览器中输入 http://192.168.100.128/install

首次登录需要进行注册：

![image.png](./图片/Dify环境搭建/image%204.png)

注册之后，可以进入到主页面：

![image.png](./图片/Dify环境搭建/image%206.png)

## 接入大模型

接入的大模型可以有：

- Ollama

- 通义千问

- 深度求索

- 智普AI

- Longcat

- ...

- 点击用户名，选择设置

![image.png](./图片/Dify环境搭建/image%2013.png)

- 接入大模型

![image.png](./图片/Dify环境搭建/image%202.png)

选择模型供应商，然后搜索安装模型供应商，然后点击 **通义千问**，进行安装：

![image.png](./图片/Dify环境搭建/image%2012.png)

> 如果安装失败，可安装几次，即可安装成功

![image.png](./图片/Dify环境搭建/image%2011.png)

- 安装以后，到待配置区

![image.png](./图片/Dify环境搭建/image.png)

- 点击设置

![image.png](./图片/Dify环境搭建/image%2010.png)

凭据名称和 API Key 从阿里百炼平台获取：

![image.png](./图片/Dify环境搭建/image%201.png)
