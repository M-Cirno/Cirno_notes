---
title: "MinerU 401：配置缓存不刷新"
date: 2026-11-21
description: "401 有两层原因——先拿错了签发入口（右上角统一认证体系 vs 导航栏 API 管理），换对 token 后仍报错则是 `settings = Settings()` 模块级实例化导致进程缓存了旧配置，需重启内核。"
categories:
  - "安心保项目"
  - "项目bug记录"
tags:
  - "Python"
  - "认证"
  - "配置"
---

# MinerU 401：拿错了 token 入口，以及配置缓存不刷新

> 类型：bug 记录
> 日期：2026-11-21
> 一句话：401 有两层原因——先拿错了签发入口（右上角统一认证体系 vs 导航栏 API 管理），换对 token 后仍报错则是 `settings = Settings()` 模块级实例化导致进程缓存了旧配置，需重启内核。
> 主技术: MinerU / HTTP 401
> 标签: 401 / A0202 / API token / MinerU / 认证体系
> 记录类型: 项目bug记录
> 项目: hm-insurance

## 现象与背景

跑 `app/rag/Conversion.ipynb` 做条款 PDF 解析，`client.extract(...)` 报 401。token 已经重新生成并写进 `.env`，仍然不行。

```text
HTTPStatusError: Client error '401 Unauthorized' for url
'https://mineru.net/api/v4/file-urls/batch'
```

服务端返回体：

```json
{ "msgCode": "A0202", "msg": "user authenticate failed", "success": false }
```

## 排查过程

按"代码 → 路径 → 格式 → token 值"的顺序逐项排除：

| 排查项            | 结果                                                                                      |
| :---------------- | :---------------------------------------------------------------------------------------- |
| notebook 报错位置 | `mineru/_api.py` → `POST /api/v4/file-urls/batch`，认证头 `Authorization: Bearer <token>` |
| token 来源        | `.env` 的 `MINERU_TOKEN`，文件修改时间刚刚（确实更新过）                                  |
| token 字符        | 40 位，无空格/不可见字符，`Bearer` 格式正确                                               |
| 条款文件路径      | `../../data/raw/kb/...` 从 `app/rag/` 出发正好指向 `agent-service/data/raw/kb`，文件都在  |
| **对照实验**      | 当前 token 与"故意乱写 40 个 a"返回**完全一致**（都是 401 / A0202）                       |

关键一步是对照实验：**如果真 token 和乱写的 token 返回一样，说明服务端认不出这个值**，问题不在代码、路径、请求格式，而在 token 本身。

再查官方错误码表：

- **A0202 = Token 错误**（检查是否正确、Bearer 前缀，或更换新 token）
- A0211 = Token 过期

拿到的是 A0202 而非 A0211，所以不是"过期"，是"这个值无效"。

## 根因

mineru.net 站内有**两个签发凭证的入口**，产出的密钥格式相同（都是 40 位），但属于不同体系：

- 右上角登录进的是「上海人工智能实验室-用户认证体系」，那里创建的是该统一认证体系的密钥，**不能**用于 MinerU 文档解析 API
- 导航栏的 **API / API 管理**页面创建的才是 MinerU API 的 token，`Authorization: Bearer <token>` 只认这个

两者肉眼分辨不出，服务端一验就失败——所以表现为"格式全对但始终 A0202"。

![两个入口签发不同体系的凭证](图片/MinerU两个token入口.svg)

图 1　同域名、同账号体系、同样 40 位格式，但作用域不同

## 正确做法

mineru.net → 顶部导航栏 **API / API 管理** → 创建 Token → 完整复制到 `.env` 的 `MINERU_TOKEN`。

## 第二层：换对了 token 仍然 401

换成正确入口的 token（`sk-` 前缀，51 位）后如果还报 401，问题就不在 token 了。实测验证：

| 检查                                         | 结果                                         |
| :------------------------------------------- | :------------------------------------------- |
| 新 token 直连 `POST /api/v4/file-urls/batch` | **200 OK**，成功返回 batch_id                |
| `.env` 内容                                  | 已是新 token                                 |
| 新开 Python 进程加载 `settings`              | 正确拿到新 token，客户端头为 `Bearer sk-...` |

**根因：`app/core/config.py:113` 的 `settings = Settings()` 是模块级实例化**——进程导入 `app.core.config` 的那一刻就把 `.env` 读进内存。在 Jupyter 里改完 `.env` 再重跑 cell，`settings` 仍是内核中的旧对象，值不会刷新。

**解决：Kernel → Restart 重启内核**，再从头跑 cell；只重跑 cell 无效。

## 快速判断口诀

遇到 401 分两步判断：

1. **先看 `msgCode`**：A0202 是"值不对"，A0211 才是"过期了"。A0202 先确认 token 是否从正确入口拿的。
2. **token 已确认正确还报错**：说明进程缓存了旧配置，**重启内核/进程**即可——不要继续怀疑 token。

## 涉及文件

- `agent-service/app/rag/Conversion.ipynb`（报错现场）
- `agent-service/app/core/config.py:102`（`mineru_token`，alias `MINERU_TOKEN`）
- `agent-service/.env:24`（`MINERU_TOKEN`）
- `agent-service/.venv/Lib/site-packages/mineru/_api.py`（认证头构造）
