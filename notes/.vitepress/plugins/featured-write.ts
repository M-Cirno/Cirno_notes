import fs from "node:fs/promises";
import path from "node:path";
import { applyFeaturedStarsToSidebar } from "../featured-sidebar";

const MAX_BODY = 4096;
const SITE_DATA_ID = "/@siteData";

function send(res: any, status: number, payload: Record<string, unknown>) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.end(JSON.stringify(payload));
}

function editFrontmatter(raw: string, featured: boolean) {
  const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!fm) return null;

  const eol = raw.includes("\r\n") ? "\r\n" : "\n";
  let lines = fm[1].split(/\r?\n/);
  const isTop = (line: string) => /^\s*top\s*:/.test(line);
  const topIndex = lines.findIndex(isTop);

  if (featured) {
    if (topIndex >= 0) {
      lines[topIndex] = lines[topIndex].replace(/^(\s*)top\s*:.*$/, "$1top: true");
      lines = lines.filter((line, index) => index === topIndex || !isTop(line));
    } else {
      let insertAt = lines.length;
      while (insertAt > 0 && lines[insertAt - 1].trim() === "") insertAt--;
      lines.splice(insertAt, 0, "top: true");
    }
  } else {
    if (topIndex < 0) return { raw, changed: false };
    lines = lines.filter(line => !isTop(line));
  }

  const next = `---${eol}${lines.join(eol)}${eol}---${raw.slice(fm[0].length)}`;
  return { raw: next, changed: next !== raw };
}

function httpError(status: number, message: string) {
  const error: any = new Error(message);
  error.status = status;
  return error;
}

async function resolveTarget(root: string, payload: any) {
  let rel = "";
  let file = "";

  if (typeof payload?.path === "string") {
    rel = payload.path.replace(/\\/g, "/");
    if (!rel.endsWith(".md") || rel.startsWith("/") || rel.split("/").includes("..")) {
      throw httpError(400, "只允许 notes 内容根下的 .md 文件");
    }
    if (/^(\.vitepress|node_modules|public|@pages)\//.test(rel)) {
      throw httpError(403, "该路径不允许修改");
    }
    file = path.resolve(root, rel);
  } else if (typeof payload?.route === "string") {
    let route = payload.route.split("?")[0];
    try {
      route = decodeURIComponent(route);
    } catch {
      throw httpError(400, "文章路径不合法");
    }
    route = route.replace(/\/+$/, "");
    if (!route.startsWith("/") || route === "/" || route.split("/").includes("..")) {
      throw httpError(400, "只允许 notes 内容根下的文章页");
    }
    if (/^\/(\.vitepress|node_modules|public|@pages)(\/|$)/.test(route)) {
      throw httpError(403, "该路径不允许修改");
    }

    const base = route.replace(/^\/+/, "");
    const candidates = [`${base}.md`, `${base}/index.md`];
    for (const candidate of candidates) {
      const next = path.resolve(root, candidate);
      if (next === root || next.startsWith(root + path.sep)) {
        try {
          await fs.access(next);
          rel = candidate;
          file = next;
          break;
        } catch {
          // try next candidate
        }
      }
    }
    if (!file) throw httpError(404, "没有找到当前文章对应的 .md 文件");
  } else {
    throw httpError(400, "缺少文章路径");
  }

  if (file !== root && !file.startsWith(root + path.sep)) {
    throw httpError(403, "路径越界");
  }

  try {
    const realRoot = await fs.realpath(root);
    const realFile = await fs.realpath(file);
    if (realFile !== realRoot && !realFile.startsWith(realRoot + path.sep)) {
      throw httpError(403, "路径越界");
    }
    return { rel, file: realFile };
  } catch (error: any) {
    if (error?.status) throw error;
    if (error?.code === "ENOENT") throw httpError(404, "文章文件不存在");
    throw error;
  }
}

async function readFeatured(file: string) {
  const raw = await fs.readFile(file, "utf8");
  const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  return !!fm && /^top:\s*true\s*$/m.test(fm[1]);
}

async function collectTopRoutes(root: string) {
  const routes: string[] = [];
  const walk = async (dir: string) => {
    for (const entry of await fs.readdir(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        if (["node_modules", ".vitepress", "public", "@pages"].includes(entry.name)) continue;
        await walk(full);
        continue;
      }
      if (!entry.name.endsWith(".md")) continue;
      const raw = await fs.readFile(full, "utf8");
      const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
      if (!fm || !/^top:\s*true\s*$/m.test(fm[1])) continue;
      const rel = path.relative(root, full).replace(/\\/g, "/").slice(0, -3);
      routes.push(`/${rel}`);
    }
  };
  await walk(root);
  return routes;
}

/**
 * 星标只保留「服务端 sidebar 数据」这一条渲染链路：
 * 写完 top 后就地更新已注册的侧边栏数据，再让客户端站点数据失效以触发重渲染
 */
async function refreshFeaturedSidebar(server: any) {
  const root = path.resolve(server.config.root);
  applyFeaturedStarsToSidebar(await collectTopRoutes(root));

  const mod = server.moduleGraph?.getModuleById?.(SITE_DATA_ID);
  if (mod && typeof server.reloadModule === "function") {
    try {
      server.moduleGraph.invalidateModule(mod);
      await server.reloadModule(mod);
      return;
    } catch (error: any) {
      server.config.logger.error(`[featured] 站点数据热更新失败，改为重启：${error?.message || error}`);
    }
  }
  await server.restart();
}

export function featuredWritePlugin(): any {
  return {
    name: "notes-featured-write",
    apply: "serve",
    configureServer(server: any) {
      const base = server.config.base || "/";
      server.middlewares.use(`${base}__featured`, async (req: any, res: any, next: any) => {
        const root = path.resolve(server.config.root);

        if (req.method === "GET") {
          try {
            const url = new URL(req.url || "/", "http://localhost");
            if (url.searchParams.get("all") === "1") {
              send(res, 200, { routes: await collectTopRoutes(root) });
              return;
            }
            const target = await resolveTarget(root, { route: url.searchParams.get("route") || "" });
            send(res, 200, { path: target.rel, featured: await readFeatured(target.file) });
          } catch (error: any) {
            send(res, error?.status || 500, { error: error?.message || "读取失败" });
          }
          return;
        }

        if (req.method !== "POST") {
          send(res, 405, { error: "只允许 GET/POST" });
          return;
        }

        const chunks: Buffer[] = [];
        let size = 0;
        for await (const chunk of req) {
          size += chunk.length;
          if (size > MAX_BODY) {
            send(res, 413, { error: "请求体过大" });
            return;
          }
          chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
        }

        let payload: any;
        try {
          payload = JSON.parse(Buffer.concat(chunks).toString("utf8"));
        } catch {
          send(res, 400, { error: "请求体不是合法 JSON" });
          return;
        }

        const featured = payload?.featured;
        if (typeof featured !== "boolean") {
          send(res, 400, { error: "featured 必须是 boolean" });
          return;
        }

        try {
          const target = await resolveTarget(root, payload);
          const raw = await fs.readFile(target.file, "utf8");
          const result = editFrontmatter(raw, featured);
          if (!result) {
            send(res, 400, { error: "文章缺少 frontmatter，无法写入 top" });
            return;
          }

          if (result.changed) await fs.writeFile(target.file, result.raw, "utf8");

          send(res, 200, { path: target.rel, featured, changed: result.changed });

          if (result.changed) {
            refreshFeaturedSidebar(server).catch((error: any) => {
              server.config.logger.error(`[featured] 侧边栏刷新失败：${error?.message || error}`);
            });
          }
        } catch (error: any) {
          const status = error?.status || 500;
          const code = error?.code || (status === 404 ? "ENOENT" : "UNKNOWN");
          const message = error?.message || String(error);
          server.config.logger.error(`[featured] 写文件失败: ${code} ${message}`);
          send(res, status, {
            error: status === 500 ? `写文件失败（${code}）：${message}` : message,
            code,
          });
        }
      });
    },
  };
}
