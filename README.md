# Análise de Crédito

Projeto de portfólio de Daniel de Oliveira Sá, estudante de Administração e de Análise e Desenvolvimento de Sistemas na FAESA, em Vitória, no Espírito Santo.

Projeto desenvolvido com apoio de IA, para fins de estudo e portfólio.

## Objetivo

Simular a triagem de crédito de uma carteira com 500 clientes e classificar cada cliente em Aprovar, Revisão manual ou Recusar. A ideia é praticar, em um mesmo projeto, lógica de crédito, análise de dados, SQL e apresentação de resultados.

Todos os dados são sintéticos, gerados pelo próprio script. Nenhum dado real de cliente foi utilizado.

## Como a regra de risco funciona

Cada cliente recebe um índice de risco. O índice é a soma dos pontos de quatro fatores. Quanto maior o total, maior o risco estimado.

| Fator | Condição | Pontos |
| --- | --- | --- |
| Score de crédito | Abaixo de 550 | 35 |
| Score de crédito | De 550 a 649 | 20 |
| Score de crédito | De 650 a 749 | 8 |
| Score de crédito | 750 ou mais | 0 |
| Comprometimento de renda | Acima de 45% da renda | 25 |
| Comprometimento de renda | Acima de 30% até 45% da renda | 12 |
| Comprometimento de renda | Até 30% da renda | 0 |
| Atrasos nos últimos 12 meses | Cada atraso registrado | 10 |
| Uso do limite atual | Acima de 80% do limite | 15 |
| Uso do limite atual | Acima de 60% até 80% do limite | 7 |
| Uso do limite atual | Até 60% do limite | 0 |

A decisão sugerida sai do total de pontos:

* Abaixo de 25 pontos: Aprovar.
* De 25 a 49 pontos: Revisão manual.
* A partir de 50 pontos: Recusar.

Os pontos de cada fator ficam salvos no arquivo de dados, nas colunas pontos_score, pontos_comprometimento, pontos_atrasos e pontos_uso_limite. Assim, qualquer decisão pode ser explicada fator a fator, sem caixa preta.

## Como os dados foram gerados

O script sorteia renda, idade, atrasos e comprometimento de renda. O score não é sorteado de forma independente: ele parte de uma base e cai conforme os atrasos e o comprometimento aumentam, com um ruído aleatório. Isso imita o comportamento esperado na vida real, em que quem atrasa mais ou deve mais tende a ter score menor.

A coluna inadimplente também é simulada. A probabilidade de o cliente aparecer como inadimplente cresce com o índice de risco, mas continua existindo aleatoriedade. Ou seja, risco alto aumenta a chance de inadimplência simulada, sem transformar isso em certeza. Essa coluna serve para análises como a taxa de inadimplência por faixa de score e por decisão, sempre lembrando que o resultado é simulado.

A semente de aleatoriedade é fixa, com random.seed(42). Rodando o script de novo, os mesmos 500 clientes são gerados e os mesmos números aparecem.

## Resultados da simulação

Números calculados pelo script na execução atual:

* Clientes analisados: 500.
* Aprovar: 209 clientes, o que corresponde a 41,8% da carteira.
* Revisão manual: 204 clientes, o que corresponde a 40,8% da carteira.
* Recusar: 87 clientes, o que corresponde a 17,4% da carteira.
* Score médio da carteira: 674,4.
* Renda média mensal: R$ 4.295,66.
* Índice de risco médio: 30,9 pontos.
* Inadimplência simulada: 107 clientes, o que corresponde a 21,4% da carteira.

A taxa de inadimplência simulada cresce conforme a decisão fica mais rigorosa, o que indica que a regra separa grupos com riscos diferentes dentro da própria simulação. Os detalhes por faixa de score estão no painel e nas consultas SQL.

## Limitações honestas

* Os dados são sintéticos. Eles imitam padrões esperados, mas não representam clientes reais nem uma carteira de verdade.
* A regra de risco é simples e usa pesos escolhidos para estudo. Em uma instituição real, os pesos viriam de análise estatística sobre histórico real e de políticas internas de crédito.
* As variáveis são simuladas, inclusive a inadimplência. Por isso, nenhuma conclusão deste projeto vale como previsão sobre pessoas reais.
* O projeto não considera garantias, tempo de relacionamento, tipo de produto, taxa de juros nem custo de capital, fatores que uma análise de crédito completa levaria em conta.
* A decisão é apenas uma sugestão de triagem. Casos de revisão manual existem justamente porque regra automática não substitui análise humana.

## Como rodar

Na pasta do projeto, execute:

```bash
python3 codigo/gerar_projeto.py
```

O script usa somente a biblioteca padrão do Python, sem instalar nada. Ele gera novamente a base de dados, o resumo em formato JSON e o painel. Depois, abra o arquivo painel/dashboard.html no navegador.

Para rodar as consultas SQL, importe o arquivo de dados no SQLite seguindo as instruções no topo do arquivo sql/consultas.sql.

## Estrutura de pastas

* codigo: script principal que gera os dados, aplica a regra e monta o painel.
* dados: base de clientes sintéticos em formato CSV e resumo dos indicadores em formato JSON.
* painel: página HTML com os indicadores e a tabela de decisões por faixa de score, gerada pelo script.
* sql: consultas comentadas para analisar a carteira.

## Próximos passos realistas

* Recriar o painel em Power BI a partir do arquivo de dados, praticando medidas e visualizações.
* Criar consultas SQL adicionais, como inadimplência simulada por faixa de renda e por número de atrasos.
* Testar pesos diferentes na regra de risco e comparar como as decisões mudam.
* Estudar um modelo preditivo simples e comparar o resultado com a regra transparente atual, mantendo a explicabilidade como critério.
