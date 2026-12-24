"""Seleção de séries e regras de validação dos dados trimestrais do BPstat."""
from datetime import date

from .config import (
    IDADE_MAXIMA,
    INDICADORES,
    SETORES,
    TOL_BALANCO,
    TOL_COBERTURA,
    ErroDados,
)


def escolher(series):
    """Fica com uma série por setor e indicador: empresas privadas, todas as dimensões."""
    tabela = {}
    for codigo, nome, _ in SETORES:
        tabela[codigo] = {}
        for campo, (indicador, unidade, *_resto) in INDICADORES.items():
            achadas = [
                s
                for s in series
                if s["cat"]["52"] == codigo
                and s["cat"]["23"] == indicador
                and s["cat"]["56"] == "3021"
                and s["cat"]["11"] == "4438"
            ]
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
                erros.append(
                    f"{nome}, {campo}: passou de {antes} para {valor}; confirme na "
                    "fonte e use --aceitar-saltos"
                )
        if len(v) < len(INDICADORES):
            continue
        soma = v["capital"] + v["f"] + v["fornecedores"] + v["restantes"]
        if abs(soma - 100) > TOL_BALANCO:
            erros.append(f"{nome}: o balanço soma {soma:.1f}% em vez de 100%")
        if v["f"] > 0 and v["k"] > 0 and v["e"] > 0:
            esperada = v["e"] / (v["f"] * v["k"] / 100)
            if abs(v["c"] / esperada - 1) > TOL_COBERTURA:
                erros.append(
                    f"{nome}: cobertura {v['c']} não bate com as outras séries "
                    f"({esperada:.1f})"
                )

    if erros:
        raise ErroDados("\n".join(erros))
    return atual
