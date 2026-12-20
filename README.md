<p align="center">
  <img src="notes/public/baka.jpg" alt="baka" width="200" height="200" style="border-radius: 50%;" />
</p>


# Cirno 笔记站

基于 VitePress 与 Teek 主题构建的个人笔记站，内容覆盖项目实录、面试题、算法、AI 全栈与 Java 后端课程笔记，构建为静态站点后发布到 GitHub Pages。

## 线上地址

https://m-cirno.github.io/Cirno_notes/

站点的 `base` 为 `/Cirno_notes/`，因此本地开发和预览地址也需要带这个前缀。

## 特性

- 本地全文搜索：使用 VitePress 本地搜索，搜索框、无结果提示等文案为中文。
- 自动侧边栏：根据 `notes/` 下的目录和 Markdown 文件生成，忽略图片、资源目录和索引文件。
- 分类入口（仅 `星海智伴-项目` 生效）：该分区的分类目录只有 `index.md`，侧边栏插件生成的分组本身不带链接，`teek-config.ts` 的 `sidebarResolved` 会在构建时扫描这些目录、读 `index.md` 的 `title` 后补上链接。这是针对该分区的显式处理，不是主题通用能力——`星海智伴/` 的章节目录同样只有 `index.md`，仍然点不进去。
- 文章索引：提供分类、标签、归档、文章清单四个独立页面，由 `notes/@pages/` 下的页面经 rewrites 生成。
- 首页卡片：按分类、标签、置顶文章、文档分析排序展示。
- 阅读辅助：字数统计、预计阅读时长、最后更新时间、上一篇/下一篇、二级和三级标题目录、代码行号、图片懒加载、带进度的返回顶部。
- 精选标记：Markdown frontmatter 中设置 `top: true` 后，文章会在侧边栏标题前显示星标；本地开发时页面提供开关，可直接把 `top` 写回源文件。
- 中文排版修正：针对中文标点导致 `**加粗**` 边界失效的情况，在 Markdown 渲染阶段自动补齐必要的空格，不修改正文文字和链接。
- 自动部署：推送到 `main` 分支后，由 GitHub Actions 构建并发布到 GitHub Pages。

## 顶部导航

顶栏按内容线组织，课程类不再各占一项：

| 导航项 | 指向 | 说明 |
| --- | --- | --- |
| 首页 | `/` | 站点首页与分区卡片 |
| 轻客管家、星海智伴-项目、安心保项目 | 各自分区首页 | 项目线，平铺在顶栏 |
| 面试题、算法 | `/面试与算法/`、`/算法/00_总览` | 面试与刷题专题 |
| Java / Spring | `/Java-Spring/` | 跨项目通用的 Java / Spring 原理 |
| 课程资料（下拉） | 星海智伴 → Agent 与 RAG → Java 后端开发-轻客管家 → 全部课程资料 | 课程类统一收进下拉，按课程性质排序，`activeMatch` 覆盖四个分区 |
| 索引（下拉） | 分类、标签、归档、文章清单 | 由 `notes/@pages/` 生成 |

课程类分区（包括已独立成区的 `Agent 与 RAG`）全部收进下拉，顶栏只保留项目线（轻客管家、星海智伴-项目、安心保项目）与通用原理（Java / Spring）等入口。

下拉由 `notes/.vitepress/config.ts` 的 `nav` 配置，`items` 里的项带 `activeMatch`，进入对应分区时下拉与对应项仍高亮。

## 目录结构

```text
.
├─ notes/                              VitePress 站点根目录
│  ├─ .vitepress/
│  │  ├─ config.ts                     站点配置：标题、base、nav、搜索、Markdown 等
│  │  ├─ teek-config.ts                Teek 主题配置
│  │  ├─ featured-sidebar.ts           侧边栏精选星标处理
│  │  ├─ plugins/featured-write.ts     本地开发时的精选开关接口
│  │  └─ theme/                        主题入口、自定义组件与样式
│  ├─ @pages/                          分类、标签、归档、文章清单页面
│  ├─ public/                          静态资源
│  ├─ scripts/                         笔记处理脚本（标题迁移等，手动执行）
│  ├─ index.md                         首页
│  ├─ hm-insurance/                    安心保项目笔记
│  ├─ 轻客管家/                         轻客管家项目的业务与项目剖析
│  ├─ 星海智伴/                         星海智伴课程：讲义、接口文档、扩展文档
│  ├─ 星海智伴-项目/                    星海智伴项目个人记录：业务 / 决策 / bug记录
│  ├─ Java-Spring/                     跨项目通用的 Java / Spring 原理（IOC、AOP、Boot、MyBatis、并发等）
│  ├─ 面试与算法/                       面试题与算法专题
│  ├─ 算法/                            算法知识点与题目清单
│  ├─ AI智能应用开发-Agent与RAG/        Agent、RAG 与 LangGraph 课程
│  ├─ Java后端开发-轻客管家/            Java 后端课程讲义与项目资料
│  ├─ 课程资料/                        课程讲义与资料（含 AI 全栈基础）
│  └─ package.json                     站点子包的脚本与依赖
├─ packages/                           Teek 主题源码，作为 pnpm workspace 包引入
│  ├─ teek/                            主题入口 vitepress-theme-teek
│  ├─ components/                      Vue 组件
│  ├─ composables/                    组合式函数
│  ├─ config/                          主题配置加载与 Vite 插件
│  ├─ helper/                          工具函数
│  ├─ locale/                          国际化文案
│  ├─ markdown/                        Markdown 解析与容器扩展
│  ├─ static/                          静态资源
│  └─ theme-chalk/                     样式
├─ .github/workflows/deploy-notes.yml  GitHub Pages 构建与部署
├─ push-notes.ps1                      提交并推送笔记
├─ start-notes-dev.ps1                 后台启动开发服务器
├─ stop-notes-dev.ps1                  停止开发服务器
├─ package.json                        根脚本与 workspace 依赖
├─ pnpm-workspace.yaml                 workspace 与依赖 catalog
└─ pnpm-lock.yaml                      依赖锁文件
```

`notes/` 下目前约有 300 篇 Markdown。一级栏目按内容线分成三类：课程（`星海智伴/`、`Java后端开发-轻客管家/`、`课程资料/`、`AI智能应用开发-Agent与RAG/`）、项目（`轻客管家/`、`星海智伴-项目/`、`hm-insurance/`）、通用原理（`Java-Spring/`），另有面试与算法专题。

## 快速开始

### 环境要求

- Node.js 24：与 GitHub Actions 中使用的版本一致。
- pnpm 10.7.1：由根 `package.json` 的 `packageManager` 字段锁定。
- 根 `package.json` 的 `preinstall` 脚本使用 `npx only-allow pnpm`，使用 npm 或 yarn 安装会被拒绝。

### 安装依赖

```bash
pnpm install
pnpm stub:helper
```

`pnpm stub:helper` 会把 `packages/helper` 构建到 `dist`。站点依赖该构建产物，首次安装或清理依赖后需要执行。

### 启动开发服务器

```bash
pnpm notes:dev
```

该命令进入 `notes` 子包执行 `vitepress dev --port 5175 --strictPort`，访问：

```text
http://localhost:5175/Cirno_notes/
```

`--strictPort` 表示端口被占用时直接失败，不会自动切换到其他端口。

在 Windows 上也可以使用后台启动脚本：

```powershell
.\start-notes-dev.ps1
.\start-notes-dev.ps1 -Open
```

### 构建

```bash
pnpm notes:build
```

构建产物位于 `notes/.vitepress/dist`。

### 本地预览

```bash
pnpm notes:preview
```

该命令执行 `vitepress preview --port 4175 --strictPort`，访问：

```text
http://localhost:4175/Cirno_notes/
```

## 写作与发布流程

1. 在 `notes/` 对应栏目下新建或编辑 Markdown 文件。
2. 需要出现在首页或索引页的文章，按 Teek 的要求编写 frontmatter；需要标为精选时设置 `top: true`。
3. 运行 `pnpm notes:dev`，在本地确认页面、侧边栏、图片和链接。
4. 运行 `pnpm notes:build`，确认构建通过且产物生成在 `notes/.vitepress/dist`。
5. 提交并推送到 `main` 分支。
6. GitHub Actions 自动构建并部署，部署完成后可在线上地址查看。

也可以在本地开发服务器中直接切换精选状态，开关只注册在开发环境，写回的是当前文章 Markdown 的 frontmatter。

### 自动部署

工作流文件为 `.github/workflows/deploy-notes.yml`，名称为 `Deploy Notes to GitHub Pages`。

- 触发条件：推送到 `main` 分支，或手动执行 `workflow_dispatch`。
- 运行环境：`ubuntu-latest`，Node.js 24，pnpm 10.7.1。
- 构建步骤：检出完整历史（`fetch-depth: 0`）→ 安装依赖（`pnpm install --frozen-lockfile`）→ `pnpm stub:helper` → `pnpm notes:build` → 上传 `notes/.vitepress/dist`。
- 部署步骤：使用 GitHub Pages 官方 Actions 发布上传的产物。
- 并发控制：同一时间只运行一个 `github-pages` 部署任务。

仓库需要在 GitHub 仓库设置中把 Pages 的来源配置为 GitHub Actions。

## 脚本说明

### 根目录 pnpm 脚本

| 命令 | 实际执行 | 说明 |
| --- | --- | --- |
| `pnpm notes:dev` | `pnpm run -C notes dev` | 启动开发服务器，端口 5175 |
| `pnpm notes:build` | `pnpm run -C notes build` | 构建站点到 `notes/.vitepress/dist` |
| `pnpm notes:preview` | `pnpm run -C notes preview` | 预览构建产物，端口 4175 |
| `pnpm stub:helper` | `pnpm --filter @teek/helper run stub` | 构建 helper 包 |
| `pnpm install` | 触发 `preinstall` | 仅允许 pnpm |

### PowerShell 脚本

`start-notes-dev.ps1`：

- 后台启动 `pnpm notes:dev`，不占用当前终端。
- 从 `notes/package.json` 的 `dev` 脚本读取端口，当前为 5175。
- PID 写入 `logs/dev.pid`，输出与错误日志分别写入 `logs/dev.log`、`logs/dev.err.log`。
- 最多等待 60 秒确认端口就绪；超时会输出日志并结束进程树。
- 已在运行时不会重复启动，直接打印访问地址。
- 使用 `-Open` 参数可在启动后打开浏览器。

`stop-notes-dev.ps1`：

- 读取 `logs/dev.pid`，结束整个进程树。
- 不会误杀复用了同一 PID 的其他进程。
- 停止后检查端口是否释放；仍被占用时打印占用进程供确认。

`push-notes.ps1`：

- 只允许在 `main` 分支、且 `origin` 指向 `Cirno_notes` 仓库时运行。
- 推送前确认草稿目录已被 `.gitignore` 忽略，避免把本地草稿推上去。
- 没有改动时直接退出，不产生空提交。
- 对超过 45MB 的文件给出警告，超过 90MB 时拒绝继续。
- 默认提交信息为 `notes: update yyyy-MM-dd HH:mm`，可通过 `-Message` 指定。
- 不使用 `--force`；遇到 non-fast-forward、密钥拦截或网络中断时会给出对应处理提示。

```powershell
.\push-notes.ps1
.\push-notes.ps1 -Message "更新 RAG 笔记"
```

## 技术栈与致谢

| 组件 | 版本或来源 |
| --- | --- |
| VitePress | `^1.6.4`（pnpm catalog） |
| Vue | `^3.5.32` |
| Vite | `^7.3.1` |
| Sass | `^1.99.0` |
| Teek 主题 | `packages/teek`，workspace 包 `vitepress-theme-teek` |
| 包管理器 | pnpm 10.7.1 |
| 部署 | GitHub Actions + GitHub Pages |

站点使用的 Teek 能力包括自动侧边栏、永久链接、Markdown 一级标题处理、文档分析、文章分类/标签/归档、首页卡片和文章分享。相关实现来自 Teek 及其依赖的 VitePress 插件。

感谢 [VitePress](https://vitepress.dev/) 提供静态站点框架，感谢 [Teek](https://vp.teek.top/) 主题及其作者 Teeker 提供的主题与组件。

## 许可

本仓库根目录的 `LICENSE` 为 MIT License，版权归 Teeker，随仓库包含的 Teek 主题源码遵循该许可。

个人笔记内容的著作权归作者所有，仓库未对笔记内容另行声明开源许可。
