# Notification Service

Backend-сервис для создания и отправки email-уведомлений.

Проект реализован на Python, Django и Django REST Framework.
Сервис позволяет создавать шаблоны писем, формировать рассылки, хранить получателей в базе данных, запускать отправку через фоновые задачи и отслеживать статусы отправки.

## Стек

- Python 3.13
- Django 5.2
- Django REST Framework
- PostgreSQL
- Redis
- Celery
- Docker Compose
- drf-spectacular / Swagger
- django-filter

## Возможности

- CRUD для шаблонов email-уведомлений
- Создание рассылок по списку получателей
- Хранение статусов рассылок и получателей в PostgreSQL
- Фоновая отправка писем через Celery
- Повторная отправка писем со статусом failed
- Статистика по рассылке
- Поиск, фильтрация и сортировка
- Swagger-документация API

## Основные сущности

### EmailTemplate

Шаблон письма.

Поля:
- title — название шаблона
- subject — тема письма
- body — текст письма
- created_at — дата создания
- updated_at — дата обновления

### Mailing

Рассылка.

Поля:
- template — шаблон письма
- status — статус рассылки
- created_at — дата создания
- started_at — дата запуска
- finished_at — дата завершения

Статусы рассылки:
- draft
- pending
- processing
- completed
- failed

### Recipient

Получатель рассылки.

Поля:
- mailing — рассылка
- email — email получателя
- full_name — имя получателя
- status — статус отправки
- attempts — количество попыток
- error_message — текст ошибки
- sent_at — дата успешной отправки

Статусы получателя:
- pending
- sent
- failed

## Запуск проекта

Клонировать репозиторий:

```bash
git clone <repository-url>
cd notification-service
```

Создать файл .env в корне проекта:

```env
SECRET_KEY=dev-secret-key
DEBUG=True

POSTGRES_DB=notifications
POSTGRES_USER=notifications_user
POSTGRES_PASSWORD=notifications_password
POSTGRES_HOST=db
POSTGRES_PORT=5432

CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=no-reply@example.com
```

Запустить контейнеры:

```bash
docker compose up --build
```

Выполнить миграции:

```bash
docker compose exec web python manage.py migrate
```

Создать администратора:

```bash
docker compose exec web python manage.py createsuperuser
```

## API-документация

Swagger доступен по адресу:

http://localhost:8000/api/docs/

OpenAPI schema:

http://localhost:8000/api/schema/

Админ-панель:

http://localhost:8000/admin/

## Основные эндпоинты

### Шаблоны писем

```http
GET /api/templates/
POST /api/templates/
GET /api/templates/{id}/
PUT /api/templates/{id}/
PATCH /api/templates/{id}/
DELETE /api/templates/{id}/
```

### Рассылки

```http
GET /api/mailings/
POST /api/mailings/
GET /api/mailings/{id}/
PUT /api/mailings/{id}/
PATCH /api/mailings/{id}/
DELETE /api/mailings/{id}/
```

### Запуск рассылки

```http
POST /api/mailings/{id}/start/
```

### Повторная отправка failed-получателей

```http
POST /api/mailings/{id}/retry-failed/
```

### Статистика рассылки

```http
GET /api/mailings/{id}/stats/
```

## Пример создания шаблона

```json
{
  "title": "Welcome message",
  "subject": "Добро пожаловать",
  "body": "Здравствуйте, {{ full_name }}! Это тестовое уведомление."
}
```

## Пример создания рассылки

```json
{
  "template": 1,
  "recipients": [
    {
      "email": "ivan@example.com",
      "full_name": "Иван Иванов"
    },
    {
      "email": "petr@example.com",
      "full_name": "Пётр Петров"
    }
  ]
}
```

## Фильтрация и поиск

```http
GET /api/templates/?search=welcome
GET /api/templates/?ordering=title
GET /api/mailings/?status=completed
GET /api/mailings/?template=1
GET /api/mailings/?search=welcome
GET /api/mailings/?ordering=-created_at
```

## Как работает отправка

1. Пользователь создаёт шаблон письма.
2. Пользователь создаёт рассылку и список получателей.
3. Рассылка создаётся в статусе draft.
4. При вызове /api/mailings/{id}/start/ статус меняется на pending.
5. Celery-задача переводит рассылку в processing.
6. Для каждого получателя выполняется отправка письма.
7. Получатель получает статус sent или failed.
8. Рассылка получает статус completed или failed.
9. Failed-получателей можно отправить повторно через /retry-failed/.

## Примечание по email

В проекте используется console email backend:

```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

Поэтому письма не отправляются реально, а выводятся в консоль worker-контейнера.
Это удобно для локальной разработки и демонстрации проекта.

## Makefile-команды

Для удобства в проект добавлен Makefile.

Основные команды:

```bash
make up              # запустить проект с пересборкой
make up-d            # запустить проект в фоне
make down            # остановить и удалить контейнеры
make stop            # просто остановить контейнеры
make restart         # перезапустить проект
make logs            # посмотреть все логи
make web-logs        # логи web-контейнера
make worker-logs     # логи celery worker
make makemigrations  # создать миграции
make migrate         # применить миграции
make createsuperuser # создать администратора
make test            # запустить тесты
make shell           # открыть Django shell
make bash            # зайти в web-контейнер
make ps              # посмотреть контейнеры
make clean           # удалить контейнеры и volume базы