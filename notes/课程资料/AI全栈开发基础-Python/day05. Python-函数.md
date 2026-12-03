---
title: "day05 Python-函数"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI全栈开发基础-Python"
tags:
  - "Python"
  - "函数式编程"
  - "面向对象"
outline: [2, 4]
---

# day05 Python-函数

## 1. 本节要点

- 变量作用域：区分全局变量与局部变量，理解查找优先级，掌握 global 关键字修改全局变量
- 参数详解：位置参数与关键字参数、默认参数、不定长参数（\*args、\*\*kwargs）、参数类型（含函数作为参数）
- 匿名函数（lambda）的语法、特点与适用场景
- 递归思想与阶乘案例，引出类型注解的必要性
- 类型注解（Type Hints）：变量类型注解、类型推断、函数类型注解
- 模块与软件包：模块的导入方式、自定义模块（**all**、**name**）、软件包 package 的组织与导入

## 2. 函数进阶

### 2.1 变量作用域

#### 2.1.1 介绍

- 变量的作用域指的是变量的作用范围，即这个变量在哪里可以使用、在哪里不可以使用。
- 根据作用范围的不同，常见的变量作用域分为两类：全局变量和局部变量。

代码：

```python
# 全局变量 : 在函数外部 或 函数的内部都是可以访问的 ;
tax_rate = 0.05

# 定义函数
def cal_tax(total_price):
    tax_rate = 0.08
    if total_price > 10000:
        tax = total_price * tax_rate
    elif total_price >= 5000:
        tax = total_price * tax_rate * 0.8
    else:
        tax = 0
    return tax

my_tax = cal_tax(10000)
print(f"税前价格: 10000, 税: {my_tax}")
print(tax_rate)
```

![image.png](图片/day05/image%209.png)

- **全局变量**：在函数、推导式之外定义的变量，称之为全局变量，在整个文件中（包括函数内）都可以使用（通常定义在文件的顶部）。
- **局部变量**：在函数、推导式内部定义的变量，称之为局部变量，只能在该函数内部使用，外部无法访问（执行完毕后，会自动销毁其内部局部变量）。
- **优先级**：在使用变量时，优先在当前作用域范围内查找，如果未查询到，再到上一层作用域查询。

执行 Python 代码时，对应的优先级顺序为：优先在当前作用域范围内查找，如果未查找到，再到上一层作用域查询。

也就意味着，当调用 `cal_tax(1000)` 这个函数时，用到 `tax_rate` 这个变量，优先使用的是函数内部定义的局部变量 `tax_rate = 0.08`，而并非全局变量；如果在函数内部并未定义这个局部变量，此时才会使用全局变量 `tax_rate`。

#### 2.1.2 global 关键字

如果需要在函数内部使用全局变量并修改全局变量的值（对全局变量重新赋值），可以使用 Python 提供的关键字 `global`。

`global` 关键字用于明确告诉 Python 解释器，在函数中要使用全局变量，使得可以在函数内部修改全局变量的值。

- 代码形式如下：

```python
# 全局变量 : 在函数外部 或 函数的内部都是可以访问的 ;
tax_rate = 0.05

# 定义函数
def cal_tax(total_price):
    global tax_rate  # 告诉Python解释器, 函数中使用的是全局变量 tax_rate
    tax_rate = 0.08  # 修改全局变量的值
    if total_price > 10000:
        tax = total_price * tax_rate
    elif total_price >= 5000:
        tax = total_price * tax_rate * 0.8
    else:
        tax = 0
    return tax

my_tax = cal_tax(10000)
print(f"税前价格: 10000, 税: {my_tax}")
print(tax_rate)
```

**注意：**

- 基于 global 声明全局变量时，要先声明，再使用。
- 尽量避免在函数中使用全局变量，因为会使代码难以维护和调试。
- 考虑使用函数参数和返回值来传递数据，而不是依赖全局变量。
- global 主要用在程序的状态、配置和计数器等场景中。

### 2.2 参数详解

#### 2.2.1 传参方式

![image.png](图片/day05/image%208.png)

传参方式指的是在调用函数时传递实参的方式，主要分为两类：位置参数和关键字参数。

**1. 位置参数：**调用函数时根据函数定义时的位置来传递参数。

```python
# 定义函数
def reg_stu(name, age, gender, city):
    print(f"注册成功,姓名:{name}, 年龄:{age}, 性别:{gender}, 城市:{city}")
    return {"name": name, "age": age, "gender": gender, "city": city}

# 调用函数
stu = reg_stu("张三", 18, "男", "北京")
print(stu)
```

**要求：**调用函数时参数顺序与定义函数时参数顺序完全一致。

**2. 关键字参数：**调用函数时以函数定义时形参名称作为关键字，以 "键=值" 的形式来传递参数（不要求顺序）。

```python
# 定义函数
def reg_stu(name, age, gender, city):
    print(f"注册成功,姓名:{name}, 年龄:{age}, 性别:{gender}, 城市:{city}")
    return {"name": name, "age": age, "gender": gender, "city": city}

# 调用函数
stu = reg_stu(name="张三", age=18, gender="男", city="北京")
print(stu)

stu2 = reg_stu(gender="男", name="王武", city="上海", age=22)
print(stu2)

stu2 = reg_stu("赵四", 28, gender="男", city="上海")
print(stu2)
```

**要求：**如果位置参数与关键字参数混用，关键字参数必须在位置参数之后（关键字参数之间，没有顺序要求）。

位置参数与关键字参数都可以完成参数传递，二者对比见下表：

|                                                                                                        | **位置参数**                          | **关键字参数**                                           |
| ------------------------------------------------------------------------------------------------------ | ------------------------------------- | -------------------------------------------------------- |
| **形式**                                                                                               | `s = calc(87, 68, 92, 85)`            | `s = calc(math=87, chinese=68, english=92, computer=85)` |
| **优点**                                                                                               | 简洁                                  | 可读性强、易维护和扩展                                   |
| **缺点**                                                                                               | 可读性差、易出错、维护难              | 代码繁琐                                                 |
| **场景**                                                                                               | 参数少（一般不超过 3 个），且顺序自然 | 参数较多，或容易混淆的场景                               |
| **黄金法则：半年后回头看你今天写的代码，能否一眼看出每个参数的含义，如果不能，就应该使用关键字参数。** |                                       |                                                          |

#### 2.2.2 默认参数

**默认参数**也称为**缺省参数**，用于在定义函数时为参数提供默认值，调用函数时可以不传递有默认值的参数。

```python
# 定义函数
def reg_stu(name, age, gender, city='北京'):
    print(f"注册成功,姓名:{name}, 年龄:{age}, 性别:{gender}, 城市:{city}")
    return {"name": name, "age": age, "gender": gender, "city": city}

# 调用函数
stu = reg_stu("张三", 18, "男")
print(stu)
stu = reg_stu("赵四", 22, "男", "深圳")
print(stu)
```

**注意：**

- 函数调用时，如果为默认参数传递了值，则会使用传递进来的值；如果没有传递该参数，则直接使用默认值。
- 默认参数必须放在没有默认值的参数列表的后面，一个函数在定义时是可以设置多个默认参数的。

例如如下代码中设置了多个默认参数：

```python
# 定义函数
def reg_stu(name, age, gender="男", city="北京"):
    print(f"注册成功, 姓名: {name}, 年龄: {age}, 性别: {gender}, 城市: {city}")
    return {"name": name, "age": age, "gender": gender, "city": city}

# 调用函数
stu = reg_stu("王林", 20)
print(stu)

stu = reg_stu("李慕婉", 18, "女")
print(stu)

stu = reg_stu("韩立", 22, city="上海")
print(stu)
```

#### 2.2.3 不定长参数

##### 介绍

讲解完函数的传参方式、默认参数之后，再思考一个需求：定义一个函数，根据传入的数据，计算这批数据中的最小值、最大值、平均值。

```python
# 定义函数
def calc_data(参数列表):
    ......
```

问题是，在定义 `calc_data` 函数时，参数列表中要定义多少个参数？

```python
min_v, max_v, avg_v = calc_data(389, 39, 29, 105)
min_v, max_v, avg_v = calc_data(15, 18, 3, 27, 89, 35)
min_v, max_v, avg_v = calc_data(100, 45, 78, 15, 183, 96, 27, 89, 35)
```

调用函数时，传入的数据可能是 4 个、5 个、9 个……n 多个，函数的参数列表就没法固定定义了。因为参数个数不固定，此时可以通过**不定长参数**来实现这个需求。

**不定长参数**也叫**可变参数**，用于函数定义及调用时参数个数不确定（0 个或多个）的场景。根据传参方式的不同，又分为两类：位置参数与关键字参数。

##### 不定长位置参数（\*args）

不定长位置参数指的是通过位置参数形式传递进来的、长度不确定的参数。具体参数列表的书写形式如下：

```python
# 定义函数
def calc_data(*args):
    min_data = min(args)
    max_data = max(args)
    avg_data = sum(args) / len(args)
    return min_data, max_data, round(avg_data, 1)

# 调用函数
data = calc_data(10, 20, 30, 40, 50, 60, 70, 80, 90, 100)
print(data)

data = calc_data(100, 200, 300, 400, 500)
print(data)
```

不定长位置参数的写法为 `*args`，传递的所有匹配的位置参数都会被 `args` 变量收集，这些参数会合并封装为一个元组 tuple，`args` 是元组类型（注意并不会封装关键字参数）。

注意：`args` 只是约定俗成的变量名，并不是关键字，这里可以使用任何合法的变量名（如 `*data`）。

##### 不定长关键字参数（\*\*kwargs）

不定长关键字参数指的是通过关键字参数形式传递进来的、长度不确定的参数。具体参数列表的书写形式如下：

```python
# 需求: 根据传入的这批数据, 计算这批数据的最小值, 最大值, 平均值
def calc_data(*args, **kwargs):
    """
    根据传入的这批数据, 计算这批数据的最小值, 最大值, 平均值
    :param args: 不定长位置参数, 需要计算的这批数据
    :param kwargs: 不定长关键字参数
         round: 保留的小数位个数
         print: 是否打印输出
    :return: 最小值, 最大值, 平均值
    """
    min_data = min(args)
    max_data = max(args)
    avg_data = sum(args) / len(args)

    if kwargs.get("round") is not None:
        avg_data = round(avg_data, kwargs.get("round"))

    if kwargs.get("print"):
        print(f"计算出来的最小值: {min_data}, 最大值: {max_data}, 平均值:{avg_data}")

    return min_data, max_data, avg_data

# 调用函数
print(calc_data(2, 7, 9, 10, 45, round=3, print=True))

print(calc_data(2, 7, 9, 10, 45, 73, 37, 93, 92, 111, 222, round=4, print=False))
```

不定长关键字参数的写法是 `**kwargs`，传递的参数是以 "键=值" 形式传递的关键字参数，这些 "键=值" 参数都会被 `kwargs` 接收，并合并封装为一个字典类型。

注意：`kwargs` 只是约定俗成的变量名，并不是关键字，这里可以使用任何合法的变量名（如 `**options`）。

**总结：**

1. **什么是不定长参数？**
   - 参数个数不确定时，就可以使用不定长参数解决这类问题。
2. **不定长参数的分类？**
   - `*args`：不定长位置参数，函数调用时通过位置参数传递多个参数，封装到一个元组（tuple）中。
   - `**kwargs`：不定长关键字参数，函数调用时通过关键字参数传递多个参数，封装到一个字典（dict）中。
3. **`*args` 与 `**kwargs` 的应用场景？\*\*
   - `*args` 适用于处理数量不确定的数据。
   - `**kwargs` 适用于处理数量不确定的选项（函数的配置参数，用来定制函数的行为）。

#### 2.2.4 参数类型

在定义函数时，函数的参数类型可以是普通参数，也可以是特殊参数。普通参数比较常见的就是：float、int、bool、str、list、set、tuple、dict 等。之前定义的函数，参数基本都是普通类型的参数，比如：

```python
def circle_area(r): # 参数是 int、float 类型
    area = 3.14 * r ** 2
    return area

area = circle_area(10)
print(area)
```

```python
def calc_score(score_list): # 参数 是 list 列表类型
    max_s = max(score_list)
    min_s = min(score_list)
    avg_s = round(sum(score_list) / len(score_list), 1)
    return max_s, min_s, avg_s

s_list = [589, 609, 605, 643, 677, 455, 477, 489, 503]
max_score, min_score, avg_score = calc_score(s_list)
```

特殊参数比如：函数。也就是说，可以把一个函数作为参数，在调用另一个函数时将其传递进去。比如：

```python
# 加
def add(x, y):
    return x + y
# 减
def subtract(x, y):
    return x - y
# 乘
def multiply(x, y):
    return x * y
# 除
def divide(x, y):
    return x / y
# 计算
def calc(x, y, oper):
    return oper(x, y)

print(calc(10, 20, multiply))
```

### 2.3 匿名函数

- 匿名函数指的是没有名称的函数，需要通过 lambda 表达式来声明函数，可以简化简单函数的编写（单行表达式）。

- 语法对比：

```python
# 定义命名函数
def 函数名(参数列表):
    函数体...
```

```python
# 定义匿名函数
lambda 参数列表 : 函数体
```

- 代码样例：

```python
def out_line():
    print('-------------------------')

def add(x, y):
    return x + y

out_line()
print(add(10, 20))
```

```python
out_line = lambda : print('-------------------------')
add = lambda x, y: x + y

out_line()
print(add(100, 200))
```

**注意：**函数逻辑比较简单（单行表达式）且只在一个地方使用时，可以考虑使用匿名函数，简化书写（通常作为高阶函数的参数使用）。

**注意：**匿名函数中**必须是一个表达式**，会自动将表达式的运行结果作为返回值。如果执行的是 `print()` 这类无返回值的操作，lambda 会返回 None。

- **案例：完成如下列表的排序操作，按照每一个元素的字符个数，从小到大排序：**

```python
# 需求: 完成如下列表的排序操作, 按照每一个元素的字符个数, 从小到大排序 ;
data_list = ["C++", "C", "Python", "Jack", "PHP", "Java", "Go", "JavaScript", "Rust"]
print(data_list)

data_list.sort(key=lambda item : len(item)) # 匿名函数典型的应用场景 .
print(data_list)
```

案例中，调用的 list 列表的 `sort` 方法会进行排序操作，会根据 `key` 传入进来的函数进行排序，具体根据什么排序，是依据函数的返回值进行从小到大排序的。

1. 命名函数与匿名函数的选择？
   - 建议使用匿名函数的情况：函数逻辑简单，只在一个地方调用（常作为高阶函数的参数）。
   - 建议使用命名函数的情况：函数逻辑复杂，需要多步操作，需要在多个地方重复使用或需要加文档说明的场景。

**记住：代码的可读性和可维护性比简洁性更重要。**

### 2.4 案例

- **案例 1：定义一个函数，根据传入的数字，计算该数字阶乘的结果。**

- **分析：**

| 9 的阶乘                         | 9 _ 8 _ 7 _ 6 _ 5 _ 4 _ 3 _ 2 _ 1 | 9 \* 8! |
| -------------------------------- | --------------------------------- | ------- |
| 8 的阶乘                         | 8 _ 7 _ 6 _ 5 _ 4 _ 3 _ 2 \* 1    | 8 \* 7! |
| 7 的阶乘                         | 7 _ 6 _ 5 _ 4 _ 3 _ 2 _ 1         | 7 \* 6! |
| 6 的阶乘                         | 6 _ 5 _ 4 _ 3 _ 2 \* 1            | 6 \* 5! |
| 5 的阶乘                         | 5 _ 4 _ 3 _ 2 _ 1                 | 5 \* 4! |
| 4 的阶乘                         | 4 _ 3 _ 2 \* 1                    | 4 \* 3! |
| 3 的阶乘                         | 3 _ 2 _ 1                         | 3 \* 2! |
| 2 的阶乘                         | 2 \* 1                            | 2 \* 1! |
| 1 的阶乘                         | 1                                 | 1       |
| n 的阶乘公式：f(n) = n \* f(n-1) |                                   |         |

- **代码实现：**

```python
# 案例1: 计算n的阶乘
# 递归调用(先层层递进, 再逐层回归): 指的是在函数中自己调用自己的情况 ----> 一定得有终结点
"""
jc(10) = 10 * jc(9)
jc(9) = 9 * jc(8)
jc(8) = 8 * jc(7)
jc(7) = 7 * jc(6) = 7 * 720 = 5040
jc(6) = 6 * jc(5) = 6 * 120 = 720
jc(5) = 5 * jc(4) = 5 * 24 = 120
jc(4) = 4 * jc(3) = 4 * 6 = 24
jc(3) = 3 * jc(2) = 3 * 2 = 6
jc(2) = 2 * jc(1) = 2 * 1 = 2
jc(1) = 1
"""

def jc(n):
    if n == 1:
        return 1
    else:
        return n * jc(n - 1)

result = jc(10)
print(result)
```

**递归调用：指的是在函数中自己调用自己的情况，先层层递进，再逐层回归 —— 一定得有终结点（避免死循环）。**

上述案例中，定义了一个函数 `jc`，用来根据传入的整数数字计算该数字对应的阶乘。但在编写代码调用 `jc` 函数时，即使传入的是一个字符串 `str`，或者一个布尔类型 `bool`，开发工具也不会有任何提示，最终运行时肯定会报错。

因为 Python 是动态类型的语言，并不是强类型语言，如何在开发阶段就知道这块代码调用可能有问题？此时可以通过 Python 提供的类型提示/类型注解 `Type Hints` 机制来解决。

## 3. 类型注解（Type Hints）

### 3.1 介绍

- 类型注解是 Python 中的一种语法特性，用于明确标识变量、函数参数和返回值的数据类型，从而使代码更清晰、更安全、更易维护。

之前编写的代码，所定义的变量都是没有指定任何类型的。比如如下这样：

```python
# 定义变量
a = 695
score = 98.5
hobby = "Python"
flag = True
pic = None

names = ["A", "C", "E"]
phones = {"13309091111", "15209109121"}
options = {"count": 0, "total": 0}
goods = ("手机", 5999, 1)
```

这样定义的变量其实可以存任何数据类型，PyCharm 这类 IDE 也不会在开发阶段有任何提示和警告。

如果想限定变量中存储的数据类型，可以为变量指定其数据类型，格式为：`变量名: 数据类型`，代码演示如下：

```python
# 定义变量
a: int = 695
score: float = 98.5
hobby: str = "Python"
flag: bool = True
pic: None = None

names: list[str] = ["A", "C", "E"]
phones: set[str] = {"13309091111", "15209109121"}
options: dict[str, int] = {"count": 0, "total": 0}
goods: tuple[str, int, int] = ("手机", 5999, 1)
```

**注意：Python 是动态类型语言，添加的类型注解只是提示，并不是强制约束！！！**

### 3.2 类型推断

- 类型推断是指 Python 解释器自动推断出变量、表达式或函数返回值的数据类型的能力，而无需开发者显式声明。

![image.png](图片/day05/image%2012.png)

**注意：**在对变量进行直接赋值，或者涉及到变量的运算、容器的推导等场景时，解释器会自动推导出变量的类型，此时无需再指定变量的类型。

**总结：**

1. 类型注解的写法？
   - 变量: 数据类型（如 `a: int`）。
2. 常见类型的写法
   - `int`、`float`、`bool`、`str`、`None`、`list`、`set`、`tuple`、`dict`
   - `str | int`
3. 为什么要使用类型注解，有什么好处？
   - 代码结构更清晰、代码逻辑更安全、易维护。
   - 更准确的代码自动提示。
   - 提前发现代码潜在问题。
4. 注意事项
   - Python 是动态类型语言，添加的类型注解只是提示，并不是强制约束！！！
   - 如果对变量直接赋值、变量运算等场景，Python 会自动进行类型推断，此时无需指定变量的类型。

### 3.3 函数类型注解

变量的类型注解指定方式讲解完毕后，再来学习如何为函数指定类型注解。函数会涉及到参数及返回值，具体语法为：

![image.png](图片/day05/image.png)

- **样例：**

为函数的参数、返回值指定类型。

```python
# 函数类型注解
def circle_area_len(r: float) -> tuple[float, float]:
    return round(3.14 * r * r, 1), round(2 * 3.14 * r, 1)

al = circle_area_len(8.5)
print(al)
```

多个参数的类型指定方式也是一样，在每一个参数的名称后面加上 `参数名: 类型`。

```python
def calc_order_cost(*args: tuple[str, float, int], coupon: int = 0, score: int = 0, express: float = 0.0) -> float:
    """
    根据传入的一批商品信息（商品名、价格、数量）、优惠（优惠券、积分抵扣）、运费信息计算订单的总金额
    :param args: 商品信息（商品名、价格、数量） ----> 如: ("鼠标", 188, 2) ("键盘", 388, 1)
    :param coupon: 优惠券
    :param score: 积分
    :param express: 运费
    :return: 订单的总金额
    """
    # 订单的总金额 = 商品总金额 - 优惠券 - 积分抵扣 + 运费
    # 1. 计算商品总金额
    total_price = [goods[1] * goods[2] for goods in args]
    total_cost = sum(total_price)

    # 2. 扣减优惠券
    if total_cost >= 5000 and coupon <= total_cost:
        total_cost -= coupon

    # 3. 扣减积分抵扣
    if total_cost >= 5000 and score // 100 <= total_cost:
        total_cost -= score // 100

    # 4. 添加运费
    total_cost += express
    return total_cost

# 测试
total = calc_order_cost(("鼠标", 88.5, 2), ("键盘", 388, 1), ("手机", 6999, 1))
print(total)
```

**提示：对于需要团队协作开发和长期维护的项目，推荐使用类型注解。**

## 4. 模块

学完函数之后，就可以将常用的一些功能代码封装成一个一个的函数，别人要使用，直接调用现成的封装好的函数即可。如果在 **`circle_fun.py`** 文件中定义了两个函数。

![image.png](图片/day05/image%205.png)

在另外一个 python 文件 `main.py` 中，要想调用 `circle_area` 或 `circle_len` 函数，能直接调用吗？无法直接调用，因为 `main.py` 文件中并没有定义这两个函数。

![image.png](图片/day05/image%202.png)

这就涉及到 Python 的模块操作。

### 4.1 介绍

- Python 模块（module）：一个 **.py** 文件就是一个模块，模块是 Python 程序的基本组织单位。在模块中可以定义变量、函数、类，以及可执行的代码。

上面定义函数的 python 文件 `circle_fun.py` 就是一个模块。

![image.png](图片/day05/image%206.png)

除了自己定义的模块，Python 中还有很多内置模块，比如：`数学计算模块 math`、`随机数模块 random`、`操作系统模块 os`、`系统参数模块 sys`、`日期时间模块 datetime`、`正则模块 re`、`csv 文件操作模块 csv` 等等。

在项目开发中，如果需要用到这些模块，可以直接将其导入进来使用。比如：

![image.png](图片/day05/image%201.png)

这样可以大大提高代码的复用性，并降低开发门槛，因为别人封装好的一些函数，导入进来就可以直接使用。

### 4.2 导入模块

如果要使用 Python 官方提供的或者第三方提供的模块，需要先导入才可以使用。导入模块的具体语法如下：

| **导入形式**                      | **代码样例**                       | **调用方式**  |
| --------------------------------- | ---------------------------------- | ------------- | ----------------------- |
| import 模块名                     | import random, os                  | 模块名.功能名 | random.randint(10, 100) |
| import 模块名 as 别名             | import random as rd                | 别名.功能名   | rd.randint(10, 100)     |
| from 模块名 import 功能名         | from random import randint, choice | 功能名        | randint(10, 100)        |
| from 模块名 import 功能名 as 别名 | from random import randint as rint | 别名          | rint(10, 100)           |
| from 模块名 import \*             | from random import \*              | 功能名        | randint(10, 100)        |

代码演示：

```python
# 1. 导入模块 import ... [ as ... ] ---> 调用方式: 模块名.功能名 / 别名.功能名
# import random
# import random as rd

# 2. 导入模块中的功能 from ... import .... ----> 调用方式: 功能名 / 别名
# from random import randint
# from random import randint as rint
from random import *

# for i in range(100):
#     print(rd.randint(1, 100))

for i in range(100):
    print(randint(1, 100))
```

### 4.3 自定义模块

开发复杂的项目时，为了让项目结构更清晰、更便于管理与维护以及代码复用，通常会将一个项目拆分为若干个模块。每个模块负责不同的职责，比如像如下这样：

- **`config.py`** 主要定义一些项目的配置信息
- **`session.py`** 主要定义项目会话操作
- 在核心业务代码 **`ai_partner.py`** 中要想使用，就需要将其导入进来

![image.png](图片/day05/image%2011.png)

**提示：**每一个 python 文件都可以作为一个模块，模块的名字就是文件的名字（建议使用 python 标识符定义，规范命名）。

- **代码演示 1：**

1. 在 `my_fun.py` 文件中定义常量、函数

```python
# 常量(不会发生变化的数据 ; 常量的名称为全部大写)
PI = 3.1415926
NAME = "黑马程序员"

# 函数
def log_separator1():
    print("- " * 30) # "- "重复输出30次

def log_separator2():
    print("+ " * 30)

def log_separator3():
    print("# " * 30)

def log_separator4():
    print("* " * 30)
```

2. 在 `main.py` 文件中引入进来测试

```python
# 导入自定义模块
import my_fun

# 使用模块中的功能
print(my_fun.PI)
print(my_fun.NAME)

my_fun.log_separator1()
my_fun.log_separator3()
```

或者也可以导入模块中的功能。

```python
# 导入自定义模块中的功能
from my_fun import log_separator1, log_separator3, PI, NAME

# 使用模块中的功能
print(PI)
print(NAME)

log_separator1()
log_separator3()
```

- **代码演示 2：**

1. 在 `my_fun.py` 文件中定义常量、函数

```python
# __all__ 指定 from ... import * 导入的是哪些功能
__all__ = ["log_separator1", "log_separator3", "PI"]

# 常量(不会发生变化的数据 ; 常量的名称为全部大写)
PI = 3.1415926
NAME = "黑马☆涛哥"

# 函数
def log_separator1():
    print("- " * 30) # "- "重复输出30次

def log_separator2():
    print("+ " * 30)

def log_separator3():
    print("# " * 30)

def log_separator4():
    print("* " * 30)
```

`__all__` 是一个模块级别的特殊变量，用于指定 `from 模块名 import *` 时会导入哪些功能（`*` 通配了哪些功能）。

2. 在 `main.py` 文件中引入进来测试

```python
# 导入自定义模块中的功能
from my_fun import *

# 使用模块中的功能
print(PI)

log_separator1()
log_separator3()
```

此时 `import *` 这个 `*` 导入进来的功能，包括 `log_separator1`、`log_separator3`、`PI`，都是在定义模块时 `__all__` 这个变量中指定的。

`__name__` 是 Python 中非常重要的内置变量，表示当前模块的名称。

- 当模块直接运行时：`__name__` 的值为 `"__main__"`
  - 如果这段测试代码只想在模块直接运行时执行、被导入时不执行，就可以将测试代码放在 `if __name__ == "__main__"` 代码块中。
- 当模块被导入时：`__name__` 等于模块的文件名（不含 `.py` 后缀）。

### 4.4 软件包(package)

实际项目开发中，会涉及到大量的模块，包括数据处理相关模块、web 应用相关模块、通用工具模块等等，涉及到的 python 文件也会比较多。

![image.png](图片/day05/image%204.png)

为了便于项目的管理和维护，可以把这些 python 文件放在不同的目录下，这个目录也称为软件包 package。比如数据处理的相关模块放在一个目录中，web 应用相关模块放在一个目录中，通用工具模块放在一个目录中。

![image.png](图片/day05/image%207.png)

- **包：**本质就是一个文件夹，该文件夹中可以包含若干 python 模块（.py 文件），文件夹下还包含一个 `__init__.py`。
- **作用：**模块文件较多时，用来管理多个模块。（包的本质也是一个模块）

![image.png](图片/day05/image%2010.png)

在 `__init__.py` 文件中可以描述这个包的基本信息，包括版本、作者、`import *` 时导入的是哪些模块等。定义好了包之后，在别的模块中要想使用，还是需要先将其导入进来。

- **包的导入方式：**

| **导入形式**                   | **代码样例**                            | **调用方式**       |
| ------------------------------ | --------------------------------------- | ------------------ | ----------------------------- |
| import 包名.模块名             | import utils.my_fun                     | 包名.模块名.功能名 | utils.my_fun.log_separator1() |
| from 包名 import 模块名        | from utils import my_fun                | 模块名.功能名      | my_fun.log_separator1()       |
| from 包名 import \*            | from utils import \*                    | 模块名.功能名      | my_fun.log_separator1()       |
| from 包名.模块名 import 功能名 | from utils.my_fun import log_separator1 | 功能名             | log_separator1()              |
| from 包名.模块名 import \*     | from utils.my_fun import \*             | 功能名             | log_separator1()              |

- **演示代码：**

**1. 定义一个目录 `utils`，并在目录下定义两个 python 文件（模块）**

![image.png](图片/day05/image%203.png)

`my_var.py` 中定义两个常量

```python
# 常量(不会发生变化的数据 ; 常量的名称为全部大写)
PI = 3.1415926
NAME = "黑马☆涛哥"
```

`my_fun.py` 中定义了几个函数

```python
# 函数
def log_separator1():
    print("- " * 30) # "- "重复输出30次

def log_separator2():
    print("+ " * 30)

def log_separator3():
    print("# " * 30)

def log_separator4():
    print("* " * 30)
```

然后在 `__init__.py` 中描述一下这个包的基本信息

```python
# 描述包信息
__version__ = "1.0.0"
__author__ = "黑马程序员"

__all__ = ["my_fun", "my_var"]
```

**2. 引入包的模块，进行测试**

**方式一：**import 包名.模块名

```python
# 1. 导入模块
import utils.my_fun

utils.my_fun.log_separator1()
utils.my_fun.log_separator2()
```

**方式二：**from 包名 import 模块名

```python
from utils import my_fun

my_fun.log_separator1()
my_fun.log_separator2()
my_fun.log_separator3()
```

**方式三：**from 包名 import \*

```python
# 注意: 如果要通过 from utils import * 导入包下的所有模块, 需要 __init__.py 文件中添加 __all__=[]
from utils import *

my_fun.log_separator1()
my_fun.log_separator4()

print(my_var.PI)
print(my_var.NAME)
```

**注意：**在通过 `from 包名 import *` 导入全部模块的时候，必须在 `__init__.py` 文件中添加 `__all__=[]`，控制允许导入的模块列表。

**方式四：**from 包名.模块 import 功能

```python
from utils.my_fun import log_separator1, log_separator3

log_separator1()
log_separator3()
```

导入包中的模块或导入包中模块中的功能是比较灵活的，写法有很多，可以根据实际需求来决定。
