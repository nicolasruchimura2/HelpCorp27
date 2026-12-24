"""Testes sem rede: python -m unittest"""
import copy
import unittest
from datetime import date

import atualizar as a

HOJE = date(2026, 12, 24)
BASE = {"e": 9.5, "f": 17.1, "k": 4.8, "c": 11.5, "r": 18.4, "p": 38.0,
        "capital": 43.4, "fornecedores": 19.0, "restantes": 20.4}


def tabela():
    return {cod: {c: {"id": i, "obs": {"2026-03-31": v, "2026-06-30": v}}
                  for i, (c, v) in enumerate(BASE.items())}
            for cod, *_ in a.SETORES}


class Validar(unittest.TestCase):
    def falha(self, texto, t, **k):
        with self.assertRaisesRegex(a.ErroDados, texto):
            a.validar(t, k.pop("hoje", HOJE), **k)

    def test_dados_bons(self):
        self.assertEqual(a.validar(tabela(), HOJE), "2026-06-30")

    def test_falta_valor(self):
        t = tabela()
        del t["7663"]["p"]["obs"]["2026-06-30"]
        self.falha("Comércio, p: falta", t)

    def test_fora_dos_limites(self):
        t = tabela()
        t["7663"]["p"]["obs"] = {"2026-06-30": 900}
        self.falha("fora de", t)

    def test_cobertura_incoerente(self):
        t = tabela()
        t["7663"]["c"]["obs"] = {"2026-06-30": 8.0}
        self.falha("não bate", t)

    def test_balanco(self):
        t = tabela()
        t["7663"]["restantes"]["obs"] = {"2026-06-30": 22.0}
        self.falha("balanço", t)

    def test_salto_precisa_de_confirmacao(self):
        t = tabela()
        t["7663"]["p"]["obs"]["2026-03-31"] = 60.0
        self.falha("aceitar-saltos", t)
        self.assertEqual(a.validar(t, HOJE, aceitar_saltos=True), "2026-06-30")

    def test_fonte_recuou(self):
        self.falha("recuou", tabela(), publicado="2026-09-30")

    def test_fonte_parada(self):
        self.falha("parado", tabela(), hoje=date(2027, 6, 1))


class Ler(unittest.TestCase):
    def test_posicoes_jsonstat(self):
        doc = {"id": ["23", "reference_date"], "size": [2, 2],
               "value": {"0": 1, "1": 2, "2": 3},
               "dimension": {"23": {"category": {"index": ["A", "B"]}},
                             "reference_date": {"category": {"index": ["d1", "d2"]}}},
               "extension": {"series": [
                   {"id": 9, "dimension_category": [{"dimension_id": 23, "category_id": "B"}]}]}}
        self.assertEqual(list(a.ler_pagina_api(doc))[0]["obs"], {"d1": 3})

    def test_serie_em_falta(self):
        with self.assertRaisesRegex(a.ErroDados, "encontrei 0"):
            a.escolher([])


class Pagina(unittest.TestCase):
    def setUp(self):
        self.html = a.ler_texto(a.PAGINA)
        self.dados = a.montar(tabela(), "2026-06-30", "2026-10-08T09:30:00Z", HOJE)

    def test_preenche_e_repete_sem_mudar(self):
        d = copy.deepcopy(self.dados)
        d["trimestre"] = "2026-09-30"
        um = a.preencher(self.html, d)
        self.assertIn("setembro de 2026", um)
        self.assertIn("3.º trimestre de 2026", um)
        self.assertEqual(a.preencher(um, d), um)

    def test_marca_em_falta(self):
        with self.assertRaisesRegex(a.ErroDados, "marca"):
            a.preencher(self.html.replace("<!--mes-->", ""), self.dados)


if __name__ == "__main__":
    unittest.main()
