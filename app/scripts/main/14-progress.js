/* ---------- progress ---------- */
function bars(el,rows,max,fmt){el.innerHTML=rows.length?rows.map(([l,v])=>`<div class="b"><span class="muted">${esc(l)}</span><span class="bar"><i style="width:${Math.max(3,Math.round(v/max*100))}%"></i></span><b>${fmt(v)}</b></div>`).join(''):'<p class="muted small">Nothing yet.</p>'}
function renderProgress(){$('#pSes').textContent=S.sessions.length;$('#pStr').textContent=streak();
 bars($('#fluBars'),S.sessions.filter(s=>s.fluency).slice(-10).map(s=>[s.date.slice(5)+' Lumbli',s.fluency]),10,v=>v+'/10');
 const rs=S.reads.slice(-10);bars($('#wpmBars'),rs.map(r=>[r.date.slice(5)+' #'+(typeof r.n==='number'?r.n:'★'),r.wpm]),Math.max(250,...rs.map(r=>r.wpm)),v=>v);
 const lv=S.sessions.filter(s=>s.level).map(s=>({date:s.date,level:s.level,src:'Lumbli speaking test'})).concat(S.tests.map(t=>({date:t.date,level:t.level,src:'Level test '+t.score+'%'}))).sort((a,b)=>a.date<b.date?1:-1);
 $('#lvlTable').innerHTML=lv.length?`<table><tr><th>Date</th><th>Level</th><th>From</th></tr>${lv.map(r=>`<tr><td>${esc(r.date)}</td><td><b>${esc(r.level)}</b></td><td class="muted">${esc(r.src)}</td></tr>`).join('')}</table>`:'<p class="muted small">No tests yet.</p>';
 $('#pInterview').onclick=()=>openSheet('sam','Speaking Test','Placement interview');const w=isoWeek();
 $('#missionList').innerHTML=MISSIONS.map((m,i)=>{const now=w%MISSIONS.length===i,dn=Object.values(S.missions).some(x=>x&&x.t===m[0]);return `<div class="mli${now?'':' rest'}"><span>${dn?'✅':now?'🎯':'⬜'}</span><div><b>${esc(m[0])}</b>${now?' <span class="pill">this week</span>':''}<div class="small muted">${esc(m[1])}</div></div></div>`}).join('')+'<button class="linkbtn wide" id="mlMore">See all missions</button>';$('#mlMore').onclick=()=>{$('#missionList').classList.add('all');$('#mlMore').remove()}}

