const CAMINHO_DADOS = "./dados.json";

/**
 * Carrega os dados trimestrais do BPstat a partir de dados.json.
 */
export async function carregarDados(url = CAMINHO_DADOS) {
  let resposta;
  try {
    resposta = await fetch(url, { cache: "no-cache" });
  } catch (erro) {
    const dica =
      window.location.protocol === "file:"
        ? " Abra a página através de um servidor local (ex.: python -m http.server)."
        : "";
    throw new Error(`Não foi possível carregar ${url}.${dica}`, { cause: erro });
  }

  if (!resposta.ok) {
    throw new Error(`Erro ao carregar ${url}: HTTP ${resposta.status}`);
  }

  const dados = await resposta.json();
  if (!Array.isArray(dados.setores) || dados.setores.length === 0) {
    throw new Error("Os dados recebidos não contêm setores válidos.");
  }

  return dados;
}
