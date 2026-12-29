# ДЗ VPd04 «Кейс 1: API-погода», вариант 2 — кулинарный бот TheMealDB

Урок — <https://university.zerocoder.ru/pl/teach/control/lesson/view?id=349871446>

Вариант 2 (Продвинутый — адаптируй под свою задачу) — собственный бот ВКонтакте с интеграцией другого публичного API. Тема — кулинария, источник данных TheMealDB (открытый API рецептов, тестовый ключ `1` без регистрации). Вариант 1 «Погода» живёт отдельным проектом в соседней папке и в этот репозиторий не входит.

Стек — Python 3.12.10, vkbottle 4.11.0, requests 2.34.2, python-dotenv 1.2.4. Виртуальное окружение собрано из `requirements.txt`. Ключи и токены лежат в локальном `.env` и в git не попадают.

## Что сделано

- Модуль `mealdb_api.py` закрывает точки доступа TheMealDB: случайное блюдо, поиск по названию, фильтр по ингредиенту, категории и кухне, рецепт по id, список категорий и кухонь. Класс `MealDBAPI` держит сессию `requests.Session`, повторяет запросы, нормализует ответ в словари.
- Логика бота отделена от API и лежит в пакете `vk_mealdb_bot`: хендлеры, сервисы, клавиатуры и FSM-состояния.
- Бот работает через LongPoll API и открывает четыре команды с кнопками: случайное блюдо, поиск по названию, поиск по ингредиенту, категории. Пятая кнопка — помощь. Список по ингредиенту и категории переводит диалог в шаг выбора, где номер блюда открывает полный рецепт.
- Фото блюда уходит вложением через `PhotoMessageUploader`; при ошибке сети или загрузки бот отвечает текстом без фото.
- Консольная проверка `cli.py` даёт команды `categories`, `random`, `search`, `ingredient`, `category`, `demo`.
- Самопроверка `checks.py` прогоняет 25 офлайн-проверок и возвращает код 0. Диалог проверяется офлайн через настоящий роутер vkbottle: `bot_dialog.py` и `demo_dialog.py`.

## Дерево репозитория

```
mealdb_api.py              клиент TheMealDB, точки доступа и нормализация ответа
exceptions.py              MealDBError, ConfigError, APIConnectionError, APIResponseError, MealNotFoundError
config.py                  чтение .env через python-dotenv, Settings, проверка обязательных переменных
utils.py                   нормализация запросов, разбиение длинного текста
client.py                  сборка MealDBAPI из настроек .env
cli.py                     консольные команды categories, random, search, ingredient, category, demo
main.py                    точка входа python main.py, запускает бота
console.py                 UTF-8 при перенаправлении stdout и stderr
bot_dialog.py              офлайн-прогон диалога, FakeApi, событие message_new
demo_dialog.py             сценарий диалога для docs/bot_dialog_demo.txt
checks.py                  самопроверка по критериям, 25 проверок
vk_mealdb_bot/bot.py       сборка бота, LongPoll, middleware активности, журнал, лимиты остановки
vk_mealdb_bot/handlers/    menu, help, recipes и правило is_plain_text
vk_mealdb_bot/services/    meal_service, formatter, state_manager, photos
vk_mealdb_bot/keyboards/   main_keyboard и navigation_keyboard
requirements.txt           vkbottle 4.11.0, requests 2.34.2, python-dotenv 1.2.4
.env.example               пустые THEMEALDB_API_KEY и VK_BOT_TOKEN
.gitignore                 .env, venv/, __pycache__/, .vkbottle/
docs/console_output.txt    живой прогон CLI от 29.12.2026
docs/bot_dialog_demo.txt   офлайн-прогон диалога на живых данных TheMealDB
docs/checks_output.txt     вывод самопроверки из venv проекта
docs/live_run_snapshot.txt сохранённый живой прогон на сообществе «Учеба»
```

## Порядок запуска

```
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe checks.py
venv\Scripts\python.exe cli.py demo
venv\Scripts\python.exe demo_dialog.py
venv\Scripts\python.exe main.py
```

Файл `.env` лежит рядом с кодом и содержит строки `THEMEALDB_API_KEY=1`, `VK_BOT_TOKEN=...` и `VK_GROUP_ID=...`. Образец без значений — `.env.example`. Сообщество ВКонтакте должно иметь включённые «Сообщения сообщества» и «Чат-бот», иначе ВК отклоняет ответы бота кодом 912.

Запуск бота ограничивается флагами `--idle-stop` и `--max-updates`, журнал пишется в файл флагом `--log-file`. С флагом `--idle-stop 0` бот работает до Ctrl+C. Рантайм-журнал `docs/vk_live_run.txt` в git не попадает, сохранённый снимок живого прогона лежит в `docs/live_run_snapshot.txt`.

## Чем закрыт каждый пункт варианта 2

| Пункт задания | Что сделано | Что получено |
| --- | --- | --- |
| Свой бот ВК с публичным API, не погода | TheMealDB: рецепты, ингредиенты, категории | живой прогон `docs/console_output.txt`, 14 категорий, случайное блюдо |
| venv и .env без hard code | окружение из `requirements.txt`, ключ из `THEMEALDB_API_KEY` | `venv` собран, `.env` в `.gitignore` |
| API-модуль вынесен от логики бота | `mealdb_api.py` отдельно от пакета `vk_mealdb_bot` | проверки нормализации и сервиса в `checks.py` |
| LongPoll и минимум 3 команды с кнопками | 4 кнопки и помощь, FSM-состояния шагов | `docs/bot_dialog_demo.txt`, проверка клавиатуры |
| Проект на GitHub, .env в .gitignore | публичный репозиторий `DenSev-ai/API_VPd04` | `.env` не попадает в индекс git |

## Результаты прогона (29.12.2026)

- Самопроверка `checks.py` печатает `Итог: пройдено 25 из 25`, код возврата 0.
- Консольный демо-прогон `cli.py demo`: 14 категорий, случайное блюдо с ингредиентами и шагами, поиск `Arrabiata`, по ингредиенту `chicken_breast` найдено 17, категория `Seafood` — 84 блюда.
- Офлайн-прогон диалога `demo_dialog.py`: 163 строки, кнопки меню, шаги по названию, ингредиенту и категории, выбор блюда номером, помощь и запасной ответ отработали.
- Живой запуск на сообществе «Учеба» 29.12.2026: 6 сообщений обработано, остановка вручную, время работы 212.6 с (`docs/live_run_snapshot.txt`).

| Показатель | Значение |
| --- | --- |
| Категорий TheMealDB | 14 |
| Блюд по `chicken_breast` | 17 |
| Блюд категории `Seafood` | 84 |
| Проверок `checks.py` | 25 из 25 |
| Строк офлайн-диалога | 163 |
| Сообщений в живом прогоне | 6 |
| Время живого прогона | 212.6 с |

## Выводы по TheMealDB

- Фильтры `filter.php` возвращают краткие карточки без инструкции, а `search.php` и `random.php` — полный рецепт; подробности даёт `lookup.php`.
- Тестовый ключ `1` работает без регистрации и подходит для учебного проекта.
- Фото блюда отдаётся ссылкой; для отправки вложением картинка скачивается в память и грузится через `photos.getMessagesUploadServer`.
- Точное совпадение текста: `привет` совпадает, а `привет!` со знаком препинания уходит в запасной ответ.

## Что сдаётся

- Публичный репозиторий GitHub со ссылкой в ответе на урок.
- Код, `.env.example`, `requirements.txt`, `docs/` с прогонами. Файл `.env` в репозиторий не попадает.

