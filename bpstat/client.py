"""Cliente HTTP com retry e leitor JSON-stat para a API do BPstat."""
import json
import time
import urllib.error
import urllib.request

from .config import URL, ErroDados


def pedir(url, tentativas=4):
    """Faz um pedido GET em JSON com retentativas exponenciais para falhas transitórias."""
    pedido = urllib.request.Request(
        url, headers={"User-Agent": "data-client/1.0", "Accept": "application/json"}
    )
    for n in range(tentativas):
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                return json.load(r)
        except (OSError, json.JSONDecodeError) as erro:
            definitivo = (
                isinstance(erro, urllib.error.HTTPError)
                and erro.code < 500
                and erro.code != 429
            )
            if definitivo or n == tentativas - 1:
                raise ErroDados(f"BPstat não respondeu como esperado: {erro}") from erro
            time.sleep(2 ** (n + 1))


def ler_pagina_api(doc):
    """Converte um JSON-stat numa lista de séries com as suas observações."""
    dims, tamanhos = doc["id"], doc["size"]
    indice = {d: doc["dimension"][d]["category"]["index"] for d in dims}
    valores = doc["value"]
    obter = valores.get if isinstance(valores, dict) else (lambda k: valores[int(k)])
    for serie in doc["extension"]["series"]:
        cat = {
            str(x["dimension_id"]): str(x["category_id"])
            for x in serie["dimension_category"]
        }
        obs = {}
        for dia in indice["reference_date"]:
            pos = 0
            for d, tam in zip(dims, tamanhos):
                pos = pos * tam + indice[d].index(dia if d == "reference_date" else cat[d])
            valor = obter(str(pos))
            if valor is not None:
                obs[dia] = valor
        yield {"id": serie["id"], "cat": cat, "obs": obs}


def descarregar(url_inicial=URL):
    """Percorre todas as páginas da API e devolve as séries e a data de atualização."""
    url, series, atualizado = url_inicial, [], None
    while url:
        doc = pedir(url)
        series += ler_pagina_api(doc)
        atualizado = doc["extension"]["obs_updated_at"]
        url = doc["extension"].get("next_page")
    return series, atualizado
