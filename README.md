# Teste de stress dos setores

Página interativa que mostra como seis setores da economia portuguesa reagem a uma subida dos juros, a clientes que pagam mais tarde e a uma queda do EBITDA. Usa dados trimestrais do [BPstat](https://bpstat.bportugal.pt/dominios/168), do Banco de Portugal. Projeto independente, sem ligação ao Banco de Portugal.

A [documentação completa](DOCUMENTACAO.md) explica os conceitos, os gráficos, as contas e o programa.

## Como funciona

`atualizar.py` lê a API do BPstat, valida os dados e escreve-os na página e em `dados.json`, com o identificador de cada série. Só precisa de Python.

```
python atualizar.py              # atualiza
python atualizar.py --verificar  # compara a página com a fonte, sem escrever
python -m unittest               # testes, sem rede
```

No GitHub, uma tarefa corre no dia 15 de cada mês, atualiza os dados e publica a página.

## O que é validado

Se uma destas verificações falhar, nada é escrito:

- existe exatamente uma série por setor e indicador, na unidade esperada;
- todos os valores são do mesmo trimestre, que não é anterior ao já publicado nem demasiado antigo;
- capital próprio, financiamentos, fornecedores e restantes passivos somam 100% do ativo (±0,3);
- a cobertura publicada coincide com EBITDA ÷ (dívida × custo), com 15% de tolerância. Desde 2006, o desvio máximo foi de 11%;
- cada valor está dentro de limites plausíveis e não salta demasiado face ao trimestre anterior. Um salto real aceita-se com `--aceitar-saltos`, depois de confirmado na fonte.

## Limites

São agregados setoriais e um exercício de cenários. Não é uma previsão nem aconselhamento financeiro.
