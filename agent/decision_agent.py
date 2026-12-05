from datetime import datetime
from database.db import q,x
from agent import data_collector as dc, data_analyzer as da, problem_detector as pd_, recommendation_engine as re_
def run():
    df=da.analyze(dc.collect()); allrecs=[]
    for _,r in df.iterrows(): allrecs+=re_.recommend(r,pd_.detect(r))
    allrecs.sort(key=lambda z:(-z["priority_score"],z["school_id"],z["problem"]))
    ts=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    crit=sum(1 for z in allrecs if z["level"]=="Critical")
    rid=x("INSERT INTO decision_history(ts,schools,problems,critical,note) VALUES(?,?,?,?,?)",(ts,len(df),len(allrecs),crit,"Agent run: perceive>analyse>detect>decide>recommend; awaiting admin approval"))
    x("DELETE FROM recommendations"); x("DELETE FROM action_plans")
    for z in allrecs:
        z["id"]=x("INSERT INTO recommendations(school_id,problem,category,severity,priority_score,level,solution,cost,improvement,reason,run_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
          (z["school_id"],z["problem"],z["category"],z["severity"],z["priority_score"],z["level"],z["solution"],z["cost"],z["improvement"],z["reason"],rid))
    for sid in df.id:
        for s,t in re_.action_plan([z for z in allrecs if z["school_id"]==sid]): x("INSERT INTO action_plans(school_id,step,timeline,created) VALUES(?,?,?,?)",(int(sid),s,t,ts))
    return dict(run_id=rid,total=len(allrecs),critical=crit,recommendations=allrecs)
