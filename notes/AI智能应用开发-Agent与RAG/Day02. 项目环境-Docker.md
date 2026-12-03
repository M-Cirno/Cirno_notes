---
title: "Day02. 项目环境-Docker"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI智能应用开发-Agent与RAG"
tags:
  - "部署"
  - "RAG"
  - "Agent"
outline: [2, 4]
---

# Day02. 项目环境-Docker

## 1. 本节要点

- 传统部署方式存在命令多、安装包难找、步骤易错三大痛点，且强依赖服务器运行环境
- Docker 通过「镜像」与「容器」实现跨系统、免环境依赖的快速部署
- 掌握 Docker 常见命令（pull / run / stop / ps / exec 等）与数据卷挂载
- 理解镜像的分层结构（Layer）与通过 Dockerfile 自定义镜像
- 使用自定义网络，让容器间以容器名互联，避免写死 IP
- 使用 Docker Compose 通过一个 yml 文件编排并一键部署多服务

> 环境说明：课程统一在提供的 CentOS 虚拟机中**已安装好 Docker**。开始前需要先关闭防火墙并重启 Docker 服务：

```Python
systemctl stop firewalld
systemctl disable firewalld

# 重启
systemctl restart docker
```

如需在其它机器自行安装 Docker，可参考附录的 Docker 安装文档。

## 2. 为什么需要 Docker

传统方式部署一个项目，往往要经历：搜索并下载安装包、上传到 Linux、解压配置环境、安装、初始化配置等步骤。项目进入实战阶段后，动辄需要部署十几台、几十台甚至上百台服务，而**由于每台服务器的运行环境不同，写好的安装流程、部署脚本并不一定能在每台服务器上正常运行**，极易出错，给部署运维带来很大困难。

Docker 技术可以让项目部署摆脱对服务器环境的依赖，大幅简化部署流程。即便你不熟悉 Linux，也能**轻松部署各种常见软件与项目**。

## 3. 快速入门：部署 MySQL

### 3.1 传统方式 vs Docker 方式

传统方式部署 MySQL 大致需要：

- 搜索并下载 MySQL 安装包
- 上传至 Linux 环境
- 解压和配置环境
- 安装
- 初始化和配置

而使用 Docker，仅需一条命令（建议直接复制执行）：

```PowerShell
docker run -d \
  --name mysql \
  -p 3307:3306 \
  -e TZ=Asia/Shanghai \
  -e MYSQL_ROOT_PASSWORD=123 \
  mysql:8.0
```

运行效果如下（资料中已提前下载好 mysql 8.0 版本镜像）：

![image.png](图片/Day02/image%203.png)

MySQL 安装完毕，通过任意客户端工具即可连接。

执行命令后，Docker 会自动搜索并下载 MySQL，然后自动运行，无需手动干预。这种方式**完全不用考虑操作系统环境**——无论 CentOS、Ubuntu、macOS，还是装了 WSL 的 Windows，都可以用这条命令安装 MySQL。不同操作系统下安装包、运行环境、配置都各不相同，手动安装必须逐一解决；而 Docker 自动完成这一切。

### 3.2 镜像与容器

这里下载的不是安装包，而是**镜像（Image）**。镜像中不仅包含 MySQL 本身，还包含其运行所需的环境、配置、系统级函数库。因此它在运行时拥有独立的环境，可以跨系统运行，也无需再次手动配置环境。这套独立运行的隔离环境称为**容器（Container）**。

- 镜像：英文是 image
- 容器：英文是 container

> Docker 安装软件的过程，就是自动搜索下载镜像，然后创建并运行容器的过程。

Docker 会根据命令中的镜像名称自动搜索并下载镜像。镜像来自 Docker 官方提供的镜像社区：https://hub.docker.com 。官方提供基础镜像，各大软件公司在基础镜像上制作自家软件镜像并存放于此。基本上常用软件都能在这里找到，也可以自己制作并上传（**但该网站目前国内已无法访问**）。

像这种提供存储、管理 Docker 镜像的服务器，称为 **Docker Registry**（镜像仓库）。Docker Hub 是官方仓库，阿里云、华为云等提供第三方仓库，也可以自建私有镜像仓库。官方仓库在国外，下载速度慢，一般使用第三方仓库的镜像加速功能；企业机密项目则往往采用私有镜像仓库。

镜像来源有两种：

- 基于官方基础镜像自己制作
- 直接去 Docker Registry 下载

总结：Docker 包含一个后台服务，你可以用 Docker 命令告诉它快速部署指定应用。部署时，它先搜索并下载应用对应的镜像，再根据镜像创建并运行容器，部署即完成。

![image.png](图片/Day02/image%204.png)

## 4. 命令解读

对第 3 节使用的命令逐参数解读：

```PowerShell
docker run -d \
  --name mysql \
  -p 3307:3306 \
  -e TZ=Asia/Shanghai \
  -e MYSQL_ROOT_PASSWORD=123 \
  mysql:8.0
```

> **解读：**
>
> - `docker run -d` ：创建并运行一个容器，`-d` 让容器以后台进程运行
> - `--name mysql` ：给容器起名为 `mysql`，也可叫别的
> - `-p 3307:3306` ：设置端口映射
>   - **容器是隔离环境**，外界不可直接访问。但可以把宿主机端口映射到容器内端口，访问宿主机指定端口即访问容器内端口。
>   - 容器内端口由容器内进程决定，例如 MySQL 进程默认端口是 3306，因此容器内端口一定是 3306；宿主机端口可任意指定，一般与容器内保持一致。
>   - 格式： `-p 宿主机端口:容器内端口`，示例中把宿主机 3307 映射到容器内 3306。
> - `-e TZ=Asia/Shanghai` ：配置容器内进程运行时的参数
>   - 格式：`-e KEY=VALUE`，KEY 和 VALUE 都由容器内进程决定。
>   - 案例中，`TZ=Asia/Shanghai` 设置时区；`MYSQL_ROOT_PASSWORD=123` 设置 MySQL 默认密码。
> - `mysql:8.0` ：设置**镜像**名称，Docker 据此搜索并下载镜像
>   - 格式：`REPOSITORY:TAG`，例如 `mysql:8.0`，`REPOSITORY` 为镜像名，`TAG` 为版本号。
>   - 未指定 `TAG` 时默认最新版本，即 `mysql:latest`。

镜像名称要到 Docker Registry 中寻找，镜像运行时的配置要参考镜像帮助文档，这些在 Docker Hub 或软件官网中都能找到。安装其它软件时，同样到 Docker Registry 寻找对应的镜像名称和版本，阅读相关配置即可。

## 5. Docker 基础

### 5.1 常见命令

最常用的 Docker 命令如下：

| **命令**       | **说明**                       | **文档地址**                                                                    |
| -------------- | ------------------------------ | ------------------------------------------------------------------------------- |
| docker pull    | 拉取镜像                       | [docker pull](https://docs.docker.com/engine/reference/commandline/pull/)       |
| docker push    | 推送镜像到 DockerRegistry      | [docker push](https://docs.docker.com/engine/reference/commandline/push/)       |
| docker images  | 查看本地镜像                   | [docker images](https://docs.docker.com/engine/reference/commandline/images/)   |
| docker rmi     | 删除本地镜像                   | [docker rmi](https://docs.docker.com/engine/reference/commandline/rmi/)         |
| docker run     | 创建并运行容器（不能重复创建） | [docker run](https://docs.docker.com/engine/reference/commandline/run/)         |
| docker stop    | 停止指定容器                   | [docker stop](https://docs.docker.com/engine/reference/commandline/stop/)       |
| docker start   | 启动指定容器                   | [docker start](https://docs.docker.com/engine/reference/commandline/start/)     |
| docker restart | 重新启动容器                   | [docker restart](https://docs.docker.com/engine/reference/commandline/restart/) |
| docker rm      | 删除指定容器                   | [docker rm](https://docs.docker.com/engine/reference/commandline/rm/)           |
| docker ps      | 查看容器                       | [docker ps](https://docs.docker.com/engine/reference/commandline/ps/)           |
| docker logs    | 查看容器运行日志               | [docker logs](https://docs.docker.com/engine/reference/commandline/logs/)       |
| docker exec    | 进入容器                       | [docker exec](https://docs.docker.com/engine/reference/commandline/exec/)       |
| docker save    | 保存镜像到本地压缩文件         | [docker save](https://docs.docker.com/engine/reference/commandline/save/)       |
| docker load    | 加载本地压缩文件到镜像         | [docker load](https://docs.docker.com/engine/reference/commandline/load/)       |
| docker inspect | 查看容器详细信息               | [docker inspect](https://docs.docker.com/engine/reference/commandline/inspect/) |

![image.png](图片/Day02/image%201.png)

**补充：** 默认情况下，每次重启虚拟机都需要手动启动 Docker 和其中的容器。可通过命令实现开机自启：

```PowerShell
# Docker开机自启
systemctl enable docker

# Docker容器开机自启
docker update --restart=always [容器名/容器id]
```

### 5.2 命令演示（Nginx）

以 Nginx 为例演示上述命令：

```PowerShell
# 第1步，去DockerHub查看nginx镜像仓库及相关信息

# 第2步，拉取Nginx镜像 (本地已经有了，不要拉取了)
~~docker pull nginx:alpine~~

# 第3步，查看镜像
docker images

# 第4步，创建并允许Nginx容器
docker run -d --name nginx -p 80:80 nginx:alpine

# 第5步，查看运行中容器
docker ps

# 也可以加格式化方式访问，格式会更加清爽
docker ps --format "table {{.ID}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}\t{{.Names}}"

# 第6步，访问网页，地址：http://虚拟机地址

# 第7步，停止容器
docker stop nginx

# 第8步，查看所有容器
docker ps -a

# 第9步，再次启动nginx容器
docker start nginx

# 第10步，再次查看容器
docker ps

# 第11步，查看容器详细信息，容器的一些配置信息
docker inspect nginx

# 第12步，进入容器,查看容器内目录
docker exec -it nginx sh

# 第13步，删除容器
docker rm nginx

# 发现无法删除，因为容器运行中，强制删除容器
docker rm -f nginx
```

### 5.3 数据卷

容器是隔离环境，容器内程序的文件、配置、运行时产生的数据都在容器内部，读写容器内文件非常不便。例如：

- 升级 MySQL 版本需要销毁旧容器，数据岂不是跟着被销毁了？
- MySQL、Nginx 容器运行后，要修改其中某些配置该怎么办？
- 想让 Nginx 代理你的静态资源怎么办？

因此，容器提供程序的运行环境，但**程序运行产生的数据、程序运行依赖的配置都应该与容器解耦**。

#### 介绍

**数据卷（volume）**是一个虚拟目录，是**容器内目录**与**宿主机目录**之间映射的桥梁。

以 Nginx 为例，其内有两个关键目录：

- `html`：放置静态资源
- `conf`：放置配置文件

要让 Nginx 代理静态资源，最好放到 `html` 目录；要修改 Nginx 配置，最好找到 `conf` 下的 `nginx.conf` 文件。但容器运行的 Nginx 所有文件都在容器内部，必须利用数据卷将这两个目录与宿主机目录关联，方便操作。

![image.png](图片/Day02/image%202.png)

上图中：

- 创建了两个数据卷：`conf`、`html`。
- Nginx 容器内的 `conf` 目录和 `html` 目录分别与两个数据卷关联。
- 数据卷 `conf` 和 `html` 分别指向宿主机的 `/var/lib/docker/volumes/conf/_data` 目录和 `/var/lib/docker/volumes/html/_data` 目录。

这样，容器内 `conf` 和 `html` 目录就与宿主机对应目录关联起来，称为**挂载**。操作宿主机的 `/var/lib/docker/volumes/html/_data` 即操作容器内 `/usr/share/nginx/html/_data` 目录；把静态资源放入宿主机对应目录，就能被 Nginx 代理。

**小提示：** `/var/lib/docker/volumes` 是默认存放所有容器数据卷的目录，其下再根据数据卷名称创建新目录，格式为 `/数据卷名/_data`。

**为什么不让容器目录直接指向宿主机目录？**

- 直接指向宿主机目录会与宿主机强耦合，切换环境时宿主机目录可能改变。容器一旦创建，目录挂载就无法修改，容器将无法正常工作。
- 容器指向数据卷（一个逻辑名称），数据卷再指向宿主机目录，就不存在强耦合。宿主机目录改变时，只需改变数据卷与宿主机目录之间的映射关系即可。

不过，数据卷目录较深不好寻找，通常也**允许让容器直接与宿主机目录挂载而不使用数据卷**（见 5.3.3 小节）。

#### 数据卷命令

| **命令**              | **说明**             | **文档地址**                                                                                  |
| --------------------- | -------------------- | --------------------------------------------------------------------------------------------- |
| docker volume create  | 创建数据卷           | [docker volume create](https://docs.docker.com/engine/reference/commandline/volume_create/)   |
| docker volume ls      | 查看所有数据卷       | [docker volume ls](https://docs.docker.com/engine/reference/commandline/volume_ls/)           |
| docker volume rm      | 删除指定数据卷       | [docker volume prune](https://docs.docker.com/engine/reference/commandline/volume_prune/)     |
| docker volume inspect | 查看某个数据卷的详情 | [docker volume inspect](https://docs.docker.com/engine/reference/commandline/volume_inspect/) |
| docker volume prune   | 清除未使用的数据卷   | [docker volume prune](https://docs.docker.com/engine/reference/commandline/volume_prune/)     |

注意：容器与数据卷的挂载要在创建容器时配置，已创建好的容器不能设置数据卷。且**创建容器时若数据卷不存在，会自动创建**。

**演示：Nginx 的 html 目录挂载**

```PowerShell
# 1.首先创建容器并指定数据卷，注意通过 -v 参数来指定数据卷
docker run -d --name nginx -p 80:80 -v html:/usr/share/nginx/html nginx:alpine

# 2.然后查看数据卷
docker volume ls

# 3.查看数据卷详情
docker volume inspect html

# 4.查看/var/lib/docker/volumes/html/_data目录
ll /var/lib/docker/volumes/html/_data

# 5.进入该目录，并随意修改index.html内容
cd /var/lib/docker/volumes/html/_data
vi index.html

# 6.打开页面，查看效果

# 7.进入容器内部，查看/usr/share/nginx/html目录内的文件是否变化
docker exec -it nginx sh
```

**演示：MySQL 的匿名数据卷**

```PowerShell
# 1.查看MySQL容器详细信息
docker inspect mysql

# 关注其中.Config.Volumes部分和.Mounts部分
```

关注 `.Config.Volumes` 部分：

```PowerShell
{
  "Config": {
    // ... 略
    "Volumes": {
      "/var/lib/mysql": {}
    }
    // ... 略
  }
}
```

该容器声明了一个本地目录需要挂载数据卷，但**数据卷未定义**，这就是匿名卷。

再看 `.Mounts` 部分：

```PowerShell
{
  "Mounts": [
    {
      "Type": "volume",
      "Name": "29524ff09715d3688eae3f99803a2796558dbd00ca584a25a4bbc193ca82459f",
      "Source": "/var/lib/docker/volumes/29524ff09715d3688eae3f99803a2796558dbd00ca584a25a4bbc193ca82459f/_data",
      "Destination": "/var/lib/mysql",
      "Driver": "local",
    }
  ]
}
```

关键属性：

- Name：数据卷名称。定义容器时未设置，这里就是匿名卷自动生成的 hash 值。
- Source：宿主机目录
- Destination：容器内的目录

上述配置将容器内 `/var/lib/mysql` 与数据卷 `29524ff0...` 挂载，宿主机中生成 `/var/lib/docker/volumes/29524ff0.../_data` 目录，使用方式与普通数据卷无差别。

查看该目录下的 MySQL data 文件：

```PowerShell
ls -l /var/lib/docker/volumes/29524ff09715d3688eae3f99803a2796558dbd00ca584a25a4bbc193ca82459f/_data
```

注意：每个不同的镜像，创建容器后内部有哪些目录可挂载，可参考 Docker Hub 对应页面。

#### 挂载本地目录或文件

数据卷目录结构较深，操作不便。很多情况下会直接将容器目录与宿主机指定目录挂载。挂载语法与数据卷类似：

```PowerShell
# 挂载本地目录
-v 本地目录:容器内目录

# 挂载本地文件
-v 本地文件:容器内文件
```

**注意**：本地目录或文件必须以 `/` 或 `./` 开头，若直接以名字开头，会被识别为数据卷名而非本地目录名。

**例如：**

```PowerShell
-v mysql:/var/lib/mysql # 会被识别为一个数据卷叫mysql，运行时会自动创建这个数据卷

-v ./mysql:/var/lib/mysql # 会被识别为当前目录下的mysql目录，运行时如果不存在会创建目录
```

**演示：删除并重新创建 mysql 容器，完成本地目录挂载：**

- 挂载 `/root/mysql/data` 到容器内 `/var/lib/mysql` 目录
- 挂载 `/root/mysql/init` 到容器内 `/docker-entrypoint-initdb.d` 目录（初始化 SQL 脚本目录）
- 挂载 `/root/mysql/conf` 到容器内 `/etc/mysql/conf.d` 目录（MySQL 配置文件目录）

课前资料中已准备好 mysql 的 `init`、`conf`、`data` 目录：

![image.png](图片/Day02/image%207.png)

可直接将其上传到 Linux 服务器的 `/root/mysql` 目录下。

![image.png](图片/Day02/image.png)

最终执行指令如下：

```PowerShell
docker run -d \
--name mysql \
-p 3306:3306 \
-e MYSQL_ROOT_PASSWORD=123 \
-e TZ=Asia/Shanghai \
-v /root/mysql/data:/var/lib/mysql \
-v /root/mysql/init:/docker-entrypoint-initdb.d \
-v /root/mysql/conf:/etc/mysql/conf.d \
mysql:8.0
```

### 5.4 自定义镜像

前面一直使用别人准备好的镜像。若要部署一个 Python 项目，把它打包为镜像该怎么做？

#### 镜像结构

自定义镜像必须先了解镜像结构。镜像能让我们快速跨操作系统部署应用而忽略其运行环境、配置，正是因为镜像中包含了程序运行需要的系统函数库、环境、配置、依赖。

因此，自定义镜像本质就是依次准备好程序运行的基础环境、依赖、应用本身、运行配置等文件，并打包而成。

以从 0 部署一个 Python 应用为例，大致流程：

- 准备一个 Linux 服务（CentOS 或 Ubuntu 均可）
- 安装 python
- 安装 uv
- 上传 python 项目
- 运行

打包镜像也分这几步：

- 准备 Linux 运行环境（仅需基础运行环境，无需完整操作系统）
- 安装 python
- 安装 uv
- 上传 Python 源码
- 运行

上述每一步操作都在生产一些文件（系统运行环境、函数库、配置最终都是磁盘文件），所以**镜像就是一堆文件的集合**。

镜像文件不是随意堆放，而是按操作步骤分层叠加而成，每一层形成的文件单独打包并标记唯一 id，称为 **Layer（层）**。构建时若某些层别人已制作过，就可直接拷贝使用，无需重复制作。

例如第一步的 Linux 运行环境通用性很强，Docker 官方制作了只包含 Linux 运行环境的镜像。制作项目镜像时无需重复制作，直接使用官方 CentOS 或 Ubuntu 镜像作为基础镜像，再搭建其它层，逐层搭建，最终项目镜像结构如下：

![image.png](图片/Day02/image%208.png)

不一定要从基础 Linux 系统作为基础镜像，理论上可把任何其它镜像作为基础再开发：

- Python 应用多，官方提供了现成的 Python 基础镜像
- Java 应用多，官方提供了现成的 Java 基础镜像

Python 最常见的基础镜像：

- python 官方镜像：python:3.12-slim
- dhi.io 镜像：dhi.io/python

#### Dockerfile

制作镜像需逐层处理和打包，比较复杂。Docker 提供了自动打包功能：只需把每一层要做的事情用固定语法写下来，交给 Docker 执行。这种**记录镜像结构的文件**称为 **Dockerfile**。

常用指令：

| **指令**   | **说明**                                       | **示例**                                              |
| ---------- | ---------------------------------------------- | ----------------------------------------------------- |
| **FROM**   | **指定基础镜像**                               | **FROM centos:7**                                     |
| ENV        | 设置环境变量，可在后面指令使用                 | ENV key value                                         |
| COPY       | 拷贝本地文件到镜像的指定目录                   | COPY ./hm.tar /tmp                                    |
| RUN        | 执行 Linux 的 shell 命令，一般是安装过程的命令 | RUN tar -xvf /tmp/hm.tar && pip install uv && uv sync |
| EXPOSE     | 指定容器运行时监听的端口，给镜像使用者看       | EXPOSE 8000                                           |
| ENTRYPOINT | 镜像中应用的启动命令，容器运行时调用           | ENTRYPOINT uv run xxx                                 |

例如，基于 python:3.12-slim 构建 Python 应用，其 Dockerfile 如下：

```PowerShell
# 使用 python:3.12-slim 作为基础镜像
FROM python:3.12-slim

# 设定应用目录
WORKDIR /app

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# 拷贝依赖管理文件
COPY pyproject.toml ./

# 安装依赖
RUN uv sync --no-dev

# 拷贝源码
COPY src/ ./src/

# 暴露端口
EXPOSE 8000

# 运行命令
ENTRYPOINT ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Dockerfile 编写好后，使用如下命令构建镜像：

```PowerShell
docker build -t 镜像名 .
```

- `-t` ：给镜像起名，格式依然是 repository:tag，不指定 tag 时默认为 latest
- `.` ：指定 Dockerfile 所在目录，当前目录则指定为 `.`

**演示：** 以之前上传的 backend 项目为例，其中已准备好 dockerfile，直接执行：

```Shell
docker build -t backend .
```

![image.png](图片/Day02/image%205.png)

查看镜像列表，构建成功：

![image.png](图片/Day02/image%209.png)

启动试试：

```Shell
docker run --name rb -p 8000:8000 --env-file .env.prod  -d backend
```

### 5.5 网络互联

上节课创建了 Python 项目容器，而 Python 项目往往需要访问 MySQL、Redis 等中间件。容器之间能否互相访问？测试一下。

先查看 MySQL 容器详细信息，重点关注网络 IP 地址：

```PowerShell
# 1.用基本命令，寻找Networks.bridge.IPAddress属性
docker inspect mysql

# 也可以使用format过滤结果
docker inspect --format='{{range .NetworkSettings.Networks}}{{println .IPAddress}}{{end}}' mysql

# 得到IP地址如下：
172.17.0.2

# 2.然后通过命令进入
docker exec -it nginx sh

# 3.在容器内，通过ping命令测试网络
ping 172.17.0.2

# 结果
PING 172.17.0.2 (172.17.0.2) 56(84) bytes of data.
64 bytes from 172.17.0.2: icmp_seq=1 ttl=64 time=0.053 ms
64 bytes from 172.17.0.2: icmp_seq=2 ttl=64 time=0.059 ms
64 bytes from 172.17.0.2: icmp_seq=3 ttl=64 time=0.058 ms
```

发现可以互联。但容器的网络 IP 是虚拟 IP，值并不固定绑定某个容器。若在开发时写死某个 IP，部署时 MySQL 容器 IP 可能变化，连接会失败。

因此要学习 Docker 网络，给容器设定网络参数。

常见命令：

| **命令**                  | **说明**                 |
| ------------------------- | ------------------------ |
| docker network create     | 创建一个网络             |
| docker network ls         | 查看所有网络             |
| docker network rm         | 删除指定网络             |
| docker network prune      | 清除未使用的网络         |
| docker network connect    | 使指定容器连接加入某网络 |
| docker network disconnect | 使指定容器连接离开某网络 |
| docker network inspect    | 查看网络详细信息         |

在自定义网络中，**容器可以用容器名互联**。

**演示：自定义网络**

```PowerShell
# 1.首先通过命令创建一个网络
docker network create itheima

# 2.然后查看网络
docker network ls

# 结果：
NETWORK ID     NAME      DRIVER    SCOPE
639bc44d0a87   bridge    bridge    local
403f16ec62a2   itheima     bridge    local
0dc0f72a0fbb   host      host      local
cd8d3e8df47b   none      null      local
# 其中，除了itheima以外，其它都是默认的网络

# 3.让 rb 和 mysql 都加入该网络
# 3.1.mysql容器，加入 itheima 网络
docker network connect itheima mysql

# 3.2.nginx容器, 加入 itheima 网络
docker network connect itheima nginx

# 4.进入dd容器，尝试利用别名访问db
# 4.1.进入容器
docker exec -it nginx sh

# 4.2.用容器名访问
ping mysql

# 结果：
PING mysql (172.18.0.2) 56(84) bytes of data.
64 bytes from mysql.itheima (172.18.0.2): icmp_seq=1 ttl=64 time=0.044 ms
64 bytes from mysql.itheima (172.18.0.2): icmp_seq=2 ttl=64 time=0.054 ms
```

现在无需记住 IP 地址也能实现容器互联。

让 rb 也加入网络：

```Python
# 先删除旧容器
docker rm rb

# 再重新创建rb，并且加入网络
docker run --name rb -p 8000:8000 --env-file .env.prod --network itheima -d backend
```

## 6. Docker Compose

一个大型项目往往需要数十个、上百个不同的服务，全部手动管理太复杂。

Docker Compose 可以帮助我们实现**多个相互关联的 Docker 容器的快速部署**。它允许用户通过一个单独的 `docker-compose.yml` 模板文件（YAML 格式）来定义一组相关联的应用容器。

### 6.1 基本语法

docker-compose 文件中可以定义多个相互关联的应用容器，每个应用容器称为一个服务（service）。service 定义的是应用的运行时参数，因此与 `docker run` 参数非常相似。

以 docker run 部署 Nginx 为例：

```Shell
docker run -d \
 --name chatbot-frontend\
 -v /root/robot/frontend/public:/usr/share/nginx/html \
 -v /root/robot/frontend/nginx.conf:/etc/nginx/nginx.conf \
 --network itheima \
 -p 80:80 \
nginx:alpine
```

用 `docker-compose.yml` 文件定义如下：

```YAML
services:
  frontend:
    image: "nginx:alpine"
    container_name: chatbot-frontend
    ports:
      - "80:80"
    volumes:
      - "/root/robot/frontend/public:/usr/share/nginx/html"
      - "/root/robot/frontend/nginx.conf:/etc/nginx/nginx.conf"
    networks:
      - itheima
networks:
  itheima:
    name: itheima
```

参数对应关系：

| **docker run 参数** | **docker compose 指令** | **说明**   |
| ------------------- | ----------------------- | ---------- |
| --name              | container_name          | 容器名称   |
| -p                  | ports                   | 端口映射   |
| -e                  | environment             | 环境变量   |
| -v                  | volumes                 | 数据卷配置 |
| --network           | networks                | 网络       |

完整示例如下：

```YAML
services:
  mysql:
    image: mysql:8.0
    container_name: chatbot-mysql
    environment:
      MYSQL_ROOT_PASSWORD: MySQL123
      MYSQL_DATABASE: robot
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    container_name: chatbot-backend
    ports:
      - "8000:8000"
    env_file:
      - .env.prod
    depends_on:
      mysql:
        condition: service_healthy

  frontend:
    image: nginx:alpine
    container_name: chatbot-frontend
    ports:
      - "80:80"
    volumes:
      - ./frontend/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./frontend/public:/usr/share/nginx/html:ro
    depends_on:
      - backend

volumes:
  mysql_data:
```

### 6.2 基础命令

编写好 docker-compose.yml 文件即可部署项目。语法：

```YAML
docker compose [OPTIONS] [COMMAND]
```

常见参数与指令：

| **类型** | **参数或指令** | **说明**                                                                              |
| -------- | -------------- | ------------------------------------------------------------------------------------- |
| Options  | -f             | 指定 compose 文件的路径和名称                                                         |
|          | -p             | 指定 project 名称。project 是当前 compose 文件中设置的多个 service 的集合，是逻辑概念 |
| Commands | up             | 创建并启动所有 service 容器                                                           |
|          | down           | 停止并移除所有容器、网络                                                              |
|          | ps             | 列出所有启动的容器                                                                    |
|          | logs           | 查看指定容器的日志                                                                    |
|          | stop           | 停止容器                                                                              |
|          | start          | 启动容器                                                                              |
|          | restart        | 重启容器                                                                              |
|          | top            | 查看运行的进程                                                                        |
|          | exec           | 在指定的运行中容器中执行命令                                                          |

### 6.3 操作演示

1\) 进入 Linux 服务器的 `/usr/local` 目录

```Shell
cd /usr/local
```

2\) 上传资料中 `资料\04.课前代码` 内的 `robot` 文件夹到 `/usr/local/` 目录：

![image.png](图片/Day02/image%206.png)

**注意**：robot 目录中提供的 `.env.prod` 文件里的 `DEEPSEEK_API_KEY` 需替换成自己的。

3\) 进入 robot 目录，执行如下指令，基于 Docker Compose 部署项目

```YAML
docker compose up -d
```

**注意**：启动前一定要先停掉本机的 MySQL、Nginx、robot-api 服务，避免端口冲突

```Shell
systemctl stop mysqld
systemctl stop robot-api
/usr/local/nginx/sbin/nginx -s stop
```

![image.png](图片/Day02/image%2010.png)

项目启动完毕后，即可启动服务器测试。
