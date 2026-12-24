import { carregarDados } from "./data.js";
import { CENARIOS } from "./model.js";
import {
  aplicarCenario,
  atualizarTela,
  mostrarErro,
  preencherExemploEmpresa,
  renderCenarios,
  renderLinhasSetores,
  renderMetadados,
  renderTabelaPartida,
} from "./ui.js";

async function iniciar() {
  let dados;
  try {
    dados = await carregarDados();
  } catch (erro) {
    mostrarErro(erro.message);
    return;
  }

  const { setores } = dados;
  const escalaMax = Math.max(12, ...setores.map((s) => s.c));
  let setorSelecionado = 0;

  const redesenhar = () => atualizarTela(setores, setorSelecionado, escalaMax);

  renderMetadados(dados);
  renderCenarios();
  renderLinhasSetores(setores, escalaMax);
  renderTabelaPartida(setores);

  document.addEventListener("input", redesenhar);

  document.getElementById("rows").addEventListener("click", (evento) => {
    const botao = evento.target.closest(".row");
    if (!botao) return;
    setorSelecionado = Number(botao.dataset.i);
    redesenhar();
  });

  document.getElementById("pre").addEventListener("click", (evento) => {
    const botao = evento.target.closest("button");
    if (!botao) return;
    aplicarCenario(CENARIOS[Number(botao.dataset.i)]);
    redesenhar();
  });

  document.getElementById("usar").addEventListener("click", () => {
    preencherExemploEmpresa(setores[setorSelecionado]);
    redesenhar();
  });

  redesenhar();
}

iniciar();
