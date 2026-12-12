import Teek from "vitepress-theme-teek";
import { defineAsyncComponent, h } from "vue";
import "./styles/home-order.css";
import "./styles/sidebar.css";
import "./styles/prose.css";
import "./styles/brand.css";

function decorateSidebarTitles() {
  if (typeof document === "undefined") return;
  document.querySelectorAll<HTMLElement>(".VPSidebarItem .text").forEach(el => {
    const text = el.textContent?.replace(/✦/g, "").trim();
    if (text && el.title !== text) el.title = text;
  });
}

let observer: MutationObserver | undefined;

const FeaturedToggle = import.meta.env.DEV
  ? defineAsyncComponent(() => import("./components/FeaturedToggle.vue"))
  : null;

const Layout = (props: any) =>
  h(Teek.Layout as any, props, FeaturedToggle ? { "teek-article-share-after": () => h(FeaturedToggle) } : {});

export default {
  extends: Teek,
  Layout,
  enhanceApp(ctx: any) {
    if (!(ctx.app as any).__teekEnhanceApplied) {
      (Teek as any).enhanceApp?.(ctx);
      (ctx.app as any).__teekEnhanceApplied = true;
    }
    if (typeof window === "undefined") return;

    // 星标由服务端侧边栏数据直出（dev 与构建一致），这里只补侧边栏标题提示
    const start = () => {
      decorateSidebarTitles();
      if (observer) return;
      observer = new MutationObserver(() => decorateSidebarTitles());
      observer.observe(document.body, { childList: true, subtree: true });
    };

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", start, { once: true });
    } else {
      start();
    }
  },
};
