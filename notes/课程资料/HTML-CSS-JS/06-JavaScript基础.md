---
title: JavaScript基础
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

## 一、JavaScript 概述

### 1.1 什么是 JavaScript

- JavaScript（简称：JS）是一门跨平台、面向对象的脚本语言，是用来控制网页行为的，实现人机交互效果。
- JavaScript 和 Java 是完全不同的语言，不论是概念还是设计。但是基础语法类似。
- 组成：
  - **ECMAScript**：规定了 JS 基础语法核心知识，包括变量、数据类型、流程控制、函数、对象等。
  - **BOM**：浏览器对象模型，用于操作浏览器本身，如：页面弹窗、地址栏操作、关闭窗口等。
  - **DOM**：文档对象模型，用于操作 HTML 文档，如：改变标签内的内容、改变标签内字体样式等。

备注：ECMA 国际（前身为欧洲计算机制造商协会），制定了标准化的脚本程序设计语言 ECMAScript，这种语言得到广泛应用。而 JavaScript 是遵守 ECMAScript 的标准的。

**重点单词**

![图示](https://dwxw-interview.oss-cn-hangzhou.aliyuncs.com/assets/202503280951424.png)

### 1.2 JS 引入方式

与 CSS 一样，JS 代码也是书写在 HTML 中的，那么 HTML 中如何引入 JS 代码呢？主要通过下面的 2 种引入方式：

1. 内部脚本引入
2. 外部脚本引入

#### 1.2.1 内部脚本引入

内部脚本，将 JS 代码定义在 HTML 页面中。

- JavaScript 代码必须位于 `<script></script>` 标签之间。
- 在 HTML 文档中，可以在任意地方，放置任意数量的 `<script>`。
- 一般会把脚本置于 `<body>` 元素的底部，可改善显示速度。

例子：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-引入方式</title>
  </head>
  <body>
    <!-- 方式一: 内部脚本 -->
    <script>
      alert("Hello World");
    </script>
  </body>
</html>
```

#### 1.2.2 外部脚本引入

外部脚本，将 JS 代码定义在外部 JS 文件中，然后引入到 HTML 页面中。

- 外部 JS 文件中，只包含 JS 代码，不包含 `<script>` 标签。
- 引入外部 js 的 `<script>` 标签，必须是双标签。

例子：

```javascript
alert("Hello World");
```

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-引入方式</title>
  </head>
  <body>
    <!-- 方式一: 内部脚本 -->
    <!-- <script>
        alert("Hello World");
    </script> -->
    <script src="js/demo.js"></script>
  </body>
</html>
```

注意 1：`demo.js` 中只有 js 代码，没有 `<script>` 标签。

注意 2：通过 `<script></script>` 标签引入外部 JS 文件时，标签不能自闭合。

### 1.3 JS 代码注释

通过注释可以屏蔽代码被执行或者添加备注信息，JavaScript 支持两种形式注释语法：

#### 1.3.1 单行注释

使用 `//` 注释单行代码。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 注释</title>
  </head>
  <body>
    <script>
      // 这种是单行注释的语法
      // 一次只能注释一行
      // 可以重复注释
      document.write("嗨，欢迎来传智播学习前端技术！");
    </script>
  </body>
</html>
```

#### 1.3.2 多行注释

使用 `/* */` 注释多行代码。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 注释</title>
  </head>
  <body>
    <script>
      /* 这种的是多行注释的语法 */
      /*
        更常见的多行注释是这种写法
        在些可以任意换行
        多少行都可以
      */
      document.write("嗨，欢迎来传智播学习前端技术！");
    </script>
  </body>
</html>
```

**注：编辑器中单行注释的快捷键为 `ctrl + /`。**

### 1.4 输入和输出

输出和输入也可理解为人和计算机的交互，用户通过键盘、鼠标等向计算机输入信息，计算机处理后再展示结果给用户，这便是一次输入和输出的过程。

#### 1.4.1 输出语句

| 输出方式              | 描述             |
| --------------------- | ---------------- |
| `window.alert(...)`   | 警告框           |
| `document.write(...)` | 在 HTML 输出内容 |
| `console.log(...)`    | 写入浏览器控制台 |

```javascript
// 1. 输出语句
//  1.1 alert 页面弹出警示框
// alert('你好,js')
// 1.2 document.write 向页面文档输入内容 显示到页面body标签之内, 可以正常的解析标签
document.write("今日特价");
document.write("<h4>今日特价</h4>");
// 1.3 console.log 给我们程序员调试使用的   console 控制台
console.log("给咱们程序员使用的");
```

#### 1.4.2 输入语句

向 `prompt()` 输入任意内容会以弹窗形式出现在浏览器中，一般提示用户输入一些内容。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 输入输出</title>
  </head>
  <body>
    <script>
      // 1. 输入的任意数字，都会以弹窗形式展示
      document.write("要输出的内容");
      alert("要输出的内容");

      // 2. 以弹窗形式提示用户输入姓名，注意这里的文字使用英文的引号
      prompt("请输入您的姓名:");
    </script>
  </body>
</html>
```

## 二、JS 基础语法

### 2.1 变量语法

#### 2.1.1 变量是什么

> 理解变量是计算机存储数据的“容器”，可以存储单个可变化的数据。

变量是计算机中用来存储数据的“容器”，变量不是数据本身，它们仅仅是一个用于存储数值的容器。可以理解为是一个个用来装东西的纸箱子。

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743126783218-78f4687d-64d1-461d-9ec8-b70636de6260.png)

#### 2.1.2 变量声明

声明（定义）变量有两部分构成：`声明关键字、变量名（标识）`。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 声明和赋值</title>
  </head>
  <body>
    <script>
      // let 变量名
      // 声明(定义)变量有两部分构成：声明关键字、变量名（标识）
      // let 即关键字，所谓关键字是系统提供的专门用来声明（定义）变量的词语
      // age 即变量的名称，也叫标识符
      let age;
    </script>
  </body>
</html>
```

关键字是 JavaScript 中内置的一些英文词汇（单词或缩写），它们代表某些特定的含义，如 `let` 的含义是声明变量的，看到 `let` 后就可想到这行代码的意思是在声明变量，如 `let age;`。

> `let` 和 `var` 都是 JavaScript 中的声明变量的关键字，推荐使用 `let` 声明变量！！！

#### 2.1.3 变量赋值

声明（定义）变量相当于创造了一个空的“容器”，通过赋值向这个容器中添加数据。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 声明和赋值</title>
  </head>
  <body>
    <script>
      // 声明(定义)变量有两部分构成：声明关键字、变量名（标识）
      // let 即关键字，所谓关键字是系统提供的专门用来声明（定义）变量的词语
      // age 即变量的名称，也叫标识符
      let age;
      // 赋值，将 18 这个数据存入了 age 这个“容器”中
      age = 18;
      // 这样 age 的值就成了 18
      document.write(age);

      // 也可以声明和赋值同时进行
      let str = "hello world!";
      alert(str);
    </script>
  </body>
</html>
```

#### 2.1.4 变量更新

变量赋值后，还可以通过简单地给它一个不同的值来更新它。

```javascript
// 1.更新变量
let age = 18;
age = 19;
// 注意: 不要多次声明同一个变量
// let age = 19
console.log(age);
```

#### 2.1.5 声明多个变量

**语法**：多个变量中间用逗号隔开。

**说明**：看上去代码长度更短，但并不推荐这样。为了更好的可读性，一般情况下我们一行只声明一个变量。

```javascript
// 2. 一次声明多个变量的简写方式 (了解 能认出来就可以了)
// let uname = 'pink老师', sex = '男'
let uname = "pink老师";
let sex = "男";
console.log(uname, sex);
```

#### 2.1.6 变量的本质

内存：计算机中存储数据的地方，相当于一个空间。

变量本质：是程序在内存中申请的一块用来存放数据的小空间。

![图示](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743126783256-6b50fbd7-c848-415e-86c5-8263477945c9.png)

#### 2.1.7 变量名命名规则

关于变量的名称（标识符）需要遵守：

**规则：**

1. 只能是字母、数字、下划线、`$`，且不能数字开头。
2. 字母区分大小写，如 `Age` 和 `age` 是不同的变量。
3. JavaScript 内部已占用单词（关键字或保留字）不允许使用。
4. 尽量保证变量具有一定的语义，见字知义。

**规范：**

1. 起名要有意义。
2. 遵守小驼峰命名法：第一个单词首字母小写，后面每个单词首字母大写。例：`userName`。

```javascript
// 1. 规则(法律)
// 1.1 变量名不能是关键字
// let let = 10
// 1.2 变量名的组成: 英文字母 数字 _  $ ，不能以数字开头
// let 1num = 10 错误
// let num! = 10 错误
// 1.3 js严格区分大小写
// let age = 18
// console.log(Age)

// 2. 规范(道德)
// 2.1 起名要有意义
// let age = 18
// let nl = 19
// 2.2 我们命名建议采取小驼峰命名法
let myName = "pink老师";
let myFirstName = "p";
```

### 2.2 常量语法

**常量是什么**：也是一个容器，用于保存数据的。

**和变量的区别**：常量里面保存的值是不允许改变的。

**使用场景**：当某个值永远不会改变的时候，我们可以使用常量来保存，目的为了程序的安全。

```javascript
// 常量： 也是一个容器用来保存的数据
const pi = 3.14;
console.log(pi);
// 注意事项：
// 1. 常量里面的值是不允许修改的
pi = 3.141592653;
console.log(pi);
// 2. 常量必须要初始化(声明常量的时候必须要赋值)
// const url
```

> 注意：常量不允许重新赋值，声明的时候必须赋值（初始化）。

### 2.3 数据类型

> 计算机世界中的万事万物都是数据。

生活中会把物品进行归类，不同的物品不能混淆在一起。

计算机程序可以处理大量的数据，方便程序员的使用数据。

#### 2.3.1 数字类型

即我们数学中学习到的数字，可以是**整数、小数、正数、负数**。

通过 `typeof` 关键字检测数据类型。

```javascript
// 1. 数字型： 用于计算的， js数字类型包含： 整数、小数
// let num1 = 18
// let num1 = -18
let num1 = 18.88;
// let num1 = -18.88
console.log(typeof num1); // number   typeof 关键字检测数据类型
```

#### 2.3.2 字符串类型

被引号包裹的一段文字信息。

JS 中的字符串：

- 通过单引号（`' '`）、双引号（`" "`）或反引号（`` ` ` ``）包裹的数据都属于字符串。
- 单引号和双引号没有本质上的区别，推荐使用单引号。

> **注意事项：**
>
> 1. 单引号/双引号可以互相嵌套，但是不以自己嵌套自己（口诀：外双内单，或者外单内双）。
> 2. 一定注意变量名不要加引号，否则认为是字符串。

```javascript
// 2. 字符串类型: 被引号包裹的一段文字信息   单引号 双引号  反引号
let goods = "笔记本电脑";
let address = "黑马程序员";
console.log(typeof goods); // string
console.log(typeof address); // string
let color = `粉红色`;
let tel = "13612342234";
// 2.1 变量是不能加引号的,变量加了引号就不是盒子了，是一个字符串
console.log("goods");
// 2.2 字符串嵌套的问题. 不能嵌套自己, 外单内双  或者 外双内单
console.log('今日特价"跳楼大甩卖"速速抢购');
console.log("今日特价'跳楼大甩卖'速速抢购");
```

**模板字符串**：拼接字符串和变量。

```javascript
// 1. 字符串拼接
let age = 91;
// console.log('pink老师今年' + age + '岁')
console.log("pink老师今年" + age + "岁");

// 2. 模板字符串
console.log(`pink老师今年${age}岁`);
// 3. 模板字符串里面的字符串可以换行
```

> 注意：反引号中间的字符串可以换行的。

#### 2.3.3 布尔类型

表示肯定或否定时在计算机中对应的是布尔类型数据，它有两个固定的值 `true` 和 `false`，表示肯定的数据用 `true`，表示否定的数据用 `false`。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 数据类型</title>
  </head>
  <body>
    <script>
      //  pink老师帅不帅？回答 是 或 否
      let isCool = true; // 是的，摔死了！
      isCool = false; // 不，套马杆的汉子！

      document.write(typeof isCool); // 结果为 boolean
    </script>
  </body>
</html>
```

#### 2.3.4 undefined

未定义是比较特殊的类型，只有一个值 `undefined`，只声明变量，不赋值的情况下，变量的默认值为 `undefined`，一般很少【直接】为某个变量赋值为 `undefined`。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>JavaScript 基础 - 数据类型</title>
  </head>
  <body>
    <script>
      // 只声明了变量，并末赋值
      let tmp;
      document.write(typeof tmp); // 结果为 undefined
    </script>
  </body>
</html>
```

> **注：JavaScript 中变量的值决定了变量的数据类型。**

### 2.4 类型转换

类型转换：把一种数据类型转换成另外一种数据类型。

**为什么需要类型转换呢？**

例如：使用表单、prompt 获取过来的数据默认是字符串类型的，此时就不能直接简单的进行加法运算，此时需要转换数据类型。

数据类型转换可以分为：显示转换和隐式转换。

#### 2.4.1 显示转换

自己手动写代码告诉系统该转成什么类型（数据类型明确、程序员主导）。

##### 转换为数字型

1. `Number(数据)`
   - 转换成功返回一个数字类型。
   - 转换失败则返回 `NaN`（例如数据里面包含非数字）。
2. `parseInt(数据)`
   - 只保留整数。
   - 如果数字开头的字符串，只保留整数数字，比如 `12px` 返回 `12`。
3. `parseFloat(数据)`
   - 可以保留小数。
   - 如果数字开头的字符串，可以保留小数，比如 `12.5px` 返回 `12.5`。

```javascript
// 第一个数字
let num1 = prompt("请输入第一个月工资:");
// 第二个数字
let num2 = prompt("请输入第二个月工资:");
//  输出结果
alert(Number(num1) + Number(num2));

// 通过显示转换的方式把其他类型转换为数字型
// 1. Number() 最常用的一种方式 推荐
// 1.1 把字符串转换为数字型
console.log(typeof Number("1")); // 1   number
console.log(Number("abcd")); // NaN 如果无法完成转换则返回NaN

// 1.2 把布尔值转换为数字型 true false
console.log(Number(true)); // 1
console.log(Number(false)); // 0

// 1.3 把 null undefined 转换为数字型
console.log(Number(null)); // 0
console.log(Number(undefined)); // NaN

// 2. parseInt() 和 parseFloat() 固定使用场景的   100px 只要100 不要px
// 使用场景：把以数字开头的字符串，只保留数字这种情况下就可以使用
console.log(parseInt("100px")); // 100
console.log(parseInt("100.5px")); // 100  parseInt() 只保留整数
console.log(parseFloat("100.5px")); // 100.5 parseFloat() 可以返回小数
```

##### 转换为字符串和布尔型

```javascript
// 1. 转换为字符串类型
// 1.1 String(数据) 开发中提倡使用这种方式
console.log(typeof String(1)); // '1'     string
console.log(String(true)); // 'true'     string

// 2. 转换为布尔型 Boolean  (重点) 因为接下来我们要学习分支语句需要用到
// 2.1 有6种情况为false： false 0 '' null undefined NaN (无，没有)
// 2.2 其余的都为true
console.log(Boolean(false)); // false
console.log(Boolean(0)); // false
console.log(Boolean(1)); // true
console.log(Boolean("")); // false
console.log(Boolean(null)); // false
console.log(Boolean(undefined)); // false
console.log(Boolean(NaN)); // false
```

#### 2.4.2 隐式转换

某些运算符被执行时，系统内部自动将数据类型进行转换，这种转换称为隐式转换。

```javascript
// // 第一个数字
// let num1 = +prompt('请输入第一个月工资:')
// // 第二个数字
// let num2 = +prompt('请输入第二个月工资:')
// //  输出结果
// alert(num1 + num2)

// 1. 隐式转换为数字型的运算符
// 1.1 算术运算符 - *  /   比较运算符  >   ==
console.log(8 - "3"); // 5
console.log("1999" * "2"); //  3998
console.log(3 > "1"); // true
console.log(3 == "3"); // true

// 1.2 + 正号使用的时候，也会把字符串转换为 数字型
console.log("123"); // '123'
console.log(+"123"); // 123
console.log(typeof +"123"); // number

// 2. 隐式转换为字符串型的运算符   + 拼接字符串 两侧只要有一个是字符串，结果就是字符串
console.log("pink" + 18);
console.log("" + 18); // '18'

// 3. 隐式转换为布尔型的运算符  ！逻辑非
console.log(!true); // false
console.log(!0); // true
console.log(!""); // true
console.log(!null); // true
console.log(!undefined); // true
console.log(!NaN); // true
console.log(!false); // true
console.log(!"pink"); // false
```

### 2.5 运算符

#### 2.5.1 算术运算符

数字是用来计算的，比如：乘法 `*`、除法 `/`、加法 `+`、减法 `-` 等等，所以经常和算术运算符一起。

算术运算符：也叫数学运算符，主要包括**加、减、乘、除、取余（求模）**等。

| 运算符 | 作用                                                 |
| ------ | ---------------------------------------------------- |
| `+`    | 求和                                                 |
| `-`    | 求差                                                 |
| `*`    | 求积                                                 |
| `/`    | 求商                                                 |
| `%`    | 取模（取余数），开发中经常用于作为某个数字是否被整除 |

> 注意：在计算失败时，显示的结果是 `NaN`（not a number）。

```javascript
// 算术运算符
console.log(1 + (2 * 3) / 2); //  4
let num = 10;
console.log(num + 10); // 20
console.log(num + num); // 20

// 1. 取模(取余数)  使用场景：  用来判断某个数是否能够被整除
console.log(4 % 2); //  0
console.log(6 % 3); //  0
console.log(5 % 3); //  2
console.log(3 % 5); //  3

// 2. 注意事项 : 如果我们计算失败，则返回的结果是 NaN (not a number)
console.log("pink老师" - 2);
console.log("pink老师" * 2);
console.log("pink老师" + 2); // pink老师2
```

#### 2.5.2 赋值运算符

赋值运算符：对变量进行赋值的运算符。

`=`：将等号右边的值赋予给左边，要求左边必须是一个容器。

| 运算符 | 作用     |
| ------ | -------- |
| `+=`   | 加法赋值 |
| `-=`   | 减法赋值 |
| `*=`   | 乘法赋值 |
| `/=`   | 除法赋值 |
| `%=`   | 取余赋值 |

```javascript
// 赋值运算符
let num = 1;
// 1. 需求 我们想要num变量里面的值 + 1， 加完之后再把计算结果存到num里面
// num = num + 1
// console.log(num)

// 2. += 赋值运算符
num += 1; // 当前情况下是等价于  num = num + 1
console.log(num);
```

#### 2.5.3 自增/自减运算符

| 符号 | 作用 | 说明                          |
| ---- | ---- | ----------------------------- |
| `++` | 自增 | 变量自身的值加 1，例如：`x++` |
| `--` | 自减 | 变量自身的值减 1，例如：`x--` |

1. `++` 在前和 `++` 在后在单独使用时二者并没有差别，而且一般开发中我们都是独立使用。
2. `++` 在后（后缀式）我们会使用更多。

> **注意：**
>
> 1. 只有变量能够使用自增和自减运算符。
> 2. `++`、`--` 可以在变量前面也可以在变量后面，比如：`x++` 或者 `++x`。

```javascript
// 1. 自增运算符： 可以让变量里面的值加1
// let x = 3
// // x++   // x = x + 1 或者  x += 1
// ++x
// console.log(x)

// 2. ++在前和++在后的区别。 如果单独使用，没有区别，如果参与了运算就有区别
// 2.1 ++在前  前缀式 ： 先对变量值+1， 然后拿着变量值做运算
// let x = 3
// let y = ++x
// console.log(y) // 4
// console.log(x) // 4

// 2.2 ++在后 后缀式 ： 先拿着变量值运算，再对变量值+1
let x = 3;
let y = x++;
console.log(y); // 3
console.log(x); // 4
```

#### 2.5.4 比较运算符

使用场景：比较两个数据大小、是否相等，根据比较结果返回一个布尔值（`true` / `false`）。

| 运算符 | 作用                                       |
| ------ | ------------------------------------------ |
| `>`    | 左边是否大于右边                           |
| `<`    | 左边是否小于右边                           |
| `>=`   | 左边是否大于或等于右边                     |
| `<=`   | 左边是否小于或等于右边                     |
| `===`  | 左右两边是否 `类型` 和 `值` 都相等（重点） |
| `==`   | 左右两边 `值` 是否相等                     |
| `!=`   | 左右值不相等                               |
| `!==`  | 左右两边是否不全等                         |

```javascript
// 比较运算符： 根据比较结果返回 布尔值 true / false
console.log(3 > 5); // false
console.log(3 < 5); // true
console.log(3 >= 5); //  false
console.log(3 >= 3); // true
console.log(3 <= 5); // true

// console.log(3 = 3)  // 错误
// 1. 判断是否相等我们使用 ===  要求 值 和 数据类型都相等返回的结果才是true,提倡使用三等  全等
console.log(3 === 3); // true
console.log(3 === "3"); //  false

console.log(3 !== 3); // false
console.log(3 !== "3"); // true

// 2. == 判断是否相等，使用较少, 判断值是否相等，并不判断数据类型是否相等
console.log(3 == 3); // true
console.log(3 == "3"); //  true
console.log(3 != 3); // false
```

#### 2.5.5 逻辑运算符

使用场景：可以把多个布尔值放到一起运算，最终返回一个布尔值。

| 符号   | 名称   | 日常读法 | 特点                         | 口诀           |
| ------ | ------ | -------- | ---------------------------- | -------------- |
| `&&`   | 逻辑与 | 并且     | 符号两边有一个假的结果为假   | 一假则假       |
| `\|\|` | 逻辑或 | 或者     | 符号两边有一个真的结果为真   | 一真则真       |
| `!`    | 逻辑非 | 取反     | true 变 false，false 变 true | 真变假，假变真 |

```javascript
// 逻辑运算符:  逻辑与 &&  逻辑或 ||  逻辑非 !
// 1.逻辑与 &&  一假则假
console.log(false && false); // false
console.log(false && true); // false
console.log(true && false); // false
console.log(true && true); // true
console.log(3 > 5 && 2 < 4); // false
// 判断某个数字是否在 8096到36999 之间： 数字大于等于 8096 并且小于等于36999
let num = 1000;
console.log(num >= 8096 && num <= 36999); // false

console.log("------");
// 2. 逻辑或 ||   一真则真
console.log(true || false); // true
console.log(false || true); // true
console.log(true || true); // true
console.log(false || false); // false
console.log("------");

// 3. 逻辑非 取反
console.log(!false); // true
console.log(!true); // false
```
