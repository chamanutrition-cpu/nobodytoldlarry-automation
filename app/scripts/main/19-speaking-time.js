/* ---------- speaking time ---------- */
function wcount(t){return String(t||'').trim().split(/\s+/).filter(Boolean).length}
function addSpeak(sec){if(!(sec>0))return;const k=dkey();S.speak=S.speak||{};S.speak[k]=Math.round((S.speak[k]||0)+sec);save()}
function speakToday(){return (S.speak&&S.speak[dkey()])||0}
function speakTotal(){return Object.values(S.speak||{}).reduce((a,b)=>a+b,0)}
function fmtMin(sec){const m=sec/60;return m<1&&sec>0?'<1':String(Math.round(m))}
/* last 7 days: one time stamp per finished lesson, kept for 14 days only */
function done7Add(){const now=Date.now(),cut=now-14*864e5;S.done7=(Array.isArray(S.done7)?S.done7:[]).filter(t=>typeof t==='number'&&t>=cut);S.done7.push(now)}
function renderWeek(){const el=document.getElementById('gWeek');if(!el)return;const t=dkey(),keys=[];for(let i=6;i>=0;i--)keys.push(addDays(t,-i));const ks=new Set(keys),per={};let n=0;
 (Array.isArray(S.done7)?S.done7:[]).forEach(x=>{if(typeof x!=='number')return;const k=dkey(new Date(x));if(ks.has(k)){per[k]=1;n++}});
 const lab='This week: '+n+' lesson'+(n===1?'':'s');
 el.innerHTML=`<span class="g7l">${lab}</span><span class="g7d" aria-hidden="true">${keys.map(k=>`<i class="${per[k]?'on':''}${k===t?' td':''}"></i>`).join('')}</span>`}

