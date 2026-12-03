---
title: "day01. Python-数据存储与运算"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI全栈开发基础-Python"
tags:
  - "Python"
  - "基础语法"
  - "面向对象"
outline: [2, 4]
---

# day01. Python-数据存储与运算

## 1. 本节要点

- Python 是企业级 AI 应用开发的首选语言，课程第二阶段以 Python 核心语法为重点。
- 开发 Python 程序需要先安装 Python 解释器与 uv 包管理工具，并正确配置环境变量。
- 程序可在命令行交互执行，也可写入 `.py` 文件批量执行；企业开发推荐使用 PyCharm。
- 数据通过字面量与变量存储，变量需遵循标识符命名规则。
- Python 基础数据类型包含 int、float、str、bool、NoneType，可用 `type()` / `isinstance()` 查看。
- 通过 `input()` 接收输入、`print()` 输出，`+ - * / // % **` 等运算符完成运算。

## 2. 课程引言

第一阶段《AI 应用开发入门》已介绍通过 Coze 这类智能体平台，以拖拽配置方式快速搭建智能体。这类方式本质是“乐高积木”式的通用组件，适合流程简单、逻辑标准化的场景（如通用客服、内容摘要）。

![image.png](图片/day01/image%2046.png)

当企业面临业务逻辑复杂、与内部系统（ERP/CRM）深度绑定或需要极致性能调优时，平台的“黑盒”特性与接口限制会成为瓶颈。此时需要回归软件工程本质，通过代码进行深度定制。当前企业级 AI 应用开发，绝大部分选择 Python：从底层训练框架（PyTorch/TensorFlow）、上层应用框架（LangChain、LangGraph）到数据处理与模型推理生态，几乎都建立在 Python 之上。使用 Python 能保证技术栈无缝衔接、生态资源高效利用。

第二阶段《AI 应用开发筑基》正式进入 Python 核心语法学习，最终基于 Python 开发属于自己的 AI 应用——AI 智能伴侣。

![image.png](图片/day01/image%201.png)

## 3. Python 初识

Python 是荷兰计算机科学家吉多·范罗苏姆（Guido van Rossum，龟叔）在 1991 年发布的一门语法简单、容易上手的**编程语言**（Python 这个名字来自龟叔挚爱的电视剧 `Monty Python's Flying Circus`）。

![image.png](图片/day01/image%2015.png)

**编程语言**是人类与计算机之间进行信息交流的一种特殊语言。人类语言充满歧义与感情色彩，计算机无法直接识别；要让计算机执行任务，必须使用结构规范、逻辑严谨的编程语言。常见的编程语言有 Java、C、C++、Go、Python 等。

![image.png](图片/day01/image%2027.png)

![image.png](图片/day01/image%2016.png)

当前市面上最为主流、市场占有率最高的语言是 Python。

![image.png](图片/day01/image%2050.png)

根据 TIOBE 官方（https://www.tiobe.com/tiobe-index/）编程语言排行榜，Python 市场占有率约 20.97%，长期霸榜第一。其应用领域广泛，主要包括：

- AI 大模型开发、AI 应用开发、机器学习、深度学习、NLP 开发 🔥🔥🔥🔥🔥
- 大数据开发、分布式计算开发
- 数据分析、可视化图表制作
- 网络爬虫程序、数据采集程序开发
- Web 应用、网站服务端开发
- 办公自动化（Excel、Word、PDF……）
- 自动化测试、测试开发、运维开发
- 甚至很多一线城市的初中已开设 Python 课程，以及计算机二级考试、ACM 竞赛等

上述方向中，当前最为火爆的是 AI 开发 🔥🔥🔥🔥🔥。

**总结**：Python 是一门语法简单、容易上手且应用非常广泛的编程语言。

## 4. Python 环境准备

Python 是一门编程语言，用于向计算机描述需求与意图。计算机底层只能识别二进制的 0 和 1，无法直接识别 Python 代码。

![image.png](图片/day01/image%2018.png)

Python 官方提供了解释器（翻译程序），负责将写好的 Python 代码翻译成二进制 0 和 1，再交给计算机执行。

![image.png](图片/day01/image%2011.png)

开发时只需基于 Python 语法编写程序，最终由 Python 解释器翻译成二进制后执行。因此，Python 程序要正常运行，必须安装 Python 解释器。

### 4.1 Python 解释器

#### 4.1.1 安装包（资料中已提供）

- 访问官方网站：`https://www.python.org/`

![image.png](图片/day01/image%2021.png)

建议不要使用最新版本，因为后续用到的很多库尚未提供与最新版本匹配的资源。建议使用次新版本，如 3.14.x。

![image.png](图片/day01/image%204.png)

课程资料中已提供 Python 安装包，无需自行下载。现在绝大部分系统为 64 位，直接使用提供的安装包即可。可通过以下方式查看系统信息：

![image.png](图片/day01/image%202.png)

#### 4.1.2 安装

![image.png](图片/day01/image%2047.png)

1. 右键 exe 文件，**选择“以管理员身份运行”**

![image.png](图片/day01/image%2039.png)

2. 进入安装界面，**勾选最后一项：“Add python.exe to PATH”**，然后选择“Customize installation”自定义安装

![image.png](图片/day01/image%2022.png)

3. 进入特性选择页面，无需操作，直接点击 Next

![image.png](图片/day01/image%203.png)

4. 进入安装页面，选择 Python 安装路径（开发类软件尽量安装在无中文、无空格的目录下）。示例安装在 D 盘 develop 目录下新建的 Python 文件夹

![image.png](图片/day01/image%2031.png)

5. 选择好安装路径后，点击 `Install` 开始安装

![image.png](图片/day01/image%2036.png)

![image.png](图片/day01/image%2023.png)

安装完毕点击 Close。

#### 4.1.3 验证

同时按下键盘的 Win + R 两个键。

![image.png](图片/day01/image%2057.png)

在弹出的“运行”窗口中输入 cmd 并回车，打开 Windows 命令行。

![image.png](图片/day01/image%2052.png)

在命令行中输入 `python --version`，回车后若显示版本号（如 3.14.4），说明 Python 安装成功。

![image.png](图片/day01/image%2033.png)

#### 4.1.4 安装 uv

Python 解释器安装时，默认已配置官方包管理工具 pip。

![image.png](图片/day01/image%2041.png)

但 pip 的依赖解析与安装过程较慢、效率较低。企业项目开发中，越来越多项目改用速度更快、功能更强的 uv 管理项目。

https://uv.doczh.com/

uv 是基于 Rust 编写的极速 Python 包与项目管理工具，核心亮点：

- 🚀 一个工具替代 `pip`、`pip-tools`、`pipx`、`poetry`、`pyenv`、`twine`、`virtualenv` 等
- ⚡️ 比 `pip` [快 10-100 倍](https://github.com/astral-sh/uv/blob/main/BENCHMARKS.md)
- 🗂️ 提供[全面的项目管理功能](https://uv.doczh.com/#projects)，包含[通用锁文件](https://uv.doczh.com/concepts/projects/layout/#the-lockfile)
- ❇️ [运行脚本](https://uv.doczh.com/#scripts)，支持[内联依赖元数据](https://uv.doczh.com/guides/scripts/#declaring-script-dependencies)
- 🐍 [安装和管理](https://uv.doczh.com/#python-versions) Python 版本
- 🛠️ [运行和安装](https://uv.doczh.com/#tools) 以 Python 包形式发布的工具
- 🔩 包含 [pip 兼容接口](https://uv.doczh.com/#the-pip-interface)，在熟悉 CLI 的同时获得性能提升
- 🏢 支持 Cargo 风格的[工作区](https://uv.doczh.com/concepts/projects/workspaces/)用于可扩展项目
- 💾 磁盘空间高效，通过[全局缓存](https://uv.doczh.com/concepts/cache/)实现依赖去重
- ⏬ 无需 Rust 或 Python 即可通过 `curl` 或 `pip` 安装
- 🖥️ 支持 macOS、Linux 和 Windows

**第一步：指定国内镜像安装 uv**

不要直接 `pip install uv`，否则会到海外拉取文件，速度很慢。

```Plain Text
pip install uv==0.11.13 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**第二步：给 uv 加上国内镜像**

默认情况下，uv 下载依赖到国外站点 `https://test.pypi.org/simple`，速度很慢，建议改为国内镜像源。uv 支持项目级配置和系统级配置，项目级优先级更高，但每个项目都要配置，较麻烦；推荐系统级配置。

系统配置方式如下：

- Windows 系统，在 CMD 运行：

  ```Bash
  setx UV_DEFAULT_INDEX "https://pypi.tuna.tsinghua.edu.cn/simple"
  ```

- macOS 或 Linux 系统：

  ```Bash
  echo 'export UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple' >> ~/.zshrc && source ~/.zshrc
  ```

常见国内镜像站点：

- 阿里云：https://mirrors.aliyun.com/pypi/simple/
- 腾讯云：https://mirrors.cloud.tencent.com/pypi/simple/
- 火山引擎：https://mirrors.volces.com/pypi/simple/
- 华为云：https://mirrors.huaweicloud.com/repository/pypi/simple/
- 清华大学：https://pypi.tuna.tsinghua.edu.cn/simple/
- 中国科学技术大学：https://pypi.mirrors.ustc.edu.cn/simple/

#### 4.1.5 常见问题

安装 Python 解释器后，大部分情况下在命令行输入 `python` 即可看到版本号，但个别情况可能失败。

**具体情况：**

- 情况一：输入 `python` 命令后，提示 `'python' 不是内部或外部命令，也不是可运行的程序或批处理文件。`

![image.png](图片/day01/image%2040.png)

- 情况二：输入 `python` 命令后，直接打开 Windows 商店，提示下载对应的 Python 解释器。

![image.png](图片/day01/image.png)

**原因说明：**

都是因为安装 Python 时未勾选 `Add python.exe to PATH`，导致环境变量未正确配置。

![image.png](图片/day01/image%2045.png)

**解决方案：** 手动配置环境变量。

环境变量（Environment Variables）是操作系统中存储的、用于指定程序运行时所需参数的变量，如临时文件夹位置、系统文件访问路径等。查看方式：在 `我的电脑` 右键 --> `属性` --> `高级系统属性` --> `环境变量`。

![image.png](图片/day01/image%2026.png)

![image.png](图片/day01/image%2010.png)

![image.png](图片/day01/image%2058.png)

![image.png](图片/day01/image%2037.png)

环境变量分为两类：

- **用户变量：** 仅对当前登录用户有效，其他用户登录本机时无法使用。
- **系统变量：** 对所有用户有效，无论哪个用户登录都可访问。

在用户变量和系统变量中都有一个特殊的 **Path** 环境变量。

**Path 环境变量：** 操作系统运行程序或命令时，必须先找到对应程序才能执行；默认先在当前路径查找，未找到则到 Path 指定的路径中查找。若希望在任何路径下都能执行某个程序，把它配置到 Path 中即可。

![image.png](图片/day01/image%208.png)

正常安装 Python 后会自动配置好环境变量，因此在任意目录下都能执行 `python` 命令。若输入 `python --version` 查不到版本号，检查 Path 环境变量，未自动配置时手动加入以下两个目录（Python 安装目录及其下的 Scripts 目录）。

## 5. Python 程序初体验

### 5.1 命令行

Python 安装完毕后，同时按下 Win + R 打开运行窗口，输入 `cmd` 后回车，在命令行提示符中输入 `python` 并回车，即可在其中输入 Python 代码。

![image.png](图片/day01/image%2025.png)

**提示：**

1. 编写的符号全部使用英文符号，否则程序运行会报错。
2. 要退出 Python 解释器，在命令行中输入 `exit` 并回车即可。
3. 这种方式只能一行一行执行代码，无法一次性执行一大段逻辑代码。

### 5.2 文本文件

若要一次性执行多行 Python 代码，可将多行代码定义在文件中（如 `hello.py`），再基于 Python 命令运行。

**1. 创建文件，编写 Python 代码**

在桌面新建文件夹 `python`，在其中创建文件 `hello.py`，编写如下代码：

```Python
print("# # # # # # # # # # # # # # # # # # # # ")
print("# # # # # # # # Hello  Python # # # # # # ")
print("# # # # # # # # # # # # # # # # # # # # ")
```

**2. 执行 Python 文件**

在当前文件夹的路径搜索栏中输入 `cmd` 并回车，会在当前目录下打开命令行。

![image.png](图片/day01/image%2059.png)

在命令行中输入 `python hello.py` 运行**当前目录中的** `hello.py` 文件。效果如下：

![image.png](图片/day01/image%2020.png)

通过这种方式，可将大段 Python 代码定义在 `.py` 文件中，一次性执行其中的所有代码。

**注意事项：**

- 编写程序时，所有符号均使用英文符号（可在输入法设置中调整为“中文模式下也输入英文标点”）。
- 运行 Python 文件（`.py`）的命令为：`python xxx.py`。

![image.png](图片/day01/image%2032.png)

## 6. PyCharm 开发工具

在命令行、记事本中编写 Python 代码没有提示、效率很低且容易出错，对新手不友好。企业项目开发普遍使用专业开发工具，Python 最常用的 IDE 是 PyCharm。

![image.png](图片/day01/image%2034.png)

**IDE：** 集成开发环境（**I**ntegrated **D**evelopment **E**nvironment），集成了代码编写、分析、调试等功能的开发软件。

### 6.1 安装

PyCharm 安装包已在资料中提供。

![image.png](图片/day01/image%2030.png)

1. 双击安装包

![image.png](图片/day01/image%2028.png)

2. 选择 PyCharm 安装路径

![image.png](图片/day01/image%2044.png)

![image.png](图片/day01/image%2035.png)

3. 选择安装选项，勾选“创建桌面快捷方式 PyCharm”，点击“下一步”

![image.png](图片/day01/image%205.png)

然后选择“安装”

![image.png](图片/day01/image%2049.png)

4. 正在安装

![image.png](图片/day01/image%2014.png)

完成安装

![image.png](图片/day01/image%2054.png)

安装完毕后提示是否从其他开发工具导入配置，选择 `Skip Import` 跳过。

![image.png](图片/day01/image%2043.png)

### 6.2 配置

打开 PyCharm 进入欢迎页面后，可设置主题颜色、语言等，按喜好调整。

![image.png](图片/day01/image%2042.png)

后续如需修改配置，点击 `文件` --> `设置` 进入设置界面进一步配置。

![image.png](图片/day01/image%2053.png)

例如配置编辑器的字体样式、字体大小、行高。

![image.png](图片/day01/image%2013.png)

### 6.3 创建项目

1. 选择新建项目

![image.png](图片/day01/image%209.png)

2. 指定项目基本信息

指定解释器类型为 uv（新一代高速虚拟环境），推荐使用该类型，速度快、操作方便。

![image.png](图片/day01/image%2024.png)

确认无误后点击“创建”。

![image.png](图片/day01/image%2012.png)

项目创建完毕后，左侧项目目录中会出现一个文件夹 `.venv` 和两个文件 `main.py`、`pyproject.toml`，作用如下：

- **.venv 文件夹：** 当前项目专属的 Python 虚拟环境，每个项目有独立运行环境（独立 Python、独立依赖库），多项目相互隔离、互不影响。
- **main.py：** 项目创建后自动生成的 Python 文件，可在其中编写代码。
- **xxxx.toml：** Python 项目的标准配置文件，记录项目名称、版本、作者及依赖列表、版本要求等，类似项目说明书。

## 7. Python 入门程序

1. 创建一个 Python 文件，命名为 `01.入门程序.py`

![image.png](图片/day01/image%2019.png)

2. 在 Python 文件中编写代码

```Python
# 在控制台输出 Hello World , Hello Python
print("Hello World ~")
print("Hello Python ~")
print("Hello EveryOne ~")
```

**总结：**

1. Python 文件的后缀名？
   - `xxx.py`
2. 什么是注释？具体写法？
   - `#` 开头（对代码进行解释说明的文字，给开发人员看的）
3. 注释的快捷键？
   - `Ctrl + /`
4. 注意事项：
   - 编写代码时，所有符号全部使用英文符号。
   - Python 使用换行作为语句的默认结束方式，也可使用分号 `;` 在一行内分隔多条语句。

## 8. 数据存储与运算

### 8.1 字面量与变量

#### 8.1.1 字面量

**字面量**指程序中直接书写的固定值（数据）。例如：

- 18
- 8.5
- 3.1415926
- -5
- "ABCD"

入门程序中 `print("Hello World ~")` 里的 `"Hello World ~"` 也是字面量。

字面量的常见类型及书写格式：

| **字面量的类型及书写格式** |                                 |                                                                                                          |
| -------------------------- | ------------------------------- | -------------------------------------------------------------------------------------------------------- |
| **数字类型**               | 整数（int）                     | 10&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;18&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-5&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;0        |
|                            | 浮点数 / 小数（float）          | 8.5&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;3.14&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1.0&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-3.5 |
| **字符串类型（str）**      | 描述文本的一种数据类型          | "人生苦短, 我用Python"                                                                                   |
| **布尔类型（bool）**       | 表达现实生活中的逻辑，真或假    | True&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;False                                                                  |
| **空值类型（NoneType）**   | 表示空或无值，仅包含一个值 None | None                                                                                                     |
| **数据容器**               | 存储多项数据的容器              | 列表、元组、集合、字典（后面详细讲解）                                                                   |

**说明：** 布尔类型本质就是数字类型，参与数学运算时会自动将 True 转为 1、False 转为 0。

判断下列字面量含义是否相同：

- `"10010"` 与 `10010`
- `"True"` 与 `True`

#### 8.1.2 变量

**介绍**

**变量**是程序中用来存储单个数据的容器，通常把容易发生变化的数据存入变量（变量是存储数据的容器，而非容器中的数据）。

例如，在 B 站刷视频时，视频的播放量、当前观看人数、弹幕、点赞、投币、收藏、转发数量等都会变化，可用变量存储。

![image.png](图片/day01/image%206.png)

再如，刷抖音时每个视频的点赞、评论、收藏、转发数量随时变化，也可用变量存储。

![image.png](图片/day01/image%2055.png)

变量在软件开发中无处不在，是构成程序最基础、最核心的部分。

**定义**

- 定义格式：`变量名 = 变量的值`
  - 变量名：每个容器（空间）的名字
  - `=`：赋值，将等号右侧的值赋给左侧变量
  - 变量值：变量存储的数据

- 样例1：`num = 7314`
- 样例2：`num = 7315`

注意：Python 是动态类型语言，在运行时才进行类型检查，变量的类型可在运行过程中改变（一个变量可接受不同类型的数据值）。

**案例**

B 站课程播放量计算：课程基础播放量为 801.1 万，每月新增播放量 100 万，输出未来两个月每个月的播放总量。

![image.png](图片/day01/image%207.png)

![图片.png](图片/day01/图片.png)

```Python
*# B站课程播放量计算*
base_num = 801.1
incr_num = 100
total = base_num + incr_num
print("一个月后的播放总量为 : ", total, "万")

total = total + incr_num
print("两个月后的播放总量为 : ", total, "万")
```

**总结**

- 变量如何定义？
  - 程序中用来存储单个数据的容器（经常变化的数据）；`num = 98`；`slogan = "人生苦短, 我用Python"`
- 变量的使用？
  - 输出打印 / 参与计算 / 记录数据
- 注意事项？
  - 一个变量只能存储一个值
  - 变量定义时必须赋值才可使用
  - 一条语句可定义多个变量，也可连续赋值；`a, b = 1, "Python"`

#### 8.1.3 标识符

**标识符**是程序员在代码中为变量、函数、类等元素所起的名字（如 `变量名 = 变量的值`）。

**标识符命名规则（规定）：**

- 只能包含字母（a-z，A-Z）、数字（0-9）、下划线（\_）。
- 不能以数字开头，如不能是 `6num`，但可以是 `num1`、`num2`、`nu6m`。
- 不能使用关键字：`True`、`False`、`None`、`and`、`or`、`if`、`elif`、`else`、`for`、`while` 等。
- 严格区分大小写：如 `age`、`Age`、`AGE` 是三个不同的标识符。

**样例：**

- `name`
- `Name`
- `naMe`
- `_name`
- `__name`
- `na_me`
- `name_`
- `~~na$me~~`
- `~~and~~`
- `And`
- `~~or~~`
- `true`
- `~~False~~`
- `~~6name~~`
- `name6`

变量名的命名规范（注意是规范，非规定）：

1. 见名知意：`name`、`age`、`color`、`theme`、`a`、`a1`、`a2`、`a3`
2. 多个部分使用下划线连接（蛇形命名法）：`update_time`、`my_name`、`user_first_name`、`updatetime`、`myname`
3. 英文字母全小写

PEP8：PEP 是 Python 社区的核心技术文档和标准化机制，PEP8 是 Python 的代码风格指南（https://peps.python.org/pep-0008）。

### 8.2 数据类型

#### 8.2.1 常见数据类型

Python 数据类型较多，先学习常见的基础数据类型：

| **标准名称** | **描述** | **说明**                                      |
| ------------ | -------- | --------------------------------------------- |
| int          | 整数     | 数字类型，存放整数，如：10，-5，0             |
| float        | 浮点数   | 数字类型，存放小数，如：3.14，-6.5，1.0，-3.5 |
| str          | 字符串   | 用引号引起来的都是字符串，如："OK"            |
| bool         | 布尔     | 布尔类型，描述真和假，如：True，False         |
| NoneType     | 空值     | 表示空或无值，仅包含一个值 None               |

```Python
# 定义变量
num = 10
score = 98.5
name = "Python"
is_ok = True
color = None
```

定义变量时虽未指定类型，但数据本身有类型，可通过 `type()` 语句获取类型：

```Python
# 定义变量
num = 10
score = 98.5
name = "Python"
is_ok = True
color = None

# 查看数据或变量的类型
print(type(10))
print(type(98.5))
print(type(num))
print(type(score))
print(type(name))
print(type(is_ok))
print(type(color))


# 输出的结果为:
#  <class 'int'>
#  <class 'float'>
#  <class 'int'>
#  <class 'float'>
#  <class 'str'>
#  <class 'bool'>
#  <class 'NoneType'>
```

也可通过 `isinstance()` 检查数据是否属于指定类型，返回 bool 值（True 表示是指定类型，False 表示不是）。语法：`isinstance(数据/变量, 类型)`：

```Python
# 定义变量
num = 10
score = 98.5
name = "Python"
is_ok = True
color = None

# 查看数据或变量是否是指定的类型
print(isinstance(10, int))
print(isinstance(98.5, float))
print(isinstance(num, int))
print(isinstance(score, float))

# 输出结果为:
# True
# True
# True
# True
```

**说明：** 变量本身没有类型，`type(变量)` 输出的是变量中存储的数据的类型。

#### 8.2.2 字符串类型

##### 定义

定义字符串常见有三种方式：单引号、双引号、三引号。

```Python
# 单引号定义
s1 = 'It is very interesting'
print(s1)
# 双引号定义
s2 = "Hello Python"
print(s2)
# 三引号定义(多行字符串)
s3 = """
尊敬的客户:
  感谢您选择我们公司的产品。
  我们将会为您竭诚的服务。
  祝好 ~
"""
print(s3)
```

三引号定义的多行字符串会保留格式（换行、缩进等），适合定义格式复杂的长文本。

字符是文本世界的基本组成单位，一个字母、数字、标点符号、汉字都是一个字符，字符串由字符组成。

**问题：** 如果字符串本身包含 `'` 或 `"` 怎么办？例如 `It's very interesting` 中的 `'`。

**方案1：** 若字符串含单引号 `'`，定义时用双引号；若含双引号 `"`，定义时用单引号。

```Python
# 字符串中存在单引号 ' ，定义字符串使用上引号 "
s1 = "It's is very interesting"

# 字符串中存在双引号 " ，定义字符串使用单引号
s2 = '会议中，团队围绕着 "求是"、"求实" 展开了激烈的讨论'
```

**方案2：** 使用转义字符表示符号本身的含义，常见转义字符：

| **转义字符** | **名称** | **作用**                              |
| ------------ | -------- | ------------------------------------- |
| \\'          | 单引号   | 表示单引号 ' 本身                     |
| \\"          | 双引号   | 表示双引号 " 本身                     |
| \\n          | 换行符   | 开始新的一行（换行）                  |
| \\t          | 制表符   | 增加缩进，缩进一个制表符（Tab）的大小 |

示例：

```Python
# \' 表示单引号本身
s1 = 'It\'s is very interesting'
print(s1)

# \" 表示双引号本身
s2 = "会议中，团队围绕着 \"求是\"、\"求实\" 展开了激烈的讨论"
print(s2)

# \n 表示换行 , \t 表示制表符
s3 = "尊敬的各位来宾: \n\t大家中午好！欢迎大家不远万里前来参加此次活动，我代表主办方对各位的到来表示衷心的感谢 ~"
print(s3)
```

##### 拼接

将多个字符串拼接成一个字符串，可直接使用 `+` 拼接：

```Python
*# 方式一: 多个字符串字面量直接写即可 (仅限于字面量)*
slogan = "黑马程序员" "成就IT黑马"
print(slogan)

*# 方式二: 多个字符串使用 + 号拼接 (字面量、变量都可以)*
slogan2 = "黑马程序员" + "成就IT黑马"
print(slogan2)

s1 = "人生苦短"
s2 = "我用Python"
print("吉多范罗苏姆: " + s1 + ", " + s2)
```

注意：`+` 可拼接两个字符串，但无法直接拼接字符串与非字符串（非字符串类型需先转换为字符串类型）。

**案例：**

根据自己的实际情况输出个人信息："大家好，我是王林，今年18岁，学习的专业是软件工程，爱好Python、Java"

```Python
name = "王林"
age = 18
pro = "软件工程"
hobby = "Python、Java"
message = "大家好阿，我是" + name + "，今年" + str(age) + "岁，学习的专业是" + pro + "，爱好" + hobby

print(message)
```

**`str(...)`：** Python 函数，将一个非字符串类型数据转换为字符串类型。

大量字面量与字符串变量拼接时，手动拼接繁琐且易破坏字符串完整性，还需处理类型转换。Python 中可通过字符串格式化解决。

##### 格式化

- 方式一：通过 `%占位符` 完成字符串与变量的快速拼接（`%` 表示占位，`s` 表示将变量转为字符串放入占位位置）。

```Python
# 只有一个占位符 %s
my_name = "莫厉海"
print("大家好，我是 %s，欢迎大家进入AI应用开发的学习" % my_name)

# 存在多个占位符 %s
slogan1 = "人生苦短"
slogan2 = "我用Python"
print("吉多范罗苏姆: %s, %s" % (slogan1, slogan2))
```

提示：前面有多少个占位符（`%s`），后面就需要对应数量的变量（或数据），前后数量需一致。

- 方式二：通过 f-string 格式化字符串，语法为 `f"内容{变量/表达式}"`（推荐）。

```Python
my_name = "莫厉海"
print(f"大家好，我是 {my_name}，欢迎大家进入AI应用开发的学习")

slogan1 = "人生苦短"
slogan2 = "我用Python"
print(f"吉多范罗苏姆: {slogan1}, {slogan2}")
```

提示：f-string 中 `{}` 不仅限于变量，还可放入任何有效的 Python 表达式，包括算术运算、函数调用等。

### 8.3 输入与输出

前面演示的数据都是写死在代码中的，不够灵活。程序中如何获取用户键盘输入的数据？

![image.png](图片/day01/image%2017.png)

这需要用到输入与输出。

#### 8.3.1 介绍

- **输入**：在程序中接收键盘录入的数据，使用 `input` 语句（函数），用法：`s = input(提示信息)`
- **输出**：将数据输出到控制台，使用 `print` 语句（函数），语法：`print(数据...)`
- **演示：**

```Python
*# 接收键盘录入*
name = input("请输入您的姓名: ")
print(f"欢迎您, {name}")

age = input("请输入您的年龄: ")
print(f"您今年 {age} 岁")
```

执行效果：

![image.png](图片/day01/image%2048.png)

注意：无论键盘输入什么数据，获取到的永远是字符串类型（如需进一步运算处理，按需转换类型）。

#### 8.3.2 案例

![image.png](图片/day01/image%2051.png)

- **需求：** 小智的银行卡中有 10000 元，到 ATM 进行取钱操作，根据输入金额执行取钱，取钱后展示银行卡余额。
- **步骤：**
  1. 输入密码
  2. 输入取款金额
  3. 计算余额并取出

- **代码实现：**

```Python
*# 案例: 银行卡ATM取款*
*# 总金额*
total = 10000

*# 1. 输入密码*
password = input("请输入您的银行卡密码: ")
print(f"密码正确, {password}")

*# 2. 输入取款金额*
num = input("请输入您的取款金额: ")

*# 3. 计算余额并输出 --> num 转为 int类型 ---> int(..)*
print(f"取款后银行卡余额为: {total - int(num)}")
```

**总结：**

1. 如何获取用户键盘录入的数据？
   - `s = input('提示信息')`
2. 如何进行数据类型转换（如字符串转数字、数字转字符串）？
   - 转 int 类型：`int(..)`
   - 转 str 类型：`str(..)`
   - 转 float 类型：`float(..)`
   - 转 bool 类型：`bool(..)`

### 8.4 运算符

软件开发中数据之间的操作也涉及各类运算符，按操作方式分为四类：

- 算术运算符
- 赋值运算符
- 比较运算符
- 逻辑运算符

#### 8.4.1 算术运算符

**算术运算符**用于执行基本数学运算，作用于一个或多个操作数，产生计算结果。

| **运算符** | **描述**  | **举例说明**                                  |
| ---------- | --------- | --------------------------------------------- |
| **+**      | 加法      | 1 + 5：1 加上 5                               |
| **-**      | 减法      | 8 – 3：8 减 3                                 |
| **\***     | 乘法      | 3 \* 8：3 乘以 8                              |
| **/**      | 除法      | 10 / 5：10 除以 5，结果是小数                 |
| **//**     | 整除      | 10 // 3：10 整除 3，结果为整数                |
| **%**      | 取余/求模 | 10 % 3：10 模于 3，结果为 1（10 除 3 取余数） |
| **\*\***   | 幂指数    | 10 \*\* 3：10 的 3 次方                       |

这些符号在键盘上的位置：

![image.png](图片/day01/image%2029.png)

**演示：**

```Python
*# 算术运算符 + - * / // % **
print("10 + 4 = ", 10 + 4)  # 加
print("10 - 4 = ", 10 - 4)  # 减
print("10 * 4 = ", 10 * 4)  # 乘
print("10 / 4 = ", 10 / 4)  # 除 - 2.5
print("10 // 4 = ", 10 // 4) # 整除(结果为整数) - 2
print("10 % 4 = ", 10 % 4)  # 取余/求模 - 2
**print("10 ** 4 = ", 10 ** 4) # 幂指数, 10的4次方 - 10000*
```

**案例：**

需求：输入两个数 x 和 y，分别计算并输出 x+y 与 x-y 的结果。

```Python
*# 案例: 输入两个数 x 和 y , 计算 x + y 以及 x - y 的结果并输出*
*# float(..) ---> 将其他类型 转为 浮点数类型*
*x = float(input("请输入x的值: "))*
*y = float(input("请输入y的值: "))*

*# 0.09999999999999998 --> 精度损失 ; 由于计算机底层是基于 二进制 进行数据的存储与处理, 二进制是无法准确的表示所有的小数, 因此涉及到浮点数的运算, 可能会损失精度 .*
*print("x + y = ", x + y)*
*print("x - y = ", x - y)*
```

**提示：** 计算机底层基于二进制计算和存储，而二进制无法精确表示所有小数，因此浮点数运算可能损失精度。例如计算 `0.7 + 0.1` 可能得到 `0.7999999999999999`。

#### 8.4.2 赋值运算符

赋值运算符用于将值（或表达式结果）保存到变量中（把右边的值赋给左边的变量）。

| **运算符** | **描述**         | **举例说明**                                                       |
| ---------- | ---------------- | ------------------------------------------------------------------ |
| **=**      | 赋值运算符       | 把 = 号右边的结果赋值给左边的变量，如 num = 1+2，结果 num 的值为 3 |
| **+=**     | 加法赋值运算符   | num += 2 等效于 num = num + 2                                      |
| **-=**     | 减法赋值运算符   | num -= 2 等效于 num = num – 2                                      |
| **\*=**    | 乘法赋值运算符   | num _= 2 等效于 num = num _ 2                                      |
| **/=**     | 除法赋值运算符   | num /= 2 等效于 num = num / 2                                      |
| **%=**     | 取模赋值运算符   | num %= 2 等效于 num = num % 2                                      |
| **//=**    | 取整除赋值运算符 | num //= 2 等效于 num = num // 2                                    |
| **\*\*=**  | 幂赋值运算符     | num **= 2 等效于 num = num ** 2                                    |

演示代码：

```Python
*# # # # # # # # # # # #  赋值运算符: = += -= *= /= %= //= **=   # # # # # # # # # # # # #*
num = 85

num += 10  *# num = num + 10*
print("num += 10 后, num = ", num)  *# 95*

num -= 10  *# num = num - 10*
print("num -= 10 后, num = ", num) *# 85*

num *= 10  *# num = num * 10*
print("num *= 10 后, num = ", num) *# 850*

*# num /= 10  # num = num / 10*
print("num /= 10 后, num = ", num) *# 85.0*

num //= 10 *# num = num // 10*
print("num //= 10 后, num = ", num) *# 8.0*

num %= 3  *# num = num % 3*
print("num %= 3 后, num = ", num) *# 2.0*

num **= 3  *# num = num ** 3*
print("num **= 3 后, num = ", num) *# 8.0*
```

#### 8.4.3 比较运算符

比较运算符（关系运算符）用于比较两个值之间的关系，计算两边表达式后返回布尔值（True 表示关系成立，False 表示不成立）。

| **运算符** | **描述** | **举例说明**                 |
| ---------- | -------- | ---------------------------- |
| **==**     | 等于     | a == b 判断 a 是否等于 b     |
| **!=**     | 不等于   | a != b 判断 a 是否不等于 b   |
| **>**      | 大于     | a > b 判断 a 是否大于 b      |
| **>=**     | 大于等于 | a >= b 判断 a 是否大于等于 b |
| **<**      | 小于     | a < b 判断 a 是否小于 b      |
| **<=**     | 小于等于 | a <= b 判断 a 是否小于等于 b |

演示代码：

```Python
*# # # # # # # # # # # #  比较运算符: ==  !=  >  >=  <  <=   # # # # # # # # # # # # #*
print("100 == 100 吗 : ", 100 == 100)    *#True*
print("'100' == '100' 吗 : ", "100" == "100")    *#True*
print("100 != 100 吗 : ", 100 != 100)   *#False*

print("100 < 100 吗 : ", 100 < 100)    *#False*
print("100 <= 100 吗 : ", 100 <= 100)  *#True*

print("100 > 100 吗 : ", 100 > 100)   *#False*
print("100 >= 100 吗 : ", 100 >= 100) *#True*
```

思考下列需求使用哪种比较运算符：

- 判断一个数是否为偶数（使用哪个关系运算符？）
- 电商支付功能，判断银行卡余额是否足够
- 电商购买商品业务，判断货物库存是否足够
- 点餐项目筛选商品，要求价格不超过 100 元

#### 8.4.4 逻辑运算符

以一组案例介绍逻辑运算符。

![image.png](图片/day01/image%2056.png)

例如在京东买手机，需求是价格在 1000-5000 之间、品牌为华为、商家为官方旗舰店。这三个条件必须全部成立才符合要求，即“价格在 1000-5000 之间 **并且** 品牌为华为 **并且** 商家为官方旗舰店”。这里的“并且”就是逻辑运算符。

**逻辑运算符**用于连接多个条件（布尔）表达式（其值为“真”或“假”），返回最终布尔结果。如：`a < b and b < c`。

| **运算符** | **描述**       | **举例说明**                                           |
| ---------- | -------------- | ------------------------------------------------------ |
| **and**    | 逻辑与（并且） | 同时成立才符合（左右都为 True，结果才为 True）         |
| **or**     | 逻辑或（或者） | 只要有一个符合即可（左右有一个为 True，结果就为 True） |
| **not**    | 逻辑非（取反） | 取反操作，True 变 False，False 变 True                 |

代码演示：

```Python
*# # # # # # # # # # # # #  逻辑运算符: and   or   not   # # # # # # # # # # # # #*
*# 案例1: 键盘输入一个整数, 判断这个数字是否在 10-20 之间 --> 在: True, 不在: False*
n = int(input("请输入一个整数: "))

print(f"{n}在10-20之间: ", n >= 10 and n <= 20) *# and连接的条件是并且的关系, 两个条件同时成立(True), 结果才是True; 否则, 就是False*
print(f"{n}在10-20之间: ", 10 <= n <= 20) *# and连接的条件是并且的关系, 两个条件同时成立(True), 结果才是True; 否则, 就是False*


*# 案例2: 键盘输入一个整数, 判断这个数字是否不在10-20之间*
n = int(input("请输入一个整数: "))

print(f"{n}不在10-20之间: ", n < 10 or n > 20) *# or连接的条件, 是或者的关系, 只要其中有一个成立(True), 结果就是True; 全部不成立, 结果才是False*
```

逻辑运算符的应用场景：

![image.png](图片/day01/image%2038.png)

- 选择登录方式时，可选二维码登录、密码登录、短信登录，这几种之间是 and 还是 or？（二维码 / 密码 / 短信，任选其一即可，是 or）
- 密码登录时，输入的用户名和密码之间使用哪种逻辑运算符？（用户名正确 **并且** 密码正确，是 and）
