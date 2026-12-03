import rss from '@astrojs/rss';
import type { APIRoute } from 'astro';
import { siteConfig } from '../site.config';
import { getPublishedPosts, postExcerpt, postSlug } from '../utils/posts';

export const GET: APIRoute = async (context) => {
  const posts = await getPublishedPosts();
  return rss({
    title: `${siteConfig.emoji} ${siteConfig.title}`,
    description: siteConfig.description,
    site: context.site ?? siteConfig.siteUrl,
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: postExcerpt(post),
      link: `/posts/${postSlug(post)}/`,
    })),
  });
};
