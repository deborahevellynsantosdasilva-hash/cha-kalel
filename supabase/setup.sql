-- Rode este arquivo UMA vez no Supabase: SQL Editor > New query > colar > Run.
-- ANTES de rodar, troque SEU-EMAIL@EXEMPLO.COM (nas 2 linhas abaixo) pelo e-mail do seu login master.

create table if not exists public.recados (
  id uuid primary key default gen_random_uuid(),
  nome text not null check (char_length(btrim(nome)) between 1 and 30),
  texto text not null check (char_length(btrim(texto)) between 1 and 280),
  criado_em timestamptz not null default now()
);

alter table public.recados enable row level security;

-- Qualquer convidado pode ENVIAR um recado (mas não ler nem apagar).
drop policy if exists "convidados enviam" on public.recados;
create policy "convidados enviam" on public.recados
  for insert to anon, authenticated
  with check (true);

-- Só o master (pelo e-mail do login) pode LER os recados.
drop policy if exists "master le" on public.recados;
create policy "master le" on public.recados
  for select to authenticated
  using ((auth.jwt() ->> 'email') = 'SEU-EMAIL@EXEMPLO.COM');

-- Só o master pode APAGAR.
drop policy if exists "master apaga" on public.recados;
create policy "master apaga" on public.recados
  for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'SEU-EMAIL@EXEMPLO.COM');

-- Permissões de acesso pela API (necessárias quando o projeto foi criado sem "acesso automático a novas tabelas").
-- Mesmo com essas permissões, as regras de linha acima continuam valendo.
grant usage on schema public to anon, authenticated;
grant insert on public.recados to anon, authenticated;
grant select, delete on public.recados to authenticated;
