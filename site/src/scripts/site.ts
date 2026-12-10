const base = import.meta.env.BASE_URL;
const root = document.documentElement;
const LOCALE_KEY = 'bts-locale';

type Locale = 'en' | 'ru';
type LocaleMode = 'auto' | 'en' | 'ru';

function normalizeMode(value: string | null | undefined): LocaleMode {
  return value === 'en' || value === 'ru' ? value : 'auto';
}

function browserLanguages(): string[] {
  if (Array.isArray(navigator.languages) && navigator.languages.length) {
    return navigator.languages;
  }
  return [navigator.language || 'en'];
}

function detectLocale(): Locale {
  for (const language of browserLanguages()) {
    const tag = String(language).toLowerCase();
    if (tag.startsWith('ru')) return 'ru';
    if (tag.startsWith('en')) return 'en';
  }
  return 'en';
}

function resolveLocale(mode: LocaleMode): Locale {
  return mode === 'en' || mode === 'ru' ? mode : detectLocale();
}

function updateMeta(locale: Locale) {
  const title =
    locale === 'ru' ? root.dataset.titleRu : root.dataset.titleEn;
  const description =
    locale === 'ru' ? root.dataset.descriptionRu : root.dataset.descriptionEn;
  if (title) {
    document.title = title;
    document
      .querySelector('meta[property="og:title"]')
      ?.setAttribute('content', title);
    document
      .querySelector('meta[name="twitter:title"]')
      ?.setAttribute('content', title);
  }
  if (description) {
    document
      .querySelector('meta[name="description"]')
      ?.setAttribute('content', description);
    document
      .querySelector('meta[property="og:description"]')
      ?.setAttribute('content', description);
    document
      .querySelector('meta[name="twitter:description"]')
      ?.setAttribute('content', description);
  }
}

function updateToggles(mode: LocaleMode) {
  const locale: Locale = root.dataset.locale === 'ru' ? 'ru' : 'en';
  const labels: Record<LocaleMode, string> = {
    auto: locale === 'ru' ? 'АВТО' : 'AUTO',
    en: 'EN',
    ru: 'RU',
  };
  const modeLabel =
    locale === 'ru'
      ? mode === 'auto'
        ? 'авто'
        : mode
      : mode === 'auto'
        ? 'automatic'
        : mode;
  document.querySelectorAll<HTMLButtonElement>('[data-lang-toggle]').forEach((button) => {
    button.textContent = labels[mode];
    button.dataset.mode = mode;
    const label =
      locale === 'ru'
        ? `Язык: ${modeLabel}. Нажмите, чтобы изменить.`
        : `Language: ${modeLabel}. Click to change.`;
    button.setAttribute('aria-label', label);
    button.setAttribute('title', label);
  });
}

function applyLocale(locale: Locale) {
  root.dataset.locale = locale;
  root.lang = locale;
  updateMeta(locale);
  updateToggles(normalizeMode(root.dataset.localeMode));
}

function setLocaleMode(mode: LocaleMode, persist = true) {
  root.dataset.localeMode = mode;
  if (persist) {
    try {
      localStorage.setItem(LOCALE_KEY, mode);
    } catch (_) {
      /* The selected mode still applies for this page. */
    }
  }
  closeSearch();
  const locale = resolveLocale(mode);
  applyLocale(locale);
  const live = document.getElementById('live-region');
  if (live) {
    live.textContent =
      locale === 'ru' ? 'Язык: русский.' : 'Language: English.';
  }
}

document.querySelectorAll<HTMLButtonElement>('[data-lang-toggle]').forEach((button) => {
  button.addEventListener('click', () => {
    const mode = normalizeMode(root.dataset.localeMode);
    setLocaleMode(mode === 'auto' ? 'en' : mode === 'en' ? 'ru' : 'auto');
  });
});

window.addEventListener('languagechange', () => {
  if (normalizeMode(root.dataset.localeMode) === 'auto') {
    setLocaleMode('auto', false);
  }
});

// Let wide tables scroll on narrow screens.
document.querySelectorAll<HTMLElement>('.prose table').forEach((table) => {
  const wrapper = document.createElement('div');
  wrapper.className = 'table-scroll';
  table.parentNode?.insertBefore(wrapper, table);
  wrapper.appendChild(table);
});

// Highlight the section that sits under the header in every table of contents.
const TOC_OFFSET = 150;

document.querySelectorAll<HTMLElement>('[data-toc-nav]').forEach((nav) => {
  const scope = nav.closest<HTMLElement>('[data-lang]');
  const links = Array.from(nav.querySelectorAll<HTMLAnchorElement>('a[data-toc-link]'));
  const entries = links
    .map((link) => {
      const id = decodeURIComponent(link.hash.slice(1));
      const target = scope?.querySelector<HTMLElement>(`#${CSS.escape(id)}`);
      return target ? { link, target } : null;
    })
    .filter((entry): entry is { link: HTMLAnchorElement; target: HTMLElement } => !!entry);

  if (!entries.length) return;

  const update = () => {
    if (nav.offsetParent === null) return;
    let current: HTMLAnchorElement | null = null;
    for (const entry of entries) {
      if (entry.target.getBoundingClientRect().top - TOC_OFFSET <= 0) {
        current = entry.link;
      } else {
        break;
      }
    }
    const bottom =
      window.innerHeight + window.scrollY >=
      document.documentElement.scrollHeight - 2;
    if (bottom) current = entries[entries.length - 1].link;
    links.forEach((link) => link.classList.toggle('is-active', link === current));
  };

  update();
  window.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update);
});

type PagefindResultData = {
  url: string;
  excerpt: string;
  meta: { title?: string };
};

type PagefindModule = {
  options?: (options: { bundlePath: string }) => Promise<void> | void;
  search: (query: string) => Promise<{
    results: Array<{ data: () => Promise<PagefindResultData> }>;
  }>;
};

const dialogs = Array.from(
  document.querySelectorAll<HTMLDialogElement>('[data-search-dialog]'),
);

const openButtons = document.querySelectorAll<HTMLElement>('[data-search-open]');

let pagefindPromise: Promise<PagefindModule> | null = null;

async function loadPagefind(): Promise<PagefindModule> {
  if (!pagefindPromise) {
    pagefindPromise = (async () => {
      const module = (await import(
        /* @vite-ignore */ `${base}pagefind/pagefind.js`
      )) as PagefindModule;
      await module.options?.({ bundlePath: `${base}pagefind/` });
      return module;
    })();
  }
  return pagefindPromise;
}

function message(target: HTMLElement | null, text: string) {
  if (!target) return;
  target.replaceChildren();
  const paragraph = document.createElement('p');
  paragraph.className = 'search-message';
  paragraph.textContent = text;
  target.appendChild(paragraph);
}

function currentDialog(): HTMLDialogElement | undefined {
  const locale = root.dataset.locale === 'ru' ? 'ru' : 'en';
  return dialogs.find((dialog) => dialog.dataset.lang === locale);
}

function openSearch() {
  const dialog = currentDialog();
  if (!dialog) return;
  dialog.showModal();
  const input = dialog.querySelector<HTMLInputElement>('[data-search-input]');
  window.setTimeout(() => input?.focus(), 20);
}

function closeSearch() {
  dialogs.forEach((dialog) => {
    if (dialog.open) dialog.close();
  });
}

openButtons.forEach((button) => {
  button.addEventListener('click', openSearch);
});

document.addEventListener('keydown', (event) => {
  const target = event.target as HTMLElement | null;
  const typing =
    target instanceof HTMLInputElement ||
    target instanceof HTMLTextAreaElement ||
    target?.isContentEditable;

  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault();
    openSearch();
  } else if (event.key === '/' && !typing && !dialogs.some((dialog) => dialog.open)) {
    event.preventDefault();
    openSearch();
  }
});

dialogs.forEach((dialog) => {
  const input = dialog.querySelector<HTMLInputElement>('[data-search-input]');
  const results = dialog.querySelector<HTMLElement>('[data-search-results]');
  const closeButton = dialog.querySelector<HTMLElement>('[data-search-close]');
  const messages = {
    empty: dialog.dataset.empty ?? 'Type at least two characters.',
    loading: dialog.dataset.loading ?? 'Searching…',
    unavailable: dialog.dataset.unavailable ?? 'Search is unavailable.',
    noResults: dialog.dataset.noResults ?? 'No results.',
  };

  closeButton?.addEventListener('click', () => dialog.close());

  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close();
  });

  let searchTimer: number | undefined;

  async function runSearch(query: string) {
    const value = query.trim();
    if (value.length < 2) {
      message(results, messages.empty);
      return;
    }

    message(results, messages.loading);

    try {
      const pagefind = await loadPagefind();
      const search = await pagefind.search(value);
      const items = await Promise.all(
        search.results.slice(0, 8).map((result) => result.data()),
      );

      if (!results) return;
      results.replaceChildren();
      if (!items.length) {
        message(results, messages.noResults.replace('{query}', value));
        return;
      }

      items.forEach((item) => {
        const link = document.createElement('a');
        link.className = 'search-result';
        link.href = item.url;

        const title = document.createElement('span');
        title.className = 'search-result__title';
        title.textContent = item.meta.title || item.url;

        const excerpt = document.createElement('span');
        excerpt.className = 'search-result__excerpt';
        excerpt.innerHTML = item.excerpt;

        link.append(title, excerpt);
        link.addEventListener('click', closeSearch);
        results.appendChild(link);
      });
    } catch (_) {
      message(results, messages.unavailable);
    }
  }

  input?.addEventListener('input', () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => {
      void runSearch(input.value);
    }, 160);
  });

  dialog.addEventListener('close', () => {
    if (input) input.value = '';
    message(results, messages.empty);
  });
});

applyLocale(root.dataset.locale === 'ru' ? 'ru' : 'en');
