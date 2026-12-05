function add(t,c){const d=document.createElement("div");d.className="m "+c;d.textContent=t;$("#ch").appendChild(d);$("#ch").scrollTop=1e9;return d}
async function ask(t){t=t||$("#in").value.trim();if(!t)return;$("#in").value="";add(t,"u");const w=add("Thinking…","b");
 try{const r=await api("/api/chat",{method:"POST",body:{message:t}});w.textContent=r.reply}catch(e){w.textContent="Sorry, something went wrong."}}
$("#go").onclick=()=>ask();$("#in").onkeydown=e=>{if(e.key=="Enter")ask()};
