import {
  formatarDataExtenso,
  formatarEuros,
  formatarInteiroInput,
  formatarMesAno,
  formatarNumero,
  formatarTrimestre,
  parseNumero,
} from "./format.js";
import {
  CENARIOS,
  avaliarSetores,
  caixaExtraPorMilhao,
  calcularChoque,
  gerarExemploEmpresa,
} from "./model.js";

const byId = (id) => document.getElementById(id);

export function lerChoque() {
  return {
    ju: Number(byId("ju").value),
    di: Number(byId("di").value),
    eb: Number(byId("eb").value) / 100,
    va: Number(byId("va").value) / 100,
  };
}

export function aplicarCenario(cenario) {
  byId("ju").value = String(cenario.juros);
  byId("di").value = String(cenario.dias);
  byId("eb").value = String(cenario.ebitdaPct);
  byId("va").value = "100";
}

export function renderMetadados(dados) {
  byId("meta-mes").textContent = formatarMesAno(dados.trimestre);
  byId("meta-trimestre").textContent = formatarTrimestre(dados.trimestre);
  byId("meta-verificado").textContent = formatarDataExtenso(dados.verificado_em);
}

export function renderCenarios() {
  const container = byId("pre");
  container.replaceChildren(
    ...CENARIOS.map((cenario, indice) => {
      const botao = document.createElement("button");
      botao.type = "button";
      botao.dataset.i = String(indice);
      botao.textContent = cenario.nome;
      return botao;
    }),
  );
}

export function renderLinhasSetores(setores, escalaMax) {
  const container = byId("rows");
  container.replaceChildren(
    ...setores.map((setor, indice) => {
      const botao = document.createElement("button");
      botao.type = "button";
      botao.className = "row";
      botao.dataset.i = String(indice);

      const nome = document.createElement("span");
      nome.textContent = setor.n;

      const barra = document.createElement("span");
      barra.className = "bar";
      barra.style.setProperty("--um", `${100 / escalaMax}%`);

      const antes = document.createElement("i");
      antes.className = "a";
      antes.style.width = `${(setor.c / escalaMax) * 100}%`;

      const depois = document.createElement("i");
      depois.className = "d";

      barra.append(antes, depois);

      const valor = document.createElement("span");
      valor.className = "val";

      botao.append(nome, barra, valor);
      return botao;
    }),
  );
}

export function renderTabelaPartida(setores) {
  const tbody = byId("tb");
  tbody.replaceChildren(
    ...setores.map((setor) => {
      const linha = document.createElement("tr");
      const celulas = [
        { texto: setor.n, classe: "name" },
        { texto: `${formatarNumero(setor.e)}%` },
        { texto: `${formatarNumero(setor.f)}%` },
        { texto: `${formatarNumero(setor.k)}%` },
        { texto: formatarNumero(setor.c) },
        { texto: `${formatarNumero(setor.r)}%` },
        { texto: String(setor.p) },
      ];

      for (const { texto, classe } of celulas) {
        const td = document.createElement("td");
        if (classe) td.className = classe;
        td.textContent = texto;
        linha.append(td);
      }

      return linha;
    }),
  );
}

export function preencherExemploEmpresa(setor) {
  const exemplo = gerarExemploEmpresa(setor);
  byId("xe").value = formatarInteiroInput(exemplo.ebitda);
  byId("xi").value = formatarInteiroInput(exemplo.juros);
  byId("xd").value = formatarInteiroInput(exemplo.divida);
  byId("xc").value = formatarInteiroInput(exemplo.clientes);
  byId("xp").value = String(exemplo.prazo);
}

function atualizarCursores(choque) {
  byId("oju").textContent = `+${formatarNumero(choque.ju, 2)} p.p.`;
  byId("odi").textContent = `+${choque.di} dias`;
  byId("oeb").textContent = `${choque.eb ? "−" : ""}${formatarNumero(choque.eb * 100, 0)}%`;
  byId("ova").textContent = `${formatarNumero(choque.va * 100, 0)}%`;

  for (const id of ["ju", "di", "eb", "va"]) {
    const input = byId(id);
    input.style.setProperty("--p", String(Number(input.value) / Number(input.max)));
  }

  const ebPct = Number(byId("eb").value);
  document.querySelectorAll("#pre button").forEach((botao, indice) => {
    const cenario = CENARIOS[indice];
    if (cenario.marcavel) {
      const ativo =
        choque.ju === cenario.juros &&
        choque.di === cenario.dias &&
        ebPct === cenario.ebitdaPct &&
        choque.va === 1;
      botao.setAttribute("aria-pressed", String(ativo));
    }
  });
}

function atualizarEmpresa(setorSelecionado, choque) {
  const [E, I, D, C, p] = ["xe", "xi", "xd", "xc", "xp"].map((id) =>
    parseNumero(byId(id).value),
  );

  if ([E, I, D, C, p].some((v) => !Number.isFinite(v)) || I < 0 || D < 0 || C < 0 || p <= 0) {
    byId("xr").textContent = "–";
    byId("xt").textContent =
      "Preencha os cinco campos com números. O prazo tem de ser maior do que zero.";
    byId("xn").textContent = "";
    byId("xs").textContent = "";
    return;
  }

  const custoDivida = D > 0 ? (I / D) * 100 : setorSelecionado.k;
  const resultado = calcularChoque(
    { ebitda: E, divida: D, juros: I, clientes: C, prazo: p, custoDivida },
    choque,
  );

  byId("xr").textContent = Number.isFinite(resultado.depois)
    ? `${formatarNumero(resultado.depois)} vezes`
    : "Sem juros";

  if (Number.isFinite(resultado.depois)) {
    const antesTexto = Number.isFinite(resultado.antes)
      ? `contra ${formatarNumero(resultado.antes)} hoje`
      : "hoje não paga juros";
    const alerta =
      resultado.depois < 1 ? ". O EBITDA deixaria de chegar para pagar os juros." : "";
    byId("xt").textContent = `Folga depois do choque, ${antesTexto}${alerta}`;
  } else {
    byId("xt").textContent = "Com estes valores, não há gastos de financiamento a cobrir.";
  }

  byId("xn").textContent = `Caixa extra necessária: ${formatarEuros(resultado.N)}`;
  byId("xs").textContent = `Gastos de financiamento: de ${formatarEuros(I)} para ${formatarEuros(
    resultado.I1,
  )} por ano`;
}

function escreverFolga(elemento, antes, depois) {
  const destaque = document.createElement("b");
  destaque.textContent = formatarNumero(depois);
  elemento.replaceChildren(`${formatarNumero(antes)} → `, destaque);
}

/** Resumo do setor selecionado que acompanha os cursores quando o gráfico não cabe no ecrã. */
function atualizarResumo(setor, resultado, escalaMax) {
  const resumo = byId("resumo");
  resumo.querySelector(".nome").textContent = setor.n;
  escreverFolga(resumo.querySelector(".val"), setor.c, resultado.depois);
  resumo.querySelector(".bar").style.setProperty("--um", `${100 / escalaMax}%`);
  resumo.querySelector(".a").style.width = `${(setor.c / escalaMax) * 100}%`;
  resumo.querySelector(".d").style.width = `${(resultado.depois / escalaMax) * 100}%`;
}

export function atualizarTela(setores, indiceSelecionado, escalaMax) {
  const choque = lerChoque();
  const { resultados, titulo } = avaliarSetores(setores, choque);

  atualizarCursores(choque);
  byId("tit").textContent = titulo;

  document.querySelectorAll(".row").forEach((botao, indice) => {
    botao.setAttribute("aria-pressed", String(indice === indiceSelecionado));
    botao.querySelector(".d").style.width = `${(resultados[indice].depois / escalaMax) * 100}%`;
    escreverFolga(botao.querySelector(".val"), setores[indice].c, resultados[indice].depois);
  });

  const setor = setores[indiceSelecionado];
  const resultado = resultados[indiceSelecionado];
  const jurosIniciais = setor.e / setor.c;

  atualizarResumo(setor, resultado, escalaMax);

  byId("f1").textContent = `${formatarNumero(resultado.depois)} vezes`;
  byId("t1").textContent = `${setor.n}: folga depois do choque, contra ${formatarNumero(
    setor.c,
  )} hoje`;

  byId("f2").textContent = formatarEuros(caixaExtraPorMilhao(resultado.N));
  byId("t2").textContent =
    "Caixa extra por cada milhão de euros de ativo, porque os clientes pagam mais tarde";

  byId("f3").textContent = `+${formatarNumero((resultado.I1 / jurosIniciais - 1) * 100, 0)}%`;
  byId("t3").textContent = "Aumento dos gastos anuais de financiamento";

  byId("usar").textContent = `Usar um exemplo do setor: ${setor.n}`;

  atualizarEmpresa(setor, choque);
}

export function mostrarErro(mensagem) {
  const banner = byId("erro-dados");
  banner.textContent = mensagem;
  banner.hidden = false;
}
