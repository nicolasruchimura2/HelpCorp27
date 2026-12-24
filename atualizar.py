"""Vai buscar os dados ao BPstat, valida-os e atualiza a página.

    python atualizar.py                  atualiza dados.json e a página
    python atualizar.py --verificar      só compara a página com a fonte, não escreve
    python atualizar.py --aceitar-saltos aceita variações fora do normal, depois de confirmadas

Só usa a biblioteca padrão. Se uma validação falhar, nada é escrito.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PAGINA = PASTA / "Teste de stress dos setores.html"
DADOS = PASTA / "dados.json"
URL = ("https://bpstat.bportugal.pt/data/v1/domains/168/datasets/"
       "332441c9d65de71a0c842ac6496c1ee2/?lang=PT&obs_last_n=2")

# Códigos do BPstat. (código CAE, nome na página, forma usada no título)
SETORES = [
    ("7663", "Comércio", "é o comércio"),
    ("7580", "Indústria", "é a indústria"),
    ("7659", "Construção", "é a construção"),
    ("7666", "Transportes e armazenagem", "são os transportes"),
    ("7594", "Outros serviços", "são os outros serviços"),
    ("7581", "Eletricidade, gás e água", "é a eletricidade, gás e água"),
]
# campo: (código do indicador, unidade, mínimo, máximo, variação trimestral máxima)
PERCENTAGEM, NUMERO, DIAS = "3327", "3324", "3330"
INDICADORES = {
    "e": ("3371", PERCENTAGEM, 0.1, 40, 0.40),   # EBITDA, % do ativo
    "f": ("3376", PERCENTAGEM, 1, 90, 0.20),     # financiamentos obtidos, % do ativo
    "k": ("3369", PERCENTAGEM, 0.1, 20, 0.25),   # custo dos financiamentos
    "c": ("3375", NUMERO, 0.1, 60, 0.45),        # cobertura dos gastos de financiamento
    "r": ("3377", PERCENTAGEM, 0.1, 60, 0.45),   # clientes, % do ativo
    "p": ("3448", DIAS, 1, 250, 0.15),           # prazo médio de recebimentos
    # Só para validar: com "f", têm de somar 100% do ativo.
    "capital": ("3502", PERCENTAGEM, -50, 100, None),
    "fornecedores": ("3373", PERCENTAGEM, 0, 100, None),
    "restantes": ("3374", PERCENTAGEM, 0, 100, None),
}
NA_PAGINA = "efkcrp"
# No histórico desde 2006, o desvio máximo foi 11% na cobertura e 0,1 no balanço.
TOL_COBERTURA = 0.15
TOL_BALANCO = 0.3
IDADE_MAXIMA = 230  # dias desde o fim do trimestre; a publicação demora cerca de 100

MESES = ("janeiro fevereiro março abril maio junho julho agosto setembro "
         "outubro novembro dezembro").split()


class ErroDados(Exception):
    """Os dados não podem ser publicados."""


def pedir(url, tentativas=4):
    pedido = urllib.request.Request(
        url, headers={"User-Agent": "data-client/1.0", "Accept": "application/json"})
    for n in range(tentativas):
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                return json.load(r)
        except (OSError, json.JSONDecodeError) as erro:
            definitivo = (isinstance(erro, urllib.error.HTTPError)
                          and erro.code < 500 and erro.code != 429)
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
        cat = {str(x["dimension_id"]): str(x["category_id"])
               for x in serie["dimension_category"]}
        obs = {}
        for dia in indice["reference_date"]:
            pos = 0
            for d, tam in zip(dims, tamanhos):
                pos = pos * tam + indice[d].index(dia if d == "reference_date" else cat[d])
            valor = obter(str(pos))
            if valor is not None:
                obs[dia] = valor
        yield {"id": serie["id"], "cat": cat, "obs": obs}


def descarregar():
    url, series, atualizado = URL, [], None
    while url:
        doc = pedir(url)
        series += ler_pagina_api(doc)
        atualizado = doc["extension"]["obs_updated_at"]
        url = doc["extension"].get("next_page")
    return series, atualizado


def escolher(series):
    """Fica com uma série por setor e indicador: empresas privadas, todas as dimensões."""
    tabela = {}
    for codigo, nome, _ in SETORES:
        tabela[codigo] = {}
        for campo, (indicador, unidade, *_resto) in INDICADORES.items():
            achadas = [s for s in series
                       if s["cat"]["52"] == codigo and s["cat"]["23"] == indicador
                       and s["cat"]["56"] == "3021" and s["cat"]["11"] == "4438"]
            if len(achadas) != 1:
                raise ErroDados(f"{nome}, {campo}: esperava 1 série e encontrei {len(achadas)}")
            if achadas[0]["cat"]["70"] != unidade:
                raise ErroDados(f"{nome}, {campo}: a unidade mudou na fonte")
            tabela[codigo][campo] = achadas[0]
    return tabela


def validar(tabela, hoje, publicado=None, aceitar_saltos=False):
    """Devolve o trimestre mais recente ou levanta ErroDados com todos os problemas."""
    datas = sorted({d for s in tabela.values() for x in s.values() for d in x["obs"]})
    if not datas:
        raise ErroDados("a fonte não devolveu observações")
    atual, anterior = datas[-1], (datas[-2] if len(datas) > 1 else None)
    erros = []
    if publicado and atual < publicado:
        erros.append(f"a fonte recuou de {publicado} para {atual}")
    if (hoje - date.fromisoformat(atual)).days > IDADE_MAXIMA:
        erros.append(f"os dados mais recentes são de {atual}: a fonte pode ter parado")

    for codigo, nome, _ in SETORES:
        v = {}
        for campo, (_i, _u, minimo, maximo, salto) in INDICADORES.items():
            obs = tabela[codigo][campo]["obs"]
            valor = obs.get(atual)
            if valor is None:
                erros.append(f"{nome}, {campo}: falta o valor de {atual}")
                continue
            v[campo] = valor
            if not minimo <= valor <= maximo:
                erros.append(f"{nome}, {campo}: {valor} fora de [{minimo}, {maximo}]")
            antes = obs.get(anterior)
            if salto and antes and not aceitar_saltos and abs(valor / antes - 1) > salto:
                erros.append(f"{nome}, {campo}: passou de {antes} para {valor}; confirme na "
                             "fonte e use --aceitar-saltos")
        if len(v) < len(INDICADORES):
            continue
        soma = v["capital"] + v["f"] + v["fornecedores"] + v["restantes"]
        if abs(soma - 100) > TOL_BALANCO:
            erros.append(f"{nome}: o balanço soma {soma:.1f}% em vez de 100%")
        if v["f"] > 0 and v["k"] > 0 and v["e"] > 0:
            esperada = v["e"] / (v["f"] * v["k"] / 100)
            if abs(v["c"] / esperada - 1) > TOL_COBERTURA:
                erros.append(f"{nome}: cobertura {v['c']} não bate com as outras séries "
                             f"({esperada:.1f})")
    if erros:
        raise ErroDados("\n".join(erros))
    return atual


def montar(tabela, trimestre, atualizado, hoje):
    return {
        "fonte": "Banco de Portugal, BPstat, domínio 168",
        "trimestre": trimestre,
        "publicado_na_fonte": atualizado[:10],
        "verificado_em": hoje.isoformat(),
        "setores": [
            {"n": nome, "a": titulo,
             **{c: tabela[codigo][c]["obs"][trimestre] for c in NA_PAGINA},
             "series": {c: tabela[codigo][c]["id"] for c in NA_PAGINA}}
            for codigo, nome, titulo in SETORES],
    }


def trocar(html, marca, novo, js=False):
    abre, fecha = (("/*%s*/", "/*fim %s*/") if js else ("<!--%s-->", "<!--fim %s-->"))
    abre, fecha = abre % marca, fecha % marca
    padrao = re.escape(abre) + r".*?" + re.escape(fecha)
    html, n = re.subn(padrao, lambda _: abre + novo + fecha, html, flags=re.S)
    if n != 1:
        raise ErroDados(f"a página devia ter uma marca {marca} e tem {n}")
    return html


def por_extenso(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def preencher(html, dados):
    fim = date.fromisoformat(dados["trimestre"])
    linhas = [json.dumps({k: v for k, v in s.items() if k != "series"},
                         ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
              for s in dados["setores"]]
    html = trocar(html, "setores", "const S=[\n" + ",\n".join(linhas) + "];", js=True)
    html = trocar(html, "mes", f"{MESES[fim.month - 1]} de {fim.year}")
    html = trocar(html, "trimestre", f"{fim.month // 3}.º trimestre de {fim.year}")
    return trocar(html, "verificado", por_extenso(dados["verificado_em"]))


def diferencas(antigos, novos):
    velhos = {s["n"]: s for s in antigos["setores"]}
    return [f"{s['n']}, {c}: {velhos[s['n']][c]} -> {s[c]}"
            for s in novos["setores"] if s["n"] in velhos
            for c in NA_PAGINA if velhos[s["n"]][c] != s[c]]


def ler_texto(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return f.read()


def escrever(caminho, texto):
    temporario = caminho.with_name(caminho.name + ".tmp")
    with open(temporario, "w", encoding="utf-8", newline="") as f:
        f.write(texto)
    temporario.replace(caminho)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Atualiza a página com os dados do BPstat.")
    ap.add_argument("--verificar", action="store_true", help="compara sem escrever")
    ap.add_argument("--aceitar-saltos", action="store_true")
    op = ap.parse_args(argv)
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8")
    hoje = date.today()
    try:
        antigos = json.loads(ler_texto(DADOS)) if DADOS.exists() else None
        series, atualizado = descarregar()
        tabela = escolher(series)
        trimestre = validar(tabela, hoje, antigos and antigos["trimestre"], op.aceitar_saltos)
        novos = montar(tabela, trimestre, atualizado, hoje)
        atual = ler_texto(PAGINA)
        if op.verificar:
            # A data de verificação não conta como diferença.
            comparar = {**novos, "verificado_em": antigos["verificado_em"]} if antigos else novos
            igual = preencher(atual, comparar) == atual
            print(f"Fonte: {trimestre}. A página "
                  + ("coincide com a fonte." if igual else "está desatualizada."))
            return 0 if igual else 1
        nova = preencher(atual, novos)
    except (ErroDados, KeyError, ValueError) as erro:
        print(f"Nada foi alterado.\n{erro!r}" if not isinstance(erro, ErroDados)
              else f"Nada foi alterado.\n{erro}", file=sys.stderr)
        return 2
    escrever(PAGINA, nova)
    escrever(DADOS, json.dumps(novos, ensure_ascii=False, indent=2) + "\n")
    print(f"Página atualizada com dados de {trimestre}.")
    for linha in diferencas(antigos, novos) if antigos else []:
        print("  " + linha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
