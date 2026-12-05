from agent.priority_engine import score, level
def recommend(r,problems):  # DECISION MAKING
    out=[]
    for p in problems:
        sc,expl=score(p["sev"],p["aff"],p["urg"],r.cond_score)
        out.append(dict(school_id=int(r.id),school=r["name"],problem=p["problem"],category=p["category"],severity=round(p["sev"],1),priority_score=sc,level=level(sc),
            solution=p["sol"],cost=float(p["cost"]),improvement=p["imp"],reason=f"{p['why']} Score: {expl}"))
    return out
def action_plan(recs):
    steps=[];tl={"Critical":"0-30 days","High":"1-3 months","Medium":"3-6 months","Low":"6-12 months"}
    for x in sorted(recs,key=lambda z:-z["priority_score"]): steps.append((f"{x['solution']} ({x['level']}, est. Rs {x['cost']:,.0f})",tl[x["level"]]))
    return steps
