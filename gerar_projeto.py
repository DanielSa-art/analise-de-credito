import csv, random, statistics, json, pathlib
random.seed(42)
base=pathlib.Path(__file__).parent
rows=[]
for i in range(1,501):
    renda=round(random.lognormvariate(8.2,0.55),2)
    idade=random.randint(21,65)
    score=max(300,min(1000,int(random.gauss(680,130))))
    divida=round(renda*random.uniform(0,0.65),2)
    atraso=random.choices([0,1,2,3],weights=[78,12,6,4])[0]
    limite=round(renda*random.uniform(0.5,3.0),2)
    uso=round(random.uniform(0,1),3)
    # regra transparente de risco (projeto demonstrativo, dados sintéticos)
    risco=0
    risco+= 35 if score<550 else 20 if score<650 else 8 if score<750 else 0
    risco+= 25 if divida/max(renda,1)>0.45 else 12 if divida/max(renda,1)>0.3 else 0
    risco+= atraso*10
    risco+= 15 if uso>0.8 else 7 if uso>0.6 else 0
    decisao="Aprovar" if risco<25 else "Revisão manual" if risco<50 else "Recusar"
    rows.append(dict(id_cliente=i,idade=idade,renda_mensal=renda,score_credito=score,divida_mensal=divida,atrasos_12m=atraso,limite_solicitado=limite,uso_limite_atual=uso,indice_risco=risco,decisao_sugerida=decisao))
with open(base/"clientes_sinteticos.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
from collections import Counter
dec=Counter(r["decisao_sugerida"] for r in rows)
resumo={
 "total_clientes":len(rows),
 "decisoes":dict(dec),
 "score_medio":round(statistics.mean(r["score_credito"] for r in rows),1),
 "renda_media":round(statistics.mean(r["renda_mensal"] for r in rows),2),
 "risco_medio":round(statistics.mean(r["indice_risco"] for r in rows),1),
 "pct_revisao_manual":round(dec["Revisão manual"]/len(rows)*100,1),
}
(base/"resumo.json").write_text(json.dumps(resumo,ensure_ascii=False,indent=2),encoding="utf-8")
print(resumo)
