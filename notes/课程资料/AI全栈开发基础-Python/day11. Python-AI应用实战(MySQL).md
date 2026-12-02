---
title: "day11. Python-AI应用实战(MySQL)"
date: 2026-11-16
categories:
  - "课程资料"
  - "AI全栈开发基础-Python"
tags:
  - "MySQL"
  - "Python"
  - "FastAPI"
  - "Agent"
---

# day11. Python-AI应用实战(MySQL)

## 1. 本节要点

- DML 语句：INSERT 增加、UPDATE 修改、DELETE 删除三类数据操作，掌握基本语法、批量写法与注意事项。
- DQL 语句：SELECT 查询，涵盖基本查询、条件查询、聚合函数、分组查询、排序查询、分页查询。
- 条件查询：比较运算符与逻辑运算符的构建，以及 NULL 值判断、范围查询、模糊查询（LIKE）等用法。
- 分组与聚合：聚合函数做纵向计算，GROUP BY 分组结合 HAVING 过滤，理解 WHERE 与 HAVING 的区别。
- 事务：通过事务保证多步操作的原子性，掌握开启、提交、回滚，并理解 ACID 四大特性。

## 2. DML语句

DML 英文全称是 Data Manipulation Language（数据操作语言），用来对数据库中表的数据记录进行增、删、改操作。

- 添加数据（INSERT）
- 修改数据（UPDATE）
- 删除数据（DELETE）

**数据库表准备：**

```SQL
-- 员工表
create table `employee` (
  `id` int unsigned primary key auto_increment comment '主键',
  `name` varchar(10) not null comment '姓名',
  `gender` tinyint unsigned not null comment '性别, 1:男, 2:女',
  `job` tinyint unsigned comment '职位, 1:班主任, 2:讲师, 3:学工主管, 4:教研主管, 5:咨询师',
  `salary` int unsigned not null comment '薪资',
  `entry_date` date comment '入职日期',
  `create_time` datetime comment '创建时间',
  `update_time` datetime comment '更新时间'
)  comment '员工信息表';
```

### 2.1 增加(insert)

**语法**

- 向指定字段添加数据

```SQL
insert into 表名 (字段名1, 字段名2) values (值1, 值2);
```

- 全部字段添加数据

```SQL
insert into 表名 values (值1, 值2, ...);
```

- 批量添加数据（指定字段）

```SQL
insert into 表名 (字段名1, 字段名2) values (值1, 值2), (值1, 值2);
```

- 批量添加数据（全部字段）

```SQL
insert into 表名 values (值1, 值2, ...), (值1, 值2, ...);
```

**案例演示**

- 案例1：为 employee 表的 name, gender, job, salary 字段插入值

```SQL
-- 1. 为 emp 表的 name, gender, job, salary 字段插入值
insert into employee(name, gender, job, salary) values('张三', 1, 1, 5000);
```

- 案例2：为 employee 表的所有字段插入值

```SQL
-- 2. 为 emp 表的 所有字段插入值
insert into employee(id, name, gender, job, salary, entry_date, create_time, update_time) VALUES (null, '李四', 1, 1, 5000, '2023-01-01', now(), now());
insert into employee values (null, '花千骨', 1, 1, 5800, '2025-01-01', now(), now());
```

**说明**：now() 是 MySQL 数据库中的函数，用来获取当前系统时间。

- 案例3：批量为 emp 表的 name, gender, job, salary 字段插入数据

```SQL
insert into employee(name, gender, job, salary) values
    ('窦燕山', 1, 1, 5000),
    ('霍元甲', 1, 1, 5500),
    ('钟武迪', 1, 1, 6000);
```

**insert 操作的注意事项：**

1. 插入数据时，指定的字段顺序需要与值的顺序是一一对应的。
2. 字符串和日期型数据应该包含在引号中。
3. 插入的数据大小，应该在字段的规定范围内。

### 2.2 修改(update)

**语法**

```SQL
update 表名 set 字段名1 = 值1 , 字段名2 = 值2 , .... [where 条件] ;
```

**案例演示**

- 案例1：将 employee 表 ID 为 1 的员工姓名更新为 '张三丰'，性别更新为男

```SQL
update employee set name = '张三丰', gender = 1, update_time=now() where id = 1;
```

- 案例2：将 employee 表的所有员工入职日期更新为 '2010-01-01'

```SQL
update employee set entry_date='2010-01-01', update_time=now();
```

**注意事项：**

1. 修改语句的条件可以有，也可以没有；如果没有条件，则会修改整张表的所有数据。
2. 在修改数据时，一般需要同时修改公共字段 update_time，将其修改为当前操作时间。

### 2.3 删除(delete)

**语法**

```SQL
delete from 表名  [where  条件] ;
```

**案例演示**

- 案例1：删除 employee 表中 id 为 1 的员工

```SQL
delete from employee where id = 1;
```

- 案例2：删除 employee 表中所有员工

```SQL
delete from employee ;
```

**注意事项：**

- DELETE 语句的条件可以有，也可以没有；如果没有条件，则会删除整张表的所有数据。
- DELETE 语句不能删除某一个字段的值（可以使用 UPDATE，将该字段值置为 NULL 即可）。
- 当进行删除全部数据操作时，会提示询问是否确认删除所有数据，直接点击 Execute 即可。

## 3. DQL语句

### 3.1 介绍

DQL 英文全称是 Data Query Language（数据查询语言），用来查询数据库表中的记录。

查询关键字：**SELECT**

查询操作是所有 SQL 语句当中最为常见，也是最为重要的操作。在一个正常的业务系统中，查询操作的使用频次要远高于增删改操作。打开某个网站或 APP 所看到的展示信息，都是通过从数据库中查询得到的，而在这个查询过程中，还会涉及条件、排序、分页等操作。

![image.png](图片/day11/image%201.png)

### 3.2 语法

DQL 查询语句，语法结构如下：

```SQL
SELECT
        字段列表
FROM
        表名列表
WHERE
        条件列表
GROUP  BY
        分组字段列表
HAVING
        分组后条件列表
ORDER BY
        排序字段列表
LIMIT
        分页参数
```

本节将上述完整语法拆分为以下几个部分学习：

- 基本查询（不带任何条件）
- 条件查询（where）
- 分组查询（group by）
- 排序查询（order by）
- 分页查询（limit）

准备一些测试数据用于查询操作：

```SQL
-- 员工表
create table employee (
  id int unsigned primary key auto_increment comment '主键',
  name varchar(10) not null comment '姓名',
  gender tinyint unsigned not null comment '性别, 1:男, 2:女',
  job tinyint unsigned comment '职位, 1:班主任, 2:讲师, 3:学工主管, 4:教研主管, 5:咨询师',
  salary int unsigned not null comment '薪资',
  entry_date date comment '入职日期',
  create_time datetime comment '创建时间',
  update_time datetime comment '更新时间'
)  comment '员工信息表';

INSERT INTO employee (id, name, gender, job, salary, entry_date, create_time, update_time) VALUES
       (1,'夫子',1,4,30000,'2005-08-19','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (2,'颜瑟',1,3,18000,'2010-03-22','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (3,'君陌',1,2,22000,'2015-09-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (4,'李慢慢',1,2,17000,'2018-12-25','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (5,'叶红鱼',2,2,21000,'2013-07-14','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (6,'柳白',1,2,13000,'2021-04-17','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (7,'余帘',2,2,14500,'2020-10-31','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (8,'宁缺',1,1,6800,'2022-06-11','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (9,'李渔',2,1,4500,'2024-02-28','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (10,'唐小棠',2,1,6000,'2017-05-09','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (11,'陈皮皮',1,1,4700,'2025-01-15','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (12,'桑桑',2,5,8000,'2023-08-08','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (13,'莫山山',2,5,6500,'2020-10-31','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (14,'隆庆',1,5,5500,'2016-09-22','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (15,'夏侯',1,5,7500,'2011-12-12','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (16,'曲妮',2,5,6800,'2024-06-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (17,'何明池',1,5,6200,'2019-03-19','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (18,'陆晨迦',2,5,5800,'2015-09-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (19,'唐王',1,5,6800,'2022-07-07','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (20,'卫光明',1,2,19000,'2009-11-11','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (21,'朝小树',1,2,18500,'2020-05-05','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (22,'夏天',2,1,5500,'2014-08-16','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (23,'钟大俊',1,1,5500,'2015-09-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (24,'柯浩然',2,2,21000,'2023-01-01','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (25,'齐四',1,1,6500,'2018-10-10','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (26,'叶苏',1,5,5200,'2025-03-03','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (27,'七念',2,5,5500,'2015-06-18','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (28,'程立雪',2,5,6000,'2012-09-09','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (29,'观主',1,2,21000,'2007-07-07','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (30,'熊初墨',1,5,7000,'2024-04-04','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (31,'水珠儿',1,2,5000,'2019-09-23','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (32,'徐崇山',1,NULL,13000,'2021-12-25','2026-06-16 16:30:39','2026-06-16 16:30:39'),
       (33,'司徒依兰',2,NULL,22500,'2013-03-21','2026-06-16 16:30:39','2026-06-16 16:30:39');
```

### 3.3 基本查询

在基本查询的 DQL 语句中，不带任何的查询条件。

**语法如下：**

- 查询多个字段

```SQL
select 字段1, 字段2, 字段3 from  表名;
```

- 查询所有字段（通配符）

```SQL
select *  from  表名;
```

- 设置别名

```SQL
select 字段1 [ as 别名1 ] , 字段2 [ as 别名2 ]  from  表名;
```

- 去除重复记录

```SQL
select distinct 字段列表 from  表名;
```

**案例演示：**

- 案例1：查询指定字段 name，entry_date 并返回

```SQL
select name,entry_date from employee;
```

- 案例2：查询返回所有字段

```SQL
select * from employee;
```

星号（\*）代表查询所有字段，在实际开发中尽量少用（不直观、影响效率）。

- 案例3：查询所有员工的 name, entry_date，并起别名（name 的别名为姓名、entry_date 的别名为入职日期）

```SQL
-- 方式1：
select name AS 姓名, entry_date AS 入职日期 from employee;

-- 方式2：别名中有特殊字符时，使用''或""包含
select name AS '姓 名', entry_date AS '入职日期' from employee;

-- 方式3：
select name AS "姓名", entry_date AS "入职日期" from employee;
```

- 案例4：查询已有的员工关联了哪几种职位（不要重复）

```SQL
select distinct job from employee;
```

### 3.4 条件查询

**语法：**

```SQL
select  字段列表  from   表名   where   条件列表 ; -- 条件列表：意味着可以有多个条件
```

学习条件查询就是学习条件的构建方式，而在 SQL 语句当中构造条件的运算符分为两类：

- 比较运算符
- 逻辑运算符

常用的比较运算符如下：

| 运算符                | 说明                                            |
| --------------------- | ----------------------------------------------- |
| =                     | 等于                                            |
| != 或 <>              | 不等于                                          |
| >、>=、<、<=          | 大于、大于等于、小于、小于等于                  |
| between ... and ...   | 在某个范围之间（包含边界）                      |
| in(...)               | 在指定的集合内                                  |
| like                  | 模糊匹配（% 匹配任意多个字符，\_ 匹配单个字符） |
| is null / is not null | 判断是否为 NULL                                 |

常用的逻辑运算符如下：

| 运算符 | 说明                     |
| ------ | ------------------------ |
| and    | 并且（多个条件同时成立） |
| or     | 或者（多个条件任一成立） |
| not    | 非（取反）               |

**案例演示：**

- 案例1：查询姓名为 '莫山山' 的员工

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE name = '莫山山';
```

- 案例2：查询薪资小于等于 5000 的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE salary <= 5000;
```

- 案例3：查询没有分配职位的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE job IS NULL;
```

注意：查询为 NULL 的数据时，不能使用 `= null` 或 `!= null`，需要使用 `is null` 或 `is not null`。

- 案例4：查询有职位的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE job IS NOT NULL;
```

- 案例5：查询职位不是讲师的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE job != 2;
```

- 案例6：查询入职日期在 '2020-01-01'（包含）到 '2025-01-01'（包含）之间的员工信息

```SQL
-- 方式1：
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee
where entry_date >= '2020-01-01' and entry_date <= '2025-01-01';

-- 方式2： between...and
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee
WHERE entry_date BETWEEN '2020-01-01' AND '2025-01-01';
```

- 案例7：查询入职时间在 '2020-01-01'（包含）到 '2025-01-01'（包含）之间且性别为女的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee
WHERE entry_date BETWEEN '2020-01-01' AND '2025-01-01' AND gender = 2;
```

- 案例8：查询职位是 2（讲师）、3（学工主管）、4（教研主管）的员工信息

```SQL
-- 方式1：使用 or 连接多个条件
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee
where job=2 or job=3 or job=4;

-- 方式2：in 关键字
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee
where job in (2,3,4);
```

- 案例9：查询姓名为两个字的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE name LIKE '__';
```

- 案例10：查询姓 '李' 的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE name LIKE '李%';
```

- 案例11：查询姓名中包含 '小' 的员工信息

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee WHERE name LIKE '%小%';
```

### 3.5 聚合函数

之前做的查询都是横向查询，即根据条件一行一行地进行判断；而使用聚合函数查询是纵向查询，它是对一列的值进行计算，然后返回一个结果值（将一列数据作为一个整体，进行纵向计算）。

常用聚合函数：

注意：聚合函数会忽略空值，对 NULL 值不作为统计。

- count：按照列去统计有多少行数据。
  - 在根据指定的列统计的时候，如果这一列中有 NULL 的行，该行不会被统计在其中。
- sum：计算指定列的数值和，如果不是数值类型，那么计算结果为 0。
- max：计算指定列的最大值。
- min：计算指定列的最小值。
- avg：计算指定列的平均值。

**案例演示：**

- 案例1：统计该企业员工数量

```SQL
-- count(字段)
select count(id) from employee ;-- 结果：30
select count(job) from employee ;-- 结果：29 （聚合函数对 NULL 值不做计算）

-- count(常量)
select count(0) from employee ;
select count('A') from employee ;

-- count(*)  推荐此写法（MySQL 底层进行了优化）
select count(*) from employee ;
```

- 案例2：统计该企业员工的平均薪资

```SQL
select avg(salary) from  employee ;
```

- 案例3：统计该企业员工的最低薪资

```SQL
select min(salary) from employee ;
```

- 案例4：统计该企业员工的最高薪资

```SQL
select max(salary) from employee ;
```

- 案例5：统计该企业每月要给员工发放的薪资总额（薪资之和）

```SQL
select sum(salary) from employee ;
```

### 3.6 分组查询

- 分组：按照某一列或者某几列，把相同的数据进行合并输出。
  - 分组其实就是按列进行分类（指定列下相同的数据归为一类），然后可以对分类完的数据进行合并计算。
  - 分组查询通常会使用聚合函数进行计算。

**语法：**

```SQL
select  字段列表  from  表名  [where 条件]  group by 分组字段名  [having 分组后过滤条件];
```

**案例演示：**

- 案例1：根据性别分组，统计男性和女性员工的数量

```SQL
select gender, count(*)
from employee
group by gender; -- 按照 gender 字段进行分组（gender 字段下相同的数据归为一组）
```

- 案例2：查询入职时间在 '2015-01-01'（包含）以前的员工，并对结果根据职位分组，获取员工数量大于等于 2 的职位

```SQL
select job, count(*)
from employee
where entry_date <= '2015-01-01'   -- 分组前条件
group by job                      -- 按照 job 字段分组
having count(*) >= 2;             -- 分组后条件
```

**注意事项：**

- 分组之后，查询的字段一般为聚合函数和分组字段，查询其他字段无任何意义。
- 执行顺序：where > 聚合函数 > having。

**where 与 having 区别（面试题）**

- 执行时机不同：where 是分组之前进行过滤，不满足 where 条件，不参与分组；而 having 是分组之后对结果进行过滤。
- 判断条件不同：where 不能对聚合函数进行判断，而 having 可以。

### 3.7 排查查询

排序在日常开发中是非常常见的一个操作，有升序排序，也有降序排序。

**语法：**

```SQL
select  字段列表
from   表名
[where  条件列表]
[group by  分组字段 ]
order  by  字段1  排序方式1 , 字段2  排序方式2 … ;
```

- 排序方式：
  - ASC：升序（默认值）
  - DESC：降序

**案例演示：**

- 案例1：根据入职时间，对员工进行升序排序

```SQL
select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
order by entry_date ASC; -- 按照 entry_date 字段下的数据进行升序排序

select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
order by  entry_date; -- 默认就是 ASC（升序）
```

注意事项：如果是升序，可以不指定排序方式 ASC。

- 案例2：根据入职时间，对员工进行降序排序

```SQL
select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
order by entry_date DESC; -- 按照 entry_date 字段下的数据进行降序排序
```

- 案例3：根据入职时间对公司的员工进行升序排序，入职时间相同，再按照薪资进行降序排序

```SQL
SELECT id, name, gender, job, salary, entry_date, create_time, update_time FROM employee
ORDER BY entry_date ASC, salary DESC;
```

注意事项：如果是多字段排序，当第一个字段值相同时，才会根据第二个字段进行排序。

### 3.8 分页查询

分页操作在业务系统开发时也是非常常见的一个功能，日常在网站中看到的各种各样的分页条，后台都需要借助于数据库的分页操作。

![image.png](图片/day11/image%202.png)

分页查询语法：

```SQL
select  字段列表  from  表名  limit  起始索引, 查询记录数 ;
```

- 案例1：从起始索引 0 开始查询员工数据，每页展示 5 条记录

```SQL
select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
limit 0 , 5; -- 从索引 0 开始，向后取 5 条记录
```

- 案例2：查询第 1 页员工数据，每页展示 5 条记录

```SQL
select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
limit 5; -- 如果查询的是第 1 页数据，起始索引可以省略，直接简写为：limit 条数
```

- 案例3：查询第 2 页员工数据，每页展示 5 条记录

```SQL
select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
limit 5 , 5; -- 从索引 5 开始，向后取 5 条记录
```

- 案例4：查询第 3 页员工数据，每页展示 5 条记录

```SQL
select id, name, gender, job, salary, entry_date, create_time, update_time
from employee
limit 10 , 5; -- 从索引 10 开始，向后取 5 条记录
```

**注意事项：**

1. 起始索引从 0 开始。计算公式：起始索引 = （查询页码 - 1） \* 每页显示记录数。
2. 分页查询是数据库的方言，不同的数据库有不同的实现，MySQL 中是 LIMIT。
3. 如果查询的是第一页数据，起始索引可以省略，直接简写为 limit 条数。

## 4. 事务

**需求：**给 ID 为 5、6 的员工调薪，薪资在当前薪资基础上增加 2000 元，同时记录员工表的操作日志。日志表的表结构如下：

```SQL
-- 员工操作日志表
  create table employee_log (
    id int unsigned primary key auto_increment comment '主键',
    employee_id int unsigned not null comment '员工ID',
    operation varchar(20) not null comment '操作类型, insert/update/delete',
    note text comment '备注',
    create_time datetime comment '操作时间'
  ) comment '员工操作日志表';
```

此时需要操作两张表，一张是员工表 employee，另一张是员工日志表 employee_log。执行的 SQL 语句如下：

```SQL
-- 给 ID 为 5, 6 的员工调薪，薪资在当前薪资基础上增加 2000 元
update employee set salary = salary + 2000 , update_time = now() where id in (5,6);

-- 同时记录员工表的操作日志
INSERT INTO employee_log(employee_id, operation, note, create_time) VALUES (5, 'update', '涨薪2000元', now());
INSERT INTO employee_log(employee_id, operation, note, create_time) VALUES (6, 'update', '涨薪2000元', now());
```

在这一业务中，需要对数据库进行三次操作：更新两条数据，插入两条数据。如果更新数据成功，但插入操作日志时程序报错，就会发生：ID 为 5 和 6 的员工薪资已调整，但记录日志却失败，造成数据库中数据的不完整、不一致。

要解决这个问题，需要学习数据库中的事务操作。下面介绍数据库事务。

### 4.1 介绍与操作

- **概念：**事务是一组操作的集合，它是一个不可分割的工作单位。事务会把所有的操作作为一个整体一起向系统提交或撤销操作请求，即这些操作要么同时成功，要么同时失败。

以员工涨薪同时记录操作日志的业务为例，这一业务操作中包含两个操作，这两个操作是一个不可分割的工作单位。

```SQL
-- 1. 给 ID 为 5, 6 的员工调薪，薪资在当前薪资基础上增加 2000 元
update employee set salary = salary + 2000 , update_time = now() where id in (5,6);

-- 2. 同时记录员工表的操作日志
INSERT INTO employee_log(employee_id, operation, note, create_time) VALUES (5, 'update', '涨薪2000元', now());
INSERT INTO employee_log(employee_id, operation, note, create_time) VALUES (6, 'update', '涨薪2000元', now());
```

这两个操作，要么同时失败，要么同时成功。

**默认 MySQL 的事务是自动提交的，也就是说，当执行一条 DML 语句，MySQL 会立即隐式地提交事务。**

要让这组操作同时成功或同时失败，需要进行事务控制，具体操作分为三步：

- 开启事务：`start transaction` 或 `begin`
- 执行业务操作
- 提交事务 / 回滚事务：`commit` / `rollback`（所有操作成功执行，则提交；如果有一项失败，则回滚事务）

具体操作如下：

```SQL
-- 开启事务
start transaction ;

-- 给 ID 为 5, 6 的员工调薪，薪资在当前薪资基础上增加 2000 元
update employee set salary = salary + 2000 , update_time = now() where id in (5,6);

-- 同时记录员工表的操作日志
INSERT INTO employee_log(employee_id, operation, note, create_time) VALUES (5, 'update', '涨薪2000元', now());
INSERT INTO employee_log(employee_id, operation, note, create_time) VALUES (6, 'update', '涨薪2000元', now());

-- 提交（全部成功）
commit ;

-- 回滚（有任意一个操作失败）
rollback ;
```

事务管理的场景非常多，比如：

- 银行转账
- 下单扣减库存

### 4.2 四大特性

面试题：事务有哪些特性？

![image.png](图片/day11/image.png)

- 原子性（Atomicity）：事务是不可分割的最小单元，要么全部成功，要么全部失败。
- 一致性（Consistency）：事务完成时，必须使所有的数据都保持一致状态。
- 隔离性（Isolation）：数据库系统提供的隔离机制，保证事务在不受外部并发操作影响的独立环境下运行。
- 持久性（Durability）：事务一旦提交或回滚，它对数据库中的数据的改变就是永久的。

事务的四大特性简称为：ACID

- **原子性（Atomicity）**：原子性是指事务包装的一组 SQL 是一个不可分割的工作单元，事务中的操作要么全部成功，要么全部失败。
- **一致性（Consistency）**：一个事务完成之后数据都必须处于一致性状态。
  - 如果事务成功完成，那么数据库的所有变化将生效。
  - 如果事务执行出现错误，那么数据库的所有变化将会被回滚（撤销），返回到原始状态。
- **隔离性（Isolation）**：多个用户并发访问数据库时，一个用户的事务不能被其他用户的事务干扰，多个并发的事务之间要相互隔离。
  - 一个事务的成功或者失败对于其他的事务是没有影响。
- **持久性（Durability）**：一个事务一旦被提交或回滚，它对数据库的改变将是永久性的，哪怕数据库发生异常，重启之后数据依然存在。
