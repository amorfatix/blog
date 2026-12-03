import { getCollection, type CollectionEntry } from 'astro:content';
import commentsMap from '../data/comments.json';

export interface ArchivedCommentNode {
  coid: number;
  author: string;
  url: string | null;
  created: number;
  date: string;
  text: string;
  type: string;
  parent: number;
  isAuthor: boolean;
  replies: ArchivedCommentNode[];
}

const typedComments = commentsMap as Record<string, ArchivedCommentNode[]>;

/** Return published posts sorted newest-first by pubDate. */
export async function getPublishedPosts(): Promise<CollectionEntry<'posts'>[]> {
  const posts = await getCollection('posts', ({ data }) => !data.draft);
  return posts.sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf(),
  );
}

/** Format a Date in YYYY-MM-DD (Asia/Shanghai). */
export function formatDate(date: Date): string {
  return new Intl.DateTimeFormat('zh-CN', {
    timeZone: 'Asia/Shanghai',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  })
    .format(date)
    .replace(/\//g, '-');
}

/** Rough CJK + Latin reading time in minutes. */
export function estimateReadingTime(rawBody: string | undefined): number {
  if (!rawBody) return 1;
  const plain = rawBody.replace(/```[\s\S]*?```/g, ' ').replace(/\s+/g, '');
  const minutes = Math.ceil(plain.length / 420);
  return Math.max(1, minutes);
}

export function getArchivedComments(cid: number | undefined): ArchivedCommentNode[] {
  if (cid === undefined) return [];
  return typedComments[String(cid)] ?? [];
}

export function countCommentTree(nodes: ArchivedCommentNode[]): number {
  return nodes.reduce(
    (sum, node) => sum + 1 + countCommentTree(node.replies ?? []),
    0,
  );
}

/** Clean excerpt for list views: drop bare URLs and trailing ellipsis noise. */
export function cleanExcerpt(text: string | undefined): string {
  if (!text) return '';
  return text
    .replace(/https?:\/\/\S+/g, '')
    .replace(/\s{2,}/g, ' ')
    .replace(/[…\s]+$/, '')
    .trim();
}

/** Stable pastel-ish avatar color from a name. */
export function avatarColor(name: string): string {
  const palette = ['#7a3e9d', '#448c27', '#4b69c6', '#aa3731', '#9c5d27', '#2f8f8b', '#705697'];
  let h = 0;
  for (const ch of name) h = (h * 31 + ch.codePointAt(0)!) >>> 0;
  return palette[h % palette.length];
}

/** Month-day in Asia/Shanghai, e.g. 07-24 */
export function formatMonthDay(date: Date): string {
  return formatDate(date).slice(5);
}

export function getYear(date: Date): number {
  return Number(formatDate(date).slice(0, 4));
}

/** URL slug: frontmatter `slug`, otherwise the file name (e.g. my-post.md -> my-post). */
export function postSlug(post: CollectionEntry<'posts'>): string {
  return post.data.slug ?? post.id;
}

/** Summary: frontmatter `description`, otherwise the first ~110 chars of the body. */
export function postExcerpt(post: CollectionEntry<'posts'>): string {
  if (post.data.description) return post.data.description;
  const plain = (post.body ?? '')
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, ' ')
    .replace(/[#>*_`~|-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
  return plain.length > 110 ? plain.slice(0, 110) + '…' : plain;
}
