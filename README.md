# sitedetailing

Монорепо сайтов автодетейлинга. Каждый проект — это самостоятельный 11ty сайт в своей подпапке. Стек одинаковый (Eleventy + Decap CMS + Netlify Functions + Directus как CMS-источник данных), но контент, данные и брендинг разные.

## Проекты

| Папка | Сайт | Порты (dev/prod) |
| --- | --- | --- |
| [cvit/](cvit/) | CVIT AUTO | 3001 / 3002 |
| [42studio/](42studio/) | 42 Студио | 3009 / 3011 |
| [berloga/](berloga/) | Берлога | 3007 / 3008 |
| [motorushka/](motorushka/) | Моторушка | 3015 / 3016 |

## Как вытащить один сайт

```bash
git clone https://github.com/WebAutoDesigner/sitedetailing.git
cd sitedetailing/cvit          # или любой другой проект
npm install
npm run serve
```

Или забрать только одну подпапку через sparse checkout:

```bash
git clone --filter=blob:none --no-checkout https://github.com/WebAutoDesigner/sitedetailing.git
cd sitedetailing
git sparse-checkout init --cone
git sparse-checkout set cvit
git checkout master
```

## Структура каждого проекта

```
<project>/
  _data/            # JSON-данные сайта (services, content, site)
  _includes/        # шаблоны base.njk и партиалы
  admin/            # Decap CMS (config.yml)
  images/           # изображения и фоны
  lib/              # утилиты сборки
  netlify/          # Netlify functions (форма заявок в Telegram)
  *.njk             # страницы (index, kontakty, service-parent, subservice, ...)
  style.css, script.js
  package.json
  netlify.toml
```

Сборка: `npm run build` → `_site/` (игнорируется git).
