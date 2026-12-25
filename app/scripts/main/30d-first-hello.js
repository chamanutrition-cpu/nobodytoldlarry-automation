/* ---------- first hello: a guided 2-minute call on day one. The time limit is also set on the server (210 seconds). ---------- */
const HELLO_AGENT='agent_0801mamdcwc7f0prx2sv62eq3j41',HELLO_SEC=120,HELLO_MAX=3;
const HELLOQ=[['What do you usually do on a normal day?','On a normal day, I…'],['Where do you need English the most?','I need English at…'],['What is the hardest moment for you?','It’s hard for me when…']];
function helloLeft(){return !S.hello&&(S.helloN||0)<HELLO_MAX}
function helloHtml(small){return `<div class="hpic" role="img" aria-label="Lumbli with a cup of coffee"></div><div class="hbody"><b>${small?'Your first chat with Lumbli':'Start here: say hello to Lumbli'}</b><p>A real talk in English. 2 minutes. Mistakes are welcome.</p><button class="main wide" data-hello="open">🎙 Say hello</button>${small?'':'<button class="linkbtn" data-hello="skip">Not now</button>'}</div>`}
function helloCard(){const V=$('#v-home');let c=$('#helloCard');if(!helloLeft()||S.helloSkip){c&&c.remove();return}if(!c){c=document.createElement('div');c.id='helloCard';c.className='card hcard';c.innerHTML=helloHtml();V.prepend(c)}}
function helloTalk(){const a=$('#todayCall');let c=$('#helloTalk');if(!helloLeft()){c&&c.remove();return}if(a&&!c){c=document.createElement('div');c.id='helloTalk';c.className='card hcard';c.innerHTML=helloHtml(1);a.before(c)}}
function helloOpen(){let s=$('#helloSh'),nb=0;if(s)s.remove();s=document.createElement('div');s.id='helloSh';s.className='sheet';s.setAttribute('role','dialog');s.setAttribute('aria-modal','true');s.setAttribute('aria-labelledby','helloT');
 s.innerHTML=`<div class="in"><div class="row" style="justify-content:space-between;flex-wrap:nowrap"><h2 id="helloT" style="margin:0">Lumbli will ask 3 easy questions</h2><button class="ghost" data-hello="close" aria-label="Close" style="min-height:44px;padding:8px 12px">✕</button></div><ol class="hqs">${HELLOQ.map(q=>`<li><b>${esc(q[0])}</b><span>You can start with: “${esc(q[1])}”</span></li>`).join('')}</ol><p class="small" style="margin:16px 0 0"><b>How nervous do you feel right now?</b> <span class="muted">(optional)</span></p>${nervHtml('helloNerv')}<p class="small muted center" style="margin:14px 0 0">Your phone will ask to use the microphone. Tap Allow.</p><button class="main wide" id="helloGo" style="margin-top:12px">Start my 2-minute talk</button></div>`;
 document.body.appendChild(s);s.onclick=e=>{if(e.target===s)s.remove()};nervWire('helloNerv',n=>{nb=n});
 $('#helloGo').onclick=()=>{s.remove();S.helloN=(S.helloN||0)+1;save();startCall('sam',{first:1,title:'First hello',nb})};$('#helloGo').focus()}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-hello]');if(!b)return;const k=b.dataset.hello;if(k==='open')helloOpen();else if(k==='close')$('#helloSh').remove();else{S.helloSkip=1;save();helloCard();toast('You can find it in Talk any time.',3500)}});
/* time limit on the phone: a quiet warning, then stop */
function helloClock(me){const live=()=>call===me&&!me.done&&conv,at=(s,f)=>setTimeout(()=>{if(live())f()},s*1000);
 me.clock=[at(HELLO_SEC-22,()=>{if(!me.closing)try{conv.sendContextualUpdate('APP: Almost. About 20 seconds are left. After the next answer, end the talk.')}catch(e){}}),
  at(HELLO_SEC+8,()=>{if(me.closing)return;me.sent='APP: Time is up. End now.';try{conv.sendUserMessage(me.sent)}catch(e){}}),
  at(HELLO_SEC+60,()=>autoEnd(me))]}
function helloTime(me){const l=Math.max(0,HELLO_SEC-Math.floor((Date.now()-me.t0)/1000));return l?Math.floor(l/60)+':'+String(l%60).padStart(2,'0')+' left':'Finishing…'}
function helloFinish(me,mins){(me.clock||[]).forEach(clearTimeout);if(mins>=.6&&(me.words||0)>=5){S.hello=dkey();const t=String(val(me.notes,'topic')||'').trim();if(t&&!/^everyday conversation$/i.test(t))S.need=t.slice(0,80)}save()}
function helloDone(me,r,mins){const fx=(r&&r.fx||[]).slice(0,3),ok=!!S.hello,ph=r&&r.ph[0];
 $('#doneBody').innerHTML=`<div class="dhero pop">${bantySvg(110,ok?'party':'happy')}<h2>${ok?'You did it!':'Good start!'}</h2><p class="muted">${ok?'You had a real conversation in English.':'That was short. You can try again any time.'}</p></div>
 ${me.words?`<div class="card hwords"><b>${me.words} words</b><span>That is how much English you just said.</span></div>`:''}
 ${fx.length?`<h3 style="margin-top:18px">Say it like this next time</h3>${fx.map(m=>fixCard(m)).join('')}`:ok&&r?'<div class="card">Lumbli heard no clear mistakes in this talk.</div>':''}
 ${ph?`<div class="card"><h3>A phrase for you</h3><div class="ph-row"><button class="hear sm" data-say="${esc(ph.p)}" aria-label="Hear it">🔊</button><div style="flex:1"><b>${esc(ph.p)}</b><div class="small muted">${esc(ph.m||'')}</div></div></div></div>`:''}
 ${S.need?`<div class="card"><b>Lumbli will remember where you need English most:</b><br>${esc(S.need.charAt(0).toUpperCase()+S.need.slice(1))}</div>`:''}
 <div class="card" id="dNerve"><b>How nervous do you feel now?</b>${me.opt.nb?`<span class="small muted"> · before the talk: ${me.opt.nb}/5</span>`:''}${nervHtml('dNerv')}<p class="small muted" id="dNerveMsg" style="margin:4px 0 0"></p></div>`}
