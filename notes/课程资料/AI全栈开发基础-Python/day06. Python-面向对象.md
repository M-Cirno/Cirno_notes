---
title: "day06. Python-面向对象"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI全栈开发基础-Python"
tags:
  - "Python"
  - "面向对象"
  - "集合"
outline: [2, 4]
---

# day06. Python-面向对象

## 1. 本节要点

- 面向过程与面向对象两种编程思想的区别：前者关注流程与步骤，后者关注“对象能做什么”。
- 类是一张“图纸 / 模板”，对象是类的实例；通过 `__init__` 与 `self` 完成对象初始化。
- 类中可定义实例方法、魔法方法（`__init__`、`__str__`、`__eq__`、`__lt__` 等）以及实例属性与类属性。
- 面向对象三大特性：封装（隐藏内部细节、私有属性 / 方法）、继承（子类复用父类、方法重写、多继承）、多态（同一方法在不同子类呈现不同行为，含鸭子类型）。
- 综合案例：用面向对象思想实现教务管理系统。

## 2. 编程思想：面向过程与面向对象

在前面几天的课程中，你已经掌握了 Python 核心语法（字面量、变量、运算符、流程控制、数据容器、函数），可以根据需求编写 Python 程序。下面的购物车管理系统就是一个例子：

```python
"""
案例:
开发一个购物车管理系统，实现商品信息的添加、修改、删除、查询和统计功能。系统使用嵌套字典结构存储商品数据，通过控制台菜单与用户交互。
具体功能如下：
    1. 添加购物车：用户根据提示录入商品名称、以及该商品的价格、数量，保存该商品信息到购物车。
    2. 修改购物车：要求用户输入要修改的购物车商品名称，然后再提示输入该商品的价格、数量，输入完成后修改该商品信息。
    3. 删除购物车：要求用户输入要删除的购物车名称，根据名称删除购物车中的商品。
    4. 查询购物车：将购物车中的商品信息展示出来，格式为："商品名称: xxx, 商品价格: xxx, 商品数量: xxx"。
    5. 退出购物车

结构: shopping_cart = {"Meta80": {"price": 6999, "num": 2}, "鼠标": {...}}
"""
shopping_cart = {}
menu = """
########### 购物车系统 ##########
#         1. 添加购物车         #
#         2. 修改购物车         #
#         3. 删除购物车         #
#         4. 查询购物车         #
#         5. 退出购物车         #
###############################
"""
print("欢迎使用购物车管理系统 ~")

while True:
    # 1. 制作菜单
    print(menu)

    # 2. 执行的具体操作
    choice = input("请选择要执行的操作(1-5): ")
    match choice:
        case "1":  # 添加购物车
            goods_name = input("请输入商品名称: ")
            goods_price = float(input("请输入商品价格: "))
            goods_num = int(input("请输入商品数量: "))

            # 如果商品存在, 则不执行添加, 提示信息
            if goods_name in shopping_cart:
                print("该商品已存在, 请重新选择 ~")
            else:
                shopping_cart[goods_name] = {"price": goods_price, "num": goods_num}
                print("商品添加完毕 ~")
        case "2":  # 修改购物车
            goods_name = input("请输入要修改的商品名称: ")
            # 如果商品不存在, 则提示错误信息, 重新选择
            if goods_name not in shopping_cart:
                print("该商品不存在, 请重新选择 ~")
                continue

            goods_price = float(input("请输入商品最新的价格: "))
            goods_num = int(input("请输入商品最新的数量: "))
            shopping_cart[goods_name] = {"price": goods_price, "num": goods_num}
            print("商品修改完毕 ~")
        case "3":  # 删除购物车
            goods_name = input("请输入要删除的商品名称: ")

            # 如果商品不存在, 则提示错误信息, 重新选择
            if goods_name not in shopping_cart:
                print("该商品不存在, 请重新选择 ~")
            else:
                del shopping_cart[goods_name]
                print("商品删除完毕 ~")
        case "4":  # 查询购物车
            for goods_name in shopping_cart.keys():
                goods_info = shopping_cart[goods_name]
                print(f"商品名称: {goods_name}, 商品价格: {goods_info['price']}, 商品数量: {goods_info['num']}")
        case "5":  # 退出购物车
            print("Bye ~")
            break
        case _:  # 匹配其他所有情况
            print("非法操作, 不支持!!!")
```

上述购物车程序基于**面向过程编程**思想开发，关注的是流程、步骤。

- **面向过程编程核心思想**：把一个需求分解成一系列要执行的步骤，然后按照步骤依次执行这些任务（关注的是流程、步骤）。
- **适用场景**：面向过程编程非常直接，适合简单、线性的任务。

以“盖一栋房子”为例，面向过程会把整个目标拆分成一个个小任务，然后一步一步执行：

![image.png](图片/day06/image%2014.png)

![image.png](图片/day06/image%204.png)

面向对象编程中的“对象”，可以理解为现实生活中具体的人 / 物在程序中的数字化身（万物皆对象）。面向对象编程把一个人 / 物的特征和功能打包到一起，是面向对象编程的基本单元。其中：

- 人 / 物的**特征**，称为对象的**属性**；
- 人 / 物的**功能**，称为对象的**方法**。

面向对象思想关注的是“谁有什么样的能力，能做什么事”，然后获取该对象，让它帮你完成这件事即可。同样以“盖一栋房子”为例：

![image.png](图片/day06/image%201.png)

在整个目标中，会涉及很多小任务，只需让不同的对象来帮你实现对应的功能：

![image.png](图片/day06/image%203.png)

面向对象中有两个核心概念：**类**与**对象**。

- **类**：描述一组具有相同属性（特征）和方法（功能 / 行为）的模板，只定义东西有什么属性、能做什么，但不是真实存在的东西。

![image.png](图片/day06/image%2010.png)

类类似于做月饼的模子，只是一个模板。

- **对象**：对象是类的实例，是基于类创建出来的（实例对象）。

![image.png](图片/day06/image%202.png)

对象类似于由类这个模板做出来的一个个月饼。

> 对象是由类创建出来的，创建对象的过程也称为对象的**实例化**。一个类可以创建无数个对象。

## 3. 面向对象基础

### 3.1 类与对象

- 类就是一张“图纸”、一个“模板”，它只定义东西有什么属性、能做什么，但不是真实存在的东西。

- 定义类的语法 1：

```python
# 定义类
class 类名:
    pass

# 创建对象
对象名 = 类名()
对象名.属性名1 = 属性值1
对象名.属性名2 = 属性值2
```

- 定义类的代码演示：

```python
# 定义类
class Car:
    pass

# 创建对象
c1 = Car()
c1.brand = "BMW"
c1.name = "X5"
c1.price = 500000
print(c1.__dict__)
```

这种方式在定义类时并未明确指定类中有哪些属性，而是在基于类创建对象之后动态添加对象属性，【不建议】。

> **说明**：类名遵循大驼峰命名法，每个单词首字母大写、单词之间无分隔符，例如 `UserInfo`、`UserAccount`。

> **说明**：`__dict__` 是 Python 自定义类实例的一个特殊属性，用于以字典形式存储对象的属性。

- 定义类的语法 2：【推荐】

```python
# 定义类
class 类名:
    def __init__(self, 参数列表):
       self.属性名 = 参数值
       self.属性名 = 参数值

# 创建对象
对象名 = 类名(参数列表)
```

`__init__` 方法是对象初始化的方法，也称构造方法，在基于类创建对象时自动调用，主要用于设置对象的初始状态（设置对象属性）。

`self` 是类中方法的第一个参数，表示当前创建的实例对象。

- 定义类的代码样例：

```python
# 定义类
class Car:
    # __init__ 方法是初始化的方法, 会在对象创建时自动调用, 可以在该方法中为对象设置对应的属性 ;
    # self: 是第一个参数, 表示当前所创建出来的实例对象
    def __init__(self, c_color, c_brand, c_name, c_price):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price
        print("Car 类型的对象初始化完毕, 对象属性已经添加完毕 .")

# 创建对象
c1 = Car("红色", "BMW", "X7", 800000)
print(c1.__dict__)

c2 = Car("白色", "奔驰", "E300", 450000)
print(c2.__dict__)
```

> **说明**：定义在类外面的函数称为函数，定义在类中的函数称为方法。

### 3.2 实例方法

- **实例方法**：属于“对象 / 实例”的方法，必须通过对象来调用。在类中定义实例方法时，定义语法与此前学习的函数定义方式一致。

- 语法：

```python
# 定义类
class 类名:
    def __init__(self, 形参列表):
       self.属性名 = 参数值
       self.属性名 = 参数值

    def 方法名(self, 形参列表):
       ...

    def 方法名(self, 形参列表):
       ...


# 创建对象
对象名 = 类名(参数列表)
对象名.方法名(实参)
```

声明实例方法时，参数列表中的 `self` 表示当前实例对象；方法调用时是基于创建出来的实例对象调用的，因此无需手动传递 `self`。

- 演示代码：

```python
class Car:
    def __init__(self, c_color, c_brand, c_name, c_price):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price
        print("Car 类型的对象初始化完毕, 对象属性已经添加完毕 .")

    # 定义实例方法
    def running(self):
        print(f"{self.brand} {self.name} 正在高速行驶中....")

    def total_cost(self, discount, rate=0.1):
        """
        计算提车的总费用 , 包含两个部分: 车的价格 , 税费
        :param discount: 折扣
        :param rate: 税率
        :return: 提车的总费用
        """
        total_cost = self.price * discount + rate * self.price
        return total_cost

# 测试
c1 = Car("红色", "BMW", "X7", 800000)

# 调用对象中的方法
c1.running()

total1 = c1.total_cost(0.9, 0.1)
print("提车的总费用1为: ", total1)

total2 = c1.total_cost(0.9)
print("提车的总费用2为: ", total2)
```

### 3.3 魔法方法

- 魔法方法是指 Python 中以双下划线开头和结尾的特殊方法，用于定义类的特殊行为，比如 `__init__`。魔法方法无需手动调用，Python 会在合适的时机自动调用。

- 常见魔法方法：

| **魔法方法**     | **描述**                                                                                             |
| ---------------- | ---------------------------------------------------------------------------------------------------- |
| **\_\_init\_\_** | 初始化方法                                                                                           |
| **\_\_str\_\_**  | 字符串表示的方法，面向用户，返回易懂、友好的描述字符串（对象如果包裹在容器中，输出容器时不触发）     |
| **\_\_repr\_\_** | 字符串表示的方法，面向开发者，返回精确、可还原对象的字符串（对象如果包裹在容器中，输出容器时也触发） |
| **\_\_eq\_\_**   | 比较两个对象是否相等 \(equal\)                                                                       |
| **\_\_lt\_\_**   | 支持比较两个对象的大小，小于\(less than\)                                                            |
| **\_\_le\_\_**   | 支持比较两个对象的大小, 小于等于\(less than or equal\)                                               |
| **\_\_gt\_\_**   | 支持比较两个对象的大小, 大于\(greater than\)                                                         |
| **\_\_ge\_\_**   | 支持比较两个对象的大小, 大于等于\(greater than or equal\)\)                                          |

> 当 `__str__` 未定义时，`print / str` 会降级使用 `__repr__`。

若只在类中定义了 `__init__` 和正常的实例方法，未定义其他魔法方法，如下：

```python
class Car:
    def __init__(self, c_color, c_brand, c_name, c_price):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price

    def running(self):
        print(f"{self.brand} {self.name} 正在高速行驶中....")

    def total_cost(self, discount, rate=0.1):
        total_cost = self.price * discount + rate * self.price
        return total_cost

# 测试
c1 = Car("白色", "BYD", "汉", 180000)
print(c1)

c2 = Car("白色", "BYD", "汉", 180001)
print(c2)

print(c1 == c2)

print(c1 > c2)
```

最终代码运行效果如下：

![image.png](图片/day06/image%2011.png)

直接将对象 `c1`、`c2` 输出到控制台，输出的是对象在内存中的地址值（`<__main__.Car object at 0x...>`）。

由于通过创建对象的语法创建了两个对象，地址值不同，所以 `c1 == c2` 结果为 `False`；而对象之间不能直接比较大小，因此 `c1 > c2` 会报错。

如果在类中声明了魔法方法 `__str__`、`__repr__`、`__eq__`、`__lt__`，再进行输出、比较时情况如下：

```python
class Car:
    def __init__(self, c_color, c_brand, c_name, c_price):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price

    def running(self):
        print(f"{self.brand} {self.name} 正在高速行驶中....")

    def total_cost(self, discount, rate=0.1):
        total_cost = self.price * discount + rate * self.price
        return total_cost

    # 魔法方法
    def __str__(self):
        return f"{self.color} {self.brand} {self.name} {self.price}"

    # 魔法方法
    def __repr__(self):
        return f"{self.color} {self.brand} {self.name} {self.price}"

    def __eq__(self, other):
        return self.color == other.color and self.brand == other.brand and self.name == other.name and self.price == other.price

    def __lt__(self, other):
        return self.price < other.price

# 测试
c1 = Car("白色", "BYD", "汉", 180000)
print(c1)

c2 = Car("白色", "BYD", "汉", 180001)
print(c2)

print(c1 == c2)

print(c1 < c2)
```

输出结果为：

![image.png](图片/day06/image%209.png)

此时输出 `c1`、`c2` 不再是内存地址值，而是对象中属性的可视化内容。并且对象之间可以比较大小，可以使用 `<` 或 `>` 比较，实际比较的是对象中 `price` 属性值的大小。

> 提示：Python 中 `__xxx__` 形式的特殊方法（魔法方法）无需手动调用，Python 会在合适的时机自动调用。

### 3.4 属性

在讲解类与对象时，已经说明了如何在定义类时声明对象的属性。属性分为两类：

- **实例属性**：属于每个具体对象的属性，每个对象相互独立（各对象特有的数据）。
- **类属性**：属于类本身的属性，所有实例共享（所有对象共享的数据或配置）。

![image.png](图片/day06/image%207.png)

> **说明**：通过实例查找属性时，会先查找实例属性，实例属性不存在时，再查找类属性。

- 代码演示：

```python
class Car:
    # 类属性 (所有实例对象共享的)
    wheel = 4 # 轮胎数量
    tax_rate = 0.1 # 购置税税率

    def __init__(self, c_color, c_brand, c_name, c_price):
        # 实例属性
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price

    def running(self):
        print(f"{self.brand} {self.name} 正在高速行驶中....")

    def start(self):  # 启动
        print(f'{self.brand} {self.name} 正在启动...')

    def run(self):  # 行驶
        print(f'{self.brand} {self.name} 正在行驶...')

    def stop(self):  # 停止
        print(f'{self.brand} {self.name} 停止行驶...')

# 测试
c1 = Car("白色", "BYD", "汉", 180000)
print(c1.brand)
print(c1.wheel) # 通过实例对象, 查找属性时, 会先查找实例属性; 实例属性不存在, 再查找类属性

# 通过类名访问类属性
print(Car.wheel)

# 调用方法
c1.running()
```

### 3.5 案例：教务管理系统

采用面向对象的编程思想，完成教务管理系统的开发。该系统可管理在校学生的成绩信息，通过控制台菜单与用户交互，功能如下：

1. 添加学生成绩：根据输入的学生姓名、语文成绩、数学成绩、英语成绩，记录在系统中。
2. 修改学生成绩：根据输入的学生姓名，修改对应的学生成绩。
3. 删除学生成绩：根据输入的学生姓名，删除对应的学生成绩。
4. 查询指定学生成绩：根据输入的学生姓名，查找对应的学生成绩并输出。
5. 展示全部学生成绩：展示系统中所有学生的成绩。

#### 3.5.1 分析

根据需求，系统管理的是学生信息，学生信息包括姓名、语文成绩、数学成绩、英语成绩，这些都属于学生，因此一定会涉及学生类 `Student`。

此外还需要一个教务管理系统类 `EduManagement`，添加 / 修改 / 删除 / 查询 / 展示成绩等功能都属于该类的职责。

因此至少需要设计两个类：学生类 `Student`、教务管理系统类 `EduManagement`。

#### 3.5.2 实现

具体代码实现如下：

```python
"""
采用面向对象的编程思想，完成教务管理系统的开发。教务管理系统可以管理在校学生的成绩信息，通过控制台菜单与用户交互，具体的功能如下：
    1. 添加学生成绩：根据输入的学生姓名、语文成绩、数学成绩、英语成绩，记录在系统中
        1.1 输入学生姓名、语文成绩、数学成绩、英语成绩
        1.2 检查学生姓名是否已存在, 如果学生不存在, 再添加 (存在则, 不添加)
        1.3 验证成绩范围（0-100分）
        1.4 创建学生对象并添加到系统
    2. 修改学生成绩：根据输入的学生姓名，修改对应的学生成绩
        2.1 输入要修改的学生姓名
        2.2 根据姓名查找该学生, 显示该生当前成绩信息
        2.3 输入新的语文、数学、英语成绩
        2.4 更新学生成绩数据
    3. 删除学生成绩：根据输入的学生姓名，删除对应的学生成绩
    4. 查询指定学生成绩：根据输入的学生姓名，查找对应的学生成绩，并输出
        4.1 输出格式为: "姓名：张三 | 语文：85 | 数学：90 | 英语：88 | 总分：263"
    5. 展示全部学生成绩：展示出系统中所有学生的成绩
"""

# 学生类
class Student:
    def __init__(self, s_name, s_chinese, s_math, s_english):
        self.name = s_name
        self.chinese = s_chinese
        self.math = s_math
        self.english = s_english

    def __repr__(self):
        return f"姓名：{self.name} | 语文：{self.chinese} | 数学：{self.math} | 英语：{self.english} | 总分：{self.chinese + self.math + self.english}"


# 教务管理系统类
class EduManagement:
    version = "V1.0"

    # 定义实例属性 --> {"王林": stu对象, "张三": stu对象}
    def __init__(self):
        self.student_dict = {}

    # 添加学生成绩
    def add_stu(self):
        name = input("请输入学生姓名：")
        # 校验学生姓名是否存在
        if name in self.student_dict:
            print("该学生信息已存在")
            return

        # 录入学生成绩
        chinese = int(input("请输入学生语文成绩："))
        math = int(input("请输入学生数学成绩："))
        english = int(input("请输入学生英语成绩："))

        # 判断成绩有效性
        if 0 <= chinese <= 100 and 0 <= math <= 100  and 0 <= english <= 100:
            s = Student(name, chinese, math, english)
            self.student_dict[name] = s
            print("学生信息添加成功 ~")
        else:
            print("输入有误!!! 所有的学生成绩都必须在0-100之间")

    # 修改学生成绩
    def update_stu(self):
        name = input("请输入学生姓名：")

        # 校验学生姓名是否存在
        if name not in self.student_dict:
            print("该学生信息不存在")
            return

        # 获取到要修改的学生信息
        stu = self.student_dict[name]
        print("要修改的学生原始信息如下: ")
        print(stu)

        # 录入学生成绩
        chinese = int(input("请输入学生修改后的语文成绩："))
        math = int(input("请输入学生修改后的数学成绩："))
        english = int(input("请输入学生修改后的英语成绩："))

        # 判断成绩有效性
        if 0 <= chinese <= 100 and 0 <= math <= 100 and 0 <= english <= 100:
            stu.chinese = chinese
            stu.math = math
            stu.english = english
            print("学生信息修改成功 ~")
        else:
            print("输入有误!!! 所有的学生成绩都必须在0-100之间")

    # 删除学生成绩
    def del_stu(self):
        name = input("请输入要删除的学生姓名：")
        # 校验学生姓名是否存在
        if name not in self.student_dict:
            print("该学生信息不存在")
            return

        # 删除
        del self.student_dict[name]
        print("删除学生信息成功~")

    # 查询指定学生成绩
    def query_stu(self):
        name = input("请输入要查询的学生姓名：")
        # 校验学生姓名是否存在
        if name not in self.student_dict:
            print("该学生信息不存在")
            return

        print(self.student_dict[name])

    # 展示全部学生成绩
    def query_all_stu(self):
        print("全部学生信息如下: ")
        for s in self.student_dict.values():
            print(s)

    # 运行系统方法
    def run(self):
        print("######## 欢迎您访问教务管理系统 ########")

        while True:
            print()
            print("# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #")
            print("# 1.添加学生   2.修改学生   3.删除学生   4.查询指定学生   5.查询所有学生   6.退出系统   #")
            print("# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #")
            print()

            choice = input("请选择要执行的操作, 输入1-6: ")
            match choice:
                case "1":  # 添加学生
                    self.add_stu()
                case "2":  # 修改学生
                    self.update_stu()
                case "3":  # 删除学生
                    self.del_stu()
                case "4":  # 查询指定学生
                    self.query_stu()
                case "5":  # 查询所有学生
                    self.query_all_stu()
                case "6":  # 退出系统
                    print("Bye ~")
                    break
                case _:  # 其他情况
                    print("输入错误, 请选择1-6之间的菜单功能!")


# 运行测试
if __name__ == '__main__':
    edu = EduManagement()
    edu.run()
```

## 4. 面向对象进阶

在前一章中，你已经掌握了面向对象的基础知识：如何定义一个类、声明类中的属性和方法，以及如何基于类创建对象。接下来学习面向对象的三大特性：封装、继承、多态。

### 4.1 封装

- **封装**就是把数据（属性）和操作数据的函数（方法）捆绑在一起，形成一个独立的单元（类），并隐藏内部的实现细节，只对外暴露必要的功能（方法）。

这与生活中的许多物品类似。以汽车为例，汽车内部包含大量零部件：

![image.png](图片/day06/image%208.png)

这些零部件都是汽车内部的实现细节，普通用户并不关心。汽车厂商会把内部实现细节全部隐藏起来，最终呈现的是一辆通过外壳封装好的完整汽车：

![image.png](图片/day06/image%206.png)

对外暴露的，是用户使用汽车所需的功能，例如控制方向的方向盘、刹车踏板、油门踏板、制动装置等，这就是现实世界中的封装。

程序中的封装也是类似的：

- “隐藏内部的实现细节” → 把这部分属性、方法设置为**私有的**；
- “对外暴露必要的功能” → 把这部分属性、方法设置为**公共的**。

**私有**：私有的属性和方法只能在类的内部使用。Python 中并没有真正的私有机制，约定在私有属性名和方法名前加 `__`（两个下划线）。

- 语法：

```python
class Car:
    # 类属性 (所有实例对象共享的)
    wheel = 4 # 轮胎数量
    tax_rate = 0.1 # 购置税税率

    def __init__(self,c_color,c_brand,c_name,c_owner):
        # 实例属性
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.__owner = c_owner

    def start(self):  # 启动
        print(f'{self.brand} {self.name} 正在启动...')

    def stop(self):  # 停止
        print(f'{self.brand} {self.name} 停止行驶...')

    def __control_fuel(self):
        print(f'{self.brand} {self.name} 控制燃油分配...')
```

- 案例代码：

```python
"""
封装: 将数据(属性)和操作数据的方法绑定在一起, 形成一个独立的单元(类), 保护数据不被外部访问，通过访问修饰符实现封装。
     1. 私有属性: 在属性名前加双下划线__
     2. 私有方法: 在方法名前加双下划线__
注意事项: Python中是没有真正的私有机制 ;
"""
class Car:
    def __init__(self, brand, model, color, owner):
        self.brand = brand          # 品牌(公有属性)
        self.model = model          # 型号(公有属性)
        self.color = color          # 颜色(公有属性)

        self.__owner = owner          # 拥有者(私有属性)

    def start(self): # 启动
        print(f'{self.brand} {self.model} 正在启动...')

    def run(self): # 行驶
        print(f'{self.__owner} : {self.brand} {self.model} 正在行驶...')
        self.__control_fuel()

    def stop(self): # 停止
        print(f'{self.brand} {self.model} 停止行驶...')

    def __control_fuel(self): # 私有方法
        print(f'{self.brand} {self.model} 正在控制油门...')

    def get_owner(self):
        return self.__owner[0:1] + "**"


if __name__ == '__main__':
    car = Car('Audi', 'A6', '黑色', '涛哥')
    print(car.brand)
    print(car.model)
    print(car.color)

    # Python中是没有真正的私有机制 ;
    print(car._Car__owner)
    car._Car__control_fuel()

    car.start()
    car.run()
    car.stop()
    print(car.get_owner())
```

私有属性和私有方法在类的内部可以访问（通过 `self.__owner`、`self.__control_fuel()` 形式）。但在外部无法直接访问，此时可以在类的内部定义一个公共方法，在公共方法中访问私有的属性或方法，再通过调用该公有方法来间接访问，类似上述 `get_owner` 方法。

> **提示**：
>
> - Python 中没有真正的私有化机制。
> - 类中定义的私有属性、私有方法名，最终会被自动改写，使你无法通过原名调用。
> - Python 对以双下划线 `__` 开头的属性 / 方法，会自动执行名称改写（name mangling）：
>   - `__属性名` → `_类名__属性名`
>   - `__方法名` → `_类名__方法名`
>   - 例如：`_Car__owner`、`_Car__control_fuel()`

**封装小结**

1. **什么是封装？**
   封装就是将数据（属性）及操作数据的方法绑定在一起，形成一个独立的类。

2. **私有属性 / 方法与公共的有什么区别？如何定义？**
   私有的只能在类的内部访问，外部无法访问；公共的属性、方法在类的内部、外部都可以访问。私有的属性和方法在命名时均以 `__` 开头（Python 中没有真正的私有机制）。

3. **私有属性 / 方法的应用场景？**
   如果某些属性和方法不对使用者公开，就将其设置为私有的。

### 4.2 继承

现实生活中的继承，是从父辈手中继承权利、资产。面向对象中的继承与之类似，主要是类与类之间的继承。

![image.png](图片/day06/image%2013.png)

例如富家少爷从家族长辈手中继承亿万资产：

![image.png](图片/day06/image%2012.png)

#### 4.2.1 介绍

假设有三类车，分别是 `Car` 汽车类、`FuelCar` 油车类、`ElectricCar` 电车类。

![image.png](图片/day06/image.png)

无论是普通汽车 `Car`，还是油车 `FuelCar`、电车 `ElectricCar`，都是汽车，都有很多一致的属性和功能（如颜色、品牌、车型数据，以及启动、停止、运行功能）。定义这三个类时，会出现大量重复代码，例如：

```python
class Car:
    def __init__(self, c_color, c_brand, c_model):
        self.color = c_color
        self.brand = c_brand
        self.model = c_model

    def start(self):  # 启动
        print(f'{self.brand} {self.model} 正在启动...')
    def stop(self):  # 停止
        print(f'{self.brand} {self.model} 停止行驶...')
    def run(self): # 行驶
        print(f'{self.brand} {self.model} 正在行驶...')
```

```python
class FuelCar:
    def __init__(self, c_color, c_brand, c_model):
        self.color = c_color
        self.brand = c_brand
        self.model = c_model

    def start(self):  # 启动
        print(f'{self.brand} {self.model} 正在启动...')
    def stop(self):  # 停止
        print(f'{self.brand} {self.model} 停止行驶...')
    def run(self): # 行驶
        print(f'{self.brand} {self.model} 正在行驶...')
```

```python
class ElectricCar:
    def __init__(self, c_color, c_brand, c_model):
        self.color = c_color
        self.brand = c_brand
        self.model = c_model

    def start(self):  # 启动
        print(f'{self.brand} {self.model} 正在启动...')
    def stop(self):  # 停止
        print(f'{self.brand} {self.model} 停止行驶...')
    def run(self): # 行驶
        print(f'{self.brand} {self.model} 正在行驶...')
```

这三个类中存在大量重复代码，可通过面向对象中的**继承**解决。

- **继承**描述的是两个类之间的关系，子类继承父类，就可以获取到父类的属性和方法（非私有）。

![image.png](图片/day06/image%205.png)

`Car` 是汽车类，燃油车 `FuelCar`、电车 `ElectricCar` 也都算是汽车 `Car` 类型，拥有 `Car` 中公有的一些属性和方法。设计时让 `FuelCar` 与 `ElectricCar` 都继承 `Car`，父类中非私有的属性和方法会被直接继承，无需在子类中重复定义。

在这种继承关系中，`Car` 称为父类，`FuelCar`、`ElectricCar` 称为子类。子类继承父类后，可获取父类非私有的属性和方法，大幅简化代码书写。

**父类 Car：**

```python
class Car:
    def __init__(self, c_color, c_brand, c_model):
        self.color = c_color
        self.brand = c_brand
        self.model = c_model

    def start(self):  # 启动
        print(f'{self.brand} {self.model} 正在启动...')
    def stop(self):  # 停止
        print(f'{self.brand} {self.model} 停止行驶...')
    def run(self): # 行驶
        print(f'{self.brand} {self.model} 正在行驶...')
```

**子类 FuelCar：**

```python
class FuelCar(Car):
    pass
```

`FuelCar(Car)` 括号中写的是父类的类名，子类会自动继承父类的非私有属性和方法，即已拥有 `color`、`brand`、`model` 属性和 `start`、`stop`、`run` 方法。

**子类 ElectricCar：**

```python
class ElectricCar(Car):
    pass
```

`ElectricCar(Car)` 括号中写的是父类的类名，子类会自动继承父类的非私有属性和方法。

**完整代码演示：**

```python
"""
继承: 描述的是两个类之间的关系, 子类继承父类, 就可以获取到父类中的属性和方法 (非私有)
"""
class Car:
    def __init__(self, brand, model, color, owner):
        self.brand = brand          # 品牌(公有属性)
        self.model = model          # 型号(公有属性)
        self.color = color          # 颜色(公有属性)
        self.__owner = owner        # 拥有者(私有属性)

    def start(self): # 启动
        print(f'{self.brand} {self.model} 正在启动...')

    def run(self): # 行驶
        print(f'{self.__owner} : {self.brand} {self.model} 正在行驶...')
        self.__control_fuel()

    def stop(self): # 停止
        print(f'{self.brand} {self.model} 停止行驶...')

    def __control_fuel(self): # 私有方法
        print(f'{self.brand} {self.model} 正在控制油门...')

    def get_owner(self):
        return self.__owner[0:1] + "**"


# 燃油车
class FuelCar(Car):
    pass

# 电车
class ElectricCar(Car):
    pass

if __name__ == '__main__':
    c1 = FuelCar("BMW", "X5", "黑色", "张三")
    c1.start()
    c1.run()
    c1.stop()
    print(c1.brand)
    print(c1.get_owner())
    print(c1.model)
    print(c1.color)
```

#### 4.2.2 重写

- **重写**是指子类继承父类后，如果父类中的方法不满足需求，可以在子类中重新定义父类中已有的方法（方法名相同），从而用子类的实现替换父类的实现。

- 语法：

```python
class Car:
    def __init__(self, c_color, c_brand, c_name):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name

    def start(self):  # 启动
        print(f'{self.brand} {self.name} 正在启动...')
    def stop(self):  # 停止
        print(f'{self.brand} {self.name} 停止行驶...')
    def charge(self):
        print(f'{self.brand} {self.model} 正在补充燃料...')

class FuelCar(Car): #油车类
    def charge(self): # 补充燃料
        print(f'{self.brand} {self.model} 正在加油 ...')
```

如果在子类重写父类的方法时，需要调用父类的方法，可以通过 `父类名.方法名(self)` 或 `super().方法名()` 方式调用，如下：

```python
class Car:
    def __init__(self, c_color, c_brand, c_name):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name

    def start(self):  # 启动
        print(f'{self.brand} {self.name} 正在启动...')
    def stop(self):  # 停止
        print(f'{self.brand} {self.name} 停止行驶...')
    def charge(self):
        print(f'{self.brand} {self.model} 正在补充燃料...')

class FuelCar(Car): #油车类
    def charge(self): # 补充燃料
        super().charge()  # Car.charge(self)
        print(f'{self.brand} {self.model} 正在加油 ...')
```

- 完整代码演示：

```python
"""
继承: 描述的是两个类之间的关系, 子类继承父类, 就可以获取到父类中的属性和方法 (非私有)
重写: 是指子类继承父类后，如果父类中的方法不满足需求，可以在子类中重新定义父类中已有的方法（方法名相同），从而用子类的实现替换父类的实现。
"""
class Car:
    def __init__(self, brand, model, color, owner):
        self.brand = brand          # 品牌(公有属性)
        self.model = model          # 型号(公有属性)
        self.color = color          # 颜色(公有属性)
        self.__owner = owner        # 拥有者(私有属性)

    def start(self): # 启动
        print(f'{self.brand} {self.model} 正在启动...')

    def run(self): # 行驶
        print(f'{self.__owner} : {self.brand} {self.model} 正在行驶...')

    def stop(self): # 停止
        print(f'{self.brand} {self.model} 停止行驶...')

    def get_owner(self):
        return self.__owner[0:1] + "**"

    def charge(self):
        print(f'{self.brand} {self.model} 正在补充燃料...')

# 燃油车
class FuelCar(Car):
    def charge(self):
        # 方式一: super().方法名()
        # super().charge()

        # 方式二: 类名.方法名(self)
        Car.charge(self)
        print(f'{self.brand} {self.model} 正在加油...')

# 电车
class ElectricCar(Car):
    def charge(self):
        Car.charge(self)
        print(f'{self.brand} {self.model} 正在充电...')


if __name__ == '__main__':
    c1 = FuelCar("BMW", "X5", "黑色", "张三")
    c1.charge()
```

**重写小结**

1. **什么是方法重写？重写的语法？**
   在继承体系中，如果父类的方法不能满足需求，可以在子类中重新定义一个与父类同名的方法，用子类自己的实现替换父类的实现，即重写。

2. **在子类中，如何调用父类中的方法？**
   - 方式一：`super().方法名()`
   - 方式二：`父类名.方法名(self)`

#### 4.2.3 多继承

- **多继承**指一个子类同时继承多个父类（会将多个父类中非私有的属性和方法都继承下来）。

- **语法：**

```python
class 子类名(父类名1, 父类名2, 父类名3, ...):
    代码
    ...
```

一个子类继承多个父类时，多个父类的类名用逗号分隔即可。

- 案例代码：

有一个汽车类 `Car`（维护汽车的基本信息），和一个华为智驾类 `HuaweiAiDriving`（维护华为智驾的基本信息）。问界汽车类 `WenJieCar` 既具有汽车的属性和方法，也具有华为智驾的属性和方法，因此可让 `WenJieCar` 同时继承自 `Car` 和 `HuaweiAiDriving`。

```python
"""
多继承: 一个子类继承了多个父类
"""
class Car:
    def __init__(self, brand, model, color, owner):
        self.brand = brand          # 品牌(公有属性)
        self.model = model          # 型号(公有属性)
        self.color = color          # 颜色(公有属性)
        self.__owner = owner        # 拥有者(私有属性)

    def start(self): # 启动
        print(f'{self.brand} {self.model} 正在启动...')

    def run(self): # 行驶
        print(f'{self.__owner} : {self.brand} {self.model} 正在行驶...')

    def stop(self): # 停止
        print(f'{self.brand} {self.model} 停止行驶...')

    def get_owner(self):
        return self.__owner[0:1] + "**"

    def charge(self):
        print(f'{self.brand} {self.model} 正在补充燃料...')


# 华为智驾
class HuaweiAiDriving:
    """华为AI智能驾驶"""
    def __init__(self, version="V1.0"):
        self.version = version

    def ai_control(self):
        print(f'使用华为AI智能智能座舱 {self.version}....')

    def run(self):
        print(f'使用华为AI智能驾驶系统{self.version}正在行驶...')


# 问界汽车
class WenJieCar(Car, HuaweiAiDriving):
    def __init__(self, brand, model, color, owner, version = "V1.0"):
        Car.__init__(self, brand, model, color, owner)
        HuaweiAiDriving.__init__(self, version)

    def run(self):
        Car.run(self)
        HuaweiAiDriving.run(self)


# MRO: Method Resolution Order --> 方法解析顺序
if __name__ == '__main__':
    c = WenJieCar("BMW", "X5", "黑色", "张三", "V1.1")
    print(c.__dict__)

    # print(WenJieCar.__mro__)
    # print(WenJieCar.mro())

    c.run()
```

> **注意**：当一个类继承多个父类时，默认优先使用第一个父类中的同名属性或方法。可使用 `类名.mro` 属性或 `类名.mro()` 方法查看调用顺序（**MRO**：Method Resolution Order，方法解析顺序）。

### 4.3 多态

#### 4.3.1 介绍

- **多态**是指同一个父类方法，在不同的子类里重写后，呈现出不同的形态、行为、表现。

- 语法：

```python
class Car:
    ...
    def charge(self):
        print('正在补充燃料...')

class FuelCar(Car):
    def charge(self):
        print('燃油汽车正在加油 ...')

class ElectricCar(Car):
    def charge(self):
        print('电动汽车正在充电...')
```

上面定义了三个类，`Car` 是父类，`FuelCar` 与 `ElectricCar` 是两个子类。

```python
def handle_charge(car: Car):
    car.charge()


handle_charge(FuelCar("BMW", "X5", "白色", 500, "张三"))
handle_charge(ElectricCar("BYD", "汉", "白色", 500, "张三"))
```

定义一个 `handle_charge` 补充燃料的函数，参数 `car` 的类型声明为父类类型 `Car`。调用函数时，既可以传递 `Car` 类型的对象，也可以传递 `Car` 子类类型（`FuelCar`、`ElectricCar`）的对象；若传入子类对象，最终调用的是该子类对象对应的 `charge` 方法（同一个调用语句，传入对象不同，触发不同行为）。

- 案例完整代码：

```python
"""
多态: 是指同一个方法，具有不同的形态、行为、表现
"""
class Car:
    def __init__(self, brand, model, color, owner):
        self.brand = brand          # 品牌(公有属性)
        self.model = model          # 型号(公有属性)
        self.color = color          # 颜色(公有属性)
        self.__owner = owner        # 拥有者(私有属性)

    def start(self): # 启动
        print(f'{self.brand} {self.model} 正在启动...')

    def run(self): # 行驶
        print(f'{self.__owner} : {self.brand} {self.model} 正在行驶...')

    def stop(self): # 停止
        print(f'{self.brand} {self.model} 停止行驶...')

    def get_owner(self):
        return self.__owner[0:1] + "**"

    def charge(self):
        print(f'{self.brand} {self.model} 正在补充燃料...')

# 燃油车
class FuelCar(Car):
    def charge(self):
        print(f'{self.brand} {self.model} 正在加油...')

# 电车
class ElectricCar(Car):
    def charge(self):
        print(f'{self.brand} {self.model} 正在充电...')


# 补充燃料函数
def handle_charge(car: Car): # 函数参数类型声明 --- 指定的是父类型
    car.charge()


# 测试代码
handle_charge(FuelCar("BMW", "X5", "黑色", "张三"))
handle_charge(ElectricCar("BYD", "汉", "黑色", "李四"))
```

#### 4.3.2 鸭子类型（Duck Typing）

- **鸭子类型（Duck Typing）**：如果它走路像鸭子，叫起来像鸭子，那么它就是鸭子。

- 鸭子类型关注的是对象的**行为**（它有什么方法），而不是对象的类型（它是什么类）。

- 样例：

```python
# 鸭子类型 - 多态体现
class Dog:
    def __init__(self, age, name):
        self.age = age
        self.name = name

    def swimming(self):
        print(f'{self.age} 岁的 {self.name} 正在游泳...')

class Duck:
    def __init__(self, age, name):
        self.age = age
        self.name = name

    def swimming(self):
        print(f'{self.age} 岁的 {self.name} 正在游泳...')

class Pig:
    def __init__(self, age, name):
        self.age = age
        self.name = name

    def swimming(self):
        print(f'{self.age} 岁的 {self.name} 正在游泳...')
```

这三个类没有任何继承关系，但都包含一个 `swimming` 方法。

```python
def go_swimming(duck):
    duck.swimming()


# 测试代码
go_swimming(Dog("旺财", 4))
go_swimming(Duck("唐老鸭", 2))
go_swimming(Pig("佩奇", 1))
```

调用 `go_swimming` 函数时，既可以传入 `Dog` 对象，也可以传入 `Duck` 对象或 `Pig` 对象，因为这三个类对象都有 `swimming` 方法。这就是鸭子类型的特点：关注的是对象的行为（具有什么样的方法），而不是对象的类型。

> **提示**：鸭子类型的优势是不需要存在继承关系，只要对象有相应的方法就能使用。

- 完整案例代码：

```python
"""
鸭子类型: 如果它走路像鸭子，叫起来像鸭子，那么它就是鸭子 。 -- 关注的是对象的行为（方法），而不是对象的类型
"""
class Duck:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def swimming(self):  # 启动
        print(f'Duck: {self.age} 岁的 {self.name} 正在游泳...')

class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def swimming(self): # 启动
        print(f'Dog: {self.age} 岁的 {self.name} 正在游泳...')


class Pig:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def swimming(self):  # 启动
        print(f'Pig: {self.age} 岁的 {self.name} 正在游泳...')


def go_swimming(duck):
    duck.swimming()


# 测试代码
go_swimming(Dog("旺财", 4))
go_swimming(Duck("唐老鸭", 2))
go_swimming(Pig("佩奇", 1))
```
