const $=s=>document.querySelector(s);
const inr=n=>"Rs "+Number(n).toLocaleString("en-IN",{maximumFractionDigits:0});
function toast(m,t="ok"){const d=document.createElement("div");d.className="toast "+t;d.textContent=m;document.body.appendChild(d);setTimeout(()=>d.remove(),3200)}
async function api(u,o={}){try{if(o.body&&!(o.body instanceof FormData)){o.headers={"Content-Type":"application/json"};o.body=JSON.stringify(o.body)}
 const r=await fetch(u,o);const j=await r.json();if(!r.ok){toast((j.errors||["Error"]).join("; "),"err");throw j}return j}catch(e){if(!e.errors)toast("Network/server error","err");throw e}}
const lv=l=>`<span class="lv ${l}">${l}</span>`;
function table(el,cols,rows,fmt={}){const e=typeof el=="string"?$(el):el;let sort=null,asc=1,term="";
 function draw(){let r=rows.filter(x=>JSON.stringify(Object.values(x)).toLowerCase().includes(term));
  if(sort)r.sort((a,b)=>(a[sort]>b[sort]?1:-1)*asc);
  e.innerHTML=`<div class="bar"><input placeholder="Search..." value="${term}" id="ts${e.id}"></div><div class="tw"><table><tr>${cols.map(c=>`<th data-c="${c}">${c} ⇅</th>`).join("")}</tr>${r.map(x=>`<tr>${cols.map(c=>`<td>${fmt[c]?fmt[c](x[c],x):x[c]}</td>`).join("")}</tr>`).join("")||`<tr><td colspan=${cols.length} class="empty">No records found</td></tr>`}</table></div>`;
  const i=e.querySelector("input");i.oninput=()=>{term=i.value.toLowerCase();draw();e.querySelector("input").focus()};
  e.querySelectorAll("th").forEach(h=>h.onclick=()=>{asc=sort==h.dataset.c?-asc:1;sort=h.dataset.c;draw()})}
 draw()}
function chart(id,type,labels,data,label){const c=document.getElementById(id);if(!c||typeof Chart=="undefined"){if(c)c.outerHTML='<div class="empty">Chart library offline</div>';return}
 return new Chart(c,{type,data:{labels,datasets:[{label,data,backgroundColor:["#14B8A6","#19376D","#F59E0B","#EF4444","#8B5CF6","#0B2447","#10B981"],borderColor:"#14B8A6",tension:.35}]},options:{plugins:{legend:{display:type=="doughnut"}},maintainAspectRatio:false}})}
function recRows(el,R){table(el,["school","problem","level","priority_score","solution","cost","improvement","reason"],R,{level:lv,cost:inr,reason:v=>`<small class="x">${v}</small>`})}
