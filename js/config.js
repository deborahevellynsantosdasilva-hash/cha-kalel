// Configurações do site.
window.KALEL = {
  // Data do chá (ano, mês 1-12, dia). O horário ainda está "a definir", então a contagem vai até o início do dia.
  data: { ano: 2026, mes: 12, dia: 11 },

  // Banco de dados dos recados (Supabase). Veja o passo a passo em COMO-PUBLICAR.md.
  // A chave "publishable"/"anon" é pública por natureza: a segurança vem das regras do banco (supabase/setup.sql).
  supabaseUrl: "COLE_AQUI_A_URL_DO_PROJETO",
  supabaseKey: "COLE_AQUI_A_CHAVE_PUBLICA"
};
