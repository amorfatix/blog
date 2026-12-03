# 🐿️ 松球满地 (`strangeloop.fun`)

基于 **Astro + VS Code Quiet Light** 风格构建的极简静态博客，已从 Typecho 完整迁移：

- **11 篇文章 + 页面**：`src/content/posts/`、`src/content/pages/`
- **13 条历史已审核评论**：保存在 `src/data/comments.json`（保留父子回复层级，已剥离邮箱保护隐私），静态归档展示在各文章底部
- **新评论**：预留 **Giscus**（基于 GitHub Discussions，零服务器）
- **旧链接 301 重定向**：`public/_redirects`（Cloudflare Pages）与 `vercel.json`（Vercel）自动把 `/index.php/archives/<cid>/` 重定向至 `/posts/<slug>/`
- **图片附件备份**：`migration/assets_backup/`（文章正文仍沿用你现有的 Cloudflare R2 `https://img.strangeloop.fun/...`）

---

## 本地开发与预览

```cmd
npm run dev
npm run build
npm run preview
```

## 部署到 Cloudflare Pages（零服务器永久免费）

1. 在 GitHub 创建一个仓库（例如 `amorfatix/blog`），把本项目推送上去（推送前可保留或删除 `migration/`）。
2. 登录 **Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git**：
   - Build command: `npm run build`
   - Build output directory: `dist`
3. 在 **Custom domains** 里绑定 `strangeloop.fun` 与 `www.strangeloop.fun`，Cloudflare 会自动接管 DNS 并签发 HTTPS 证书。
4. （可选）启用 **Giscus 新评论**：
   - 在你的 GitHub 仓库 `Settings → Features` 中勾选开启 **Discussions**。
   - 打开 <https://giscus.app/zh-CN>，填入你的仓库名，复制生成的 `repoId` 和 `categoryId` 到 `src/site.config.ts`，提交推送即可生效。

## 以后怎么发新文章？

```cmd
npm run new -- my-post "文章标题"
```

会生成 `src/content/posts/my-post.md`，网址为 `/posts/my-post/`：

```yaml
---
title: "文章标题"
pubDate: 2026-12-03T15:00:00+08:00
category: "随笔"          # 一个分类，直接写名字，新名字自动成为新分类
tags: ["weekly", "思考"]  # 任意个标签，同上
description: "可选，不写则自动截取正文开头"
draft: true               # 写完改成 false 才会发布
---
```

图片仍传到 R2，正文用 `![说明](https://img.strangeloop.fun/xxx.jpg)` 引用。
写完 `npm run dev` 本地预览，然后 `git add . && git commit -m "post: ..." && git push`，Cloudflare Pages 自动构建上线。
