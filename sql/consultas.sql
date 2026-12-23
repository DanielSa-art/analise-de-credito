/* Consultas sobre a carteira sintética de clientes.
   Como usar no SQLite, a partir da pasta do projeto:
   sqlite3 carteira.db
   .mode csv
   .import dados/clientes_sinteticos.csv clientes
   Depois cole qualquer consulta abaixo.
   Todos os dados são fictícios e servem apenas para estudo. */

/* Consulta 1: quantos clientes caem em cada decisão dentro de cada faixa de score.
   Responde se a regra separa bem quem tem score alto de quem tem score baixo. */
SELECT
  CASE
    WHEN CAST(score_credito AS INTEGER) < 550 THEN 'Abaixo de 550'
    WHEN CAST(score_credito AS INTEGER) < 650 THEN 'De 550 a 649'
    WHEN CAST(score_credito AS INTEGER) < 750 THEN 'De 650 a 749'
    ELSE '750 ou mais'
  END AS faixa_score,
  decisao_sugerida,
  COUNT(*) AS clientes
FROM clientes
GROUP BY faixa_score, decisao_sugerida
ORDER BY MIN(CAST(score_credito AS INTEGER)), decisao_sugerida;

/* Consulta 2: taxa de inadimplência simulada em cada decisão.
   Responde se quem a regra recusa realmente concentra mais inadimplência simulada. */
SELECT
  decisao_sugerida,
  COUNT(*) AS clientes,
  SUM(CASE WHEN inadimplente = 'sim' THEN 1 ELSE 0 END) AS inadimplentes,
  ROUND(100.0 * SUM(CASE WHEN inadimplente = 'sim' THEN 1 ELSE 0 END) / COUNT(*), 1) AS taxa_inadimplencia_pct
FROM clientes
GROUP BY decisao_sugerida
ORDER BY taxa_inadimplencia_pct;

/* Consulta 3: comprometimento médio de renda em cada decisão.
   Responde quanto da renda já está comprometido em cada grupo da triagem. */
SELECT
  decisao_sugerida,
  COUNT(*) AS clientes,
  ROUND(AVG(CAST(comprometimento_renda AS REAL)) * 100, 1) AS comprometimento_medio_pct,
  ROUND(AVG(CAST(renda_mensal AS REAL)), 2) AS renda_media
FROM clientes
GROUP BY decisao_sugerida
ORDER BY comprometimento_medio_pct;

/* Consulta 4: clientes com mais atrasos nos últimos 12 meses.
   Responde quem são os casos de comportamento de pagamento mais preocupante. */
SELECT
  id_cliente,
  score_credito,
  atrasos_12m,
  indice_risco,
  decisao_sugerida,
  inadimplente
FROM clientes
ORDER BY CAST(atrasos_12m AS INTEGER) DESC, CAST(indice_risco AS INTEGER) DESC
LIMIT 15;

/* Consulta 5: percentual de revisão manual em cada faixa de renda.
   Responde se a revisão manual pesa mais em alguma faixa de renda da carteira. */
SELECT
  CASE
    WHEN CAST(renda_mensal AS REAL) < 2500 THEN 'Até 2500'
    WHEN CAST(renda_mensal AS REAL) < 4500 THEN 'De 2500 a 4499'
    WHEN CAST(renda_mensal AS REAL) < 7000 THEN 'De 4500 a 6999'
    ELSE '7000 ou mais'
  END AS faixa_renda,
  COUNT(*) AS clientes,
  SUM(CASE WHEN decisao_sugerida = 'Revisão manual' THEN 1 ELSE 0 END) AS revisao_manual,
  ROUND(100.0 * SUM(CASE WHEN decisao_sugerida = 'Revisão manual' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_revisao_manual
FROM clientes
GROUP BY faixa_renda
ORDER BY MIN(CAST(renda_mensal AS REAL));

/* Consulta 6: os 10 clientes de maior risco, com os pontos de cada fator.
   Responde quais fatores explicam os casos mais arriscados da carteira. */
SELECT
  id_cliente,
  score_credito,
  pontos_score,
  pontos_comprometimento,
  pontos_atrasos,
  pontos_uso_limite,
  indice_risco,
  decisao_sugerida,
  inadimplente
FROM clientes
ORDER BY CAST(indice_risco AS INTEGER) DESC, CAST(id_cliente AS INTEGER)
LIMIT 10;
