def optimize(recs,total):  # ranks by priority, never exceeds total
    rem=float(total);funded=[];unfunded=[]
    for r in sorted(recs,key=lambda z:(-z["priority_score"],z["cost"],z["id"] if "id" in z else 0)):
        if r["cost"]<=rem: rem-=r["cost"];funded.append(dict(r,why="Funded: rank by priority; fits remaining budget."))
        else: unfunded.append(dict(r,why="Not funded: cost exceeds remaining budget Rs %s."%format(rem,",.0f")))
    return dict(total=float(total),allocated=float(total)-rem,remaining=rem,funded=funded,unfunded=unfunded)
