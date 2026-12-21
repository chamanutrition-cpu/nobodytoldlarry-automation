/* ---------- home ---------- */
function curUnit(){return UNITS[Math.min(S.path.u,UNITS.length-1)]}
function renderHome(){{const gl=document.getElementById('goLesson'),pa=document.getElementById('path');if(gl&&pa&&gl.parentNode&&gl.parentNode.id==='unitCard')pa.after(gl)}renderFut();renderPlan();renderUnitCheck();const u=curUnit(),L=S.path.l,x=xpToday(),g=S.goal,pct=Math.min(1,x/g),st=streak();
 $('#gRing').setAttribute('stroke-dasharray',(pct*251.3).toFixed(1)+' 252');$('#gTxt').textContent=x>=g?'✓':Math.round(pct*100)+'%';
 $('#gTitle').textContent=x>=g?'Daily goal done! 🎉':'Daily goal';$('#gSub').textContent=x+' / '+g+' XP today';
 $('#gChips').innerHTML=`<span>🎙 ${fmtMin(speakToday())} min spoken</span><span>🔥 ${st} day${st===1?'':'s'}</span><span>⭐ ${Object.values(S.xp).reduce((a,b)=>a+b,0)} XP</span><span>🎓 ${esc(level())==='?'?esc(String(S.lvk||'B1').replace('+','')):esc(level())}</span>`;
 $('#gFlame').setAttribute('style',sq('flame')+';width:64px');
 renderWeek();{const gn=$('#gNext');if(gn)gn.textContent=''}
 const un=$('#unitCard');un.style.background=`linear-gradient(135deg,${u.c},${u.c}cc 60%,${u.c}99)`;
 un.innerHTML=`<div><div class="lv">Unit ${S.path.u+1} · ${u.lv}</div><h2>${esc(u.t)}</h2><p>${esc(u.d)}</p><div class="ubar"><i style="width:${Math.min(5,L)/5*100}%"></i></div></div><div class="wd" style="${wd(u.img)}"></div>`;
 const nodes=[0,1,2,3,4].map(i=>{const cls=i<L?'done':i===L?'cur':'lock',off=[0,-48,-70,-48,0][i];return `<button class="node ${cls}" style="--c:${u.c};margin-left:${off*2}px" data-l="${i}" aria-label="Lesson ${i+1}">${i<L?'★':i===L?'▶':'🔒'}${i===L?'<span class="tip">START</span>':''}</button>`});
 nodes.push(`<button class="node talk" style="${sq('sam')};margin-left:96px${L<5?';filter:grayscale(.8);opacity:.7':''}" data-talk="1" aria-label="Talk challenge with Banty"></button>`);
 $('#path').innerHTML=nodes.join('');
 $$('#path [data-l]').forEach(b=>b.onclick=()=>{const i=+b.dataset.l;if(i<=L)startLesson(S.path.u,i);else toast('Finish lesson '+(L+1)+' first.',3000)});
 $('#path [data-talk]').onclick=()=>{if(L<5)return toast('Finish the 5 lessons to unlock the talk challenge with Banty.',3500);talkChallenge(u)};
 const go=$('#goLesson');const ns=L>=5?nextStep():null;go.textContent=L<5?'Start lesson '+(L+1):ns?'Next: '+ns[2]:'Talk challenge with Banty 🎙';go.onclick=()=>L<5?startLesson(S.path.u,L):ns?uStart(ns[0]):talkChallenge(u);
 $('#diarySub').textContent=S.days&&Object.keys(S.days).some(k=>S.days[k].diary&&isoWeek(new Date(k+'T12:00'))===isoWeek())?'This week: done ✓':'1 minute a week';$('#tileRev').querySelector('span:last-child').textContent=due().length?due().length+' phrases waiting':'All caught up';
 const w=isoWeek(),mi=MISSIONS[w%MISSIONS.length],key='W'+w,md=S.missions[key];
 $('#missionCard').innerHTML=`<div class="row" style="flex-wrap:nowrap;gap:14px"><div class="sq" style="${sq('m_mission')};width:64px"></div><div style="flex:1"><span class="pill">This week's mission</span><h3 style="margin:6px 0 2px">${esc(mi[0])}</h3><p class="small muted" style="margin:0">${esc(mi[1])}</p></div></div><div class="row" style="margin-top:12px"><button id="mDone" class="${md?'':'main'}" style="flex:1">${md?'Done ✓':'I did it'}</button><button id="mDeb" class="ghost" style="flex:1">Tell Banty</button></div>`;
 $('#mDone').onclick=()=>{if(S.missions[key])delete S.missions[key];else{S.missions[key]={t:mi[0],d:dkey()};addXP(20);confetti()}save();renderHome()};
 $('#mDeb').onclick=()=>openSheet('sam','Mission Debrief','Mission debrief');
 $('#hMin').textContent=fmtMin(speakTotal());$('#hPh').textContent=S.phrases.length;const lr=S.reads.at(-1);$('#hWpm').textContent=lr?lr.wpm:'–';$('#hLvl').textContent=level();if(u2On())u2Home()}
function talkChallenge(u){const ps=u.items.map(i=>core(i.p)).join(', ');openSheet('sam','Unit '+(S.path.u+1)+' talk challenge',`Unit challenge: ${u.t}. Use these phrases with me in a real scene: ${ps}`,u.items.slice(0,6).map(i=>[core(i.p),i.m]))}
