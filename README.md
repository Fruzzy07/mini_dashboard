# GBC Analytics Mini Dashboard

Мини-система в production-minded стиле с интеграциями:
- RetailCRM (источник заказов)
- Supabase Postgres (хранилище и агрегации)
- Next.js Dashboard (деплой на Vercel)
- Telegram Bot (алерты по дорогим заказам)

## Для сдачи: промпт, затыки, решения

### Промпт

```text
You are a senior full-stack engineer and AI coding assistant.

Your task is to build a production-ready mini dashboard system integrating RetailCRM, Supabase, Vercel, and Telegram Bot.

Requirements:

1. Data ingestion:
- Load mock_orders.json (50 orders) into RetailCRM via API
- Use proper authentication and error handling
- Ensure idempotency (avoid duplicates if script reruns)

2. Data pipeline:
- Build a Python script that fetches orders from RetailCRM API
- Transform and store them into Supabase (PostgreSQL)
- Design a clean schema for orders (id, customer, city, total_price, created_at, etc.)
- Handle pagination and API limits

3. Dashboard (frontend):
- Build a simple but clean dashboard using Next.js
- Fetch data from Supabase
- Display:
  - total orders
  - total revenue
  - orders per day (line chart)
- Use a modern chart library (e.g. Recharts)
- Keep UI minimal but professional

4. Telegram bot:
- Create a bot that listens for new orders
- If order total > 50000 KZT → send notification
- Use polling or webhook (choose best approach)
- Message format:
  "🚨 High-value order: {price} KZT from {city}"

5. Deployment:
- Deploy frontend to Vercel
- Keep environment variables secure (.env)
- Provide clear setup instructions

6. Code quality:
- Modular structure (separate services: crm, db, bot)
- Use environment variables
- Add logging and error handling
- Write clean, readable code (senior-level)

7. Output:
- Provide full project structure
- Step-by-step setup guide
- Example .env file
- Commands to run everything

Think step-by-step and explain architecture decisions briefly.
Do not overcomplicate, but keep it production-minded.
```

### Где застрял и как решил

1. Ошибка RetailCRM по пагинации:
- Проблема: `limit` должен быть только `20/50/100`.
- Решение: нормализация `limit` в клиенте + исправление запроса проверки дублей.

2. Ошибка `orderType does not exist`:
- Проблема: в mock был код `eshop-individual`, которого нет в конкретном CRM-аккаунте.
- Решение: `orderType/orderMethod/status` сделаны опциональными через `.env`; отправляются только при явной настройке.

3. Сетевые сбои у бота (`10054`, `ReadTimeout`):
- Проблема: нестабильные ответы RetailCRM при частом sync.
- Решение: retry/backoff на `GET` + разделение частоты polling и full-sync (`BOT_POLL_SECONDS` и `BOT_SYNC_INTERVAL_SECONDS`).

4. Dashboard не видел переменные:
- Проблема: Next.js в `dashboard` не читал корневой `.env`.
- Решение: добавлен fallback чтения `../.env`.

5. UI графика:
- Проблема: при одной точке график выглядел грубо.
- Решение: компактный bar chart, кастомный tooltip, улучшенные отступы/ось, отключен серый hover overlay.

## Архитектурные решения (кратко)

1. Идемпотентная загрузка: `externalId` для mock-заказов генерируется детерминированно и проверяется перед созданием.
2. Надежный пайплайн: заказы из RetailCRM читаются постранично и пишутся в Supabase через upsert по `order_id`.
3. Защита от дублей в Telegram: таблица `high_value_notifications` с уникальным `order_id`.
4. Polling вместо webhook: проще и надежнее для учебного/мини-проекта.
5. Dashboard читает данные сервер-сайд, чтобы ключи Supabase не попадали в браузер.

## Структура проекта

```text
.
├─ mock_orders.json
├─ .env.example
├─ backend
│  ├─ requirements.txt
│  ├─ common
│  │  ├─ config.py
│  │  └─ logger.py
│  ├─ crm
│  │  ├─ client.py
│  │  ├─ upload_orders.py
│  │  └─ sync_to_supabase.py
│  ├─ db
│  │  ├─ schema.sql
│  │  ├─ supabase_client.py
│  │  └─ repository.py
│  └─ bot
│     ├─ notifier.py
│     └─ run_bot.py
└─ dashboard
   ├─ app
   │  ├─ layout.tsx
   │  ├─ page.tsx
   │  └─ globals.css
   ├─ components
   │  ├─ kpi-card.tsx
   │  └─ orders-chart.tsx
   └─ lib
      ├─ supabase.ts
      └─ queries.ts
```

## Схема Supabase

Выполни SQL из файла:
- `backend/db/schema.sql`

Будут созданы:
- `orders` (основная таблица заказов)
- `high_value_notifications` (дедупликация уведомлений)
- `daily_order_stats` (view для графика)

## Переменные окружения

Скопируй шаблон backend:

```bash
cp .env.example .env
```

Обязательные значения:
- `RETAILCRM_BASE_URL`
- `RETAILCRM_API_KEY`
- `RETAILCRM_SITE`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `TELEGRAM_BOT_TOKEN` (для бота)
- `TELEGRAM_CHAT_ID` (для бота)

Дополнительно:
- `RETAILCRM_TIMEOUT_SECONDS` (по умолчанию 45)
- `BOT_POLL_SECONDS` (по умолчанию 30)
- `BOT_SYNC_INTERVAL_SECONDS` (по умолчанию 300)

## Запуск проекта

### 1) Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Загрузка 50 mock-заказов в RetailCRM (идемпотентно)

```bash
cd backend
python -m crm.upload_orders
```

Повторный запуск не создает дубликаты (будет `Skipping existing order ...`).

### 3) Синхронизация RetailCRM -> Supabase

```bash
cd backend
python -m crm.sync_to_supabase
```

### 4) Запуск Telegram-бота

```bash
cd backend
python -m bot.run_bot
```

Логика алерта:
- если `total_price > HIGH_VALUE_THRESHOLD` (по умолчанию `50000`) -> отправка:
  - `🚨 High-value order: {price} KZT from {city}`

Частоты:
- проверка кандидатов: `BOT_POLL_SECONDS`
- полный sync RetailCRM: `BOT_SYNC_INTERVAL_SECONDS`

### 5) Локальный запуск Dashboard

```bash
cd dashboard
npm install
npm run dev
```

По умолчанию откроется на `http://localhost:3000` (или другом свободном порту).

## Деплой на Vercel

1. Запушь репозиторий на GitHub.
2. Импортируй проект в Vercel.
3. `Root Directory`: `dashboard`.
4. Добавь env в Vercel:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `NEXT_PUBLIC_APP_TITLE` (опционально)
5. Нажми Deploy.

## Операционные заметки

- Во всех backend-скриптах настроено логирование.
- Ошибки API логируются с контекстом.
- Upsert предотвращает дубли в базе.
- Таблица уведомлений предотвращает дубли в Telegram.

## Безопасность

Ключи/токены, которые были использованы во время разработки, рекомендуется перевыпустить перед финальной сдачей:
- RetailCRM API key
- Supabase service_role key
- Telegram bot token
