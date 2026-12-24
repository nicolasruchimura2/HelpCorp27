"""Vai buscar os dados ao BPstat, valida-os e atualiza dados.json.

    python atualizar.py                  atualiza dados.json
    python atualizar.py --verificar      só compara dados.json com a fonte, não escreve
    python atualizar.py --aceitar-saltos aceita variações fora do normal, depois de confirmadas

Só usa a biblioteca padrão. Se uma validação falhar, nada é escrito.
"""
import argparse
import sys
from datetime import date

from bpstat import (
    DADOS,
    ErroDados,
    carregar_dados,
    descarregar,
    diferencas,
    escolher,
    guardar_dados,
    montar,
    sao_iguais,
    validar,
)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Atualiza dados.json com os dados do BPstat.")
    ap.add_argument("--verificar", action="store_true", help="compara sem escrever")
    ap.add_argument("--aceitar-saltos", action="store_true")
    op = ap.parse_args(argv)

    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8")

    hoje = date.today()
    try:
        antigos = carregar_dados(DADOS)
        series, atualizado = descarregar()
        tabela = escolher(series)
        trimestre = validar(tabela, hoje, antigos and antigos["trimestre"], op.aceitar_saltos)
        novos = montar(tabela, trimestre, atualizado, hoje)
        if op.verificar:
            igual = sao_iguais(antigos, novos)
            print(
                f"Fonte: {trimestre}. Os dados locais "
                + ("coincidem com a fonte." if igual else "estão desatualizados.")
            )
            return 0 if igual else 1
    except (ErroDados, KeyError, ValueError) as erro:
        mensagem = repr(erro) if not isinstance(erro, ErroDados) else str(erro)
        print(f"Nada foi alterado.\n{mensagem}", file=sys.stderr)
        return 2

    guardar_dados(DADOS, novos)
    print(f"dados.json atualizado com dados de {trimestre}.")
    for linha in diferencas(antigos, novos) if antigos else []:
        print("  " + linha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
