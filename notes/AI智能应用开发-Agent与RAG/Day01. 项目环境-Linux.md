---
title: "Day01. 项目环境-Linux"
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

# Day01. 项目环境-Linux

## 1. 本节要点

- Linux 基础：操作系统的定位、版本分类（内核版 / 发行版）、系统结构、目录结构、绝对 / 相对路径。
- 环境准备：在 VMware 中挂载 CentOS 7 虚拟机、拍摄快照、用 FinalShell 通过 SSH 远程连接。
- Linux 常用命令：目录操作、文件查看、拷贝移动、打包压缩、文本编辑（vim）、查找与管道。
- 软件安装：yum 换国内源、安装 uv / MySQL / Nginx，并配置为系统服务。
- 项目部署：将课前提供的聊天机器人（前端 + 后端）部署到 Linux，前端用 Nginx 托管，后端用 uv + uvicorn 运行。

## 2. Linux 概述

### 2.1 什么是 Linux

Linux 是一套免费使用和自由传播的操作系统。常见的桌面操作系统是 Windows 和 macOS，而 Linux 同样是一款操作系统。

作为服务端开发工程师，在企业中开发时经常会用到 MySQL、Redis、MQ 等数据库与中间件，这些软件大多需要安装在 Linux 系统中使用。你作为开发人员，通常需要通过远程工具连接 Linux 操作系统来操作这些软件；在小公司，可能还需要你在服务器上自行安装这些软件。

因此，无论出于企业的用人需求还是个人发展需要，Linux 的基本使用都是服务端开发工程师必备的技能。

学习 Linux 常用指令最有效的方法是：**多敲、问 AI**。

![image.png](图片/Day01/image%2092.png)

课程内容分为四部分：Linux 概述、Linux 常用命令、Linux 软件安装、项目部署。

- Linux 概述
- Linux 常用命令
- Linux 软件安装
- 项目部署

### 2.2 Linux 的发展历史

- Linux 正式发布于 1991 年 10 月 5 日。
- Linux 基于 GPL（General Public License）协议，是一个自由、免费、源码开放的操作系统。
- 最初由芬兰赫尔辛基大学学生 **Linus Torvalds** 开发。他对自己教学中使用的 MINIX 操作系统不满意，于 1991 年 4 月出于个人爱好设计出了 Linux 系统核心，随后发布在芬兰最大的 FTP 服务器上供用户免费下载。不到三年，Linux 就成为了一个功能完善、稳定可靠的操作系统。

![image.png](图片/Day01/image%2057.png)

### 2.3 主流操作系统与 Linux 版本

不同领域的主流操作系统主要分为：桌面操作系统、服务器操作系统、移动设备操作系统、嵌入式操作系统。

#### 2.3.1 Linux 系统版本

Linux 系统的版本分为两种：**内核版** 和 **发行版**。

**1) 内核版**

- 由 Linus Torvalds 及其团队开发、维护。
- 免费、开源。
- 负责控制硬件。

**2) 发行版**

- 基于 Linux 内核版进行扩展。
- 由各个 Linux 厂商开发、维护。
- 有收费版本和免费版本。

日常使用的 Linux 操作系统，实际选择的是 Linux 的发行版本。常见的发行版如下：

![image.png](图片/Day01/image%2070.png)

除了上述发行版，还有其它很多 Linux 发行版，此处不再一一列举。

### 2.4 Linux 系统结构

Linux 系统的结构如下：

- **内核**：系统的心脏，是运行程序和管理磁盘、打印机等硬件设备的核心程序。
- **Shell（壳）**：系统的用户界面，提供用户和内核进行交互操作的一种接口。它接收用户输入的命令并送入内核执行，是一个命令解释器；同时它也是高级编程语言，支持 shell 编程。
- **FILE SYSTEMS（文件系统）**：文件存放在磁盘等存储设备上的组织方法，Linux 支持多种文件系统，如 ext3、ext2、NFS、SMB、iso9660 等。
- **应用程序**：标准 Linux 操作系统都会有一套应用程序，例如 X-Window、Open Office 等。

![image.png](图片/Day01/image%2042.png)

### 2.5 系统安装

#### 2.5.1 安装方式

Linux 系统的安装方式主要包含以下两种：

![image.png](图片/Day01/image%2097.png)

![image.png](图片/Day01/image%2017.png)

**虚拟机**（Virtual Machine）指通过软件模拟的具有完整硬件系统功能、运行在完全隔离环境中的完整计算机系统。常用虚拟机软件：

- VMWare
- VirtualBox
- VMLite WorkStation
- Qemu
- HopeddotVOS

课程中把 Linux 操作系统安装在虚拟机里，使用的虚拟机软件是 **VMware**。

#### 2.5.2 安装 VMware

课程资料中提供了 VMware 的安装程序。找到资料中的 VMware 安装包（exe 文件），双击后按“下一步”安装即可。

![image.png](图片/Day01/image%2068.png)

![image.png](图片/Day01/image%208.png)

> 备注：如果之前安装过，就不用再安装。**不要卸载！不要卸载！不要卸载！**

安装步骤：

![image.png](图片/Day01/image.png)

![image.png](图片/Day01/image%2075.png)

基本上就是点击“下一步”一直安装即可。

#### 2.5.3 挂载 Linux 系统

**1) 配置虚拟网络**

打开 VMware，选择 `编辑` → `虚拟网络编辑器(N)...`。

![image.png](图片/Day01/image%2035.png)

选择 `NAT 模式`，然后选择右下角的 `更改设置`。

![image.png](图片/Day01/image%2019.png)

设置子网 IP 为 **`192.168.150.0`**，然后选择 `应用` → `确定`。

![image.png](图片/Day01/image%207.png)

**2) 解压镜像**

解压 `资料/02.镜像/centos7.zip` 到一个空间较大的磁盘中（目录不要包含中文）。

![image.png](图片/Day01/image%2072.png)

**3) 打开虚拟机**

打开解压目录，双击 `.vmx` 文件，选择以 `Vmware Workstation` 打开。

![image.png](图片/Day01/image%2062.png)

**4) 启动 Linux 服务器**

![image.png](图片/Day01/image%2067.png)

启动过程中，如果出现如下界面，选择 **`我已移动该虚拟机`**。

![image.png](图片/Day01/image%206.png)

**5) 登录服务器**

输入用户名：`root`，密码：`123321`（注意：Linux 系统输入密码时不会显示，输入完毕回车即可登录）。

![image.png](图片/Day01/image%2011.png)

停止虚拟机：

![image.png](图片/Day01/image%2012.png)

### 2.6 生成快照

快照用于保存虚拟机的当前状态，方便在系统损坏时快速恢复。

![image.png](图片/Day01/image%2055.png)

点击拍摄快照：

![image.png](图片/Day01/image%2064.png)

填写快照信息：

![image.png](图片/Day01/image%2086.png)

如果以后把虚拟机玩坏了，直接恢复快照即可：

![image.png](图片/Day01/image%2083.png)

### 2.7 安装 SSH 连接工具

#### 2.7.1 SSH 连接工具介绍

Linux 安装并配置好后，接下来学习 Linux 的基本操作指令。企业开发时，Linux 服务器通常部署在远程机房，你不会每次都跑到机房操作，而是通过 SSH 连接工具进行远程连接操作。

![image.png](图片/Day01/image%2045.png)

SSH（Secure Shell）是建立在应用层基础上的安全协议。常用的 SSH 连接工具：

- Secure CRT
- Final Shell
- Mobar Xterm

课程中使用开源免费的 MobaXterm。

#### 2.7.2 FinalShell 安装

课程资料中提供了 FinalShell 的安装包（**`资料/03.SSH客户端`**）。

![image.png](图片/Day01/image%2033.png)

双击 `.exe` 文件，按正常步骤安装即可。

![image.png](图片/Day01/image%2071.png)

#### 2.7.3 连接 Linux

- 打开 FinalShell，选择 SSH 连接。

![image.png](图片/Day01/image%2010.png)

- 连接服务器，输入服务器信息，IP 固定为：**`192.168.150.101`**，用户名：**`root`**，密码：**`123321`**。

![image.png](图片/Day01/image%209.png)

- 配置完毕后，双击即可连接服务器。

![image.png](图片/Day01/image%2039.png)

然后选择保存密码：

![image.png](图片/Day01/image%2024.png)

看到下面结果，说明连接成功：

![image.png](图片/Day01/image%2073.png)

### 2.8 目录结构

登录 Linux 系统后，先熟悉 Linux 的目录结构。Linux 的目录与 Windows 存在差异：Windows 下是一个个盘符（C 盘、D 盘、E 盘），目录归属于某个盘符；而 Linux 的目录特点如下：

- **/ 是所有目录的顶点**
- **目录结构像一颗倒挂的树**

**Linux 和 Windows 的目录结构对比：**

![image.png](图片/Day01/image%2088.png)

Linux 的目录结构如下：

![image.png](图片/Day01/image%2061.png)

根目录 / 下各个目录的作用及含义：

| **编号** | **目录**  | **含义**                                     |
| -------- | --------- | -------------------------------------------- |
| 1        | **/bin**  | 存放二进制可执行文件                         |
| 2        | **/boot** | 存放系统引导时使用的各种文件                 |
| 3        | **/dev**  | 存放设备文件                                 |
| 4        | **/etc**  | 存放系统配置文件                             |
| 5        | **/home** | 存放系统用户的文件                           |
| 6        | **/lib**  | 存放程序运行所需的共享库和内核模块           |
| 7        | **/opt**  | 额外安装的可选应用程序包所放置的位置         |
| 8        | **/root** | 超级用户目录                                 |
| 9        | **/sbin** | 存放二进制可执行文件，只有 root 用户才能访问 |
| 10       | **/tmp**  | 存放临时文件                                 |
| 11       | **/usr**  | 存放系统应用程序                             |
| 12       | **/var**  | 存放运行时需要改变数据的文件，例如日志文件   |

**绝对路径**：以 `/` 开头的路径，表示从根目录开始寻找。

**相对路径**：以 `.` 开头或者以 `../` 开头，通常从当前目录或者上级目录寻找。

## 3. Linux 常用命令

### 3.1 命令初体验

- Linux 命令格式：`command [-options] [parameter]`
- 说明：
  - `command`：命令名
  - `[-options]`：选项，用于对命令进行控制，可省略（可选），支持两种格式：
    - 长格式：`--help`
    - 短格式：`-h`
  - `[parameter]`：参数，可以是零个、一个或多个（可选）

例如：

![image.png](图片/Day01/image%2079.png)

**使用技巧：**

- Tab 键自动补全
- 连续两次 Tab 键，给出操作提示
- 使用上下箭头快速调出曾经使用过的命令
- 使用 `clear` 命令或 `Ctrl + l` 快捷键实现清屏
- **命令和参数严格区分大小写！**

当不确定某个命令如何使用时，可以使用 `--help` 选项查看帮助文档：

![image.png](图片/Day01/image%2029.png)

### 3.2 目录操作命令

#### 3.2.1 ls

- 作用：显示指定目录下的内容
- 语法：`ls [-al] [dir]`
- 说明：
  - `-a` 显示所有文件及目录（`.` 开头的隐藏文件也会列出）
  - `-l` 除文件名称外，同时将文件型态（d 表示目录，`-` 表示文件）、权限、拥有者、文件大小等信息详细列出
- 注意：由于使用 `ls` 时经常需要加入 `-l` 选项，Linux 为 `ls -l` 命令提供了简写方式，即 `ll`
- 常见用法：
  - `ls -al` 查看当前目录的所有文件及目录详细信息
  - `ls -al /etc` 查看 /etc 目录下所有文件及目录详细信息
  - `ll` 查看当前目录文件及目录的详细信息，等同于 `ls -l`

**操作示例：**

![image.png](图片/Day01/image%2047.png)

![image.png](图片/Day01/image%2074.png)

![image.png](图片/Day01/image%2096.png)

![image.png](图片/Day01/image%201.png)

#### 3.2.2 cd

- 作用：用于切换当前工作目录，即进入指定目录
- 语法：`cd [dirName]`
- 特殊说明：
  - `~` 表示用户的 home 目录
  - `.` 表示目前所在的目录
  - `..` 表示目前目录位置的上级目录
- 举例：
  - `cd ..` 切换到当前目录的上级目录
  - `cd ~` 切换到用户的 home 目录
  - `cd /usr/local` 切换到 /usr/local 目录
  - `cd -` 回到上一次所在目录
- 备注：用户的 home 目录
  - root 用户：`/root`
  - 其他用户：`/home/xxx`

**操作示例：**

![image.png](图片/Day01/image%2058.png)

![image.png](图片/Day01/image%2020.png)

`cd ..` 切换到当前目录位置的上级目录；可以通过 `cd ../..` 切换到上级目录的上级目录。

#### 3.2.3 mkdir

- 作用：创建目录
- 语法：`mkdir [-p] dirName`
- 说明：
  - `-p`：确保目录名称存在，不存在的就创建一个。通过此选项，可以实现多层目录同时创建
- 举例：
  - `mkdir itcast` 在当前目录下，建立一个名为 itcast 的子目录
  - `mkdir -p itcast/test` 在工作目录下的 itcast 目录中建立一个名为 test 的子目录，若 itcast 目录不存在，则建立一个

**操作演示：**

![image.png](图片/Day01/image%2021.png)

#### 3.2.4 rm

- 作用：删除文件或者目录
- 语法：`rm [-rf] name`
- 说明：
  - `-r`：将目录及目录中所有文件（目录）逐一删除，即递归删除
  - `-f`：无需确认，直接删除
- 举例：
  - `rm -r itcast/` 删除名为 itcast 的目录和目录中所有文件，删除前需确认
  - `rm -rf itcast/` 无需确认，直接删除名为 itcast 的目录和目录中所有文件
  - `rm -f hello.txt` 无需确认，直接删除 hello.txt 文件

**操作示例：**

![image.png](图片/Day01/image%2078.png)

> 注意：对于 `rm -rf xxx` 这样的指令，在执行的时候一定要慎重，确认无误后再进行删除，避免误删。

**警告：一定不要执行 `rm -rf /*` 这个指令，`rm -rf *` 也要谨慎确认所在目录！！**

### 3.3 文件查看命令

#### 3.3.1 cat

- 作用：用于显示文件内容
- 语法：`cat [-n] fileName`
- 说明：
  - `-n`：由 1 开始对所有输出的行数编号
- 举例：
  - `cat /etc/profile` 查看 /etc 目录下的 profile 文件内容

**操作演示：**

![image.png](图片/Day01/image%2013.png)

`cat` 指令会一次性查看文件的所有内容，如果文件内容较多，查看起来不方便，此时可以使用 `more` 指令。

#### 3.3.2 more

- 作用：以分页的形式显示文件内容
- 语法：`more fileName`
- 操作说明：
  - 回车键：向下滚动一行
  - 空格键：向下滚动一屏
  - `b`：返回上一屏
  - `q` 或者 `Ctrl + C`：退出 more
- 举例：
  - `more /etc/profile` 以分页方式显示 /etc 目录下的 profile 文件内容

操作示例：

![image.png](图片/Day01/image%2089.png)

查看较大文件时，如果经常需要查询文件尾部的数据，一直向下翻页到最后一页比较繁琐，此时可以借助 `tail` 指令。

#### 3.3.3 head

- 作用：查看文件开头的内容
- 语法：`head [-n] fileName`
- 说明：
  - `-n`：输出文件开头的 n 行内容
- 举例：
  - `head 1.log` 默认显示 1.log 文件开头的 10 行内容
  - `head -20 1.log` 显示 1.log 文件开头的 20 行内容

#### 3.3.4 tail

- 作用：查看文件末尾的内容
- 语法：`tail [-f] fileName`
- 说明：
  - `-f`：动态读取文件末尾内容并显示，通常用于日志文件的内容输出
- 举例：
  - `tail /etc/profile` 显示 /etc 目录下的 profile 文件末尾 10 行的内容
  - `tail -20 /etc/profile` 显示 /etc 目录下的 profile 文件末尾 20 行的内容
  - `tail -f /itcast/my.log` 动态读取 /itcast 目录下的 my.log 文件末尾内容并显示

**操作示例：**

A. 默认查询文件尾部 10 行记录

![image.png](图片/Day01/image%2049.png)

B. 通过指定参数查询尾部指定行数的数据

![image.png](图片/Day01/image%2051.png)

C. 动态读取文件尾部的数据

![image.png](图片/Day01/image%2022.png)

在窗口 1 中执行指令 `tail -f 1.txt` 动态查看文件尾部的数据；在顶部标签中右键选择“复制标签”，打开新窗口 2，在新窗口 2 中执行指令 `echo 1 >> 1.txt`，往 1.txt 文件尾部追加内容，即可在窗口 1 中看到最新的文件尾部数据。

如果不想查看文件尾部的数据了，可以直接使用快捷键 `Ctrl + C` 结束当前进程。

### 3.4 拷贝移动命令

#### 3.4.1 cp

copy 复制。

- 作用：用于复制文件或目录
- 语法：`cp [-r] source dest`
- 说明：
  - `-r`：如果复制的是目录需要使用此选项，此时将复制该目录下所有的子目录和文件
- 举例：
  - `cp hello.txt itcast/` 将 hello.txt 复制到 itcast 目录中
  - `cp hello.txt ./hi.txt` 将 hello.txt 复制到当前目录，并改名为 hi.txt
  - `cp -r itcast/ ./itheima/` 将 itcast 目录和目录下所有文件复制到 itheima 目录下
  - `cp -r itcast/* ./itheima/` 将 itcast 目录下所有文件复制到 itheima 目录下

**操作示例：**

![image.png](图片/Day01/image%2025.png)

![image.png](图片/Day01/image%2030.png)

![image.png](图片/Day01/image%2081.png)

如果拷贝的内容是目录，需要加上参数 `-r`。

#### 3.4.2 mv

mv → move 剪切。

- 作用：为文件或目录改名、或将文件或目录移动到其它位置
- 语法：`mv source dest`
- 举例：
  - `mv hello.txt hi.txt` 将 hello.txt 改名为 hi.txt
  - `mv hi.txt itheima/` 将文件 hi.txt 移动到 itheima 目录中
  - `mv hi.txt itheima/hello.txt` 将 hi.txt 移动到 itheima 目录中，并改名为 hello.txt
  - `mv itcast/ itheima/` 如果 itheima 目录不存在，将 itcast 目录改名为 itheima
  - `mv itcast/ itheima/` 如果 itheima 目录存在，将 itcast 目录移动到 itheima 目录中

**操作示例：**

`mv` 命令既能改名，又能移动，具体是改名还是移动，系统会根据输入的参数判定（如果第二个参数 dest 是一个已存在的目录，将执行移动操作，其它情况都是改名）。

![image.png](图片/Day01/image%205.png)

### 3.5 打包压缩解压命令

- 作用：对文件进行打包、解包、压缩、解压
- 语法：`tar [-zcxvf] fileName [files]`
  - 包文件后缀为 `.tar` 表示只是完成了打包，并没有压缩
  - 包文件后缀为 `.tar.gz` 表示打包的同时还进行了压缩
- 说明：
  - `-z`：z 代表 gzip，通过 gzip 命令处理文件，gzip 可以对文件压缩或者解压
  - `-c`：c 代表 create，即创建新的包文件，是**打包**或**压缩**
  - `-x`：x 代表 extract，实现从包文件中还原文件，是**解包**或**解压**
  - `-v`：v 代表 verbose，显示命令的执行过程
  - `-f`：f 代表 file，用于指定包文件的名称
- 举例：
  - 打包：
    - `tar -cvf hello.tar ./*` 将当前目录下所有文件打包，打包后的文件名为 hello.tar
    - `tar -zcvf hello.tar.gz ./*` 将当前目录下所有文件打包并压缩，打包后的文件名为 hello.tar.gz
  - 解包：
    - `tar -xvf hello.tar` 将 hello.tar 文件进行解包，并将解包后的文件放在当前目录
    - `tar -zxvf hello.tar.gz` 将 hello.tar.gz 文件进行解压，并将解压后的文件放在当前目录
    - `tar -zxvf hello.tar.gz -C /usr/local` 将 hello.tar.gz 文件进行解压，并将解压后的文件放在 /usr/local 目录

**操作示例：**

A. 打包

![image.png](图片/Day01/image%2060.png)

B. 打包并压缩

![image.png](图片/Day01/image%2087.png)

C. 解包

![image.png](图片/Day01/image%2063.png)

D. 解压

![image.png](图片/Day01/image%204.png)

解压到指定目录，需要加上参数 `-C`：

![image.png](图片/Day01/image%2043.png)

### 3.6 文本编辑命令

文本编辑的命令主要包含两个：`vi` 和 `vim`，两个命令的用法类似，课程中主要讲解 vim 的使用。

#### 3.6.1 vi & vim 介绍

- 作用：vi 命令是 Linux 系统提供的一个文本编辑工具，可以对文件内容进行编辑，类似于 Windows 中的记事本
- 语法：`vi fileName`
- 说明：
  - vim 是从 vi 发展来的一个功能更加强大的文本编辑工具，编辑文件时可以对文本内容进行着色，方便编辑处理，实际工作中 vim 更加常用。
  - 要使用 vim 命令，需要自己完成安装，命令为：`yum install vim`

#### 3.6.2 vim 安装

命令：`yum install vim`

![image.png](图片/Day01/image%2093.png)

安装过程中会有确认提示，此时输入 `y`，然后回车，继续安装：

![image.png](图片/Day01/image%2034.png)

![image.png](图片/Day01/image%2082.png)

#### 3.6.3 vim 使用

- 作用：对文件内容进行编辑，vim 其实就是一个文本编辑器
- 语法：`vim fileName`
- 说明：
  - 使用 vim 命令编辑文件时，如果指定的文件存在则直接打开；如果指定的文件不存在则新建文件。
  - vim 在文本编辑时共分为三种模式：命令模式（Command mode）、插入模式（Insert mode）和底行模式（Last line mode）。三种模式之间可以相互切换，使用时一定要注意当前所处的是哪种模式。
- 三种模式：
  - **命令模式**
    - 命令模式下可以查看文件内容、移动光标（上下左右箭头、gg、G）
    - 通过 vim 命令打开文件后，默认进入命令模式
    - 另外两种模式需要首先进入命令模式，才能进入彼此

    | **命令模式指令** | **含义**                                     |
    | ---------------- | -------------------------------------------- |
    | **gg**           | 定位到文本内容的第一行                       |
    | **G**            | 定位到文本内容的最后一行                     |
    | **dd**           | 删除光标所在行的数据                         |
    | **ndd**          | 删除当前光标所在行及之后的 n 行数据          |
    | **u**            | 撤销操作                                     |
    | **i 或 a 或 o**  | 进入插入模式（进入后光标所处的位置不同而已） |

  - **插入模式（编辑模式）**
    - 插入模式下可以对文件内容进行编辑
    - 在命令模式下按下 `[i, a, o]` 任意一个，可以进入插入模式。进入插入模式后，下方会出现【insert】字样
    - 在插入模式下按下 ESC 键，回到命令模式
  - **底行模式**
    - 底行模式下可以通过命令对文件内容进行查找、显示行号、退出等操作
    - 在命令模式下按下 `[:, /]` 任意一个，可以进入底行模式
    - 通过 `/` 方式进入底行模式后，可以对文件内容进行查找
    - 通过 `:` 方式进入底行模式后，可以输入 `wq`（保存并退出）、`q!`（不保存退出）、`set nu`（显示行号）

    | **底行模式指令** | **含义**                                 |
    | ---------------- | ---------------------------------------- |
    | **:wq**          | 保存并退出                               |
    | **:q!**          | 不保存退出                               |
    | **:set nu**      | 显示行号                                 |
    | **:set nonu**    | 取消行号显示                             |
    | **:n**           | 定位到第 n 行，如 :10 就是定位到第 10 行 |

![image.png](图片/Day01/image%202.png)

### 3.7 查找命令

#### 3.7.1 find

- 作用：在指定目录下查找文件
- 语法：`find dirName -option fileName`
- 举例：
  - `find . –name "*.txt"` 在当前目录及其子目录下查找 .txt 结尾文件
  - `find /itcast -name "*.txt"` 在 /itcast 目录及其子目录下查找 .txt 结尾的文件

**操作示例：**

![image.png](图片/Day01/image%2023.png)

#### 3.7.2 grep

- 作用：从指定文件中查找指定的文本内容
- 语法：`grep word fileName`
- 选项：
  - `-i`：检索的关键字忽略（ignore）大小写
  - `-n`：显示关键字所在的这一行的行号
  - `-A`：输出关键字所在行及之后（After）的几行记录（如 `-A5` 表示输出关键字所在行之后的 5 行记录）
  - `-B`：输出关键字所在行及之前（Before）的几行记录（如 `-B5` 表示输出关键字所在行之前的 5 行记录）
- 举例：
  - `grep Hello HelloWorld.java` 查找 HelloWorld.java 文件中出现的 Hello 字符串的位置
  - `grep hello *.java` 查找当前目录中所有 .java 结尾的文件中包含 hello 字符串的位置

**操作示例：**

![image.png](图片/Day01/image%2091.png)

#### 3.7.3 管道

管道命令 `|`，语法格式：

```Properties
命令1 | 命令2
```

作用：把命令 1 的输出作为命令 2 的输入。

例如：

```Shell
ls --help | grep 隐藏
```

把 `ls --help` 输出的帮助文档交给 `grep` 做筛选，找出包含 `隐藏` 的行，相当于查找与 `隐藏` 有关的命令参数。

如图：

![image.png](图片/Day01/image%2038.png)

## 4. 软件安装

### 4.1 软件安装方式

在 Linux 系统中，安装软件的方式主要有四种，特点如下：

![image.png](图片/Day01/image%2041.png)

注意：

- rpm、yum 仅仅在 RedHat、CentOS、Fedora 这几个发行版可用。

比较常用的是 yum 安装，但 yum 下载的源地址在国外，如果觉得下载速度慢，可以考虑更换为国内的 yum 源。

### 4.2 配置 yum 国内源

- **第 1 步**：备份系统自带的官方源（重要！）

  这是一个好习惯，万一新源有问题，可以快速恢复。

  ```Python
  mv /etc/yum.repos.d/CentOS-Base.repo /etc/yum.repos.d/CentOS-Base.repo.backup
  ```

- **第 2 步**：下载新的阿里云源配置文件

  使用 `curl` 或 `wget` 将阿里云提供的 `.repo` 文件下载到 `/etc/yum.repos.d/` 目录下。

  ```Python
  curl -o /etc/yum.repos.d/CentOS-Base.repo https://mirrors.aliyun.com/repo/Centos-7.repo
  ```

  如果提示没有 curl，可以用 wget：

  ```Python
  wget -O /etc/yum.repos.d/CentOS-Base.repo https://mirrors.aliyun.com/repo/Centos-7.repo
  ```

- **第 3 步**：生成 YUM 缓存

  下载新源后，需要清理并生成新的缓存，使更改立即生效。

  ```Python
  yum clean all
  yum makecache
  ```

**其他常用镜像源地址**

如果希望使用其它镜像，只需将第 2 步中的 URL 替换为对应的地址即可：

| 镜像站   | CentOS 7 源地址                                           | 适用说明       |
| -------- | --------------------------------------------------------- | -------------- |
| 清华大学 | `https://mirrors.tuna.tsinghua.edu.cn/repo/centos-7.repo` | 教育网访问极快 |
| 中科大   | `https://mirrors.ustc.edu.cn/repo/centos-7.repo`          | 通用，稳定性好 |
| 网易     | `http://mirrors.163.com/.help/CentOS7-Base-163.repo`      | 老牌镜像       |

### 4.3 安装 uv

uv 安装方式很多，其中一种是基于官方提供的 shell 脚本（并非自己下载源码编译安装）。

相关文档：https://uv.doczh.com/getting-started/installation/

命令：

```Python
curl -LsSf https://astral.sh/uv/install.sh | sh
```

没有 curl 也可以用 wget：

```Python
wget -qO- https://astral.sh/uv/install.sh | sh
```

安装完成后需要重新启动你的 ssh 客户端，接着通过命令查看安装的版本：

```Python
uv --version
```

效果如图：

![image.png](图片/Day01/image%2090.png)

### 4.4 安装 MySQL

> 注意：课程提供的虚拟机中已经安装好 MySQL，无需重新安装。

#### 4.4.1 准备工作

安装 MySQL 数据库之前，先检查当前 Linux 系统中是否安装过 MySQL 的相关服务（很多 Linux 安装完毕之后自带了低版本的 MySQL 依赖包），如果有，需要先卸载，然后再安装。

A. 通过 rpm 相关指令，查询当前系统中是否存在已安装的 mysql 软件包：

- `rpm -qa` 查询当前系统中安装的所有软件
- `rpm -qa | grep mysql` 查询当前系统中安装的名称带 mysql 的软件
- `rpm -qa | grep mariadb` 查询当前系统中安装的名称带 mariadb 的软件

通过 `rpm -qa` 查询到系统通过 rpm 安装的所有软件太多，不方便查看，所以可以通过管道符 `|` 配合 `grep` 进行过滤查询。

![image.png](图片/Day01/image%2095.png)

查询发现当前系统中存在 mariadb 数据库，这是 CentOS 7 中自带的，与 MySQL 数据库冲突，所以要先卸载 mariadb 才能保证 MySQL 成功安装。

**RPM**：全称为 Red-Hat Package Manager，RPM 软件包管理器，是红帽 Linux 用于管理和安装软件的工具。

B. 通过 rpm 相关指令卸载对应的组件：

rpm 中卸载软件的语法为：`rpm -e --nodeps 软件名称`

卸载 mariadb 的具体指令为：`rpm -e --nodeps mariadb-libs-5.5.60-1.el7_5.x86_64`

![image.png](图片/Day01/image%2085.png)

执行完毕后再次查询 mariadb，就查不到了，说明已成功卸载。

#### 4.4.2 上传并解压安装包

A. 上传 MySQL 安装包

课程资料中提供了 MySQL 的安装包，需要将该安装包上传到 Linux 系统的根目录 /root 下面。

![image.png](图片/Day01/image%2015.png)

![image.png](图片/Day01/image%2052.png)

B. 解压到当前目录

执行如下指令：

```PowerShell
tar -zxvf mysql-8.0.30-linux-glibc2.12-x86_64.tar.xz
```

![image.png](图片/Day01/image%2053.png)

C. 将解压后的文件夹移动到 /usr/local 目录下，并改名为 mysql

```Shell
mv mysql-8.0.30-linux-glibc2.12-x86_64 /usr/local/mysql

cd /usr/local/mysql
```

#### 4.4.3 配置系统环境变量

配置 MySQL 的环境变量，通过 vi 编辑器编辑 `/etc/profile` 文件，在尾部追加：

```Shell
export MYSQL_HOME=/usr/local/mysql
export PATH=$MYSQL_HOME/bin:$PATH
```

并执行如下指令，注册 MySQL 为系统服务：

```Shell
cp /usr/local/mysql/support-files/mysql.server /etc/init.d/mysql
chkconfig --add mysql
```

#### 4.4.4 初始化数据库

```Shell
# 创建一个用户组，组名就叫 mysql
groupadd mysql

# 创建一个系统用户 mysql，并归属于用户组 mysql
useradd -r -g mysql -s /bin/false mysql
```

```Shell
# 初始化 mysql
mysqld --initialize --user=mysql --basedir=/usr/local/mysql --datadir=/usr/local/mysql/data
```

执行上述指令时，会输出如下日志，日志中输出了 MySQL 中 root 用户的一个临时密码【记得复制出来，记录下来】：

![image.png](图片/Day01/image%2028.png)

#### 4.4.5 启动 MySQL

在 Linux 系统中，很多自启动的应用其实就是系统中的一个 service（服务），对服务管理有统一的命令：

```Shell
# 启动某个服务
systemctl start xxx

# 停止某个服务
systemctl stop xxx

# 查看某个服务的状态
systemctl status xxx

# 重启某个服务
systemctl restart xxx

# 开机自启某个服务
systemctl enable xxx

# 停止开机自启某个服务
systemctl disable xxx
```

MySQL 的服务名根据版本不同可能有差异，通常是：`mysql` 或者 `mysqld`，结合 `systemctl` 命令即可实现服务的启动、停止、重启等操作。

A. 启动 MySQL 服务

```Shell
systemctl start mysql
# 或者
systemctl start mysqld
```

B. 通过命令登录 MySQL

```Shell
# xxxxx 代表上述生成的 root 的临时密码
mysql -uroot -pxxxxx
```

![image.png](图片/Day01/image%2054.png)

#### 4.4.6 配置 MySQL

A. 修改 root 用户的密码

```Shell
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '1234';
```

![image.png](图片/Day01/image%2026.png)

> 注意：这个 root 账号仅能在本机 localhost 上访问，在 Windows 上无法访问。如果需要在 Windows 或其它服务器上也能远程访问，需要创建一个用于远程访问的账号。

B. 创建账号，并授权远程访问

```Shell
CREATE USER 'root'@'%' IDENTIFIED BY '1234';

GRANT ALL PRIVILEGES ON *.* TO 'root'@'%';

FLUSH PRIVILEGES;
```

![image.png](图片/Day01/image%2077.png)

如果已开启 MySQL 的远程访问权限，仍然连接不上 MySQL 服务器，是因为 Linux 系统的防火墙拦截了访问。

![image.png](图片/Day01/image%2094.png)

#### 4.4.7 默认密码

课程安装的 MySQL 密码是：`MySQL123`

如果需要修改密码，先连接 MySQL：

```Python
mysql -uroot -pMySQL123
```

再用下面的命令修改密码：

```JSON
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '1234';
ALTER USER 'root'@'%' IDENTIFIED BY '1234';
FLUSH PRIVILEGES;
```

#### 4.4.8 防火墙操作

Linux 系统安装完毕后，系统启动时防火墙自动启动，拦截了所有端口的访问。要想在 Windows 上访问 MySQL，需要开放防火墙的 3306 端口，或者直接关闭防火墙，执行如下指令：

```Shell
# 开放防火墙的 3306 端口号
firewall-cmd --zone=public --add-port=3306/tcp --permanent

# 重新加载
firewall-cmd --reload

# 查看开放的端口号
firewall-cmd --zone=public --list-ports
```

![image.png](图片/Day01/image%2040.png)

或者直接关闭防火墙：

```Shell
systemctl stop firewalld
```

![image.png](图片/Day01/image%2056.png)

永久关闭：

```Shell
systemctl disable firewalld
```

如图：

![image.png](图片/Day01/image%203.png)

#### 4.4.9 连接测试

关闭 Linux 系统的防火墙之后，就可以打开 Windows 上的命令行，通过 MySQL 的客户端（命令行 / 图形化界面）来连接远程 Linux 上安装的 MySQL 数据库了。

1. 客户端连接

![image.png](图片/Day01/image%2027.png)

2. 打开 DataGrip 图形化工具连接

![image.png](图片/Day01/image%2018.png)

### 4.5 安装 Nginx

Nginx 是一个非常实用、轻量级的 Web 服务器，可以用来部署前端静态资源，并对请求做反向代理。

- 部署前端静态资源：当用户访问 `html、css、js、image` 等资源时，直接从 Nginx 服务返回。
- 反向代理：当用户访问页面所需的动态数据时，由 Nginx 把请求代理到后台服务器。

在实际开发中，前端要独立部署，后端也要独立部署，即**前后端分离**。

#### 4.5.1 安装

Nginx 的安装包从官方下载下来的是 C 语言的源码包，需要自己编译安装。具体操作步骤如下：

1. 安装 Nginx 运行时需要的依赖

```Shell
yum install -y pcre pcre-devel zlib zlib-devel openssl openssl-devel
```

安装 C 语言的编译环境：

```Shell
yum install gcc-c++
```

2. 上传 Nginx 的源码包

![image.png](图片/Day01/image%2046.png)

3. 解压源码包到当前目录

```Shell
tar -zxvf nginx-1.20.2.tar.gz
```

4. 进入到解压目录后，执行指令

```Shell
# 进入解压目录
cd nginx-1.20.2

# 执行命令配置，生成 Makefile 文件
./configure --prefix=/usr/local/nginx
```

5. 执行命令进行编译和安装

```Shell
# 编译
make

# 编译安装
make install
```

#### 4.5.2 启动 Nginx

进入到 nginx 安装目录 `/usr/local/nginx`，启动 nginx 服务：

```Shell
cd /usr/local/nginx/
sbin/nginx
```

**nginx 服务常见操作指令：**

- 启动：`sbin/nginx`
- 重载：`sbin/nginx -s reload`
- 停止：`sbin/nginx -s stop`

启动完毕后，可以通过 `ps` 指令查询当前系统中的 nginx 进程，确认 nginx 是否启动：

```Shell
ps -ef | grep nginx
```

![image.png](图片/Day01/image%2037.png)

然后打开浏览器，访问服务器上的 nginx：

![image.png](图片/Day01/image%2059.png)

#### 4.5.3 静态资源代理

Nginx 的目录如下：

![image.png](图片/Day01/image%2084.png)

先看 conf 目录：

![image.png](图片/Day01/image%2076.png)

其中的核心代码如下：

```Python
server {
        listen       80;         # 监听的端口，默认 80
        server_name  localhost;  # 监听的地址，默认是 localhost

        # @app.get("/")
        location / {            # 路径匹配，/ 就是匹配一切请求路径
            root   html;        # 静态资源目录，html 就是安装目录下的 html 目录
            index  index.html index.htm;    # 默认的首页
        }

        #error_page  404              /404.html;

        # redirect server error pages to the static page /50x.html
        #
        error_page   500 502 503 504  /50x.html;
        location = /50x.html {
            root   html;
        }

    }
```

默认情况下，访问 localhost:80 会被路由到 nginx 的 html 目录下：

![image.png](图片/Day01/image%2066.png)

也就是说，要在 Nginx 部署自己的前端页面，放到 html 目录即可。

#### 4.5.4 后台运行（注册为系统服务）

默认情况下，必须进入 Nginx 所在的 /usr/local/nginx 下才能运行 nginx 命令。为了方便以后启动和停止 nginx，可以把 nginx 写成一个系统的 service 脚本。

1. 编写 service 脚本

在系统目录新建一个 `nginx.service` 文件，注意文件名 `nginx` 就是将来的服务名：

```Shell
vim /etc/systemd/system/nginx.service
```

然后添加下面的内容：

```Shell
[Unit]
Description=The NGINX HTTP and reverse proxy server
After=network.target remote-fs.target nss-lookup.target
Wants=network-online.target

[Service]
# Nginx 主程序路径
ExecStart=/usr/local/nginx/sbin/nginx
ExecReload=/usr/local/nginx/sbin/nginx -s reload
ExecStop=/usr/local/nginx/sbin/nginx -s stop
# 或者用 quit（优雅停止）
# ExecStop=/usr/local/nginx/sbin/nginx -s quit

# 进程管理
Type=forking
PIDFile=/usr/local/nginx/logs/nginx.pid

# 安全加固（推荐）
PrivateTmp=true
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/usr/local/nginx/logs /usr/local/nginx/html

# 如果进程意外退出，自动重启
Restart=on-failure
RestartSec=5s

# 启动超时时间
TimeoutStartSec=30s
TimeoutStopSec=30s

# 运行用户（Nginx 默认是 nobody，如果你配置了其他用户，需要保持一致）
User=root
Group=root

# 环境变量
Environment="PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

# 资源限制
LimitNOFILE=65535
LimitNPROC=65535

[Install]
WantedBy=multi-user.target
```

2. 加载 systemd 配置

编写好 service 文件还要重新加载才能生效：

```Shell
systemctl daemon-reload
```

现在 nginx 已经成为一个系统服务了。不过，为了让进程有权限在 nginx 输出日志，把 nginx 目录权限修改为 755：

```Shell
chmod 755 /usr/local/nginx -R
```

现在可以像操作 MySQL 一样操作 nginx 服务了。

3. 操作命令

```YAML
# 启动服务
systemctl start nginx

# 查看状态
systemctl status nginx

# 停止服务
systemctl stop nginx

# 重新加载 nginx 配置
systemctl reload nginx

# 开机自启（谨慎）
systemctl enable nginx
```

## 5. 项目部署

课前资料中准备了一个聊天机器人项目：

![image.png](图片/Day01/image%2032.png)

其中包含两部分：

- frontend：前端
- backend：后端

![image.png](图片/Day01/image%2048.png)

前端是纯静态资源，需要基于 nginx 部署。后端是 Python 实现，端口是 8000。后端依赖于 MySQL 数据库，数据库名为 robot，使用刚刚安装的 MySQL。

先把 robot 库创建出来：

```Python
mysql -u root -pMySQL123 -e "CREATE DATABASE IF NOT EXISTS robot"
```

### 5.1 后端项目部署

#### 5.1.1 环境准备

课前资料中提供了一份后端项目代码：

![image.png](图片/Day01/image%2014.png)

其中有一个 `.env` 文件，内容如下：

```YAML
DEEPSEEK_API_KEY=change-to-your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root # mysql用户名
MYSQL_PASSWORD=MySQL123 # mysql密码
MYSQL_DB=robot
JWT_SECRET=change-me-to-a-random-secret-string
```

你需要修改以下几项：

- `DEEPSEEK_API_KEY`：改成你自己的 API_KEY
- `MYSQL_USER`：改成你的数据库用户名
- `MYSQL_PASSWORD`：改成你的数据库密码

#### 5.1.2 部署

将准备好的 `backend` 上传到虚拟机：

![image.png](图片/Day01/image%2080.png)

进入 backend 目录，通过 uv 下载依赖：

```Python
# 进入目录
cd backend

# 执行 sync
uv sync
```

效果：

![image.png](图片/Day01/image%2050.png)

启动项目：

```Python
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

启动成功后，可以看到运行日志：

![image.png](图片/Day01/image%2069.png)

按下 `CTRL` + `C` 即可终止。此时访问 http://192.168.150.101:8000/docs 即可看到 API 文档。

#### 5.1.3 后台运行（注册为系统服务）

默认情况下，运行后的程序会导致控制台阻塞，一直输出日志。为了方便以后启动和停止项目，可以把当前项目写成一个系统的 service 脚本。

1. 编写 service 脚本

在系统目录新建一个 `robot-api.service` 文件，注意文件名 `robot-api` 就是将来的服务名：

```Shell
vi /etc/systemd/system/robot-api.service
```

然后添加下面的内容：

```Shell
[Unit]
Description=Robot API Service
After=network.target
Wants=network-online.target

[Service]
# 工作目录（日志会生成在这里）
WorkingDirectory=/root/backend

# 启动命令（建议使用绝对路径）
ExecStart=/root/.local/bin/uv run uvicorn src.main:app --host 0.0.0.0 --port 8000

# 日志输出到工作目录下的 robot.log
StandardOutput=append:/root/backend/robot.log
StandardError=append:/root/backend/robot.log

# 如果程序崩溃，自动重启
Restart=always
RestartSec=10

# 运行用户（安全考虑，不要用 root）
User=root
Group=root

# 环境变量（如果需要的话）
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
Environment="PYTHONUNBUFFERED=1"

# 进程管理
Type=simple
KillMode=process
KillSignal=SIGTERM

# 资源限制（可选）
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

2. 加载 systemd 配置

编写好 service 文件还要重新加载才能生效：

```Shell
systemctl daemon-reload
```

现在 robot-api 已经成为一个系统服务了。不过，为了让进程有权限在 backend 输出日志，把 backend 目录权限修改为 755：

```Shell
chmod 755 /root/backend -R
```

现在可以像操作 MySQL 一样操作 robot-api 服务了。

3. 操作命令

```YAML
# 启动服务
systemctl start robot-api

# 查看状态
systemctl status robot-api

# 停止服务
systemctl stop robot-api

# 开机自启（谨慎）
systemctl enable robot-api
```

### 5.2 前端项目部署

前端也在课前资料中提供好了，用之前学过的 nginx 来部署。

#### 5.2.1 上传前端资源

将资料中提供的 **`资料\04.课前代码\robot\frontend`** 目录下的 **public** 目录（即项目的静态资源文件），全部上传到 nginx 安装目录下的 html 目录中。

![image.png](图片/Day01/image%2036.png)

#### 5.2.2 上传配置

首先，把课前资料提供的 nginx.conf 复制一份到其它目录：

![image.png](图片/Day01/image%2016.png)

然后修改复制好的这份文件，内容如下：

```Bash
#user  nobody;
worker_processes  1;

#error_log  logs/error.log;
#error_log  logs/error.log  notice;
#error_log  logs/error.log  info;

#pid        logs/nginx.pid;


events {
    worker_connections  1024;
}


http {
    include       mime.types;
    default_type  application/octet-stream;

    #access_log  logs/access.log  main;

    sendfile        on;
    #tcp_nopush     on;

    #keepalive_timeout  0;
    keepalive_timeout  65;

    #gzip  on;

    server {
        listen       80;
        server_name  localhost;

        location / {
            root   html/public;
            index  index.html index.htm;
        }

        error_page   500 502 503 504  /50x.html;
        location = /50x.html {
            root   html;
        }

        location /api/ {
            proxy_pass http://localhost:8000;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            # SSE support
            proxy_buffering off;
            proxy_cache off;
            proxy_read_timeout 300s;
        }
    }
}
```

将其上传到 nginx 安装目录下的 conf 目录中，覆盖原本的 nginx.conf 文件。

![image.png](图片/Day01/image%2031.png)

#### 5.2.3 重新加载 nginx 服务的配置文件

```Shell
# 重新加载配置文件
systemctl reload nginx
```

#### 5.2.4 访问测试

访问：http://192.168.150.101/login.html 即可登录注册：

![image.png](图片/Day01/image%2065.png)

聊天：

![image.png](图片/Day01/image%2044.png)
