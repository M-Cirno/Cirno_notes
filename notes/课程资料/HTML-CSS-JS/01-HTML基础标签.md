---
title: HTML基础标签
date: 2026-11-16
categories:
  - "课程资料"
  - "HTML-CSS-JS"
tags:
  - "JavaScript"
  - "CSS"
  - "前端"
---

## 一、初识前端

前端开发，简单来说，是负责网页的外观和功能实现的开发过程。就像我们打开一个网页时，看到的页面布局、颜色、字体、按钮这些元素，还有点击按钮后发生的变化，比如跳转页面、弹出窗口或者加载新内容，这些都是前端开发的工作。

[京东(JD.COM)-正品低价、品质保障、配送及时、轻松购物！](https://www.jd.com/)

> **提示**
>
> 可以这样讲，目前大家在电脑上通过浏览器访问的所有网页，以及手机上使用的大部分 APP，都是由前端技术开发而来的。

一个完整的项目想要上线被用户访问，一般都需要经过如下几个阶段：

![画板](https://cdn.nlark.com/yuque/0/2025/jpeg/22479650/1742884666071-72b83d4f-7358-4892-a1be-2e80b73c26f5.jpeg)

前端开发主要由三部分组成：

1. **HTML（超文本标记语言）**：这是构建网页的基础，用来定义网页的内容结构，比如标题、段落、图片等。
2. **CSS（层叠样式表）**：用来美化网页，控制颜色、字体、布局等视觉效果，让网页看起来更吸引人。
3. **JavaScript**：这是一种脚本语言，用来实现网页的动态交互功能，比如表单验证、下拉菜单、滑动效果等。

## 二、HTML 概述

**HTML**：HyperText Markup Language，超文本标记语言。

- **超文本**：超越了文本的限制，比普通文本更强大。除了文字信息，还可以定义图片、音频、视频等内容。
- **标记语言**：由标签 `<标签名>` 构成的语言。

HTML 标签都是预定义好的。例如：使用 `<h1>` 标签展示标题，使用 `<a>` 展示超链接，使用 `<img>` 展示图片，使用 `<video>` 展示视频。

HTML 代码直接在浏览器中运行，HTML 标签由浏览器解析。

下面展示的是一段 HTML 代码经过浏览器解析，呈现的效果如右图所示：

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742885081929-1ef8780f-e29e-4c8b-9e8d-3259c4bd5d7c.png)

## 三、HTML 常用标签

**HTML 骨架**

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>
  <body>
    网页内容
  </body>
</html>
```

- `html`：整个网页。
- `head`：网页头部，用来存放给浏览器看的信息，例如 CSS。
  - `title`：网页标题。
- `body`：网页主体，用来存放给用户看的信息，例如图片、文字。

**标签结构：**

- 标签要成对出现，中间包裹内容。
- `<>` 里面放英文字母（标签名）。
- 结束标签比开始标签多 `/`。
- 标签分类：双标签和单标签。

### 3.1 标题标签

一般用在新闻标题、文章标题、网页区域名称、产品名称等。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>
  <body>
    <h1>这是一级标题</h1>
    <h2>这是二级标题</h2>
    <h3>这是三级标题</h3>
    <h4>这是四级标题</h4>
    <h5>这是五级标题</h5>
    <h6>这是六级标题</h6>
  </body>
</html>
```

显示特点：文字加粗，字号逐渐减小，独占一行（换行）。

> **PS**：跟 Word 文档里面的标题一样。

### 3.2 段落标签

一般用在新闻段落、文章段落、产品描述信息等。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>
  <body>
    <p>
      这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落
    </p>
    <p>
      这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落
    </p>
  </body>
</html>
```

显示特点：独占一行，段落之间存在间隙。

### 3.3 换行和水平线

- **换行：** `<br>`
- **水平线：** `<hr>`

```html
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>网页标题</title>
</head>

<body>
    <p>
        这是一个段落这是一个段落这是一个段落这是一个段落,开始换行 <br>
        这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落
    </p>
    <!-- 水平线标签 -->
    <hr></hr>
    <p>
      这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落这是一个段落
    </p>
</body>

</html>
```

### 3.4 文本格式标签

为文本添加特殊格式，以突出重点。常见的文本格式：加粗、倾斜、下划线、删除线等。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742885528999-a339bb6e-53f2-446b-9815-dee1a69dc93c.png)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>

  <body>
    <!-- 加粗 -->
    <b>我是一段加粗的文本</b>
    <br />
    <!-- 斜体 -->
    <i>我是一段斜体的文本</i>
    <br />
    <!-- 下划线 -->
    <u>我是一段下划线的文本</u>
    <br />
    <!-- 删除线 -->
    <s>我是一段删除线的文本</s>
    <br />
  </body>
</html>
```

### 3.5 图片标签

在网页中插入图片。

```html
<img src="图片的 URL" />
```

`src` 用于指定图像的位置和名称，是 `<img>` 的必须属性。

**图像属性：**

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742885666531-fb531476-e38b-407f-b95a-2521aca2c820.png)

**属性语法：**

- `属性名="属性值"`
- 属性写在尖括号里面，标签名后面，标签名和属性之间用空格隔开，不区分先后顺序。

**路径写法：**

路径指的是查找文件时，从起点到终点经历的路线。

路径分类：

- 相对路径：从当前文件位置出发查找目标文件。
  - `./`：代表从当前文件夹下查找文件。
  - `../`：代表从上一级文件夹下查找文件。
- 绝对路径：从盘符出发查找目标文件。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>

  <body>
    <!-- 图片标签 -->
    <!-- <img src="./imgs/1.jpg" alt="美女图片"> -->
    <!-- src属性 : 图片的资源地址 , 可以是一个本地图片也可以是一个网络图片 -->
    <!-- 本地图片地址写法 
      相对路径 : 图片资源相对当前页面的路径
        - ./ : 从当前目录下开始查找
        - ../ : 从当前目录的上一级目录开始查找
       绝对路径 : 从系统磁盘根目录下开始查找
    -->
    <!-- 相对路径 -->
    <!--  <img src="../day01-HTML/imgs/1.jpg" alt=""> -->
    <!-- 绝对路径 -->
    <!-- <img src="F:\系统资料\图片\2.jpg" alt=""> -->
    <!-- 网络路径 -->
    <img src="https://img0.baidu.com/it/u=196744668,1013500348&fm=253&fmt=auto&app=138&f=JPEG?w=800&h=500" alt="" />
  </body>
</html>
```

### 3.6 超链接标签

作用：点击跳转到其他页面。

```html
<a href="https://www.baidu.com">跳转到百度</a>
```

**`href` 属性值是跳转地址，是超链接的必须属性。**

> **注意：**
>
> - 超链接默认是在当前窗口跳转页面，添加 `target="_blank"` 实现新窗口打开页面。
> - 拓展：开发初期，不确定跳转地址，则 `href` 属性值写为 `#`，表示空链接，页面不会跳转，在当前页面刷新一次。

```html
<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>网页标题</title>
</head>

<body>
  <!-- 跳转到网络路径 -->
  <a href="http://www.baidu.com" target="_blank">百度一下</a>
  <hr></hr>
  <!-- 跳转到本地路径 -->
  <a href="./06-图片标签.html">06-图片标签.html</a>
  <!--
      target属性 :  以什么方式打开网页
        _blank : 新窗口打开
        _self : 当前窗口打开
  -->
  <hr>
  <a href="http://www.baidu.com" target="_blank">百度一下_blank</a> <br>
  <hr>
  <a href="http://www.baidu.com" target="_self">百度一下_self</a> <br>
</body>

</html>
```

### 3.7 音频标签

```html
<audio src="音频的 URL"></audio>
```

**常用属性：**

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742886069659-b98ca8e2-8401-4745-9ca1-512144f45eea.png)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>

  <body>
    <!-- 音频标签 -->
    <audio src="./audio/暗里着迷.mp3" controls loop autoplay></audio>
  </body>
</html>
```

### 3.8 视频标签

```html
<video src="视频的 URL"></video>
```

**常用属性：**

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742886137409-fe584758-b1bb-47bf-a6a7-8376903de475.png)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>

  <body>
    <!-- 视频标签 src可以给本地路径也可以给网络路径 -->
    <video src="./video/01-课程概述.mp4" controls autoplay></video>
  </body>
</html>
```

### 3.9 语义化标签

没有独特意义和效果，用于布局网页（划分网页区域，摆放内容）。

- `div`：独占一行。
- `span`：不换行。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>网页标题</title>
  </head>

  <body>
    <!-- div标签 : 独占一行 -->
    <div>这是一个div标签</div>
    <div>这是一个div标签</div>
    <hr />
    <!-- span标签 : 不独占一行 -->
    <span>这是一个span标签</span>
    <span>这是一个span标签</span>
  </body>
</html>
```

## 四、综合案例

### 4.1 企业介绍

完成下面企业简介的网页制作。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742887203978-da22a774-d3bb-45db-b961-7a8b62ca069b.png)

文字素材如下：

```html
企业简介 传智教育(股票代码
003032)，隶属江苏传智播客教育科技股份有限公司，注册资本4亿元，是第一个实现A股IPO的教育企业，公司致力于培养高精尖数字化人才，主要培养人工智能、python+大数据开发、智能制造、软件、互联网、区块链等数字化专业人才及数据分析、网络营销、新媒体等数字化应用人才。公司由一批拥有10年以上开发管理经验，且来自互联网或研究机构的IT精英组成，负责研究、开发教学模式和课程内容。公司具有完善的课程研发体系，一直走在整个行业发展的前端，在行业内竖立起了良好的品质口碑。
民族振兴靠人才，中华民族正处于伟大复兴之路上，要赢得国际竞争，需要拥有大量的科技人才，我们将肩负起民族使命，在三尺讲台诲人不倦著书立说，为科技行业培养出大量的优秀人才，促进民族伟大复兴！我们的使命是：为中华民族伟大复兴而讲课，为千万学生少走弯路而著书。
探索教育之路，长途漫漫。传智教育希望可以通过自己的努力，寻找出一条更符合人类自然成长规律的教育之路，建立起一个新的教育生态环境，让中国的家长和孩子们在现有的教育体系之外，再多一些选择的机会。因此
“探索教育本源，开辟教育新生态”
便成为了所有传智人为之奋斗的终极愿景，也是所有传智人共同努力的目标。为此，15年来，传智人不曾有一丝懈怠，相信在传智人的不懈努力下，大道不远，终在脚下。
江苏传智播客教育科技股份有限公司 版权所有Copyright 2006-2018©, All Rights Reserved 苏ICP备16007882
```

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>企业简介</title>
  </head>

  <body>
    <h1>企业简介</h1>
    <hr />

    <p>
      <span style="color: red;">传智教育</span>
      (股票代码
      003032)，隶属江苏传智播客教育科技股份有限公司，注册资本4亿元，是第一个实现A股IPO的教育企业，公司致力于培养高精尖数字化人才，主要培养人工智能、python+大数据开发、智能制造、软件、互联网、区块链等数字化专业人才及数据分析、网络营销、新媒体等数字化应用人才。公司由一批拥有10年以上开发管理经验，且来自互联网或研究机构的IT精英组成，负责研究、开发教学模式和课程内容。公司具有完善的课程研发体系，一直走在整个行业发展的前端，在行业内竖立起了良好的品质口碑。
    </p>

    <p>
      民族振兴靠人才，中华民族正处于伟大复兴之路上，要赢得国际竞争，需要拥有大量的科技人才，我们将肩负起民族使命，在三尺讲台诲人不倦著书立说，为科技行业培养出大量的优秀人才，促进民族伟大复兴！我们的使命是：为中华民族伟大复兴而讲课，为千万学生少走弯路而著书。
    </p>

    <p>
      探索教育之路，长途漫漫。传智教育希望可以通过自己的努力，寻找出一条更符合人类自然成长规律的教育之路，建立起一个新的教育生态环境，让中国的家长和孩子们在现有的教育体系之外，再多一些选择的机会。因此
      “探索教育本源，开辟教育新生态”
      便成为了所有传智人为之奋斗的终极愿景，也是所有传智人共同努力的目标。为此，15年来，传智人不曾有一丝懈怠，相信在传智人的不懈努力下，大道不远，终在脚下。
    </p>
    <hr />

    <div style="text-align: center;font-size: 12px;color: gray;">江苏传智播客教育科技股份有限公司</div>

    <div style="text-align: center;font-size: 12px;color: gray;">
      版权所有Copyright 2006-2018©, All Rights Reserved 苏ICP备16007882
    </div>
  </body>
</html>
```
