# Teste de stress dos setores

Aplicação web modular que mostra como seis setores da economia portuguesa reagem a uma subida dos juros, a clientes que pagam mais tarde e a uma queda do EBITDA. Usa dados trimestrais do [BPstat](https://bpstat.bportugal.pt/dominios/168), do Banco de Portugal. Projeto independente, sem ligação ao Banco de Portugal.

A [documentação completa](DOCUMENTACAO.md) explica os conceitos, os gráficos, as contas e a arquitetura do projeto.

## Estrutura do projeto

```text
├── index.html                  # Entrada semântica da aplicação web
├── dados.json                  # Fonte única de dados do BPstat
├── atualizar.py                # CLI de atualização dos dados
├── bpstat/                     # Pipeline Python (config, client, validator, storage)
├── src/
│   ├── styles/                 # CSS modular (tokens, hero, company, methodology)
│   └── js/                     # Módulos ES (model, format, data, ui, main)
├── tests/
│   ├── test_atualizar.py       # Testes unitários Python (unittest)
│   ├── model.test.mjs          # Testes unitários do modelo financeiro (node --test)
│   └── fixtures/               # Cópia fixa dos dados usada nos testes do modelo
└── .github/workflows/          # Atualização mensal automática e deploy no Pages
```

## Como executar localmente

A aplicação usa módulos ES nativos e lê `dados.json` via `fetch`, sem necessidade de build:

```bash
python -m http.server 8000
```

Depois abra `http://localhost:8000` no browser.

## Atualização de dados e testes

`atualizar.py` lê a API do BPstat através do pacote `bpstat/`, valida os dados e atualiza `dados.json`. Só precisa da biblioteca padrão do Python (e Node.js para os testes do modelo JS).

```bash
python atualizar.py                          # atualiza dados.json
python atualizar.py --verificar              # compara dados.json com a fonte, sem escrever
python -m unittest discover -s tests -v      # testes Python, sem rede
node --test tests/model.test.mjs             # testes do modelo JS, sem rede
```

No GitHub, uma tarefa corre no dia 15 de cada mês, corre os testes, atualiza `dados.json` e publica a página no GitHub Pages. Também se pode [correr à mão](DOCUMENTACAO.md#92-correr-à-mão).

## O que é validado

Se uma destas verificações falhar, nada é escrito:

- existe exatamente uma série por setor e indicador, na unidade esperada;
- todos os valores são do mesmo trimestre, que não é anterior ao já publicado nem demasiado antigo;
- capital próprio, financiamentos, fornecedores e restantes passivos somam 100% do ativo (±0,3);
- a cobertura publicada coincide com EBITDA ÷ (dívida × custo), com 15% de tolerância. Desde 2006, o desvio máximo foi de 11%;
- cada valor está dentro de limites plausíveis e não salta demasiado face ao trimestre anterior. Um salto real aceita-se com `--aceitar-saltos`, depois de confirmado na fonte.

## Limites

São agregados setoriais e um exercício de cenários. Não é uma previsão nem aconselhamento financeiro.
