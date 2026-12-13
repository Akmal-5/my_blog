# My Blog API (v2)

REST API для блога на **FastAPI** + **SQLAlchemy 2 (async)** + **PostgreSQL**.
Пользователи регистрируются, входят по JWT, публикуют посты (с картинкой) и комментируют чужие и свои посты.

> Это **только backend** (JSON API). Фронтенда в репозитории нет. Интерактивная документация открывается сама: `/docs` (Swagger) и `/redoc`.

Запуск одной командой: `docker compose up --build`, затем http://localhost:8000/docs.

---

## Содержание

1. [Возможности](#возможности)
2. [Технологии](#технологии)
3. [Быстрый старт](#быстрый-старт)
4. [Docker: как это устроено](#docker-как-это-устроено)
5. [Конфигурация](#конфигурация)
6. [Миграции (Alembic)](#миграции-alembic)
7. [Структура проекта и архитектура](#структура-проекта-и-архитектура)
8. [База данных](#база-данных)
9. [Аутентификация](#аутентификация)
10. [API: эндпоинты](#api-эндпоинты)
11. [Формат ошибок](#формат-ошибок)
12. [Загрузка картинок](#загрузка-картинок)
13. [Примеры запросов (curl)](#примеры-запросов-curl)
14. [Как добавить новую функцию](#как-добавить-новую-функцию)

---

## Возможности

- Регистрация, просмотр, изменение и удаление своего аккаунта.
- Вход по нику и паролю, выдача пары токенов (access + refresh), обновление access-токена.
- Посты: лента с пагинацией, просмотр одного, создание, изменение и удаление (только автор).
- Картинка к посту: загрузка с проверкой формата и размера, замена, раздача как статики. Файл удаляется с диска при замене картинки и при удалении поста.
- Комментарии к постам: список с пагинацией, создание, изменение и удаление (только автор комментария).
- Пароли хранятся только в виде хеша Argon2.
- Запуск в Docker одной командой: база данных, миграции и приложение поднимаются вместе.

**Что не входит в проект:** смена и сброс пароля, подтверждение email, роли и модерация.

## Технологии

| Что | Чем |
|---|---|
| Язык | Python **3.11+** (в Docker-образе 3.12) |
| Веб-фреймворк | FastAPI (`fastapi[standard]`, внутри Uvicorn) |
| ORM | SQLAlchemy 2.x, асинхронный режим |
| СУБД / драйвер | PostgreSQL, драйвер `asyncpg` (в Docker образ `postgres:17-alpine`) |
| Миграции | Alembic |
| Валидация и настройки | Pydantic v2, pydantic-settings |
| JWT | PyJWT (алгоритм HS256) |
| Хеш паролей | pwdlib + Argon2 |
| Картинки | Pillow |
| Зависимости | Poetry (`pyproject.toml`, `poetry.lock`) |
| Контейнеры | Docker, Docker Compose |

---

## Быстрый старт

Есть два способа. Самый простой: Docker.

### Вариант 1. Docker (рекомендуется)

Нужен только [Docker](https://docs.docker.com/get-docker/) с Compose v2.

**1. Откройте `.env.docker` и замените значения** (подробности в разделе [Конфигурация](#конфигурация)):

```env
POSTGRES_DB=my_blog
POSTGRES_USER=blog
POSTGRES_PASSWORD=ВАШ_ПАРОЛЬ
database_url=postgresql+asyncpg://blog:ВАШ_ПАРОЛЬ@db:5432/my_blog
secret_key=ДЛИННАЯ_СЛУЧАЙНАЯ_СТРОКА
```

Пароль в `POSTGRES_PASSWORD` и в `database_url` должен быть **одинаковым**.

**2. Запустите:**

```bash
docker compose up --build
```

Compose сам поднимет базу, применит миграции и запустит приложение.

**3. Готово:**

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

Остановить: `Ctrl+C` (или `docker compose down`, если запускали с `-d`).

### Вариант 2. Локально, без Docker

**1. Что нужно заранее**

- Python 3.11 или новее
- [Poetry](https://python-poetry.org/docs/#installation)
- Запущенный PostgreSQL

**2. Создайте пользователя и базу данных**

```sql
CREATE USER blog WITH PASSWORD 'your_password';
CREATE DATABASE my_blog OWNER blog;
```

**3. Установите зависимости**

```bash
poetry install --no-root
```

`--no-root` нужен потому, что проект не пакет, а приложение (код лежит в папке `app/`).

**4. Создайте `.env`**

```bash
cp .env.example .env
```

Впишите свои значения:

```env
database_url=postgresql+asyncpg://blog:your_password@localhost:5432/my_blog
secret_key=ДЛИННАЯ_СЛУЧАЙНАЯ_СТРОКА
```

**5. Примените миграции**

```bash
poetry run alembic upgrade head
```

**6. Запустите сервер**

```bash
poetry run fastapi dev
```

Точка входа `app.main:app` уже прописана в `pyproject.toml` (`[tool.fastapi]`).
Альтернатива: `poetry run uvicorn app.main:app --reload`.

Адреса те же: http://127.0.0.1:8000, `/docs`, `/redoc`.

> Приложение **не запустится**, если нет `.env` (или переменных окружения) с `database_url` и `secret_key`: настройки обязательные, значений по умолчанию нет.

---

## Docker: как это устроено

В репозитории лежат четыре файла:

| Файл | Назначение |
|---|---|
| `Dockerfile` | Сборка образа приложения |
| `docker-compose.yml` | Три сервиса: база, миграции, приложение |
| `.env.docker` | Настройки для всех сервисов Compose |
| `.dockerignore` | Что не попадает в образ (`.env`, `.git`, `uploads`, кэши и т. д.) |

### Образ приложения (`Dockerfile`)

Сборка в два этапа:

1. **builder**: ставит Poetry и устанавливает только основные зависимости (`poetry install --no-root --only main`) в виртуальное окружение `/opt/venv`.
2. **итоговый образ** `python:3.12-slim`: копирует готовое окружение и код (`app/`, `alembic/`, `alembic.ini`). Poetry и инструменты сборки в него не попадают.

Дополнительно:

- приложение работает от **непривилегированного пользователя** `app` (uid 10001);
- папка `/app/uploads` создаётся заранее и принадлежит этому пользователю;
- `HEALTHCHECK` раз в 30 секунд запрашивает `/docs`;
- команда запуска: `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

### Сервисы (`docker-compose.yml`)

```
db  ──(здоров)──►  migrate  ──(успешно завершился)──►  app
```

| Сервис | Что делает |
|---|---|
| `db` | PostgreSQL (`postgres:17-alpine`). Данные в томе `db_data`. Healthcheck: `pg_isready` |
| `migrate` | Одноразовый сервис: выполняет `alembic upgrade head` и завершается. Стартует, когда `db` здорова |
| `app` | Само приложение на порту `8000`. Стартует только после успешных миграций. Картинки лежат в томе `uploads_data` (`/app/uploads`) |

Все три сервиса читают настройки из `.env.docker`.
Порт базы данных наружу **не публикуется**: к ней можно обратиться только из других контейнеров Compose (хост `db`).

### Полезные команды

```bash
# собрать и запустить (в фоне)
docker compose up --build -d

# статус сервисов (у app должно быть healthy)
docker compose ps

# логи приложения
docker compose logs -f app

# повторно применить миграции вручную
docker compose run --rm migrate

# остановить (данные и картинки сохраняются)
docker compose down

# остановить и УДАЛИТЬ данные: базу и загруженные картинки
docker compose down -v
```

Заметки:

- Код копируется в образ при сборке. После изменения кода запускайте `docker compose up --build`.
- Новые миграции создаются локально (см. [Миграции](#миграции-alembic)), затем образ пересобирается: `docker compose up --build`.
- Значения `POSTGRES_*` применяются только при **первом** создании тома `db_data`. Если позже изменить пароль в `.env.docker`, существующая база его не получит: нужно либо сменить пароль внутри PostgreSQL, либо пересоздать том (`docker compose down -v`, данные будут потеряны).
- Чтобы подключиться к базе с хоста (psql, DBeaver), добавьте сервису `db` в `docker-compose.yml` публикацию порта: `ports: ["5432:5432"]`.

---

## Конфигурация

Настройки читает `app/core/config.py`. Источники значений: переменные окружения и файл `.env` в корне проекта. Имена переменных не зависят от регистра.

| Переменная | Обязательна | Описание |
|---|---|---|
| `database_url` | да | Строка подключения SQLAlchemy к PostgreSQL |
| `secret_key` | да | Секрет для подписи JWT |
| `upload_file` | нет | Папка для загруженных картинок. По умолчанию `<корень проекта>/uploads` (в Docker `/app/uploads`) |

### Локальный запуск: `.env`

```env
database_url=postgresql+asyncpg://USER:PASSWORD@localhost:5432/my_blog
secret_key=ДЛИННАЯ_СЛУЧАЙНАЯ_СТРОКА
```

### Docker: `.env.docker`

| Переменная | Для кого | Описание |
|---|---|---|
| `POSTGRES_DB` | образ `postgres` | Имя создаваемой базы |
| `POSTGRES_USER` | образ `postgres` | Пользователь базы |
| `POSTGRES_PASSWORD` | образ `postgres` | Пароль пользователя |
| `database_url` | приложение и миграции | Должна совпадать с `POSTGRES_*`, хост всегда `db`, порт `5432` |
| `secret_key` | приложение | Секрет для подписи JWT |

### Требования

- Схема URL именно **`postgresql+asyncpg://`**: приложение асинхронное, другой драйвер не подойдёт.
- Если в пароле есть спецсимволы (`@`, `:`, `/`, `#`), закодируйте их в `database_url` (`@` → `%40`). В `POSTGRES_PASSWORD` пароль пишется как есть.
- Сгенерировать секрет: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- **Не копируйте `.env.docker` в `.env`.** Файл `.env` принимает только настройки приложения (`database_url`, `secret_key`, `upload_file`); лишние ключи вроде `POSTGRES_*` вызовут ошибку валидации при старте. В Docker это не мешает: там переменные приходят из окружения, а не из файла.
- **Никогда не коммитьте `.env`** (он в `.gitignore`) и не коммитьте `.env.docker` с реальными паролями. Если секрет утёк, смените его: все выданные токены станут недействительными.

---

## Миграции (Alembic)

Alembic берёт адрес БД не из `alembic.ini` (там заглушка `sqlalchemy.url`, она не используется), а из `database_url` через `app/core/config.py`.

```bash
# применить все миграции
poetry run alembic upgrade head

# создать новую миграцию по изменениям в моделях
poetry run alembic revision --autogenerate -m "short description"

# откатить одну миграцию назад
poetry run alembic downgrade -1

# текущая версия БД
poetry run alembic current
```

Важно:

- Запускайте именно команду `alembic` (через `poetry run`), а не `python -m alembic`: папка `alembic/` в корне проекта перекрывает установленный пакет.
- Новые модели нужно импортировать в `app/models/__init__.py` и в `alembic/env.py`, иначе `--autogenerate` их не увидит.
- Перед применением всегда просматривайте сгенерированный файл миграции.
- В Docker миграции применяет сервис `migrate` при каждом `docker compose up`.

---

## Структура проекта и архитектура

```
my_blog_v_2/
├── app/
│   ├── main.py              # создание FastAPI, подключение роутеров, раздача /uploads
│   ├── api/
│   │   ├── dependencies.py  # зависимости: сервисы, разбор JWT, текущий пользователь
│   │   ├── exception_handlers.py  # доменные ошибки -> HTTP-ответы
│   │   └── routes/          # HTTP-слой: users, auth, posts, comments
│   ├── service/             # бизнес-логика, проверки прав, commit транзакции
│   ├── repositories/        # SQL-запросы (select/add/delete), без commit
│   ├── models/              # SQLAlchemy-модели: User, Post, Comment
│   ├── schemas/             # Pydantic-схемы запросов и ответов, пагинация
│   ├── core/
│   │   ├── config.py        # настройки
│   │   ├── security.py      # хеш паролей, создание JWT
│   │   └── exceptions.py    # собственные исключения приложения
│   ├── db/
│   │   ├── base.py          # Base (общий id у всех таблиц)
│   │   └── session.py       # async engine, сессия, get_session
│   └── storage/image.py     # проверка, сохранение и удаление картинок
├── alembic/                 # миграции (env.py + versions/)
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.docker              # настройки для docker compose
├── .env.example             # образец .env для локального запуска
├── uploads/                 # загруженные картинки (в .gitignore)
├── pyproject.toml / poetry.lock
└── README.md
```

### Слои и путь запроса

```
HTTP запрос
   │
   ▼
routes/        принимает запрос, валидирует его через schemas, получает зависимости
   │
   ▼
service/       бизнес-правила, проверка владельца, выброс доменных ошибок, session.commit()
   │
   ▼
repositories/  только SQL через SQLAlchemy (add / delete / select / flush)
   │
   ▼
PostgreSQL
```

Правила, которых придерживается код:

- **Роуты** тонкие: никакой логики, только вызов сервиса.
- **Сервисы** владеют транзакцией: `commit()` вызывается в сервисе, а репозитории делают только `flush()`.
- **Репозитории** ничего не знают про HTTP.
- Сервисы кидают **доменные исключения** из `core/exceptions.py`, а `exception_handlers.py` превращает их в HTTP-коды (см. [Формат ошибок](#формат-ошибок)).
- Сервисы создаются на каждый запрос через `Depends(...)` и получают свою `AsyncSession` (`db/session.py::get_session`).
- Работа с файлами картинок вынесена в отдельный модуль `storage/image.py`: сервис вызывает его функции и не знает, где и как хранятся файлы.

---

## База данных

Три таблицы. У каждой есть `id` (первичный ключ, автоинкремент) из `app/db/base.py`.

```mermaid
erDiagram
    users ||--o{ posts   : "автор"
    users ||--o{ comment : "автор"
    posts ||--o{ comment : "к посту"

    users {
        int id PK
        varchar90 nickname UK
        varchar255 email UK
        varchar255 password "хеш Argon2"
    }
    posts {
        int id PK
        varchar70 title
        text content
        int user_id FK
        varchar255 image_path "имя файла, может быть NULL"
    }
    comment {
        int id PK
        text text
        int user_id FK
        int post_id FK
    }
```

Удаление каскадное (`ON DELETE CASCADE`):

- удалили пользователя → удаляются все его посты и комментарии;
- удалили пост → удаляются все его комментарии.

Название таблицы комментариев в БД: `comment` (в единственном числе), остальные во множественном: `users`, `posts`.

---

## Аутентификация

Используется JWT, схема `Authorization: Bearer <token>`.

| Токен | Срок жизни | Для чего |
|---|---|---|
| `access` | 30 минут | доступ ко всем защищённым эндпоинтам |
| `refresh` | 2 недели | **только** для `POST /auth/refresh` |

Как это работает:

1. `POST /auth/login` с `nickname` и `password`: в ответе `access_token` и `refresh_token`.
2. Защищённые запросы отправляют `Authorization: Bearer <access_token>`.
3. Когда access истёк (ответ `401`), клиент вызывает `POST /auth/refresh`, передав в заголовке **refresh**-токен, и получает новый `access_token`.
4. Refresh-токен при этом не обновляется. Когда истечёт он, нужно войти заново.

Детали:

- В токене лежат поля `sub` (id пользователя строкой), `type` (`access` или `refresh`), `iat`, `exp`. Подпись HS256, ключ `secret_key`.
- Токен неверного типа отклоняется: refresh нельзя использовать как access и наоборот.
- Вход выполняется по **нику**, а не по email.
- Время жизни токенов задано константами в `app/core/security.py`.
- В Swagger UI нажмите **Authorize** и вставьте access-токен (без слова `Bearer`).

---

## API: эндпоинты

Колонка «Auth»: 🔓 открытый, 🔒 нужен access-токен, 🔁 нужен refresh-токен.

### Users: `/users`

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| POST | `/users` | 🔓 | Регистрация | `201` |
| GET | `/users/{user_id}` | 🔓 | Получить пользователя по id | `200` |
| PATCH | `/users/me` | 🔒 | Изменить свой ник и/или email | `200` |
| DELETE | `/users/me` | 🔒 | Удалить свой аккаунт (вместе с постами и комментариями) | `204` |

- `POST /users`: тело `{ "nickname", "email", "password" }`. `nickname` 3–90 символов, `email` корректный (до 255), `password` 8–255 символов.
- `PATCH /users/me`: необязательные `nickname` и `email`. Поля со значением `null` или не переданные игнорируются. Если ник или email заняты, вернётся `409`.
- Ответ пользователя: `{ "id", "nickname", "email" }`.
- Смены пароля в API нет.

### Auth: `/auth`

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| POST | `/auth/login` | 🔓 | Вход: `{ "nickname", "password" }` | `200` + `{ access_token, refresh_token }` |
| POST | `/auth/refresh` | 🔁 | Новый access-токен | `200` + `{ access_token }` |

### Posts: `/posts`

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| GET | `/posts` | 🔓 | Лента постов, новые сверху | `200` |
| POST | `/posts` | 🔒 | Создать пост | `201` |
| GET | `/posts/{post_id}` | 🔓 | Один пост целиком | `200` |
| PATCH | `/posts/{post_id}` | 🔒 | Изменить свой пост | `200` |
| DELETE | `/posts/{post_id}` | 🔒 | Удалить свой пост (и его картинку с диска) | `204` |
| POST | `/posts/{post_id}/image` | 🔒 | Загрузить или заменить картинку своего поста (`multipart/form-data`, поле `file`) | `200` |

Поля и ограничения:

- `POST /posts`: тело `{ "title", "content" }`. `title` 7–70 символов, `content` не пустой.
- `PATCH /posts/{post_id}`: оба поля необязательные, ограничения те же.
- Пост: `{ "id", "title", "content", "user_id", "image_path" }`. В таком виде отдают `POST /posts`, `GET /posts/{id}`, `PATCH /posts/{id}` и `POST /posts/{id}/image`. `image_path` равен `null`, если картинки нет.
- Элемент **ленты** (`GET /posts`) короче и **без `content`**: `{ "id", "title", "image_path", "user": { "id", "nickname" } }`.
- Изменять, удалять и грузить картинку может только автор. Чужой или несуществующий пост даёт одинаково `404`.

### Comments: `/comment`

Обратите внимание: префикс в **единственном числе**, `post_id` указывается в пути.

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| GET | `/comment/{post_id}` | 🔓 | Комментарии поста, старые сверху | `200` |
| POST | `/comment/{post_id}` | 🔒 | Добавить комментарий: `{ "text" }` | `201` |
| PATCH | `/comment/{post_id}/{comment_id}` | 🔒 | Изменить свой комментарий: `{ "text" }` | `200` |
| DELETE | `/comment/{post_id}/{comment_id}` | 🔒 | Удалить свой комментарий | `204` |

- Созданный или изменённый комментарий: `{ "id", "text", "user_id" }`.
- Элемент списка: `{ "id", "text", "user": { "id", "nickname" } }`.
- Изменить или удалить можно только **свой** комментарий. Чужой, а также комментарий, который не относится к посту из адреса, даёт `404`. Автор поста чужие комментарии удалять не может.
- Если поста с таким `post_id` нет, любой из этих запросов возвращает `404`.

### Пагинация

Для `GET /posts` и `GET /comment/{post_id}` в query-параметрах:

| Параметр | По умолчанию | Ограничения |
|---|---|---|
| `page` | `1` | `>= 1` |
| `size` | `5` | от `1` до `50` |

Ответ:

```json
{
  "items": [ ... ],
  "total": 42,
  "page": 1,
  "size": 5,
  "pages": 9
}
```

Страница за пределами списка возвращает `200` с пустым `items`, а `total` и `pages` остаются корректными.

### Статика

Загруженные картинки доступны по `GET /uploads/{image_path}`, где `image_path` берётся из поля поста.

---

## Формат ошибок

Все ошибки приходят как JSON `{ "detail": ... }`.

| Код | Когда |
|---|---|
| `400` | Нарушено правило загрузки картинки (не картинка, неверный формат, больше 5 МБ) |
| `401` | Неверный логин или пароль; токен просрочен, повреждён или не того типа; токена нет |
| `404` | Пользователь, пост или комментарий не найден (или это чужой пост или комментарий при изменении и удалении) |
| `409` | Ник или email уже заняты |
| `422` | Тело или параметры запроса не прошли валидацию (стандартный ответ FastAPI, `detail` это список ошибок) |

Как это устроено: сервисы бросают исключения из `app/core/exceptions.py`, а `app/api/exception_handlers.py` переводит их в коды:

```
NotFoundError        -> 404
ConflictError        -> 409
AuthError            -> 401
ValidationAppError   -> 400
```

Тексты бизнес-ошибок написаны на русском (например, `"Пост не найден"`).

---

## Загрузка картинок

`POST /posts/{post_id}/image`, `multipart/form-data`, поле **`file`**. Нужен access-токен, пост должен принадлежать вам.

- Разрешённые форматы: **JPEG, PNG, WEBP**. Формат определяется по содержимому файла (Pillow), а не по расширению или заголовку `Content-Type`.
- Максимальный размер: **5 МБ**.
- Файл сохраняется в папку `uploads/` под случайным именем `<uuid>.<ext>`. В БД (`posts.image_path`) пишется только имя файла.
- При повторной загрузке новая картинка заменяет старую, старый файл удаляется с диска.
- При удалении поста его картинка тоже удаляется с диска.
- Если сохранить имя в БД не удалось, только что записанный файл удаляется.
- Папка `uploads/` создаётся автоматически при старте приложения.
- Путь к папке задаётся настройкой `upload_file`. В Docker это `/app/uploads`, она подключена как том `uploads_data`, поэтому картинки переживают пересоздание контейнера.

Чтобы показать картинку, откройте `/uploads/<image_path>`.

---

## Примеры запросов (curl)

```bash
BASE=http://127.0.0.1:8000

# 1. Регистрация
curl -X POST $BASE/users -H "Content-Type: application/json" \
  -d '{"nickname":"akmal","email":"akmal@example.com","password":"supersecret1"}'

# 2. Вход
curl -X POST $BASE/auth/login -H "Content-Type: application/json" \
  -d '{"nickname":"akmal","password":"supersecret1"}'
# -> {"access_token":"...","refresh_token":"..."}

ACCESS=<вставьте access_token>
REFRESH=<вставьте refresh_token>

# 3. Новый access по refresh
curl -X POST $BASE/auth/refresh -H "Authorization: Bearer $REFRESH"

# 4. Создать пост
curl -X POST $BASE/posts \
  -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" \
  -d '{"title":"Мой первый пост","content":"Привет, мир!"}'

# 5. Лента (страница 1, по 10)
curl "$BASE/posts?page=1&size=10"

# 6. Загрузить картинку к посту 1
curl -X POST $BASE/posts/1/image \
  -H "Authorization: Bearer $ACCESS" -F "file=@photo.jpg"

# 7. Комментарий к посту 1
curl -X POST $BASE/comment/1 \
  -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" \
  -d '{"text":"Отличный пост!"}'

# 8. Комментарии поста 1
curl "$BASE/comment/1?page=1&size=5"
```

При запуске через Docker адрес тот же: `http://localhost:8000`.

---

## Как добавить новую функцию

Пример: новая сущность `Tag`. Идти нужно снизу вверх по слоям.

1. **Модель**: `app/models/tag.py`, затем импорт в `app/models/__init__.py` и `alembic/env.py`.
2. **Миграция**: `alembic revision --autogenerate -m "add tags"`, проверьте файл, `alembic upgrade head`.
3. **Схемы**: `app/schemas/tags.py` (запрос и ответ, `from_attributes=True` для ответов).
4. **Репозиторий**: `app/repositories/tags.py`, только запросы, `flush()` вместо `commit()`.
5. **Сервис**: `app/service/tags.py`, правила, проверки, `commit()`, нужные ошибки из `core/exceptions.py`.
6. **Зависимость**: `get_tag_service` в `app/api/dependencies.py`.
7. **Роутер**: `app/api/routes/tags.py` и подключение `app.include_router(...)` в `app/main.py`.
8. **Docker**: после добавления миграции пересоберите образ, `docker compose up --build`.

Новая доменная ошибка: наследуйте её от `NotFoundError`, `ConflictError`, `AuthError` или `ValidationAppError`, и нужный HTTP-код выставится сам.