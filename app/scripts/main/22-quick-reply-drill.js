/* ---------- Quick Reply drill ---------- */
function startQuick(again,prevAvg){const used=S.qrUsed||[];let pool=QB.map((x,i)=>i).filter(i=>!used.includes(i));if(pool.length<6){pool=QB.map((x,i)=>i);S.qrUsed=[]}
 const g=S.future,mine=g?shuffle(pool.filter(i=>QB[i][2]===g)).slice(0,3):[],pick=again||mine.concat(shuffle(pool.filter(i=>!mine.includes(i)&&(!QB[i][2]||QB[i][2]==='gen'||QB[i][2]===g||Math.random()<.35)))).slice(0,6);if(!again)S.qrUsed=(S.qrUsed||[]).concat(pick);save();
 LS={kind:'qr',qi:pick,round:again?2:1,prevAvg:prevAvg||0,q:pick.map(i=>({t:'quick',qq:QB[i][0],ans:QB[i][1]})),i:0,done:0,errs:0,t0:Date.now(),total:6,rts:[],words:0,passed:0};
 LS.q.forEach(q=>speechBlob(q.qq,true));
 $('#lesson').classList.remove('hide');document.body.style.overflow='hidden';renderQ()}
let qrT=null,qrStart=0;
function quickRender(q,B){clearInterval(qrT);q.rt=null;q.heard='';q.words=0;sel=null;
 B.innerHTML=`<p class="lq">Quick reply ⚡</p><p class="small muted" style="margin-top:-6px">Answer out loud in a full sentence. Start within 5 seconds — don't translate, just talk.</p>
 <div class="qrrow"><button class="bigplay2" id="qPlay" aria-label="Hear the question again">🔊</button><div class="qtimer" id="qTimer"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="none" stroke="#E4DEFF" stroke-width="7"/><circle id="qArc" cx="32" cy="32" r="28" fill="none" stroke="#10B981" stroke-width="7" stroke-linecap="round" stroke-dasharray="176 176" transform="rotate(-90 32 32)"/></svg><b id="qSec">5</b></div></div>
 <div class="lph hide" id="qTxt"><b>${esc(q.qq)}</b></div><button class="ghost sm" id="qShow" style="margin:0 auto 6px;display:block">Show the question</button>
 <button class="mic" id="lMic" disabled>🎙️</button><p class="center small muted" id="lMicT">Listen to the question…</p><div class="heardbox hide" id="qHeard"></div>`;
 const skip=document.createElement('button');skip.className='ghost wide';skip.style.marginTop='10px';skip.textContent="I can't speak now";skip.onclick=()=>{sel='skip';check()};B.appendChild(skip);
 setBtn('I answered ✓',true,check);
 $('#qShow').onclick=()=>{$('#qTxt').classList.remove('hide');$('#qShow').remove()};
 $('#qPlay').onclick=()=>(LS.u2?sayU:say)(q.qq,1);
 $('#lMic').onclick=()=>quickListen(q);
 setTimeout(async()=>{await (LS.u2?sayU:say)(q.qq,1);if(!LS||LS.q[LS.i]!==q)return;quickClock(q)},300)}
function quickClock(q){const m=$('#lMic');if(!m)return;m.disabled=false;m.classList.add('pulse');$('#lMicT').textContent='Tap the mic and answer now!';setBtn('I answered ✓',false,()=>{sel='self';check()});
 qrStart=performance.now();clearInterval(qrT);qrT=setInterval(()=>{const left=Math.max(0,5-(performance.now()-qrStart)/1000),a=$('#qArc'),s=$('#qSec');if(!a){clearInterval(qrT);return}
  a.setAttribute('stroke-dasharray',(left/5*176).toFixed(1)+' 176');a.setAttribute('stroke',left>2?'#10B981':left>0?'#F59E0B':'#EF4444');s.textContent=q.rt!=null?'✓':Math.ceil(left);
  if(left<=0&&q.rt==null){s.textContent='!';$('#lMicT').textContent=rec?'Keep going, finish your answer.':'Time is up — answer anyway, it still counts as practice.'}
  if(left<=0||q.rt!=null)clearInterval(qrT)},100)}
function quickListen(q){const SR=window.SpeechRecognition||window.webkitSpeechRecognition,m=$('#lMic'),T=$('#lMicT');
 if(rec){finishRec();return}
 m.classList.remove('pulse');
 if(!SR){T.textContent='Answer out loud, then tap "I answered".';sel='self';return}
 let heard='',done=false,t1=null,t2=null,sp0=0,sp1=0;rec=new SR();const r=rec;r.lang='en-US';r.interimResults=true;r.continuous=true;r.maxAlternatives=1;
 m.classList.add('rec');T.textContent='Listening… tap the mic when you finish';
 const end=()=>{if(done)return;done=true;setTimeout(spkReset,200);clearTimeout(t1);clearTimeout(t2);m.classList.remove('rec');if(r._x)return;if(rec===r)rec=null;try{r.stop()}catch(e){}
  if(heard){q.heard=heard;q.words=wcount(heard);addSpeak(Math.max(q.words/2.2,(sp1-sp0)/1000));sel='heard';check()}
  else{q.miss=(q.miss||0)+1;T.textContent=q.miss>1?'I could not hear you. That is OK — tap "I answered" to go on.':'I could not hear you. Tap the mic and try again.'}};
 finishRec=end;
 r.onresult=e=>{const now=performance.now();if(q.rt==null){q.rt=Math.max(0,(now-qrStart)/1000-0.4);sp0=now}sp1=now;heard=joinRes(e.results).trim();
  const hb=$('#qHeard');if(hb){hb.classList.remove('hide');hb.innerHTML='<span class="lbl">🎧 I heard</span>“'+esc(heard)+'”'}clearTimeout(t2);t2=setTimeout(end,2200)};
 r.onerror=end;r.onend=end;t1=setTimeout(end,20000);
 try{r.start()}catch(e){end()}}
function quickCheck(q){clearInterval(qrT);const a=q.ans.map(x=>`<div class="ph-row"><button class="hear sm" ${LS.u2?'data-u2':'data-say'}="${esc(x.replace(/…/g,''))}">🔊</button><div style="flex:1">${esc(x)}</div></div>`).join('');
 if(sel==='skip'){LS.errs++;foot('bad','Skipped','A natural answer:'+a);return}
 if(sel==='self'){LS.done++;sfx.ok();foot('ok','Marked as done','Not scored: the app did not hear you. A natural answer:'+a);return}
 const rt=q.rt==null?99:q.rt,fast=rt<=5,full=q.words>=4;LS.rts.push(rt);LS.words+=q.words;
 if(fast&&full){LS.done++;LS.passed++;sfx.ok();foot('ok',rt<=2?'Lightning fast! ⚡':'Nice and natural!',`Started in <b>${rt.toFixed(1)} s</b> · <b>${q.words}</b> words. Another way to say it:`+a)}
 else{LS.errs++;sfx.bad();foot('bad',!fast?'A bit slow — that\'s okay':'Try a longer answer',`${!fast?`You started after <b>${rt.toFixed(1)} s</b>. Aim for under 5 — start with "Well…" or "Hmm, let me think…" to buy time.`:`Only <b>${q.words}</b> word${q.words===1?'':'s'}. Add a reason or a detail: "…because…"`} Try one of these:`+a)}}
function finishQuick(){if(LS.u2&&LS.passed>=3)u2Done('qr');if(LS.passed>=3)uDone('qr');const n=LS.q.length,avg=LS.rts.length?LS.rts.filter(x=>x<99).reduce((a,b)=>a+b,0)/Math.max(1,LS.rts.filter(x=>x<99).length):0,xp=LS.passed*3+5;LS.fin=1;
 S.qr=S.qr||[];S.qr.push({d:dkey(),passed:LS.passed,n,avg:+avg.toFixed(1),words:LS.words});mark('quick');addXP(xp,false);save();sfx.win();confetti();$('#lPbar').style.width='100%';
 const prev=S.qr.length>1?S.qr[S.qr.length-2]:null,better=LS.round===2?(LS.prevAvg&&avg&&avg<LS.prevAvg):(prev&&prev.avg&&avg&&avg<prev.avg);
 $('#lBody').innerHTML=`<div class="fin pop"><div class="sq" style="${sq('trophy')}"></div><h1>${LS.round===2?'Round 2 done!':'Round done!'}</h1><p class="muted">${LS.round===2&&better?`Faster than Round 1: ${LS.prevAvg.toFixed(1)}s → ${avg.toFixed(1)}s 🚀`:better?'Faster than last time 🚀':'Fast answers build real fluency.'}</p>
 <div class="fstats"><div style="background:linear-gradient(135deg,#F5B700,#F59E0B)">TOTAL XP<b>+${xp}</b></div><div style="background:linear-gradient(135deg,#10B981,#059669)">ANSWERED<b>${LS.passed}/${n}</b></div><div style="background:linear-gradient(135deg,#6246EA,#8B5CF6)">AVG START<b>${avg?avg.toFixed(1)+'s':'–'}</b></div></div>
 <div class="card" style="text-align:left"><b>Tip</b><p class="small muted" style="margin:4px 0 0">Native speakers buy time with short fillers: "Well…", "Hmm, good question…", "Let me think…". Use them instead of staying silent.</p></div>${LS.round===1&&!LS.u2?`<button class="main wide" id="qr2" style="margin-top:6px;background:linear-gradient(135deg,#F97316,#F59E0B);box-shadow:0 6px 0 #C2410C">🔁 Round 2: same questions, answer better</button><p class="small muted center" style="margin:6px 0 0">Repeating the same task is one of the fastest ways to build fluency.</p>`:''}</div>`;
 const qi=LS.qi,pa=avg;if($('#qr2'))$('#qr2').onclick=()=>startQuick(qi,pa);
 foot('');setBtn('Continue',false,closeLesson)}

