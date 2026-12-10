# DESIGN.md

> A quiet, docs-first site for a Blender tool. Plain typography, thin rules, no marketing furniture.

## 1. Visual Theme & Atmosphere

**Style**: Blender-native quiet manual
**Keywords**: graphite, compact, readable, technical, Blender orange, selection blue, one sans, thin rules
**Tone**: practical and calm — NOT a SaaS landing page, NOT a docs template, NOT an arcade
**Feel**: like a Blender panel that was turned into a clean manual.

**Interaction Tier**: L1 — refined static
**Dependencies**: CSS only. No GSAP, ScrollTrigger, Lenis, WebGL or scroll effects.

## 2. Color Palette & Roles

```css
:root {
  --bg: #1d1d1d;
  --bg-rgb: 29, 29, 29;
  --surface: #272727;
  --surface-alt: #303030;
  --surface-hover: #383838;

  --border: #3d3d3d;
  --border-strong: #c7c7c7;
  --border-hover: #5a5a5a;

  --text: #c7c7c7;
  --text-rgb: 199, 199, 199;
  --text-secondary: #a0a0a0;
  --text-tertiary: #8f8f8f;

  --accent: #ea7600;
  --accent-rgb: 234, 118, 0;
  --accent-hover: #ff922b;
  --accent-soft: #3a2a1a;
  --accent-2: #7fa7dd;
  --accent-2-rgb: 127, 167, 221;
  --accent-2-soft: #1d2a3d;
  --on-accent: #1a1a1a;

  --success: #6a9955;
  --warning: #d9a441;
  --error: #e06c75;
}
```

**Color Rules**

- The site is dark-only and uses Blender's graphite: `#1d1d1d` backgrounds, `#303030` panels and soft grey text.
- Orange is the action accent: buttons, links, active navigation and section markers. Blender orange is `#ea7600`.
- Blue is the metadata accent: small labels, inline code and table headers. The readable lightened Blender blue is `#7fa7dd`.
- No gradients, glow, glassmorphism or more than two accent hues.

**Logo**

- `site/public/logo.png` is the source artwork: 256 × 256, three stacked rounded squares on `#303030`.
- `logo.svg` and `favicon.svg` are the vector version: blue `#48a8f5`, grey `#d9d9d9`, orange `#ed8f31`, corner radius 20 on a 256 grid.
- `favicon-32x32.png` and `apple-touch-icon.png` are generated from `logo.png`; `og-image.png` is the 1200 × 630 share card.
- The header uses the logo at 30 px and the home page at 72 px. Both apply a border radius so the artwork reads as an app tile.
- Keep the dark tile behind the squares. Do not place the logo on a light plate or recolour the squares.

## 3. Typography Rules

**Font Stack**

```css
@import url('https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
```

| Role | Font | Size | Weight | Line Height | Letter Spacing |
|------|------|------|--------|-------------|----------------|
| Home H1 | Golos Text | clamp(2.2rem, 5vw, 4rem) | 600 | 1.02 | -0.03em |
| Docs H1 | Golos Text | clamp(2.1rem, 4vw, 3.2rem) | 600 | 1.06 | -0.025em |
| Section H2 | Golos Text | clamp(1.55rem, 2.8vw, 2rem) | 600 | 1.15 | -0.02em |
| H3 | Golos Text | 1.16rem | 600 | 1.2 | -0.015em |
| Body | Golos Text | 16.5px | 400 | 1.7 | 0 |
| Small label | JetBrains Mono | 0.72–0.75rem | 500 | 1.4 | 0.08em |
| Mono / Code | JetBrains Mono | 0.82–0.84rem | 400 | 1.6 | 0 |

**Typography Rules**

- One sans for everything: Golos Text. It supports both English and Russian.
- Mono is only for labels, shortcuts, code and tiny metadata.
- Readable labels are at least `0.72rem`; meta lines use the body font at `0.86rem`.
- Headings are weight 600, never 800–900.
- **NEVER use**: Playfair Display, Roboto, Inter, Arial, Open Sans, Montserrat.

**Text Decoration**

- No gradients, outlines, shadows or italic display type.
- The only decorative emphasis is a thin rule under a section header or above a list.

## 4. Component Stylings

### Buttons

```css
.button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  padding: 11px 16px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius);
  background: transparent;
  color: var(--text);
  font-weight: 600;
  font-size: 0.94rem;
  text-decoration: none;
  cursor: pointer;
  transition: background 160ms var(--ease), border-color 160ms var(--ease),
    color 160ms var(--ease);
}
.button:hover { background: var(--surface); }
.button:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.button--primary { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
.button--primary:hover { background: var(--accent-hover); border-color: var(--accent-hover); color: var(--on-accent); }
.button--ghost { border-color: var(--border); background: var(--surface); }
.button--ghost:hover { border-color: var(--accent); color: var(--accent); }
.button[aria-disabled='true'] { opacity: 0.45; pointer-events: none; }
```

### Navigation

```css
.site-header {
  position: sticky;
  top: 0;
  background: color-mix(in srgb, var(--bg) 94%, transparent);
  border-bottom: 1px solid var(--border);
}
.nav-link { color: var(--text-secondary); text-decoration: none; }
.nav-link:hover,
.nav-link[aria-current='page'] {
  color: var(--accent);
  text-decoration: underline;
  text-underline-offset: 0.2em;
}
```

### Links

```css
a {
  color: var(--accent);
  text-decoration: underline;
  text-decoration-thickness: 1px;
  text-underline-offset: 0.18em;
}
a:hover { color: var(--accent-hover); }
a:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
```

### Home links

```css
.home-links { margin-top: 64px; border-top: 2px solid var(--accent); }
.home-link-list { margin: 6px 0 0; padding: 0; list-style: none; }
.home-link-list a {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding: 13px 0;
  border-bottom: 1px solid var(--border);
  color: var(--text);
  text-decoration: none;
}
.home-link-list a:hover { color: var(--accent); }
```

### Docs navigation

```css
.docs-nav a {
  display: block;
  padding: 7px 9px;
  border-left: 2px solid transparent;
  color: var(--text-secondary);
  text-decoration: none;
}
.docs-nav a[aria-current='page'] {
  color: var(--text);
  border-left-color: var(--accent);
  background: var(--surface);
}
.docs-mobile-nav summary {
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
  font-weight: 600;
}
```

### Content accents

```css
.prose h2::before {
  content: '';
  display: block;
  width: 26px;
  height: 2px;
  margin-bottom: 10px;
  background: var(--accent);
}
.prose a { color: var(--accent); }
.prose code { color: var(--accent-2); background: var(--surface-alt); }
.prose th { color: var(--accent-2); }
```

### Documentation figures

Screenshots are figures, not bare images. The rehype plugin wraps each Markdown
image into `figure.doc-figure`, uses the alt text as the caption and reads the
PNG size so the page does not shift while loading.

```css
.doc-figure__image {
  display: block;
  max-width: min(100%, 500px);
  height: auto;
  margin-inline: auto;
  border: 1px solid var(--border);
  border-radius: 10px;
}
.doc-figure figcaption {
  max-width: min(100%, 500px);
  margin: 10px auto 0;
  color: var(--text-secondary);
  font-size: 0.84rem;
  text-align: center;
}
```

The screenshots are captured at a 1.5 interface scale with a widened 3D View
sidebar, then cropped to the panel. The examples use Blender's Suzanne so the
shots read as Blender, and the 500 px cap keeps the panel text near body size.

## 5. Layout Principles

**Container**

- Max width: `1080px`
- Docs width: `1200px`, to fit the sidebar, the text column and the contents
  column
- Home / manual index width: `760px` / `900px`, centred
- Text column: `72ch`
- Docs sidebar: `220px`
- Docs contents: `200px`, sticky, hidden below `1180px` and replaced by a
  collapsible block above the article
- Header: `64px`

**Spacing Scale**

- Home top padding: `clamp(56px, 9vw, 96px)`
- Section gap: `48–76px`
- Component gap: `8–20px`
- Prose block gap: `1.05em`

**Grid**

```css
.home { width: min(760px, calc(100% - 40px)); margin-inline: auto; }
.docs-shell { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: clamp(32px, 5vw, 64px); }
.manual-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 32px; }
```

## 6. Depth & Elevation

| Level | Treatment | Use |
|-------|-----------|-----|
| Flat | No shadow | Everything except the search dialog |
| Dialog | `0 30px 80px rgba(var(--text-rgb), .22)` | Search dialog |

Borders and whitespace carry the structure. There is no card shadow, no hover lift and no floating panels.

## 7. Animation & Interaction

**Motion Philosophy**: only state feedback. Nothing animates on scroll.
**Tier**: L1

- Links change color and keep a stable underline.
- Buttons change background and border color.
- No entrance animations, no reveal-on-scroll, no parallax.

### Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after {
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
  }
}
```

## 8. Do's and Don'ts

### Do

- Keep the header to the brand, `Manual`, search and language.
- Keep the footer to one line with a `Legal` link; keep notices on the Legal page.
- Use one sans and thin rules.
- Use Blender orange for actions and Blender blue for metadata, both sparingly.
- Let the content start quickly on the home page.
- Make the manual list the main navigation on the home page.
- Use the rust accent sparingly.
- Keep the docs sidebar stable and sticky on desktop.
- Collapse the docs sidebar into a `<details>` panel on mobile.
- Keep tables scrollable on narrow screens.

### Don't

- ❌ Do not add a hero image, pixel art or decorative canvas to the home page.
- ❌ Do not add feature grids, steps, stat blocks or CTA banners.
- ❌ Do not use serif display fonts.
- ❌ Do not use cards with shadows or rounded corners.
- ❌ Do not use generic docs blue links; Blender blue is metadata only.
- ❌ Do not put Releases and GitHub in the header; they belong in the footer.
- ❌ Do not add a right-hand table of contents.
- ❌ Do not add scroll reveals, parallax or custom cursors.
- ❌ Do not use pure black or pure white.
- ❌ Do not use more than two accent hues in one section.
- ❌ Do not use emoji as interface icons.
- ❌ Do not hardcode colors in component CSS.

## 9. Responsive Behavior

**Breakpoints**

| Name | Width | Key Changes |
|------|-------|-------------|
| Desktop | > 900px | Two-column docs shell, sidebar visible |
| Tablet | 700–900px | Docs shell becomes one column; mobile nav appears |
| Mobile | < 700px | Manual list becomes one column |
| Small mobile | < 540px | Header hides the `Manual` text link; brand + icons only |

**Touch Targets**: minimum 44 × 44px for buttons and icon controls.

**Collapsing Strategy**

- The docs sidebar becomes a `<details>` panel above the article.
- The header keeps only the brand and icon actions on small screens.
- Tables get a horizontal scroll wrapper.
- The search dialog becomes nearly full width.

```css
@media (max-width: 900px) {
  .docs-shell { grid-template-columns: 1fr; }
  .docs-sidebar { display: none; }
  .docs-mobile-nav { display: block; }
}
@media (max-width: 700px) {
  .manual-list { grid-template-columns: 1fr; }
}
@media (max-width: 540px) {
  .site-nav { display: none; }
  .header-actions { margin-left: auto; }
}
```
