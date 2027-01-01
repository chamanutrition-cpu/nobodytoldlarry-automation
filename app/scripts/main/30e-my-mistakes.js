/* ---------- my mistakes come back: say the right sentence out loud, a few days apart, until it is yours ---------- */
const MXDAY=3,MXDONE=4; /* at most 3 a day, never on the day of the mistake; 4 good days in a row of practice = fixed */
let MX=null,mxOff=false;
function mxOk(m){const b=String(m.better||''),n=wcount(b);return n>=2&&n<=22&&!/[()=|]/.test(b)&&(m.type||'')!=='pronunciation'&&u2Can(m.said||'')!==u2Can(b)&&u2Can(b)!==''}
function mxAll(){const seen=new Set();return S.mistakes.slice().reverse().filter(m=>{if(!mxOk(m))return false;const k=u2Can(m.better);if(seen.has(k))return false;seen.add(k);return true})}
function mxDid(){const k=dkey();return S.mxToday&&S.mxToday.d===k?S.mxToday.n:0}
function mDue(){const k=dkey(),left=Math.max(0,MXDAY-mxDid());return mxAll().filter(m=>(m.box||0)<MXDONE&&(m.due||addDays(m.date||k,1))<=k).sort((a,b)=>(a.seen||0)-(b.seen||0)).slice(0,Math.min(left,rvRoom()))}
function mxNext(){if(WUP&&(WUP.mk||0)>=2)return null;return mDue()[0]||null}
const dueAll=()=>mDue().length+due().length;
/* which words changed, and did the learner fix them? */
function mxParts(m){const T=s=>String(s).split(/\s+/).filter(w=>u2Can(w)),flat=ws=>{const t=[],own=[];ws.forEach((w,k)=>u2Can(w).split(' ').forEach(x=>{t.push(x);own.push(k)}));return {t,own}},sw=T(m.said),bw=T(m.better),s=flat(sw),b=flat(bw),r=u2Ord(s.t,b.t);return {sw,bw,b,key:new Set(b.own.filter((k,i)=>!r.B[i])),gone:new Set(s.t.filter((x,i)=>!r.A[i])),bad:new Set(s.own.filter((k,i)=>!r.A[i]))}}
function mxCheck(m,heard){const P=mxParts(m),h=u2Can(heard).split(' ').filter(Boolean),r=u2Ord(P.b.t,h),miss=new Set(P.b.own.filter((k,i)=>!r.A[i])),old=h.filter((x,j)=>!r.B[j]&&P.gone.has(x)&&!P.b.t.includes(x)),ok=![...miss].some(k=>P.key.has(k))&&!old.length&&miss.size<=Math.floor(P.bw.length*.2);
 return {ok,old,html:P.bw.map((w,k)=>`<span class="${miss.has(k)?'r':'g'}">${esc(w)}</span>`).join(' ')}}
/* first time: your wrong sentence. Later: the right sentence with the hard words missing. */
function mxPrompt(m){const P=mxParts(m),gap=(m.box||0)>=1&&P.key.size>0&&P.key.size<=P.bw.length/2;if(!gap)return {top:'You said',tx:`“${esc(m.said)}”`,ask:'Say it the right way.'};let last=-9;return {top:'Finish your sentence',tx:P.bw.map((w,k)=>P.key.has(k)?'<u class="mxgap">'+'&nbsp;'.repeat(6)+'</u>'+(/[.,?!]$/.test(w)?w.slice(-1):''):esc(w)).join(' '),ask:'Say the whole sentence.'}}
function mxRate(m,good){const k=dkey();if(good){m.box=Math.min(MXDONE,(m.box||0)+1);m.due=addDays(k,GAP[m.box]||14);addXP(3,false)}else m.due=addDays(k,1);m.seen=Date.now();S.mxToday={d:k,n:mxDid()+1};S.revToday=S.revToday&&S.revToday.d===k?S.revToday:{d:k,n:0};S.revToday.n++;if(!dueAll())mark('review');save()}
function mxGo(){MX=null;if(WUP){WUP.mk=(WUP.mk||0)+1;const w=WUP;setTimeout(()=>{if(WUP===w){warmStep();if(WUP)renderWords()}},10)}else renderWords()}
function mxRender(m,n,total){const q=MX&&MX.m===m?MX:(MX={m,att:0,shown:false}),A=mxPrompt(m);
 $('#flash').insertAdjacentHTML('beforeend',`<div class="card mxc"><div class="pbar"><i style="width:${Math.round(n/Math.max(1,total)*100)}%"></i></div><p class="small muted center" style="margin:8px 0 0">${n+1} of ${total}</p><p class="mxh">Fix your own sentence</p><div class="mxq"><small>${A.top}</small><b>${A.tx}</b></div><p class="center" id="mxT">${A.ask}</p><div id="mxA"></div><button class="mic" id="mxMic" aria-label="Speak">🎙️</button><div class="mxf"><button class="linkbtn" id="mxShow">Show the answer</button><button class="linkbtn" id="mxSkip">Not now</button></div><button class="main wide hide" id="mxNext">Next</button><button class="linkbtn mxd" id="mxDel">I did not say this. Remove it</button></div>`);
 const T=$('#mxT'),M=$('#mxMic'),N=$('#mxNext'),R=()=>$('#mxA'),show=html=>{q.shown=true;R().innerHTML=`<div class="mxa"><small>Say it like this</small><div class="mxb"><b>${html||esc(m.better)}</b><button class="hear sm" data-say="${esc(m.better)}" aria-label="Hear it">🔊</button></div></div>`;const s=$('#mxShow');s&&s.remove()};
 const end=(good,msg)=>{u2Stop();mxRate(m,good);[M,$('.mxf'),$('#mxDel')].forEach(e=>e&&e.remove());T.innerHTML=typeof msg==='function'?msg():msg;N.classList.remove('hide');N.focus({preventScroll:true})};N.onclick=mxGo;
 const when=()=>m.box>=MXDONE?'<b class="mxok">Fixed! This sentence is yours now.</b>':`<b class="mxok">Yes, that is right!</b><br><span class="small muted">It comes back in ${GAP[m.box]===1?'1 day':GAP[m.box]+' days'}.</span>`;
 const fin=heard=>{if(!T.isConnected)return;M.classList.remove('rec');if(!heard){q.miss=(q.miss||0)+1;T.textContent='I could not hear you. Tap the mic and try again.';if(q.miss>1){show();self()}return}
  addSpeak(wcount(heard)/2.2);q.att++;const r=mxCheck(m,heard);
  if(r.ok&&!q.shown){sfx.ok();show(r.html);return end(true,when)}
  if(r.ok){sfx.ok();show(r.html);return end(false,'<b class="mxok">Now it is right!</b><br><span class="small muted">You will see it again tomorrow.</span>')}
  sfx.bad();if(q.att===1&&!q.shown){T.innerHTML=r.old.length?`Not yet. Something is still wrong near <b>“${esc(r.old[0])}”</b>. Try again.`:'Not yet. Try once more.';return}
  show(r.html);T.innerHTML='Listen, then say this sentence.';if(q.att>=3){N.textContent='Continue';N.classList.remove('hide');N.onclick=()=>{mxRate(m,false);mxGo()}}};
 const self=()=>{N.textContent='I said it';N.classList.remove('hide');N.onclick=()=>{mxRate(m,false);mxGo()}};
 M.onclick=()=>{if(u2rec){u2rec._end&&u2rec._end('stop');return}stopAll();const ok=u2Hear({max:20,silence:1800,onStart:()=>{M.classList.add('rec');T.textContent='Listening… tap the mic when you finish'},onEnd:fin});if(!ok){show();T.textContent='Say it out loud, then tap "I said it".';self()}};
 $('#mxShow').onclick=()=>{show();T.textContent='Listen, then say this sentence.';fallbackSay(m.better,.9)};
 $('#mxSkip').onclick=()=>{u2Stop();m.due=addDays(dkey(),1);m.seen=Date.now();save();mxGo()};
 $('#mxDel').onclick=()=>{u2Stop();const k=u2Can(m.better);S.mistakes=S.mistakes.filter(x=>u2Can(x.better||'')!==k);save();toast('Removed.');mxGo()}}
function mxTag(m){if(!mxOk(m))return '';const b=m.box||0;return `<span class="mxt ${b>=MXDONE?'ok':b?'mid':''}">${b>=MXDONE?'Fixed':b?'Practicing · '+b+' of '+MXDONE:'New'}</span>`}
function mxHead(){const a=mxAll(),f=a.filter(m=>(m.box||0)>=MXDONE).length,d=mDue().length;return a.length?`<div class="card mxs"><b>${f} of ${a.length} fixed</b><div class="pbar"><i style="width:${Math.round(f/a.length*100)}%"></i></div><p class="small muted" style="margin:8px 0 0">Say a sentence right on ${MXDONE} different days and it counts as fixed.</p>${d?`<button class="main wide" id="mxStart" style="margin-top:12px">Practice ${d} now</button>`:''}</div>`:''}
/* Lumbli hears about your last mistakes, so the next call gives you a chance to use the right words */
function mxForCall(){const l=mxAll().filter(m=>(m.box||0)<MXDONE).slice(0,3);return l.length?'APP: Mistakes this learner made before (wrong => right): '+l.map(m=>`"${String(m.said).slice(0,90)}" => "${String(m.better).slice(0,90)}"`).join('; ')+'. When it fits, ask a question that lets them use the right form. If they get it right, praise that exact thing in a few words. Do not read this list, and do not start the talk with it.':''}
addEventListener('hashchange',()=>{if(MX){u2Stop();MX=null}});
