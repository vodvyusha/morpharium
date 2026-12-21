# Morpharium

Каталог морф бородатых агам (*Pogona vitticeps*) с описаниями признаков и источниками. Проект в разработке. API уже отдаёт каталог, словарь терминов и фотографии чешуи. На стартовой странице пока только заголовок. Конструктор внешности и калькулятор наследования описаны в документации.

## Запуск

Нужны Python 3.12, Node.js 22.12+ и npm. Команды выполняются из корня проекта в двух терминалах. Для Windows вместо `.venv/bin/python` используйте `.venv\Scripts\python.exe`, для создания окружения — `py -3.12 -m venv .venv`.

**FastAPI**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.lock
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

**React и Vite**

```sh
npm --prefix frontend ci
npm --prefix frontend run dev
```

Откройте [приложение](http://127.0.0.1:5173/). Vite пересылает запросы `/api` в FastAPI. [Проверка доступности](http://127.0.0.1:5173/api/v1/health) возвращает `{"status":"ok"}`. В [каталоге](http://127.0.0.1:5173/api/v1/catalog) доступны четыре карточки, восемь определений и данные для сравнения чешуи.

При повторном запуске достаточно команд с `uvicorn` и `run dev`. База данных, токены и файл `.env` не требуются.

## Проверки

После установки зависимостей выполните `make check` или запустите команды по отдельности.

```sh
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s tests -v
npm --prefix frontend run build
```

Тесты проверяют каталог, ссылки на источники, обработку недоступных данных и соответствие примеров контракту. Для расчёта наследования пока есть только [примеры запросов и ответов](api/examples/README.md).

## Устройство проекта

| Каталог | Содержимое |
| --- | --- |
| [frontend](frontend/) | React, JavaScript, CSS, Vite |
| [backend](backend/app/) | API на Python и FastAPI |
| [api](api/openapi.yaml) | Контракт OpenAPI. Будущие операции помечены `x-stage: planned` |
| [data](docs/data.md) | Версионируемый каталог, источники и реестр изображений |
| [assets](assets/README.md) | Логотип, SVG со слоями и фотографии Hypo, Trans и Leatherback |
| [tests](tests/) | Проверки API и данных |
| [docs](docs/architecture.md) | Архитектура и ограничения модели |

Внешность не позволяет установить все пары аллелей. [Модель](docs/genetics.md) описывает вероятности для одного потомка и не предсказывает состав кладки.

## Материалы

[Рисунок 3](data/1600708-F3.jpg) из [статьи Di-Poï и Milinkovitch (2016)](https://doi.org/10.1126/sciadv.1600708) распространяется по [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Фото Egan](https://commons.wikimedia.org/wiki/File:EgantheDragon.jpg) принадлежит Egandragon и доступно по [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Trans](https://www.flickr.com/photos/kevincease/2432667897/) · Kevin Cease, [CC BY-ND 2.0](https://creativecommons.org/licenses/by-nd/2.0/), без изменений. [Leatherback](https://www.inaturalist.org/photos/743947153) · © bogboggart, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), только некоммерческое использование.

[Атрибуция и границы использования фотографий](docs/photos.md). Лицензия на код проекта пока не выбрана.
