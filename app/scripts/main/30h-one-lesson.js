/* ---------- the lesson: warm up, learn, listen, practice, act, your turn, again faster. Used by every lesson that has a "turn" ---------- */
LTYPE.push(['👂','Listen','Hear it, understand it, then say it.'],['🎭','Act','Answer like a real person.'],['💬','Tell','Remember it, then tell it.']);
const TURNT={A1:[10,8,45],A2:[15,14,50],B1:[25,28,60],B2:[30,38,70],C1:[35,48,80],C2:[40,55,90]};/* seconds to aim for, words that are enough, longest recording */
const turnT=()=>TURNT[U2.lv]||TURNT.B1;
/* two old phrases, remembered from their meaning: one from the last lesson, one from longer ago */
function warmQ(i){const pick=[],add=o=>{if(o&&pick.length<2&&!pick.some(x=>x.p===o.p))pick.push(o)},mine=n=>{const L=U2.lessons[n];return shuffle(L.ph).map(j=>({p:U2.P[j].p,m:U2.P[j].m,re:U2RE[j]}))};
 const own=new Set(U2.P.map(P=>core(P.p).toLowerCase())),old=(S.phrases||[]).filter(x=>x.p&&x.m&&!(x.due>dkey())&&!own.has(x.p.toLowerCase())).sort((a,b)=>String(a.due||'').localeCompare(String(b.due||''))||(a.seen||0)-(b.seen||0));
 if(i>0)add(mine(i-1)[0]);if(old.length)add({p:old[0].p,m:old[0].m});for(let n=Math.max(0,i-2);n>=0&&pick.length<2&&i>1;n--)add(mine(n)[0]);if(old.length>1)add({p:old[1].p,m:old[1].m});if(i>0)add(mine(i-1)[1]);
 return pick.map((x,k)=>Object.assign({t:'warm',k,n:pick.length},x))}
const u2Plan0=u2Plan;
u2Plan=function(i){const L=U2.lessons[i];if(!L||!L.turn)return u2Plan0(i);const T=u2Type(i),all=t=>L.q.filter(x=>x.t===t),used=new Set(),cp=(x,o)=>{if(!x)return null;used.add(x);return Object.assign({},x,o)};
 /* the start (learn, listen) and the end (your turn) are always there, because they teach. The middle is one of ten kinds, so no two lessons in a row feel the same */
 const un=(+String(S.cu||U2.id||'').split('-')[1]||1)*3+i,gap=k=>u2Gap(L,k)||cp(all('notice')[k]),say=(k,o)=>cp(all('say')[k],o),best=o=>cp(all('best')[0],o),fix=()=>cp(all('fix')[0]||all('build')[0]),act=()=>cp(all('roleread')[0])||{t:'roleread'},X=k=>u2X(L,k),sp=L.scene.map((l,n)=>u2Spot(l,n+i)).filter(Boolean).sort((a,b)=>b.show.length-a.show.length),J=u2Judges(L,i);
 const mid=[()=>[gap(0),gap(1),act()],
  ()=>[sp[0]||gap(0),X('lie')||gap(1),best()],
  ()=>[{t:'order',lines:L.scene.slice(0,4)},best({chat:1}),act()],
  ()=>[u2Pairs(L,i),act(),say(0,{mood:1})],
  ()=>[...J.slice(0,3),say(1)],
  ()=>[u2Quick(un),gap(0),u2Quick(un+4)],
  ()=>[{t:'type',text:(all('say')[0]||{}).text},fix(),say(1)],
  ()=>[u2Who(L,0),u2Half(L,0),X('where')||u2Half(L,1)],
  ()=>[gap(1),X('lie')||gap(0),u2Tale(L,'retell')],
  ()=>[u2Pairs(L,i),say(0,{mem:1,van:1}),say(1,{mem:1,van:1})]][T]().filter(Boolean);while(mid.length<2)mid.push(gap(mid.length));
 const turn={t:'turn',sit:L.turn.q,pts:L.turn.pts,ex:L.turn.ex,ph:L.ph,L},own=cp(all('mine')[0]),step=(name,a)=>a.filter(Boolean).map(q=>Object.assign(q,{st:name})),faster=[0,2,4,5,7,8].includes(T)||!own;
 const parts=[step('Warm up',warmQ(i).slice(0,T===5?0:T%2?1:2)),step('Learn',L.ph.map((p,k)=>({t:'new',ph:p,k,n:L.ph.length,L}))),step('Listen',[cp(all('gist')[0])]),step(LTYPE[T][1],mid),step('Your turn',[turn]),faster?step('Again, faster',[{t:'again',from:turn,sit:turn.sit,ph:L.ph,ex:turn.ex,L}]):step('About you',[own])].filter(a=>a.length);
 parts.forEach((a,n)=>a.forEach(q=>{q.sn=n+1;q.sN=parts.length;if(n<parts.length-3)q.intro=1}));
 return {q:parts.flat(),T,rest:L.q.filter(x=>!used.has(x)&&!['gist','notice'].includes(x.t))}};
/* the other person in "Your turn" is a voice, not a text: face to face, on the phone, or a voice message */
function turnLine(t){const k=String(t).lastIndexOf('"'),j=k>0?String(t).lastIndexOf('"',k-1):-1;if(j<0||k<t.length-2)return null;const ctx=t.slice(0,j).trim(),say=t.slice(j+1,k),last=ctx.split(/[.!?]\s+/).pop();return {ctx,say,how:/voicemail|voice message|recorded/i.test(last)?'msg':/\b(calls( you| from|[,:])|phone rings|on the phone|phone call)/i.test(last)&&!/calls out/i.test(last)?'call':'face'}}
/* "Step 3 of 7 · Listen" on top of every screen of the lesson */
const btyW0=btyW;btyW=function(h,q){return (q&&q.st?`<div class="stepn"><b>${q.sn} of ${q.sN}</b> ${esc(q.st)}</div>`:'')+btyW0(h,q)};
const TLN={call:['Phone call','Answer'],msg:['Voice message','Play it'],face:['','Hear it']};
function turnSay(q){const l=turnLine(q.sit);if(!l)return `<div class="u2sit">${esc(q.sit)}</div>`;const easy=/^A/.test(U2.lv);return `<div class="u2sit tl ${l.how}"><p>${esc(l.ctx)}</p><div class="tlb">${TLN[l.how][0]?`<small>${TLN[l.how][0]}</small>`:''}<button class="tlp" id="tlPlay"><span aria-hidden="true">${l.how==='call'?'📞':'🔊'}</span> ${TLN[l.how][1]}</button><p id="tlTx" class="${easy&&l.how==='face'?'':'hide'}">“${esc(l.say)}”</p>${easy&&l.how==='face'?'':'<button class="linkbtn" id="tlShow">Show the words</button>'}</div></div>`}
function turnHear(q){const l=turnLine(q.sit),b=$('#tlPlay');if(!l||!b)return;const sh=$('#tlShow'),words=()=>{$('#tlTx')&&$('#tlTx').classList.remove('hide');sh&&sh.remove()};if(sh)sh.onclick=words;
 const go=()=>{if(u2rec)return;b.classList.add('on');b.innerHTML='<span aria-hidden="true">🔊</span> Hear it again';Promise.resolve(sayU(l.say)).then(()=>{b.isConnected&&b.classList.remove('on');if(/^A|^B1/.test(U2.lv))words()})};b.onclick=go;if(l.how==='face')setTimeout(()=>{if(LS&&LS.q[LS.i]===q&&b.isConnected&&!b.classList.contains('on')&&!u2rec)go()},500)}
/* a tick on every idea the learner said, an empty circle on the ones that are missing */
function turnTicks(ms){document.querySelectorAll('.tpts li').forEach((e,i)=>{e.className=!ms?'':ms.includes(i)?'miss':'done';e.setAttribute('aria-label',e.textContent+(!ms?'':ms.includes(i)?': missing':': done'))})}
const wpm=r=>r&&r.sec>0?Math.round(r.w/r.sec*60):0;
function u2Talk(q,M,T,{max,silence,onEnd}){let t0=0,t1=0;const o={max,silence,onStart:()=>{t0=Date.now();M.classList.add('rec');T.textContent='Listening… tap the mic when you finish'},onText:t=>{const n=Date.now();if(!t1)t0=Math.max(t0,n-900);t1=n;const hb=$('#u2Heard');hb.classList.remove('hide');hb.innerHTML='<span class="lbl">🎧 I heard</span>“'+esc(t)+'”'},onEnd:h=>{M.classList.remove('rec');const w=wcount(h||'');onEnd(h,{w,sec:Math.max(w/4.5,(t1-t0)/1000,1)})}};
 M.onclick=()=>{if(u2rec){u2rec._end&&u2rec._end('stop');return}t0=t1=0;foot('');stopVoice();if(!u2Hear(o)){T.textContent='Say it out loud, then tap "I said it".';setBtn('I said it ✓',false,()=>{q.res=.5;LS.done++;foot('ok','Marked as done','');u2Go()})}}}
function u2NoHear(q,T){q.miss=(q.miss||0)+1;T.textContent='I could not hear you. Tap the mic and try again.';if(q.miss>1)setBtn('I said it ✓',false,()=>{q.res=.5;LS.done++;foot('ok','Marked as done','Not scored: the app did not hear you.');u2Go()})}
const micH='<button class="mic" id="u2Mic" aria-label="Speak">🎙️</button><p class="center small muted" id="u2MicT"></p><div class="heardbox hide" id="u2Heard"></div>';
const u2RenderX0=u2RenderX;
u2RenderX=function(q,B){
 if(q.t==='warm'){const hint=u2Str(q.p).split(/\s+/).map(w=>{const a=w.replace(/[^A-Za-z0-9']/g,'');return a?a[0]+'•'.repeat(Math.min(6,a.length-1)):w}).join(' '),re=q.re||null;
  B.innerHTML=btyW(`<p class="lq">Do you remember?</p><div class="nph"><small>Say the English phrase that means</small><p style="font-size:21px"><span>${esc(q.m)}</span></p><b class="memw" id="wmT" style="margin-top:14px">${esc(hint)}</b></div>${micH}<button class="linkbtn" id="wmS">Show me</button>`,q);
  const M=$('#u2Mic'),T=$('#u2MicT');T.textContent='Tap the mic and say it.';setBtn('Check',true,()=>{});
  const show=()=>{const e=$('#wmT');e.textContent=q.p;e.classList.remove('memw');const b=$('#wmS');b&&b.remove()},end=(res,k,a,b)=>{q.res=res;LS.done++;show();M.remove();T.remove();const z=$('#u2Quiet');z&&z.remove();foot(k,a,b);u2Go()};
  $('#wmS').onclick=()=>{q.peek=1;show();sayU(q.p);T.textContent='Now say it.'};
  const u=(S.phrases||[]).find(x=>x.p.toLowerCase()===core(q.p).toLowerCase()),grade=ok=>{if(!u)return;u.box=ok?Math.min(6,(u.box||0)+1):0;u.due=ok?addDays(dkey(),Math.max(1,GAP[u.box])):dkey();u.seen=Date.now();save()};
  u2Talk(q,M,T,{max:12,silence:1500,onEnd:h=>{if(!h)return u2NoHear(q,T);addSpeak(wcount(h)/2.2);const ok=re?re.test(u2Str(h).toLowerCase()):u2Exact(core(q.p),h).s>=.75;
   if(ok){sfx.ok();if(!q.gr){q.gr=1;grade(!q.peek)}return end(q.peek?.75:1,'ok',q.peek?'Good!':'You remembered it!',`<b>${esc(q.p)}</b>`)}
   q.att=(q.att||0)+1;sfx.bad();if(!q.gr){q.gr=1;grade(false)}show();sayU(q.p);if(q.att>1)return end(.25,'note','Keep this one',`It will come back soon: <b>${esc(q.p)}</b>`);T.textContent='Listen, then say it.';foot('note','Not this one. Listen and say it once',`<b>${esc(q.p)}</b>`)}});
  u2QuietBtn(q);return true}
 if(q.t==='turn'){const [aim,need,max]=turnT();
  B.innerHTML=btyW(`<p class="lq">Your turn</p>${turnSay(q)}<ul class="tpts">${q.pts.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><p class="small muted" style="margin:8px 0 4px">Try to use: ${q.ph.map(i=>`<span class="u2chip">${esc(U2.P[i].p.replace(/(name is) [A-Z]\w+\.?$/,"$1..."))}</span>`).join(' ')}</p>${micH}<div id="u2Fb"></div><button class="ghost sm" id="u2Ex" style="display:block;margin:8px auto 0">Hear an example</button><div class="hide card" id="u2ExT" style="margin-top:8px"><div class="ph-row"><button class="hear sm" id="u2ExP" aria-label="Hear it">🔊</button><div style="flex:1">“${esc(q.ex)}”</div></div></div>`,q);
  const M=$('#u2Mic'),T=$('#u2MicT'),say0=`Talk for about ${aim} seconds. Mistakes are fine.`;T.textContent=say0;setBtn('Check',true,()=>{});chkSoon();u2QuietBtn(q);turnHear(q);
  $('#u2Ex').onclick=()=>{$('#u2ExT').classList.remove('hide');$('#u2Ex').remove();q.peek=1;sayU(q.ex)};$('#u2ExP').onclick=()=>sayU(q.ex);
  const end=(res,k,a,b)=>{q.res=res;LS.done++;M.remove();T.remove();['u2Quiet','u2Ex','u2ExT'].forEach(i=>{const e=document.getElementById(i);e&&e.remove()});foot(k,a,b);u2Go()};
  u2Talk(q,M,T,{max,silence:3500,onEnd:async(h,r)=>{if(!h)return u2NoHear(q,T);addSpeak(r.sec);
   if(r.w<need&&!q.short){q.short=1;T.textContent=say0;return foot('note','Say a bit more',`You said ${r.w} words. Use the ideas above and try again.`)}
   q.said=h;q.one=r;M.disabled=true;T.textContent='Lumbli is listening to your English…';setBtn('Checking…',true,()=>{});const c=await banCheck(q,h);if(!LS||LS.q[LS.i]!==q||!M.isConnected)return;M.disabled=false;
   if(!c)return end(.75,'note','You said it!','I could not check it right now. Next, say it again.');
   const ms=c.missed||[],list=ms.map(i=>`<b>${esc(q.pts[i])}</b>`).join('<br>');if(c.missed)turnTicks(ms);q.missed=ms;
   if(ms.length||!c.on_task){const all=ms.length===q.pts.length||(!ms.length&&!c.on_task),also=c.ok?'':`<br>Also: ${esc(c.why)}`;
    if(!q.retry){q.retry=1;sfx.bad();T.textContent='Tap the mic and say it all again.';setBtn('Check',true,()=>{});$('#lBody').scrollTop=0;return foot('note',all?'Talk about the ideas on the list':ms.length===1?'Almost! You missed one thing':`Almost! You missed ${ms.length} things`,(list||'Use the ideas above.')+also)}
    q.useEx=1;return end(.5,'note',ms.length?'You still missed something':'Let’s look at an example',(list?list+'<br>':'')+'Next, read an example with everything in it.')}
   /* the same words with commas, full stops and capital letters */const flat=x=>u2Can(x).replace(/ /g,'');q.nice=c.fixed&&flat(c.fixed)===flat(h)?c.fixed:null;
   if(c.ok){sfx.ok();return end(q.peek?.75:1,'ok','You said everything, and it is correct!','Next, say it once more, a little faster.')}
   u2FixCard(q,h,c);q.why=c.why;$('#fixWrong').onclick=()=>{u2FixUndo(q);q.said=q.one=null;turnTicks(null);foot('');T.textContent=say0;setBtn('Check',true,()=>{});M.classList.remove('hide');$('#lBody').scrollTop=0};q.res=.75;LS.done++;M.classList.add('hide');T.textContent='';foot('note','Good talking! One thing to fix','Read the better version. Next, you say it again.');setBtn('Continue',false,u2Adv)}});return true}
 if(q.t==='again'){const f=q.from,own=!f.useEx&&f.said,better=own?(f.fix||f.nice||f.said):f.ex,one=own?f.one:null;
  B.innerHTML=btyW(`<p class="lq">Say it again, a little faster</p><p class="small muted" style="margin:0 0 8px">${esc(q.sit)}</p><div class="nph" style="text-align:left"><small>${!own?'An example with everything in it':f.fix?'Your words, corrected':'Your words'}</small><p style="font-size:19px"><span>“${esc(better)}”</span></p><button class="ghost sm agh" id="agH">🔊 Hear it</button></div>${micH}<div id="agR"></div>`,q);
  const M=$('#u2Mic'),T=$('#u2MicT');T.textContent='Read it once. Then look up and say it. It can be a little different.';$('#agH').onclick=()=>own?sayOwn(better):sayU(better);setBtn('Check',true,()=>{});u2QuietBtn(q);
  u2Talk(q,M,T,{max:turnT()[2],silence:2600,onEnd:(h,r)=>{if(!h)return u2NoHear(q,T);addSpeak(r.sec);const base=one?one.w:wcount(better);
   if(r.w<base*.6&&!q.short){q.short=1;T.textContent='Tap the mic and say all of it.';return foot('note','Say all of it',`You said ${r.w} words. The first time it was ${base}.`)}
   const a=wpm(one),b=wpm(r),up=a&&b>=a*1.05,bar=(n,v,m)=>`<div class="spb"><span>${n}</span><i><em style="width:${Math.max(8,Math.round(v/Math.max(1,m)*100))}%"></em></i><b>${v}</b></div>`;
   if(a)$('#agR').innerHTML=`<div class="card" style="margin-top:10px"><b>Words in a minute</b>${bar('First time',a,Math.max(a,b))}${bar('Now',b,Math.max(a,b))}</div>`;q.res=1;q.two=r;LS.done++;sfx.ok();M.remove();T.remove();['u2Quiet','u2Heard'].forEach(i=>{const e=document.getElementById(i);e&&e.remove()});
   foot('ok',up?'Faster!':'Well done!',up?'The second time is easier. That is how you get fluent.':'Clear is better than fast. Saying it twice helps you remember.');u2Go()}});return true}
 return u2RenderX0(q,B)};
