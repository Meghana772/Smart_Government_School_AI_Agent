import os,sys,tempfile
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config; config.DB_PATH=os.path.join(tempfile.mkdtemp(),"t.db")
import database.db as dbm; dbm.DB_PATH=config.DB_PATH
import database.init_db as idb; idb.DB_PATH=config.DB_PATH
from database.db import q
from database.init_db import init
init()
from agent import decision_agent
from agent.budget_optimizer import optimize
def lv(sid): return {z["problem"].split(" (")[0]:z["level"] for z in decision_agent.run()["recommendations"] if z["school_id"]==sid}
def test_seed(): assert q("SELECT COUNT(*) n FROM schools",one=True)["n"]>=15
def test_scenario():
    L=lv(1); assert L["Drinking water unavailable"]=="Critical"; assert L["40% classrooms damaged"]=="High"
    assert L["Low attendance"]=="High" and L["Teacher shortage"]=="High" and L["Low academic performance"] in("Medium","High")
def test_deterministic():
    a=[(z["problem"],z["priority_score"]) for z in decision_agent.run()["recommendations"]]
    b=[(z["problem"],z["priority_score"]) for z in decision_agent.run()["recommendations"]]; assert a==b
def test_budget_never_exceeds():
    R=decision_agent.run()["recommendations"]
    for t in (0,100000,1e6,5e6,1e9):
        o=optimize(R,t); assert o["allocated"]<=t+1e-6 and abs(o["allocated"]+o["remaining"]-t)<1e-6
def test_app():
    import app; c=app.app.test_client()
    for u in ["/","/ai","/schools","/schools/1","/infrastructure","/performance","/teachers","/budget","/chat","/reports","/settings","/api/dashboard","/api/recommendations","/api/analysis/teachers","/api/report/recommendations.pdf","/api/report/recommendations.csv","/api/schools/export"]: assert c.get(u).status_code==200,u
    r=c.post("/api/schools",json=dict(code="T-1",name="Test",district="D",students=10,teachers=1,classrooms=1,damaged_pct=0,condition="Good",budget=0,attendance=90,performance=70,water=1)); assert r.status_code==201
    i=r.json["id"]; assert c.post("/api/schools",json={"code":""}).status_code==400
    assert c.put(f"/api/schools/{i}",json=dict(code="T-1",name="Test2",district="D",students=10,teachers=1,classrooms=1,damaged_pct=0,condition="Good",budget=0,attendance=90,performance=70)).status_code==200
    assert c.delete(f"/api/schools/{i}").status_code==200
    assert "attendance" in c.post("/api/chat",json={"message":"lowest attendance?"}).json["reply"].lower()
    assert c.post("/api/budget/approve",json={"total":10,"items":[{"id":1,"amount":99}]}).status_code==400
