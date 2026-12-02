---
title: "day04. Python-数据容器"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI全栈开发基础-Python"
tags:
  - "Python"
  - "集合"
  - "字符串"
---

# day04. Python-数据容器

## 1. 本节要点

- 字典（dict）以键值对（key:value）存储数据，适合按名称关联多维度信息，key 唯一且必须为不可变类型。
- 字典的增删改查与遍历：通过 `字典[key]`、`.pop()`、`del`、`.get()`、`.keys()`、`.values()`、`.items()` 完成。
- 五种数据容器的特性对比与适用场景（序列类型：str、list、tuple、range）。
- 两个综合案例：购物车管理系统、教务管理系统，巩固字典的嵌套结构与循环菜单交互。
- 函数基础：定义与调用、形参与实参、返回值、说明文档（Docstring）、嵌套调用。

## 2. 字典（dict）

### 2.1 介绍

字典并不陌生，从小学开始就接触过汉语字典。先看日常使用的汉语字典的样子。

![image.png](图片/day04/image%205.png)

- 字典通过「字/词语」找到对应的「解释」。
- 每个「字/词语」对应一个解释，且「字/词语」不能重复。

日常字典与 Python 中的字典非常类似：Python 字典存储的是键值对（key:value）类型的数据，key（键）类似于字典中的「字/词语」，value（值）类似于对应的「解释」，可以根据 key 找到对应的 value。这种类型在其他语言中也称哈希表（hash）或映射（map），在 Python 中称为字典（dict）。

思考：已有列表 list、字符串 str、元组 tuple、集合 set，为何还要学习字典 dict？看一个场景。

- 需要存储班级学员高考成绩，包含 王林(670)、韩立(556)、李慕婉(582)、紫灵(435)、许立国(608) 等，如何存储？

首先可能想到用列表或元组存储：

```Python
# 定义列表存储
name_list = ["王林", "韩立", "李慕婉", "紫灵", "许立国", "王政", "张紫"]
score_list = [670, 556, 582, 435, 608, 512, 678]
```

这种方式可行，但比较繁琐：基于列表存储时，必须保证姓名与分数顺序完全一致；如果存储的数据维度更多（如总分之外还需要存储语文、数学、理综等多学科分数），会非常繁琐。

这类需求更适合用字典 dict 存储，因为字典基于键值对（key:value）形式组织数据：

```Python
# 定义字典存储
dict1 = {"王林": 670, "韩立": 556, "李慕婉": 582, "紫灵": 435, "许立国": 608, "王政": 512, "张紫": 678}
```

这样可根据 key 快速找到对应的 value，更高效、直观、优雅。

### 2.2 定义

- 字典：使用键值对（key:value）存储数据，每个键对应一个值，通过键（key）可快速找到对应的值（value）。
- 特点：键值对（key:value）存储、键（key）不能重复、可修改。

定义语法：

```Python
# 定义字典
字典名称 = {key: value, key:value, key:value …}

# 定义空字典
字典名称 = {}
字典名称 = dict()


# 根据key获取value
值 = 字典名称[key]
```

样例：

```Python
# 定义字典
dict1 = {"王林": 675, "李慕婉": 608, "许立国": 478, …}

# 定义空字典
dict2 = {}
dict3 = dict()

# 根据key获取value
score = dict1["李思"]
```

**提示：**字典（dict）中的 value 可以是任意类型的数据，而 key 不能为可变类型（如列表 list、集合 set、字典 dict）。

代码演示：

```Python
# 字典 -- key不能重复(如果重复, 后面的值会覆盖前面的值)、key必须得是不可变类型(str，int，float，tuple)
# 定义字典
dict1 = {"王林":670, "李慕婉":608, "徐立国":580, "韩立":688}

print(dict1)
print(type(dict1))

# key必须得是不可变类型（str，int，float，tuple）, 不能是 list、set、dict
dict2 = {0:670, 1.5:608, (1,2):580, ('A','B'):688}
print(dict2)

# 访问
print(dict1["李慕婉"])  # 获取
dict1["李慕婉"] = 688  # 修改
print(dict1)
```

**总结：**

1. **字典的存储形式及特点？**
   - 字典（dict）存储的是键值对（key:value）形式的数据。
   - 特点：键值对、key 唯一、可修改。

2. **字典定义的语法？**
   - 定义：`dict1 = {"王林": 675, "李慕婉": 608, "许立国": 478, …}`
   - 获取：`v = dict1["王林"]`

3. **字典的注意事项**
   - value 可以是任意类型，而 key 必须是不可变类型（不能为 list、set、dict）。
   - 字典内的 key 不允许重复，如果重复定义，后面的覆盖前面的。
   - 字典没有索引下标，不能根据索引获取值，只能根据 key 获取 value。

### 2.3 常见方法

```Python
dict1 = {"小智": 675, "李思": 608, "李琪": 478, "小黑": 545, "温韬": 429}
```

字典的增删改查操作如下：

| **类型**     | **操作**                | **含义**                                        | **样例**                      |
| ------------ | ----------------------- | ----------------------------------------------- | ----------------------------- |
| **添加**     | 字典名称\[key\] = value | 往指定字典中添加 key-value 键值对               | `dict1["莫厉海"] = 688`       |
| **删除**<br> | 字典名称\.pop\(key\)    | 删除字典中指定的 key，并返回该 key 对应的 value | `score = dict1.pop("莫厉海")` |
|              | del 字典名称\[key\]     | 删除字典中指定的键值对                          | `del dict1["莫厉海"]`         |
| **修改**     | 字典名称\[key\] = value | 修改字典中指定的 key 对应的值                   | `dict1["小智"] = 658`         |
| **查询**     | 字典名称\[key\]         | 根据 key 获取 value                             | `dict1["莫厉海"]`             |
|              | 字典名称\.get\(key\)    | 根据 key 获取 value                             | `dict1.get("莫厉海")`         |
|              | 字典名称\.keys\(\)      | 获取所有的 key                                  | `dict1.keys()`                |
|              | 字典名称\.values\(\)    | 获取所有的 value                                | `dict1.values()`              |
|              | 字典名称\.items\(\)     | 获取所有的 key-value 键值对                     | `dict1.items()`               |

演示代码：

```Python
# ---------------------------------------- 字典 常见操作 ---------------------------------------
dict1 = {"王林":670, "李慕婉":608, "许立国":580, "韩立":688}
print(dict1)

# 添加 - key不存在就是添加
dict1["涛哥"] = 550
print(dict1)

# 修改 - key存在就是修改
dict1["涛哥"] = 620
print(dict1)

# 查询
print(dict1["涛哥"])  # 根据key获取value
print(dict1.get("涛哥"))  # 根据key获取value

print(dict1.keys())  # 获取所有的key
print(dict1.values())  # 获取所有的value
print(dict1.items())  # 获取所有的键值对 key:value

# 删除
score = dict1.pop("许立国")
print(score)
print(dict1)

del dict1["韩立"]
print(dict1)


# 遍历
for k in dict1.keys():
    print(f"{k} : {dict1[k]}")

for item in dict1.items():
    print(f"{item[0]} : {item[1]}")

for k,v in dict1.items():
    print(f"{k} : {v}")
```

### 2.4 案例：购物车管理系统

需求：开发一个购物车管理系统，实现商品信息的添加、修改、删除、查询功能。系统使用字典结构存储商品数据，通过控制台菜单与用户交互。

具体功能如下：

1. 添加购物车：根据提示录入商品名称、价格、数量，保存该商品信息到购物车。
2. 修改购物车：输入要修改的商品名称，再提示输入价格、数量，完成后修改该商品信息。
3. 删除购物车：输入要删除的商品名称，根据名称删除购物车中的商品。
4. 查询购物车：展示购物车中的商品信息，格式为："商品名称: xxx, 商品价格: xxx, 商品数量: xxx"。
5. 退出购物车。

![image.png](图片/day04/image%203.png)

购物车数据结构分析：

添加、修改、删除都根据商品名称操作，因此把商品名称作为字典的 key、商品信息作为字典的 value，便于操作。

```Python
# 购物车列表数据
# 如下的这两种数据结构不方便操作, 不建议
# shopping_cart = {"name": "Meta80", "price": 6999, "num": 2}
# shopping_cart = [{"name": "Meta80", "price": 6999, "num": 2}, {...}]

# 推荐
shopping_cart = {"Meta80": {"price": 6999, "num": 2}, "鼠标": {...}}
```

代码实现：

```Python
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

## 3. 数据容器对比

| **特性**     | **字符串（str）** | **列表（list）**   | **元组（tuple）** | **集合（set）** | **字典（dict）** |
| ------------ | ----------------- | ------------------ | ----------------- | --------------- | ---------------- |
| **有序性**   | 有序              | 有序               | 有序              | 无序            | 有序(3.7+)       |
| **重复元素** | 允许              | 允许               | 允许              | 不允许          | key 不允许       |
| **可变性**   | 不可变            | 可变               | 不可变            | 可变            | 可变             |
| **索引访问** | 支持              | 支持               | 支持              | 不支持          | 不支持           |
| **切片操作** | 支持              | 支持               | 支持              | 不支持          | 不支持           |
| **使用场景** | 文本处理          | 有序可重复数据集合 | 固定数据记录      | 去重数据集合    | 键值对           |

**序列类型：字符串（str）、列表（list）、元组（tuple）、range（range() 函数返回值）**

## 4. 综合案例：教务管理系统

需求：开发一个教务管理系统，在该系统中可以维护和管理学员的成绩信息，具体需求如下：

1. 添加学生信息：根据提示录入学生姓名、语文、数学、英语成绩，录入完成保存到系统中。
2. 修改学生信息：输入要修改的学生姓名，再提示输入语文、数学、英语成绩，完成后修改学员信息。
3. 删除学生信息：输入要删除的学生姓名，根据姓名删除学生信息。
4. 查询学生信息：输入要查询的学生姓名，根据姓名查询学生信息并输出。
5. 列出所有学生：遍历所有学生信息并输出。
6. 统计班级成绩：统计班级语文、数学、英语成绩的最高分、最低分、平均分，以及各科最高分和最低分学员的姓名。
7. 退出系统。

![image.png](图片/day04/image.png)

具体代码实现如下：

```Python
"""
    案例:
    开发一个教务管理系统，在该系统中可以维护和管理学员的成绩信息，具体需求如下：
        1. 添加学生信息：根据提示录入学生姓名、语文、数学、英语成绩，录入完成保存到系统中。
        2. 修改学生信息：要求输入要修改的学生姓名，然后再提示输入语文、数学、英语成绩，输入完成后修改学员信息。
        3. 删除学生信息：要求输入要删除的学生姓名，根据姓名删除学生信息。
        4. 查询学生信息：要求输入要查询的学生姓名，根据姓名查询学生信息并输出。
        5. 列出所有学生：遍历所有学生信息并输出。
        6. 统计班级成绩：统计班级语文、数学、英语成绩的最高分、最低分、平均分，以及语文、数学、英语最高分和最低分的学员姓名。
        7. 退出系统。
"""

menu = """
# # # # # # # # # # # # # # # # # # # # # # # # # # 【菜单】 # # # # # # # # # # # # # # # # # # # # # # # # # # # #
#  1. 添加学生信息   2. 修改学生信息   3. 删除学生信息   4. 查询学生信息   5. 列出所有学生   6. 统计班级成绩   7. 退出系统       #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
"""
print("欢迎使用教务管理系统 ~")

student_scores = {}

while True:
    # 1. 制作菜单
    print(menu)

    # 2. 执行的具体操作
    choice = input("请选择要执行的操作(1-7): ")
    match choice:
        case "1":  # 添加学生信息
            student_name = input("请输入学生姓名: ")
            chinese_score = float(input("请输入语文成绩: "))
            math_score = float(input("请输入数学成绩: "))
            english_score = float(input("请输入英语成绩: "))

            # 如果学生存在, 则不执行添加, 提示信息
            if student_name in student_scores:
                print("该学生已存在, 请重新选择 ~")
            else:
                student_scores[student_name] = {"chinese": chinese_score, "math": math_score, "english": english_score}
                print("学生信息添加完毕 ~")
        case "2":  # 修改学生信息
            student_name = input("请输入要修改的学生姓名: ")
            # 如果学生不存在, 则提示错误信息, 重新选择
            if student_name not in student_scores:
                print("该学生不存在, 请重新选择 ~")
                continue

            chinese_score = float(input("请输入语文成绩: "))
            math_score = float(input("请输入数学成绩: "))
            english_score = float(input("请输入英语成绩: "))
            student_scores[student_name] = {"chinese": chinese_score, "math": math_score, "english": english_score}
            print("学生信息修改完毕 ~")
        case "3":  # 删除学生信息
            student_name = input("请输入要删除的学生姓名: ")

            # 如果学生不存在, 则提示错误信息, 重新选择
            if student_name not in student_scores:
                print("该学生不存在, 请重新选择 ~")
            else:
                del student_scores[student_name]
                print("学生信息删除完毕 ~")
        case "4":  # 查询学生信息
            student_name = input("请输入要查询的学生姓名: ")

            # 如果学生不存在, 则提示错误信息
            if student_name not in student_scores:
                print("该学生不存在, 请重新选择 ~")
            else:
                student_info = student_scores[student_name]
                print(f"学生姓名: {student_name}, 语文成绩: {student_info['chinese']}, 数学成绩: {student_info['math']}, 英语成绩: {student_info['english']}")
        case "5":  # 列出所有学生
            for student_name in student_scores.keys():
                student_info = student_scores[student_name]
                print(f"学生姓名: {student_name}, 语文成绩: {student_info['chinese']}, 数学成绩: {student_info['math']}, 英语成绩: {student_info['english']}")
        case "6":  # 统计班级成绩
            if not student_scores:
                print("系统中暂无学生信息，请先添加学生 ~")
                continue

            # 初始化统计变量
            chinese_scores = []
            math_scores = []
            english_scores = []

            # 收集所有成绩
            for student_name, scores in student_scores.items():
                chinese_scores.append(scores['chinese'])
                math_scores.append(scores['math'])
                english_scores.append(scores['english'])

            # 计算最高分、最低分、平均分
            chinese_max = max(chinese_scores)
            chinese_min = min(chinese_scores)
            chinese_avg = sum(chinese_scores) / len(chinese_scores)

            math_max = max(math_scores)
            math_min = min(math_scores)
            math_avg = sum(math_scores) / len(math_scores)

            english_max = max(english_scores)
            english_min = min(english_scores)
            english_avg = sum(english_scores) / len(english_scores)

            # 找出最高分和最低分的学生
            chinese_max_students = [name for name, scores in student_scores.items() if scores['chinese'] == chinese_max]
            chinese_min_students = [name for name, scores in student_scores.items() if scores['chinese'] == chinese_min]

            math_max_students = [name for name, scores in student_scores.items() if scores['math'] == math_max]
            math_min_students = [name for name, scores in student_scores.items() if scores['math'] == math_min]

            english_max_students = [name for name, scores in student_scores.items() if scores['english'] == english_max]
            english_min_students = [name for name, scores in student_scores.items() if scores['english'] == english_min]

            # 输出统计结果
            print("===== 班级成绩统计 =====")
            print(f"语文 - 最高分: {chinese_max}, 最低分: {chinese_min}, 平均分: {chinese_avg:.2f}")
            print(f"     最高分学生: {chinese_max_students}")
            print(f"     最低分学生: {chinese_min_students}")

            print(f"数学 - 最高分: {math_max}, 最低分: {math_min}, 平均分: {math_avg:.2f}")
            print(f"     最高分学生: {math_max_students}")
            print(f"     最低分学生: {math_min_students}")

            print(f"英语 - 最高分: {english_max}, 最低分: {english_min}, 平均分: {english_avg:.2f}")
            print(f"     最高分学生: {english_max_students}")
            print(f"     最低分学生: {english_min_students}")
            print("========================")
        case "7":  # 退出系统
            print("Bye ~")
            break
        case _:  # 匹配其他所有情况
            print("非法操作, 不支持!!!")
```

## 5. 函数基础

### 5.1 介绍

**函数**是组织好的、可重复使用的，用来实现特定功能的代码片段。

好比买了一个手机，手机中集成好了很多功能，例如打电话、发短信、拍照等。拿打电话来说，手机已集成好该功能，想打电话时直接打开手机拨号，双方就可以通话；下次再想打电话，还是直接拿起手机拨号即可。这与函数非常类似：都是提前组织好、可重复使用、用来实现特定功能的。

![image.png](图片/day04/image%204.png)

其实函数一直都在使用，例如前面讲解的输入（`input`）、输出（`print`）、数据类型转换（`int`、`float`）都用到了函数。如下：

```Python
# 输入
goods_name = input("请输入商品名称: ")
goods_price = float(input("请输入商品价格: "))
goods_num = int(input("请输入商品数量: "))

# 输出
print(f"{goods_name} : {goods_price} : {goods_num}")
```

这些函数不是自己定义的，而是 Python 内部定义的，称为内置函数。Python 内部已定义好，可以直接调用使用。

接下来详细讲解如何自己定义一个实现特定功能的函数，以及函数调用时涉及的细节。

### 5.2 定义

- **函数**是组织好的、可重复使用的，用来实现特定功能的代码片段。

- **定义与调用语法：**

```Python
# 定义函数
def 函数名(参数列表):
    函数体
    ......
    return 返回值

# 调用函数
函数名(参数)
```

- **定义与调用样例：**

```Python
# 定义函数
def out_line():
    print('---------------------------')

# 调用函数
out_line()
```

**提示：**函数定义时的参数列表与返回值语句是可有可无的（由需求确定），函数必须先定义后调用执行（函数定义时内部代码并未执行，在调用时才执行）。

**注意：**

- 函数必须先定义，再调用。
- 函数定义时并不会执行，只有在调用函数时，函数体的逻辑才会运行。
- 函数中通过缩进来描述归属关系。

### 5.3 参数与返回值

定义函数时，根据业务需要可以指定参数与返回值，格式如下：

```Python
# 定义函数
def 函数名(形参列表):
    函数体
    ......
    return 返回值

# 调用函数
函数名(实参)
```

- 形参（形式参数）：函数定义时括号里的参数，只能在函数内使用（局部变量）。
- 实参（实际参数）：函数在实际调用时传入的参数。

样例：

```Python
# 函数1: 计算圆的面积 -- 半径
def circle_area(r):
    area = 3.14 * r ** 2
    return area

area = circle_area(10)
print(area)
```

```Python
# 函数2: 计算长方形的面积 -- 长, 宽
def rectangle_area(l, w):
    area = l * w
    return area

print(rectangle_area(20, 10))
```

```Python
# 函数3: 计算圆的面积, 周长 -- 半径 ----> 如果返回值有多个, 多个返回值之间逗号分隔 ---> 多个返回值会封装到元组之中
def circle_area_len(r):
    return round(3.14 * r * r, 1), round(2 * 3.14 * r, 1)

al = circle_area_len(10)
print(al)
print(type(al))

area, length = circle_area_len(10)  # 解包
print(area)
print(length)
```

**注意：**

- 函数定义时如果有多个参数，多个参数之间使用逗号（,）分隔。
- `return` 语句只有返回功能，没有输出打印功能，要输出需结合 `print()` 函数。
- 函数可以定义多个返回值，多个返回值会封装到一个元组中。

### 5.4 函数说明文档

- 函数的说明文档（Docstring）是写在函数开头、用三个引号包裹的字符串，用于解释函数的功能、参数、返回值等信息，方便调用者清楚函数的具体作用及细节。

- **样例：**

```Python
# 函数2: 计算长方形的面积 -- 长, 宽
def rectangle_area(l, w):
    """
    根据长方形的长度和宽度, 计算长方形的面积
    :param l: 长度
    :param w: 宽度
    :return: 长方形的面积
    """
    area = l * w
    return area

print(rectangle_area(20, 10))
help(rectangle_area)
```

- `:param`：描述函数的参数
- `:return`：描述函数的返回值

- **查看函数说明文档：**
  - 方式一：通过 `help` 函数，例如 `help(rectangle_area)`
  - 方式二：在 PyCharm 中，鼠标悬浮在函数上自动展示（推荐）

![image.png](图片/day04/image%202.png)

好的文档能让你的代码更容易理解、使用和维护。

### 5.5 嵌套调用

- 嵌套调用指在一个函数中又调用了另外一个函数。
- 函数调用遵循栈结构，最后被调用的函数最先返回（LIFO，Last In First Out，后进先出）。

样例：

```Python
# 函数的嵌套调用
def function_a():
    print("a ... before")
    function_b()
    print("a ... after")

def function_b():
    print("b ... before")
    function_c()
    print("b ... after")

def function_c():
    print("c ...")

function_a()

print("函数调用完毕 ~")
```

执行流程：

- 调用 `function_a()` 函数，输出 "a ... before"
- 调用 `function_b()` 函数，输出 "b ... before"
- 调用 `function_c()` 函数，输出 "c ..."
- `function_c()` 执行完毕后，再执行 `function_b()` 的后半部分，输出 "b ... after"
- `function_b()` 执行完毕后，再执行 `function_a()` 的后半部分，输出 "a ... after"
- `function_a()` 执行完毕

![image.png](图片/day04/image%201.png)

### 5.6 案例

1. 定义一个函数：计算传入的字符串中元音字母的个数（元音字母为 aeiouAEIOU）。

```Python
# 案例2: 定义一个函数：计算传入的字符串中元音字母的个数（元音字母为 aeiouAEIOU）。
def count_aeiou(s):
    """
    统计字符串中元音字母的个数
    :param s: 字符串
    :return: 元音字母的个数
    """
    num = 0
    for w in s:
        if w in "aeiouAEIOU":
            num += 1
    return num

print(count_aeiou("Hello Python Hello World OK"))
```

2. 定义一个函数：计算传入的班级学员高考成绩列表中成绩的最高分、最低分、平均分（保留 1 位小数），并返回。

```Python
# 案例3: 定义一个函数：计算传入的班级学员高考成绩列表中成绩的最高分、最低分、平均分(保留1位小数)，并返回。
def calc_score(score_list):
    """
    计算传入的班级学员高考成绩列表中成绩的最高分、最低分、平均分
    :param score_list: 分数列表
    :return: 最高分, 最低分, 平均分
    """
    max_s = max(score_list)
    min_s = min(score_list)
    avg_s = round(sum(score_list) / len(score_list), 1)
    return max_s, min_s, avg_s

s_list = [589, 609, 605, 643, 677, 455, 477, 489, 503]
max_score, min_score, avg_score = calc_score(s_list)
print("最高分: ", max_score)
print("最低分: ", min_score)
print("平均分: ", avg_score)
```
