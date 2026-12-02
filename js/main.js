(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); };
  var cfg = window.KALEL || {};

  /* ---------- contagem regressiva ---------- */
  var box = $("#contagem");
  function hm(txt, padrao) {
    var p = String(txt || padrao).split(":");
    return [Number(p[0]) || 0, Number(p[1]) || 0];
  }
  var d = cfg.data, ini = hm(d && d.inicio, "00:00"), fim = hm(d && d.fim, "23:59");
  var alvo = d ? new Date(d.ano, d.mes - 1, d.dia, ini[0], ini[1], 0) : null;
  var fimDoDia = d ? new Date(d.ano, d.mes - 1, d.dia, fim[0], fim[1], 0) : null;
  function pad(n) { return String(n).padStart(2, "0"); }

  function tick() {
    if (!alvo) { box.hidden = true; return true; }
    var agora = new Date();
    if (agora >= fimDoDia) {
      box.classList.add("done");
      $("#contagem-titulo").textContent = "O super bebê já tem festa para lembrar ♡";
      return true;
    }
    if (agora >= alvo) {
      box.classList.add("done");
      $("#contagem-titulo").textContent = "A festa do Kalel está acontecendo! ♡";
      return false;
    }
    box.classList.remove("done");
    $("#contagem-titulo").textContent = "Faltam";
    var s = Math.floor((alvo - agora) / 1000);
    $("#c-dias").textContent = Math.floor(s / 86400);
    $("#c-horas").textContent = pad(Math.floor(s % 86400 / 3600));
    $("#c-min").textContent = pad(Math.floor(s % 3600 / 60));
    $("#c-seg").textContent = pad(s % 60);
    return false;
  }
  if (!tick()) {
    var timer = setInterval(function () { if (tick()) clearInterval(timer); }, 1000);
  }

  /* ---------- destaque do menu conforme a rolagem ---------- */
  var links = Array.prototype.slice.call(document.querySelectorAll(".menu a"));
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a) { a.classList.toggle("on", a.getAttribute("href") === "#" + e.target.id); });
      });
    }, { rootMargin: "-35% 0px -55% 0px" });
    links.forEach(function (a) {
      var sec = document.querySelector(a.getAttribute("href"));
      if (sec) io.observe(sec);
    });
  }

  /* ---------- copiar chave pix ---------- */
  var pixBtn = $("#pix-copiar");
  if (pixBtn) {
    pixBtn.addEventListener("click", async function () {
      var chave = $("#pix-chave").textContent.trim(), msg = $("#pix-status");
      try {
        await navigator.clipboard.writeText(chave);
        msg.textContent = "Chave copiada! Agora é só colar no app do seu banco ♡";
      } catch (e) {
        var r = document.createRange(); r.selectNodeContents($("#pix-chave"));
        var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
        msg.textContent = "Selecionei a chave. Copie com Ctrl+C, ou toque e segure no celular.";
      }
    });
  }

  /* ---------- recados (enviados ao banco; só o master lê) ---------- */
  var form = $("#form"), status = $("#status"), btn = $("#enviar");
  function configurado() { return cfg.supabaseUrl && cfg.supabaseKey && cfg.supabaseUrl.indexOf("COLE_") < 0; }

  form.addEventListener("submit", async function (ev) {
    ev.preventDefault();
    var nome = $("#nome").value.trim(), texto = $("#texto").value.trim();
    if (!nome || !texto) { status.textContent = "Preencha o nome e o recado."; return; }
    // campo-isca: robôs preenchem, pessoas não
    if (form.elements.site && form.elements.site.value) { status.textContent = "Recado enviado ♡"; form.reset(); return; }
    if (!configurado()) { status.textContent = "Os recados ainda não foram ativados neste site."; return; }
    var ultimo = 0;
    try { ultimo = Number(localStorage.getItem("kalel-ultimo-envio") || 0); } catch (e) {}
    if (Date.now() - ultimo < 15000) { status.textContent = "Aguarde alguns segundos antes de enviar outro recado."; return; }

    btn.disabled = true;
    status.textContent = "Enviando...";
    try {
      var r = await fetch(cfg.supabaseUrl.replace(/\/$/, "") + "/rest/v1/recados", {
        method: "POST",
        headers: { "apikey": cfg.supabaseKey, "Content-Type": "application/json", "Prefer": "return=minimal" },
        body: JSON.stringify({ nome: nome, texto: texto })
      });
      if (!r.ok) throw new Error(r.status);
      try { localStorage.setItem("kalel-ultimo-envio", String(Date.now())); } catch (e) {}
      form.reset();
      status.textContent = "Recado enviado! O Kalel vai receber com muito carinho ♡";
    } catch (e) {
      status.textContent = "Não foi possível enviar agora. Tente de novo em instantes.";
    }
    btn.disabled = false;
  });
})();
