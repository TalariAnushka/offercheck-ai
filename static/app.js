const $=s=>document.querySelector(s);
const SAMPLES={
scam:`CONGRATULATIONS!!! You are SELECTED for Amazon work from home data entry job. No interview, direct joining. Earn Rs 5000 per day, part time easy money. Pay Rs 999 registration fee on UPI immediately, limited seats, offer expires today only! Send Aadhaar card and bank account details on WhatsApp. Contact: amazon.hr.jobs@gmail.com Apply here: https://bit.ly/amazon-job-apply`,
legit:`Hello Anushka, I am Priya from the Talent team at Exotel. Your profile matches our AI Support Engineer role in Bengaluru. We would like to invite you for a first interview round with the hiring manager this week. Please reply to this email (priya@exotel.com) with your availability, or see the role on our careers page: https://exotel.com/careers . There is no fee at any stage of our process.`};
document.querySelectorAll("[data-sample]").forEach(b=>b.onclick=()=>{$("#text").value=SAMPLES[b.dataset.sample];});
const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
async function history(){const r=await fetch("/api/history");const h=await r.json();
 $("#history").innerHTML=h.length?h.map(x=>`<div class="hist"><span class="dot" style="background:${x.colour}"></span><b>${esc(x.verdict)}</b> · risk ${x.score}/100 · ${esc(x.created_at)}<br><span class="proof">${esc(x.snippet)}…</span></div>`).join(""):"No checks yet.";}
$("#go").onclick=async()=>{
 $("#err").textContent="";const text=$("#text").value.trim();
 if(!text){$("#err").textContent="Paste the message first.";return;}
 const r=await fetch("/api/check",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
 const d=await r.json(); if(!r.ok){$("#err").textContent=d.error||"Something went wrong.";return;}
 const col=d.colour==="red"?"#dc2626":d.colour==="yellow"?"#f59e0b":"#16a34a";
 $("#result").classList.remove("hidden");
 $("#result").innerHTML=`<div class="verdict ${d.colour}">${esc(d.verdict)}</div>
 <div class="meter"><i style="width:${d.score}%;background:${col}"></i></div><p><b>Risk score: ${d.score}/100</b></p>
 ${d.flags.length?"<h3>Red flags found (with proof)</h3>"+d.flags.map(f=>`<div class="flag ${f.severity==="red"?"redf":""}"><b>${esc(f.title)} (+${f.points})</b><span class="proof">${esc(f.proof)}</span><br>👉 ${esc(f.advice)}</div>`).join(""):"<p>No red flags found in this message.</p>"}
 ${d.positives.length?"<h3>Good signs</h3><ul>"+d.positives.map(p=>`<li>${esc(p)}</li>`).join("")+"</ul>":""}
 <h3>Safe next steps</h3><ol>${d.safe_next_steps.map(s=>`<li>${esc(s)}</li>`).join("")}</ol>
 <p class="note">${esc(d.note)}</p>`;
 $("#result").scrollIntoView({behavior:"smooth"}); history();};
history();
