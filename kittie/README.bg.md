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

## Нов курс (≈ 10 минути)

1. **Вземете Kittie:** в GitHub **Use this template → Create a new repository**
   (собственик, напр. организацията ви) и го клонирайте — или разархивирайте
   `kittie-<версия>.zip` в нова папка.
2. **В папката:**
   ```bash
   ./main.sh init      # език (bg/en), заглавие, автор, GitHub хранилище, ORCID
   ```
   Първото стартиране създава `.venv`. Този файл отива в `.kittie/`, а курсът
   получава собствен `README.md`.
3. **Външен вид (по желание):** `./main.sh brand --color "#00695c" --logo лого.png`;
   попълнете `docs/about.md`.
4. **Преглед:** `./main.sh` → „Преглед на сайта“ → *отвори*.
5. **Първо публикуване** (без `git init`/`remote`, ако сте ползвали *Use this template*):
   ```bash
   git init -b main
   git remote add origin https://github.com/<акаунт>/<име>.git
   git add -A && git commit -m "Начален сайт"
   git push -u origin main
   ```
6. **GitHub Pages** (еднократно): *Settings → Pages → Source: **GitHub Actions***,
   после *Actions → „Публикуване на сайта“ → Run workflow*.

Оттук нататък: `./main.sh` → **„Провери и публикувай“**. Подробните
ръководства са в сайта, раздел **„За преподаватели“**.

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
