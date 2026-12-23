# Análise de Crédito — Finanças + Tecnologia

Projeto de portfólio de **Daniel de Oliveira Sá**, estudante de Administração e de Análise e Desenvolvimento de Sistemas na FAESA, criado para demonstrar na prática a união de mercado financeiro, análise de dados e automação — áreas do estágio em Backoffice | Área de Crédito.

## O que o projeto faz
Simula a triagem de crédito de uma carteira de 500 clientes (dados 100% sintéticos, gerados por script) e classifica cada cliente em **Aprovar**, **Revisão manual** ou **Recusar**, a partir de um índice de risco transparente calculado com:
- Score de crédito
- Comprometimento de renda (dívida mensal / renda)
- Atrasos nos últimos 12 meses
- Uso do limite atual

## Resultados da simulação
- 500 clientes analisados
- 163 aprovados automaticamente (32,6%)
- 244 encaminhados para revisão manual (48,8%)
- 93 recusados (18,6%)
- Score médio da carteira: 673

## Arquivos
- `gerar_projeto.py` — gera a base sintética e aplica a regra de risco
- `clientes_sinteticos.csv` — base gerada (pronta para Excel, Power BI ou SQL)
- `resumo.json` — indicadores da carteira
- `dashboard.html` — painel visual com os indicadores e a lógica da decisão

## Como rodar
```bash
python3 gerar_projeto.py
```
Depois abra `dashboard.html` no navegador.

## Próximos passos
- Recriar o painel em Power BI a partir do CSV
- Consultas SQL sobre a carteira (inadimplência por faixa de score, etc.)
- Modelo preditivo simples em Python para comparar com a regra atual

> Projeto demonstrativo com dados sintéticos. Nenhum dado real de cliente foi utilizado.
