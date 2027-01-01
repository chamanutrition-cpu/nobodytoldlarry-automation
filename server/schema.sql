-- Lumbli server. Safe to run again. Every table is locked: only the server function (service role) can read or write.
create table if not exists public.plans(
  plan text primary key, call_day int not null, call_month int not null, max_call int not null,
  checks_day int not null, tests_day int not null, hellos_total int not null);
insert into public.plans values
  ('guest', 0,     0,     0,    8,  4, 2),   -- no account yet: lessons, sentence checks, the 2-minute hello
  ('free',  600,   3600,  600,  30, 20,3),   -- 10 minutes a day, 60 a month
  ('tester',1800,  18000, 1500, 60, 40,5),
  ('owner', 7200,  90000, 1500, 200,99,50)
on conflict (plan) do nothing;
create table if not exists public.settings(k text primary key, v int not null);
insert into public.settings values ('open',1),('call_day_all',36000),('checks_day_all',2000) on conflict (k) do nothing;
create table if not exists public.people(
  id uuid primary key references auth.users(id) on delete cascade,
  plan text not null default 'free' references public.plans(plan),
  consent_at timestamptz, consent_v int, created_at timestamptz not null default now());
create table if not exists public.progress(
  id uuid primary key references auth.users(id) on delete cascade,
  state jsonb not null, rev bigint not null default 1, updated_at timestamptz not null default now());
create table if not exists public.talks(
  id uuid primary key default gen_random_uuid(), person uuid not null references auth.users(id) on delete cascade,
  kind text not null check (kind in ('coach','hello','check','test')), conv text unique,
  reserved int not null, used int, created_at timestamptz not null default now(), closed_at timestamptz);
create index if not exists talks_person on public.talks(person, created_at);
create index if not exists talks_day on public.talks(created_at);
create table if not exists public.purge(conv text primary key, added_at timestamptz not null default now(), tries int not null default 0);
alter table public.plans enable row level security; alter table public.settings enable row level security;
alter table public.people enable row level security; alter table public.progress enable row level security;
alter table public.talks enable row level security; alter table public.purge enable row level security;
revoke all on public.plans, public.settings, public.people, public.progress, public.talks, public.purge from public, anon, authenticated;
grant select, insert, update, delete on public.plans, public.settings, public.people, public.progress, public.talks, public.purge to service_role;

-- what a person has used and has left. Days are counted in Toronto time.
create or replace function public.lb_left(p uuid, guest boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare L public.plans; d0 timestamptz := date_trunc('day', now() at time zone 'America/Toronto') at time zone 'America/Toronto';
  m0 timestamptz := date_trunc('month', now() at time zone 'America/Toronto') at time zone 'America/Toronto'; cd int; cm int; ck int; ts int; he int; pr public.people;
begin
  insert into public.people(id) values (p) on conflict do nothing; select * into pr from public.people where id = p;
  select * into L from public.plans where plan = case when guest then 'guest' else pr.plan end;
  select coalesce(sum(coalesce(used, reserved)) filter (where kind = 'coach' and created_at >= d0), 0),
         coalesce(sum(coalesce(used, reserved)) filter (where kind = 'coach' and created_at >= m0), 0),
         count(*) filter (where kind = 'check' and created_at >= d0), count(*) filter (where kind = 'test' and created_at >= d0),
         (select count(*) from public.talks where person = p and kind = 'hello' and coalesce(used, reserved) > 0)
    into cd, cm, ck, ts, he from public.talks where person = p and created_at >= least(m0, d0);
  return jsonb_build_object('plan', L.plan, 'call_day', L.call_day, 'call_month', L.call_month, 'max_call', L.max_call,
    'call', greatest(0, least(L.call_day - cd, L.call_month - cm)), 'month_left', greatest(0, L.call_month - cm),
    'check', greatest(0, L.checks_day - ck), 'test', greatest(0, L.tests_day - ts), 'hello', greatest(0, L.hellos_total - he),
    'consent', pr.consent_v);
end $$;

-- asks for one talk. The lock makes two taps at the same moment wait for each other.
create or replace function public.lb_claim(p uuid, guest boolean, k text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare left_ jsonb; d0 timestamptz := date_trunc('day', now() at time zone 'America/Toronto') at time zone 'America/Toronto'; r int; n int; i uuid;
begin
  perform pg_advisory_xact_lock(hashtextextended('lb_all', 0));
  if (select v from public.settings where settings.k = 'open') <> 1 then return jsonb_build_object('no', 'closed'); end if;
  left_ := public.lb_left(p, guest);
  if left_->>'consent' is null then return jsonb_build_object('no', 'consent'); end if;
  if k = 'coach' then
    if guest then return jsonb_build_object('no', 'account'); end if;
    select count(*) into n from public.talks where person = p and used is null and created_at >= now() - interval '20 minutes' and kind = k and reserved = 0;
    if n >= 4 then return jsonb_build_object('no', 'wait'); end if;
    r := least((left_->>'call')::int, (left_->>'max_call')::int);
    if r < 60 then return jsonb_build_object('no', case when (left_->>'month_left')::int < 60 then 'month' else 'day' end, 'left', left_); end if;
    select coalesce(sum(coalesce(used, reserved)), 0) into n from public.talks where kind in ('coach','hello') and created_at >= d0;
    if n + r > (select v from public.settings where settings.k = 'call_day_all') then return jsonb_build_object('no', 'busy'); end if;
  elsif k in ('check','test','hello') then
    r := case k when 'hello' then 210 else 0 end;
    select count(*) into n from public.talks where person = p and used is null and created_at >= now() - interval '20 minutes' and kind = 'hello' and reserved = 0;
    if k = 'hello' and n >= 4 then return jsonb_build_object('no', 'wait'); end if;
    if (left_->>k)::int < 1 then return jsonb_build_object('no', case when guest then 'account' else 'day' end, 'left', left_); end if;
    select case when k = 'hello' then 0 else count(*) end into n from public.talks where kind in ('check','test') and created_at >= d0;
    if n >= (select v from public.settings where settings.k = 'checks_day_all') then return jsonb_build_object('no', 'busy'); end if;
    if k = 'hello' then select coalesce(sum(coalesce(used, reserved)), 0) into n from public.talks where kind in ('coach','hello') and created_at >= d0;
      if n + r > (select v from public.settings where settings.k = 'call_day_all') then return jsonb_build_object('no', 'busy'); end if; end if;
  else return jsonb_build_object('no', 'kind'); end if;
  insert into public.talks(person, kind, reserved) values (p, k, r) returning id into i;
  return jsonb_build_object('id', i, 'sec', r);
end $$;

-- saves progress. base = the version this phone started from. If another phone saved in between, nothing is overwritten.
create or replace function public.lb_push(p uuid, base bigint, s jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c public.progress;
begin
  if pg_catalog.length(s::text) > 3000000 then return jsonb_build_object('no', 'big'); end if;
  perform pg_advisory_xact_lock(hashtextextended('lb_p' || p::text, 0));
  select * into c from public.progress where id = p;
  if not found then insert into public.progress(id, state) values (p, s); return jsonb_build_object('rev', 1); end if;
  if c.rev <> base then return jsonb_build_object('no', 'newer', 'rev', c.rev, 'state', c.state); end if;
  update public.progress set state = s, rev = rev + 1, updated_at = now() where id = p;
  return jsonb_build_object('rev', c.rev + 1);
end $$;
create or replace function public.lb_forget(p uuid) returns void language sql security definer set search_path = '' as $$
  insert into public.purge(conv) select conv from public.talks where person = p and conv is not null on conflict do nothing $$;
revoke all on function public.lb_left(uuid, boolean), public.lb_claim(uuid, boolean, text), public.lb_push(uuid, bigint, jsonb), public.lb_forget(uuid) from public, anon, authenticated;
grant execute on function public.lb_left(uuid, boolean), public.lb_claim(uuid, boolean, text), public.lb_push(uuid, bigint, jsonb), public.lb_forget(uuid) to service_role;
