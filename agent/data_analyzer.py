import numpy as np
COND={"Good":15,"Fair":40,"Poor":70,"Critical":90}
def norm(v,lo,hi): return float(np.clip((v-lo)/(hi-lo)*100,0,100))
def analyze(df):  # DATA ANALYSIS
    d=df.copy()
    d["str"]=(d.students/d.teachers.replace(0,1)).round(1)
    d["cond_score"]=d.condition.map(COND).fillna(40)
    d["teachers_needed"]=np.maximum(0,np.ceil(d.students/30)-d.teachers).astype(int)
    d["rooms_damaged"]=np.ceil(d.classrooms*d.damaged_pct/100).astype(int)
    return d
