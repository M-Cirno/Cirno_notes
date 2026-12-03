#!/usr/bin/env node
/**
 * 只读检查脚本：扫描 notes 下的 Markdown heading 结构。
 *
 * 用法：
 *   node notes/scripts/check-headings.mjs
 *   node notes/scripts/check-headings.mjs --json
 *
 * 不修改任何 Markdown 文件。
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const NOTES_ROOT = path.resolve(__dirname, "..");
const EXCLUDE_DIRS = new Set([
  "node_modules",
  "@pages",
  "存档",
  "code",
  "代码",
  ".vitepress",
  "dist",
  "scripts",
]);
const EXCLUDE_DIR_PATTERNS = [".workbuddy", "langgraph-runtime-viz"];
const EXCLUDE_FILE_PATTERNS = [/\.min\.md$/i];

function shouldSkipDir(absPath) {
  const name = path.basename(absPath);
  if (EXCLUDE_DIRS.has(name)) return true;
  return EXCLUDE_DIR_PATTERNS.some((p) => name.includes(p));
}

function walk(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const abs = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (!shouldSkipDir(abs)) walk(abs, out);
    } else if (entry.isFile() && entry.name.toLowerCase().endsWith(".md")) {
      if (!EXCLUDE_FILE_PATTERNS.some((re) => re.test(entry.name))) out.push(abs);
    }
  }
  return out;
}

function parseFrontmatter(raw) {
  const text = raw.replace(/^\uFEFF/, "");
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
  if (!m) return { frontmatter: {}, body: text };
  const frontmatter = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (!kv) continue;
    frontmatter[kv[1]] = kv[2].trim().replace(/^["']|["']$/g, "");
  }
  return { frontmatter, body: text.slice(m[0].length) };
}

function cleanHeadingText(text) {
  return text
    .replace(/\s+#+\s*$/, "")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/<[^>]+>/g, "")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/__([^_]+)__/g, "$1")
    .replace(/_([^_]+)_/g, "$1")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/\s+/g, " ")
    .trim();
}

function scanFile(absPath) {
  const rel = path.relative(NOTES_ROOT, absPath).split(path.sep).join("/");
  const raw = fs.readFileSync(absPath, "utf8");
  const { frontmatter, body } = parseFrontmatter(raw);
  const lines = body.split(/\r?\n/);

  const counts = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0 };
  const headings = [];
  let fence = null;

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const fenceMatch = line.match(/^\s{0,3}(`{3,}|~{3,})/);
    if (fenceMatch) {
      const mark = fenceMatch[1][0];
      const len = fenceMatch[1].length;
      if (!fence) {
        fence = { mark, len };
      } else if (fence.mark === mark && len >= fence.len) {
        fence = null;
      }
      continue;
    }
    if (fence) continue;

    const headingMatch = line.match(/^(#{1,6})(?!#)[ \t]+(.+)$/);
    if (!headingMatch) continue;

    const level = headingMatch[1].length;
    counts[level] += 1;
    headings.push({
      level,
      line: i + 1,
      text: cleanHeadingText(headingMatch[2]),
    });
  }

  const firstLine = body.trimStart().split(/\r?\n/)[0] || "";
  const firstLineIsH1 = /^#\s+\S/.test(firstLine);
  const layout = frontmatter.layout || "";
  const isIndex = /(^|\/)index\.md$/i.test(rel);
  const isHome = layout === "home";
  const articleFalse = String(frontmatter.article).toLowerCase() === "false";
  const hasTitle = Boolean(frontmatter.title);

  const h1 = counts[1];
  const h2 = counts[2];
  const h3 = counts[3];
  const h4 = counts[4];
  const h5 = counts[5];
  const h6 = counts[6];

  const flags = [];
  if (h1 > 1) flags.push("MULTI_H1");
  if (h1 === 0) flags.push("NO_H1");
  if (!hasTitle) flags.push("NO_TITLE");
  if (h3 > 0 && h2 === 0) flags.push("H3_NO_H2");
  if (h2 === 0 && h3 === 0) flags.push("OUTLINE_EMPTY");
  if (h1 > 0 && !firstLineIsH1 && !isHome && layout !== "page") flags.push("MDH1_DUP");
  if (isIndex) flags.push("INDEX");
  if (isHome) flags.push("HOME");
  if (articleFalse) flags.push("ARTICLE_FALSE");

  return {
    rel,
    absPath,
    counts: { h1, h2, h3, h4, h5, h6 },
    headings,
    flags,
    frontmatter: {
      title: frontmatter.title || null,
      layout: layout || null,
      article: articleFalse ? false : frontmatter.article ?? null,
    },
    isIndex,
    isHome,
    articleFalse,
    firstLine: firstLine.slice(0, 120),
    firstLineIsH1,
  };
}

function formatSeq(headings, maxText = 80) {
  return headings
    .map((h) => {
      const text = h.text.length > maxText ? `${h.text.slice(0, maxText)}…` : h.text;
      return `H${h.level}:${text}`;
    })
    .join(" > ");
}

function uniqueSorted(records) {
  return [...new Set(records.map((r) => r.rel))].sort((a, b) => a.localeCompare(b, "zh-CN"));
}

function printList(title, records) {
  console.log(`\n=== ${title} (${records.length}) ===`);
  for (const rel of uniqueSorted(records)) console.log(rel);
}

function main() {
  const files = walk(NOTES_ROOT).sort((a, b) => a.localeCompare(b, "zh-CN"));
  const records = files.map(scanFile);

  const multiH1 = records.filter((r) => r.counts.h1 > 1);
  const multiH1Mixed = multiH1.filter((r) => r.counts.h2 + r.counts.h3 > 0);
  const multiH1Only = multiH1.filter((r) => r.counts.h2 + r.counts.h3 === 0);
  const h3NoH2 = records.filter((r) => r.counts.h3 > 0 && r.counts.h2 === 0);
  const outlineEmpty = records.filter((r) => r.counts.h2 === 0 && r.counts.h3 === 0);
  const outlineEmptyContent = outlineEmpty.filter((r) => !r.isIndex && !r.isHome);
  const outlineEmptyIndex = outlineEmpty.filter((r) => r.isIndex && !r.isHome);
  const singleH1Only = records.filter(
    (r) => r.counts.h1 === 1 && r.counts.h2 === 0 && r.counts.h3 === 0 && !r.isIndex && !r.isHome
  );
  const mdH1Dup = records.filter((r) => r.flags.includes("MDH1_DUP"));

  const summary = {
    notesRoot: NOTES_ROOT,
    totalFiles: records.length,
    withH1: records.filter((r) => r.counts.h1 > 0).length,
    noH1: records.filter((r) => r.counts.h1 === 0).length,
    singleH1: records.filter((r) => r.counts.h1 === 1).length,
    multiH1: multiH1.length,
    multiH1Mixed: multiH1Mixed.length,
    multiH1Only: multiH1Only.length,
    h3NoH2: h3NoH2.length,
    outlineEmpty: outlineEmpty.length,
    outlineEmptyContent: outlineEmptyContent.length,
    outlineEmptyIndex: outlineEmptyIndex.length,
    singleH1Only: singleH1Only.length,
    mdH1Dup: mdH1Dup.length,
    indexPages: records.filter((r) => r.isIndex).length,
    articleFalsePages: records.filter((r) => r.articleFalse).length,
    noTitle: records.filter((r) => !r.frontmatter.title).length,
  };

  if (process.argv.includes("--json")) {
    console.log(JSON.stringify({ summary, records }, null, 2));
    return;
  }

  console.log("=== SUMMARY ===");
  for (const [key, value] of Object.entries(summary)) {
    if (key === "notesRoot") continue;
    console.log(`${key}=${value}`);
  }

  printList("多 H1（需要同构降级）", multiH1);
  printList("  其中：多 H1 且已有 H2/H3", multiH1Mixed);
  printList("  其中：多 H1 且完全没有 H2/H3", multiH1Only);
  printList("H3 无 H2（层级跳跃，需要内容判断）", h3NoH2);
  printList("outline 为空（无 H2/H3）", outlineEmpty);
  printList("  其中：正文页（非 index/home）", outlineEmptyContent);
  printList("  其中：index 且非 home", outlineEmptyIndex);
  printList("单 H1 且无任何 H2/H3 的正文页（需要补章节）", singleH1Only);
  printList("mdH1 重复注入风险（首行不是 H1，但正文有 H1）", mdH1Dup);

  console.log("\n=== PER-FILE DETAIL ===");
  for (const r of records) {
    const c = r.counts;
    const flagText = r.flags.length ? r.flags.join(",") : "-";
    console.log(
      `${r.rel} | H1=${c.h1} H2=${c.h2} H3=${c.h3} H4=${c.h4} H5=${c.h5} H6=${c.h6} | ${flagText}`
    );
    console.log(`  seq: ${formatSeq(r.headings) || "(no heading)"}`);
  }
}

main();
