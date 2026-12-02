# Cirno 笔记站

这是我的个人笔记站，内容全部在 `notes/` 目录，使用 VitePress + Teek 主题构建。

## 常用命令

```bash
# 本地开发（http://localhost:5173/Cirno_notes/）
pnpm notes:dev

# 构建，产物在 notes/.vitepress/dist
pnpm notes:build
```

推送到 `main` 分支后，GitHub Actions（`.github/workflows/deploy-notes.yml`）会自动构建并发布到 GitHub Pages。
