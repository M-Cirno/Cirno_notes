import { defineConfig } from "vitepress";
import { teekConfig } from "./teek-config";
import { featuredWritePlugin } from "./plugins/featured-write";

export default defineConfig({
  extends: teekConfig,
  title: "笔记",
  description: "项目笔记与日常学习笔记",
  lang: "zh-CN",
  base: "/Cirno_notes/",
  cleanUrls: true,
  lastUpdated: true,
  rewrites: {
    "@pages/categoriesPage.md": "categories.md",
    "@pages/tagsPage.md": "tags.md",
    "@pages/archivesPage.md": "archives.md",
    "@pages/articleOverviewPage.md": "articleOverview.md",
  },
  head: [
    ["link", { rel: "icon", type: "image/png", sizes: "32x32", href: "/Cirno_notes/baka-32.png" }],
    ["link", { rel: "icon", type: "image/png", sizes: "180x180", href: "/Cirno_notes/baka-round.png" }],
    ["link", { rel: "apple-touch-icon", sizes: "180x180", href: "/Cirno_notes/baka-round.png" }],
  ],
  srcExclude: ["**/存档/**", "**/代码/**", "**/code/**", "**/.workbuddy/**", "**/langgraph-runtime-viz/**"],
  ignoreDeadLinks: [
    /代码|%E4%BB%A3%E7%A0%81/,
    /langgraph-runtime-viz/,
    /%E8%B5%84%E6%96%99|资料/,
    /\.py$|\.csv$|\.json$|\.java$|SKILL$/,
    /存档|%E5%AD%98%E6%A1%A3/,
    /localhost/,
  ],
  markdown: {
    html: false,
    lineNumbers: true,
    image: {
      lazyLoading: true,
    },
    container: {
      tipLabel: "提示",
      warningLabel: "警告",
      dangerLabel: "危险",
      infoLabel: "信息",
      detailsLabel: "详细信息",
    },
    // CommonMark 强调边界规则遇到中文标点会失效，例如 `**输入：**nums`、`文字**，内容**`。
    // 这里按成对的 `**` 识别，只在会失效的一侧补一个空格，不改动任何正文文字与链接。
    config: md => {
      const CJK_PUNCT = /[：:，,。；;！!？?、（）()【】[\]「」『』《》〈〉“”‘’]/;
      const normalizeBold = (content: string) =>
        content
          .split("\n")
          .map(line => {
            if (!line.includes("**") || line.includes("**kwargs") || line.includes("**args") || line.includes("****"))
              return line;

            const runs: number[] = [];
            for (let i = 0; i < line.length - 1; i++) {
              if (line[i] !== "*" || line[i + 1] !== "*") continue;
              const prev = line[i - 1];
              const next = line[i + 2];
              if (prev === "*" || next === "*" || prev === "\\") {
                i++;
                continue;
              }
              runs.push(i);
              i++;
            }

            if (runs.length < 2 || runs.length % 2 !== 0) return line;

            const inserts: number[] = [];
            for (let k = 0; k + 1 < runs.length; k += 2) {
              const open = runs[k];
              const close = runs[k + 1];
              if (!line.slice(open + 2, close).trim()) continue;

              const beforeOpen = line[open - 1];
              const afterOpen = line[open + 2];
              const beforeClose = line[close - 1];
              const afterClose = line[close + 2];

              if (
                afterOpen &&
                CJK_PUNCT.test(afterOpen) &&
                beforeOpen &&
                !/\s/.test(beforeOpen) &&
                !/[\p{P}]/u.test(beforeOpen)
              ) {
                inserts.push(open);
              }
              if (
                beforeClose &&
                /[\p{P}]/u.test(beforeClose) &&
                afterClose &&
                !/\s/.test(afterClose) &&
                !/[\p{P}]/u.test(afterClose)
              ) {
                inserts.push(close + 2);
              }
            }

            if (!inserts.length) return line;

            let result = "";
            let last = 0;
            for (const pos of [...new Set(inserts)].sort((a, b) => a - b)) {
              result += `${line.slice(last, pos)} `;
              last = pos;
            }
            return result + line.slice(last);
          })
          .join("\n");

      md.core.ruler.before("inline", "cjk-bold-boundary", state => {
        for (const token of state.tokens) {
          if (token.type === "inline" && token.content.includes("**")) token.content = normalizeBold(token.content);
        }
      });
    },
  },
  themeConfig: {
    logo: "/baka.jpg",
    siteTitle: "笔记",
    nav: [
      { text: "首页", link: "/" },
      { text: "轻客管家", link: "/轻客管家/", activeMatch: "/轻客管家/" },
      { text: "星海智伴-项目", link: "/星海智伴-项目/", activeMatch: "/星海智伴-项目/" },
      { text: "安心保项目", link: "/hm-insurance/", activeMatch: "/hm-insurance/" },
      { text: "面试题", link: "/面试与算法/", activeMatch: "/面试与算法/" },
      { text: "算法", link: "/算法/00_总览", activeMatch: "/算法/" },
      { text: "Java / Spring", link: "/Java-Spring/", activeMatch: "/Java-Spring/" },
      {
        text: "课程资料",
        activeMatch: "/星海智伴/|/AI智能应用开发-Agent与RAG/|/Java后端开发-轻客管家/|/课程资料/",
        items: [
          { text: "星海智伴", link: "/星海智伴/", activeMatch: "/星海智伴/" },
          { text: "Agent 与 RAG", link: "/AI智能应用开发-Agent与RAG/", activeMatch: "/AI智能应用开发-Agent与RAG/" },
          { text: "Java 后端开发-轻客管家", link: "/Java后端开发-轻客管家/", activeMatch: "/Java后端开发-轻客管家/" },
          { text: "全部课程资料", link: "/课程资料/", activeMatch: "/课程资料/" },
        ],
      },
      {
        text: "索引",
        items: [
          { text: "分类", link: "/categories" },
          { text: "标签", link: "/tags" },
          { text: "归档", link: "/archives" },
          { text: "文章清单", link: "/articleOverview" },
        ],
      },
    ],
    search: {
      provider: "local",
      options: {
        translations: {
          button: { buttonText: "搜索笔记", buttonAriaLabel: "搜索笔记" },
          modal: {
            noResultsText: "没有找到相关结果",
            resetButtonTitle: "清除查询",
            footer: {
              selectText: "选择",
              navigateText: "切换",
              closeText: "关闭",
            },
          },
        },
      },
    },
    outline: {
      label: "本页目录",
      level: [2, 3],
    },
    docFooter: {
      prev: "上一篇",
      next: "下一篇",
    },
    lastUpdated: {
      text: "最后更新",
    },
    returnToTopLabel: "回到顶部",
    sidebarMenuLabel: "菜单",
    darkModeSwitchLabel: "主题",
    lightModeSwitchTitle: "切换到浅色模式",
    darkModeSwitchTitle: "切换到深色模式",
    footer: {
      message: "本站仅供个人学习整理",
      copyright: "Copyright © 2026 个人笔记",
    },
  },
  vite: {
    plugins: [featuredWritePlugin()],
    server: {
      fs: {
        allow: [".", ".."],
      },
    },
  },
});
