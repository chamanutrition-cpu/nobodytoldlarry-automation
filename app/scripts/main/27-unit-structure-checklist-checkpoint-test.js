/* ---------- unit structure: checklist, checkpoint, test out, daily plan ---------- */
const UREQ=[['rev','🔁','Review the unit phrases'],['shadow','🦜','1 Shadowing round'],['qr','⚡','1 Quick Reply round'],['read','📖','Read a text aloud & compare'],['talk','🎙','Talk challenge with Lumbli']];
function uProg(){const id=curUnit().id;S.uprog=S.uprog||{};return S.uprog[id]=S.uprog[id]||{}}
function uDone(k){const p=uProg();if(!p[k]){p[k]=1;save();try{renderHome()}catch(e){}}}
function uMissing(){const p=uProg(),out=[];if(S.path.l<5)out.push(['lessons','📚','Finish the 5 lessons']);UREQ.forEach(r=>{if(!p[r[0]])out.push(r)});return out}
function uStart(k){if(k==='lessons')return startLesson(S.path.u,Math.min(4,S.path.l));if(k==='rev')return startReview();if(k==='shadow')return startShadow();if(k==='qr')return startQuick();if(k==='read'){setTab('#read');setTimeout(()=>toast('Open any text, tap "🎙 Record yourself & compare" and record one sentence.',6000),400);return}if(k==='talk')return talkChallenge(curUnit());if(k==='check')return startCheck(false)}
function renderUnitCheck(){const el=$('#unitCheck');if(!el)return;const p=uProg(),miss=uMissing(),u=curUnit(),last=S.path.u>=UNITS.length-1,done=miss.length===0;
 const rows=[['lessons','📚',`5 lessons (${Math.min(5,S.path.l)}/5)`,S.path.l>=5]].concat(UREQ.map(r=>[r[0],r[1],r[2],!!p[r[0]]]));
 const nd=rows.filter(r=>r[3]).length,open=S.ucOpen!=null?S.ucOpen:S.path.l>=5;el.style.setProperty('--uc',u.c);
 el.innerHTML=`<div class="row" style="justify-content:space-between;flex-wrap:nowrap"><b style="font:800 18px Bricolage Grotesque,system-ui,sans-serif">${last?'Finish the last unit':'To unlock Unit '+(S.path.u+2)}</b><span class="pill">${nd}/${rows.length}</span></div><div class="ucbar"><i style="width:${nd/rows.length*100}%"></i></div><button id="ucToggle">${open?'Hide steps ▲':'Show steps ▼'}</button>
 <div class="ucl ${open?'':'hide'}">${rows.map(r=>`<button class="uci ${r[3]?'ok':''}" data-uk="${r[0]}"><span class="ico">${r[3]?'✓':r[1]}</span><span>${esc(r[2])}</span></button>`).join('')}</div>
 <button class="main wide" id="ucCheck" ${done?'':'disabled'} style="margin-top:10px">${p.check?'✓ Checkpoint passed':done?'🏁 Take the checkpoint test':'🔒 Checkpoint test'}</button>
 ${p.check?'':`<button class="ghost wide" id="ucOut" style="margin-top:8px;min-height:44px;font-size:15px">Already know this unit? Test out ⏩</button>`}`;
 $$('#unitCheck [data-uk]').forEach(b=>b.onclick=()=>{if(b.classList.contains('ok')&&b.dataset.uk!=='rev'&&b.dataset.uk!=='lessons')return toast('Done ✓ You can do it again any time from Today.',2500);uStart(b.dataset.uk)});
 $('#ucToggle').onclick=()=>{S.ucOpen=!open;save();renderUnitCheck()};if(!p.check)$('#ucCheck').onclick=()=>startCheck(false);if($('#ucOut'))$('#ucOut').onclick=()=>startCheck(true)}
function nextStep(){const m=uMissing();if(!m.length&&!uProg().check)return ['check','🏁','Checkpoint test'];return m[0]||null}

/* review of the unit's phrases */
function startReview(){const u=curUnit(),its=shuffle(u.items.slice(0,Math.max(4,Math.min(10,S.path.l*2)))).slice(0,6),T=['mean','listen','natural','gap','mean','listen'];
 LS={kind:'review',ui:S.path.u,li:-1,q:its.map((it,i)=>({t:T[i%T.length],it,u})),i:0,done:0,errs:0,t0:Date.now(),total:its.length};
 LS.q.forEach(q=>speechBlob(q.it.p,true));$('#lesson').classList.remove('hide');document.body.style.overflow='hidden';renderQ()}
/* checkpoint test: all 10 unit phrases */
function startCheck(out){const u=curUnit(),T=shuffle(['mean','listen','natural','gap','mean','listen','natural','gap','say','say']);
 LS={kind:'check',out,ui:S.path.u,li:-1,q:u.items.map((it,i)=>({t:T[i],it,u})),i:0,done:0,errs:0,t0:Date.now(),total:10};
 LS.q.forEach(q=>speechBlob(q.t==='say'?q.it.good:q.it.p,true));$('#lesson').classList.remove('hide');document.body.style.overflow='hidden';renderQ()}
function finishAny(){if(LS.kind==='review')return finishReview();if(LS.kind==='check')return finishCheck();finishLesson()}
function finCard(icon,title,sub,stats,body){if(LS&&LS.kind==='u2l'&&S.resume){delete S.resume;save()}$('#lPbar').style.width='100%';$('#lBody').scrollTo({top:0,behavior:'instant'});const fc=g=>/F5B700|F59E0B/.test(g)?'#FFB800':/10B981|059669/.test(g)?'#1E9650':'#EF5A3C';const accS=(stats.find(x=>/ACCURACY|PASSED/.test(x[0]))||[])[1],accN=parseInt(accS)||0,stars=!accS?0:accN>=90?3:accN>=70?2:1,stk=streak();$('#lBody').innerHTML=`<div class="fin pop">${uPic(S.cu)&&LS&&/^u2/.test(LS.kind||'')?`<div class="finpic" style="background-image:url(${uPic(S.cu)})"></div>`:''}<img class="fincheer" src="img/banty/${icon==='flame'?'think':'cheer'}.webp" alt="">${stars?`<div class="stars">${[1,2,3].map(i=>`<span class="${i<=stars?'on':''}" style="animation-delay:${i*.18}s">★</span>`).join('')}</div>`:''}<h1>${title}</h1><p class="muted">${sub}</p>${stk?`<div class="stk">${weekDays()} of 7 days this week</div>`:''}${body||''}${LS&&LS.kind==='u2l'?`<button class="ghost wide" id="exGo" data-li="${LS.li}" style="margin:4px 0 0">🔁 Extra practice · 4 more steps</button><button class="linkbtn" id="spGo">⚡ Bonus: 30-second speed round</button>`:''}<div class="fstats">${stats.map(([l,v,g])=>`<div style="--fc:${fc(g)}"><i class="${fc(g)==='#FFB800'?'g':''}" style="background:${fc(g)}">${l}</i><b>${v}</b></div>`).join('')}</div></div>`;foot('');setBtn(icon==='flame'?'Later':'Continue',false,closeLesson)}
function finishReview(){LS.fin=1;const acc=Math.round(LS.done/Math.max(1,LS.done+LS.errs+(LS.tries||0)*.5)*100);uDone('rev');mark('review');addXP(8,false);save();sfx.win();confetti();
 finCard('trophy','Review done!','Reviewing before you move on is how phrases stay in your memory.',[['Total XP','+8','linear-gradient(135deg,#F5B700,#F59E0B)'],['Accuracy',acc+'%','linear-gradient(135deg,#10B981,#059669)']])}
function finishCheck(){LS.fin=1;const obj=LS.q.filter(q=>q.t!=='say'&&q.res!=null),score=obj.length?obj.reduce((a,q)=>a+q.res,0)/obj.length:0,pct=Math.round(score*100),pass=score>=.8,u=curUnit(),p=uProg();
 const weak=[...new Map(LS.q.filter(q=>q.t!=='say'&&(q.res||0)<1).map(q=>[q.it.p,q.it])).values()];
 if(pass){p.check=pct;if(LS.out)p.out=1;const was=S.path.u;if(S.path.u<UNITS.length-1){S.path.u++;S.path.l=0}else S.path.l=5;mark('checkpoint');addXP(30,false);save();sfx.win();confetti();
  finCard('trophy',was<S.path.u?`Unit ${was+2} unlocked! 🎉`:'Course complete! 🎉',`You passed the ${esc(u.t)} checkpoint.`,[['Score',pct+'%','linear-gradient(135deg,#10B981,#059669)'],['Total XP','+30','linear-gradient(135deg,#F5B700,#F59E0B)']],weak.length?`<div class="card" style="text-align:left"><b>Keep an eye on</b>${weak.map(it=>`<div class="ph-row"><button class="hear sm" data-say="${esc(it.ex)}">🔊</button><div style="flex:1"><b>${esc(it.p)}</b><div class="small muted">${esc(it.m)}</div></div></div>`).join('')}</div>`:'')}
 else{if(!LS.out)p.rev=0;save();sfx.bad();
  finCard('flame','Almost there',`You need 80% to pass. ${LS.out?'Work through the unit to learn these phrases.':'Review these phrases, then try again.'}`,[['Score',pct+'%','linear-gradient(135deg,#F97316,#EF4444)'],['Needed','80%','linear-gradient(135deg,#B73815,#E53B0D)']],`<div class="card" style="text-align:left"><b>Phrases to review</b>${weak.map(it=>`<div class="ph-row"><button class="hear sm" data-say="${esc(it.ex)}">🔊</button><div style="flex:1"><b>${esc(it.p)}</b><div class="small muted">${esc(it.m)}</div></div></div>`).join('')}</div>`)}}

/* today's plan: 3 tasks */
function planItems(){const d=(S.days&&S.days[dkey()])||{},ns=nextStep(),out=[];
 const lessonDone=!!d.lesson||!!d.checkpoint;
 if(ns&&(ns[0]==='lessons'||ns[0]==='check'))out.push({k:ns[0],i:ns[1],t:ns[0]==='check'?'Checkpoint test':'Lesson '+(Math.min(5,S.path.l)+1),done:lessonDone});
 else out.push({k:'rev',i:'🔁',t:'Review this unit',done:!!d.review});
 const drills=[['shadow','🦜','Shadowing','shadow'],['qr','⚡','Quick Reply','quick'],['read','📖','Read aloud & compare','readrec']],p=uProg();
 const dr=drills.find(x=>!p[x[0]])||drills[new Date().getDate()%3];out.push({k:dr[0],i:dr[1],t:dr[2],done:!!d[dr[3]]});
 if(!p.talk&&S.path.l>=5)out.push({k:'talk',i:'🎙',t:'Talk challenge with Lumbli',done:!!d.talk});
 else if(dueAll())out.push({k:'words',i:'📚',t:`Review ${Math.min(dueAll(),10)} cards`,done:!!d.review});
 else out.push({k:'talk2',i:'🎙',t:'5-minute chat with Lumbli',done:!!d.talk});
 return out}
function renderPlan(){const el=$('#planCard');if(!el)return;const it=planItems(),n=it.filter(x=>x.done).length,k=dkey();
 if(n===3&&!(S.planDone||{})[k]){S.planDone=S.planDone||{};S.planDone[k]=1;addXP(15);confetti();save()}
 el.innerHTML=`<div class="row" style="justify-content:space-between;flex-wrap:nowrap"><b style="font:800 18px Bricolage Grotesque,system-ui,sans-serif">Today's plan</b><span class="pill">${n}/3${n===3?' 🎉':''}</span></div><p class="small muted" style="margin:2px 0 8px">${n===3?'All done! +15 bonus XP earned.':'Finish all 3 for +15 bonus XP.'}</p>
 <div class="ucl">${it.map(x=>`<button class="uci ${x.done?'ok':''}" data-pk="${x.k}"><span class="ico">${x.done?'✓':x.i}</span><span>${esc(x.t)}</span></button>`).join('')}</div>`;
 $$('#planCard [data-pk]').forEach(b=>b.onclick=()=>{const k=b.dataset.pk;if(k==='words'){wTab='rev';setTab('#words');return}if(k==='talk2')return openSheet('sam','Daily Chat','Daily chat');uStart(k)})}

let LS=null;window.__ls=()=>LS;window.__rq=()=>renderQ();
function buildLesson(ui,li){const u=UNITS[ui],its=u.items,A=its[li*2],B=its[li*2+1];
 const prev=ui>0?UNITS[ui-1].items:[],cand=[...shuffle(its.slice(0,li*2)),...shuffle(prev),...shuffle(its.slice(li*2+2))].filter(x=>x!==A&&x!==B),R=[...new Set(cand)].slice(0,5);
 while(R.length<5)R.push(R[R.length%Math.max(1,R.length)]||A);
 const q=[{t:'mean',it:A},{t:'say',it:A},{t:'mean',it:B},{t:'listen',it:B},{t:'natural',it:R[0],rev:1},{t:'gap',it:A},{t:'listen',it:R[1],rev:1},{t:'build',it:B},{t:'mean',it:R[2],rev:1},{t:'say',sub:'read',it:A,it2:B},{t:'say',it:R[3],rev:1},{t:'say',sub:'use',it:A},{t:'gap',it:R[4],rev:1},{t:'say',sub:'use',it:B}];
 return q.map(x=>Object.assign(x,{u:R.includes(x.it)&&prev.includes(x.it)?UNITS[ui-1]:u}))}
function startLesson(ui,li){const qs=buildLesson(ui,li);LS={ui,li,q:qs,i:0,done:0,errs:0,t0:Date.now(),total:qs.length};const u=UNITS[ui];
 [...new Set(LS.q.flatMap(q=>[q.it.p,q.it.good,q.it.ex]))].forEach(t=>speechBlob(t,true));
 $('#lesson').classList.remove('hide');document.body.style.overflow='hidden';renderQ()}
function closeLesson(){stopVoice();$('#lesson').classList.add('hide');document.body.style.overflow='';LS=null;stopRec();renderHome()}
/* our own question box. The browser's grey one looks like an error */
function askBox(title,text,yes,no,go){const o=document.createElement('div');o.className='askbox';o.setAttribute('role','dialog');o.setAttribute('aria-modal','true');o.setAttribute('aria-label',title);o.innerHTML=`<div class="card"><h2>${title}</h2><p>${text}</p><button class="main wide" data-a="no">${no}</button><button class="linkbtn wide" data-a="yes">${yes}</button></div>`;const x=()=>o.remove();o.onclick=e=>{if(e.target===o)x()};o.querySelector('[data-a=no]').onclick=x;o.querySelector('[data-a=yes]').onclick=()=>{x();go()};document.body.append(o);o.querySelector('[data-a=no]').focus()}
$('#lX').onclick=()=>{if(LS&&LS.kind==='tp'){if(LS.fin||!LS.full)tpBack();else askBox('Stop the practice test?','Your answers in this test will not be saved.','Stop','Keep going',tpBack);return}if(!LS||LS.fin||!LS.i)return closeLesson();const keep=LS.kind==='u2l';askBox('Leave now?',keep?'You can continue from this step later today.':'You will start this part again next time.','Leave','Keep going',closeLesson)};
function distract(q,field,n=2){return shuffle(q.u.items.filter(x=>x!==q.it).map(x=>x[field])).slice(0,n)}
let sel=null,built=[],rec=null;
function foot(state,title,sub){state&&window.blog&&blog('answer',state+' '+(title||''));const f=$('#lFoot');try{if(state&&navigator.vibrate)navigator.vibrate(state==='ok'?30:[40,60,40])}catch(e){}f.className='lfoot'+(state?' '+state:'');$('#lFb').innerHTML=title?`<div class="fbrow">${state?`<span class="fbb ${state}">${bantySvg(46,state==='bad'?'oops':state==='ok'?'party':'talk')}</span>`:''}<div style="flex:1;min-width:0"><p class="fbt">${title}</p>${sub?`<p class="small" style="margin:0 0 10px">${sub}</p>`:''}</div></div>`:''}
function setBtn(txt,dis,fn){const b=$('#lBtn');b.textContent=txt;b.disabled=dis;b.onclick=fn;b.classList.toggle('quiet',txt==='Skip'||txt==='Later')}
function say(t,r=.95){return fallbackSay(t,r)}
function renderQ(){const q=LS.q[LS.i];sel=null;built=[];stopRec();$('#lPbar').style.width=(LS.done/LS.total*100)+'%';foot('');const B=$('#lBody');B.scrollTo({top:0,behavior:'instant'});let h='';const it=q.it;stopVoice();if(LS.u2r)return u2Render(q,B);if(q.t==='quick'){$('#lPbar').style.width=(LS.i/LS.total*100)+'%';quickRender(q,B);return}if(q.t==='shadow'){shadowRender(q,B);return}
 if(q.t==='mean'){const o=shuffle([it.m,...distract(q,'m')]);q.ans=it.m;h=`<p class="lq">What does this mean?</p><div class="lph"><b>${esc(it.p)}</b><button class="hear sm" data-say="${esc(it.p)}">🔊</button></div><div class="opts">${o.map(x=>`<button class="opt" data-v="${esc(x)}">${esc(x)}</button>`).join('')}</div>`}
 else if(q.t==='listen'){const o=shuffle([it.p,...distract(q,'p')]);q.ans=it.p;h=`<p class="lq">Tap what you hear</p><button class="bigplay2" id="lPlay">🔊</button><div class="opts">${o.map(x=>`<button class="opt" data-v="${esc(x)}">${esc(x)}</button>`).join('')}</div>`;setTimeout(()=>say(it.p),350)}
 else if(q.t==='gap'){const c=core(it.p),re=new RegExp(c.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'i'),ok=re.test(it.ex);if(!ok){q.t='natural';return renderQ()}
  const o=shuffle([c,...distract(q,'p').map(core)]);q.ans=c;h=`<p class="lq">Complete the sentence</p><div class="gapline">${esc(it.ex).replace(re,'<u>&nbsp;?&nbsp;</u>')}</div><div class="opts">${o.map(x=>`<button class="opt" data-v="${esc(x)}">${esc(x)}</button>`).join('')}</div>`}
 else if(q.t==='natural'){const o=shuffle([it.good,it.bad]);q.ans=it.good;h=`<p class="lq">Which one sounds natural?</p><div class="opts">${o.map(x=>`<button class="opt" data-v="${esc(x)}">${esc(x)}</button>`).join('')}</div>`}
 else if(q.t==='build'){const w=it.good.split(/\s+/);q.ans=it.good;q.words=shuffle(w.map((x,i)=>({x,i})));h=`<p class="lq">Build the sentence you hear</p><div class="row" style="justify-content:center;margin-bottom:12px"><button class="bigplay2" style="width:84px;height:84px;font-size:34px;margin:0" data-say="${esc(it.good)}">🔊</button></div><div class="built" id="lBuilt"></div><div class="bank" id="lBank">${q.words.map((o,k)=>`<button class="wt" data-k="${k}">${esc(o.x)}</button>`).join('')}</div>`;setTimeout(()=>say(it.good),350)}
 else if(q.t==='say'&&q.sub==='read'){q.ans=it.ex+' '+q.it2.ex;h=`<p class="lq">Read it aloud 📖</p><p class="small muted" style="margin-top:-6px">Read both sentences in one go, like a native speaker. Tap 🔊 to hear it first.</p><div class="lph"><b style="font-size:20px;line-height:1.5">${esc(q.ans)}</b><button class="hear sm" data-say="${esc(q.ans)}">🔊</button></div>`+`<button class="mic" id="lMic">🎙️</button><p class="center small muted" id="lMicT">Tap the mic and read the text.</p><div class="saidw center" id="lSaid"></div><div class="heardbox hide" id="lHeard"></div>`}
 else if(q.t==='say'&&q.sub==='use'){q.ans=core(it.p);h=`<p class="lq">Your turn 💬</p><p class="small muted" style="margin-top:-6px">Make your <b>own</b> sentence with this phrase. Say something true about your life.</p><div class="lph" style="flex-direction:column;align-items:flex-start;gap:4px"><b>${esc(it.p)}</b><span class="small muted">${esc(it.m)}</span></div><button class="ghost sm" id="lEx" style="display:block;margin:0 auto 8px">💡 Show an example</button><p class="small muted center hide" id="lExT">“${esc(it.ex)}”</p>`+`<button class="mic" id="lMic">🎙️</button><p class="center small muted" id="lMicT">Tap the mic and say your sentence.</p><div class="saidw center" id="lSaid"></div><div class="heardbox hide" id="lHeard"></div>`}
 else if(q.t==='say'){q.ans=it.good;h=`<p class="lq">Say it out loud</p><div class="lph"><b>${esc(it.good)}</b><button class="hear sm" data-say="${esc(it.good)}">🔊</button></div><button class="mic" id="lMic">🎙️</button><p class="center small muted" id="lMicT">Tap the mic and read the sentence.</p><div class="saidw center" id="lSaid"></div><div class="heardbox hide" id="lHeard"></div>`}
 if(q.rev)h='<span class="pill" style="display:inline-block;margin-bottom:6px">🔁 Review</span>'+h;B.innerHTML=h;B.scrollTop=0;
 $$('#lBody .opt').forEach(b=>b.onclick=()=>{$$('#lBody .opt').forEach(x=>x.classList.remove('sel'));b.classList.add('sel');sel=b.dataset.v;setBtn('Check',false,check)});
 if($('#lPlay'))$('#lPlay').onclick=()=>say(it.p);
 if(q.t==='build'){const draw=()=>{$('#lBuilt').innerHTML=built.map((k,n)=>`<button class="wt" data-n="${n}">${esc(q.words[k].x)}</button>`).join('');$$('#lBank .wt').forEach(b=>b.classList.toggle('used',built.includes(+b.dataset.k)));$$('#lBuilt .wt').forEach(b=>b.onclick=()=>{built.splice(+b.dataset.n,1);draw()});setBtn('Check',!built.length,check)};
  $$('#lBank .wt').forEach(b=>b.onclick=()=>{const k=+b.dataset.k;if(!built.includes(k)){built.push(k);tone([520],.05,'sine',.06);draw()}});draw();return}
 if(q.t==='say'){setBtn('Check',true,check);$('#lMic').onclick=()=>listenSay(q);if($('#lEx'))$('#lEx').onclick=()=>{$('#lExT').classList.remove('hide');$('#lEx').remove()};
  if(!q.later&&LS.kind!=='check'){const skip=document.createElement('button');skip.className='ghost wide';skip.style.marginTop='10px';skip.textContent="Can't speak right now? Do it at the end";skip.onclick=()=>{q.skip=1;sel='skip';check()};B.appendChild(skip)}
  else if(LS.kind==='check'){const skip=document.createElement('button');skip.className='ghost wide';skip.style.marginTop='10px';skip.textContent="I can't speak now";skip.onclick=()=>{q.skip=1;sel='skip';check()};B.appendChild(skip)}
  return}
 setBtn('Check',true,check)}
function stopRec(){const r=rec;rec=null;if(r){r._x=1;try{r.abort()}catch(e){}}}
function listenSay(q){const SR=window.SpeechRecognition||window.webkitSpeechRecognition,m=$('#lMic'),T=$('#lMicT');
 if(rec){finishRec();return}
 if(!SR){T.textContent='Say it out loud, then tap "I said it".';sel='self';setBtn('I said it ✓',false,check);return}
 let heard='',done=false,t1=null,t2=null;rec=new SR();const r=rec;r.lang='en-US';r.interimResults=true;r.continuous=false;r.maxAlternatives=1;
 m.classList.add('rec');T.textContent='Listening… read the sentence, then tap the mic to stop';
 sel='self';setBtn('I said it ✓',false,check);
 const end=()=>{if(done)return;done=true;setTimeout(spkReset,200);if(r._x){clearTimeout(t1);clearTimeout(t2);m.classList.remove('rec');return}clearTimeout(t1);clearTimeout(t2);m.classList.remove('rec');if(rec===r)rec=null;try{r.stop()}catch(e){}
  if(heard){sel=heard;showSaid(q,heard);addSpeak(wcount(heard)/2.2);setBtn('Check',false,check);T.textContent='Tap the mic to try again, or tap Check.'}
  else{q.miss=(q.miss||0)+1;T.textContent=q.miss>1?'I could not hear you. That is OK — tap "I said it" to go on.':'I could not hear you. Tap the mic and try again.';sel='self';setBtn('I said it ✓',false,check)}};
 finishRec=end;
 r.onresult=e=>{heard=joinRes(e.results).trim();showSaid(q,heard);clearTimeout(t2);
  if([...e.results].every(x=>x.isFinal)||(q.score||0)>=.95)t2=setTimeout(end,700);else t2=setTimeout(end,2500)};
 r.onerror=end;r.onend=end;t1=setTimeout(end,9000);
 try{r.start()}catch(e){end()}}
let finishRec=()=>{};
function showSaid(q,heard){window.blog&&blog('heard',heard);if(!$('#lSaid')||!LS||LS.q[LS.i]!==q)return;q.wc=wcount(heard);const target=nrm(normalizeSaid(q.ans)).split(' '),got=new Set(nrm(normalizeSaid(heard)).split(' '));q.hit=target.filter(w=>got.has(w)).length;q.tot=target.length;q.score=q.hit/q.tot;const hb=$('#lHeard');if(hb){hb.classList.remove('hide');hb.innerHTML='<span class="lbl">🎧 I heard</span>“'+esc(heard)+'”'}$('#lSaid').innerHTML=q.ans.split(/\s+/).map((w,i)=>`<span class="${got.has(nrm(w))?'g':'r'}">${esc(w)}</span>`).join('')}
function check(){const q=LS.q[LS.i];let ok;if(q.t==='say'){stopRec();$$('#lBody > .ghost.wide').forEach(e=>e.remove())}
 if(q.t==='quick'){stopRec();quickCheck(q);addCmp('cmpQ','Now say a natural answer and compare',()=>(LS.u2?sayU:say)(q.ans[0].replace(/…/g,''),1));$('#lPbar').style.width=((LS.i+1)/LS.total*100)+'%';setBtn('Continue',false,()=>{LS.i++;if(LS.i>=LS.q.length)finishQuick();else renderQ()});return}
 if(q.t==='build')ok=nrm(built.map(k=>q.words[k].x).join(' '))===nrm(q.ans);
 else if(q.t==='say'&&sel==='skip'&&LS.kind!=='check'&&!q.later){stopRec();LS.q.push(Object.assign({},q,{later:1,skip:0,score:0,hit:0,tot:0}));LS.total++;foot('ok','Saved for later','You will do this speaking step at the end of the lesson.');$('#lPbar').style.width=(LS.done/LS.total*100)+'%';setBtn('Continue',false,()=>{LS.i++;if(LS.i>=LS.q.length)finishAny();else renderQ()});return}
 else if(q.t==='say')ok=sel==='skip'||sel==='self'||((q.score||0)>=.7&&(q.sub!=='use'||(q.wc||0)>=q.tot+2));
 else ok=sel===q.ans;
 if(!ok&&q.t!=='say'&&!q.tried){q.tried=1;LS.tries=(LS.tries||0)+1;sfx.bad();const it=q.it,h=q.t==='mean'?`Example: “${esc(it.ex)}”`:q.t==='listen'?'Listen again 🔊 — focus on the first words.':q.t==='gap'?`It starts with “${esc(q.ans.slice(0,3))}…”`:q.t==='build'?`It starts with “${esc(q.ans.split(/\s+/).slice(0,2).join(' '))}…”`:'Say both out loud. Which one would a native speaker say?';
  if(q.t==='build'){renderQ()}else{$$('#lBody .opt.sel').forEach(b=>{b.classList.remove('sel');b.classList.add('bad');b.disabled=true});sel=null;setBtn('Check',true,check);if(q.t==='listen')say(it.p)}
  foot('bad','Not quite. Try once more.',h);return}
 $$('#lBody .opt').forEach(b=>{if(b.dataset.v===q.ans)b.classList.add('ok');else if(b.classList.contains('sel')&&!ok)b.classList.add('bad');b.disabled=true});
 if(ok){q.res=q.tried?.5:1;LS.done++;sfx.ok();const praise=['Great!','Nice!','Perfect!','You got it!','Excellent!'];if(q.t==='say'&&sel==='self')foot('ok','Marked as done','Not scored: the app did not hear you.');else if(q.t==='say'&&sel==='skip')foot('ok','Skipped for now','');else foot('ok',praise[Math.floor(Math.random()*praise.length)],q.t==='mean'||q.t==='listen'?`<b>${esc(q.it.p)}</b> — ${esc(q.it.m)}`:q.sub==='use'?`Great sentence! You used <b>${esc(q.ans)}</b> naturally.`:q.t==='say'?`Clear: <b>${q.hit}</b> of <b>${q.tot}</b> words.`:'')}
 else{q.res=0;LS.errs++;sfx.bad();if(LS.kind!=='check')LS.q.push(Object.assign({},q,{score:0,res:null}));LS.total=Math.max(LS.total,LS.done+(LS.q.length-LS.i-1));foot('bad',q.t==='say'?'Almost!':'Correct answer:',q.sub==='use'?`Use the whole phrase <b>“${esc(q.ans)}”</b> in a longer sentence. Example: “${esc(q.it.ex)}” ${LS.kind==='check'?'':'You will try again at the end.'}`:q.t==='say'?`<b>${q.hit||0}</b> of <b>${q.tot||0}</b> words were clear. ${LS.kind==='check'?'':'You will try it again at the end.'}`:`<b>${esc(q.ans)}</b>`)}
 if(q.t==='say'&&q.sub!=='use')addCmp('cmpL','Hear yourself next to the native speaker',()=>say(q.ans,1));
 $('#lPbar').style.width=(LS.done/LS.total*100)+'%';
 setBtn('Continue',false,()=>{LS.i++;if(LS.i>=LS.q.length)finishAny();else renderQ()})}
function addCmp(id,label,nat){['#lMic','#lMicT'].forEach(k=>{const e=$(k);e&&e.remove()});$$('#lBody > .ghost.wide').forEach(e=>e.remove());$('#lBody').insertAdjacentHTML('beforeend',cmpHtml(id,label));cmpWire(id,nat);const el=document.getElementById(id);el&&setTimeout(()=>el.scrollIntoView({behavior:'smooth',block:'center'}),150)}
function finishLesson(){const s=Math.round((Date.now()-LS.t0)/1000),acc=Math.round(LS.done/(LS.done+LS.errs+(LS.tries||0)*.5)*100),xp=15+(LS.errs||LS.tries?0:5),u=UNITS[LS.ui];LS.fin=1;
 if(LS.ui===S.path.u&&LS.li===S.path.l){S.path.l=Math.min(5,S.path.l+1)}
 const its=u.items.slice(LS.li*2,LS.li*2+2);its.forEach(it=>{const p=core(it.p);if(!S.phrases.some(x=>x.p.toLowerCase()===p.toLowerCase()))S.phrases.push({id:Math.random().toString(36).slice(2),p,m:it.m,ex:it.ex,box:1,due:addDays(dkey(),1),src:'Lesson'})});
 mark('lesson');addXP(xp,false);save();sfx.win();confetti();$('#lPbar').style.width='100%';
 $('#lBody').innerHTML=`<div class="fin pop"><div class="sq" style="${sq('trophy')}"></div><h1>Lesson complete!</h1><p class="muted">${esc(u.t)} · lesson ${LS.li+1} of 5</p>
 <div class="fstats"><div style="background:linear-gradient(135deg,#F5B700,#F59E0B)">TOTAL XP<b>+${xp}</b></div><div style="background:linear-gradient(135deg,#10B981,#059669)">ACCURACY<b>${acc}%</b></div><div style="background:linear-gradient(135deg,#B73815,#E53B0D)">TIME<b>${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}</b></div></div>
 <div class="card" style="text-align:left"><b>New phrases</b>${its.map(it=>`<div class="ph-row"><button class="hear sm" data-say="${esc(it.ex)}">🔊</button><div style="flex:1"><b>${esc(it.p)}</b><div class="small muted">${esc(it.m)}</div></div></div>`).join('')}</div></div>`;
 foot('');setBtn('Continue',false,closeLesson)}
