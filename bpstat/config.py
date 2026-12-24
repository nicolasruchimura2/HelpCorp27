"""Configurações, códigos oficiais do BPstat e tolerâncias de validação."""
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent
DADOS = PASTA / "dados.json"

URL = (
    "https://bpstat.bportugal.pt/data/v1/domains/168/datasets/"
    "332441c9d65de71a0c842ac6496c1ee2/?lang=PT&obs_last_n=2"
)

# Códigos do BPstat: (código CAE, nome na página, forma usada no título)
SETORES = [
    ("7663", "Comércio", "é o comércio"),
    ("7580", "Indústria", "é a indústria"),
    ("7659", "Construção", "é a construção"),
    ("7666", "Transportes e armazenagem", "são os transportes"),
    ("7594", "Outros serviços", "são os outros serviços"),
    ("7581", "Eletricidade, gás e água", "é a eletricidade, gás e água"),
]

# Códigos de unidade no BPstat
PERCENTAGEM, NUMERO, DIAS = "3327", "3324", "3330"

# campo: (código do indicador, unidade, mínimo, máximo, variação trimestral máxima)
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


class ErroDados(Exception):
    """Os dados não podem ser publicados."""
