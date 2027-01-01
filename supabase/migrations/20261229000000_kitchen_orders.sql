-- 深夜靈魂廚房：付款單
-- 資料放在 kitchen 這一區，網頁和訪客都讀不到；只有後台程式 kitchen-pay 能用最下面那幾個函式。
-- 整份可以重複執行，不會弄壞已經有的付款單。

create schema if not exists kitchen;

create table if not exists kitchen.orders (
  no        text primary key check (no ~ '^K22(-[0-9A-HJKMNP-TV-Z]{4}){3}$'),   -- 付款編號，也是客人之後再打開指令頁的鑰匙
  plan      text not null check (plan in ('A', 'B')),                            -- A 完整版 888；B 完整版＋小菲助理 1,980
  amount    integer not null check (amount > 0),
  state     text not null default 'new' check (state in ('new', 'waiting', 'paid', 'failed', 'closed')),   -- closed：退款以後人工關掉，不會再自己打開
  terms     text not null,                                                       -- 客人同意的是哪一版購買須知
  made_at   timestamptz not null default now(),                                  -- 按下結帳、同意購買須知的時間
  paid_at   timestamptz,
  trade_no  text,                                                                -- PAYUNi 那邊的序號
  pay_type  text,                                                                -- 付款方式
  pay_info  jsonb,                                                               -- 轉帳或超商繳費：要繳到哪裡
  asked_at  timestamptz,                                                         -- 上一次主動去問 PAYUNi 的時間
  opened_at timestamptz,                                                         -- 第一次打開指令的時間（談退費時看得出有沒有交付）
  opens     integer not null default 0,
  taken_at  timestamptz,                                                         -- 第一次複製或下載成功的時間；過 24 小時，指令頁就關閉
  mails     integer not null default 0                                           -- 寄過幾次信（沒寄成的也算）
);
alter table kitchen.orders add column if not exists taken_at timestamptz;
alter table kitchen.orders add column if not exists mails integer not null default 0;
create index if not exists orders_made_at on kitchen.orders (made_at);

create table if not exists kitchen.prompts (
  plan       text primary key check (plan in ('A', 'B')),
  body       text not null check (length(body) > 1000),
  updated_at timestamptz not null default now()
);

create table if not exists kitchen.log (                                         -- 每張付款單發生過什麼事，出問題時查得到
  id   bigint generated always as identity primary key,
  at   timestamptz not null default now(),
  no   text,
  what text not null,
  note text
);

alter table kitchen.orders  enable row level security;
alter table kitchen.prompts enable row level security;
alter table kitchen.log     enable row level security;
revoke all on schema kitchen from public, anon, authenticated;
revoke all on all tables in schema kitchen from public, anon, authenticated;

-- 開一張付款單
create or replace function public.kitchen_order_new(p_no text, p_plan text, p_amount integer, p_terms text)
returns text language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from kitchen.orders where state = 'new' and made_at > now() - interval '10 minutes') >= 150 then return 'busy'; end if;   -- 有人惡意一直開單才會碰到
  delete from kitchen.orders where state = 'new' and made_at < now() - interval '60 days';
  insert into kitchen.orders (no, plan, amount, terms) values (p_no, p_plan, p_amount, p_terms);
  return 'ok';
end $$;

-- 記下 PAYUNi 說的結果。已經付款的、人工關掉的，不會被重複或晚到的通知改掉；金額不對的不算付款
create or replace function public.kitchen_order_settle(p_no text, p_amount integer, p_state text, p_trade_no text, p_pay_type text, p_pay_info jsonb, p_from text)
returns text language plpgsql security definer set search_path = '' as $$
declare o kitchen.orders;
begin
  select * into o from kitchen.orders where no = p_no for update;
  if not found then
    insert into kitchen.log (no, what, note) values (p_no, 'lost', p_from);
    return 'lost';
  end if;
  if o.amount is distinct from p_amount then
    insert into kitchen.log (no, what, note) values (p_no, 'mismatch', p_from || '：應收 ' || o.amount || '，收到 ' || coalesce(p_amount::text, '？'));
    return 'mismatch';
  end if;
  if o.state in ('paid', 'closed') then return o.state; end if;
  update kitchen.orders set
    state = p_state, trade_no = coalesce(p_trade_no, trade_no), pay_type = coalesce(p_pay_type, pay_type),
    pay_info = case when p_state = 'waiting' then coalesce(p_pay_info, pay_info) end,
    paid_at = case when p_state = 'paid' then now() end
  where no = p_no;
  if o.state is distinct from p_state then insert into kitchen.log (no, what, note) values (p_no, p_state, p_from); end if;
  return p_state;
end $$;

-- 指令頁來拿指令：收到錢的才給；還沒收到的，順便說現在該不該再去問 PAYUNi（八秒最多一次）
create or replace function public.kitchen_order_open(p_no text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare o kitchen.orders; t text; ask boolean;
begin
  select * into o from kitchen.orders where no = p_no for update;
  if not found then return jsonb_build_object('state', 'lost'); end if;
  if o.state = 'closed' then return jsonb_build_object('state', 'closed', 'plan', o.plan); end if;
  if o.state = 'paid' and o.taken_at < now() - interval '24 hours' then return jsonb_build_object('state', 'used', 'plan', o.plan); end if;
  if o.state = 'paid' then
    select body into t from kitchen.prompts where plan = o.plan;
    if t is not null then update kitchen.orders set opens = opens + 1, opened_at = coalesce(opened_at, now()) where no = p_no; end if;
    return jsonb_build_object('state', 'paid', 'plan', o.plan, 'text', t);
  end if;
  ask := o.asked_at is null or o.asked_at < now() - interval '8 seconds';
  if ask then update kitchen.orders set asked_at = now() where no = p_no; end if;
  return jsonb_build_object('state', o.state, 'plan', o.plan, 'amount', o.amount, 'pay', o.pay_info, 'ask', ask);
end $$;

-- 客人第一次把指令複製（或下載）走：開始算 24 小時。之後再複製，時間不會重算
create or replace function public.kitchen_order_taken(p_no text)
returns text language plpgsql security definer set search_path = '' as $$
begin
  update kitchen.orders set taken_at = now() where no = p_no and state = 'paid' and taken_at is null;
  if found then insert into kitchen.log (no, what) values (p_no, 'taken'); end if;
  return 'ok';
end $$;

-- 要寄信：收到錢、還沒關閉、寄不到六次的，才給指令。信箱、稱呼、生日都不記。p_fail 有寫，就只是記下這次為什麼沒寄成
create or replace function public.kitchen_order_mail(p_no text, p_fail text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare o kitchen.orders; t text;
begin
  if p_fail is not null then
    insert into kitchen.log (no, what, note) values (p_no, 'mailfail', left(p_fail, 60));
    return jsonb_build_object('state', 'noted');
  end if;
  select * into o from kitchen.orders where no = p_no for update;
  if not found then return jsonb_build_object('state', 'lost'); end if;
  if o.state <> 'paid' then return jsonb_build_object('state', o.state); end if;
  if o.taken_at < now() - interval '24 hours' then return jsonb_build_object('state', 'used'); end if;
  if o.mails >= 6 then return jsonb_build_object('state', 'full'); end if;
  select body into t from kitchen.prompts where plan = o.plan;
  if t is null then return jsonb_build_object('state', 'late'); end if;
  update kitchen.orders set mails = mails + 1, opened_at = coalesce(opened_at, now()) where no = p_no;
  insert into kitchen.log (no, what) values (p_no, 'mail');
  return jsonb_build_object('state', 'go', 'plan', o.plan, 'text', t);
end $$;

revoke all on function public.kitchen_order_new(text, text, integer, text) from public, anon, authenticated;
revoke all on function public.kitchen_order_settle(text, integer, text, text, text, jsonb, text) from public, anon, authenticated;
revoke all on function public.kitchen_order_open(text) from public, anon, authenticated;
revoke all on function public.kitchen_order_taken(text) from public, anon, authenticated;
revoke all on function public.kitchen_order_mail(text, text) from public, anon, authenticated;
grant execute on function public.kitchen_order_new(text, text, integer, text) to service_role;
grant execute on function public.kitchen_order_settle(text, integer, text, text, text, jsonb, text) to service_role;
grant execute on function public.kitchen_order_open(text) to service_role;
grant execute on function public.kitchen_order_taken(text) to service_role;
grant execute on function public.kitchen_order_mail(text, text) to service_role;
