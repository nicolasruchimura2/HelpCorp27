"""Montagem, comparação e persistência atômica de dados.json."""
import json

from .config import NA_PAGINA, SETORES


def montar(tabela, trimestre, atualizado, hoje):
    """Constrói o dicionário pronto para serialização em dados.json."""
    return {
        "fonte": "Banco de Portugal, BPstat, domínio 168",
        "trimestre": trimestre,
        "publicado_na_fonte": atualizado[:10],
        "verificado_em": hoje.isoformat(),
        "setores": [
            {
                "n": nome,
                "a": titulo,
                **{c: tabela[codigo][c]["obs"][trimestre] for c in NA_PAGINA},
                "series": {c: tabela[codigo][c]["id"] for c in NA_PAGINA},
            }
            for codigo, nome, titulo in SETORES
        ],
    }


def diferencas(antigos, novos):
    """Lista alterações nos indicadores setoriais entre duas versões de dados."""
    velhos = {s["n"]: s for s in antigos["setores"]}
    return [
        f"{s['n']}, {c}: {velhos[s['n']][c]} -> {s[c]}"
        for s in novos["setores"]
        if s["n"] in velhos
        for c in NA_PAGINA
        if velhos[s["n"]][c] != s[c]
    ]


def sao_iguais(antigos, novos):
    """Compara dois conjuntos de dados ignorando apenas a data de verificação."""
    if not antigos:
        return False
    comparar = {**novos, "verificado_em": antigos.get("verificado_em")}
    return comparar == antigos


def ler_texto(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return f.read()


def escrever(caminho, texto):
    temporario = caminho.with_name(caminho.name + ".tmp")
    with open(temporario, "w", encoding="utf-8", newline="") as f:
        f.write(texto)
    temporario.replace(caminho)


def carregar_dados(caminho):
    if not caminho.exists():
        return None
    return json.loads(ler_texto(caminho))


def guardar_dados(caminho, dados):
    escrever(caminho, json.dumps(dados, ensure_ascii=False, indent=2) + "\n")
