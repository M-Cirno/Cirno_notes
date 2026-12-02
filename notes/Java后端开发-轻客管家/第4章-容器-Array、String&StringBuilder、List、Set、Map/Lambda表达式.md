---
title: "Lambda表达式"
date: 2026-12-01
categories:
  - "课程资料"
  - "Java后端开发-轻客管家"
tags:
  - "Java"
  - "函数式编程"
  - "集合"
  - "字符串"
---

# Lambda表达式

第一种：

```Java
List<Movie> movies = new ArrayList<>();
        movies.add(new Movie("《肖生克的救赎》", 9.7, "罗宾斯"));
        movies.add(new Movie("《霸王别姬》", 9.6, "张国荣、张丰毅"));
        movies.add(new Movie("《阿甘正传》", 9.5, "汤姆.汉克斯"));

movies.forEach(new Consumer<String>() {
    @Override
    public void accept(String s) {
        System.out.println(s);
    }
});
```

foreach源码：

```Java
public interface Iterable<T> {
    // 抽象方法：返回迭代器，老版本就有
    Iterator<T> iterator();

    // ✅ Java8新增 默认方法 forEach
    default void forEach(Consumer<? super T> action) {
        Objects.requireNonNull(action); // 判断传入动作不能为null
        for (T t : this) { // 内部底层依然用增强for循环遍历
            action.accept(t); // 每拿到一个元素，执行accept
        }
    }
}
```

关键点：

- 入参：Consumer action

Consumer是什么？

`java.util.function.Consumer<T>`，Java8 函数式接口

```Java
@FunctionalInterface
public interface Consumer<T> {
    // 唯一抽象方法：接收一个参数，无返回值
    void accept(T t);
}
```

- `@FunctionalInterface`：函数式接口，只有**一个抽象方法**，可以用 Lambda 表达式简写。

- 作用：“消费” 一个元素，拿元素做事情，**没有返回结果**

Java8 规定：**只有一个抽象方法的接口 = 函数式接口，可以用 Lambda 表达式简化，不用写完整匿名内部类**。

![image.png](图片/ch04-Lambda表达式/image%201.png)

简写：

```Bash
set.forEach(s -> {
    System.out.println(s);
});
```

甚至可以：

```Bash
set.forEach(s -> System.out.println(s));
```

两个入参的情况，比如遍历map的时候：

![image.png](图片/ch04-Lambda表达式/image.png)

```Java
map.forEach((key, value) -> {
    System.out.println("key:" + key + ",value:" + value);
});
```

甚至可以：

```Java
private static void test3(HashMap<String, String> map) {
    map.forEach((key, value) ->  System.out.println("key:" + key + ",value:" + value));
}
```
