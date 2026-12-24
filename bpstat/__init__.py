"""Pipeline de consulta, validação e armazenamento dos dados do BPstat."""
from .client import descarregar, ler_pagina_api, pedir
from .config import (
    DADOS,
    IDADE_MAXIMA,
    INDICADORES,
    NA_PAGINA,
    PASTA,
    SETORES,
    TOL_BALANCO,
    TOL_COBERTURA,
    URL,
    ErroDados,
)
from .storage import carregar_dados, diferencas, escrever, guardar_dados, ler_texto, montar, sao_iguais
from .validator import escolher, validar

__all__ = [
    "DADOS",
    "IDADE_MAXIMA",
    "INDICADORES",
    "NA_PAGINA",
    "PASTA",
    "SETORES",
    "TOL_BALANCO",
    "TOL_COBERTURA",
    "URL",
    "ErroDados",
    "carregar_dados",
    "descarregar",
    "diferencas",
    "escolher",
    "escrever",
    "guardar_dados",
    "ler_pagina_api",
    "ler_texto",
    "montar",
    "pedir",
    "sao_iguais",
    "validar",
]
