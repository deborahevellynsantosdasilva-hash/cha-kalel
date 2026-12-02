// Configurações do site.
window.KALEL = {
  // Data e horário do chá (ano, mês 1-12, dia). A contagem vai até "inicio"; depois de "fim" mostra a mensagem final.
  data: { ano: 2026, mes: 12, dia: 11, inicio: "17:00", fim: "20:30" },

  // Banco de dados dos recados (Supabase). Veja o passo a passo em COMO-PUBLICAR.md.
  // A chave "publishable"/"anon" é pública por natureza: a segurança vem das regras do banco (supabase/setup.sql).
  supabaseUrl: "https://ussthburyieriuwduffn.supabase.co",
  supabaseKey: "sb_publishable_XRBUrn23jg4Z9_DeBtvKoQ_MrSojaI5"
};
