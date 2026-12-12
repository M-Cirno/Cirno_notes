import fs from "node:fs";
import path from "node:path";
import type { DefaultTheme } from "vitepress";

const ROOT = fs.existsSync(path.join(process.cwd(), ".vitepress")) ? process.cwd() : path.join(process.cwd(), "notes");

let cache: Set<string> | undefined;

function scanDir(dir: string, routes: Set<string>) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (["node_modules", ".vitepress", "public", "@pages"].includes(entry.name)) continue;
      scanDir(full, routes);
      continue;
    }
    if (!entry.name.endsWith(".md")) continue;
    const rel = path.relative(ROOT, full).replace(/\\/g, "/");
    const raw = fs.readFileSync(full, "utf8");
    const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!fm || !/^top:\s*true\s*$/m.test(fm[1])) continue;

    routes.add(`/${rel.slice(0, -3)}`);
  }
}

function getTopRoutes() {
  if (!cache) {
    cache = new Set();
    if (fs.existsSync(ROOT)) scanDir(ROOT, cache);
  }
  return cache;
}

const STAR = '<span class="tk-featured-star" aria-hidden="true" title="精选">✦</span>';
const STAR_RE = /<span class="tk-featured-star"[^>]*>[\s\S]*?<\/span>/g;

export function normalizeRoute(value: string) {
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

function toRouteSet(routes: Iterable<string>) {
  const set = new Set<string>();
  for (const route of routes) set.add(normalizeRoute(route));
  return set;
}

/**
 * 按路由集合渲染侧边栏星标（幂等：先剥离旧星标，再按需追加）
 */
export function applyFeaturedStars(items: DefaultTheme.SidebarItem[], routes: Set<string>) {
  const visit = (list: DefaultTheme.SidebarItem[]) => {
    for (const item of list) {
      if (typeof item.text === "string") {
        const plain = item.text.replace(STAR_RE, "");
        const next = item.link && routes.has(normalizeRoute(item.link)) ? `${STAR}${plain}` : plain;
        if (next !== item.text) item.text = next;
      }
      if (item.items?.length) visit(item.items);
    }
  };
  visit(items);
  return items;
}

// 记录 sidebarResolved 产出的侧边栏数组，dev 下写文件后据此就地更新
const registeredSidebarItems: DefaultTheme.SidebarItem[][] = [];

export function markFeaturedSidebar(items: DefaultTheme.SidebarItem[]) {
  if (!registeredSidebarItems.includes(items)) registeredSidebarItems.push(items);
  return applyFeaturedStars(items, toRouteSet(getTopRoutes()));
}

/**
 * 使用最新扫描结果更新所有已注册的侧边栏数据
 */
export function applyFeaturedStarsToSidebar(routes: Iterable<string>) {
  const set = toRouteSet(routes);
  for (const items of registeredSidebarItems) applyFeaturedStars(items, set);
  return registeredSidebarItems.length;
}
