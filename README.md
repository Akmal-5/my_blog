# My Blog API (v2)

REST API для блога на **FastAPI** + **SQLAlchemy 2 (async)** + **MySQL/MariaDB**.
Пользователи регистрируются, входят по JWT, публикуют посты (с картинкой) и комментируют чужие и свои посты.

> Это **только backend** (JSON API). Фронтенда в репозитории нет. Интерактивная документация открывается сама: `/docs` (Swagger) и `/redoc`.

---

## Содержание

1. [Возможности](#возможности)
2. [Технологии](#технологии)
3. [Быстрый старт](#быстрый-старт)
4. [Конфигурация (.env)](#конфигурация-env)
5. [Миграции (Alembic)](#миграции-alembic)
6. [Структура проекта и архитектура](#структура-проекта-и-архитектура)
7. [База данных](#база-данных)
8. [Аутентификация](#аутентификация)
9. [API: эндпоинты](#api-эндпоинты)
10. [Формат ошибок](#формат-ошибок)
11. [Загрузка картинок](#загрузка-картинок)
12. [Примеры запросов (curl)](#примеры-запросов-curl)
13. [Известные проблемы и ограничения](#известные-проблемы-и-ограничения)
14. [Как добавить новую функцию](#как-добавить-новую-функцию)

---

## Возможности

- Регистрация, просмотр, изменение и удаление своего аккаунта.
- Вход по нику и паролю, выдача пары токенов (access + refresh), обновление access-токена.
- Посты: список с пагинацией, просмотр одного, создание, изменение и удаление (только автор).
- Картинка к посту: загрузка с проверкой формата и размера, раздача как статики.
- Комментарии к постам: список с пагинацией, создание, изменение и удаление (только автор комментария).
- Пароли хранятся только в виде хеша Argon2.

## Технологии

| Что | Чем |
|---|---|
| Язык | Python **3.11+** |
| Веб-фреймворк | FastAPI (`fastapi[standard]`, внутри Uvicorn) |
| ORM | SQLAlchemy 2.x, асинхронный режим |
| СУБД / драйвер | MySQL или MariaDB, драйвер `asyncmy` |
| Миграции | Alembic |
| Валидация и настройки | Pydantic v2, pydantic-settings |
| JWT | PyJWT (алгоритм HS256) |
| Хеш паролей | pwdlib + Argon2 |
| Картинки | Pillow |
| Зависимости | Poetry (`pyproject.toml`, `poetry.lock`) |

> Миграции в проекте написаны под **MySQL/MariaDB** (в них используются диалект `mysql` и имя ограничения `posts_ibfk_1`). На PostgreSQL или SQLite они без правок не заработают.

---

## Быстрый старт

### 1. Что нужно заранее

- Python 3.11 или новее
- [Poetry](https://python-poetry.org/docs/#installation)
- Запущенный MySQL или MariaDB и пустая база данных

### 2. Создайте базу данных

```sql
CREATE DATABASE my_blog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Установите зависимости

```bash
poetry install --no-root
```

`--no-root` нужен потому, что проект не пакет, а приложение (код лежит в папке `app/`).

### 4. Создайте `.env`

```bash
cp .env.example .env
```

Откройте `.env` и впишите свои значения (см. [Конфигурация](#конфигурация-env)).

### 5. Примените миграции

```bash
poetry run alembic upgrade head
```

### 6. Запустите сервер

```bash
poetry run fastapi dev
```

Точка входа `app.main:app` уже прописана в `pyproject.toml` (`[tool.fastapi]`).
Альтернатива: `poetry run uvicorn app.main:app --reload`.

Готово:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

> Приложение **не запустится**, если нет `.env` или в нём нет `database_url` / `secret_key`: настройки обязательные, значений по умолчанию нет.

---

## Конфигурация (.env)

Настройки читает `app/core/config.py` из файла `.env` в корне проекта. Имена переменных не зависят от регистра.

| Переменная | Обязательна | Описание |
|---|---|---|
| `database_url` | да | Строка подключения SQLAlchemy к БД |
| `secret_key` | да | Секрет для подписи JWT |
| `upload_file` | нет | Папка для загруженных картинок. По умолчанию `<корень проекта>/uploads` |

Пример `.env`:

```env
database_url=mysql+asyncmy://USER:PASSWORD@localhost:3306/my_blog
secret_key=ДЛИННАЯ_СЛУЧАЙНАЯ_СТРОКА
```

Требования:

- Схема URL именно **`mysql+asyncmy://`**: приложение асинхронное, другой драйвер не подойдёт.
- Если в пароле есть спецсимволы (`@`, `:`, `/`, `#`), закодируйте их в URL (`@` → `%40`).
- Сгенерировать секрет: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- **Никогда не коммитьте `.env`.** Он уже в `.gitignore`. Если секрет утёк, смените его: все выданные токены станут недействительными.

---

## Миграции (Alembic)

Alembic берёт адрес БД не из `alembic.ini` (там заглушка `sqlalchemy.url`, она не используется), а из `database_url` в `.env` через `app/core/config.py`.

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

Цепочка миграций (от первой к последней):

```
fb7edc9ed726  create new tables   (users, posts, comment)
46a3b9277704  update id           (пустая)
00a3af4079f1  update              (пересоздаёт FK posts.user_id)
a41354446116  update table post   (FK posts.user_id с ON DELETE CASCADE)
34b017c269e1  update table users  (email и password до VARCHAR(255))
3cf4f4352cf8  add image to post   (posts.image_path)   <- head
```

Важно: новые модели нужно импортировать в `app/models/__init__.py` и в `alembic/env.py`, иначе `--autogenerate` их не увидит.
Откаты (`downgrade`) некоторых миграций (`00a3af4079f1`, `a41354446116`) могут не сработать: там не заданы имена FK. Надёжно работает только `upgrade`.

---

## Структура проекта и архитектура

```
my_blog_v_2/
├── app/
│   ├── main.py              # создание FastAPI, подключение роутеров, /uploads
│   ├── api/
│   │   ├── dependencies.py  # зависимости: сервисы, разбор JWT, текущий пользователь
│   │   ├── exception_handlers.py  # доменные ошибки -> HTTP-ответы
│   │   └── routes/          # HTTP-слой: users, auth, posts, comments
│   ├── service/             # бизнес-логика, проверки прав, commit транзакции
│   ├── repositories/        # SQL-запросы (select/add/delete), без commit
│   ├── models/              # SQLAlchemy-модели: User, Post, Comment
│   ├── schemas/             # Pydantic-схемы запросов и ответов
│   ├── core/
│   │   ├── config.py        # настройки из .env
│   │   ├── security.py      # хеш паролей, создание JWT
│   │   └── exceptions.py    # собственные исключения приложения
│   ├── db/
│   │   ├── base.py          # Base (общий id у всех таблиц)
│   │   └── session.py       # async engine, сессия, get_session
│   └── storage/image.py     # проверка и сохранение/удаление картинок
├── alembic/                 # миграции (env.py + versions/)
├── alembic.ini
├── uploads/                 # загруженные картинки (в .gitignore)
├── pyproject.toml / poetry.lock
├── .env.example
└── README.md
```

### Слои и путь запроса

```
HTTP запрос
   │
   ▼
routes/      принимает запрос, валидирует его через schemas, получает зависимости
   │
   ▼
service/     бизнес-правила, проверка владельца, выброс доменных ошибок, session.commit()
   │
   ▼
repositories/  только SQL через SQLAlchemy (add / delete / select / flush)
   │
   ▼
MySQL
```

Правила, которых придерживается код:

- **Роуты** тонкие: никакой логики, только вызов сервиса.
- **Сервисы** владеют транзакцией: `commit()` вызывается в сервисе, а репозитории делают только `flush()`.
- **Репозитории** ничего не знают про HTTP.
- Сервисы кидают **доменные исключения** из `core/exceptions.py`, а `exception_handlers.py` превращает их в HTTP-коды (см. [Формат ошибок](#формат-ошибок)).
- Сервисы создаются на каждый запрос через `Depends(...)` и получают свою `AsyncSession` (`db/session.py::get_session`).

### Особенности именований

В коде есть опечатки в именах. Они рабочие, но при поиске по проекту пригодятся:

| В коде | Подразумевается |
|---|---|
| `CommetService` | сервис комментариев |
| `CommentNotGoundError` | «комментарий не найден» |
| `reouter_auth` (в `main.py`) | роутер авторизации |
| `repo_get_posts` в `CommentRepository` | получение **комментариев** поста |
| `CommentScrol` | страница комментариев |
| `upload_file` (настройка) | путь к **папке** загрузок |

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

1. `POST /auth/login` с `nickname` и `password` → в ответе `access_token` и `refresh_token`.
2. Защищённые запросы отправляют `Authorization: Bearer <access_token>`.
3. Когда access истёк (ответ `401 Token expired`), клиент вызывает `POST /auth/refresh`, передав в заголовке **refresh**-токен, и получает новый `access_token`.
4. Refresh-токен при этом не обновляется. Когда истечёт он, нужно войти заново.

Детали:

- В токене лежат поля `sub` (id пользователя строкой), `type` (`access` или `refresh`), `iat`, `exp`. Подпись HS256, ключ `secret_key`.
- Токен неверного типа отклоняется: refresh нельзя использовать как access и наоборот.
- Вход выполняется по **нику**, а не по email.
- В Swagger UI нажмите **Authorize** и вставьте access-токен (без слова `Bearer`).

---

## API: эндпоинты

Колонка «Auth»: 🔓 открытый, 🔒 нужен access-токен, 🔁 нужен refresh-токен.

### Users — `/users`

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| POST | `/users` | 🔓 | Регистрация | `201` + `UserRead` |
| GET | `/users/{user_id}` | 🔓 | Получить пользователя по id | `200` + `UserRead` |
| PATCH | `/users/me` | 🔒 | Изменить свой ник и/или email | `200` + `UserRead` |
| DELETE | `/users/me` | 🔒 | Удалить свой аккаунт (вместе с постами и комментариями) | `204` |

Поля и ограничения:

- `POST /users`: `nickname` 3–90 символов, `email` корректный (до 255), `password` 8–255 символов.
- `PATCH /users/me`: необязательные `nickname` (до 90) и `email`. Поля со значением `null` или не переданные игнорируются. Если ник или email заняты, вернётся `409`.
- `UserRead`: `{ "id", "nickname", "email" }`.
- Смены пароля в API нет.

### Auth — `/auth`

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| POST | `/auth/login` | 🔓 | Вход: `{ "nickname", "password" }` | `200` + `{ access_token, refresh_token }` |
| POST | `/auth/refresh` | 🔁 | Новый access-токен | `200` + `{ access_token }` |

### Posts — `/posts`

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| GET | `/posts` | 🔓 | Лента постов, новые сверху | `200` + `PostPage` |
| POST | `/posts` | 🔒 | Создать пост | `200` + `PostShort` |
| GET | `/posts/{post_id}` | 🔓 | Один пост целиком | `200` + `PostShort` |
| PATCH | `/posts/{post_id}` | 🔒 | Изменить свой пост | `200` + `PostShort` |
| DELETE | `/posts/{post_id}` | 🔒 | Удалить свой пост | `204` |
| POST | `/posts/{post_id}/image` | 🔒 | Загрузить картинку к своему посту (`multipart/form-data`, поле `file`) | `200` |

Поля и ограничения:

- `PostCreate`: `title` 7–70 символов, `content` не пустой.
- `PostUpdate`: оба поля необязательные, те же ограничения.
- `PostShort`: `{ id, title, content, user_id, image_path }`. Именно её отдают `POST /posts`, `GET /posts/{id}`, `PATCH /posts/{id}`.
- В **ленте** (`GET /posts`) элементы короче и **без `content`**: `{ id, title, image_path, user: { id, nickname } }`.
- Изменять, удалять и грузить картинку может только автор. Чужой или несуществующий пост даёт одинаково `404`.

### Comments — `/comment`

Обратите внимание: префикс в **единственном числе**, `post_id` указывается в пути.

| Метод | Путь | Auth | Описание | Успех |
|---|---|---|---|---|
| GET | `/comment/{post_id}` | 🔓 | Комментарии поста, старые сверху | `200` + `CommentScrol` |
| POST | `/comment/{post_id}` | 🔒 | Добавить комментарий: `{ "text" }` | `201` + `ResponseComment` |
| PATCH | `/comment/{post_id}/{comment_id}` | 🔒 | Изменить свой комментарий: `{ "text" }` | `200` + `ResponseComment` |
| DELETE | `/comment/{post_id}/{comment_id}` | 🔒 | Удалить свой комментарий | `204` |

- `ResponseComment`: `{ id, text, user_id }`.
- Элемент списка: `{ id, text, user: { id, nickname } }`.
- Изменить или удалить можно только **свой** комментарий. Чужой даёт `404`. Автор поста чужие комментарии удалять не может.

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

### Статика

Загруженные картинки доступны по `GET /uploads/{image_path}`, где `image_path` берётся из поля поста.

---

## Формат ошибок

Все ошибки приходят как JSON `{ "detail": ... }`.

| Код | Когда |
|---|---|
| `400` | Нарушено правило загрузки картинки (не картинка, неверный формат, больше 5 МБ) |
| `401` | Неверный логин/пароль; токен просрочен, повреждён или не того типа; токена нет |
| `404` | Пользователь, пост или комментарий не найден (или это чужой пост/комментарий при изменении и удалении) |
| `409` | Ник или email уже заняты |
| `422` | Тело или параметры запроса не прошли валидацию (стандартный ответ FastAPI, `detail` — список ошибок) |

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

`POST /posts/{post_id}/image`, `multipart/form-data`, поле **`file`**.

- Разрешённые форматы: **JPEG, PNG, WEBP**. Формат определяется по содержимому файла (Pillow), а не по расширению или `Content-Type`.
- Максимальный размер: **5 МБ**.
- Файл сохраняется в папку `uploads/` под случайным именем `<uuid>.<ext>`. В БД (`posts.image_path`) пишется только имя файла.
- При повторной загрузке старая картинка должна заменяться новой.
- Папка `uploads/` создаётся автоматически при старте приложения.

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

---

## Известные проблемы и ограничения

Это реальное состояние кода на сейчас. Часть пунктов нужно исправить до продакшена.

**Баги**

1. **`delete_image` не удаляет файл** (`app/storage/image.py`). Вместо `settings.upload_file / filename` вызывается `settings.upload_file.unlink(...)`, то есть удаление **папки**, а не файла. Это приводит к ошибке при удалении поста с картинкой и при замене картинки (в обоих случаях данные в БД уже закоммичены). Исправление: `(settings.upload_file / filename).unlink(missing_ok=True)`.
2. **Удалённый пользователь остаётся «авторизованным»** до конца срока access-токена (30 минут): `get_current_user_id` только расшифровывает токен и не проверяет, что пользователь есть в БД. Например, создание поста таким токеном упадёт с `500` из-за внешнего ключа. План исправления есть в заметках разработчика: зависимость, которая достаёт пользователя из БД и при его отсутствии кидает `AuthError`.
3. **Токен с неверным `sub`** (подписан правильно, но поля нет или оно не число) даёт `500` вместо `401` (`decode_token`, `int(payload["sub"])`).
4. **`POST /posts/{id}/image` не имеет `response_model`**, формат ответа не зафиксирован схемой.

**Неточности API**

- `POST /posts` возвращает `200`, а не `201` (в отличие от `POST /users` и `POST /comment/...`).
- `GET /users/{user_id}` публичный и возвращает **email** пользователя. Если email должен быть приватным, используйте схему `UserPublic`.
- При удалении аккаунта посты удаляются каскадом в БД, но их **файлы картинок остаются** на диске.
- В `PATCH /users/me` у ника нет минимальной длины (при регистрации она 3), а у email максимум 90 (в БД 255).
- Текст комментария может быть пустой строкой (`min_length` не задан).
- Нет смены пароля, сброса пароля, подтверждения email, ролей и модерации.

**Инфраструктура**

- Нет автотестов, Dockerfile и CI.
- Нет настроенного CORS: браузерный фронтенд с другого домена работать не будет, пока не добавлен `CORSMiddleware`.
- Нет ограничения частоты запросов (rate limiting): `/auth/login` не защищён от перебора.
- Время жизни токенов и алгоритм заданы константами в `app/core/security.py`, а не в `.env`.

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

Новая доменная ошибка: наследуйте её от `NotFoundError`, `ConflictError`, `AuthError` или `ValidationAppError`, и нужный HTTP-код выставится сам.