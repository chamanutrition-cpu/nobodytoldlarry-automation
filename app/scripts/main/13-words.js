/* ---------- words ---------- */
const GAP=[0,1,3,7,14,30,60];let wTab='rev';
let WUP=null;
function warmThen(fn){const k=dkey(),q=mDue().slice(0,2).concat(due());if(S.warmDay===k||!q.length){S.warmDay=k;save();return fn()}
 WUP={n:Math.min(5,q.length),k:0,fn};wTab='rev';if(tabNow()==='#words')renderWords();else setTab('#words')}
function warmStep(){if(!WUP)return;WUP.k++;if(WUP.k>=WUP.n||!(mxNext()||due().length)){S.warmDay=dkey();save();const f=WUP.fn;WUP=null;
 toast('Warm-up done. Now your lesson.',2500);setTab('#home');setTimeout(f,450)}}
window.__warm=()=>WUP;

function addWord(w,g){w=wkey(w);if(w.length<3)return;const x=S.words.find(o=>o.w===w);if(x){x.n=(x.n||1)+1;if(g&&!x.g)x.g=g}else S.words.push({w,g,n:1});S.words=S.words.slice(-300)}
$$('#wTabs button').forEach(b=>b.onclick=()=>{wTab=b.dataset.t;renderWords()});
const FTYPE={grammar:'grammar',vocabulary:'word choice',pronunciation:'pronunciation',naturalness:'sounding natural',articles:'a / the',article:'a / the','plural/singular':'plural forms',prepositions:'in / on / at',tense:'verb tenses',other:'other'};
const ftype=t=>FTYPE[(t||'').toLowerCase()]||(t||'other');
function dayLabel(k){const t=dkey();if(k===t)return 'Today';if(k===addDays(t,-1))return 'Yesterday';try{return new Date(k+'T12:00').toLocaleDateString('en-CA',{weekday:'long',month:'short',day:'numeric'})}catch(e){return k}}
function fixCard(m,tag){return `<div class="fix">${tag===true?mxTag(m):''}<span class="lbl">You said</span><div class="said">${esc(m.said)}</div><div class="better"><div><span class="lbl ok">Say it like this</span><b>${esc(m.better)}</b></div><button class="hear sm" data-say="${esc(m.better)}" aria-label="Hear it">🔊</button></div></div>`}
function renderWords(){$$('#wTabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===wTab));$$('#v-words [data-w]').forEach(p=>p.classList.toggle('hide',p.dataset.w!==wTab));
 const q=due(),mx=mxNext(),p=mx?null:q[0],k0=dkey(),doneN=S.revToday&&S.revToday.d===k0?S.revToday.n:0,total=doneN+dueAll();if(!mx)MX=null;$('#v-words').classList.toggle('busy',wTab==='rev'&&!!(mx||p));
 const wb=WUP&&(p||mx)?`<div class="warmb"><b>Warm-up · ${WUP.k+1} of ${WUP.n}</b><span>A quick review first, then your lesson.</span></div>`:'';
 $('#flash').innerHTML=wb+(mx?'':!p?`<div class="card center pop" style="padding:30px 18px"><div style="font-size:56px">${S.phrases.length?'🎉':'💬'}</div><h2>${S.phrases.length?(doneN?'Practice done!':'All caught up'):'No phrases yet'}</h2><p class="muted">${S.phrases.length?(doneN?'You practiced '+doneN+' card'+(doneN===1?'':'s')+' today. That is enough: your brain keeps them better with a night of sleep.':'Nothing to practice right now. New phrases and mistakes come back the next day.'):'Talk to Lumbli. When you say "wrap up", your new phrases land here.'}</p><a class="btn main wide" href="#talk" style="margin-top:8px">Talk to Lumbli</a>${doneN&&dueEvery().length?'<button class="linkbtn wide" id="rvMore">Practice 5 more</button>':''}</div>`:
  `<div class="card"><div class="pbar"><i style="width:${Math.round(doneN/Math.max(1,total)*100)}%"></i></div><p class="small muted center" style="margin:8px 0 0">${doneN+1} of ${total}</p>
  <div class="fcard pop" id="fCard"><div class="ph">${esc(p.p)}</div><button class="hear" id="fHear" aria-label="Hear it">🔊</button><div id="fBack" class="hide">${p.m?`<p class="mean">${esc(p.m)}</p>`:''}${p.ex?`<p class="ex">"${esc(p.ex)}"</p>`:''}</div></div>
  <p class="small muted center" id="fHint">Say it out loud. Do you know what it means?</p>
  <button class="main wide" id="fShow">Show answer</button><div class="grade2 hide" id="fGrade"><button class="again" id="gA">Not yet</button><button class="got" id="gG">I knew it ✓</button></div></div>`);
 if(mx)mxRender(mx,doneN,total);if($('#rvMore'))$('#rvMore').onclick=()=>{const k=dkey();S.rvMore={d:k,n:(S.rvMore&&S.rvMore.d===k?S.rvMore.n:0)+5};save();renderWords()};
 if(p){$('#fHear').onclick=async()=>{stopAll();let ok=await fallbackSay(p.p,0.9);if(ok&&p.ex&&anorm(p.ex)!==anorm(p.p))ok=await fallbackSay(p.ex,0.9);if(!ok)toast('Could not play the phrase. Check your internet and the volume, then tap again.')};
  $('#fShow').onclick=()=>{$('#fBack').classList.remove('hide');$('#fHint').classList.add('hide');$('#fShow').classList.add('hide');$('#fGrade').classList.remove('hide')};
  const k=dkey(),gr=g=>{p.box=g==='A'?0:Math.min(6,(p.box||0)+1);p.due=g==='A'?k:addDays(k,Math.max(1,GAP[p.box]));p.seen=Date.now();S.revToday=S.revToday&&S.revToday.d===k?S.revToday:{d:k,n:0};if(g!=='A'){S.revToday.n++;addXP(2,false)}if(!dueAll())mark('review');save();
   if(WUP){const w=WUP;setTimeout(()=>{if(WUP===w)warmStep()},g!=='A'?560:10)}if(g!=='A'){$('#fCard').classList.add('ok');$('#fGrade').innerHTML='<p class="center" style="grid-column:1/-1;font:700 18px Bricolage Grotesque,system-ui,sans-serif;color:var(--green);margin:12px 0">Nice! ✓</p>';setTimeout(renderWords,550)}else renderWords()};
  $('#gA').onclick=()=>gr('A');$('#gG').onclick=()=>gr('G')}
 renderPList();
 const ws=[...S.words].sort((a,b)=>(!!b.g-!!a.g)||(b.n||1)-(a.n||1)).slice(0,80),talkW=ws.filter(w=>w.g),readW=ws.filter(w=>!w.g),chips=l=>l.map(w=>`<button class="chip" data-w="${esc(w.w)}">🔊 ${esc(w.w)}${w.g?' <span class="muted">· '+esc(w.g)+'</span>':''}</button>`).join('');
 $('#wordBank').innerHTML=ws.length?(talkW.length?`<p class="dayh" style="margin:8px 0 4px">From your talks</p>${chips(talkW)}`:'')+(readW.length?`<p class="dayh" style="margin:14px 0 4px">From reading</p>${chips(readW)}`:''):'<p class="muted small">Words you mispronounce in talks, and words you tap while reading, appear here.</p>';
 const types={};S.mistakes.forEach(m=>{const t=(m.type||'other').toLowerCase();if(t!=='other')types[t]=(types[t]||0)+1});const top=Object.entries(types).sort((a,b)=>b[1]-a[1])[0];
 $('#mistTip').innerHTML=mxHead()+(top&&top[1]>=3?`<div class="card row" style="flex-wrap:nowrap;margin-top:14px"><div style="flex:1">💡 Your most common fix is <b>${esc(ftype(top[0]))}</b> (${top[1]} times).</div><button class="main" style="min-height:44px;padding:8px 14px" id="mLesson">3-min lesson</button></div>`:'');if($('#mxStart'))$('#mxStart').onclick=()=>{wTab='rev';renderWords();scrollTo(0,0)};
 if($('#mLesson'))$('#mLesson').onclick=()=>openSheet('sam','Mini-lesson','Fix my mistakes: '+top[0]);
 const groups=[];S.mistakes.slice(-60).reverse().forEach(m=>{const g=groups[groups.length-1];if(g&&g.d===m.date)g.l.push(m);else groups.push({d:m.date,l:[m]})});
 $('#mistList').innerHTML=groups.length?groups.map(g=>`<p class="dayh">${esc(dayLabel(g.d))}</p>`+g.l.map(m=>fixCard(m,true)).join('')).join(''):'<div class="card center"><div style="font-size:44px">✏️</div><p class="muted">Your fixes from lessons and talks appear here.</p></div>'}
document.addEventListener('click',e=>{const b=e.target.closest('[data-say]');if(b)fallbackSay(b.dataset.say,0.9).then(ok=>{if(!ok)toast('Could not play it. Check your internet and the volume.')})});
$('#wordBank').addEventListener('click',e=>{const c=e.target.closest('[data-w]');if(c)sayWord(c.dataset.w)});
function renderPList(){const f=$('#pSearch').value.toLowerCase();$('#pCount').textContent=S.phrases.length?'· '+S.phrases.length:'';
 $('#pList').innerHTML=S.phrases.filter(p=>!f||(p.p+p.m).toLowerCase().includes(f)).slice().reverse().map(p=>`<div class="li"><button class="hear sm" data-say="${esc(p.p+(p.ex?'. '+p.ex:''))}" aria-label="Hear it">🔊</button><div style="flex:1"><b>${esc(p.p)}</b><div class="small muted">${esc(p.m||'')}</div></div><button class="ghost" data-del="${esc(p.id)}" aria-label="Delete" style="min-height:40px;padding:6px 10px;color:var(--muted)">✕</button></div>`).join('')||'<p class="muted small">No phrases yet.</p>';
 $$('#pList [data-del]').forEach(b=>b.onclick=()=>{const x=S.phrases.find(p=>p.id===b.dataset.del);if(x&&!confirmDel(x))return;S.phrases=S.phrases.filter(p=>p.id!==b.dataset.del);save();renderPList()})}
function confirmDel(x){const b=document.querySelector(`[data-del="${x.id}"]`);if(b&&b.dataset.sure)return true;if(b){b.dataset.sure=1;b.textContent='Delete?';b.style.color='var(--red)';setTimeout(()=>{if(b.isConnected){delete b.dataset.sure;b.textContent='✕';b.style.color='var(--muted)'}},3000)}return false}
$('#addTgl').onclick=()=>{$('#addForm').classList.toggle('hide');if(!$('#addForm').classList.contains('hide'))$('#fP').focus()};
$('#pSearch').oninput=renderPList;
$('#addForm').onsubmit=e=>{e.preventDefault();const p=$('#fP').value.trim();if(!p)return;S.phrases.push({id:Math.random().toString(36).slice(2),p,m:$('#fM').value.trim(),ex:$('#fE').value.trim(),box:0,due:dkey(),src:'Me'});['#fP','#fM','#fE'].forEach(s=>$(s).value='');save();$('#addForm').classList.add('hide');toast('Saved. It will come up in Practice.');renderPList()};

