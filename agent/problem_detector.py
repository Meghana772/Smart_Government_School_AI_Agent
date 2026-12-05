from agent.data_analyzer import norm
FAC=[("water","Drinking water unavailable",95,100,"Provide a safe drinking water facility",350000,"Lack of drinking water directly affects student health and school functionality."),
("toilets","Toilets unavailable",90,90,"Construct separate, hygienic toilet blocks",600000,"Missing sanitation harms health and drives dropouts, especially among girls."),
("electricity","No electricity",70,60,"Install electrical wiring, fans and lighting",250000,"Without power, lighting, fans and digital learning are not possible."),
("computer_lab","No computer laboratory",45,30,"Set up a basic computer lab",800000,"Digital skills are needed for modern curricula."),
("internet","No internet connectivity",40,30,"Provide broadband connection",120000,"Internet enables digital learning resources and administrative reporting."),
("library","No library",40,30,"Establish a school library",300000,"Reading resources support learning outcomes."),
("playground","No playground",35,25,"Develop a playground and sports kit",400000,"Physical activity supports health and attendance.")]
def detect(r):  # PROBLEM IDENTIFICATION -> list of dicts (sev,urg,affected,cost,...)
    P=[]; n=r.students
    for k,name,sev,urg,sol,cost,why in FAC:
        if not r[k]: P.append(dict(category="Infrastructure",problem=name,sev=sev,urg=urg,aff=n,sol=sol,cost=cost,why=why,imp="Facility available to all %d students"%n))
    if r.damaged_pct>=15:
        s=min(100,r.damaged_pct*2)
        P.append(dict(category="Infrastructure",problem=f"{r.damaged_pct:.0f}% classrooms damaged ({r.rooms_damaged} rooms)",sev=s,urg=s,aff=n*r.damaged_pct/100,sol=f"Repair/renovate {r.rooms_damaged} classrooms",cost=r.rooms_damaged*80000,why="Damaged rooms are unsafe and reduce learning time.",imp="Safe classrooms; fewer disruptions"))
    if r.attendance<85:
        g=85-r.attendance
        P.append(dict(category="Attendance",problem=f"Low attendance ({r.attendance:.0f}%)",sev=min(100,g*4),urg=60,aff=n*(100-r.attendance)/100,sol="Introduce attendance monitoring, parent outreach and incentives",cost=40000,why="Absenteeism lowers learning outcomes and signals barriers (access, health, engagement).",imp="Target +8-10 pts attendance"))
    if r["str"]>30:
        P.append(dict(category="Teachers",problem=f"Teacher shortage (ratio {r['str']}:1, need {r.teachers_needed} more)",sev=min(100,(r["str"]-30)*2),urg=70,aff=n,sol=f"Recruit/deploy {r.teachers_needed} additional teachers",cost=r.teachers_needed*480000,why="Student-teacher ratio above 30:1 limits individual attention.",imp="Ratio near 30:1"))
    if r.performance<65:
        P.append(dict(category="Academics",problem=f"Low academic performance ({r.performance:.0f}%)",sev=min(100,(70-r.performance)*3),urg=50,aff=n*(100-r.performance)/100,sol="Remedial classes and subject-specific support sessions",cost=90000,why="Average marks below 65% indicate many students need learning support.",imp="Target +10 pts average marks"))
    return P
