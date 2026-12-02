-- Função mínima usada pela rotina que mantém o banco ativo (veja .github/workflows/manter-ativo.yml).
-- Rode UMA vez no Supabase: SQL Editor > New query > colar > Run.
create or replace function public.ping()
returns integer
language sql
stable
as $$ select 1 $$;

grant execute on function public.ping() to anon, authenticated;
