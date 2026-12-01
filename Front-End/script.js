// ============================================================
// Browser Games - front-end
// Quando o back-end Python estiver pronto, coloque a URL aqui.
// Enquanto for null, o site usa os dados de exemplo abaixo.
// ============================================================
const API_URL = "http://127.0.0.1:8000/api/jogos";

// Dados de exemplo (fictícios). O back-end deve devolver o mesmo formato:
// { id, nome, genero, preco, desconto, status }
// preco = valor cheio em reais | desconto = % (0 se não tiver) | status = ativo | atualizacoes | desativado
const JOGOS_EXEMPLO = [
  { id: 1,  nome: "Dragon Realm",      genero: "RPG",        preco: 29.9,  desconto: 0,  status: "atualizacoes" },
  { id: 2,  nome: "Pixel Tactics",     genero: "Estratégia", preco: 19.9,  desconto: 40, status: "ativo" },
  { id: 3,  nome: "Space Runner",      genero: "Ação",       preco: 0,     desconto: 0,  status: "atualizacoes" },
  { id: 4,  nome: "Farm Valley",       genero: "Simulação",  preco: 24.5,  desconto: 20, status: "ativo" },
  { id: 5,  nome: "Mystic Puzzle",     genero: "Puzzle",     preco: 9.9,   desconto: 0,  status: "desativado" },
  { id: 6,  nome: "Turbo Kart Web",    genero: "Corrida",    preco: 14.9,  desconto: 50, status: "ativo" },
  { id: 7,  nome: "Castle Defense",    genero: "Estratégia", preco: 34.9,  desconto: 0,  status: "atualizacoes" },
  { id: 8,  nome: "Ninja Dash",        genero: "Ação",       preco: 12.0,  desconto: 25, status: "desativado" },
  { id: 9,  nome: "Galaxy Traders",    genero: "Simulação",  preco: 39.9,  desconto: 10, status: "ativo" },
  { id: 10, nome: "Quest of Eldoria",  genero: "RPG",        preco: 49.9,  desconto: 30, status: "atualizacoes" },
  { id: 11, nome: "Brain Blocks",      genero: "Puzzle",     preco: 0,     desconto: 0,  status: "ativo" },
  { id: 12, nome: "Drift Masters",     genero: "Corrida",    preco: 27.9,  desconto: 0,  status: "desativado" },
];

const STATUS_TEXTO = { ativo: "Ativo", atualizacoes: "Recebe atualizações", desativado: "Desativado" };
const CORES_CAPA = ["#5b3df5", "#e0457b", "#0f8b8d", "#d9731a", "#3a6ee8", "#7b3fa0"];

let jogos = [];
let generoAtual = "Todos";

const el = {
  form: document.getElementById("form-busca"),
  busca: document.getElementById("campo-busca"),
  generos: document.getElementById("generos"),
  status: document.getElementById("filtro-status"),
  ordem: document.getElementById("ordem"),
  soDesconto: document.getElementById("so-desconto"),
  contagem: document.getElementById("contagem"),
  lista: document.getElementById("lista"),
};

const reais = (v) => v === null ? "Indisponível" : v === 0 ? "Grátis" : v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
const precoFinal = (j) => j.preco === null ? null : j.preco * (1 - j.desconto / 100);
const semAcento = (t) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

async function carregarJogos() {
  if (!API_URL) return JOGOS_EXEMPLO;
  try {
    const resp = await fetch(API_URL);
    if (!resp.ok) throw new Error("Erro " + resp.status);
    return await resp.json();
  } catch (erro) {
    console.error("Não foi possível falar com a API, usando dados de exemplo.", erro);
    return JOGOS_EXEMPLO;
  }
}

function montarGeneros() {
  const nomes = ["Todos", ...new Set(jogos.map((j) => j.genero))].sort((a, b) =>
    a === "Todos" ? -1 : b === "Todos" ? 1 : a.localeCompare(b, "pt-BR"));
  el.generos.innerHTML = "";
  nomes.forEach((nome) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "genero";
    b.textContent = nome;
    b.setAttribute("aria-pressed", nome === generoAtual);
    b.addEventListener("click", () => { generoAtual = nome; montarGeneros(); desenhar(); });
    el.generos.appendChild(b);
  });
}

function filtrar() {
  const termo = semAcento(el.busca.value.trim());
  let r = jogos.filter((j) =>
    (!termo || semAcento(j.nome).includes(termo)) &&
    (generoAtual === "Todos" || j.genero === generoAtual) &&
    (!el.status.value || j.status === el.status.value) &&
    (!el.soDesconto.checked || j.desconto > 0));

  const ordens = {
    nome: (a, b) => a.nome.localeCompare(b.nome, "pt-BR"),
    menor: (a, b) => precoFinal(a) - precoFinal(b),
    maior: (a, b) => precoFinal(b) - precoFinal(a),
    desconto: (a, b) => b.desconto - a.desconto,
  };
  return r.sort(ordens[el.ordem.value]);
}

function criarCard(j) {
  const card = document.createElement("article");
  card.className = "card";
  const temDesc = j.preco !== null && j.desconto > 0;
  card.innerHTML = `
    <div class="capa"><img loading="lazy" alt="">${temDesc ? `<span class="selo">-${j.desconto}%</span>` : ""}</div>
    <div class="corpo">
      <h3></h3>
      <p class="genero-txt"></p>
      <span class="status ${j.status}">${STATUS_TEXTO[j.status] || j.status}</span>
      <div class="preco">
        <strong>${reais(precoFinal(j))}</strong>
        ${temDesc ? `<s>${reais(j.preco)}</s>` : ""}
      </div>
    </div>`;
  const img = card.querySelector("img");
  img.alt = "Capa de " + j.nome;
  img.onerror = () => img.remove();
  if (j.imagem) img.src = j.imagem; else img.remove();
  card.querySelector("h3").textContent = j.nome;
  card.querySelector(".genero-txt").textContent = j.genero;
  card.tabIndex = 0;
  card.setAttribute("role", "button");
  card.addEventListener("click", () => abrirModal(j));
  card.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); abrirModal(j); }
  });
  return card;
}

function desenhar() {
  const resultado = filtrar();
  el.lista.innerHTML = "";
  el.contagem.textContent = resultado.length === 1 ? "1 jogo encontrado" : `${resultado.length} jogos encontrados`;
  if (!resultado.length) {
    el.lista.innerHTML = `<p class="vazio">Nenhum jogo encontrado. Tente outro nome ou limpe os filtros.</p>`;
    return;
  }
  resultado.forEach((j, i) => {
    const c = criarCard(j);
    c.style.setProperty("--i", Math.min(i, 10));
    el.lista.appendChild(c);
  });
}

el.form.addEventListener("submit", (e) => { e.preventDefault(); desenhar(); });
el.busca.addEventListener("input", desenhar);
[el.status, el.ordem, el.soDesconto].forEach((c) => c.addEventListener("change", desenhar));

const API_CUR = API_URL ? API_URL.replace("/jogos", "/curiosidade") : null;

async function mostrarCuriosidade() {
  if (!API_CUR) return;
  try {
    const r = await fetch(API_CUR);
    if (!r.ok) return;
    const c = await r.json();
    const box = document.getElementById("curiosidade");
    const img = document.getElementById("cur-img");
    if (c.imagem) img.src = c.imagem;
    img.hidden = !c.imagem;
    document.getElementById("cur-texto").textContent = c.texto;
    box.hidden = false;
    box.classList.remove("troca");
    void box.offsetWidth; // reinicia a animação
    box.classList.add("troca");
  } catch (e) {
    console.error(e);
  }
}
document.getElementById("cur-outra").addEventListener("click", mostrarCuriosidade);

const API_DEST = API_URL ? API_URL.replace("/jogos", "/destaque") : null;

async function mostrarDestaque() {
  if (!API_DEST) return;
  try {
    const r = await fetch(API_DEST);
    if (!r.ok) return;
    const j = await r.json();
    if (!j) return;
    const img = document.getElementById("dest-img");
    img.src = j.imagem || "";
    img.alt = "Capa de " + j.nome;
    img.hidden = !j.imagem;
    const temDesc = j.preco !== null && j.desconto > 0;
    document.getElementById("dest-nome").textContent = j.nome;
    document.getElementById("dest-meta").textContent =
      j.genero + " · " + (STATUS_TEXTO[j.status] || j.status) + (temDesc ? ` · -${j.desconto}%` : "");
    document.getElementById("dest-preco").textContent = reais(precoFinal(j));
    document.getElementById("dest-antigo").textContent = temDesc ? reais(j.preco) : "";
    document.getElementById("destaque").onclick = () => abrirModal(j);
    document.getElementById("destaque").hidden = false;
  } catch (e) {
    console.error(e);
  }
}

const modal = document.getElementById("modal");

function abrirModal(j) {
  const img = document.getElementById("m-img");
  img.src = j.imagem || "";
  img.hidden = !j.imagem;
  img.alt = "Capa de " + j.nome;
  document.getElementById("m-nome").textContent = j.nome;
  document.getElementById("m-generos").textContent = j.generos || j.genero;
  document.getElementById("m-resumo").textContent =
    j.resumo || "Ainda não temos um resumo para este jogo.";

  const temDesc = j.preco !== null && j.desconto > 0;
  const linhas = [
    ["Preço", reais(precoFinal(j)) + (temDesc ? ` (-${j.desconto}%)` : "")],
    ["Status", STATUS_TEXTO[j.status] || j.status],
    ["Desenvolvedora", j.desenvolvedora],
    ["Lançamento", j.lancamento],
    ["Nota no Metacritic", j.nota],
  ].filter(([, v]) => v);

  const ul = document.getElementById("m-info");
  ul.innerHTML = "";
  linhas.forEach(([k, v]) => {
    const li = document.createElement("li");
    const b = document.createElement("b");
    b.textContent = k + ": ";
    li.append(b, String(v));
    ul.appendChild(li);
  });

  document.getElementById("m-link").href = "https://store.steampowered.com/app/" + j.id + "/";
  modal.showModal();
}

document.getElementById("m-fechar").addEventListener("click", () => modal.close());
modal.addEventListener("click", (e) => { if (e.target === modal) modal.close(); });

(async function iniciar() {
  jogos = await carregarJogos();
  montarGeneros();
  desenhar();
  mostrarCuriosidade(); 
  mostrarDestaque();     
})()
