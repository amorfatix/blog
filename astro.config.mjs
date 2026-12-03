import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import quietLight from './src/themes/quiet-light-shiki.json' with { type: 'json' };

export default defineConfig({
  site: 'https://strangeloop.fun',
  integrations: [sitemap()],
  markdown: {
    shikiConfig: {
      themes: {
        light: quietLight,
        dark: 'github-dark-dimmed',
      },
      wrap: true,
    },
  },
});
