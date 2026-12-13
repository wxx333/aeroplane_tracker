# Самолеты в воздушном пространстве стран

Курсовая работа. Программа получает координаты стран из
[Nominatim](https://nominatim.org/release-docs/latest/api/Overview/), самолеты над ними из
[OpenSky Network](https://openskynetwork.github.io/opensky-api/rest.html), сохраняет все в PostgreSQL
и отвечает на запросы через класс `DBManager`.

## Установка и запуск

Нужны Python 3.10+ и запущенный PostgreSQL.

```bash
poetry install                  # или: pip install -r requirements.txt
cp .env.example .env            # впишите пароль от PostgreSQL
poetry run python main.py       # или: python main.py
```

База данных и таблицы создаются автоматически. При каждом запуске данные обновляются.

### Доступ к OpenSky

Без авторизации доступно 400 кредитов в сутки. Запрос по одной стране стоит от 1 до 4 кредитов,
поэтому на 12 стран хватает нескольких запусков. Чтобы получить 4000 кредитов, создайте API-клиент
в личном кабинете OpenSky и впишите `client_id` и `client_secret` в `.env`.

## Структура

```
main.py               точка входа
src/config.py         настройки и список стран
src/models.py         Country, Aeroplane
src/api/              абстракции и клиенты Nominatim, OpenSky
src/services.py       сбор данных
src/db/schema.py      создание БД и таблиц
src/db/loader.py      заполнение таблиц
src/db/db_manager.py  класс DBManager
src/interface.py      консольное меню
tests/                тесты
```

## Таблицы

| Таблица      | Содержимое                                    | Ключи                              |
|--------------|-----------------------------------------------|------------------------------------|
| `countries`  | страны и их координаты                        | PK `country_id`, уникальное `name` |
| `aeroplanes` | состояние самолетов                           | PK `icao24`                        |
| `airspace`   | какие самолеты находятся над какими странами  | PK и FK `country_id`, `icao24`     |

Воздушное пространство приближенно задается прямоугольником координат из Nominatim. Прямоугольники
соседних стран пересекаются, поэтому один самолет может относиться к нескольким странам. Связь
«многие ко многим» не дает дублировать самолет и искажать среднюю скорость.

## Методы DBManager

| Метод                                  | Результат                                      |
|----------------------------------------|------------------------------------------------|
| `get_countries_and_aeroplanes_count()` | все страны и число самолетов (включая 0)       |
| `get_all_aeroplanes()`                 | все самолеты                                   |
| `get_avg_speed()`                      | средняя скорость, м/с                          |
| `get_aeroplanes_with_higher_speed()`   | самолеты быстрее среднего                      |
| `get_aeroplanes_with_keyword(keyword)` | поиск по части позывного, без учета регистра   |

Позывной начинается с кода авиакомпании ICAO: `ACA` — Air Canada, `DLH` — Lufthansa.

## Проверки

```bash
poetry run pytest
poetry run flake8 .
poetry run mypy .
```

Тесты базы данных создают и заполняют отдельную БД `aeroplanes_test` и пропускаются,
если PostgreSQL недоступен.

Данные карт © участники [OpenStreetMap](https://www.openstreetmap.org/copyright).
