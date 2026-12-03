// 用法: npm run new -- my-post-slug "文章标题"
import { existsSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [slug, ...titleParts] = process.argv.slice(2);
if (!slug || !/^[a-z0-9][a-z0-9-]*$/.test(slug)) {
  console.error('用法: npm run new -- my-post-slug "文章标题"');
  console.error('slug 只能用小写字母、数字和连字符，它会成为网址 /posts/<slug>/');
  process.exit(1);
}
const title = titleParts.join(' ') || slug;
const file = join('src', 'content', 'posts', `${slug}.md`);
if (existsSync(file)) {
  console.error(`已存在: ${file}`);
  process.exit(1);
}

// 当前北京时间，ISO 格式带 +08:00
const now = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 19) + '+08:00';

writeFileSync(
  file,
  `---
title: "${title.replace(/"/g, '\\"')}"
pubDate: ${now}
category: "随笔"
tags: []
draft: true
---

在这里开始写正文。
`,
  'utf-8',
);
console.log(`已创建 ${file}（draft: true，写完改成 false 才会发布）`);
