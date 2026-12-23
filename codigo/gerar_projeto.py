"""Gera a carteira sintética, aplica a regra de risco e monta o painel.

Projeto de estudo com dados fictícios. Nenhum dado real é usado.
Usa somente a biblioteca padrão do Python.
"""

import csv
import json
import pathlib
import random
import statistics
from collections import Counter

# Semente fixa para qualquer pessoa reproduzir os mesmos resultados.
random.seed(42)

# Constantes da regra de risco.
# Cada fator soma pontos. Quanto maior o total, maior o risco.
TOTAL_CLIENTES = 500

# Score: faixas e pontos de cada faixa.
SCORE_MUITO_BAIXO = 550
SCORE_BAIXO = 650
SCORE_MEDIO = 750
PONTOS_SCORE_MUITO_BAIXO = 35
PONTOS_SCORE_BAIXO = 20
PONTOS_SCORE_MEDIO = 8

# Comprometimento de renda: dívida mensal dividida pela renda mensal.
COMPROMETIMENTO_ALTO = 0.45
COMPROMETIMENTO_MEDIO = 0.30
PONTOS_COMPROMETIMENTO_ALTO = 25
PONTOS_COMPROMETIMENTO_MEDIO = 12

# Atrasos nos últimos 12 meses: pontos por atraso registrado.
PONTOS_POR_ATRASO = 10

# Uso do limite atual: fração do limite já utilizada.
USO_LIMITE_ALTO = 0.80
USO_LIMITE_MEDIO = 0.60
PONTOS_USO_LIMITE_ALTO = 15
PONTOS_USO_LIMITE_MEDIO = 7

# Limites de decisão a partir do índice de risco total.
RISCO_MAXIMO_APROVACAO = 25
RISCO_MAXIMO_REVISAO = 50

# Pastas do projeto, localizadas a partir deste arquivo.
BASE = pathlib.Path(__file__).resolve().parent.parent
PASTA_DADOS = BASE / "dados"
PASTA_PAINEL = BASE / "painel"


def calcular_risco(score, comprometimento, atrasos, uso_limite):
    """Calcula o índice de risco e devolve o total e os pontos por fator.

    Devolver os pontos separados permite explicar cada decisão fator a fator.
    """
    if score < SCORE_MUITO_BAIXO:
        pontos_score = PONTOS_SCORE_MUITO_BAIXO
    elif score < SCORE_BAIXO:
        pontos_score = PONTOS_SCORE_BAIXO
    elif score < SCORE_MEDIO:
        pontos_score = PONTOS_SCORE_MEDIO
    else:
        pontos_score = 0

    if comprometimento > COMPROMETIMENTO_ALTO:
        pontos_comprometimento = PONTOS_COMPROMETIMENTO_ALTO
    elif comprometimento > COMPROMETIMENTO_MEDIO:
        pontos_comprometimento = PONTOS_COMPROMETIMENTO_MEDIO
    else:
        pontos_comprometimento = 0

    pontos_atrasos = atrasos * PONTOS_POR_ATRASO

    if uso_limite > USO_LIMITE_ALTO:
        pontos_uso_limite = PONTOS_USO_LIMITE_ALTO
    elif uso_limite > USO_LIMITE_MEDIO:
        pontos_uso_limite = PONTOS_USO_LIMITE_MEDIO
    else:
        pontos_uso_limite = 0

    total = (
        pontos_score
        + pontos_comprometimento
        + pontos_atrasos
        + pontos_uso_limite
    )
    return {
        "total": total,
        "pontos_score": pontos_score,
        "pontos_comprometimento": pontos_comprometimento,
        "pontos_atrasos": pontos_atrasos,
        "pontos_uso_limite": pontos_uso_limite,
    }


def decidir(indice_risco):
    """Transforma o índice de risco na decisão sugerida."""
    if indice_risco < RISCO_MAXIMO_APROVACAO:
        return "Aprovar"
    if indice_risco < RISCO_MAXIMO_REVISAO:
        return "Revisão manual"
    return "Recusar"


def gerar_cliente(id_cliente):
    """Gera um cliente sintético com variáveis relacionadas entre si."""
    renda = round(random.lognormvariate(8.2, 0.55), 2)
    idade = random.randint(21, 65)

    # Primeiro sorteamos comportamento de pagamento e endividamento.
    atrasos = random.choices([0, 1, 2, 3], weights=[78, 12, 6, 4])[0]
    comprometimento = round(random.uniform(0, 0.65), 3)
    divida = round(renda * comprometimento, 2)

    # O score depende dos atrasos e do comprometimento, com ruído aleatório.
    # Assim, quem atrasa mais ou deve mais tende a ter score menor, como na vida real.
    score_base = 730 - atrasos * 45 - comprometimento * 130
    score = max(300, min(1000, int(random.gauss(score_base, 85))))

    limite = round(renda * random.uniform(0.5, 3.0), 2)
    uso_limite = round(random.uniform(0, 1), 3)

    risco = calcular_risco(score, comprometimento, atrasos, uso_limite)
    decisao = decidir(risco["total"])

    # Inadimplência simulada: a probabilidade cresce com o índice de risco,
    # mas o sorteio mantém aleatoriedade, pois risco alto não é certeza de calote.
    probabilidade_inadimplencia = min(0.75, 0.03 + risco["total"] * 0.006)
    inadimplente = "sim" if random.random() < probabilidade_inadimplencia else "não"

    return {
        "id_cliente": id_cliente,
        "idade": idade,
        "renda_mensal": renda,
        "score_credito": score,
        "divida_mensal": divida,
        "comprometimento_renda": comprometimento,
        "atrasos_12m": atrasos,
        "limite_solicitado": limite,
        "uso_limite_atual": uso_limite,
        "pontos_score": risco["pontos_score"],
        "pontos_comprometimento": risco["pontos_comprometimento"],
        "pontos_atrasos": risco["pontos_atrasos"],
        "pontos_uso_limite": risco["pontos_uso_limite"],
        "indice_risco": risco["total"],
        "decisao_sugerida": decisao,
        "inadimplente": inadimplente,
    }


def faixa_score(score):
    """Agrupa o score em faixas para leitura no painel e nas consultas."""
    if score < 550:
        return "Abaixo de 550"
    if score < 650:
        return "De 550 a 649"
    if score < 750:
        return "De 650 a 749"
    return "750 ou mais"


def gerar_painel(clientes, resumo):
    """Monta o dashboard.html a partir dos números calculados."""
    decisoes = resumo["decisoes"]
    total = resumo["total_clientes"]

    def pct(valor):
        return f"{valor / total * 100:.1f}".replace(".", ",")

    # Tabela de decisões por faixa de score, contada a partir dos dados.
    faixas = ["Abaixo de 550", "De 550 a 649", "De 650 a 749", "750 ou mais"]
    linhas = ""
    for faixa in faixas:
        grupo = [c for c in clientes if faixa_score(c["score_credito"]) == faixa]
        contagem = Counter(c["decisao_sugerida"] for c in grupo)
        inadimplentes = sum(1 for c in grupo if c["inadimplente"] == "sim")
        taxa = f"{inadimplentes / len(grupo) * 100:.1f}".replace(".", ",") if grupo else "0,0"
        linhas += (
            f"<tr><td>{faixa}</td><td>{len(grupo)}</td>"
            f"<td>{contagem.get('Aprovar', 0)}</td>"
            f"<td>{contagem.get('Revisão manual', 0)}</td>"
            f"<td>{contagem.get('Recusar', 0)}</td>"
            f"<td>{taxa}%</td></tr>\n"
        )

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Análise de Crédito | Daniel Sá</title>
<style>
body{{font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:32px}}
h1{{font-size:28px;margin:0 0 4px}}
.sub{{color:#94a3b8;margin-bottom:24px}}
.aviso{{background:#7f1d1d;color:#fecaca;border-radius:10px;padding:14px 18px;margin-bottom:24px;font-weight:bold}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px}}
.card{{background:#1e293b;border-radius:14px;padding:20px}}
.num{{font-size:34px;font-weight:bold}}
.lab{{color:#94a3b8;font-size:14px}}
.bar{{height:26px;border-radius:8px;overflow:hidden;display:flex;margin:24px 0 8px}}
.a{{background:#22c55e}}.r{{background:#f59e0b}}.x{{background:#ef4444}}
.leg{{font-size:14px;color:#cbd5e1}}
section{{background:#1e293b;border-radius:14px;padding:20px;margin-top:20px;line-height:1.6}}
table{{width:100%;border-collapse:collapse}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #334155}}
</style>
</head>
<body>
<h1>Análise de Crédito: Finanças e Tecnologia</h1>
<div class="sub">Triagem automatizada de carteira · {total} clientes sintéticos · Daniel de Oliveira Sá</div>
<div class="aviso">Aviso: todos os dados deste painel são fictícios, gerados por simulação para fins de estudo. Nenhum cliente real foi analisado.</div>
<div class="grid">
<div class="card"><div class="num">{total}</div><div class="lab">clientes analisados</div></div>
<div class="card"><div class="num">{decisoes.get('Aprovar', 0)}</div><div class="lab">aprovados ({pct(decisoes.get('Aprovar', 0))}%)</div></div>
<div class="card"><div class="num">{decisoes.get('Revisão manual', 0)}</div><div class="lab">revisão manual ({pct(decisoes.get('Revisão manual', 0))}%)</div></div>
<div class="card"><div class="num">{decisoes.get('Recusar', 0)}</div><div class="lab">recusados ({pct(decisoes.get('Recusar', 0))}%)</div></div>
<div class="card"><div class="num">{str(resumo['score_medio']).replace('.', ',')}</div><div class="lab">score médio da carteira</div></div>
<div class="card"><div class="num">{str(resumo['taxa_inadimplencia_pct']).replace('.', ',')}%</div><div class="lab">inadimplência simulada</div></div>
</div>
<div class="bar"><div class="a" style="width:{pct(decisoes.get('Aprovar', 0))}%"></div><div class="r" style="width:{pct(decisoes.get('Revisão manual', 0))}%"></div><div class="x" style="width:{pct(decisoes.get('Recusar', 0))}%"></div></div>
<div class="leg">Verde: Aprovar · Amarelo: Revisão manual · Vermelho: Recusar</div>
<section>
<h2>Decisões por faixa de score</h2>
<table>
<tr><th>Faixa de score</th><th>Clientes</th><th>Aprovar</th><th>Revisão manual</th><th>Recusar</th><th>Inadimplência simulada</th></tr>
{linhas}</table>
</section>
<section>
<h2>Como funciona</h2>
<p>Cada cliente recebe um índice de risco somando pontos de score de crédito, comprometimento de renda, atrasos nos últimos 12 meses e uso do limite atual. Abaixo de {RISCO_MAXIMO_APROVACAO} pontos, a sugestão é aprovar. De {RISCO_MAXIMO_APROVACAO} a {RISCO_MAXIMO_REVISAO - 1} pontos, a sugestão é revisão manual. A partir de {RISCO_MAXIMO_REVISAO} pontos, a sugestão é recusar. Os pontos de cada fator ficam salvos no arquivo de dados, então cada decisão pode ser explicada fator a fator.</p>
<p><b>Tecnologias:</b> Python com biblioteca padrão para gerar e analisar os dados, arquivo CSV pronto para Excel, Power BI ou SQL e painel em HTML e CSS gerado pelo próprio script.</p>
<p>Projeto desenvolvido com apoio de IA, para fins de estudo e portfólio.</p>
</section>
</body>
</html>
"""
    (PASTA_PAINEL / "dashboard.html").write_text(html, encoding="utf-8")


def main():
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
    PASTA_PAINEL.mkdir(parents=True, exist_ok=True)

    clientes = [gerar_cliente(i) for i in range(1, TOTAL_CLIENTES + 1)]

    # Salva a base completa, incluindo os pontos de cada fator.
    with open(PASTA_DADOS / "clientes_sinteticos.csv", "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(clientes[0].keys()))
        escritor.writeheader()
        escritor.writerows(clientes)

    # Calcula os indicadores da carteira a partir dos dados gerados.
    decisoes = Counter(c["decisao_sugerida"] for c in clientes)
    inadimplentes = sum(1 for c in clientes if c["inadimplente"] == "sim")
    resumo = {
        "total_clientes": len(clientes),
        "decisoes": dict(decisoes),
        "score_medio": round(statistics.mean(c["score_credito"] for c in clientes), 1),
        "renda_media": round(statistics.mean(c["renda_mensal"] for c in clientes), 2),
        "risco_medio": round(statistics.mean(c["indice_risco"] for c in clientes), 1),
        "pct_revisao_manual": round(decisoes["Revisão manual"] / len(clientes) * 100, 1),
        "inadimplentes_simulados": inadimplentes,
        "taxa_inadimplencia_pct": round(inadimplentes / len(clientes) * 100, 1),
    }
    (PASTA_DADOS / "resumo.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    gerar_painel(clientes, resumo)
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
