---
title: "pydantic-settings 配置"
date: 2026-11-17
description: "`model_config` 只存规则不读文件；`Field(alias=...)` 只声明匹配键名；真正读数据发生在 `BaseSettings.__init__` 调用源对象的 `__call__`。"
categories:
  - "安心保项目"
  - "项目设计讨论"
tags:
  - "Python"
  - "配置"
  - "集合"
---

# pydantic-settings 配置加载机制

> 类型：设计细节讨论
> 日期：2026-11-17
> 一句话：`model_config` 只存规则不读文件；`Field(alias=...)` 只声明匹配键名；真正读数据发生在 `BaseSettings.__init__` 调用源对象的 `__call__`。
> 主技术: Pydantic v2
> 标签: pydantic-settings / BaseSettings / Field / model_config / 配置
> 记录类型: 项目设计讨论
> 项目: hm-insurance
> 链: C01-02
> 来源: `agent-service/app/core/config.md`，2026-11-17 整理进笔记站统一维护

围绕 `app/core/config.py` 的配置体系，容易混淆的是三件事：谁读 `.env`、`model_config` 和 `Field` 到底做了什么、真正读数据发生在哪一步。

## 一、继承结构：谁读 `.env`，谁不读

```
EnvSettings (BaseSettings)          ← 定义 model_config（env_file）
   ├── AppSettings                  ← 继承，读 .env
   ├── DatabaseSettings             ← 继承，读 .env
   ├── LLMSettings                  ← 继承，读 .env
   └── LoggingSettings              ← 继承，读 .env

Settings (BaseSettings)             ← 纯聚合，自己不读
   ├── app     = default_factory=AppSettings
   ├── db      = default_factory=DatabaseSettings
   ├── llm     = default_factory=LLMSettings
   └── logging = default_factory=LoggingSettings
```

- `Settings` **不读** `.env`，它只是容器。
- 真正读 `.env` 的，是它内部 4 个子配置各自的实例化过程。
- `model_config` 是**类属性，会被子类继承**，所以子类能读到。

## 二、model_config 只存规则，不读文件

```python
model_config = SettingsConfigDict(
    env_file=(APP_ROOT / ".env",),   # 去哪找
    env_file_encoding="utf-8",       # 怎么解码
    extra="ignore",                  # 多余的键怎么办
)
```

- 执行这一句时**不会打开任何文件**，只是把规则存进类属性。
- 真正读取推迟到 `BaseSettings` 子类**实例化时**（惰性）。
- `SettingsConfigDict` 是 **`TypedDict`**，运行时产出的是**普通 `dict`**；它的价值是 IDE 补全与 mypy 检查，不是「必须实例化的配置对象」，也**没有子类语义**。

**名字只能叫 `model_config`**，不能改名：Pydantic v2 规定此名，v2.7 起是保留名，再当字段名会报错；子类要改配置，必须用 `model_config = ...` 覆盖。

## 三、Field 只声明键名，真正读的是源对象

`Field()` 是 Pydantic 用来**自定义字段行为、附加元数据**的工具。它本身**不读取任何数据**，只声明这个字段「长什么样、怎么被对待」。

```python
name: str = Field(alias="APP_NAME")
```

含义是：字段叫 `name`，但**去源里匹配的键名是 `APP_NAME`**。读取动作不由 `Field` 执行，而发生在 `BaseSettings` 实例化时，由源对象完成。

### 常用参数

| 参数                  | 作用                             | 在 settings 场景中的实际意义                                                                                                         |
| :-------------------- | :------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------- |
| `alias`               | 验证和序列化时使用的**替代名称** | 指定去 `.env` / 环境变量里匹配哪个 key。不写时按字段名匹配；显式 alias **大小写敏感**，且**不叠加 `env_prefix`**                     |
| `default`             | 字段的**默认值**                 | 源里找不到 key 时的回退值。**在 `BaseSettings` 中默认值默认会被校验**（与普通 `BaseModel` 不同），可用 `validate_default=False` 关闭 |
| `default_factory`     | 无参可调用对象，延迟生成默认值   | 与 `default` 互斥。适合默认值需动态计算的场景，如 `lambda: uuid4().hex`                                                              |
| `description`         | 字段的文字描述                   | 纯元数据，**不影响取值逻辑**。用于文档生成与 IDE 提示                                                                                |
| `validation_alias`    | **仅用于验证阶段**的别名         | 只想改变「读取时匹配的 key」而不影响序列化输出名时，比 `alias` 更精确                                                                |
| `serialization_alias` | **仅用于序列化阶段**的别名       | 控制 `model_dump(by_alias=True)` 的输出键名，不影响读取                                                                              |

### 两个 settings 专属的注意点

1. **`default` 在 `BaseSettings` 中默认会被校验。** 普通 `BaseModel` 不校验默认值，`BaseSettings` 会。若默认值类型与字段类型不符会直接报错；不想校验时设 `validate_default=False`。
2. **`alias` 是「为单个字段指定不同环境变量名」的官方方式。** 它直接决定源对象在 `.env` 或 `os.environ` 中查找的键名。

### 真正读数据的链路

```
BaseSettings.__init__
   │
   ├── _settings_init_sources        ← ① 建源对象 + 排序（还没读值）
   │      ├── InitSettingsSource      （显式传参）
   │      ├── EnvSettingsSource       （os.environ）
   │      ├── DotEnvSettingsSource    （.env 文件）
   │      └── settings_customise_sources 决定优先级
   │
   ├── _settings_build_values        ← ② 依次调各源 __call__（此刻才真正读）
   │      └── 源对象自己读 os.environ / .env，按 alias 匹配，深度合并
   │
   └── BaseModel.__init__            ← ③ 最终赋值 + 校验
```

三处要点：

- **`BaseSettings` 是调度者，不是读取者。** 它把字段元信息（含 `alias`、`default`）、`model_config`、显式参数交给源对象；源对象在自己的 `__call__` 里读取与匹配。
- **不是「逐层调构造」**：`EnvSettings` / `AppSettings` 都没定义 `__init__`，`AppSettings()` 按 MRO **直接**进 `BaseSettings.__init__`。
- 默认优先级：**显式传参 > 环境变量 > `.env` 文件 > 字段默认值**。

## 四、收束与项目里的关联

三句话概括：

1. **`model_config`**：固定名，继承生效，只存规则，不读文件。
2. **`SettingsConfigDict`**：`TypedDict`，运行时是 `dict`，不是类实例。
3. **`Field(alias=...)`**：声明匹配键名，不负责读；真正读取发生在 `BaseSettings.__init__` → `_settings_build_values` → 源对象 `__call__`。

这三件事在项目里串起三条判断：

- 《依赖注入与分层设计》用「import 有无副作用」判断业务层是否被污染，其中一条依据就是 `config.py:59` 顶层 `Settings()` 会在导入时校验无默认值的密钥——本篇解释了为什么实例化才触发校验。
- 配置对象在模块顶层实例化，属于**应用级**资源；与 `get_session()` 的**请求级** Session、`app.state.agent` 的**应用级**单例，构成本项目的三层生命周期。
- `config` 属于 `core` 包、处在依赖图最底层，正因为「导入即校验」这个副作用，它绝不能反向 import 业务包——整套切分依据见 [分包与依赖方向](../决策/0010-分包与依赖方向.md)。

| 文件                                  | 作用                                         |
| :------------------------------------ | :------------------------------------------- |
| `agent-service/app/core/config.py`    | `EnvSettings`、`Settings` 及四个子配置的定义 |
| `agent-service/app/core/config.md`    | 本篇的原始笔记（源码目录内）                 |
| `agent-service/app/main.py`           | 顶层读取 `settings` 配置应用、日志、服务地址 |
| `agent-service/app/infra/database.py` | 读取 `settings.db.*` 建引擎与连接池          |
