export const languages = {
  en: 'English',
  ru: 'Русский',
} as const;

export type Lang = keyof typeof languages;

export const ui = {
  en: {
    'site.name': 'Blender To Sprites Batch Exporter',
    'site.title': 'Blender To Sprites Batch Exporter',
    'nav.manual': 'Manual',
    'nav.releases': 'Releases',
    'nav.github': 'GitHub',
    'nav.search': 'Search',
    'nav.menu': 'Menu',
    'nav.close': 'Close',
    'nav.language': 'Language',
    'lang.en': 'English',
    'lang.ru': 'Russian',
    'search.title': 'Search the manual',
    'search.placeholder': 'Search collections, animation, naming…',
    'search.empty': 'Type at least two characters.',
    'search.loading': 'Searching…',
    'search.unavailable':
      'Search is available in the built site. Run the production build to test it.',
    'search.noResults': 'No results for {query}.',
    'search.shortcut': 'Press Ctrl K or /',
    'docs.manual': 'Manual',
    'docs.onThisPage': 'On this page',
    'docs.prev': 'Previous',
    'docs.next': 'Next',
    'docs.read': 'Read',
    'manual.title': 'Manual',
    'manual.lead':
      'Installation, collections, views, animation, output and troubleshooting.',
    'footer.manual': 'Manual',
    'footer.releases': 'Releases',
    'footer.github': 'Source',
    'footer.changelog': 'Changelog',
    'footer.license': 'GPL-3.0-or-later',
    'footer.licenseLabel': 'License',
    'footer.legal': 'Legal',
    'footer.affiliation':
      'Not affiliated with the Blender Foundation. Blender is a trademark of the Blender Foundation.',
    'footer.built': 'Built with Astro. Documentation in English and Russian.',
    'legal.title': 'Legal',
    'legal.lead': 'License and trademark notices for the add-on and this site.',
    'legal.licenseTitle': 'License',
    'legal.copyright':
      'Blender To Sprites Batch Exporter and its documentation are licensed under GPL-3.0-or-later. Copyright © {year} kirillhod.',
    'legal.trademarkTitle': 'Trademark',
    'landing.eyebrow': 'Blender 5.2+ · Batch renderer · GPL',
    'landing.title': 'Batch render Blender collections to sprites.',
    'landing.titleAccent': 'to sprites.',
    'landing.lead':
      'Frame every collection with an auto-fitted orthographic camera, render it alone and write one clean file per view, action and frame.',
    'landing.ctaManual': 'Read the manual',
    'landing.ctaDownload': 'Download latest release',
    'landing.metaVersion': 'Latest release',
    'landing.metaLicense': 'GPL-3.0-or-later',
    'landing.metaBlender': 'Blender 5.2 or newer',
    'landing.frameLabel': 'Preview canvas',
    'landing.frameStatus': '16 × 16 · RGBA',
    'landing.palette': 'Palette',
    'landing.featuresEyebrow': 'What it does',
    'landing.featuresTitle': 'A render pipeline built around collections.',
    'landing.featuresLead':
      'One collection becomes one sprite set. Views, actions and overrides stay together, so the output is predictable.',
    'landing.stepsEyebrow': 'How it works',
    'landing.stepsTitle': 'Three steps, no scene surgery.',
    'landing.stepsLead':
      'The add-on builds a temporary camera, isolates each target and restores the scene when it finishes.',
    'landing.specsEyebrow': 'At a glance',
    'landing.specsTitle': 'Built for sprite work.',
    'landing.ctaTitle': 'Start with one collection.',
    'landing.ctaLead':
      'Install the add-on, run Analyze, then export. The manual covers animation, overrides and File Output nodes in detail.',
    'landing.bandManual': 'Open the manual',
    'landing.bandDownload': 'Get the add-on',
    'landing.footerNote': 'Documentation for Blender 5.2 and newer.',
    'step.one.title': 'Collect',
    'step.one.text':
      'Put each sprite in its own collection. Select the collections you want in the target table.',
    'step.two.title': 'Check',
    'step.two.text':
      'Press Analyze. The preflight shows the canvas, planned files, collisions and missing views before anything renders.',
    'step.three.title': 'Export',
    'step.three.text':
      'Press Batch Export. The add-on isolates each collection, renders every view or frame and restores the scene.',
    'spec.one.value': '6',
    'spec.one.label': 'orthographic views',
    'spec.two.value': '∞',
    'spec.two.label': 'actions per collection',
    'spec.three.value': '1',
    'spec.three.label': 'canvas per collection',
    'spec.four.value': '0',
    'spec.four.label': 'scene changes left behind',
    'notFound.title': 'This page did not render.',
    'notFound.lead':
      'The link may be old, or the page moved. Try the manual or go back to the start.',
    'notFound.home': 'Back to home',
    'notFound.manual': 'Open the manual',
  },
  ru: {
    'site.name': 'Blender To Sprites Batch Exporter',
    'site.title': 'Blender To Sprites Batch Exporter',
    'nav.manual': 'Руководство',
    'nav.releases': 'Релизы',
    'nav.github': 'GitHub',
    'nav.search': 'Поиск',
    'nav.menu': 'Меню',
    'nav.close': 'Закрыть',
    'nav.language': 'Язык',
    'lang.en': 'Английский',
    'lang.ru': 'Русский',
    'search.title': 'Поиск по руководству',
    'search.placeholder': 'Коллекции, анимация, имена файлов…',
    'search.empty': 'Введите минимум два символа.',
    'search.loading': 'Ищу…',
    'search.unavailable':
      'Поиск работает в собранном сайте. Запустите production-сборку, чтобы проверить его.',
    'search.noResults': 'По запросу {query} ничего не найдено.',
    'search.shortcut': 'Ctrl K или /',
    'docs.manual': 'Руководство',
    'docs.onThisPage': 'На этой странице',
    'docs.prev': 'Назад',
    'docs.next': 'Далее',
    'docs.read': 'Читать',
    'manual.title': 'Руководство',
    'manual.lead':
      'Установка, коллекции, виды, анимация, вывод и решение проблем.',
    'footer.manual': 'Руководство',
    'footer.releases': 'Релизы',
    'footer.github': 'Исходники',
    'footer.changelog': 'История изменений',
    'footer.license': 'GPL-3.0-or-later',
    'footer.licenseLabel': 'Лицензия',
    'footer.legal': 'Правовая информация',
    'footer.affiliation':
      'Не связан с Blender Foundation. Blender — торговая марка Blender Foundation.',
    'footer.built': 'Сделано на Astro. Документация на английском и русском.',
    'legal.title': 'Правовая информация',
    'legal.lead': 'Лицензия и товарные знаки для аддона и этого сайта.',
    'legal.licenseTitle': 'Лицензия',
    'legal.copyright':
      'Blender To Sprites Batch Exporter и его документация распространяются по лицензии GPL-3.0-or-later. Copyright © {year} kirillhod.',
    'legal.trademarkTitle': 'Товарные знаки',
    'landing.eyebrow': 'Blender 5.2+ · Пакетный рендер · GPL',
    'landing.title': 'Пакетный рендер коллекций Blender в спрайты.',
    'landing.titleAccent': 'в спрайты.',
    'landing.lead':
      'Каждая коллекция получает автоматически подогнанную ортографическую камеру, рендерится отдельно и сохраняется одним чистым файлом на вид, экшен и кадр.',
    'landing.ctaManual': 'Открыть руководство',
    'landing.ctaDownload': 'Скачать последний релиз',
    'landing.metaVersion': 'Последний релиз',
    'landing.metaLicense': 'GPL-3.0-or-later',
    'landing.metaBlender': 'Blender 5.2 или новее',
    'landing.frameLabel': 'Canvas предпросмотра',
    'landing.frameStatus': '16 × 16 · RGBA',
    'landing.palette': 'Палитра',
    'landing.featuresEyebrow': 'Что он делает',
    'landing.featuresTitle': 'Пайплайн рендера вокруг коллекций.',
    'landing.featuresLead':
      'Одна коллекция — один набор спрайтов. Виды, экшены и оверрайды остаются вместе, поэтому результат предсказуем.',
    'landing.stepsEyebrow': 'Как это работает',
    'landing.stepsTitle': 'Три шага, без правок сцены.',
    'landing.stepsLead':
      'Аддон создаёт временную камеру, изолирует каждый target и возвращает сцену в исходное состояние.',
    'landing.specsEyebrow': 'Коротко',
    'landing.specsTitle': 'Сделано для спрайтов.',
    'landing.ctaTitle': 'Начните с одной коллекции.',
    'landing.ctaLead':
      'Установите аддон, нажмите Analyze и запустите экспорт. В руководстве подробно описаны анимация, оверрайды и File Output.',
    'landing.bandManual': 'Открыть руководство',
    'landing.bandDownload': 'Скачать аддон',
    'landing.footerNote': 'Документация для Blender 5.2 и новее.',
    'step.one.title': 'Соберите',
    'step.one.text':
      'Разложите спрайты по коллекциям и отметьте нужные коллекции в таблице targets.',
    'step.two.title': 'Проверьте',
    'step.two.text':
      'Нажмите Analyze. Preflight покажет canvas, будущие файлы, коллизии и отсутствующие виды до рендера.',
    'step.three.title': 'Экспортируйте',
    'step.three.text':
      'Нажмите Batch Export. Аддон изолирует каждую коллекцию, отрендерит виды или кадры и вернёт сцену назад.',
    'spec.one.value': '6',
    'spec.one.label': 'ортографических видов',
    'spec.two.value': '∞',
    'spec.two.label': 'экшенов на коллекцию',
    'spec.three.value': '1',
    'spec.three.label': 'canvas на коллекцию',
    'spec.four.value': '0',
    'spec.four.label': 'изменений сцены после экспорта',
    'notFound.title': 'Страница не отрендерилась.',
    'notFound.lead':
      'Ссылка могла устареть, а страница — переехать. Откройте руководство или вернитесь на главную.',
    'notFound.home': 'На главную',
    'notFound.manual': 'Открыть руководство',
  },
} as const;

export type MessageKey = keyof (typeof ui)['en'];

export function t(lang: Lang, key: MessageKey): string {
  return ui[lang][key] ?? ui.en[key];
}

export const base = import.meta.env.BASE_URL;

export function href(path = ''): string {
  const clean = path.replace(/^\/+/, '');
  return `${base.replace(/\/$/, '')}/${clean}`;
}

export function localizePath(path: string, _lang: Lang): string {
  const clean = path.replace(/^\/+|\/+$/g, '');
  return href(clean ? `${clean}/` : '');
}
