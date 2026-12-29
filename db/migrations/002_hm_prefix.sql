-- 002_hm_prefix.sql
-- schema_version 2: prefix tables with hm_ so this app can share a database,
-- keep a behavior_log view for the old live app, and record schema_version.

alter table if exists behavior_log rename to hm_points_log;
alter table if exists agreements rename to hm_agreements;
alter table if exists indicators rename to hm_indicators;
alter table if exists indicator_checkins rename to hm_indicator_checkins;
alter table if exists breaches rename to hm_breaches;

create table if not exists hm_meta (
  key text primary key,
  value text,
  updated_at timestamptz not null default now()
);

insert into hm_meta (key, value, updated_at)
values ('schema_version', '2', now())
on conflict (key) do update
set value = excluded.value,
    updated_at = excluded.updated_at;

-- Old GitHub Pages build still talks to behavior_log.
create or replace view behavior_log as
select id, created_at, child_name, points, remarks
from hm_points_log;
