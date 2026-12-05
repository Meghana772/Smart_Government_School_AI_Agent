(async()=>{const d=await api("/api/dashboard"),k=d.kpi;
const K=[["🏫","Schools",k.schools],["🎓","Students",k.students.toLocaleString()],["👩‍🏫","Teachers",k.teachers],["🏗","Need infrastructure work",k.need_infra],["📅","Avg attendance",k.attendance+"%"],["📈","Avg performance",k.performance+"%"],["💰","Development budget",inr(k.budget)],["🚨","Critical issues",k.critical]];
$("#kpis").innerHTML=K.map(x=>`<div class="card kpi"><i>${x[0]}</i><div><b>${x[2]}</b><span>${x[1]}</span></div></div>`).join("");
chart("c1","bar",d.perf.map(x=>x.n),d.perf.map(x=>x.v),"Marks %");chart("c2","doughnut",d.infra.map(x=>x.label),d.infra.map(x=>x.n),"Schools");
chart("c3","line",d.att.map(x=>x.month),d.att.map(x=>x.v),"Attendance %");chart("c4","bar",d.budgetd.map(x=>x.label),d.budgetd.map(x=>x.v),"Budget");
table("#dist",["label","perf","att"],d.district,{});
$("#al").innerHTML=d.alerts.map(a=>`<p>${lv("Critical")} <b>${a.school}</b> — ${a.problem}</p>`).join("")||'<div class="empty">No critical alerts 🎉</div>';
$("#rc").innerHTML=d.recent.map(a=>`<p>${lv(a.level)} ${a.school}: ${a.solution}</p>`).join("");})();
