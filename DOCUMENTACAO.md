# Documentação: Teste de stress dos setores

Este documento explica o que a página mostra, como ler cada gráfico e número, de onde vêm os dados, como se fazem as contas e como tudo se mantém atualizado. As partes 1 a 6 não exigem conhecimentos técnicos. As partes 7 a 10 são para quem mexe no código.

Os exemplos usam os dados do 2.º trimestre de 2026. Quando a página for atualizada, os números mudam, mas as explicações mantêm-se.

1. [A ideia em um minuto](#1-a-ideia-em-um-minuto)
2. [Os conceitos](#2-os-conceitos)
3. [A página, elemento a elemento](#3-a-página-elemento-a-elemento)
4. [Como se fazem as contas](#4-como-se-fazem-as-contas)
5. [O que os resultados dizem](#5-o-que-os-resultados-dizem)
6. [Limites e erros de leitura](#6-limites-e-erros-de-leitura)
7. [Os dados](#7-os-dados)
8. [Arquitetura e programa de atualização](#8-arquitetura-e-programa-de-atualização)
9. [Publicação automática no GitHub](#9-publicação-automática-no-github)
10. [Alterar o projeto](#10-alterar-o-projeto)
11. [Glossário](#11-glossário)
12. [Fontes](#12-fontes)

## 1. A ideia em um minuto

As empresas pagam juros com o dinheiro que a atividade gera. Se geram 10 e pagam 1 de juros, têm muita folga. Se geram 1,2 e pagam 1, basta um contratempo para ficarem em dificuldades.

A página mede essa folga em seis setores portugueses e responde a uma pergunta: **o que lhe acontece se os juros subirem, os clientes pagarem mais tarde ou o resultado cair?**

A isto chama-se teste de stress. Não tenta adivinhar o futuro. Supõe um choque e calcula a consequência.

## 2. Os conceitos

**EBITDA.** O resultado da atividade antes de juros, impostos, depreciações e amortizações. É uma aproximação ao dinheiro que o negócio gera, mas não é o mesmo que dinheiro em caixa.

**Gastos de financiamento.** O que a empresa paga por ter dívida, sobretudo juros.

**Folga** (tecnicamente, cobertura dos gastos de financiamento). Quantas vezes o EBITDA cobre esses gastos:

> Folga = EBITDA ÷ gastos de financiamento

| Folga | Leitura |
|---|---|
| 11,5 vezes | Por cada euro de juros, a atividade gera 11,50 € |
| 2 vezes | Metade do EBITDA vai para juros |
| 1 vez | O EBITDA só chega para os juros e não sobra nada |
| Abaixo de 1 | O EBITDA não chega. O Banco de Portugal descreve-o como "elevada pressão financeira" |

**Ativo.** Tudo o que a empresa tem: edifícios, máquinas, mercadoria, dinheiro e valores a receber. A página apresenta muitos dados em percentagem do ativo para poder comparar setores de tamanhos diferentes.

**Clientes.** O dinheiro que os clientes já devem, mas ainda não pagaram.

**Prazo médio de recebimentos.** Quantos dias, em média, a empresa demora a receber.

**Ponto percentual (p.p.).** A diferença entre duas percentagens. Se o juro passa de 4,8% para 5,8%, subiu 1 ponto percentual.

## 3. A página, elemento a elemento

![Primeira parte da página, com os cursores à esquerda, o gráfico dos setores à direita e três números em baixo](docs/grafico.png)

### 3.1 O título

Muda sozinho e indica o setor que **perde a maior percentagem** da sua folga no choque escolhido. Não é o setor com menos folga. No choque inicial, o comércio perde 48% e fica com 6,0 vezes. A eletricidade perde 29%, mas fica com 3,1. O título fala do comércio, embora a eletricidade fique mais perto do limite.

Se só o EBITDA cair, todos os setores perdem a mesma percentagem, e o título di-lo.

### 3.2 Os quatro cursores

| Cursor | O que simula | Intervalo | Início |
|---|---|---|---|
| Subida dos juros | Quantos pontos percentuais sobe o custo da dívida | 0 a 4 p.p. | +1,00 |
| Clientes pagam mais tarde | Dias a mais até receber | 0 a 90 dias | +15 |
| Queda do EBITDA | Quanto diminui o resultado da atividade | 0 a 50% | −10% |
| Dívida que sente a subida | Parte da dívida atual cujo juro sobe | 0 a 100% | 100% |

O quarto cursor existe porque nem toda a dívida reage logo. Um empréstimo a taxa fixa não muda quando os juros sobem. Com 100%, a página assume o pior caso.

### 3.3 Os quatro botões

| Botão | Juros | Atraso | Queda do EBITDA |
|---|---|---|---|
| Repor | +1 p.p. | +15 dias | −10% |
| Só juros | +2 p.p. | nenhum | nenhuma |
| Só atrasos | nenhuma subida | +30 dias | nenhuma |
| Severo | +3 p.p. | +45 dias | −30% |

Todos põem a dívida que sente a subida em 100%. O botão do cenário ativo fica branco. "Repor" volta aos valores iniciais dos cursores e, por isso, não se marca. Não altera o setor escolhido nem os números da sua empresa.

### 3.4 O gráfico dos setores

Cada linha é um setor e tem três elementos:

- **Barra verde-escura, mais larga:** a folga atual.
- **Barra verde-clara, por dentro:** a folga depois do choque.
- **Linha coral vertical:** o limite de 1 vez, em que o EBITDA só chega para os juros.

Como ler:

- O verde-escuro que fica à vista é a **folga perdida**.
- A distância entre a ponta clara e a linha coral é a **margem que resta**.
- Se a barra clara não chegar à linha, o EBITDA do setor não cobre os juros.
- À direita, `11,5 → 6,0` significa que a folga passa de 11,5 para 6,0 vezes.

Todas as barras usam a mesma escala e podem ser comparadas entre si. A escala vai até 12 vezes, ou mais se algum setor ultrapassar esse valor.

Carregar num setor seleciona-o. A linha fica destacada e os três números por baixo passam a referir-se a ele.

**No telemóvel**, o gráfico fica por baixo dos cursores. Para se ver o efeito enquanto se mexe neles, uma faixa no fundo do ecrã mostra a folga do setor selecionado, antes e depois do choque. Ao descer a página, a faixa para por cima do gráfico.

### 3.5 Os três números grandes

No choque inicial, com o comércio selecionado:

- **6,0 vezes:** a folga do setor depois do choque.
- **73 000 €:** o dinheiro que falta por cada milhão de euros de ativo, porque os clientes pagam mais tarde. É arredondado ao milhar.
- **+72%:** quanto aumentam os gastos anuais de financiamento. Junta o juro mais alto na dívida que já existe e o custo da dívida nova.

### 3.6 "E na sua empresa?"

Aplica o mesmo choque aos números de uma empresa. Os valores iniciais são inventados.

| Campo | Onde encontrar |
|---|---|
| EBITDA anual | Demonstração dos resultados, antes de depreciações, gastos de financiamento e impostos |
| Gastos de financiamento anuais | Demonstração dos resultados, juros e gastos similares |
| Dívida financeira | Balanço, financiamentos obtidos, correntes e não correntes |
| Clientes por receber | Balanço, rubrica de clientes |
| Prazo médio de recebimentos | 365 × clientes ÷ vendas anuais com IVA |

Os valores podem ter espaços, pontos nos milhares e vírgula nos decimais. Os resultados são:

- **O número grande:** a folga depois do choque, comparada com a de hoje.
- **Caixa extra necessária:** o dinheiro que falta enquanto os clientes não pagam.
- **Gastos de financiamento:** quanto passam a custar por ano.

O botão "Usar um exemplo do setor" preenche os campos com uma empresa fictícia de 2 milhões de euros de ativo e com as proporções do setor selecionado.

As contas são feitas no browser. Os valores escritos não são enviados a ninguém.

### 3.7 A tabela "Dados de partida"

| Coluna | Significado | Comércio |
|---|---|---|
| EBITDA (% do ativo) | EBITDA de um ano por cada 100 € de ativo | 9,5% |
| Dívida (% do ativo) | Dívida financeira por cada 100 € de ativo | 17,1% |
| Custo da dívida | Gastos de financiamento anuais por cada 100 € de dívida | 4,8% |
| Folga (vezes) | EBITDA ÷ gastos de financiamento, antes do choque | 11,5 |
| Clientes (% do ativo) | Valores a receber de clientes por cada 100 € de ativo | 18,4% |
| Receber (dias) | Prazo médio de recebimentos | 38 |

## 4. Como se fazem as contas

### 4.1 As fórmulas

Para um setor, usa-se uma empresa imaginária com 100 € de ativo. Para a sua empresa, usam-se os euros indicados.

1. **Gastos atuais** = EBITDA ÷ folga atual
2. **Juros a mais na dívida atual** = dívida × parte que sente a subida × subida dos juros
3. **Caixa em falta** = clientes × dias a mais ÷ prazo atual
4. **Juros da dívida nova** = caixa em falta × (custo atual da dívida + subida dos juros)
5. **Gastos novos** = 1 + 2 + 4
6. **Folga depois do choque** = EBITDA × (1 − queda) ÷ gastos novos

Na sua empresa, os gastos atuais são os que indicou e o custo atual da dívida é gastos ÷ dívida. Se a dívida for zero, usa-se o custo do setor selecionado.

### 4.2 Exemplo completo: comércio, choque inicial

Juros +1 p.p., 15 dias de atraso e EBITDA −10%, por cada 100 € de ativo:

| Passo | Conta | Resultado |
|---|---|---|
| 1. Gastos atuais | 9,5 ÷ 11,5 | 0,826 € |
| 2. Juros a mais | 17,1 × 100% × 1% | 0,171 € |
| 3. Caixa em falta | 18,4 × 15 ÷ 38 | 7,263 € |
| 4. Juros da dívida nova | 7,263 × (4,8% + 1%) | 0,421 € |
| 5. Gastos novos | 0,826 + 0,171 + 0,421 | 1,418 € |
| 6. Folga | 9,5 × 90% ÷ 1,418 | **6,0 vezes** |

Daqui saem os outros dois números: 7,263 € por cada 100 € são cerca de 73 000 € por milhão, e passar de 0,826 para 1,418 é um aumento de 72%.

### 4.3 Porque é que o atraso custa dinheiro

Se os clientes pagam em 53 dias em vez de 38, a empresa continua a pagar salários e fornecedores nas datas habituais. Tem de cobrir a diferença. O modelo assume que pede emprestado todo esse valor e que a dívida nova dura o ano inteiro.

A dívida nova é sempre contratada já ao juro mais alto, mesmo com o quarto cursor em 0%. Esse cursor só protege a dívida que já existe.

## 5. O que os resultados dizem

Folga depois de cada cenário:

| Setor | Hoje | Inicial | Só juros | Só atrasos | Severo |
|---|---|---|---|---|---|
| Comércio | 11,5 | 6,0 | 8,1 | 6,2 | 2,2 |
| Indústria | 11,0 | 6,7 | 7,6 | 7,8 | 2,8 |
| Construção | 9,0 | 5,8 | 6,4 | 6,7 | 2,6 |
| Transportes e armazenagem | 7,6 | 5,3 | 5,8 | 6,2 | 2,7 |
| Outros serviços | 7,4 | 5,0 | 5,0 | 6,5 | 2,5 |
| Eletricidade, gás e água | 4,4 | 3,1 | 3,0 | 4,1 | 1,6 |

- **O comércio é o mais sensível aos atrasos.** Tem muito dinheiro por receber (18,4% do ativo) e um prazo curto (38 dias). Trinta dias a mais quase duplicam esse valor.
- **A eletricidade quase não sente os atrasos.** Só 3,5% do ativo são valores a receber. Mas tem a maior dívida (41,3% do ativo) e a menor folga de partida, por isso fica mais perto do limite em todos os cenários.
- **Uma subida dos juros atinge os seis de forma parecida.** Com +2 pontos, perdem entre 24% e 32% da folga. O maior impacto é nos outros serviços e o menor nos transportes, que já pagam o juro mais alto.
- **Nenhum setor desce abaixo de 1 vez no cenário severo.** Isto vale para o conjunto de cada setor, não para cada empresa.

A frase "no comércio, um atraso de 30 dias pesa mais do que 2 pontos nos juros" compara estes dois choques concretos. Com outros valores, a conclusão pode mudar.

## 6. Limites e erros de leitura

**O que o modelo deixa de fora**

- **As empresas dentro do setor.** Um setor com folga de 9 vezes pode ter muitas empresas abaixo de 1.
- **Defesas da empresa.** Não conta com dinheiro em caixa, corte de custos, subida de preços nem mais prazo dos fornecedores. Isto torna o resultado mais duro do que a realidade.
- **Outros pagamentos.** Não conta com impostos, investimento nem reembolso dos empréstimos. Isto torna o resultado mais brando do que a realidade.
- **Ligações entre choques.** Na vida real, uma crise pode trazer os três ao mesmo tempo. Aqui, é o utilizador que os combina.

**O caso do comércio.** O prazo médio divide o que os clientes devem por **todas** as vendas, incluindo as pagas na hora. Quem compra a crédito demora, por isso, mais do que 38 dias. O modelo aplica o atraso à média, o que exagera o choque face a setores que vendem quase tudo a crédito.

**Erros a evitar**

| Não diga | Diga |
|---|---|
| "O comércio vai perder metade da folga" | "Neste cenário, o comércio perderia cerca de metade da folga" |
| "O comércio é o setor mais frágil" | "O comércio é o que perde mais folga neste choque" |
| "As empresas do setor cobrem os juros 11,5 vezes" | "No conjunto do setor, o EBITDA cobre os juros 11,5 vezes" |

Não é uma previsão nem aconselhamento financeiro. O projeto é independente e não tem ligação ao Banco de Portugal.

## 7. Os dados

### 7.1 Origem

Vêm do [domínio 168 do BPstat](https://bpstat.bportugal.pt/dominios/168), o portal de estatísticas do Banco de Portugal. A base é o Inquérito Trimestral às Empresas Não Financeiras, feito pelo INE em parceria com o Banco de Portugal, a uma amostra de empresas. Os resultados são estimativas para o setor e podem ser revistos.

Só entram empresas **privadas**, de **todas as dimensões**. Agricultura e pescas ficam de fora. A página também não mostra as sedes sociais, que o BPstat publica à parte.

### 7.2 Definições oficiais

| Na página | Nome no BPstat | Fórmula |
|---|---|---|
| EBITDA (% do ativo) | Rendibilidade do ativo | EBITDA ÷ ativo |
| Dívida (% do ativo) | Financiamentos obtidos em percentagem do ativo | Financiamentos obtidos ÷ ativo |
| Custo da dívida | Custo dos financiamentos obtidos | Gastos de financiamento ÷ financiamentos obtidos |
| Folga | Cobertura dos gastos de financiamento | EBITDA ÷ gastos de financiamento |
| Clientes (% do ativo) | Clientes em percentagem do ativo | Clientes ÷ ativo |
| Receber (dias) | Prazo médio de recebimentos | 365 × clientes ÷ vendas e serviços, ajustados de IVA |

### 7.3 "2.º trimestre" não quer dizer três meses

- Os valores de resultados, como EBITDA e gastos, somam os **últimos quatro trimestres**. São, portanto, anuais.
- Nos rácios que os comparam com o balanço, usa-se a **média** dos últimos quatro trimestres.
- A dívida e os clientes em percentagem do ativo usam o valor do **fim do trimestre**.

Por isso, recalcular a folga a partir das outras colunas dá um valor próximo, mas não igual. No comércio, 9,5 ÷ (17,1% × 4,8%) dá 11,6 em vez de 11,5. A página parte sempre da folga oficial.

### 7.4 Uma dúvida em aberto

A descrição da série "Serviços exceto transportes", que a página chama "Outros serviços", diz que inclui a secção G, que é o comércio. Os dados indicam o contrário: o total das empresas só se reconstitui bem quando o comércio entra em separado. Parece um lapso na descrição, mas **falta confirmá-lo com o Banco de Portugal**.

## 8. Arquitetura e programa de atualização

### 8.1 Os ficheiros

| Ficheiro / Pasta | Função |
|---|---|
| `index.html` | Estrutura HTML semântica da aplicação |
| `src/styles/` | Folhas de estilo separadas por secção (`tokens`, `hero`, `company`, `methodology`, `main`) |
| `src/js/` | Módulos ES da interface e do modelo (`model`, `format`, `data`, `ui`, `main`) |
| `dados.json` | Fonte única dos dados em uso, com o identificador de cada série |
| `atualizar.py` | Ponto de entrada CLI para atualizar e verificar `dados.json` |
| `bpstat/` | Pacote Python modular (`config`, `client`, `validator`, `storage`) |
| `tests/test_atualizar.py` | Testes unitários do pipeline Python (`unittest`) |
| `tests/model.test.mjs` | Testes unitários do modelo financeiro e formatação em JS (`node --test`) |
| `tests/fixtures/` | Cópia fixa dos dados do 2.º trimestre de 2026, usada nos testes do modelo. Não se atualiza com o `dados.json` |
| `.github/workflows/atualizar.yml` | A tarefa automática no GitHub |
| `docs/grafico.png` | A imagem usada neste documento |

### 8.2 Usar

Só precisa de Python (sem instalar pacotes) para atualizar dados e servir a página localmente, e de Node.js para correr os testes de JavaScript:

```
python -m http.server 8000                  # abre a página em http://localhost:8000
python atualizar.py                         # atualiza o dados.json
python atualizar.py --verificar             # compara dados.json com a fonte, sem escrever
python atualizar.py --aceitar-saltos        # aceita uma variação invulgar já confirmada
python -m unittest discover -s tests -v     # corre os testes Python, sem internet
node --test tests/model.test.mjs            # corre os testes do modelo JS, sem internet
```

O programa `atualizar.py` termina com o código 0 se correu bem, 1 se `--verificar` encontrou diferenças e 2 se houve um erro.

### 8.3 O que acontece em cada atualização

1. **Descarrega** (`bpstat/client.py`) os dois trimestres mais recentes da API do BPstat. Se a ligação falhar, tenta até quatro vezes.
2. **Escolhe** (`bpstat/validator.py`) uma série por setor e indicador, pelos códigos oficiais e não pelos nomes.
3. **Valida** (`bpstat/validator.py`) tudo. Se houver um problema, mostra a lista completa e não escreve nada.
4. **Escreve** (`bpstat/storage.py`) os números e as datas em `dados.json`, e lista o que mudou. A página lê `dados.json` diretamente ao carregar.

### 8.4 As validações

| Verificação | Erro que apanha |
|---|---|
| Uma única série por setor e indicador, na unidade certa | Mudanças na estrutura da fonte |
| Todos os valores existem no trimestre mais recente | Publicações incompletas |
| O trimestre não é anterior ao que já está publicado | Recuos da fonte |
| O trimestre terminou há menos de 230 dias | Fonte parada. A publicação costuma demorar cerca de 100 |
| Valores dentro de limites plausíveis | Erros de unidade ou de vírgula |
| Capital próprio + dívida + fornecedores + outros passivos = 100% (±0,3) | Séries trocadas ou incoerentes |
| Folga próxima de EBITDA ÷ (dívida × custo), até 15% de diferença | Idem |
| Variação trimestral dentro do habitual | Valores invulgares, que uma pessoa deve confirmar |

A tolerância de 15% vem do histórico: desde 2006, a maior diferença foi de 11%. No balanço, foi de 0,1.

### 8.5 Problemas frequentes

| Mensagem | O que fazer |
|---|---|
| "BPstat não respondeu como esperado" | Tentar mais tarde. Se for sempre o erro 403, a fonte está a recusar o pedido |
| "passou de X para Y; confirme na fonte" | Ver a série em `https://bpstat.bportugal.pt/serie/` seguido do identificador que está no `dados.json`. Se estiver certo, usar `--aceitar-saltos` |
| "esperava 1 série e encontrei 0" | O BPstat mudou os códigos. É preciso atualizar as listas em `bpstat/config.py` |
| "a fonte pode ter parado" | Verificar no BPstat se houve atraso na publicação |

## 9. Publicação automática no GitHub

A tarefa está configurada em `.github/workflows/atualizar.yml`:

- corre no dia 15 de cada mês, à mão ou quando há alterações no ramo `main`;
- corre os testes Python e JavaScript, atualiza `dados.json` e publica `index.html`, `dados.json` e `src/` no GitHub Pages;
- se um teste ou validação falhar, para e a página publicada fica como estava.

Corre todos os meses, embora os dados sejam trimestrais, para apanhar cada publicação com pouco atraso.

### 9.1 Ligar

1. Em Settings → Pages, escolher "GitHub Actions" como origem. Se a origem for um ramo, o GitHub publica cada alteração sem correr os testes.
2. Correr a tarefa à mão uma vez, como se explica a seguir.

### 9.2 Correr à mão

É útil logo a seguir a uma publicação do Banco de Portugal, sem esperar pelo dia 15.

1. Em Actions → "Atualizar e publicar", carregar em "Run workflow" e escolher o ramo `main`.
2. No passo "Atualizar dados", confirmar a mensagem `dados.json atualizado com dados de` seguida da data do trimestre. Se algum indicador mudou, aparece por baixo o valor antigo e o novo.
3. Na página publicada, confirmar a data em "Dados verificados na fonte em".

Com valores válidos, a tarefa grava em `main` um commit "Dados verificados no BPstat", mesmo que só mude a data de verificação. Se falhar, a mensagem está no mesmo passo e a secção 8.5 diz o que fazer.

### 9.3 Primeira execução confirmada

A tarefa foi corrida à mão a 27 de dezembro de 2026 e terminou sem erros em 23 segundos ([registo no GitHub](https://github.com/nicolasruchimura2/HelpCorp27/actions/runs/52191375520)).

| Verificação | Resultado |
|---|---|
| O BPstat aceita pedidos vindos do GitHub | Sim |
| Testes Python e JavaScript | Passaram |
| Dados recebidos | 2.º trimestre de 2026, sem alterações nos indicadores |
| Commit automático em `main` | `f088fd8`, só com a nova data de verificação |
| Página publicada | Mostra a data de 27 de dezembro de 2026 |

Esta execução não testou a passagem para um trimestre novo, porque a fonte ainda tinha os mesmos dados.

## 10. Alterar o projeto

**Fonte única de dados.** A interface carrega `dados.json` dinamicamente (`src/js/data.js`) e formata datas e números em `src/js/format.js`. Já não é necessário editar marcas comentadas no HTML.

**Os nomes curtos nos dados (`dados.json`)**

| Nome | Significado |
|---|---|
| `n`, `a` | Nome do setor e forma usada no título |
| `e`, `f`, `k` | EBITDA (% do ativo), dívida (% do ativo) e custo da dívida (%) |
| `c`, `r`, `p` | Folga, clientes (% do ativo) e prazo de recebimento |
| `ju`, `di`, `eb`, `va` | Os quatro cursores, pela ordem da página |
| `N`, `I1` | Caixa em falta e gastos novos |

**Alterações comuns**

- **Mudar um cenário:** editar `CENARIOS` em `src/js/model.js`.
- **Mudar o modelo:** editar `calcularChoque` em `src/js/model.js` (serve os setores e a empresa) e correr `node --test tests/model.test.mjs`. Atualizar também a parte 4 e o texto "Como se fazem as contas" em `index.html`.
- **Mudar estilos:** editar o ficheiro temático correspondente em `src/styles/`.
- **Mudar um setor:** editar `SETORES` em `bpstat/config.py`, com o código do BPstat, e correr `python atualizar.py`.

## 11. Glossário

| Termo | Significado |
|---|---|
| Agregado | Soma de todas as empresas de um setor, tratada como uma só |
| API | Forma de um programa pedir dados a outro sem passar por uma página |
| Balanço | Retrato do que a empresa tem e deve numa data |
| BPstat | Portal de estatísticas do Banco de Portugal |
| Capital próprio | Parte do ativo que pertence aos sócios e não a credores |
| Choque | Mudança desfavorável que se supõe para testar o efeito |
| Demonstração dos resultados | Rendimentos e gastos de um período |
| Fornecedores | O que a empresa deve a quem lhe vendeu |
| GitHub Pages | Serviço que publica páginas a partir de um repositório |
| Rácio | Divisão entre dois valores, para os comparar |
| Série | Um indicador ao longo do tempo, com identificador próprio no BPstat |
| Taxa variável | Juro que muda com o mercado durante o empréstimo |

## 12. Fontes

- Banco de Portugal, [Indicadores trimestrais das empresas](https://bpstat.bportugal.pt/dominios/168): os dados.
- Banco de Portugal, [Estatísticas das empresas da Central de Balanços, documento metodológico](https://bpstat.bportugal.pt/api/media/files/documentos/dm_est_empresas_cb.pdf): origem dos dados, períodos e médias.
- Banco de Portugal, [Suplemento 2/2013 ao Boletim Estatístico](https://www.bportugal.pt/sites/default/files/anexos/pdf-boletim/suplemento-2-2013.pdf): fórmulas dos rácios trimestrais.
- Banco de Portugal, [Quadros do setor, metodologia](https://www.bportugal.pt/sites/default/files/anexos/QS_QES_metologia_apuramento_resultados.pdf): significado da cobertura e do custo dos financiamentos.
