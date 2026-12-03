import type { APIRoute } from 'astro';
import { formatDate, getPublishedPosts, postExcerpt, postSlug } from '../utils/posts';

export const GET: APIRoute = async () => {
  const posts = await getPublishedPosts();
  const index = posts.map((p) => ({
    title: p.data.title,
    slug: postSlug(p),
    date: formatDate(p.data.pubDate),
    category: p.data.category,
    tags: p.data.tags,
    description: postExcerpt(p),
    text: (p.body ?? '').slice(0, 6000),
  }));

  return new Response(JSON.stringify(index), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
