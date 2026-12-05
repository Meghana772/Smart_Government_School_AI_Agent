import io, csv, os
from flask import Flask, render_template, jsonify, request, send_file
import pandas as pd
from config import SECRET_KEY, BASE
from database.db import q, x
from database.init_db import init
from agent import decision_agent, data_collector as dc, data_analyzer as da
from agent.budget_optimizer import optimize
from agent.chat import answer
app=Flask(__name__); app.secret_key=SECRET_KEY
FIELDS=["code","name","district","students","teachers","classrooms","damaged_pct","water","toilets","electricity","internet","library","computer_lab","playground","condition","budget","attendance","performance"]
BOOL=["water","toilets","electricity","internet","library","computer_lab","playground"]
def validate(d):
    e=[]
    for f in ["code","name","district"]:
        if not str(d.get(f,"")).strip(): e.append(f"{f} is required")
    try:
        for f in ["students","teachers","classrooms"]:
            if int(d[f])<0: e.append(f"{f} must be >= 0")
        if int(d["teachers"])<1: e.append("teachers must be >= 1")
        for f in ["damaged_pct","attendance","performance"]:
            if not 0<=float(d[f])<=100: e.append(f"{f} must be 0-100")
        if float(d["budget"])<0: e.append("budget must be >= 0")
    except (KeyError,ValueError,TypeError): e.append("Numeric fields invalid or missing")
    if d.get("condition") not in da.COND: e.append("condition must be Good/Fair/Poor/Critical")
    return e
def clean(d): return [ (int(bool(int(d.get(f,0) or 0))) if f in BOOL else d.get(f)) for f in FIELDS]
@app.route("/")
def dash(): return render_template("dashboard.html",p="dashboard")
@app.route("/schools")
def schools(): return render_template("schools.html",p="schools")
@app.route("/schools/<int:i>")
def school(i): return render_template("school_details.html",p="schools",i=i)
@app.route("/ai")
def ai(): return render_template("ai_decision_center.html",p="ai")
@app.route("/infrastructure")
def infra(): return render_template("analysis.html",p="infrastructure",kind="infrastructure",title="Infrastructure Development Analysis")
@app.route("/performance")
def perf(): return render_template("analysis.html",p="performance",kind="performance",title="Student Performance Analysis")
@app.route("/teachers")
def teach(): return render_template("analysis.html",p="teachers",kind="teachers",title="Teacher & Staff Analysis")
@app.route("/budget")
def budget(): return render_template("budget_planner.html",p="budget")
@app.route("/chat")
def chat(): return render_template("chatbot.html",p="chat")
@app.route("/reports")
def reports(): return render_template("reports.html",p="reports")
@app.route("/settings")
def settings(): return render_template("settings.html",p="settings")
@app.route("/api/dashboard")
def api_dash():
    S=q("SELECT * FROM schools")
    if not q("SELECT 1 FROM recommendations"): decision_agent.run()
    R=q("SELECT r.*,s.name school FROM recommendations r JOIN schools s ON s.id=r.school_id ORDER BY priority_score DESC")
    n=len(S) or 1
    return jsonify(kpi=dict(schools=len(S),students=sum(s["students"] for s in S),teachers=sum(s["teachers"] for s in S),
      need_infra=sum(1 for s in S if s["damaged_pct"]>=25 or not(s["water"] and s["toilets"] and s["electricity"])),
      attendance=round(sum(s["attendance"] for s in S)/n,1),performance=round(sum(s["performance"] for s in S)/n,1),
      budget=sum(s["budget"] for s in S),critical=sum(1 for r in R if r["level"]=="Critical")),
      perf=[dict(n=s["code"],v=s["performance"]) for s in S],
      infra=q("SELECT condition label,COUNT(*) n FROM schools GROUP BY condition"),
      att=q("SELECT month,ROUND(AVG(pct),1) v FROM attendance_monthly GROUP BY month ORDER BY MIN(id)"),
      budgetd=q("SELECT district label,SUM(budget) v FROM schools GROUP BY district"),
      district=q("SELECT district label,ROUND(AVG(performance),1) perf,ROUND(AVG(attendance),1) att FROM schools GROUP BY district"),
      recent=R[:6],alerts=[r for r in R if r["level"]=="Critical"][:6])
@app.route("/api/schools",methods=["GET","POST"])
def api_schools():
    if request.method=="GET": return jsonify(q("SELECT * FROM schools ORDER BY id"))
    d=request.json or {}; e=validate(d)
    if e: return jsonify(errors=e),400
    try: i=x(f"INSERT INTO schools({','.join(FIELDS)},is_sample) VALUES({','.join('?'*18)},0)",clean(d))
    except Exception as ex: return jsonify(errors=["Save failed (duplicate School ID?): "+str(ex)]),400
    return jsonify(id=i),201
@app.route("/api/schools/<int:i>",methods=["GET","PUT","DELETE"])
def api_school(i):
    if request.method=="GET": 
        s=q("SELECT * FROM schools WHERE id=?",(i,),one=True)
        if not s: return jsonify(errors=["Not found"]),404
        s["recs"]=q("SELECT * FROM recommendations WHERE school_id=? ORDER BY priority_score DESC",(i,)); s["plan"]=q("SELECT * FROM action_plans WHERE school_id=?",(i,)); s["subjects"]=q("SELECT * FROM subject_performance WHERE school_id=?",(i,))
        return jsonify(s)
    if request.method=="DELETE": x("DELETE FROM schools WHERE id=?",(i,)); return jsonify(ok=True)
    d=request.json or {}; e=validate(d)
    if e: return jsonify(errors=e),400
    try: x("UPDATE schools SET "+",".join(f+"=?" for f in FIELDS)+" WHERE id=?",clean(d)+[i])
    except Exception as ex: return jsonify(errors=[str(ex)]),400
    return jsonify(ok=True)
@app.route("/api/schools/import",methods=["POST"])
def imp():
    f=request.files.get("file")
    if not f: return jsonify(errors=["No file"]),400
    try: df=pd.read_csv(f)
    except Exception as ex: return jsonify(errors=["Invalid CSV: "+str(ex)]),400
    ok=0;bad=[]
    for k,r in df.iterrows():
        d=r.to_dict(); e=validate(d)
        if e: bad.append(f"row {k+2}: {e[0]}"); continue
        try: x(f"INSERT INTO schools({','.join(FIELDS)},is_sample) VALUES({','.join('?'*18)},0)",clean(d)); ok+=1
        except Exception: bad.append(f"row {k+2}: duplicate/invalid")
    return jsonify(imported=ok,errors=bad)
@app.route("/api/schools/export")
def exp():
    df=pd.DataFrame(q("SELECT "+",".join(FIELDS)+" FROM schools")); b=io.BytesIO(df.to_csv(index=False).encode())
    return send_file(b,mimetype="text/csv",as_attachment=True,download_name="schools.csv")
@app.route("/api/run",methods=["POST"])
def run(): r=decision_agent.run(); return jsonify(r)
@app.route("/api/recommendations")
def recs():
    if not q("SELECT 1 FROM recommendations"): decision_agent.run()
    return jsonify(q("SELECT r.*,s.name school FROM recommendations r JOIN schools s ON s.id=r.school_id ORDER BY priority_score DESC"))
@app.route("/api/history")
def hist(): return jsonify(q("SELECT * FROM decision_history ORDER BY id DESC LIMIT 10"))
@app.route("/api/analysis/<kind>")
def analysis(kind):
    d=da.analyze(dc.collect())
    if kind=="infrastructure":
        rows=[dict(School=r["name"],District=r.district,Water="Yes" if r.water else "NO",Toilets="Yes" if r.toilets else "NO",Electricity="Yes" if r.electricity else "NO",Internet="Yes" if r.internet else "No",Library="Yes" if r.library else "No",ComputerLab="Yes" if r.computer_lab else "No",Playground="Yes" if r.playground else "No",DamagedRooms=f"{r.rooms_damaged}/{r.classrooms}",Condition=r.condition) for _,r in d.iterrows()]
    elif kind=="performance":
        rows=[]
        for _,r in d.iterrows():
            sp=q("SELECT subject,avg_marks FROM subject_performance WHERE school_id=?",(int(r.id),)); w=min(sp,key=lambda s:s["avg_marks"])
            sup=int(round(r.students*max(0,(60-r.performance))/60*1.5)) if r.performance<60 else 0
            adv=("Remedial classes; " if r.performance<60 else "")+("Attendance monitoring; " if r.attendance<80 else "")+f"Support in {w['subject']}"
            rows.append(dict(School=r["name"],Attendance=r.attendance,AvgMarks=r.performance,WeakestSubject=f"{w['subject']} ({w['avg_marks']:.0f})",StudentsNeedingSupport=sup,Recommendation=adv))
    else:
        rows=[dict(School=r["name"],Students=r.students,Teachers=r.teachers,Ratio=r["str"],Shortage=int(r.teachers_needed),Status="Shortage" if r["str"]>30 else "Adequate",Recommendation=(f"Add {r.teachers_needed} teachers" if r.teachers_needed else "No action")) for _,r in d.iterrows()]
    return jsonify(rows)
@app.route("/api/budget",methods=["POST"])
def bud():
    d=request.json or {}
    try: total=float(d.get("total"))
    except (TypeError,ValueError): return jsonify(errors=["Enter a valid budget"]),400
    if total<0: return jsonify(errors=["Budget cannot be negative"]),400
    if not q("SELECT 1 FROM recommendations"): decision_agent.run()
    R=q("SELECT r.*,s.name school FROM recommendations r JOIN schools s ON s.id=r.school_id")
    return jsonify(optimize(R,total))
@app.route("/api/budget/approve",methods=["POST"])
def approve():
    d=request.json or {}; total=float(d.get("total",0)); items=d.get("items",[])
    s=sum(float(i["amount"]) for i in items)
    if s>total+0.01: return jsonify(errors=[f"Allocation Rs {s:,.0f} exceeds budget Rs {total:,.0f}"]),400
    for i in items: x("UPDATE recommendations SET status='Approved',approved_amount=? WHERE id=?",(float(i["amount"]),int(i["id"])))
    return jsonify(approved=len(items),spent=s)
@app.route("/api/chat",methods=["POST"])
def api_chat():
    m=(request.json or {}).get("message","").strip()
    return jsonify(reply=answer(m) if m else "Please type a question.")
@app.route("/api/settings")
def api_settings():
    return jsonify(db_ok=True,schools=q("SELECT COUNT(*) n FROM schools",one=True)["n"],recs=q("SELECT COUNT(*) n FROM recommendations",one=True)["n"],history=q("SELECT COUNT(*) n FROM decision_history",one=True)["n"],version="1.0")
@app.route("/api/reset",methods=["POST"])
def reset(): init(reset=True); decision_agent.run(); return jsonify(ok=True)
def recs_df():
    return pd.DataFrame(q("SELECT s.name School,s.district District,r.problem Problem,r.level Priority,r.priority_score Score,r.solution Solution,r.cost EstCostINR,r.improvement ExpectedImprovement,r.reason Reason,r.status Status FROM recommendations r JOIN schools s ON s.id=r.school_id ORDER BY r.priority_score DESC"))
@app.route("/api/report/<kind>.<fmt>")
def report(kind,fmt):
    if not q("SELECT 1 FROM recommendations"): decision_agent.run()
    if kind=="recommendations": df=recs_df()
    elif kind in("infrastructure","performance","teachers"): df=pd.DataFrame(analysis(kind).json)
    elif kind=="schools": df=pd.DataFrame(q("SELECT "+",".join(FIELDS)+" FROM schools"))
    else: return jsonify(errors=["Unknown report"]),404
    if fmt=="csv": return send_file(io.BytesIO(df.to_csv(index=False).encode()),mimetype="text/csv",as_attachment=True,download_name=f"{kind}.csv")
    from reportlab.lib.pagesizes import landscape,A4
    from reportlab.platypus import SimpleDocTemplate,Table,TableStyle,Paragraph,Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    b=io.BytesIO(); st=getSampleStyleSheet(); doc=SimpleDocTemplate(b,pagesize=landscape(A4),leftMargin=20,rightMargin=20)
    cell=st["BodyText"].clone("c"); cell.fontSize=6.5; cell.leading=8
    cols=[c for c in df.columns if c!="Reason"]
    data=[cols]+[[Paragraph(str(v),cell) for v in r] for r in df[cols].values.tolist()]
    t=Table(data,repeatRows=1); t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#0B2447")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTSIZE",(0,0),(-1,0),7),("GRID",(0,0),(-1,-1),.3,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")]))
    doc.build([Paragraph(f"SMART SCHOOL AI - {kind.title()} Report",st["Title"]),Paragraph("Sample/illustrative data. Recommendations require administrator approval.",st["Italic"]),Spacer(1,8),t])
    b.seek(0); return send_file(b,mimetype="application/pdf",as_attachment=True,download_name=f"{kind}.pdf")
init()
if __name__=="__main__": app.run(debug=False,port=5000)
