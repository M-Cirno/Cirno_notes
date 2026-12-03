---
title: HTML列表、表格与表单标签
date: 2026-11-16
categories:
  - "课程资料"
  - "HTML-CSS-JS"
tags:
  - "JavaScript"
  - "CSS"
  - "前端"
---

## 一、列表标签

作用：布局内容排列整齐的区域。

列表分类：无序列表、有序列表、定义列表。

### 1.1 无序列表

作用：布局排列整齐的**不需要规定顺序**的区域。

标签：`<ul>` 嵌套 `<li>`，`<ul>` 是无序列表，`<li>` 是列表条目。

```html
<ul>
  <li>第一项</li>
  <li>第二项</li>
  <li>第三项</li>
  ……
</ul>
```

> **注意事项：**
>
> - `ul` 标签里面只能包裹 `li` 标签。
> - `li` 标签里面可以包裹任何内容。

### 1.2 有序列表

作用：布局排列整齐的**需要规定顺序**的区域。

标签：`<ol>` 嵌套 `<li>`，`<ol>` 是有序列表，`<li>` 是列表条目。

```html
<ol>
  <li>第一项</li>
  <li>第二项</li>
  <li>第三项</li>
  ……
</ol>
```

> **注意事项：**
>
> - `<ol>` 标签里面只能包裹 `<li>` 标签。
> - `<li>` 标签里面可以包裹任何内容。

## 二、表格标签

网页中的表格与 Excel 表格类似，用来展示数据。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888151198-3c556b41-0da2-473e-bed4-9df8dc12c46a.png)

标签：`<table>` 嵌套 `<tr>`，`<tr>` 嵌套 `<td>` / `<th>`。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888236789-9d6f942e-607c-4246-a4ec-dfb225471c31.png)

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888176943-cc570a35-c7fc-441a-9969-0e33a1d1c857.png)

> **提示：** 在网页中，**表格默认没有边框线**，使用 **border 属性**可以为表格添加边框线。

```html
<table border="1">
  <tr>
    <th>姓名</th>
    <th>语文</th>
    <th>数学</th>
    <th>总分</th>
  </tr>
  <tr>
    <td>张三</td>
    <td>99</td>
    <td>100</td>
    <td>199</td>
  </tr>
  <tr>
    <td>李四</td>
    <td>98</td>
    <td>100</td>
    <td>198</td>
  </tr>
  <tr>
    <td>总结</td>
    <td>全市第一</td>
    <td>全市第一</td>
    <td>全市第一</td>
  </tr>
</table>
```

### 合并单元格

作用：将多个单元格合并成一个单元格，以合并同类信息。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888349663-ad522876-8935-415c-a24a-ad92e5d506dc.png)

合并单元格的步骤：

1. 明确合并的目标。
2. 保留**最左最上**的单元格，添加属性（取值是**数字**，表示需要**合并的单元格数量**）。
   - **跨行合并**：保留最上单元格，添加属性 **rowspan**。
   - **跨列合并**：保留最左单元格，添加属性 **colspan**。
3. 删除其他单元格。

```html
<table border="1">
  <thead>
    <tr>
      <th>姓名</th>
      <th>语文</th>
      <th>数学</th>
      <th>总分</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>张三</td>
      <td>99</td>
      <td rowspan="2">100</td>
      <td>199</td>
    </tr>
    <tr>
      <td>李四</td>
      <td>98</td>
      <!-- <td>100</td> -->
      <td>198</td>
    </tr>
  </tbody>
  <tfoot>
    <tr>
      <td>总结</td>
      <td colspan="3">全市第一</td>
      <!-- <td>全市第一</td>
      <td>全市第一</td> -->
    </tr>
  </tfoot>
</table>
```

## 三、表单标签

Form 表单是 HTML 中用于收集用户输入的重要组成部分。它允许用户在网页上输入数据，并将其提交到服务器进行处理。

**Form 表单的作用：**

- **数据收集**：允许用户输入信息，如用户名、密码、联系方式等。
- **用户交互**：是网页与用户之间的重要交互工具。
- **数据提交**：将用户输入的数据发送到服务器进行处理。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743402863954-815379b7-dc36-40ae-83b4-58da23ab184f.png)

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743403015995-b16e4ece-878e-478d-bf26-8d857e4ebd7a.png)

**Form 表单的语法：**

- **开始和结束标签**：`<form>` 和 `</form>`。
- **常用属性**：
  - `action`：指定表单提交的目标 URL。
  - `method`：指定提交方法，常见为 GET 或 POST。
  - `enctype`：指定内容的编码类型，如 `multipart/form-data` 用于文件上传。

### 3.1 `input` 标签

`input` 标签 `type` 属性值不同，则功能不同。

`<input type="..." >`

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410391-286d467c-7c95-42cb-af72-a8f1ea51b9e7.png)

**`input` 标签占位文本：** 提示信息，文本框和密码框都可以使用。

```html
<input type="..." placeholder="提示信息" />
```

### 3.2 单选框

常用属性：

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410451-0dc6a1df-b6b2-418c-a440-ef1952fe90d4.png)

```html
<input type="radio" name="gender" checked />
男
<input type="radio" name="gender" />
女
```

> **提示：** `name` 属性值自定义。

### 3.3 上传文件

默认情况下，文件上传表单控件只能上传一个文件，添加 `multiple` 属性可以实现文件多选功能。

```html
<input type="file" multiple />
```

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888644108-1e708fee-dc48-4599-8932-6504dbe37f76.png)

### 3.4 多选框

多选框也叫复选框，默认选中：`checked`。

```html
<input type="checkbox" checked />
前端
<input type="checkbox" checked />
后端
<input type="checkbox" checked />
测试
```

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888906592-41d4011d-469a-4a53-9e6a-a49b80ecbf79.png)

### 3.5 下拉菜单

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410420-df3021f2-abc1-47ff-b38d-2babe631a055.png)

标签：`<select>` 嵌套 `<option>`，`<select>` 是下拉菜单整体，`<option>` 是下拉菜单的每一项。

```html
<select>
  <option>北京</option>
  <option>上海</option>
  <option>广州</option>
  <option>深圳</option>
  <option selected>武汉</option>
</select>
```

> **提示：** 默认显示第一项，`selected` 属性实现默认选中功能。

### 3.6 文本域

作用：多行输入文本的表单控件。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410816-47b30580-e84e-4843-85ef-fad45872e100.png)

```html
<textarea>默认提示文字</textarea>
```

> **注意点：**
>
> - 实际开发中，使用 CSS 设置文本域的尺寸。
> - 实际开发中，一般禁用右下角的拖拽功能。

### 3.7 label 标签

作用：网页中，某个标签的说明文本。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410611-8aeeb4b1-1b3e-40f7-be85-613dc1a40f6d.png)

经验：用 `label` 标签绑定文字和表单控件的关系，增大表单控件的点击范围。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410664-c4a058ec-16cd-4171-9b20-1248c86cd419.png)

**写法一：** `label` 标签只包裹内容，不包裹表单控件，设置 `label` 标签的 `for` 属性值和表单控件的 `id` 属性值相同。

```html
<input type="radio" id="man" />
<label for="man">男</label>
```

**写法二：** 使用 `label` 标签包裹文字和表单控件，不需要属性。

```html
<label>
  <input type="radio" />
  女
</label>
```

> **提示：** 支持 `label` 标签增大点击范围的表单控件：文本框、密码框、上传文件、单选框、多选框、下拉菜单、文本域等等。

### 3.8 按钮

```html
<button type="">按钮</button>
```

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742888410789-b6adf3c2-1490-4c6f-ae63-717d52ad3f48.png)

```html
<!-- form 表单区域 -->
<!-- action="" 发送数据的地址 -->
<form action="">
  用户名：
  <input type="text" />
  <br />
  <br />
  密码：
  <input type="password" />
  <br />
  <br />

  <!-- 如果省略 type 属性，功能是 提交 -->
  <button type="submit">提交</button>
  <button type="reset">重置</button>
  <button type="button">普通按钮</button>
</form>
```

> **提示：** 按钮需配合 `form` 标签（表单区域）才能实现对应的功能。

## 四、综合案例

### 4.1 明星列表页面

通过 HTML 的表格、超链接、音频标签，完成如下页面制作【必做】。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742889189846-1c2d4d01-a9a0-4859-86bc-73e0f6ed2d44.png)

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1742889189817-fd281a82-68fc-49b0-8efe-4387224dc579.png)

**效果说明：**

1. 点击歌手名字，会打开新的标签页，在新的标签页中展示歌手的个人简介。
2. 点击播放控件，开始播放对应的歌曲。

**数据说明：**

1. 表格数据如下：
   1. 1 唐人 覃沐曦 03:44
   2. 2 漂洋过海来看你 周深 03:03
   3. 3 小幸运 田馥甄 04:17
   4. 4 Excitant 成驰洋 03:30
2. 音乐素材如下所示：

[作业2-mp3.zip](https://www.yuque.com/attachments/yuque/0/2025/zip/22479650/1743404862553-30952d53-9853-48e7-93bc-883d86387bc9.zip)

3. 表格中歌手对应的个人简介地址如下：
   1. 覃沐曦：[https://baike.baidu.com/item/%E8%A6%83%E6%B2%90%E6%9B%A6/2582347?fr=aladdin](https://baike.baidu.com/item/%E8%A6%83%E6%B2%90%E6%9B%A6/2582347?fr=aladdin)
   2. 周深：[https://baike.baidu.com/item/%E5%91%A8%E6%B7%B1/15089196?fr=aladdin](https://baike.baidu.com/item/%E5%91%A8%E6%B7%B1/15089196?fr=aladdin)
   3. 田馥甄：[https://baike.baidu.com/item/%E7%94%B0%E9%A6%A5%E7%94%84?fromModule=lemma_search-box](https://baike.baidu.com/item/%E7%94%B0%E9%A6%A5%E7%94%84?fromModule=lemma_search-box)
   4. 成驰洋：[https://baike.baidu.com/item/%E6%88%90%E9%A9%B0%E6%B4%8B?fromModule=lemma_search-box](https://baike.baidu.com/item/%E6%88%90%E9%A9%B0%E6%B4%8B?fromModule=lemma_search-box)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>明星列表</title>
  </head>

  <body>
    <table align="center" border="1" cellspacing="0" width="700" height="300" cellpadding="10">
      <tr>
        <th>编号</th>
        <th>标题</th>
        <th>歌手</th>
        <th>时长</th>
        <th>播放</th>
      </tr>
      <tr>
        <td>1</td>
        <td>唐人</td>
        <td><a href="https://baike.baidu.com/item/%E8%A6%83%E6%B2%90%E6%9B%A6/2582347?fr=aladdin">覃沐曦</a></td>
        <td>03:44</td>
        <td><audio src="./map3/唐人.mp3" controls></audio></td>
      </tr>
      <tr>
        <td>2</td>
        <td>漂洋过海来看你</td>
        <td><a href="https://baike.baidu.com/item/%E5%91%A8%E6%B7%B1/15089196?fr=aladdin">周深</a></td>
        <td>03:03</td>
        <td><audio src="./map3/漂洋过海来看你.mp3" controls></audio></td>
      </tr>
      <tr>
        <td>3</td>
        <td>小幸运</td>
        <td>
          <a href="https://baike.baidu.com/item/%E7%94%B0%E9%A6%A5%E7%94%84?fromModule=lemma_search-box">田馥甄</a>
        </td>
        <td>04:17</td>
        <td><audio src="./map3/小幸运.mp3" controls></audio></td>
      </tr>
      <tr>
        <td>4</td>
        <td>Excitant</td>
        <td>
          <a href="https://baike.baidu.com/item/%E6%88%90%E9%A9%B0%E6%B4%8B?fromModule=lemma_search-box">成驰洋</a>
        </td>
        <td>03:30</td>
        <td><audio src="./map3/Excitant.mp3" controls></audio></td>
      </tr>
    </table>
  </body>
</html>
```

### 4.2 用户注册页面

完成如下用户注册页面的代码编写。

![](https://cdn.nlark.com/yuque/0/2025/png/22479650/1743406066016-76a16bac-7cb5-446e-b141-8640128a546b.png)

```html
<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>考试信息采集</title>
</head>

<body>

  <form action="http://www.itcast.cn" method="post">
    <table border="1" cellspacing="0" cellpadding="5" width="600px" align="center">
      <thead>
        <tr>
          <th colspan="2">
            <h3>基本信息</h3>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>
            <label for="name">姓名:</label>
            <input type="text" name="name" id="name">
          </td>
          <td>
            <label for="address">住址:</label>
            <input type="text" name="address" id="address">
          </td>
        </tr>
        <tr>
          <td>
            <label for="name">性别:</label>
            <input type="radio" name="sex" id="sex" value="男"> 男
            <input type="radio" name="sex" id="sex" value="女"> 女
          </td>
          <td>
            <label for="idCard">证件:</label>
            <input type="text" name="idCard" id="idCard">
          </td>
        </tr>
      </tbody>

      <thead>
        <tr>
          <th colspan="2">
            <h3>教育经历</h3>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>
            <label for="degree">最高学历:</label>
            <select name="degree" id="degree">
              <option value="">请选择</option>
              <option value="1">大专</option>
              <option value="2">本科</option>
              <option value="3">硕士</option>
              <option value="4">博士</option>
            </select>
          </td>
          <td>
            <label for="inTime">在校时间:</label>
            <input type="date" name="begin" id="inTime"></input>
            <input type="date" name="end" id="inTime"></input>
          </td>
        </tr>
        <tr>
          <td>
            <label for="scholl">学校名称:</label>
            <input type="text" name="scholl" id="scholl"></input>
          </td>
          <td>
            <label for="major">所学专业:</label>
            <input type="text" name="major" id="major"></input>
          </td>
        </tr>
      </tbody>

      <thead>
        <tr>
          <th colspan="2">
            <h3>工作经历</h3>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>
            <label for="work">工作单位:</label>
            <input type="text" name="work" id="work">
          </td>
          <td>
            <label for="workTime">工作时间:</label>
            <input type="date" name="begin" id="workTime"></input>
            <input type="date" name="end" id="workTime"></input>
          </td>
        </tr>
        <tr>
          <td colspan="2">
            <label for="intro">简要描述:</label>
            <textarea name="intro" id="intro" cols="80" rows="5"></textarea>
          </td>
        </tr>
      </tbody>

      <tfoot>
        <tr>
          <td colspan="2">
            <input type="submit" value="提交">
            <input type="reset" value="重置">
          </td>
        </tr>
      </tfoot>
    </table>
  </form>
</body>

</html>
```
