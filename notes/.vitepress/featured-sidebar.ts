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

    const route = `/${rel.slice(0, -3)}`;
    routes.add(route);
    routes.add(`${route}/`);
  }
}

function getTopRoutes() {
  if (!cache) {
    cache = new Set();
    if (fs.existsSync(ROOT)) scanDir(ROOT, cache);
  }
  return cache;
}

function normalizeLink(link: string) {
  try {
    return decodeURIComponent(link);
  } catch {
    return link;
  }
}

const STAR = '<span class="tk-featured-star" aria-hidden="true" title="精选">✦</span>';

export function markFeaturedSidebar(items: DefaultTheme.SidebarItem[]): DefaultTheme.SidebarItem[] {
  const routes = getTopRoutes();
  const visit = (list: DefaultTheme.SidebarItem[]) => {
    for (const item of list) {
      if (item.link && item.text && routes.has(normalizeLink(item.link)) && !item.text.includes("tk-featured-star")) {
        item.text = `${STAR}${item.text}`;
      }
      if (item.items?.length) visit(item.items);
    }
  };
  visit(items);
  return items;
}
