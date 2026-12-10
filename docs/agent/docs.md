# Documentation site

The public manual lives in `site/` and is built with Astro. It is separate from
`docs/agent/`; never publish the agent procedures.

## Commands

```powershell
cd site
npm ci
npm run dev
npm run check
npm run build
npm run preview
```

`npm run build` writes `site/dist/` and runs Pagefind. `npm run check` needs a
recent Node 22 release; the workflow uses the latest Node 22.

## Content

- English and Russian share one URL. There are no `/ru/` routes.
- One catch-all route, `site/src/pages/[...path].astro`, renders both locale
  blocks; CSS shows only the active language. Do not add locale-specific page
  files.
- Translated content lives in `site/src/content/docs/en/` and
  `site/src/content/docs/ru/`. Keep matching filenames and `order` values.
- Language mode is stored as `bts-locale` with `auto`, `en` or `ru`. The header
  toggle cycles auto → en → ru → auto. In auto mode the browser language is
  detected; an explicit mode wins.
- Keep UI labels in English and explain them in the page language.
- Use relative Markdown links between pages: `../collections/`.
- Heading ids are prefixed with the locale (`en-`, `ru-`) because both languages
  share one document; two headings with the same text would otherwise share an
  id and an in-page link would jump to the hidden language.
- The manual contents column lists every `##` heading of the current page. Add
  `##` sections, not just bold paragraphs, when a page grows long.
- Screenshots live under `site/public/images/`. Reference them as
  `/images/name.png`; a remark plugin adds the Astro base path and a rehype
  plugin renders a figure with the alt text as the caption and the PNG size as
  width and height. Write alt text as a sentence, because it is displayed.

## Deployment

`.github/workflows/docs.yml` builds on pull requests and deploys `site/dist`
from `main`. The repository setting is **Settings → Pages → Source → GitHub
Actions**. The public URL is
`https://kirillhod.github.io/BlenderToSpritesBatchExporter/`.

Astro `base` is `/BlenderToSpritesBatchExporter`. Use `localizePath()` from
`site/src/i18n/ui.ts` for component links; do not hardcode the base path in
content.

## Design

`site/DESIGN.md` owns the visual system. Read it before changing layout,
typography, colours or motion. The site uses a custom Astro layout, not a docs
theme.

## Verification

- `npm run check` ends with 0 errors.
- `npm run build` ends with `Complete!` and a Pagefind index.
- Check the built site at 390 px and desktop width.
- Check `/`, a manual page and Legal with each language mode and the language
  toggle.
- Check that a manual page with a screenshot renders the figure, its caption and
  a loaded image in both languages.
- Check that the contents column follows the current section and that a section
  with the same name in both languages links to the visible one.
