import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import {
  formatarDataExtenso,
  formatarMesAno,
  formatarTrimestre,
  parseNumero,
} from "../src/js/format.js";
import {
  CENARIOS,
  avaliarSetores,
  caixaExtraPorMilhao,
  calcularChoque,
  calcularSetor,
  gerarExemploEmpresa,
} from "../src/js/model.js";

const lerJson = (caminho) => JSON.parse(readFileSync(new URL(caminho, import.meta.url), "utf8"));

// Os valores esperados nestes testes são os do 2.º trimestre de 2026. Usam uma cópia fixa,
// para que a atualização de dados.json não os faça falhar.
const dados = lerJson("./fixtures/dados-2026-T2.json");
const publicados = lerJson("../dados.json");
const comercio = dados.setores[0];

test("exemplo completo do comércio no choque inicial (secção 4.2 da documentação)", () => {
  const choque = { ju: 1, di: 15, eb: 0.1, va: 1 };
  const r = calcularSetor(comercio, choque);

  assert.ok(Math.abs(r.N - 7.263) < 0.01);
  assert.ok(Math.abs(r.I1 - 1.418) < 0.01);
  assert.equal(Number(r.depois.toFixed(1)), 6.0);
  assert.equal(caixaExtraPorMilhao(r.N), 73000);

  const aumentoPct = Math.round((r.I1 / (comercio.e / comercio.c) - 1) * 100);
  assert.equal(aumentoPct, 72);
});

test("resultados dos quatro cenários coincidem com a tabela de referência", () => {
  const esperados = {
    Repor: [6.0, 6.7, 5.8, 5.3, 5.0, 3.1],
    "Só juros": [8.1, 7.6, 6.4, 5.8, 5.0, 3.0],
    "Só atrasos": [6.2, 7.8, 6.7, 6.2, 6.5, 4.1],
    Severo: [2.2, 2.8, 2.6, 2.7, 2.5, 1.6],
  };

  for (const cenario of CENARIOS) {
    const choque = {
      ju: cenario.juros,
      di: cenario.dias,
      eb: cenario.ebitdaPct / 100,
      va: 1,
    };
    const { resultados } = avaliarSetores(dados.setores, choque);
    const obtidos = resultados.map((r) => Number(r.depois.toFixed(1)));
    assert.deepEqual(obtidos, esperados[cenario.nome], `Cenário ${cenario.nome}`);
  }
});

test("avaliarSetores deteta empate quando só o EBITDA cai e sem choque", () => {
  const soEbitda = avaliarSetores(dados.setores, { ju: 0, di: 0, eb: 0.2, va: 1 });
  assert.equal(soEbitda.empate, true);
  assert.equal(soEbitda.titulo, "Neste choque, todos os setores perdem a mesma folga");

  const semChoque = avaliarSetores(dados.setores, { ju: 0, di: 0, eb: 0, va: 1 });
  assert.equal(semChoque.empate, true);
  assert.equal(semChoque.titulo, "Que setor perde mais folga para pagar juros?");
});

test("dados.json publicado tem a estrutura que a página usa", () => {
  assert.match(publicados.trimestre, /^\d{4}-(03-31|06-30|09-30|12-31)$/);
  assert.match(publicados.verificado_em, /^\d{4}-\d{2}-\d{2}$/);
  assert.equal(publicados.setores.length, 6);

  for (const setor of publicados.setores) {
    for (const campo of ["n", "a"]) {
      assert.ok(typeof setor[campo] === "string" && setor[campo], `${setor.n}, ${campo}`);
    }
    for (const campo of ["e", "f", "k", "c", "r", "p"]) {
      assert.ok(Number.isFinite(setor[campo]) && setor[campo] > 0, `${setor.n}, ${campo}`);
    }
  }
});

test("calcularChoque lida com empresa sem juros iniciais", () => {
  const r = calcularChoque(
    { ebitda: 100_000, divida: 0, juros: 0, clientes: 50_000, prazo: 30, custoDivida: 5 },
    { ju: 1, di: 0, eb: 0.1, va: 1 },
  );
  assert.equal(r.antes, Infinity);
  assert.equal(r.depois, Infinity);
  assert.equal(r.N, 0);
  assert.equal(r.I1, 0);
});

test("gerarExemploEmpresa dimensiona corretamente para 2 milhões de euros de ativo", () => {
  const ex = gerarExemploEmpresa(comercio);
  assert.equal(Math.round(ex.ebitda), 190_000);
  assert.equal(Math.round(ex.divida), 342_000);
  assert.equal(Math.round(ex.clientes), 368_000);
  assert.equal(ex.prazo, 38);
});

test("parseNumero interpreta formatos portugueses e símbolos", () => {
  assert.equal(parseNumero("180 000"), 180000);
  assert.equal(parseNumero("180.000"), 180000);
  assert.equal(parseNumero("1.234,50 €"), 1234.5);
  assert.equal(parseNumero("60"), 60);
  assert.ok(Number.isNaN(parseNumero("")));
});

test("formatação de datas ISO em português", () => {
  assert.equal(formatarMesAno("2026-06-30"), "junho de 2026");
  assert.equal(formatarTrimestre("2026-06-30"), "2.º trimestre de 2026");
  assert.equal(formatarTrimestre("2026-09-30"), "3.º trimestre de 2026");
  assert.equal(formatarDataExtenso("2026-12-24"), "24 de dezembro de 2026");
});
