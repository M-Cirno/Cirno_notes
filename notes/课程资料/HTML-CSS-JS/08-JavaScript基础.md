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

## 一、JS 内置对象

### 1.1 数组

知道什么是数组及其应用的场景，掌握数组声明及访问的语法。

#### 1.1.1 数组是什么？

**数组**：(Array) 是一种数据类型，属于引用数据类型。

**作用**：在单个变量名下存储多个数据。

例如我要保存咱们班同学的姓名，使用数组非常方便。

#### 1.1.2 数组的使用

##### 定义数组

```javascript
<script>
  // 1. 语法，使用 [] 来定义一个空数组 // 定义一个空数组，然后赋值给变量 classes // let classes = [] // 2. 定义非空数组
  let classes = ['小明', '小刚', '小红', '小丽', '小米']
</script>
```

通过 `[]` 定义数组，数据中可以存放真正的数据，如小明、小刚、小红等这些都是数组中的数据，我们这些数据称为数组单元，数组单元之间使用英文逗号分隔。

##### 访问数组

使用数组存放数据并不是最终目的，关键是能够随时地访问到数组中的数据（单元）。其实 JavaScript 为数组中的每一个数据单元都编了号，通过数据单元在数组中的编号便可以轻松访问到数组中的数据单元了。

我们将数据单元在数组中的编号称为索引值，也有人称其为下标。

索引值实际是按着数据单元在数组中的位置依次排列的，注意是从 `0` 开始的，如下图所示：

![数组索引](https://cdn.nlark.com/yuque/0/2025/jpeg/22479650/1743128930540-19d89f6b-8e88-472f-8578-e2317a9a0026.jpeg)

观察上图可以数据单元【小明】对应的索引值为【0】，数据单元【小红】对应的索引值为【2】。

```javascript
<script>
  // 数组： 可以单个变量下存储多个数据 // 1. 声明数组 let names = ['小明', '小刚', '小红', '小丽', '小米'] // let names
  = ['小明', '小刚', true, '小丽', 1] console.log(names) // 1.1 数组是按照顺序来存储的，每个数据都有自己的编号 // 1.2
  编号是从0开始的， 0 1 2 3... 也称为 索引 或者 下标 // 1.3 数组里面可以存放任意的数据类型 // 2. 数组取值 数组名[下标]
  console.log(names[0]) // '小明' console.log(names[1]) // '小刚' console.log(names[2]) // '小红' console.log(names[3])
  // '小丽' console.log(names[4]) // '小米'
</script>
```

数组作为数据的集合，它的单元值可以是任意数据类型。

```javascript
<script>
  // 6. 数组单值类型可以是任意数据类型 // a) 数组单元值的类型为字符类型 let list = ['HTML', 'CSS', 'JavaScript'] // b)
  数组单元值的类型为数值类型 let scores = [78, 84, 70, 62, 75] // c) 混合多种类型 let mixin = [true, 1, false, 'hello']
</script>
```

##### 遍历数组

**遍历数组**：把数组中每个数据都访问到。

**数组长度**：数组 `.length`。

```javascript
<script>
  let arr = ['迪丽热巴', '古力娜扎', '佟丽丫丫', '玛尔扎哈', '哈尼克孜']
  // console.log(arr[0])
  // console.log(arr[1])
  // console.log(arr[2])
  // console.log(arr[3])
  // 遍历数组： 把数组里面的数据每个都会访问到
  // for (let i = 0; i < 4; i++) {
  //   // console.log(i)  数组名[索引号]
  //   console.log(arr[i])
  // }

  // 1. 数组的长度 数组.length
  // console.log(arr.length)  // 4
  for (let i = 0; i < arr.length; i++) {
    console.log(arr[i])
  }
  // 2. 数组里面的数据也称为 数组元素
</script>
```

#### 1.1.3 操作数组

数组本质是数据集合，操作数据无非就是 **增 删 改 查** 语法。

![操作数组](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743128930629-80e817d1-1f84-4fe0-9dea-d1f2a34ea8c2.png)

##### 查询

语法：`数组[索引]`

返回值：如果查询不到则返回 `undefined`。

```javascript
<script>
  // 1. 查询数组元素 let arr = ['迪丽热巴', '古丽扎娜'] console.log(arr[0]) // '迪丽热巴' console.log(arr[1]) //
  '古丽扎娜' console.log(arr[2]) // undefined
</script>
```

##### 修改

语法：`数组[索引] = 新值`

返回值：如果下标不存在，则是新增一个数组元素，并修改了数组长度（尽量避免）。

```javascript
<script>
  // 1. 查询数组元素 let arr = ['迪丽热巴', '古丽扎娜'] console.log(arr[0]) // '迪丽热巴' console.log(arr[1]) //
  '古丽扎娜' console.log(arr[2]) // undefined // 2. 修改数组元素 数组[索引] = 新值 arr[1] = '佟丽丫丫' //
  console.log(arr) arr[3] = '古丽扎娜' // 如果索引号不存在，则是增加数组元素 （不提倡） console.log(arr)
  console.log(arr.length) // 4 修改了数组长度
</script>
```

##### 新增

![新增数组元素](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743128930586-ae2496f8-ea24-43a0-8f9a-d55d25a49e47.png)

```javascript
// 数组新增元素
// 1. 可以向数组的末尾新增1个或者多个数组元素 数组.push(元素1...元素n)
let arr = ["迪丽热巴"];
// console.log(arr.push('佟丽丫丫'))  // 返回的是新数组的长度 2
// arr.push('佟丽丫丫', '古丽扎娜')
// console.log(arr)  // 修改原数组

// 2. 可以向数组的开头增加1个或者多个数组元素 数组.unshift(元素1,...元素n)
// console.log(arr.unshift('佟丽丫丫'))  // 返回的是新数组的长度 2
arr.unshift("佟丽丫丫", "古丽扎娜");
console.log(arr); // 修改原数组
```

##### 删除

![删除数组元素](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743128930737-32190a1f-a8e9-4826-a70f-6d00265c1a57.png)

```javascript
<script>
  // 删除元素 // 1. 删除数组中的最后一个元素 数组.pop() 修改原数组 let arr = ['red', 'green'] // arr.pop() //
  console.log(arr.pop()) // 返回的是被删除的元素 // console.log(arr) // 2. 删除数组中的第一个元素 数组.shift()
  修改原数组的 arr.shift() // console.log(arr.shift()) // 返回的是被删除的元素 console.log(arr)
</script>
```

### 1.2 BOM 对象

BOM 的全称是 Browser Object Model，翻译过来是浏览器对象模型。

也就是 JavaScript 将浏览器的各个组成部分封装成了对象。我们要操作浏览器的部分功能，可以通过操作 BOM 对象的相关属性或者函数来完成。

例如：我们想要将浏览器的地址改为 `http://www.baidu.com`，我们就可以通过 BOM 中提供的 `location` 对象的 `href` 属性来完成，代码如下：`location.href='http://www.baidu.com'`。

BOM 中提供了如下 5 个对象：

| **对象名称** | **描述**       |
| :----------- | :------------- |
| Window       | 浏览器窗口对象 |
| Navigator    | 浏览器对象     |
| Screen       | 屏幕对象       |
| History      | 历史记录对象   |
| Location     | 地址栏对象     |

上述 5 个对象与浏览器各组成对应的关系如下图所示：

![BOM对象](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572330-fd444b15-6471-4f80-8089-606aabce748e.png)

对于上述 5 个对象，我们重点学习的是 Window 对象、Location 对象这 2 个。

#### 1.2.1 Window 对象

`window` 对象指的是浏览器窗口对象，是 JavaScript 的全部对象，所以对于 `window` 对象，我们可以直接使用，并且对于 `window` 对象的方法和属性，我们可以省略 `window.`。例如：我们之前学习的 `alert()` 函数其实是属于 `window` 对象的，其完整的代码如下：

```javascript
window.alert("hello");
```

其可以省略 `window.`，所以可以简写成：

```javascript
alert("hello");
```

所以对于 `window` 对象的属性和方法，我们都是采用简写的方式。`window` 提供了很多属性和方法，下表列出了常用属性和方法。

`window` 对象提供了获取其他 BOM 对象的属性：

| **属性**  | **描述**                |
| :-------- | :---------------------- |
| history   | 用于获取 history 对象   |
| location  | 用于获取 location 对象  |
| Navigator | 用于获取 Navigator 对象 |
| Screen    | 用于获取 Screen 对象    |

也就是说我们要使用 `location` 对象，只需要通过代码 `window.location` 或者简写 `location` 即可使用。

`window` 也提供了一些常用的方法，如下表格所示：

| **函数**      | **描述**                                           |
| :------------ | :------------------------------------------------- |
| alert()       | 显示带有一段消息和一个确认按钮的警告框。           |
| confirm()     | 显示带有一段消息以及确认按钮和取消按钮的对话框。   |
| setInterval() | 按照指定的周期（以毫秒计）来调用函数或计算表达式。 |
| setTimeout()  | 在指定的毫秒数后调用函数或计算表达式。             |

接下来，我们通过 VS Code 中创建名为 `10. JS-对象-BOM.html` 文件来编写代码来演示上述函数：

- `alert()` 函数：弹出警告框，函数的内容就是警告框的内容。

```html
<script>
  //window对象是全局对象，window对象的属性和方法在调用时可以省略window.
  window.alert("Hello BOM");
  alert("Hello BOM Window");
</script>
```

- `confirm()` 函数：弹出确认框，并且提供用户 2 个按钮，分别是确认和取消。

添加如下代码：

- `confirm("您确认删除该记录吗?");`

浏览器打开效果如图所示：

![confirm](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572285-08596f52-7e0b-4fa3-8bf0-d0010c12b95d.png)

但是我们怎么知道用户点击了确认还是取消呢？所以这个函数有一个返回值，当用户点击确认时，返回 `true`，点击取消时，返回 `false`。我们根据返回值来决定是否执行后续操作。修改代码如下：再次运行，可以查看返回值 `true` 或者 `false`。

```javascript
var flag = confirm("您确认删除该记录吗?");
alert(flag);
```

- `setInterval(fn,毫秒值)`：定时器，用于周期性地执行某个功能，并且是**循环执行**。该函数需要传递 2 个参数：

`fn`：函数，需要周期性执行的功能代码。

`毫秒值`：间隔时间。

注释掉之前的代码，添加代码如下：

```javascript
//定时器 - setInterval -- 周期性的执行某一个函数
var i = 0;
setInterval(function () {
  i++;
  console.log("定时器执行了" + i + "次");
}, 2000);
```

刷新页面，浏览器每隔一段时间都会在控制台输出，结果如下：

![setInterval](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572355-dc275426-e0ba-4965-ad01-407a05430e93.png)

- `setTimeout(fn,毫秒值)`：定时器，只会在一段时间后**执行一次功能**。参数和上述 `setInterval` 一致。

注释掉之前的代码，添加代码如下：

```javascript
//定时器 - setTimeout -- 延迟指定时间执行一次
setTimeout(function () {
  alert("JS");
}, 3000);
```

浏览器打开，3s 后弹框，关闭弹框，发现再也不会弹框了。

#### 1.2.2 Location 对象

`location` 是指代浏览器的地址栏对象，对于这个对象，我们常用的是 `href` 属性，用于获取或者设置浏览器的地址信息，添加如下代码：

```javascript
//获取浏览器地址栏信息
alert(location.href);
//设置浏览器地址栏信息
location.href = "https://www.itcast.cn";
```

浏览器效果如下：首先弹框展示浏览器地址栏信息，

![location](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572421-cfb388db-0c88-46e6-843f-471d82a93cf1.png)

然后点击确定后，因为我们设置了地址栏信息，所以浏览器跳转到传智首页。

完整代码如下：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-对象-BOM</title>
  </head>
  <body></body>
  <script>
    //获取
    // window.alert("Hello BOM");
    // alert("Hello BOM Window");

    //方法
    //confirm - 对话框 -- 确认: true , 取消: false
    // var flag = confirm("您确认删除该记录吗?");
    // alert(flag);

    //定时器 - setInterval -- 周期性的执行某一个函数
    // var i = 0;
    // setInterval(function(){
    //     i++;
    //     console.log("定时器执行了"+i+"次");
    // },2000);

    //定时器 - setTimeout -- 延迟指定时间执行一次
    // setTimeout(function(){
    //     alert("JS");
    // },3000);

    //location
    alert(location.href);

    location.href = "https://www.itcast.cn";
  </script>
</html>
```

### 1.3 DOM 对象

DOM：Document Object Model 文档对象模型。也就是 JavaScript 将 HTML 文档的各个组成部分封装为对象。

封装的对象分为：

- Document：整个文档对象
- Element：元素对象
- Attribute：属性对象
- Text：文本对象
- Comment：注释对象

如下图，左边是 HTML 文档内容，右边是 DOM 树：

![DOM树](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572500-cecea954-570c-4b3f-a397-10f5ee401903.png)

那么我们学习 DOM 技术有什么用呢？主要作用如下：

- 改变 HTML 元素的内容
- 改变 HTML 元素的样式（CSS）
- 对 HTML DOM 事件作出反应
- 添加和删除 HTML 元素

从而达到动态改变页面效果目的，具体我们可以查看代码中提供的 `11. JS-对象-DOM-演示.html` 来体会 DOM 的效果。

#### 1.3.1 获取 DOM 对象

我们可以通过如下两种方式来获取 DOM 元素。

1. 根据 CSS 选择器来获取 DOM 元素，获取到匹配到的第一个元素：`document.querySelector('CSS选择器');`
2. 根据 CSS 选择器来获取 DOM 元素，获取匹配到的所有元素：`document.querySelectorAll('CSS选择器');`

> 注意：获取到的所有元素，会封装到一个 NodeList 节点集合中，是一个伪数组（有长度、有索引的数组，但是没有 push、pop 等数组方法）。

PS：在早期的 JS 中，我们也可以通过如下方法获取 DOM 元素（了解）。

| **函数**                          | **描述**                                     |
| :-------------------------------- | :------------------------------------------- |
| document.getElementById()         | 根据 id 属性值获取，返回单个 Element 对象    |
| document.getElementsByTagName()   | 根据标签名称获取，返回 Element 对象数组      |
| document.getElementsByName()      | 根据 name 属性值获取，返回 Element 对象数组  |
| document.getElementsByClassName() | 根据 class 属性值获取，返回 Element 对象数组 |

接下来我们通过 VS Code 中创建名为 `12. JS-对象-DOM-获取元素.html` 的文件来演示上述 API，首先准备如下页面代码：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-对象-DOM</title>
  </head>

  <body>
    <span id="sid">DOM元素1</span>
    <span class="txt">DOM元素2</span>
    <span class="txt">DOM元素3</span>

    <script>
      //根据CSS选择器获取DOM元素, 获取到匹配的第一个元素
      let s1 = document.querySelector("#sid");
      console.log(s1);

      //根据CSS选择器获取DOM元素, 获取到匹配的所有元素
      let s2 = document.querySelectorAll(".txt");
      s2.forEach(s => console.log(s));
    </script>
  </body>
</html>
```

#### 1.3.2 操作属性

那么获取到标签了，我们如何操作标签的属性呢？通过查询文档资料，如下图所示：

![操作属性](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572739-c9e36bb1-8960-4554-86d7-7e8f13663585.png)

得出我们可以通过 div 标签对象的 `innerHTML` 属性来修改标签的内容。此时我们想把页面中的**传智教育替换成传智教育 666**，所以要获取 2 个 div 中的第一个，所以可以通过下标 0 获取数组中的第一个 div，注释之前的代码，编写如下代码：

```javascript
//根据CSS选择器获取DOM元素, 获取到匹配的第一个元素
let s1 = document.querySelector("#sid");
console.log(s1);
s1.innerHTML = "传智教育 666";
```

浏览器刷新页面，展示效果如下图所示：

![操作属性效果](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743129572751-159f6ffc-cf8a-49e1-8837-9f0ec04b35ff.png)

发现页面内容变成了传智教育 666。

完整代码如下：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-对象-DOM</title>
  </head>

  <body>
    <span id="sid">DOM元素1</span>
    <span class="txt">DOM元素2</span>
    <span class="txt">DOM元素3</span>

    <script>
      //根据CSS选择器获取DOM元素, 获取到匹配的第一个元素
      let s1 = document.querySelector("#sid");
      console.log(s1);
      s1.innerHTML = "传智教育 666";

      //根据CSS选择器获取DOM元素, 获取到匹配的所有元素
      let s2 = document.querySelectorAll(".txt");
      s2.forEach(s => console.log(s));
    </script>
  </body>
</html>
```

### 1.4 案例

接下来我们需要通过案例来加强对于上述 DOM 知识的掌握。

#### 1.4.1 需求

需求：订单支付完成后，5 秒之后跳转到系统首页（[www.jd.com](https://www.jd.com)）。

效果如下所示：

![倒计时跳转](https://cdn.nlark.com/yuque/0/2025/gif/22479650/1743129572747-a3404e8d-cb43-4097-92b0-af6541c257b2.gif)

#### 1.4.2 分析

- 要实现倒计时效果，那其实倒计时，就是每 1 秒钟，执行一次，把数字往下减 1，直到数据减为 0。
- 所以，这里我们需要用到一个定时器：`setInterval(...)`。
- 跳转网页，其实控制的地址栏的地址，那这里我们就需要通过 `location` 来设置地址栏的信息。

#### 1.4.3 实现

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Document</title>
    <style>
      .center {
        text-align: center;
        margin-top: 50px;
      }
    </style>
  </head>

  <body>
    <div class="center">
      您好, 支付完成,
      <span id="time">5</span>
      秒之后将自动跳转至
      <a href="https://www.jd.com">官网</a>
      首页 ~
    </div>

    <script>
      //1. 获取时间对应的DOM元素
      let time = document.querySelector("#time");

      //2. 开启定时器, 每秒将时间往下减一 , 如果时间>0 , 更新DOM元素的内容 ; 如果时间 < 0 , 则跳转页面 ;
      count = time.innerHTML;
      let timer = setInterval(() => {
        count--;
        if (count > 0) {
          time.innerHTML = count;
        } else {
          clearInterval(timer);
          location.href = "https://www.jd.com";
        }
      }, 1000);
    </script>
  </body>
</html>
```

## 二、JS 事件处理

### 2.1 事件介绍

如下图所示的百度注册页面，当我们用户输入完内容，百度可以自动地提示我们用户名已经存在还是可以使用。那么百度是怎么知道我们用户名输入完了呢？这就需要用到 JavaScript 中的事件了。

![百度注册](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743130603234-7af1a2ee-45e8-4ca6-8865-fdafa1529f12.png)

什么是事件呢？HTML 事件是发生在 HTML 元素上的“事情”，例如：

- 按钮被点击
- 鼠标移到元素上
- 输入框失去焦点
- 按下键盘按键
- ........

而我们可以给这些事件绑定函数，当事件触发时，可以自动地完成对应的功能。这就是事件监听。

例如：对于我们所说的百度注册页面，我们给用户名输入框的失去焦点事件绑定函数，当我们用户输入完内容，在标签外点击了鼠标，对于用户名输入框来说，失去焦点，然后执行绑定的函数，函数进行用户名内容的校验等操作。

事件是 JavaScript 非常重要的一部分，接下来我们进行事件的学习。那么我们对于 JavaScript 事件需要学习哪些内容呢？我们得知道有哪些常用事件，然后我们得学会如何给事件绑定函数。

所以主要围绕 2 点来学习：

- 事件监听
- 常用事件

### 2.2 事件监听

JS 事件监听的语法：`事件源.addEventListener('事件类型', 要执行的函数);`

在上述的语法中包含三个要素：

- 事件源：哪个 DOM 元素触发了事件，要获取 DOM 元素。
- 事件类型：用什么方式触发，比如：鼠标单击 `click`，鼠标经过 `mouseover`。
- 要执行的函数：要做什么事。

演示：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-事件-事件绑定</title>
  </head>

  <body>
    <input type="button" id="btn1" value="点我一下试试1" />
    <input type="button" id="btn2" value="点我一下试试2" />

    <script>
      /* 需求1，要给第一个按钮添加监听事件 */
      let btn1 = document.querySelector("#btn1");
      btn1.addEventListener("click", () => {
        alert("试试就试试，谁怕谁");
        //获取的属性对象，value=""·1
        let val = btn1.attributes[2];
        val.value = "点点你"; //为属性值赋值
        alert(val.value); //根据属性名称获取对应的属性值
      });
    </script>
  </body>
</html>
```

JavaScript 对于事件的绑定还提供了另外 2 种方式（早期版本）：

1. 通过 HTML 标签中的事件属性进行绑定

例如一个按钮，我们对于按钮可以绑定单击事件，可以借助标签的 `onclick` 属性，属性值指向一个函数。

```html
<input type="button" id="btn1" value="点我一下试试1" onclick="on()" />
<script>
  function on() {
    alert("试试就试试");
  }
</script>
```

2. 通过 DOM 中 Element 元素的事件属性进行绑定

依据我们学习过的 DOM 的知识点，我们知道 HTML 中的标签被加载成 element 对象，所以我们也可以通过 element 对象的属性来操作标签的属性。

例如一个按钮，我们对于按钮可以绑定单击事件，可以通过 DOM 元素的属性，为其做事件绑定。

```html
<body>
  <input type="button" id="btn1" value="点我一下试试1" />

  <script>
    document.querySelector("#btn1").onclick = function () {
      alert("按钮2被点击了...");
    };
  </script>
</body>
```

整体代码如下：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-事件-事件绑定</title>
  </head>

  <body>
    <input type="button" id="btn1" value="事件绑定1" />
    <input type="button" id="btn2" value="事件绑定2" />

    <script>
      document.querySelector("#btn1").addEventListener("click", () => {
        alert("按钮1被点击了...");
      });

      document.querySelector("#btn2").onclick = function () {
        alert("按钮2被点击了...");
      };
    </script>
  </body>
</html>
```

> `addEventListener` 与 `on事件` 区别：
>
> - `on` 方式会被覆盖，`addEventListener` 方式可以绑定多次，拥有更多特性，推荐使用 `addEventListener`。

### 2.3 常见事件

上面案例中使用到了 `onclick` 事件属性，那都有哪些事件类型供我们使用呢？下面就给大家列举一些比较常用的事件属性：

![常见事件](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743130603115-75482307-c33a-404a-b819-608a5c5e9870.png)

示例演示：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>JS-事件-常见事件</title>
  </head>

  <body>
    <form action="" style="text-align: center;">
      <input type="text" name="username" id="username" />
      <input type="text" name="age" id="age" />
      <input id="b1" type="submit" value="提交" />
      <input id="b2" type="button" value="单击事件" />
    </form>

    <br />
    <br />
    <br />

    <table width="800px" border="1" cellspacing="0" align="center">
      <tr>
        <th>学号</th>
        <th>姓名</th>
        <th>分数</th>
        <th>评语</th>
      </tr>
      <tr align="center">
        <td>001</td>
        <td>张三</td>
        <td>90</td>
        <td>很优秀</td>
      </tr>
      <tr align="center" id="last">
        <td>002</td>
        <td>李四</td>
        <td>92</td>
        <td>优秀</td>
      </tr>
    </table>

    <script>
      //click: 鼠标点击事件
      document.querySelector("#b2").addEventListener("click", () => {
        console.log("我被点击了...");
      });

      //mouseenter: 鼠标移入
      document.querySelector("#last").addEventListener("mouseenter", () => {
        console.log("鼠标移入了...");
      });

      //mouseleave: 鼠标移出
      document.querySelector("#last").addEventListener("mouseleave", () => {
        console.log("鼠标移出了...");
      });

      //keydown: 某个键盘的键被按下
      document.querySelector("#username").addEventListener("keydown", () => {
        console.log("键盘被按下了...");
      });

      //keydown: 某个键盘的键被抬起
      document.querySelector("#username").addEventListener("keyup", () => {
        console.log("键盘被抬起了...");
      });

      //blur: 失去焦点事件
      document.querySelector("#age").addEventListener("blur", () => {
        console.log("失去焦点...");
      });

      //focus: 元素获得焦点
      document.querySelector("#age").addEventListener("focus", () => {
        console.log("获得焦点...");
      });

      //input: 用户输入时触发
      document.querySelector("#age").addEventListener("input", () => {
        console.log("用户输入时触发...");
      });

      //submit: 提交表单事件
      document.querySelector("form").addEventListener("submit", () => {
        alert("表单被提交了...");
      });
    </script>
  </body>
</html>
```

## 三、综合案例

### 3.1 同意协议

![同意协议](https://cdn.nlark.com/yuque/0/2025/gif/22479650/1743131024468-a6f7e46a-65e8-478d-b758-5f68e0e94a4f.gif)

需求：

1. 用户勾选了同意复选框，下面的完成注册按钮可以启用。
2. 用户不勾选同意复选框，下面的完成注册按钮禁用。

页面模板和素材如下：

[01-同意协议作业.zip](https://www.yuque.com/attachments/yuque/0/2025/zip/22479650/1743131113611-be2a1a33-9147-4983-8e51-f347d1477b13.zip)

### 3.2 百度换肤效果

![百度换肤](https://cdn.nlark.com/yuque/0/2025/gif/22479650/1743131024427-907685fe-b7e8-474d-a45a-871cb8115525.gif)

**需求：**

1. 用户点击小图片，页面背景会先显示对应的大图片。

页面模板和素材如下：

[02-百度换肤案例.zip](https://www.yuque.com/attachments/yuque/0/2025/zip/22479650/1743131153742-9daed62b-92ac-4d29-a722-dc9e7359e350.zip)

### 3.3 京东 tab 栏

![京东tab栏](https://cdn.nlark.com/yuque/0/2025/gif/22479650/1743131024417-f4580a99-198f-4338-b5e5-7ea3c5059c15.gif)

页面模板和素材如下：

[03-京东选项卡.zip](https://www.yuque.com/attachments/yuque/0/2025/zip/22479650/1743131214705-34fc0f42-b6fd-45aa-9dfb-848ee300f94e.zip)
