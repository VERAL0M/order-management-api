# Order Management API

Backend-сервис для управления заказами. Проект расширяет исходное приложение с регистрацией, сессиями пользователей и ролевым доступом (RBAC), добавляя доменную модель заказа, хранение в PostgreSQL и HTTP API.

## Возможности

- регистрация и вход пользователей с сессионной авторизацией;
- создание заказа с одной или несколькими позициями;
- просмотр списка заказов с фильтром по статусу и пагинацией;
- просмотр заказа с позициями;
- отмена нового заказа с указанием причины;
- подтверждение нового заказа администратором;
- проверка доступа: пользователь видит свои заказы, администратор — все.

## Стек

- Python 3.12+
- FastAPI
- SQLAlchemy и PostgreSQL
- Alembic
- Dishka для внедрения зависимостей
- RabbitMQ и FastStream (в текущей версии используются для отправки писем)
- pytest
- Docker Compose

## Архитектура

Код разделён на слои:

```text
HTTP presentation → application interactors → domain → infrastructure → PostgreSQL
```

Основная логика заказов находится в `src/auth/domain` и `src/auth/application`. HTTP-обработчики расположены в `src/auth/presentation/http/orders`, а SQLAlchemy-репозиторий и маппинги — в `src/auth/infrastructure`.

Дополнительные заметки: [`docs/architecture-notes.md`](docs/architecture-notes.md) и [`docs/order-rules.md`](docs/order-rules.md).

## Статусы и правила заказов

- `new` — заказ создан;
- `confirmed` — заказ подтверждён администратором;
- `canceled` — заказ отменён.

Из `new` заказ можно подтвердить или отменить. Подтверждённый или отменённый заказ повторно изменить нельзя. Заказ должен содержать минимум одну позицию; количество должно быть положительным, цена не может быть отрицательной.

## HTTP API
<img width="1509" height="887" alt="image" src="https://github.com/user-attachments/assets/cdb149ae-1788-4e4c-b272-7348ba613ce1" />

Swagger UI доступен по адресу `/docs` после запуска приложения.

| Метод | Путь | Назначение |
|---|---|---|
| `POST` | `/auth/signup` | Регистрация |
| `POST` | `/auth/login` | Вход и получение сессии |
| `DELETE` | `/auth/logout` | Завершение сессии |
| `POST` | `/orders/` | Создать заказ |
| `GET` | `/orders/` | Список заказов |
| `GET` | `/orders/{order_id}` | Получить заказ |
| `POST` | `/orders/{order_id}/cancel` | Отменить заказ |
| `POST` | `/orders/{order_id}/confirm` | Подтвердить заказ (admin) |

Для создания заказа передайте позиции в JSON-теле:

```json
{
  "items": [
    {
      "product_name": "Keyboard",
      "quantity": 2,
      "unit_price": "49.90"
    }
  ]
}
```

Список можно фильтровать query-параметрами `status`, `limit` и `offset`, например: `/orders/?status=new&limit=20&offset=0`. При отмене `cancel_reason` передаётся как query-параметр: `/orders/{order_id}/cancel?cancel_reason=changed%20my%20mind`.

Защищённые маршруты требуют действующую сессию. Сначала зарегистрируйтесь и войдите, затем используйте cookie сессии для запросов к заказам.

## Запуск через Docker Compose
### После настройки файла окружения, весь стек (БД, брокер и API) поднимается одной командой: docker compose --env-file .env.docker up --build

1. Установите Docker Desktop и `uv`.
2. Создайте локальный файл окружения из шаблона и заполните параметры:

   ```powershell
   Copy-Item .env.docker.example .env.docker
   ```

   В `.env.docker` заполните параметры PostgreSQL, RabbitMQ, порт API и время жизни сессии. Не публикуйте файл с секретами.

3. Поднимите PostgreSQL, RabbitMQ и API:

   ```powershell
   docker compose --env-file .env.docker up --build
   ```

4. В отдельном терминале примените миграции:

   ```powershell
   docker compose --env-file .env.docker run --rm backend alembic upgrade head
   ```

5. Откройте Swagger: `http://localhost:<BACKEND_PORT>/docs`.

Для локальной разработки скопируйте `.env.example` в `.env`, укажите доступы к локальным сервисам и установите зависимости:

```powershell
uv sync --all-groups
uv run alembic upgrade head
uv run gunicorn -c conf/gunicorn.conf.py 'auth.run:make_app()' --reload
```

## Тесты

Установите группы зависимостей проекта и запустите весь набор:

```powershell
uv sync --all-groups
uv run pytest tests/ --cov=auth --cov-report=term-missing -n auto
```

Один файл или конкретный тест:

```powershell
uv run pytest tests/unit/domain/test_order.py
uv run pytest tests/unit/domain/test_order.py::test_order_total_amount
```

Текущие тесты покрывают правила домена заказов и исходные сценарии авторизации. Интеграционные тесты репозитория и полноценное API-покрытие находятся в разработке.

## Миграции

Миграции Alembic расположены в `src/auth/infrastructure/persistence_sqla/alembic/versions`.

```powershell
uv run alembic upgrade head
uv run alembic downgrade -1
```

## Исходный проект

Проект основан на [`auth_session`](https://github.com/pavelepanov/auth_session). В этой версии поверх базовой авторизации добавлены доменная модель заказов, сценарии приложения, SQLAlchemy-репозиторий, миграции и HTTP API заказов.
