export const siteConfig = {
  title: '松球满地',
  emoji: '🐿️',
  subtitle: '松球满地任君取，坐枝松鼠点头忙',
  description: '松球满地任君取，坐枝松鼠点头忙 · 技术折腾、学习笔记与周记',
  siteUrl: 'https://strangeloop.fun',
  author: 'amor',
  /** Typecho 建站时间: 2025-06-27 00:15:00 +08:00 */
  startTimestamp: 1750954500,
  icp: '豫ICP备2023035002号-1',
  nav: [
    { label: '文章', href: '/' },
    { label: '归档', href: '/archives/' },
    { label: '搜索', href: '/search/' },
    { label: '关于', href: '/about/' },
  ],
  /**
   * Giscus 评论配置（前往 https://giscus.app 获取你 GitHub 仓库的 repoId 与 categoryId）
   * 填写 repo / repoId / categoryId 后会自动激活新评论框。
   */
  giscus: {
    repo: 'amorfatix/blog',
    repoId: 'R_kgDOWFPkbg',
    category: 'Announcements',
    categoryId: 'DIC_kwDOWFPkbs4DMjkv',
    mapping: 'pathname',
    lang: 'zh-CN',
  },
};
