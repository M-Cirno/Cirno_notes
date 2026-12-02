import Teek from "vitepress-theme-teek";
import { defineAsyncComponent, h } from "vue";
import "./styles/home-order.css";
import "./styles/sidebar.css";
import "./styles/prose.css";
import "./styles/brand.css";

const STAR_CLASS = "tk-featured-star";
const FEATURED_CHANGE_EVENT = "tk-featured-change";

let featuredRoutes = new Set<string>();
let featuredReady = false;
let siteBase = "/";
let featuredSetup = false;
let pendingSync = false;

function normalizeRoute(value: string) {
  let route = value;
  try {
    route = decodeURIComponent(route);
  } catch {
    // 保留原值，交给后续匹配
  }
  route = route.split("#")[0].split("?")[0];
  if (route.length > 1) route = route.replace(/\/+$/, "");
  return route;
}

function toRoutePath(value: string) {
  let pathname = value;
  try {
    pathname = new URL(value, window.location.href).pathname;
  } catch {
    // href 本身可能已经是路径
  }
  if (siteBase !== "/" && pathname.startsWith(siteBase)) pathname = pathname.slice(siteBase.length) || "/";
  return normalizeRoute(pathname);
}

function syncFeaturedStars() {
  if (typeof document === "undefined" || !featuredReady) return;

  document.querySelectorAll<HTMLAnchorElement>(".VPSidebarItem .link").forEach(link => {
    const href = link.getAttribute("href");
    const text = link.querySelector<HTMLElement>(".text");
    if (!href || !text) return;

    const active = featuredRoutes.has(toRoutePath(href));
    const existing = text.querySelector<HTMLElement>(`.${STAR_CLASS}`);

    if (active && !existing) {
      const star = document.createElement("span");
      star.className = STAR_CLASS;
      star.setAttribute("aria-hidden", "true");
      star.title = "精选";
      star.textContent = "✦";
      text.prepend(star);
    } else if (!active && existing) {
      existing.remove();
    }
  });
}

function scheduleFeaturedSync() {
  if (typeof window === "undefined" || pendingSync) return;
  pendingSync = true;
  window.requestAnimationFrame(() => {
    pendingSync = false;
    syncFeaturedStars();
  });
}

function setFeaturedRoutes(routes: string[]) {
  featuredRoutes = new Set(routes.map(normalizeRoute));
  featuredReady = true;
  scheduleFeaturedSync();
}

async function refreshFeaturedRoutes() {
  try {
    const path = siteBase === "/" ? "" : siteBase;
    const response = await fetch(`${path}/__featured?all=1`, { cache: "no-store" });
    if (!response.ok) return;
    const data = await response.json();
    if (Array.isArray(data?.routes)) setFeaturedRoutes(data.routes);
  } catch {
    // 仅用于开发环境刷新数据，失败时继续使用构建期注入的数据
  }
}

function setupFeaturedSidebar(siteData: any) {
  if (typeof window === "undefined" || featuredSetup) return;
  featuredSetup = true;

  siteBase = siteData?.value?.site?.base || "/";
  if (siteBase.length > 1) siteBase = siteBase.replace(/\/+$/, "");

  const allPosts = siteData?.value?.theme?.posts?.allPosts;
  if (Array.isArray(allPosts)) {
    setFeaturedRoutes(
      allPosts
        .filter((post: any) => post?.frontmatter?.top === true && typeof post.url === "string")
        .map((post: any) => post.url)
    );
  }

  window.addEventListener(FEATURED_CHANGE_EVENT, event => {
    const detail = (event as CustomEvent<{ route?: string; featured?: boolean }>).detail;
    if (!detail || typeof detail.route !== "string") return;

    const route = normalizeRoute(detail.route);
    if (detail.featured) featuredRoutes.add(route);
    else featuredRoutes.delete(route);
    featuredReady = true;
    scheduleFeaturedSync();
  });

  if (import.meta.env.DEV) refreshFeaturedRoutes();
}

function decorateSidebarTitles() {
  if (typeof document === "undefined") return;
  document.querySelectorAll<HTMLElement>(".VPSidebarItem .text").forEach(el => {
    const text = el.textContent?.trim();
    if (text && !el.title) el.title = text;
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

    setupFeaturedSidebar(ctx.siteData);

    const start = () => {
      decorateSidebarTitles();
      syncFeaturedStars();
      if (observer) return;
      observer = new MutationObserver(() => {
        decorateSidebarTitles();
        scheduleFeaturedSync();
      });
      observer.observe(document.body, { childList: true, subtree: true });
    };

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", start, { once: true });
    } else {
      start();
    }
  },
};
