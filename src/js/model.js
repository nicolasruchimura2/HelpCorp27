/**
 * Cenários pré-definidos mostrados nos botões de atalho.
 * "repor" apenas restaura os valores iniciais dos cursores e não fica marcado como ativo.
 */
export const CENARIOS = [
  { nome: "Repor", juros: 1, dias: 15, ebitdaPct: 10, marcavel: false },
  { nome: "Só juros", juros: 2, dias: 0, ebitdaPct: 0, marcavel: true },
  { nome: "Só atrasos", juros: 0, dias: 30, ebitdaPct: 0, marcavel: true },
  { nome: "Severo", juros: 3, dias: 45, ebitdaPct: 30, marcavel: true },
];

export const ATIVO_EXEMPLO_EMPRESA = 2_000_000;

/**
 * Calcula o efeito de um choque sobre a folga de cobertura de juros.
 *
 * @param {object} entidade - ebitda, divida, juros e clientes na mesma unidade; custoDivida em %; prazo em dias
 * @param {object} choque - { ju: p.p., di: dias, eb: fração 0..1, va: fração 0..1 }
 */
export function calcularChoque({ ebitda, divida, juros, clientes, prazo, custoDivida }, choque) {
  const caixaExtra = prazo > 0 ? (clientes * choque.di) / prazo : 0;
  const novosJuros =
    juros +
    (divida * choque.va * choque.ju) / 100 +
    (caixaExtra * (custoDivida + choque.ju)) / 100;

  return {
    N: caixaExtra,
    I1: novosJuros,
    antes: juros > 0 ? ebitda / juros : Infinity,
    depois: novosJuros > 0 ? (ebitda * (1 - choque.eb)) / novosJuros : Infinity,
  };
}

/**
 * Aplica o choque a um setor do BPstat (valores em % do ativo, cobertura em vezes).
 */
export function calcularSetor(setor, choque) {
  return calcularChoque(
    {
      ebitda: setor.e,
      divida: setor.f,
      juros: setor.e / setor.c,
      clientes: setor.r,
      prazo: setor.p,
      custoDivida: setor.k,
    },
    choque,
  );
}

/**
 * Avalia todos os setores para o choque dado e identifica quem perde maior fração da folga.
 */
export function avaliarSetores(setores, choque) {
  const resultados = setores.map((s) => calcularSetor(s, choque));
  const quedas = resultados.map((r) => 1 - r.depois / r.antes);
  const maiorQueda = Math.max(...quedas);
  const menorQueda = Math.min(...quedas);
  const indiceMaiorQueda = quedas.indexOf(maiorQueda);
  const empate = maiorQueda - menorQueda < 0.0005;

  let titulo;
  if (empate) {
    titulo =
      maiorQueda > 0.0005
        ? "Neste choque, todos os setores perdem a mesma folga"
        : "Que setor perde mais folga para pagar juros?";
  } else {
    titulo = `Neste choque, quem perde mais folga ${setores[indiceMaiorQueda].a}`;
  }

  return { resultados, quedas, indiceMaiorQueda, empate, titulo };
}

/**
 * Calcula a caixa extra necessária por cada milhão de euros de ativo, arredondada ao milhar.
 */
export function caixaExtraPorMilhao(caixaPctAtivo) {
  return Math.round((caixaPctAtivo / 100) * 1e3) * 1e3;
}

/**
 * Gera um exemplo de empresa dimensionada a partir de um setor para um ativo de referência (2 M€).
 */
export function gerarExemploEmpresa(setor, ativo = ATIVO_EXEMPLO_EMPRESA) {
  const escala = ativo / 100;
  return {
    ebitda: setor.e * escala,
    juros: (setor.e / setor.c) * escala,
    divida: setor.f * escala,
    clientes: setor.r * escala,
    prazo: setor.p,
  };
}
