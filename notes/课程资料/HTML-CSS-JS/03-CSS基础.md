---
title: CSS基础
date: 2026-11-16
categories:
  - "课程资料"
  - "HTML-CSS-JS"
tags:
  - "JavaScript"
  - "CSS"
  - "前端"
outline: [2, 4]
---

## 一、CSS 初体验

层叠样式表（Cascading Style Sheets，缩写为 CSS），是一种 **样式表** 语言，用来 **描述 HTML 文档的呈现**（**美化内容**）。

书写位置：**title 标签下方添加 style 双标签，style 标签里面书写 CSS 代码**。

```html
<title>CSS 初体验</title>
<style>
  /* 选择器 { } */
  p {
    /* CSS 属性 */
    color: red;
  }
</style>
<p>体验 CSS</p>
```

> **提示**：属性名和属性值成对出现 → 键值对。

**CSS 引入方式**

- **行内样式**：CSS 写在标签的 `style` 属性值里（配合 JavaScript 使用）。

```html
<div style="color: red; font-size:20px;">这是 div 标签</div>
```

- **内联样式**：CSS 代码写在 `style` 标签里面（学习使用）。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS引入方式</title>
    <!-- 内联样式 -->
    <style>
      div {
        color: red;
      }
    </style>
  </head>

  <body>
    <!-- 行内样式 -->
    <!-- <div style="color: red;">CSS引入方式</div> -->
    <div>CSS引入方式</div>
  </body>
</html>
```

- **外联样式**：CSS 代码写在单独的 CSS 文件中（`.css`），在 HTML 使用 `link` 标签引入（开发使用）。

```html
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CSS引入方式</title>
    <!-- 内联样式 -->
    <!-- <style>
        div{
            color: red;
        }
    </style> -->
    <!-- 外联样式 -->
    <link rel="stylesheet" href="./css/style.css"></link>
</head>

<body>
    <!-- 行内样式 -->
    <!-- <div style="color: red;">CSS引入方式</div> -->
    <div>CSS引入方式</div>
</body>

</html>
```

## 二、CSS 选择器

在一个 HTML 页面中，标签有很多，那么 CSS 怎么能够快速地找到这个标签，并且为它设置样式呢？

在一个 HTML 页面中，标签有很多，有很多标签的展示效果是一样的，难道要分别为这些标签设置相同的样式吗？

> 通过 CSS 选择器，就能够快速地从网页中定位标签，并且设置样式了。同时如果有相同的样式，只用设置一遍就可以了。
>
> CSS 选择器作用：**查找标签**，设置样式。

### 2.1 标签选择器

> 标签选择器：使用 **标签名** 作为选择器 → 选中 **同名标签设置相同的样式**。

例如：`p`、`h1`、`div`、`a`、`img`……

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS引入方式</title>
    <style>
      /* 标签名选择器  */
      div {
        color: red;
      }
      p {
        color: blue;
      }
    </style>
  </head>

  <body>
    <div>我是一个div标签</div>
    <p>我是一个p标签</p>
    <div>我是一个div标签</div>
  </body>
</html>
```

> **注意**：标签选择器 **无法差异化** 同名标签的显示效果。

### 2.2 类选择器

> 作用：查找标签，**差异化**设置标签的显示效果。

步骤：

- 定义类选择器 → `.类名`
- 使用类选择器 → 标签添加 `class="类名"`

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS引入方式</title>
    <style>
      /* 类选择器 : 选择指定class属性值的标签 */
      .d1 {
        color: red;
      }
      .d2 {
        color: blue;
      }
      /* 一个标签可以设置多个class值,多个值之间使用空格隔开 */
      .d3 {
        background-color: aqua;
      }
    </style>
  </head>

  <body>
    <div class="d1">我是一个div标签</div>
    <p>我是一个p标签</p>
    <div class="d2 d3">我是一个div标签</div>
    <div class="d1">我是一个div标签</div>
  </body>
</html>
```

注意：

- 类名 **自定义**，不要用纯数字或中文，尽量用英文命名。
- 一个类选择器 **可以供多个标签使用**。
- **一个标签可以使用多个类名**，类名之间用 **空格** 隔开。

> 开发习惯：类名见名知意，多个单词可以用 `-` 连接，例如：`news-hd`。

### 2.3 id 选择器

> 作用：查找标签，差异化设置标签的显示效果。

场景：id 选择器一般 **配合 JavaScript** 使用，很少用来设置 CSS 样式。

步骤：

- 定义 id 选择器 → `#id名`
- 使用 id 选择器 → 标签添加 `id="id名"`

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS引入方式</title>
    <style>
      /* id 选择器 : 选择匹配指定id属性值的标签
         id一般认为是标签的唯一标识 , 一个id值建议在同一个页面中只使用一次
         id选择器用于精确的选中某个标签
      */
      #div1 {
        color: red;
      }
    </style>
  </head>

  <body>
    <div id="div1">我是一个div标签</div>
    <p>我是一个p标签</p>
    <div>我是一个div标签</div>
    <div>我是一个div标签</div>
  </body>
</html>
```

> 规则：同一个 id 选择器在一个页面只能使用一次。

### 2.4 通配符选择器

> 作用：查找页面 **所有** 标签，设置相同样式。

通配符选择器：`*`，不需要调用，浏览器自动查找页面所有标签，设置相同的样式。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS引入方式</title>
    <style>
      * {
        color: aqua;
        margin: 0px;
        padding: 0px;
      }
    </style>
  </head>

  <body>
    <h1>我是标题1</h1>
    <h2>我是标题2</h2>
    <h3>我是标题3</h3>
    <p>我是一个p标签</p>
  </body>
</html>
```

> 经验：通配符选择器可以用于 **清除标签的默认样式**，例如：标签默认的外边距、内边距。

![图示](https://dwxw-interview.oss-cn-hangzhou.aliyuncs.com/assets/202503251700701.png)

### 2.5 复合选择器

定义：由两个或多个基础选择器，通过不同的方式组合而成。

作用：更准确、更高效地选择目标元素（标签）。

#### 2.5.1 后代选择器

后代选择器：**选中某元素的后代元素**。

选择器写法：`父选择器 子选择器 { CSS 属性 }`，父子选择器之间用 **空格** 隔开。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS选择器-后代元素选择器</title>
    <style>
      /* 控制div中的所有span标签的字体大小设置为20px , 颜色设置为红色 */
      div span {
        font-size: 20px;
        color: red;
      }
    </style>
  </head>

  <body>
    <div>
      <span>我是div中的span标签</span>
      <p>
        <span>我是div中的p标签下的span标签</span>
      </p>
    </div>
    <span>我是外面的span标签</span>
  </body>
</html>
```

#### 2.5.2 子代选择器

子代选择器：选中某元素的子代元素（**最近的子级**）。

选择器写法：`父选择器 > 子选择器 { CSS 属性 }`，父子选择器之间用 **>** 隔开。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS选择器-后代元素选择器</title>
    <style>
      /* 控制div中的第一层级子元素的span标签的背景颜色为红色,字体大小为20px */
      div > span {
        color: red;
        font-size: 20px;
      }
    </style>
  </head>

  <body>
    <div>
      <span>我是div中的span标签</span>
      <p>
        <span>我是div中的p标签下的span标签</span>
      </p>
    </div>
    <span>我是外面的span标签</span>
  </body>
</html>
```

#### 2.5.3 并集选择器

并集选择器：选中 **多组标签** 设置 **相同** 的样式。

选择器写法：`选择器1, 选择器2, …, 选择器N { CSS 属性 }`，选择器之间用 **,** 隔开。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CSS选择器-并集选择器</title>
    <style>
      /* 控制p标签和a标签以及标题标签中的内容颜色为红色 */
      p,
      a,
      h1 {
        color: red;
      }
    </style>
  </head>

  <body>
    <div>
      <span>我是div中的span标签</span>
      <p>
        <span>我是div中的p标签下的span标签</span>
      </p>
      <a href="">我是一个a标签</a>
      <h1>我是一个标题标签</h1>
    </div>
    <span>我是外面的span标签</span>
  </body>
</html>
```

#### 2.5.4 交集选择器

交集选择器：选中 **同时满足多个条件** 的元素。

选择器写法：`选择器1选择器2 { CSS 属性 }`，选择器之间连写，没有任何符号。

```html
<style>
  p.box {
    color: red;
  }
</style>

<p class="box">p 标签，使用了类选择器 box</p>
<p>p 标签</p>
<div class="box">div 标签，使用了类选择器 box</div>
```

> 注意：如果交集选择器中有标签选择器，标签选择器必须书写在最前面。

#### 2.5.5 伪类选择器

伪类选择器：伪类表示元素 **状态**，选中元素的某个状态设置样式。

鼠标悬停状态：**选择器:hover { CSS 属性 }**

```html
<style>
  a:hover {
    color: red;
  }
  .box:hover {
    color: green;
  }
</style>

<a href="#">a 标签</a>
<div class="box">div 标签</div>
```

### 2.6 选择器总结

#### 2.6.1 基本选择器

| **基本选择器** | **说明**             | **举例**                                       |
| :------------- | :------------------- | :--------------------------------------------- |
| 标签选择器     | 选择页面中同名标签   | `div {color: red;}`                            |
| 类选择器       | 选择 1 个或者多个    | `.red {color: red;}` `<div class="red"></div>` |
| id 选择器      | 唯一的，只能使用一次 | `#red {color: red;}` `<div id="red"></div>`    |
| 通配符选择器   | 选择所有的标签       | `* {color: red;}`                              |

#### 2.6.2 复合选择器

| **复合选择器** | **说明**                                      | **举例**                     |
| :------------- | :-------------------------------------------- | :--------------------------- |
| 后代选择器     | 选择子孙后代，用 `空格` 隔开                  | `div span {color: red;}`     |
| 子代选择器     | 只选最近一级孩子（亲儿子选择器），用 `>` 隔开 | `div>span{color: red;}`      |
| 并集选择器     | 选择多个标签，用 `逗号` 隔开，理解为“和”      | `div, span, p {color: red;}` |
| 交集选择器     | 既又的关系，既是某标签，又是某类名            | `p.one {color: red;}`        |
| 伪类选择器     | 状态关系，`:hover` 鼠标经过                   | `div:hover {color: red;}`    |

## 三、字体控制样式

### 3.1 字体大小

- 作用：设置字体大小。
- 属性名：`font-size`。
- 属性值：文字尺寸，PC 端网页最常用的单位 **px**。

```css
p {
  font-size: 30px;
}
```

> 经验：谷歌浏览器默认字号是 16px。

### 3.2 行高设置

作用：设置多行文本的间距。

属性名：`line-height`。

属性值：

- 数字 + px
- 数字（当前标签 `font-size` 属性值的倍数）

```plain
line-height: 30px;


/* 当前标签字体大小为16px */
line-height: 2;
```

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742893397726-bac42648-3421-482a-908c-d24617f979cf.png)

场景：单行文字垂直居中。

垂直居中技巧：**行高属性值等于盒子高度属性值**。

```css
div {
  height: 100px;
  background-color: skyblue;

  /* 注意：只能是单行文字垂直居中 */
  line-height: 100px;
}
```

### 3.3 字体族

属性名：`font-family`。

属性值：字体名。

```css
div {
  height: 100px;
  background-color: skyblue;

  /* 注意：只能是单行文字垂直居中 */
  line-height: 100px;

  /* 设置字体 */
  font-family: Microsoft YaHei;
}
```

### 3.5 文本缩进

属性名：`text-indent`。

属性值：

- 数字 + px
- **数字 + em**（推荐：**1em = 当前标签的字号大小**）

```css
p {
  text-indent: 2em;
}
```

### 3.6 文本对齐方式

作用：控制内容水平对齐方式。

属性名：`text-align`。

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742893397735-39f4be82-2b1c-4bd0-b834-8f3bcbf40c5e.png)

> `text-align` 本质是控制内容的对齐方式，属性要设置给内容的父级。

```html
<style>
  div {
    text-align: center;
  }
</style>

<div>
  <img src="./images/1.jpg" alt="" />
</div>
```

### 3.7 文本修饰线

属性名：`text-decoration`。

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742893397740-bfe250e4-c2af-4531-b83d-5b1cb624bbff.png)

### 3.8 color 文字颜色

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742893398095-6985f134-ac42-4057-a547-21ac0f50e32c.png)

> 提示：只要属性值为颜色，都可以使用上述四种颜色表示方式，例如：背景色。

## 四、背景控制样式

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742894550811-df2a2aab-ac19-4d1b-9d92-438f9548cd72.png)

### 4.1 背景图

网页中，使用背景图实现装饰性的图片效果。

- 属性名：`background-image`（`bgi`）
- 属性值：`url(背景图 URL)`

```css
div {
  width: 400px;
  height: 400px;

  background-image: url(./images/1.png);
}
```

> 提示：背景图默认有平铺（复制）效果。

### 4.2 平铺方式

属性名：`background-repeat`（`bgr`）。

```css
div {
  width: 400px;
  height: 400px;
  background-color: pink;
  background-image: url(./images/1.png);

  background-repeat: no-repeat;
}
```

### 4.3 背景图位置

属性名：`background-position`（`bgp`）。

属性值：水平方向位置 垂直方向位置。

- 关键字
- 坐标
  - 水平：正数向右；负数向左
  - 垂直：正数向下；负数向上

```plain
div {
  width: 400px;
  height: 400px;
  background-color: pink;
  background-image: url(./images/1.png);
  background-repeat: no-repeat;

  background-position: center bottom;
  background-position: 50px -100px;
  background-position: 50px center;
}
```

> 提示：
>
> - 关键字取值方式写法，可以颠倒取值顺序。
> - 可以只写一个关键字，另一个方向默认为居中；数字只写一个值表示水平方向，垂直方向为居中。

### 4.4 背景图缩放

作用：设置背景图大小。

属性名：`background-size`（`bgz`）。

常用属性值：

- 关键字
  - `cover`：等比例缩放背景图片以完全覆盖背景区，可能背景图片部分看不见。
  - `contain`：等比例缩放背景图片以完全装入背景区，可能背景区部分空白。
- 百分比：根据盒子尺寸计算图片大小。
- 数字 + 单位（例如：px）。

```plain
div {
  width: 500px;
  height: 400px;
  background-color: pink;
  background-image: url(./images/1.png);
  background-repeat: no-repeat;

  background-size: cover;
  background-size: contain;
}
```

> 提示：工作中，图片比例与盒子比例相同，使用 `cover` 或 `contain` 缩放背景图效果相同。

## 五、显示模式

显示模式：标签（元素）的显示方式。

作用：布局网页的时候，根据标签的显示模式选择合适的标签摆放内容。

### 5.1 块级元素

特点：

- 独占一行。
- 宽度默认是父级的 100%。
- 添加宽高属性生效。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>块元素</title>
    <style>
      /* 块级元素 */
      /* 1. 独占一行 */
      /* 2. 可以设置宽度和高度 */
      /* 3. 宽度默认和父亲一样宽，如果么有父亲，则和浏览器一样宽 */
      .box1,
      .box2 {
        width: 100px;
        height: 100px;
        background-color: pink;
      }
    </style>
  </head>
  <body>
    <p>abc</p>
    <div class="box1">div1</div>
    <div class="box2">
      <p>123</p>
      <p>123</p>
    </div>
  </body>
</html>
```

### 5.2 行内元素

特点：

- 一行可以显示多个。
- 设置宽高属性不生效。
- 宽高尺寸由内容撑开。

### 5.3 行内块元素

特点：

- 一行可以显示多个。
- 设置宽高属性生效。
- 宽高尺寸也可以由内容撑开。

### 5.4 转换显示模式

属性：`display`。

> 经验：
>
> 1. 我们重点记住把行内元素比如链接转换为块级或者行内块即可。
> 2. `display: block` 尽量写到样式的第一行。
> 3. **块级元素可以控制里面的行内元素或者行内块元素 左中右对齐**。
> 4. **块级元素不能控制里面的块级元素对齐**。

## 六、综合案例

### 6.1 新闻详情

网页制作思路：

1. 从上到下，先整体再局部。
2. 先标签，再 CSS 美化。

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743477555386-8cdf4870-8673-4b70-ad9e-f1616456f673.png)

文字素材如下所示：

```plain
在希望的田野上 | 湖北秋收开镰 各地多举措保增产增收

来源：央视网 | 2222年12月12日 12:12:12

央视网消息：眼下，湖北省秋收开镰已有一周多的时间。水稻收割已经超过四成，玉米收割七成。湖北省通过大力推广新品种水稻，建设高标准农田等一系列措施，为秋粮稳产提供有力支撑。

中稻占据了湖北全年粮食产量的一半以上。在湖北的主产区荆门市，370万亩中稻已经收割四成以上。


王化林说的新品种，是湖北省研发的杂交水稻“华夏香丝”，不仅产量高，还具有抗病、抗倒、抗高温的特性。在荆门漳河镇的一工程示范田内，像“华夏香丝”这样抗旱节水的品种还有20多个，这些水稻新品将在荆门全面推广，确保来年增产增收。
此外，湖北还大力推进高标准农田建设。截至今年6月，已建成3980万亩高标准农田。目前，湖北全省仍有1800多万亩中稻正在有序收割中，预计10月中旬收割完毕。
```

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>banner效果</title>
    <style>
      .content {
        width: 60%;
        margin: auto;

        .title {
          font-size: 30px;
          color: #333333;
        }

        .author {
          font-size: 14px;
          color: #999999;
        }

        p {
          font-size: 18px;
          color: #333333;
          text-indent: 40px;
        }

        .imgDiv {
          text-align: center;
        }
      }
    </style>
  </head>

  <body>
    <div class="content">
      <h2 class="title">在希望的田野上 | 湖北秋收开镰 各地多举措保增产增收</h2>

      <div class="author">来源：央视网 | 2222年12月12日 12:12:12</div>

      <p>
        <strong>央视网消息：</strong>
        眼下，湖北省秋收开镰已有一周多的时间。水稻收割已经超过四成，玉米收割七成。湖北省通过大力推广新品种水稻，建设高标准农田等一系列措施，为秋粮稳产提供有力支撑。
      </p>

      <p>中稻占据了湖北全年粮食产量的一半以上。在湖北的主产区荆门市，370万亩中稻已经收割四成以上。</p>

      <div class="imgDiv">
        <img src="./imgs/11.jpg" alt="" />
      </div>

      <p>
        王化林说的新品种，是湖北省研发的杂交水稻“华夏香丝”，不仅产量高，还具有抗病、抗倒、抗高温的特性。在荆门漳河镇的一工程示范田内，像“华夏香丝”这样抗旱节水的品种还有20多个，这些水稻新品将在荆门全面推广，确保来年增产增收。
      </p>

      <p>
        此外，湖北还大力推进高标准农田建设。截至今年6月，已建成3980万亩高标准农田。目前，湖北全省仍有1800多万亩中稻正在有序收割中，预计10月中旬收割完毕。
      </p>
    </div>
  </body>
</html>
```

### 6.2 热词展示

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743475846337-58545e5f-2200-434f-8eb2-c9cb3767f750.png)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>热词案例</title>
    <style>
      div {
        background-color: #3064bb;
        width: 200px;
        text-align: center;
      }

      a {
        display: block;
        line-height: 80px;
        font-size: 18px;
        color: white;
        text-decoration: none;
      }

      /* 伪元素选择器 :hover 设置鼠标移入元素的样式 */
      a:hover {
        background-color: #608dd9;
      }
    </style>
  </head>

  <body>
    <div>
      <a href="">HTML</a>
      <a href="">CSS</a>
      <a href="" class="active">JavaScript</a>
      <a href="">Vue</a>
      <a href="">React</a>
    </div>
  </body>
</html>
```

> 1. `display: block` 可以将一个行级元素转化为块级元素。
> 2. `:hover`：伪元素选择器，可以设置鼠标移入到元素上的样式。

### 6.3 banner 效果

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743475846298-175a5ad5-0ca4-42c4-987d-06fc9e23df00.png)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>banner效果</title>
    <style>
      .banner {
        background-color: #f3f3f4;
        background-image: url(./imgs/bk.png);
        background-repeat: no-repeat;
        background-position: left bottom;
        height: 500px;
        text-align: right;
        color: #333333;
        padding-right: 20px;

        h2 {
          font-size: 36px;
          line-height: 100px;
        }

        p {
          font-size: 20px;
        }

        a {
          text-decoration: none;
          width: 125px;
          height: 40px;
          background-color: #f06b1f;
          font-size: 20px;
          line-height: 40px;
          color: #ffffff;
          text-align: center;
          display: inline-block;
        }
      }
    </style>
  </head>

  <body>
    <div class="banner">
      <h2>让创造产生价值</h2>
      <p>我们希望小游戏平台可以提供无限的可能性，让每一个创作者都可以将他们的才华和创意传递给用户。</p>
      <a href="">我要报名</a>
    </div>
  </body>
</html>
```
