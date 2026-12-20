import fs from "node:fs";
import path from "node:path";
import { defineTeekConfig } from "../../packages/config";
import { markFeaturedSidebar } from "./featured-sidebar";

// 构建时的笔记根目录：pnpm notes:build 的 cwd 是 notes/，直接跑根脚本时是仓库根
const NOTES_ROOT = fs.existsSync(path.join(process.cwd(), ".vitepress"))
  ? process.cwd()
  : path.join(process.cwd(), "notes");

export const teekConfig = defineTeekConfig({
  teekHome: true,
  vpHome: true,
  loading: false,
  sidebarTrigger: true,
  banner: {
    enabled: false,
  },
  homeCardSort: ["category", "tag", "topArticle", "docAnalysis"],
  author: { name: "Cirno" },
  post: {
    showCapture: true,
    postStyle: "list",
  },
  articleBanner: {
    enabled: false,
  },
  articleShare: {
    enabled: true,
  },
  codeBlock: {
    // Teek 默认在代码块高度超过 700px 时自动折叠，这里关闭自动折叠，让所有代码块默认完整展开
    collapseHeight: false,
  },
  docAnalysis: {
    createTime: "2026-12-01",
    wordCount: true,
    readingTime: true,
    statistics: {
      provider: "busuanzi",
      siteView: false,
      pageView: false,
    },
  },
  footerInfo: {
    theme: {
      show: false,
    },
    copyright: {
      show: true,
      createYear: 2026,
      suffix: "个人笔记",
    },
  },
  backTop: {
    enabled: true,
    content: "progress",
  },
  vitePlugins: {
    sidebar: true,
    fileContentLoaderIgnore: ["**/存档/**", "**/.workbuddy/**"],
    sidebarOption: {
      initItems: false,
      ignoreIndexMd: true,
      titleFormMd: true,
      sort: true,
      restart: true,
      ignoreWarn: true,
      ignoreList: [
        "图片",
        "配图",
        "image",
        "images",
        "assets",
        "存档",
        "笔记目录重构方案.md",
        /\.assets$/,
        /^\./,
        /\.(svg|png|jpe?g|gif|webp|java)$/,
      ],
      sidebarItemsResolved: items => markFeaturedSidebar(items),
      sidebarResolved: data => {
        if (!Array.isArray(data)) {
          const multi = data as Record<string, any>;
          const butlerItems = multi["/轻客管家/"];
          if (Array.isArray(butlerItems)) {
            multi["/轻客管家/"] = [{ text: "轻客管家", collapsed: false, items: butlerItems }];
          }
          const hmItems = multi["/hm-insurance/"];
          if (Array.isArray(hmItems)) {
            multi["/hm-insurance/"] = [{ text: "安心保项目", collapsed: false, items: hmItems }];
          }
          const agentItems = multi["/AI智能应用开发-Agent与RAG/"];
          if (Array.isArray(agentItems)) {
            multi["/AI智能应用开发-Agent与RAG/"] = [
              { text: "Agent 与 RAG", collapsed: false, items: agentItems },
            ];
          }
          // 星海智伴-项目的分类目录只有 index.md，侧边栏插件生成的分组不带 link，
          // 会表现为「有空分组但点不进去」。这里构建时扫磁盘，按「目录名」和「index 的 title」
          // 两张映射给分组补 link：改目录名、改 title、加 H1 都不需要再回来改代码。
          // 只对该分区生效；扫不到目录就跳过，不影响其它分区。
          const projItems = multi["/星海智伴-项目/"];
          const projRoot = path.join(NOTES_ROOT, "星海智伴-项目");
          if (Array.isArray(projItems) && fs.existsSync(projRoot)) {
            const indexLink = new Map<string, string>();
            for (const entry of fs.readdirSync(projRoot, { withFileTypes: true })) {
              if (!entry.isDirectory()) continue;
              const indexFile = path.join(projRoot, entry.name, "index.md");
              if (!fs.existsSync(indexFile)) continue;
              const href = `/星海智伴-项目/${entry.name}/`;
              indexLink.set(entry.name, href);
              const frontmatter = fs.readFileSync(indexFile, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---/);
              const title = frontmatter?.[1].match(/^title:\s*(.+?)\s*$/m)?.[1].replace(/^["\x27]|["\x27]$/g, "");
              if (title) indexLink.set(title, href);
            }
            const attachIndexLink = (list: any[]) => {
              for (const item of list) {
                if (!item || typeof item.text !== "string") continue;
                const plainText = item.text.replace(/<span class="tk-featured-star"[\s\S]*?<\/span>/g, "");
                const href = indexLink.get(plainText);
                if (href && !item.link) item.link = href;
                if (Array.isArray(item.items) && item.items.length) attachIndexLink(item.items);
              }
            };
            attachIndexLink(projItems);
          }
        }
        return data;
      },
    },
    permalink: true,
    mdH1: true,
    docAnalysis: true,
    autoFrontmatter: false,
  },
});
