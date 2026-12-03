import { defineTeekConfig } from "../../packages/config";
import { markFeaturedSidebar } from "./featured-sidebar";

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
