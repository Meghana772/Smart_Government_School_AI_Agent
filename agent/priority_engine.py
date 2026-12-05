from agent.data_analyzer import norm
W={"severity":.35,"affected":.25,"urgency":.20,"condition":.20}
def level(s): return "Critical" if s>=75 else "High" if s>=55 else "Medium" if s>=40 else "Low"
def score(sev,affected_students,urg,cond):
    a=norm(affected_students,0,500)  # normalised to 0-100
    t=W["severity"]*sev+W["affected"]*a+W["urgency"]*urg+W["condition"]*cond
    return round(t,1),f"{W['severity']}x severity({sev:.0f}) + {W['affected']}x affected({a:.0f}) + {W['urgency']}x urgency({urg:.0f}) + {W['condition']}x school condition({cond:.0f}) = {t:.1f}"
