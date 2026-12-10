import fs from 'node:fs';
import path from 'node:path';

import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import Slugger from 'github-slugger';

const base = '/BlenderToSpritesBatchExporter';

function headingText(node) {
  return (
    (typeof node.value === 'string' ? node.value : '') +
    (node.children ? node.children.map(headingText).join('') : '')
  );
}

/**
 * Both locales render into one document, so two headings with the same text
 * would share an id and an in-page link would jump to the hidden language.
 * Prefix every heading id with the locale.
 */
function remarkLocaleHeadingIds() {
  return (tree, file) => {
    const source = String(file?.path ?? file?.history?.[0] ?? '');
    const locale = /[\\/]docs[\\/]ru[\\/]/.test(source) ? 'ru' : 'en';
    const slugger = new Slugger();
    const walk = (node) => {
      if (node.type === 'heading') {
        const slug = slugger.slug(headingText(node));
        node.data = node.data ?? {};
        node.data.hProperties = {
          ...(node.data.hProperties ?? {}),
          id: `${locale}-${slug}`,
        };
      }
      if (node.children) node.children.forEach(walk);
    };
    walk(tree);
  };
}

function remarkBaseImages() {
  return (tree) => {
    const walk = (node) => {
      if (
        node.type === 'image' &&
        typeof node.url === 'string' &&
        node.url.startsWith('/')
      ) {
        node.url = `${base}${node.url}`;
      }
      if (node.children) node.children.forEach(walk);
    };
    walk(tree);
  };
}

function pngSize(src) {
  if (typeof src !== 'string' || !src.startsWith(`${base}/`)) return null;
  const file = path.join(process.cwd(), 'public', src.slice(base.length + 1));
  try {
    const header = fs.readFileSync(file).subarray(0, 24);
    if (header.readUInt32BE(12) !== 0x49484452) return null;
    return { width: header.readUInt32BE(16), height: header.readUInt32BE(20) };
  } catch {
    return null;
  }
}

/**
 * Turn a paragraph that holds one image into a figure with the alt text as its
 * caption, and reserve the image size to avoid layout shift.
 */
function rehypeDocFigures() {
  return (tree) => {
    const walk = (node) => {
      if (!Array.isArray(node.children)) return;
      node.children = node.children.map((child) => {
        if (
          child.type === 'element' &&
          child.tagName === 'p' &&
          child.children?.length === 1 &&
          child.children[0].type === 'element' &&
          child.children[0].tagName === 'img'
        ) {
          const image = child.children[0];
          const alt = image.properties?.alt ?? '';
          image.properties = {
            ...image.properties,
            className: ['doc-figure__image'],
            loading: 'lazy',
            decoding: 'async',
          };
          const size = pngSize(image.properties.src);
          if (size) {
            image.properties.width = size.width;
            image.properties.height = size.height;
          }
          return {
            type: 'element',
            tagName: 'figure',
            properties: { className: ['doc-figure'] },
            children: [
              image,
              ...(alt
                ? [
                    {
                      type: 'element',
                      tagName: 'figcaption',
                      properties: {},
                      children: [{ type: 'text', value: alt }],
                    },
                  ]
                : []),
            ],
          };
        }
        walk(child);
        return child;
      });
    };
    walk(tree);
  };
}

export default defineConfig({
  site: 'https://kirillhod.github.io',
  base,
  trailingSlash: 'always',
  integrations: [mdx(), sitemap()],
  markdown: {
    remarkPlugins: [remarkLocaleHeadingIds, remarkBaseImages],
    rehypePlugins: [rehypeDocFigures],
    shikiConfig: {
      theme: 'github-dark',
      wrap: false,
    },
  },
});
