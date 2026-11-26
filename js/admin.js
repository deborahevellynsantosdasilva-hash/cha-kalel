(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); };
  var cfg = window.KALEL || {};
  var recados = [];

  if (!cfg.supabaseUrl || cfg.supabaseUrl.indexOf("COLE_") === 0 || !window.supabase) {
    $("#erroLogin").textContent = "O banco de dados ainda não foi configurado (veja COMO-PUBLICAR.md).";
    $("#fLogin").hidden = true;
    return;
  }
  var db = window.supabase.createClient(cfg.supabaseUrl, cfg.supabaseKey);

  function fmt(iso) {
    try { return new Date(iso).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", year: "2-digit", hour: "2-digit", minute: "2-digit" }); } catch (e) { return ""; }
  }
  function chave(nome) { return String(nome || "").trim().toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }

  function render() {
    var q = chave($("#busca").value);
    var lista = recados.filter(function (r) { return !q || chave(r.nome).indexOf(q) >= 0 || chave(r.texto).indexOf(q) >= 0; });
    var grupos = {}, ordem = [];
    lista.forEach(function (r) {
      var k = chave(r.nome);
      if (!grupos[k]) { grupos[k] = { nome: r.nome.trim(), itens: [] }; ordem.push(k); }
      grupos[k].itens.push(r);
    });
    var pessoas = $("#pessoas");
    pessoas.replaceChildren();
    $("#resumo").textContent = recados.length + (recados.length === 1 ? " recado" : " recados") + " · " + new Set(recados.map(function (r) { return chave(r.nome); })).size + " pessoa(s)";
    if (!lista.length) {
      var v = document.createElement("p"); v.className = "vazio";
      v.textContent = recados.length ? "Nada encontrado para essa busca." : "Ainda não chegaram recados.";
      pessoas.appendChild(v);
      return;
    }
    ordem.forEach(function (k) {
      var g = grupos[k];
      var box = document.createElement("section"); box.className = "pessoa";
      var h = document.createElement("header");
      var n = document.createElement("span"); n.textContent = g.nome;
      var c = document.createElement("span"); c.textContent = g.itens.length + (g.itens.length === 1 ? " recado" : " recados");
      h.append(n, c);
      var ul = document.createElement("ul");
      g.itens.forEach(function (r) {
        var li = document.createElement("li");
        var p = document.createElement("p"); p.className = "msg"; p.textContent = r.texto;
        var meta = document.createElement("div"); meta.className = "meta";
        var d = document.createElement("span"); d.textContent = fmt(r.criado_em);
        var del = document.createElement("button"); del.type = "button"; del.className = "del"; del.textContent = "apagar";
        del.addEventListener("click", function () { apagar(r); });
        meta.append(d, del);
        li.append(p, meta);
        ul.appendChild(li);
      });
      box.append(h, ul);
      pessoas.appendChild(box);
    });
  }

  async function carregar() {
    $("#erroLista").textContent = "";
    var r = await db.from("recados").select("*").order("criado_em", { ascending: false });
    if (r.error) { $("#erroLista").textContent = "Não foi possível carregar: " + r.error.message; return; }
    recados = r.data || [];
    // se o banco devolveu vazio mas você não é o master, as regras escondem tudo: avisamos
    render();
  }

  async function apagar(r) {
    if (!confirm("Apagar este recado de " + r.nome + "? Não dá para desfazer.")) return;
    var x = await db.from("recados").delete().eq("id", r.id);
    if (x.error) { $("#erroLista").textContent = "Não foi possível apagar: " + x.error.message; return; }
    recados = recados.filter(function (i) { return i.id !== r.id; });
    render();
  }

  function csvCell(v) { return '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"'; }
  $("#csv").addEventListener("click", function () {
    var linhas = [["Nome", "Recado", "Data"].map(csvCell).join(",")];
    recados.slice().sort(function (a, b) { return chave(a.nome) < chave(b.nome) ? -1 : chave(a.nome) > chave(b.nome) ? 1 : 0; })
      .forEach(function (r) { linhas.push([r.nome, r.texto, fmt(r.criado_em)].map(csvCell).join(",")); });
    var blob = new Blob(["﻿" + linhas.join("\r\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "recados-kalel.csv";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });

  function mostrar(logado) {
    $("#login").hidden = logado;
    $("#painel").hidden = !logado;
    if (logado) carregar();
  }

  $("#fLogin").addEventListener("submit", async function (ev) {
    ev.preventDefault();
    $("#erroLogin").textContent = "";
    var r = await db.auth.signInWithPassword({ email: $("#email").value.trim(), password: $("#senha").value });
    if (r.error) { $("#erroLogin").textContent = "E-mail ou senha incorretos."; return; }
    $("#senha").value = "";
    mostrar(true);
  });
  $("#sair").addEventListener("click", async function () { await db.auth.signOut(); recados = []; mostrar(false); });
  $("#atualizar").addEventListener("click", carregar);
  $("#busca").addEventListener("input", render);

  db.auth.getSession().then(function (r) { mostrar(!!(r.data && r.data.session)); });
})();
