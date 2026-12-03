#!/usr/bin/env node
/**
 * Heading 结构迁移脚本（默认 dry-run）。
 *
 * 规则：
 *   1. 第一个 H1 是文档标题（核心知识点总结/课堂代码/面试题等，或与 frontmatter.title 相同）
 *      -> 该 H1 保留为 H1，其后所有 heading 整体 +1。
 *   2. 第一个 H1 是编号章节（一、/二、/1. 等），或明显不是文档标题
 *      -> 该篇没有标题行：把标题写进 frontmatter.title（文件名/已有 title），全文所有 heading +1。
 *   3. mdH1 重复注入：把显式 H1 移到正文第一行，放在 > 说明块之前。
 *   4. 31 个空 outline 的 index 页：加 aside: false。
 *   5. 原本有 H4 的多 H1 页：加 outline: [2, 4]；其余保持默认 [2, 3]。
 *
 * 校验：
 *   变换前后 heading 文本序列必须一致；相对层级序列必须同构。
 *   校验失败的文件不写入，并在报告中单独列出。
 *
 * 用法：
 *   node notes/scripts/migrate-headings.mjs            # dry-run
 *   node notes/scripts/migrate-headings.mjs --write    # 真正写入（本阶段不要执行）
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const NOTES_ROOT = path.resolve(__dirname, "..");
const WRITE = process.argv.includes("--write");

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

const GENERIC_TITLES = new Set([
  "课堂代码",
  "课堂笔记",
  "面试题",
  "核心知识点总结",
  "核心知识点",
  "设计思路",
  "技巧总结",
  "作业",
  "总结",
  "索引",
]);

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

function detectEol(text) {
  return text.includes("\r\n") ? "\r\n" : "\n";
}

function splitDoc(raw) {
  const text = raw.replace(/^\uFEFF/, "");
  const eol = detectEol(text);
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
  if (!m) {
    return { hasFm: false, fmLines: [], body: text, eol };
  }
  return {
    hasFm: true,
    fmLines: m[1].split(/\r?\n/),
    body: text.slice(m[0].length),
    eol,
  };
}

function serializeDoc(doc) {
  if (!doc.hasFm) return doc.body;
  return `---${doc.eol}${doc.fmLines.join(doc.eol)}${doc.eol}---${doc.eol}${doc.body}`;
}

function parseFm(fmLines) {
  const data = {};
  for (const line of fmLines) {
    const m = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (!m) continue;
    data[m[1]] = m[2].trim().replace(/^["']|["']$/g, "");
  }
  return data;
}

function yamlValue(value) {
  if (/^[\w\u4e00-\u9fa5（）、，。：；！？《》【】\-./\s]+$/u.test(value)) return value;
  return JSON.stringify(value);
}

function setFmField(doc, key, value) {
  doc.hasFm = true;
  const idx = doc.fmLines.findIndex((line) => new RegExp(`^${key}:`).test(line));
  const line = `${key}: ${value}`;
  if (idx >= 0) {
    if (doc.fmLines[idx] === line) return false;
    doc.fmLines[idx] = line;
    return true;
  }
  doc.fmLines.push(line);
  return true;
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

function scanHeadings(body) {
  const lines = body.split(/\r?\n/);
  const headings = [];
  let fence = null;

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const fenceMatch = line.match(/^\s{0,3}(`{3,}|~{3,})/);
    if (fenceMatch) {
      const mark = fenceMatch[1][0];
      const len = fenceMatch[1].length;
      if (!fence) fence = { mark, len };
      else if (fence.mark === mark && len >= fence.len) fence = null;
      continue;
    }
    if (fence) continue;

    const m = line.match(/^(#{1,6})(?!#)([ \t]+)(.+)$/);
    if (!m) continue;
    headings.push({
      level: m[1].length,
      text: cleanHeadingText(m[3]),
      line: i,
    });
  }
  return headings;
}

function firstH1(headings) {
  return headings.find((h) => h.level === 1) || null;
}

function norm(text) {
  return String(text || "")
    .replace(/\\/g, "")
    .replace(/\s+/g, "")
    .toLowerCase();
}

function deriveTitle(rel) {
  const base = path.basename(rel, ".md");
  if (base.toLowerCase() === "index") {
    return path.basename(path.dirname(rel));
  }
  const cleaned = base.replace(/^\d+[-_.、\s]+/, "").trim();
  return cleaned || base;
}

function classifyCase(headings, fm) {
  const h1 = firstH1(headings);
  if (!h1) return "none";
  const text = h1.text.trim();
  const title = fm.title || "";
  const numbered = /^[一二三四五六七八九十百0-9]+[、.．)）]/.test(text);
  const generic = GENERIC_TITLES.has(text);
  const equalsTitle = Boolean(title) && norm(text) === norm(title);

  if (numbered) return "chapter";
  if (!generic && !equalsTitle) return "chapter";
  return "title";
}

function moveFirstH1ToTop(body) {
  const eol = detectEol(body);
  const lines = body.split(/\r?\n/);
  let fence = null;
  let h1Index = -1;

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const fenceMatch = line.match(/^\s{0,3}(`{3,}|~{3,})/);
    if (fenceMatch) {
      const mark = fenceMatch[1][0];
      const len = fenceMatch[1].length;
      if (!fence) fence = { mark, len };
      else if (fence.mark === mark && len >= fence.len) fence = null;
      continue;
    }
    if (fence) continue;
    if (/^#(?!#)[ \t]+\S/.test(line)) {
      h1Index = i;
      break;
    }
  }

  if (h1Index < 0) return { body, moved: false };

  const firstNonEmpty = lines.findIndex((line) => line.trim() !== "");
  if (firstNonEmpty === h1Index) return { body, moved: false };

  const h1Line = lines[h1Index].trimEnd();
  lines.splice(h1Index, 1);
  if (lines[h1Index] !== undefined && lines[h1Index].trim() === "") lines.splice(h1Index, 1);

  const rest = lines.join(eol).replace(/^\s+/, "");
  return { body: `${h1Line}${eol}${eol}${rest}`, moved: true };
}

function buildForest(headings) {
  const roots = [];
  const stack = [];

  for (const heading of headings) {
    const node = { ...heading, children: [], depth: 1 };
    while (stack.length && stack[stack.length - 1].level >= heading.level) {
      stack.pop();
    }
    if (stack.length) {
      node.depth = stack[stack.length - 1].depth + 1;
      stack[stack.length - 1].children.push(node);
    } else {
      node.depth = 1;
      roots.push(node);
    }
    stack.push(node);
  }

  return roots;
}

function treeEqual(a, b) {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) {
    if (a[i].text !== b[i].text) return false;
    if (!treeEqual(a[i].children, b[i].children)) return false;
  }
  return true;
}

function treeLevels(forest, offset = 1) {
  const levels = [];
  const walk = (nodes) => {
    for (const node of nodes) {
      levels.push(Math.min(6, node.depth + offset));
      walk(node.children);
    }
  };
  walk(forest);
  return levels;
}

function applyLevels(body, newLevels) {
  const eol = detectEol(body);
  const lines = body.split(/\r?\n/);
  let fence = null;
  let index = 0;

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const fenceMatch = line.match(/^\s{0,3}(`{3,}|~{3,})/);
    if (fenceMatch) {
      const mark = fenceMatch[1][0];
      const len = fenceMatch[1].length;
      if (!fence) fence = { mark, len };
      else if (fence.mark === mark && len >= fence.len) fence = null;
      continue;
    }
    if (fence) continue;

    const m = line.match(/^(#{1,6})(?!#)([ \t]+)(.+)$/);
    if (!m) continue;
    const level = newLevels[index];
    if (level === undefined) continue;
    lines[i] = `${"#".repeat(level)}${m[2]}${m[3]}`;
    index++;
  }

  return lines.join(eol);
}

function sameArray(a, b) {
  return a.length === b.length && a.every((v, i) => v === b[i]);
}

function validate(plan) {
  const beforeText = plan.beforeHeadings.map((h) => h.text);
  const afterText = plan.afterHeadings.map((h) => h.text);
  if (!sameArray(beforeText, afterText)) {
    return "heading 文本序列发生变化";
  }
  if (plan.afterHeadings.some((h) => h.level > 6)) {
    return "变换后出现 H7+";
  }

  if (plan.caseType === "title") {
    if (!plan.beforeHeadings.length || plan.beforeHeadings[0].level !== 1) {
      return "title 模式下原标题不是第一个 H1";
    }
    if (!plan.afterHeadings.length || plan.afterHeadings[0].level !== 1) {
      return "title 模式下新标题不是 H1";
    }
    const beforeForest = buildForest(plan.beforeHeadings.slice(1));
    const afterForest = buildForest(plan.afterHeadings.slice(1));
    if (!treeEqual(beforeForest, afterForest)) {
      return "title 模式下非标题部分的树结构不一致";
    }
    return "";
  }

  if (plan.caseType === "chapter") {
    const beforeForest = buildForest(plan.beforeHeadings);
    const afterForest = buildForest(plan.afterHeadings);
    if (!treeEqual(beforeForest, afterForest)) {
      return "chapter 模式下树结构不一致";
    }
    return "";
  }

  const beforeForest = buildForest(plan.beforeHeadings);
  const afterForest = buildForest(plan.afterHeadings);
  if (!treeEqual(beforeForest, afterForest)) {
    return "树结构不一致";
  }
  return "";
}

function buildPlan(absPath) {
  const rel = path.relative(NOTES_ROOT, absPath).split(path.sep).join("/");
  const raw = fs.readFileSync(absPath, "utf8");
  const doc = splitDoc(raw);
  const fm = parseFm(doc.fmLines);
  const beforeHeadings = scanHeadings(doc.body);
  const h1s = beforeHeadings.filter((h) => h.level === 1);
  const isMultiH1 = h1s.length > 1;
  const isIndex = /(^|\/)index\.md$/i.test(rel);
  const isHome = (fm.layout || "") === "home";
  const firstLine = doc.body.trimStart().split(/\r?\n/)[0] || "";
  const mdH1Dup = h1s.length > 0 && !/^#(?!#)[ \t]+\S/.test(firstLine) && !isHome && fm.layout !== "page";
  const h2 = beforeHeadings.filter((h) => h.level === 2).length;
  const h3 = beforeHeadings.filter((h) => h.level === 3).length;
  const h4 = beforeHeadings.filter((h) => h.level === 4).length;
  const indexEmpty = isIndex && !isHome && h2 === 0 && h3 === 0;

  const plan = {
    rel,
    absPath,
    caseType: "none",
    beforeHeadings,
    afterHeadings: beforeHeadings,
    beforeDoc: raw,
    afterDoc: raw,
    beforeBody: doc.body,
    afterBody: doc.body,
    changes: [],
    valid: true,
    error: "",
    isMultiH1,
    isIndex,
    indexEmpty,
    mdH1Dup,
    h4,
  };

  let newDoc = { ...doc, fmLines: [...doc.fmLines] };
  let newBody = doc.body;
  let changed = false;

  if (isMultiH1) {
    plan.caseType = classifyCase(beforeHeadings, fm);
    changed = true;

    if (mdH1Dup) {
      const moved = moveFirstH1ToTop(newBody);
      newBody = moved.body;
      if (moved.moved) plan.changes.push("把显式 H1 移到正文第一行");
    }

    let newLevels;
    if (plan.caseType === "title") {
      const forest = buildForest(beforeHeadings.slice(1));
      newLevels = [1, ...treeLevels(forest, 1)];
      plan.changes.push("树重建：保留首个 H1，正文树根从 H2 开始");
    } else {
      const forest = buildForest(beforeHeadings);
      newLevels = treeLevels(forest, 1);
      plan.changes.push("树重建：全文树根从 H2 开始");
    }

    newBody = applyLevels(newBody, newLevels);

    if (plan.caseType === "chapter") {
      const oldTitle = fm.title || "";
      const newTitle = oldTitle && norm(oldTitle) !== norm(firstH1(beforeHeadings).text)
        ? oldTitle
        : deriveTitle(rel);
      if (newTitle !== oldTitle && setFmField(newDoc, "title", yamlValue(newTitle))) {
        plan.changes.push(`frontmatter.title -> ${newTitle}`);
      }
    }

  } else if (mdH1Dup) {
    const moved = moveFirstH1ToTop(newBody);
    newBody = moved.body;
    if (moved.moved) {
      changed = true;
      plan.changes.push("把显式 H1 移到正文第一行");
    }
  }

  if (indexEmpty && setFmField(newDoc, "aside", "false")) {
    changed = true;
    plan.changes.push("frontmatter.aside -> false");
  }

  const finalHeadings = changed ? scanHeadings(newBody) : beforeHeadings;
  const maxFinal = finalHeadings.length ? Math.max(...finalHeadings.map((h) => h.level)) : 0;
  if (maxFinal >= 4 && setFmField(newDoc, "outline", "[2, 4]")) {
    changed = true;
    plan.changes.push("frontmatter.outline -> [2, 4]");
  }

  if (!changed) {
    plan.caseType = "skip";
    return plan;
  }

  newDoc.body = newBody;
  plan.afterDoc = serializeDoc(newDoc);
  plan.afterBody = newBody;
  plan.beforeFm = [...doc.fmLines];
  plan.afterFm = [...newDoc.fmLines];
  plan.afterHeadings = scanHeadings(newBody);
  plan.error = validate(plan);
  plan.valid = !plan.error;
  return plan;
}

function formatSeq(headings, max = 100) {
  return headings
    .map((h) => {
      const text = h.text.length > max ? `${h.text.slice(0, max)}…` : h.text;
      return `H${h.level}:${text}`;
    })
    .join(" > ");
}

function isRepresentative(rel, keyword) {
  return rel.includes(keyword);
}

function firstLines(text, n = 4) {
  return text
    .split(/\r?\n/)
    .slice(0, n)
    .map((line) => line || "∅")
    .join(" / ");
}

function printDetail(plan) {
  console.log(`\n--- ${plan.rel} ---`);
  console.log(`case=${plan.caseType} | ${plan.valid ? "VALID" : `INVALID: ${plan.error}`}`);
  console.log(`changes: ${plan.changes.join("; ") || "-"}`);
  console.log(`before: ${formatSeq(plan.beforeHeadings)}`);
  console.log(`after : ${formatSeq(plan.afterHeadings)}`);
  console.log(`body before: ${firstLines(plan.beforeBody)}`);
  console.log(`body after : ${firstLines(plan.afterBody)}`);
  if (plan.beforeFm || plan.afterFm) {
    const before = (plan.beforeFm || []).filter((line) => /^(title|outline|aside):/.test(line)).join(" | ") || "(none)";
    const after = (plan.afterFm || []).filter((line) => /^(title|outline|aside):/.test(line)).join(" | ") || "(none)";
    console.log(`fm before: ${before}`);
    console.log(`fm after : ${after}`);
  }
}

function main() {
  const files = walk(NOTES_ROOT).sort((a, b) => a.localeCompare(b, "zh-CN"));
  const plans = files.map(buildPlan);
  const changed = plans.filter((p) => p.caseType !== "skip");
  const invalid = changed.filter((p) => !p.valid);

  const summary = {
    scanned: plans.length,
    changed: changed.length,
    unchanged: plans.length - changed.length,
    invalid: invalid.length,
    multiH1: changed.filter((p) => p.isMultiH1).length,
    caseTitle: changed.filter((p) => p.caseType === "title").length,
    caseChapter: changed.filter((p) => p.caseType === "chapter").length,
    mdH1Moved: changed.filter((p) => p.changes.some((c) => c.includes("显式 H1"))).length,
    outline24: changed.filter((p) => p.changes.some((c) => c.includes("outline"))).length,
    asideFalse: changed.filter((p) => p.changes.some((c) => c.includes("aside"))).length,
    titleChanged: changed.filter((p) => p.changes.some((c) => c.startsWith("frontmatter.title"))).length,
  };

  const depthDist = { none: 0, H1: 0, H2: 0, H3: 0, H4: 0, H5: 0, H6: 0 };
  for (const p of plans) {
    const max = p.afterHeadings.length ? Math.max(...p.afterHeadings.map((h) => h.level)) : 0;
    if (max === 0) depthDist.none++;
    else depthDist[`H${max}`]++;
  }

  console.log(WRITE ? "=== MODE: WRITE ===" : "=== MODE: DRY RUN (no file changes) ===");
  console.log("=== SUMMARY ===");
  for (const [k, v] of Object.entries(summary)) console.log(`${k}=${v}`);
  console.log("=== DEPTH DISTRIBUTION (after normalization, all 264) ===");
  for (const [k, v] of Object.entries(depthDist)) console.log(`${k}=${v}`);

  if (invalid.length) {
    console.log("\n=== VALIDATION FAILED (will not write) ===");
    for (const p of invalid) console.log(`${p.rel} | ${p.error}`);
  }

  console.log("\n=== CHANGED FILES (compact before/after) ===");
  for (const p of changed) {
    console.log(`\n${p.rel}`);
    console.log(`  case=${p.caseType} | ${p.valid ? "VALID" : "INVALID"} | ${p.changes.join("; ")}`);
    console.log(`  before: ${formatSeq(p.beforeHeadings)}`);
    console.log(`  after : ${formatSeq(p.afterHeadings)}`);
  }

  const reps = [
    ["A0", "第3章-面向对象-抽象类、多态、接口/课堂代码.md"],
    ["A1", "第10章-轻客管家-用户管理、文件上传/核心知识点总结.md"],
    ["A2", "02-HTML列表、表格与表单标签.md"],
    ["A3", "保险项目/01-架构篇.md"],
    ["D", "hm-insurance/机制/数据清洗六层.md"],
  ];

  console.log("\n=== 5 REPRESENTATIVE FILES ===");
  for (const [label, keyword] of reps) {
    const plan = changed.find((p) => isRepresentative(p.rel, keyword));
    console.log(`\n[${label}]`);
    if (plan) printDetail(plan);
    else console.log(`NOT FOUND: ${keyword}`);
  }

  if (WRITE) {
    for (const p of changed) {
      if (!p.valid) continue;
      fs.writeFileSync(p.absPath, p.afterDoc, "utf8");
    }
    console.log(`\nWROTE ${changed.filter((p) => p.valid).length} files`);
  }
}

main();
