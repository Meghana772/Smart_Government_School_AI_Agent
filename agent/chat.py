import re
from database.db import q
from agent import decision_agent
def _recs():
    r=q("SELECT r.*,s.name school FROM recommendations r JOIN schools s ON s.id=r.school_id ORDER BY priority_score DESC")
    if not r: decision_agent.run(); return _recs()
    return r
def answer(msg):
    m=msg.lower(); S=q("SELECT * FROM schools"); R=_recs()
    named=[s for s in S if s["name"].lower() in m or s["code"].lower() in m]
    if not named:
        for s in S:
            tail=s["name"].replace("Government","").replace("School","").replace("Higher Primary","").replace("High","").replace("Primary","").strip().lower()
            if tail and re.search(r"\b"+re.escape(tail)+r"\b",m): named.append(s)
    if "plan" in m and named:
        s=named[0]; p=q("SELECT step,timeline FROM action_plans WHERE school_id=?",(s["id"],))
        return f"Development plan for {s['name']}:\n"+"\n".join(f"{i+1}. {a['step']} - {a['timeline']}" for i,a in enumerate(p)) if p else "No problems detected."
    if "attendance" in m:
        s=min(S,key=lambda z:z["attendance"]); return f"Lowest attendance: {s['name']} ({s['district']}) at {s['attendance']:.0f}%. Network average is {sum(z['attendance'] for z in S)/len(S):.1f}%."
    if "teacher" in m:
        L=sorted([(z["students"]/z["teachers"],z) for z in S],key=lambda t:-t[0])[:5]
        return "Schools with highest student-teacher ratio:\n"+"\n".join(f"- {z['name']}: {r:.0f}:1" for r,z in L)
    if "budget" in m or "allocate" in m:
        from agent.budget_optimizer import optimize
        o=optimize(R,sum(z["budget"] for z in S)*0.5); t=o["funded"][:5]
        return f"With Rs {o['total']:,.0f} (50% of combined school budgets, illustrative) I fund {len(o['funded'])} projects. Top: "+"; ".join(f"{z['school']} - {z['problem']} (Rs {z['cost']:,.0f})" for z in t)
    if "infrastructure" in m or "problem" in m:
        from collections import Counter
        c=Counter(z["problem"].split(" (")[0] for z in R if z["category"]=="Infrastructure").most_common(5)
        return "Major infrastructure problems: "+", ".join(f"{k} ({v} schools)" for k,v in c)
    if named: 
        s=named[0]; rs=[z for z in R if z["school_id"]==s["id"]][:4]
        return f"{s['name']}: "+("; ".join(f"{z['problem']} [{z['level']} {z['priority_score']}]" for z in rs) or "no problems detected")
    if "immediate" in m or "need" in m or "priorit" in m or "improve" in m:
        top={}
        for z in R: top.setdefault(z["school"],z)
        return "Top priorities:\n"+"\n".join(f"- {k}: {z['problem']} ({z['level']}, {z['priority_score']})" for k,z in list(top.items())[:5])
    return "I can answer questions about priorities, attendance, teachers, budget, infrastructure, or 'generate a plan for <school>'."
