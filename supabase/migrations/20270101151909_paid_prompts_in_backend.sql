-- 專屬連結：客人拿自己的連結來，核對過才給他買的那一份指令。2027-01-01 已經裝在後台
-- 指令全文只放在後台的 kitchen.prompts（A 完整版 888，B 完整版＋小菲助理 1,980），不放進這個公開的專案
-- 整份可以重複執行，不會動到已經有的連結和付款單

create schema if not exists kitchen;

create table if not exists kitchen.prompts (                                     -- 跟第二夜的付款後台共用：A 完整版 888；B 完整版＋小菲助理 1,980
  plan       text primary key check (plan in ('A', 'B')),
  body       text not null check (length(body) > 1000),
  updated_at timestamptz not null default now()
);

create table if not exists kitchen.links (                                       -- 每一組專屬連結買的是哪一種
  token   text primary key,
  plan    text not null check (plan in ('A', 'B')),
  made_at timestamptz not null default now()
);

alter table kitchen.prompts enable row level security;
alter table kitchen.links   enable row level security;
revoke all on schema kitchen from public, anon, authenticated;
revoke all on kitchen.prompts, kitchen.links from public, anon, authenticated;

-- 付費頁來拿指令：連結是真的才給
create or replace function public.paid_prompt(input_token text, input_tier text default null)
returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare r jsonb; p text; t text;
begin
  if coalesce(length(input_token), 0) < 4 then return null; end if;
  r := to_jsonb(public.check_access_token(input_token));                         -- 用原本核對連結的那一個，規則不變
  if (r = 'true'::jsonb or r ->> 'valid' = 'true') is not true then return null; end if;
  select l.plan into p from kitchen.links l where l.token = input_token;
  p := coalesce(p, case when input_tier = '888' then 'A' else 'B' end);
  select q.body into t from kitchen.prompts q where q.plan = p;
  if t is null then return null; end if;
  return jsonb_build_object('tier', case p when 'A' then '888' else '1980' end, 'text', t);
end $$;

-- 產生連結的時候，順便記下買的是哪一種。管理密碼還是由原本的 create_access_token 檢查
create or replace function public.create_access_link(input_token text, input_display_name text, input_admin_key text, input_tier text)
returns boolean language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if coalesce(input_admin_key, '') = '' or input_tier is null or input_tier not in ('888', '1980') then return false; end if;
  if public.create_access_token(input_token => input_token, input_display_name => input_display_name, input_admin_key => input_admin_key) is not true then return false; end if;
  insert into kitchen.links (token, plan) values (input_token, case input_tier when '888' then 'A' else 'B' end)
    on conflict (token) do update set plan = excluded.plan;
  return true;
end $$;

revoke all on function public.paid_prompt(text, text) from public;
revoke all on function public.create_access_link(text, text, text, text) from public;
grant execute on function public.paid_prompt(text, text) to anon, authenticated;
grant execute on function public.create_access_link(text, text, text, text) to anon, authenticated;
