---
title: "day07. Python-面向对象"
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

# day07. Python-面向对象

## 1. 本节要点

- 用面向对象思想实现社区图书馆图书管理系统：会员登录、借书、还书、查看借阅。
- 类设计：`Book`、`Member`（抽象基类）及其子类 `NormalMember`、`VIPMember`、`LibrarySystem`。
- 抽象类（`abc.ABC` + `@abstractmethod`）可强制子类实现指定方法，把错误提前到开发阶段。
- 异常处理用 `try...except`，可匹配多种异常，异常会在函数调用链中层层上抛，用 `Exception` 兜底。
- 文件操作分三步：打开、读写、关闭；优先用 `with` 上下文管理器自动释放资源。
- JSON 的序列化（`json.dump`）与反序列化（`json.load`）可将数据写入文件，提升程序可维护性。

## 2. 面向对象案例：图书管理系统

### 2.1 需求

某社区图书馆需要开发一个简单的图书管理系统，支持会员登录、图书借阅、图书归还等功能。系统中有两种类型的会员：普通会员和 VIP 会员，借书权限不同。你需要用面向对象编程的思想，设计并实现这个图书管理系统。

**核心功能：**

- 会员登录：会员通过账号和密码登录系统。
- 借书：会员可以借阅库存中有余量的图书，输入图书编号后即可借阅（借阅前先展示所有图书信息）。
- 还书：会员可以归还已借阅的图书，输入图书编号后即可归还（还书前先展示当前已借阅的图书信息）。
- 查看我的借阅：展示当前会员已借阅的图书列表，展示书籍编号、书名。
- 退出系统。

**借阅规则：**

- 普通会员最多可借 3 本。
- VIP 会员最多可借 `6 + VIP等级` 本（VIP 等级默认为 1）。

**注意：**

- 登录成功（卡号和密码均正确）后，才可以访问系统。
- 图书库存不足，或当前会员借书数量达到上限时，不能再借新书。

**测试数据：**

```python
books = [
   {"book_id": "1001", "title": "Python 教程", "author": "Python", "total_num": 5},
   {"book_id": "1002", "title": "C++ 教程", "author": "C++", "total_num": 3},
   {"book_id": "1003", "title": "Java 教程", "author": "Java", "total_num": 2},
   {"book_id": "1004", "title": "C 教程", "author": "C", "total_num": 1},
   {"book_id": "1005", "title": "JavaScript 教程", "author": "JavaScript", "total_num": 4}
]

members = [
   {"member_id": "N001", "name": "张三", "password": "668001"},
   {"member_id": "N002", "name": "李四", "password": "668002"},
   {"member_id": "N003", "name": "王五", "password": "668003"},
   {"member_id": "V001", "name": "赵六", "password": "669001", "vip_level": 1},
   {"member_id": "V002", "name": "孙七", "password": "669002", "vip_level": 2},
   {"member_id": "V003", "name": "周八", "password": "669003", "vip_level": 3},
   {"member_id": "V004", "name": "吴九", "password": "669004", "vip_level": 4}
]
```

### 2.2 分析

拿到需求后，先分析系统涉及哪些数据模型（类），再考虑类中有哪些数据、哪些方法。

- **借阅、归还都按图书编号操作**，查看借阅时还要展示图书信息，因此需要一个图书类 `Book`。
- **借书前需要先登录**，不同会员（普通 / VIP）的借书数量限制不同。可以把会员的共有属性和方法统一放到父类 `Member` 中，再声明两个子类：`NormalMember`（普通会员）和 `VipMember`（VIP 会员），从而简化代码。
- 还需要一个图书管理系统类 `LibrarySystem`，把登录、借书、还书、查看借阅等功能都作为它的方法。

### 2.3 实现

#### 2.3.1 书籍类 `Book`

```python
"""基于面向对象的编程思想完成如下系统开发
- 需求：某社区图书馆需要开发一个简单的图书管理系统。系统需要支持会员登录、图书借阅、图书归还等功能。系统中有两种类型的会员：普通会员和VIP会员，他们的借书权限不同。你需要使用面向对象编程的思想，设计并实现这个图书管理系统。
  - 核心功能：
    - 会员登录：会员通过账号和密码登录系统
    - 借书：会员可以借阅库存中有余量的图书，输入图书的编号后，就可以借阅图书 (借阅前, 先将所有图书信息展示出来)
    - 还书：会员可以归还借阅的图书，输入图书编号后，就可以归还该图书 (还书前, 先将当前已借阅的图书信息展示出来)
    - 查看我的借阅：展示当前会员已经借阅的图书列表，展示出书籍的编号、书名
  - 借阅规则：
    - 普通会员最多可借3本
    - VIP会员最多可借 6+VIP等级 本 （VIP等级，默认为1）
  - 注意：
    - 登录成功（卡号和密码均正确）后，才可以访问该系统
    - 图书库存不足，或当前会员借书数量达到最大借书数量，不能再借新书
"""

# 书籍类
class Book:
    def __init__(self, book_id, title, author, total_num):
        self.book_id = book_id      # 书籍编号
        self.title = title          # 书籍标题
        self.author = author        # 作者
        self.total_num = total_num  # 总数量
        self.__available_num = total_num    # 可用数量

    def decrease_stock(self): # 借阅书籍时, 扣减库存
        if self.__available_num > 0:
            self.__available_num -= 1
            return True
        return False

    def increase_stock(self): # 归还书籍时, 增加库存
        self.__available_num += 1

    def get_available_num(self): # 获取可用数量
        return self.__available_num
```

#### 2.3.2 会员类 `Member` 及其子类

```python
# 会员类
class Member:
    def __init__(self, member_id, name, password):
        self.member_id = member_id      # 会员卡号
        self.name = name                # 会员姓名
        self.__password = password      # 会员密码
        self.__borrowed_books = []      # 借阅书籍列表

    def get_password(self):
        return self.__password

    def get_borrowed_books(self):
        return self.__borrowed_books

    # 获取会员最大借阅数量(需要在子类中实现)
    def get_max_books(self) -> int:
        pass

    def borrow_book(self, book: Book):  # 借阅书籍
        # 判断当前会员借阅数量是否达到最大限制
        if len(self.__borrowed_books) >= self.get_max_books():
            print("借阅失败，您的借阅数量已达到最大限制！")
            return False

        # 判断书籍是否可借阅
        if book.decrease_stock():
            self.__borrowed_books.append(book)
            print(f"{self.name} 已成功借阅图书 {book.title}")
            return True
        else:
            print(f"借阅失败，图书 {book.title} 已被借完！")
            return False

    def return_book(self, book: Book): # 归还书籍
        # 判断当前会员是否借阅了该书籍
        if book in self.__borrowed_books:
            # 还书
            book.increase_stock()
            self.__borrowed_books.remove(book)
            print(f"{self.name} 已成功归还图书 {book.title}")
        else:
            print(f"归还失败，您没有借阅图书 {book.title}")


# 普通会员类
class NormalMember(Member):
    def get_max_books(self) -> int:
        return 3

# VIP会员类
class VIPMember(Member):
    def __init__(self, member_id, name, password, vip_level):
        super().__init__(member_id, name, password)
        self.vip_level = vip_level          # 会员等级

    def get_max_books(self) -> int:
        return 6 + self.vip_level
```

#### 2.3.3 图书管理系统 `LibrarySystem`

```python
# 图书馆管理系统
class LibrarySystem:
    def __init__(self):
        self.books = {
            "1001": Book("1001", "《Python 教程》", "王林", 5),
            "1002": Book("1002", "《C++ 教程》", "李慕婉", 3),
            "1003": Book("1003", "《Java 教程》", "莫厉海", 2),
            "1004": Book("1004", "《C 教程》", "三毛", 1),
            "1005": Book("1005", "《JavaScript 教程》", "张三", 4)
        }
        self.members = {
            "N001": NormalMember("N001", "张三", "668001"),
            "N002": NormalMember("N002", "李四", "668002"),
            "N003": NormalMember("N003", "王五", "668003"),
            "V001": VIPMember("V001", "赵六", "669001", 1),
            "V002": VIPMember("V002", "孙七", "669002", 2),
            "V003": VIPMember("V003", "周八", "669003", 3),
            "V004": VIPMember("V004", "吴九", "669004", 4)
        }
        self.current_member: Member|None = None     # 当前登录会员


    def login(self):    # 登录
        while True:
            print("\n【登录】")
            member_id = input("请输入会员卡号: ")
            password = input("请输入会员密码: ")

            # 判断会员卡号是否存在
            if member_id not in self.members:
                print("登录失败，会员卡号不存在！")
                continue

            # 判断密码是否正确
            member = self.members[member_id]
            if member.get_password() == password:
                print(f"登录成功, 欢迎您, {member.name}")
                self.current_member = member
                return True
            else:
                print("登录失败，密码错误！")
                continue

    def handle_borrow_book(self):  # 借阅图书
        # 1. 展示出当前图书馆的图书列表
        for book in self.books.values():
            print(f"编号: {book.book_id}, 标题: {book.title}, 作者: {book.author}, 总数: {book.total_num}, 可用: {book.get_available_num()}")

        # 2. 获取用户输入的图书编号, 执行借书操作
        book_id = input("请输入要借阅的图书编号: ")
        if book_id not in self.books:
            print("借阅失败，图书编号不存在！")
            return
        self.current_member.borrow_book(self.books[book_id])

    def handle_return_book(self):  # 归还图书
        # 1. 展示出当前会员的借阅列表
        borrowed_books = self.current_member.get_borrowed_books()
        print("【已经借阅的图书列表:】")
        for book in borrowed_books:
            print(f"编号: {book.book_id}, 标题: {book.title}")

        # 2. 获取用户输入的图书编号, 执行还书操作
        book_id = input("请输入图书的编号: ")
        for book in borrow_books:
            if book.book_id == book_id:  # 如果借阅过这本书 , 还书
                self.current_member.return_book(book)
                print("还书成功~")
                return

        print("您输入的编号有误!")


    def show_borrowed_books(self):  # 查看借阅
        borrowed_books = self.current_member.get_borrowed_books()
        if len(borrowed_books) > 0:
            print("【已经借阅的图书列表:】")
            for book in borrowed_books:
                print(f"编号: {book.book_id}, 标题: {book.title}")
        else:
            print("您没有借阅任何图书！")


    def run(self):  # 运行系统
        if self.login():
            while True:
                print("\n1. 借阅图书")
                print("2. 归还图书")
                print("3. 查看借阅")
                print("4. 退出系统")

                choice = input("请选择操作(1-4): ")
                match choice:
                    case "1":
                        self.handle_borrow_book()
                    case "2":
                        self.handle_return_book()
                    case "3":
                        self.show_borrowed_books()
                    case "4":
                        print("退出系统, Bye Bye ~")
                        break
                    case _:
                        print("无效的选项，请重新选择！")


if __name__ == "__main__":
    library_system = LibrarySystem()
    library_system.run()
```

代码实现完毕后，运行项目测试，验证所有功能是否正常。

![image.png](图片/day07/image%205.png)

### 2.4 抽象类优化

图书管理系统的功能已经基本实现，测试也能通过。回看会员类 `Member` 及其子类 `NormalMember`、`VipMember`：`Member` 中有一个 `get_max_books` 方法用于获取会员最大借阅数量，这个方法在 `Member` 中并不需要真正实现，而必须在子类中实现。但代码层面没有加任何约束，即使子类不实现它，创建子类对象时也不会报错。

若要强制要求子类必须实现该方法，可以借助 Python 提供的抽象类与抽象方法。

- **抽象类**是一种不能被实例化的模板类，里面可以有抽象方法（只有声明、没有实现的方法），子类必须重写（实现）所有的抽象方法才可使用。
- 核心作用：
  - 强制规范：规定子类必须实现哪些方法。
  - 统一接口：让所有子类保持相同的调用方式。
  - 使用抽象类后，忘记实现方法就无法创建对象，把错误提前到开发阶段发现。

可以把抽象类理解为一张蓝图或合同模板，它规定了子类必须完成的工作（抽象方法）。但它本身不完整，不能被直接用来创建对象，只有子类实现了抽象方法后，才可以创建子类对象。

Python 没有专门的 `abstract` 关键字，而是用 **`abc`** 模块（Abstract Base Classes）实现。使用抽象类的两个核心：

- **`ABC`**：抽象类的父类。
- **`@abstractmethod`**：Python 装饰器，标记抽象方法（直接将其加在方法上即可）。

```python
# 从python核心库abc中引入 ABC 这个抽象类的父类, 以及 abstractmethod 装饰器
from abc import ABC, abstractmethod


# 抽象类: 是一种只能被继承, 不能被直接实例化的类, 作用就是规定子类必须要实现哪些方法, 强制子类必须遵守统一的代码规范
# Python中的抽象类, 需要继承 abc 模块中的ABC类 ---> ABC: Abstract Base Class
# 会员类
class Member(ABC):
    def __init__(self, member_id, name, password):
        self.member_id = member_id      # 会员卡号
        self.name = name                # 会员姓名
        self.__password = password      # 会员密码
        self.__borrowed_books = []      # 借阅书籍列表

    def borrow_book(self, book: Book):  # 借阅书籍
        # 判断当前会员借阅数量是否达到最大限制
        if len(self.__borrowed_books) >= self.get_max_books():
            print("借阅失败，您的借阅数量已达到最大限制！")
            return False

        # 判断书籍是否可借阅
        if book.decrease_stock():
            self.__borrowed_books.append(book)
            print(f"{self.name} 已成功借阅图书 {book.title}")
            return True
        else:
            print(f"借阅失败，图书 {book.title} 已被借完！")
            return False

    def return_book(self, book: Book): # 归还书籍
        # 判断当前会员是否借阅了该书籍
        if book in self.__borrowed_books:
            # 还书
            book.increase_stock()
            self.__borrowed_books.remove(book)
            print(f"{self.name} 已成功归还图书 {book.title}")
        else:
            print(f"归还失败，您没有借阅图书 {book.title}")

    def get_password(self):
        return self.__password

    def get_borrowed_books(self):
        return self.__borrowed_books

    # 获取会员最大借阅数量(需要在子类中实现)
    @abstractmethod # 标识抽象方法
    def get_max_books(self) -> int:
        pass



# 普通会员类
class NormalMember(Member):
    def get_max_books(self) -> int:
        return 3

# VIP会员类
class VIPMember(Member):
    def __init__(self, member_id, name, password, vip_level):
        super().__init__(member_id, name, password)
        self.vip_level = vip_level          # 会员等级

    def get_max_books(self) -> int:
        return 6 + self.vip_level
```

再次测试会发现：由于 `Member` 是抽象类，不完整，无法创建 `Member` 类对象；而如果子类继承了 `Member` 却没有重写其中的抽象方法，子类也无法实例化。这样就从代码层面做了强制性约束——一旦子类继承 `Member`，就必须实现 `Member` 中的抽象方法，使代码更严谨、更规范。

## 3. 异常

### 3.1 介绍

再次测试会发现，某些情况下程序运行会报错、整个程序崩溃，后续代码无法执行：

![image.png](图片/day07/image%203.png)

- **异常**：程序运行过程中出现的错误，它会中断程序的正常执行流程。
- 作用：
  - 保证数据、逻辑的正确性，避免程序执行混乱。
  - 在开发阶段尽量发现更多问题，尽早解决，保障程序正常执行。

**样例：**

```python
total = 20000
num = input("请输入取款金额: ")

print(f"您的银行卡余额为: {total - int(num)}")
print("请取出您的银行卡, 欢迎您下次光临")
```

运行测试效果：

![image.png](图片/day07/image%202.png)

例如，期望用户输入的取款金额是一个数字；如果输入数字，会没问题，将 `num` 字符串转为 `int` 类型。但如果输入的是 `ABC` 这样的非数字，转为 `int` 类型时程序就会报错，出现异常。（因此，异常正是为了保证数据的正确性。）

> 提示：异常不是坏东西，而是编写健壮程序的重要工具。

如果程序运行过程中出现异常且未做处理，程序就会中断执行，导致后续代码无法执行。因此，一段健壮的程序需要在出现异常后对其进行处理。

### 3.2 异常处理

#### 3.2.1 基础：try...except

处理异常并不是让异常消失，而是需要将异常捕获到，然后根据捕获到的异常的情况，按照自己的处理方式，处理完异常后程序继续执行（编写程序时做好预案，出现异常后按预案处理）。

**捕获异常语法：**

```python
try:
    可能出现异常的业务代码1
    可能出现异常的业务代码2
    ...
except [异常类型 as 变量名]:
    出现异常时的预案
```

**样例：**

```python
try:
    total = 20000

    num1 = input("请输入您的第一笔汇款金额: ")
    print(f"汇款成功, 您的银行卡余额为: {total - int(num1)}")

    num2 = input("请输入您的第二笔汇款金额: ")
    print(f"汇款成功, 您的银行卡余额为: {total - int(num2)}")

    need_detail = input("需要为您打印汇款明细吗(Y / N) ? : ")
    if need_detail == "Y":
        print("您的汇款明细如下:")
        print(f"第一笔: {num1}, 第二笔: {num2}")
except ValueError:
    print("对不起, 输入错误, 取款金额必须为整数数字!")
```

程序正常运行时，`except` 代码块不会运行。一旦运行出现错误，就会执行 `except` 中的异常处理逻辑，给用户提示对应的错误信息。

```python
try:
    total = 20000

    num1 = input("请输入您的第一笔汇款金额: ")
    print(f"汇款成功, 您的银行卡余额为: {total - int(num1)}")

    num2 = input("请输入您的第二笔汇款金额: ")
    print(f"汇款成功, 您的银行卡余额为: {total - int(num2)}")

    need_detail = input("需要为您打印汇款明细吗(Y / N) ? : ")
    if need_detail == "Y":
        print("您的汇款明细如下:")
        print(f"第一笔: {num1}, 第二笔: {num2}")
except ValueError as e:
    print(f"对不起, 输入错误, 取款金额必须为整数数字! {e}")
```

如果需要获取捕获到的异常信息，可以在 `as` 后给异常起别名，然后读取异常信息。

#### 3.2.2 进阶：捕获多种异常

一套异常捕获代码可以捕获多种不同类型的异常。如果捕获了多种异常，程序出现异常后会从上往下匹配，直到找到能处理该异常的 `except` 代码块；如果全部都匹配不到，异常就会直接抛出并报错。

**语法：**

```python
try:
    可能出现异常的业务代码1
    可能出现异常的业务代码2
    ...
except [异常类型1 as 变量名]:
    出现异常1时的预案
except [异常类型2 as 变量名]:
    出现异常2时的预案
except [异常类型3 as 变量名]:
    出现异常3时的预案
except [异常类型4 as 变量名]:
    出现异常4时的预案
...
```

**案例：**

```python
try:
    total = 20000

    num1 = input("请输入您的第一笔汇款金额: ")
    print(f"汇款成功, 您的银行卡余额为: {total - int(num1)}")

    num2 = input("请输入您的第二笔汇款金额: ")
    print(f"汇款成功, 您的银行卡余额为: {total - int(num2)}")

    need_detail = input("需要为您打印汇款明细吗(Y / N) ? : ")
    if need_detail == "Y":
        print("您的汇款明细如下:")
        print(f"第一笔: {num1}, 第二笔: {num2}")
except ValueError as e:
    print(f"对不起, 输入错误, 取款金额必须为整数数字! {e}")
except TypeError as e:
    print(f"对不起, 类型错误, 请检查您的输入! {e}")
except Exception as e:
    print(f"对不起, 程序异常, 请联系管理员处理! {e}")

print("请取出您的银行卡, 欢迎您下次光临")
```

如果 `try` 代码块中的代码运行出现异常，会从上往下匹配：先匹配 `ValueError`，匹配上就执行对应 `except` 逻辑；没匹配上继续往下匹配 `TypeError`；否则继续往下。最后一个 `except` 捕获的是 `Exception`，它是常见错误的父类，前面的都没匹配上时由它兜底。

**Python 中的异常体系结构如下：**

官方文档：https://docs.python.org/zh-cn/3.14/library/exceptions.html

![image.png](图片/day07/image.png)

### 3.3 异常传递

异常传递就是异常在函数调用中层层上报的过程，直到有人处理它，或程序崩溃。

**演示：**

```python
def fun1():
    print("fun1 ... running ...")
    fun2()

def fun2():
    print("fun2 ... running ...")
    fun3()

def fun3():
    print("fun3 ... running ...")
    print(my_color)

if __name__ == '__main__':
    fun1()
```

![image.png](图片/day07/image%201.png)

程序运行时调用 `fun1`，`fun1` 中调用 `fun2`，`fun2` 中调用 `fun3`。如果 `fun3` 的函数体逻辑运行出现异常且未被捕获处理，异常会顺着调用链路一层一层往上抛（`fun3` → `fun2` → `fun1` → 入口）。

### 3.4 案例优化（入口捕获异常）

学习异常处理后，再来优化案例程序。由于 `LibrarySystem` 的 `run` 方法是系统运行的入口，最简单的方案是在入口处捕获所有异常，给出用户提示即可。

```python
# ................ 省略 ..................

    def run(self):  # 运行系统
        if self.login():
            while True:
                print("\n1. 借阅图书")
                print("2. 归还图书")
                print("3. 查看借阅")
                print("4. 退出系统")

                choice = input("请选择操作(1-4): ")
                try:
                    match choice:
                        case "1":
                            self.borrow_book()
                        case "2":
                            self.return_book()
                        case "3":
                            self.show_borrowed_books()
                        case "4":
                            print("退出系统, Bye Bye ~")
                            break
                        case _:
                            print("无效的选项，请重新选择！")
                except Exception as e:
                    print(f"程序异常，请练习管理员处理！ 错误信息: {e}")

if __name__ == '__main__':
    ls = LibrarySystem()
    ls.run()
```

## 4. 文件操作

### 4.1 入门程序（读 / 写文件）

图书管理系统中涉及的图书信息、会员信息，在开发时是直接写在 Python 代码里的。功能可以实现、流程可以跑通，但如果后续有新的书籍、新的会员加入，就需要修改 Python 代码，比较繁琐，也不利于项目后期维护。

对于项目开发中涉及的数据，可以通过文件存储起来；后续有变更时直接操作文件即可，无需修改 Python 代码。

日常操作电脑上的文件，基本分为三步：打开、读/写、关闭。在程序中操作文件也是类似的三步：打开、读/写、关闭。

**读文件**

读取 `resources` 目录下的 `望庐山瀑布.txt` 文件：

```python
# 读文件
# 1. 打开文件
f = open("resources/望庐山瀑布.txt", "r", encoding="utf-8")

# 2. 读取文件内容
# content = f.read() # 读取所有内容
# print(content)

content_list = f.readlines() # 读取所有行
for line in content_list:
    print(line.strip())

# 3. 关闭文件
f.close()
```

- **"r"**：操作模式，`r` 代表 read，表示读文件。
- **encoding**：文件的编码。
- **编码**：将字符（文字、数字、符号）转换为计算机能够存储和处理的数字代码的规则系统，如 ASCII、GBK、UTF-8。
  - ASCII：最简单的西文编码方案，针对数字、字母、常见符号编码，无法对中文、韩文、日文等编码。
  - GBK：中国制定的汉字字符集编码标准，兼容 ASCII，但无法对韩文、日文编码。
  - **UTF-8**：目前互联网上最通用的字符编码标准，兼容 ASCII、全球通用，是现代软件、网络和存储中最正确、最推荐的字符编码。

**写文件**

把《静夜思》写入 `resources` 目录下的 `静夜思.txt` 文件：

```python
# 写文件
# 1. 打开文件
f = open("resources/静夜思.txt", "w", encoding="utf-8")

# 2. 写入文件内容
f.write("静夜思(李白)\n\n")
f.write("窗前明月光，\n")
f.write("疑是地上霜。\n")
f.write("举头望明月，\n")
f.write("低头思故乡。\n")

# 3. 关闭文件
f.close()
```

> 注意：如果操作完文件未调用 `close` 关闭，同时程序没有停止运行，那么这个文件将一直被 Python 程序占用，无法操作。

### 4.2 释放资源

![image.png](图片/day07/image%204.png)

如果操作文件过程中代码运行出现了异常，后面的代码无法继续执行，关闭文件的代码也就无法运行，文件没有被正确关闭，将一直被该 Python 程序占用，无法操作。有两种方案可以解决这个问题。

**方案一：`try ... finally ...`【繁琐】**

```python
# 写文件
# 1. 打开文件
f = open("resources/静夜思.txt", "w", encoding="utf-8")

try:
    # 2. 写入文件内容
    f.write("静夜思(李白)\n\n")
    f.write("窗前明月光，\n")
    i = 1 / 0
    f.write("疑是地上霜。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")
finally:
    # 3. 关闭文件
    print("关闭文件")
    f.close()
```

`try...finally` 是一种异常处理结构，其中的 `finally` 子句用于定义 **无论是否发生异常都会被执行** 的清理 / 资源释放代码。（`finally` 代码块必须跟在 `try` 之后，不能单独出现。）

**方案二：`with` 上下文管理器【推荐】**

`with` 上下文管理器是 Python 中用于资源管理的语法糖，能够自动处理资源的获取和释放，确保即使在发生异常的情况下，资源也能被正确清理。

**语法：**

```python
with 表达式 [as 变量]:
    代码块

# 可以同时管理多个资源
with 表达式1 as 变量1, 表达式2 as 变量2:
    代码块
```

**样例：**

```python
# 写文件
# 1. 打开文件
with open("resources/静夜思.txt", "w", encoding="utf-8") as f:
    # 2. 写入文件内容
    f.write("静夜思(李白)\n\n")
    f.write("窗前明月光，\n")
    f.write("疑是地上霜。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")
```

> 语法糖：编程语言中让代码写起来更简洁、更易读，但并没有增加新功能的便捷写法。（例如 `+=`、`-= `、推导式都是语法糖。）

### 4.3 操作详解

前面两小节学习了文件操作的基础知识和具体步骤，这一小节详细介绍两个操作细节：文件路径的写法、操作模式。

#### 4.3.1 路径写法

文件路径写法主要分为两类：

- **相对路径**：从当前文件所在目录开始查找 **【推荐】**
  - `.` ：当前目录 → `./resources/望庐山瀑布.txt`，`./` 可以省略。
  - `..`：上一级目录 → `../第2章/file/寻隐者不遇.txt` → `../../第2章/file/寻隐者不遇.txt`。

```python
# 读取文件
with open("resources/望庐山瀑布.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)


# 写文件
# a: append, 追加内容; w: write, 覆盖内容; ----> 文件不存在, 则创建文件;
with open("resources/静夜思.txt", "a", encoding="utf-8") as f:
    f.write("静夜思(李白)\n\n")
    f.write("窗前明月光，\n")
    f.write("疑是地上霜。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")
```

- **绝对路径**：从文件系统根目录开始查找，即文件位置的完整路径（注意：反斜杠在字符串中表示转义字符，如 `\n`、`\t`）。
  - 方式一：`D:\\Python-Project\\py_project01\\第3章\\resources\\望庐山瀑布.txt`
  - 方式二：`D:/Python-Project/py_project01/第3章/resources/望庐山瀑布.txt`

```python
# 读取文件
with open("D:\\Python-Project\\py_project01\\第3章\\resources\\望庐山瀑布.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)


# 写文件
# a: append, 追加内容; w: write, 覆盖内容; ----> 文件不存在, 则创建文件;
with open("D:/Python-Project/py_project01/第3章/resources/望庐山瀑布.txt", "a", encoding="utf-8") as f:
    f.write("静夜思(李白)\n\n")
    f.write("窗前明月光，\n")
    f.write("疑是地上霜。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")
```

> 提示：项目开发中推荐使用相对路径写法，可移植性更好、路径简洁、易于阅读。

#### 4.3.2 操作模式

文件操作模式常见有三种：

- **`r`**：只读方式打开文件，指针放在文件开头。（默认模式）
- **`w`**：只写入模式，从头编辑，原有内容会被删除；文件不存在则创建新文件。
- **`a`**：追加模式，新内容会被追加在原有内容之后；文件不存在则创建新文件。

```python
# 读取文件
# r: 只读的方式打开文件，指针放在文件的开头
with open("resources/望庐山瀑布.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)


# 写文件
# w: write, 写入模式, 从文件开头开始写入, 原有内容将会被删除; ----> 文件不存在, 则创建文件;
with open("resources/静夜思.txt", "w", encoding="utf-8") as f:
    f.write("静夜思(李白)\n\n")
    f.write("窗前明月光，\n")
    f.write("疑是地上霜。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")

# 写文件
# a: append, 追加模式, 新内容会被追加在原有内容之后; ----> 文件不存在, 则创建文件;
with open("resources/静夜思.txt", "a", encoding="utf-8") as f:
    f.write("静夜思(李白)\n\n")
    f.write("窗前明月光，\n")
    f.write("疑是地上霜。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")
```

### 4.4 JSON 操作

JSON 是软件开发中最常用的数据交换格式。为了简化 JSON 数据的处理，Python 标准库提供了处理 JSON 数据的核心模块 `json`。可以基于 `json` 模块提供的两个函数，完成 JSON 数据的序列化（将字典 `dict` 对象转为 JSON 格式字符串，存入文件）和反序列化（将文件中的 JSON 格式字符串转为字典 `dict` 对象）。

![image.png](图片/day07/image%206.png)

**序列化操作（`json.dump(..)`）：**

```python
import json

# 定义字典对象user
user = {
    "name": "涛哥",
    "age": 18,
    "gender": "男",
    "hobby": ["reading", "swimming"]
}

# 将user对象写入json数据文件
with open("resources/user.json", "w", encoding="utf-8") as f:
    json.dump(user, f, ensure_ascii=False, indent=2)
```

- `ensure_ascii`：默认为 `True`，确保所有输出的数据都是 ASCII 编码（非 ASCII 码会进行转义）；`False` 则非 ASCII 码保留原样输出。
- `indent`：在输出的 JSON 数据中添加缩进（格式化）。

**反序列化操作（`json.load(..)`）：**

```python
import json

# 读取json数据文件
with open("resources/user.json", "r", encoding="utf-8") as f:
    user = json.load(f)
    print(user)
    print(type(user))
```

### 4.5 案例优化（数据持久化）

文件操作的核心内容讲解完毕后，回到案例中优化程序：将图书管理系统的图书信息、会员信息直接记录在文件中，增强程序的扩展性和可维护性。

**1）将资料中提供的图书信息文件 `books.json` 与会员信息文件 `members.json` 复制到项目的 `data` 目录下。**

![image.png](图片/day07/image%207.png)

**2）在图书管理系统 `LibrarySystem` 初始化时，从文件中加载书籍列表和会员列表。**

```python
from abc import ABC, abstractmethod
import json

# 书籍类
class Book:
    def __init__(self, book_id, title, author, total_num):
        self.book_id = book_id      # 书籍编号
        self.title = title          # 书籍标题
        self.author = author        # 作者
        self.total_num = total_num  # 总数量
        self.__available_num = total_num    # 可用数量

    def borrow_book(self): # 借阅书籍
        if self.__available_num > 0:
            self.__available_num -= 1
            return True
        return False

    def return_book(self): # 归还书籍
        self.__available_num += 1

    def get_available_num(self): # 获取可用数量
        return self.__available_num



# 抽象类: 是一种只能被继承, 不能被直接实例化的类, 作用就是规定子类必须要实现哪些方法, 强制子类必须遵守统一的代码规范
# Python中的抽象类, 需要继承 abc 模块中的ABC类 ---> ABC: Abstract Base Class
# 会员类
class Member(ABC):
    def __init__(self, member_id, name, password):
        self.member_id = member_id      # 会员卡号
        self.name = name                # 会员姓名
        self.__password = password      # 会员密码
        self.__borrowed_books = []      # 借阅书籍列表

    def borrow_book(self, book: Book):  # 借阅书籍
        # 判断当前会员借阅数量是否达到最大限制
        if len(self.__borrowed_books) >= self.get_max_books():
            print("借阅失败，您的借阅数量已达到最大限制！")
            return False

        # 判断书籍是否可借阅
        if book.borrow_book():
            self.__borrowed_books.append(book)
            print(f"{self.name} 已成功借阅图书 {book.title}")
            return True
        else:
            print(f"借阅失败，图书 {book.title} 已被借完！")
            return False

    def return_book(self, book: Book): # 归还书籍
        # 判断当前会员是否借阅了该书籍
        if book in self.__borrowed_books:
            # 还书
            book.return_book()
            self.__borrowed_books.remove(book)
            print(f"{self.name} 已成功归还图书 {book.title}")
        else:
            print(f"归还失败，您没有借阅图书 {book.title}")

    def get_password(self):
        return self.__password

    def get_borrowed_books(self):
        return self.__borrowed_books

    # 获取会员最大借阅数量(需要在子类中实现)
    @abstractmethod
    def get_max_books(self) -> int:
        pass



# 普通会员类
class NormalMember(Member):
    def get_max_books(self) -> int:
        return 3

# VIP会员类
class VIPMember(Member):
    def __init__(self, member_id, name, password, vip_level):
        super().__init__(member_id, name, password)
        self.vip_level = vip_level          # 会员等级

    def get_max_books(self) -> int:
        return 6 + self.vip_level



# 图书馆管理系统
class LibrarySystem:
    def __init__(self):
        self.books = {}     # 所有书籍
        self.members = {}   # 所有会员
        self.current_member: Member | None = None # 当前登录会员对象

        # 1. 读取所有书籍数据 data/books.json, 保存到 self.books
        with open("data/books.json", "r", encoding="utf-8") as f:
            book_list = json.load(f)
            for b in book_list: # b 为字典 {"编号": "AI001","标题": "LangChain入门与实践","作者": "李智慧","数量": 8}
                self.books[b['编号']] = Book(b['编号'], b['标题'], b['作者'], b['数量'])
            print("所有书籍数据加载完毕 ~")

        # 2. 读取所有会员数据 data/members.json, 保存到 self.members
        with open("data/members.json", "r", encoding="utf-8") as f:
            member_list = json.load(f)
            for m in member_list: # m 为字典   {"id": "V001", "name": "王林", "password": "666888", "level": 6},
                if m['id'].startswith("N"): # 普通会员
                    self.members[m['id']] = NormalMember(m['id'], m['name'], m['password'])
                elif m['id'].startswith("V"):   # VIP会员
                    self.members[m['id']] = VipMember(m['id'], m['name'], m['password'], m['level'])
            print("所有会员数据加载完毕 ~")


    def login(self):    # 登录
        while True:
            print("\n【登录】")
            member_id = input("请输入会员卡号: ")
            password = input("请输入会员密码: ")

            # 判断会员卡号是否存在
            if member_id not in self.members:
                print("登录失败，会员卡号不存在！")
                continue

            # 判断密码是否正确
            member = self.members[member_id]
            if member.get_password() == password:
                print(f"登录成功, 欢迎您, {member.name}")
                self.current_member = member
                return True
            else:
                print("登录失败，密码错误！")
                continue

    def borrow_book(self):  # 借阅图书
        # 1. 展示出当前图书馆的图书列表
        for book in self.books.values():
            print(f"编号: {book.book_id}, 标题: {book.title}, 作者: {book.author}, 总数: {book.total_num}, 可用: {book.get_available_num()}")

        # 2. 获取用户输入的图书编号, 执行借书操作
        book_id = input("请输入要借阅的图书编号: ")
        if book_id not in self.books:
            print("借阅失败，图书编号不存在！")
            return
        self.current_member.borrow_book(self.books[book_id])

    def return_book(self):  # 归还图书
        # 1. 展示出当前会员的借阅列表
        borrowed_books = self.current_member.get_borrowed_books()
        print("【已经借阅的图书列表:】")
        for book in borrowed_books:
            print(f"编号: {book.book_id}, 标题: {book.title}")

        # 2. 获取用户输入的图书编号, 执行还书操作
        book_id = input("请输入要归还的图书编号: ")
        if book_id not in self.books:
            print("还书失败，图书编号不存在！")
            return
        self.current_member.return_book(self.books[book_id])


    def show_borrowed_books(self):  # 查看借阅
        borrowed_books = self.current_member.get_borrowed_books()
        if len(borrowed_books) > 0:
            print("【已经借阅的图书列表:】")
            for book in borrowed_books:
                print(f"编号: {book.book_id}, 标题: {book.title}")
        else:
            print("您没有借阅任何图书！")


    def run(self):  # 运行系统
        if self.login():
            while True:
                print("\n1. 借阅图书")
                print("2. 归还图书")
                print("3. 查看借阅")
                print("4. 退出系统")

                choice = input("请选择操作(1-4): ")
                match choice:
                    case "1":
                        self.borrow_book()
                    case "2":
                        self.return_book()
                    case "3":
                        self.show_borrowed_books()
                    case "4":
                        print("退出系统, Bye Bye ~")
                        break
                    case _:
                        print("无效的选项，请重新选择！")


if __name__ == '__main__':
    ls = LibrarySystem()
    ls.run()
```
