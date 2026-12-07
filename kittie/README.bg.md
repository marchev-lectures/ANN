<!-- kittie-product-readme -->
# 🐱 Kittie — курсови сайтове за преподаватели

**Kittie** превръща папка с учебни материали в съвременен курсов сайт в GitHub
Pages — на **български** или **английски**.

- **Методически единици** (уроци, упражнения, казуси, проекти, демонстрации,
  ресурси, публикации), описани в един `catalog.yml`
- **Учебни програми по концепции** и **обща визуална карта** с цветни пътища,
  легенда и открояване на следващите стъпки
- **Режим презентация** за клас и **„Готово ✓“** за самостоятелна работа
- **Постепенно отключване** по курсове (бутон в GitHub Actions)
- **PowerPoint → редактируеми страници**, **PDF**, **YouTube/Vimeo**, **Flash** (Ruffle)
- **Тетрадки** с *Отвори в Colab* и изпълнение в GitHub
- Страница **„За автора“**, каре **„Как да цитирате“** (ISSN/DOI), `CITATION.cff`, Zenodo
- **Един скрипт и контролен панел** — проверка, преобразуване, преглед, карта, публикуване

Версия: `VERSION` · Автор: Ангел Марчев, мл. · Лиценз: MIT · English: [README.md](README.md)

## Нов курс от този шаблон (≈ 10 минути)

1. **Ново хранилище:** горе в това хранилище натиснете **Use this template →
   Create a new repository**.
   - *Owner:* напр. **marchev-lectures** (или личния ви акаунт)
   - *Repository name:* кратко, напр. `risk` → сайтът ще е `https://<собственик>.github.io/risk/`
   - *Visibility:* **Public** (GitHub Pages е безплатен за публични хранилища)
   - → **Create repository**
2. **Клонирайте го** на компютъра си:
   ```bash
   git clone https://github.com/<собственик>/risk.git
   cd risk
   ```
3. **Настройте курса:**
   ```bash
   ./main.sh init
   ```
   Пита за **език** (bg/en), **заглавие**, **автор**, **GitHub хранилище**
   (`<собственик>/risk`) и по желание **ORCID**. Първото стартиране създава
   `.venv`. Записва заглавието и адресите в `mkdocs.yml`, слага примерния курс
   на избрания език, създава `CITATION.cff` / `.zenodo.json` и премества този
   файл в `.kittie/` (курсът получава собствен `README.md`).
4. **Външен вид (по желание):** `./main.sh brand --color "#00695c" --logo лого.png`
   (или контролният панел → „Външен вид“); попълнете `docs/about.md`.
5. **Преглед:** `./main.sh` → „Преглед на сайта“ → *отвори*.
6. **Публикуване:** `./main.sh` → **„Провери и публикувай“** (или
   `git add -A && git commit -m "Начален сайт" && git push`).
7. **Включете GitHub Pages** в новото хранилище (еднократно):
   **Settings → Pages → Build and deployment → Source: GitHub Actions**, после
   **Actions → „Публикуване на сайта“ → Run workflow**. След ~2 минути сайтът е
   на `https://<собственик>.github.io/risk/`.

Оттук нататък: добавяте материали и натискате **„Провери и публикувай“** в
`./main.sh`. Подробните ръководства са в сайта, раздел **„За преподаватели“**.

> **Без шаблон в GitHub:** разархивирайте `kittie-<версия>.zip` в нова папка,
> стъпки 3–5, после `git init -b main`, `git remote add origin
> https://github.com/<собственик>/<име>.git`, commit, `git push -u origin main`
> и стъпка 7.

> Самото шаблонно хранилище не се публикува в Pages — само курсовете от него.

## Цитиране и DOI

`./main.sh init --orcid 0000-…` създава `CITATION.cff` и `.zenodo.json`.
Свържете хранилището в [zenodo.org](https://zenodo.org) (*Log in with GitHub →
GitHub → включете хранилището*) — всяко **GitHub Release** получава безплатен
постоянен **DOI**. DOI и ISSN се попълват в `mkdocs.yml` → `extra.publication`.

## Обновяване на Kittie в съществуващ курс

Копирайте от новата версия: `hooks/`, `overrides/`, `scripts/`, `docs/assets/`
(запазете своите `brand.css`, лого и снимка), `.github/workflows/`, `main.sh`,
`preview.sh`, `edit-map.sh`, `requirements*.txt`, `VERSION`, `.kittie/`.
После `./main.sh check`.
