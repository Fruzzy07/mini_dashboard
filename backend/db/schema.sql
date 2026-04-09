create table if not exists public.orders (
  order_id bigint primary key,
  external_id text unique,
  customer_first_name text,
  customer_last_name text,
  phone text,
  email text,
  city text,
  delivery_address text,
  status text,
  order_type text,
  order_method text,
  total_price numeric(14,2) not null default 0,
  currency text not null default 'KZT',
  created_at timestamptz,
  updated_at timestamptz,
  source text,
  payload jsonb not null default '{}'::jsonb,
  synced_at timestamptz not null default now()
);

create index if not exists idx_orders_created_at on public.orders(created_at);
create index if not exists idx_orders_city on public.orders(city);
create index if not exists idx_orders_total_price on public.orders(total_price);

create table if not exists public.high_value_notifications (
  id bigserial primary key,
  order_id bigint not null unique references public.orders(order_id) on delete cascade,
  price numeric(14,2) not null,
  city text,
  telegram_message_id bigint,
  notified_at timestamptz not null default now()
);

create or replace view public.daily_order_stats as
select
  date_trunc('day', created_at)::date as day,
  count(*)::int as orders_count,
  coalesce(sum(total_price), 0)::numeric(14,2) as revenue
from public.orders
where created_at is not null
group by 1
order by 1;

