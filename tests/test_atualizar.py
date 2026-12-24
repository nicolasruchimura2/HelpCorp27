"""Testes sem rede: python -m unittest discover -s tests"""
import copy
import unittest
from datetime import date

import bpstat


HOJE = date(2026, 12, 24)
BASE = {
    "e": 9.5,
    "f": 17.1,
    "k": 4.8,
    "c": 11.5,
    "r": 18.4,
    "p": 38.0,
    "capital": 43.4,
    "fornecedores": 19.0,
    "restantes": 20.4,
}


def tabela():
    return {
        cod: {
            c: {"id": i, "obs": {"2026-03-31": v, "2026-06-30": v}}
            for i, (c, v) in enumerate(BASE.items())
        }
        for cod, *_ in bpstat.SETORES
    }


class Validar(unittest.TestCase):
    def falha(self, texto, t, **k):
        with self.assertRaisesRegex(bpstat.ErroDados, texto):
            bpstat.validar(t, k.pop("hoje", HOJE), **k)

    def test_dados_bons(self):
        self.assertEqual(bpstat.validar(tabela(), HOJE), "2026-06-30")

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
        self.assertEqual(bpstat.validar(t, HOJE, aceitar_saltos=True), "2026-06-30")

    def test_fonte_recuou(self):
        self.falha("recuou", tabela(), publicado="2026-09-30")

    def test_fonte_parada(self):
        self.falha("parado", tabela(), hoje=date(2027, 6, 1))


class Ler(unittest.TestCase):
    def test_posicoes_jsonstat(self):
        doc = {
            "id": ["23", "reference_date"],
            "size": [2, 2],
            "value": {"0": 1, "1": 2, "2": 3},
            "dimension": {
                "23": {"category": {"index": ["A", "B"]}},
                "reference_date": {"category": {"index": ["d1", "d2"]}},
            },
            "extension": {
                "series": [
                    {"id": 9, "dimension_category": [{"dimension_id": 23, "category_id": "B"}]}
                ]
            },
        }
        self.assertEqual(list(bpstat.ler_pagina_api(doc))[0]["obs"], {"d1": 3})

    def test_serie_em_falta(self):
        with self.assertRaisesRegex(bpstat.ErroDados, "encontrei 0"):
            bpstat.escolher([])


class Armazenamento(unittest.TestCase):
    def setUp(self):
        self.dados = bpstat.montar(tabela(), "2026-06-30", "2026-10-08T09:30:00Z", HOJE)

    def test_ignora_data_verificacao_ao_comparar(self):
        copia = copy.deepcopy(self.dados)
        copia["verificado_em"] = "2027-01-15"
        self.assertTrue(bpstat.sao_iguais(self.dados, copia))

    def test_deteta_alteracao_em_indicador(self):
        alterado = copy.deepcopy(self.dados)
        alterado["setores"][0]["e"] = 10.0
        self.assertFalse(bpstat.sao_iguais(self.dados, alterado))
        self.assertEqual(bpstat.diferencas(self.dados, alterado), ["Comércio, e: 9.5 -> 10.0"])


if __name__ == "__main__":
    unittest.main()
