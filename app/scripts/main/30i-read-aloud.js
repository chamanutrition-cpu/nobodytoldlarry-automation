/* ---------- read a story aloud: no time pressure. It waits for the reader, listens again when the phone stops listening, and never judges words that were not read yet ---------- */
const READW=100;/* longer stories: read about this many words aloud */
function u2ReadPart(t){if(wcount(t)<=READW+20)return {text:t,k:sentences(t).length};const ss=sentences(t);let k=0,n=0;while(k<ss.length&&n<READW-15)n+=wcount(ss[k++]);return {text:ss.slice(0,k).join('').trim(),k,part:1}}
const u2Story0=u2Story;u2Story=function(){const q=[];U2.story.forEach((P,n)=>{const r=u2ReadPart(P.read);q.push({t:'pass',n});P.q.forEach(x=>q.push({t:'sq',q:x.q,o:x.o}));q.push({t:'read',text:r.text,n,k:r.k,part:r.part})});u2Open('u2s',q)};
/* names and spelled-out letters are not judged: phones write names in many ways */
function readNames(t){const s=new Set();String(t).replace(/[a-z,;]\s+["“]?([A-Z][a-z]+)/g,(m,w)=>{s.add(w.toLowerCase())});return s}
/* how far the reader is. A story repeats itself ("I can see your ear" can come twice), so take the EARLIEST place that explains the words: moving on must be paid for with enough new words */
function readPlace(a,b){let row=new Uint16Array(a.length+1);for(const w of b){const nx=new Uint16Array(a.length+1);for(let k=1;k<=a.length;k++)nx[k]=a[k-1]===w?row[k-1]+1:Math.max(row[k],nx[k-1]);row=nx}let best=0,at=0;for(let k=1;k<=a.length;k++){const v=row[k]-.4*k;if(v>best+1e-9){best=v;at=k}}return at}
/* the phone missed the very last words, but the reader stopped */
function readNear(r,heard,why){return r.upto+1>=r.W.length*(why==='stop'?.75:.85)||why==='stop'&&wcount(heard)>=r.W.length*.8}
function readScore(txt,heard,all){const names=readNames(txt),W=txt.split(/\s+/).filter(w=>/[a-z0-9]/i.test(w)),a=[],own=[];W.forEach((w,k)=>u2Can(w).split(' ').filter(Boolean).forEach(x=>{a.push(x);own.push(k)}));
 const b=u2Can(heard).split(' ').filter(Boolean),at=all?a.length:readPlace(a,b),r=u2Ord(a.slice(0,at),b),bad=new Set(own.filter((k,i)=>!r.A[i])),bare=w=>w.replace(/^[^a-z0-9]+|[^a-z0-9]+$/gi,''),free=w=>{const b=bare(w);return names.has(b.toLowerCase().replace(/['’]s$/,''))||/^([A-Z]-)+[A-Z]$/.test(b)};
 const hit=W.map((w,k)=>!bad.has(k));const upto=at?own[at-1]:-1;
 const J=W.map((w,k)=>k).filter(k=>!free(W[k])),ok=J.filter(k=>hit[k]).length;
 return {W,hit,upto,free,tot:J.length,ok,s:ok/Math.max(1,J.length),end:upto>=W.length-1-Math.max(2,Math.round(W.length*.03)),last:upto>=W.length-1,miss:[...new Set(J.filter(k=>!hit[k]).map(k=>bare(W[k])))]}}
/* keep listening for a long text: when the phone ends the session, start again and keep the words */
function hearLong({pre='',onText,onEnd,onStart,done,silence=9000,max=300}){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR)return false;u2Stop();
 let kept=pre,now='',over=false,t1,t2,fast=0,cur=null;const all=()=>(kept+' '+now).trim(),h={abort(){over=true;clearTimeout(t1);clearTimeout(t2);try{cur&&cur.abort()}catch(e){}}};
 const end=why=>{if(over)return;over=true;clearTimeout(t1);clearTimeout(t2);if(u2rec===h)u2rec=null;try{cur&&cur.stop()}catch(e){}setTimeout(spkReset,200);if(!h._x)onEnd(all(),why)};h._end=end;
 const wait=ms=>{clearTimeout(t2);t2=setTimeout(()=>end('silence'),ms)};
 const open=()=>{const r=new SR(),t0=Date.now();let shut=0;cur=r;r.lang='en-US';r.interimResults=true;r.continuous=true;r.maxAlternatives=1;
  r.onresult=e=>{if(over||cur!==r)return;now=joinRes(e.results);const t=all();onText&&onText(t);wait(done&&done(t)?2500:silence)};
  const again=why=>{if(over||shut++||cur!==r)return;kept=all();now='';fast=Date.now()-t0<700?fast+1:0;if(why==='no'||fast>4)return end('cut');setTimeout(()=>{if(over)return;try{open()}catch(e){end('cut')}},120)};
  r.onerror=e=>{const k=(e&&e.error)||'';if(/not-allowed|service|audio-capture/.test(k))again('no')};r.onend=()=>again();r.onstart=()=>{MIC.ok=true};r.start()};
 u2rec=h;aSess('play-and-record');t1=setTimeout(()=>end('max'),max*1000);wait(MIC.ok?20000:60000);
 try{open();onStart&&onStart()}catch(e){end('cut')}return true}
/* the recorded voice of the story, sentence by sentence */
async function readPlay(q,on){const P=U2.story[q.n],tok=++u2tok,ss=sentences(P.text).slice(0,q.k),v=PACKV['p'+P.n]||await pack('p'+P.n),pk=P.h&&v._h&&v._h!==P.h?{}:v;on(true);for(let i=0;i<ss.length;i++){if(tok!==u2tok)return;const b=pk['p'+P.n+'s'+i];if(b)await playData(b,LVRATE(1));else await fallbackSay(ss[i],LVRATE(1))}if(tok===u2tok)on(false)}
window.u2Story=u2Story;
const u2RenderX1=u2RenderX;
u2RenderX=function(q,B){if(q.t!=='read'||q.n==null)return u2RenderX1(q,B);
 pack('p'+U2.story[q.n].n);
 B.innerHTML=btyW(`<p class="lq">${q.part?'Read this part aloud':'Read the story aloud'} 📖</p><p class="small muted" style="margin:-6px 0 10px">Take your time. The words turn green when I hear them.</p><button class="ghost sm" id="rdH">🔊 Hear it first</button><div class="rdtx" id="u2Tx"></div><button class="mic hide" id="u2Mic" aria-label="Start or stop recording">🎙️</button><p class="center small muted" id="u2MicT"></p>`,q);
 const M=$('#u2Mic'),T=$('#u2MicT'),X=$('#u2Tx'),H=$('#rdH'),body=$('#lBody');let playing=false;const start=t=>setBtn(t||'Start reading',false,()=>M.click());start();u2QuietBtn(q);u2Later(q,B);
 const paint=(r,final)=>{X.innerHTML=q.text.split(/(\s+)/).reduce((o,w)=>{if(!/[a-z0-9]/i.test(w)){o.h+=esc(w).replace(/\n+/g,'<br><br>');return o}const k=o.k++,c=!r?'':r.hit[k]||(r.free(w)&&k<=r.upto)?'g':final&&!r.free(w)?'r':'';o.h+=`<span class="${c}"${r&&k===r.upto?' id="rdAt"':''}>${esc(w)}</span>`;return o},{h:'',k:0}).h};paint(null);
 const lab=on=>{playing=on;if(H.isConnected)H.textContent=on?'Stop':'🔊 Hear it first'};
 H.onclick=()=>{if(u2rec)return;if(playing){u2Quiet();return lab(false)}readPlay(q,lab)};
 const go=()=>{const rec=$$('#lBody > .ghost.wide');rec.forEach(e=>e.remove())};
 const fin=(heard,why)=>{M.classList.remove('rec');H.disabled=false;if(!heard){q.miss=(q.miss||0)+1;start('Try again');T.textContent='';foot('note','I could not hear you','Hold the phone a little closer and try again.');if(q.miss>1)setBtn('I said it ✓',false,()=>{q.res=.5;LS.done++;foot('ok','Marked as done','Not scored: the app did not hear you.');u2Go()});return}
  let r=readScore(q.text,heard);if(!r.end&&readNear(r,heard,why))r=readScore(q.text,heard,true);
  /* not at the end yet: do not judge, keep the place */
  if(!r.end){q.pre=heard;paint(r);const nx=r.W.slice(r.upto+1,r.upto+5).join(' ');T.textContent='';foot('note','You are not finished yet',`Go on from: <b>“${esc(nx)}…”</b> <button class="linkbtn" id="rdStop">Stop here</button>`);start('Go on reading');$('#rdStop').onclick=()=>{q.res=.5;LS.done++;addSpeak(wcount(heard)/2.2);u2Adv()};const a=$('#rdAt');a&&a.scrollIntoView({block:'center',behavior:'smooth'});return}
  q.pre='';q.att=(q.att||0)+1;addSpeak(wcount(heard)/2.2);paint(r,true);const lost=r.miss.slice(0,4).map(w=>`<b>“${esc(w)}”</b>`).join(', ');
  if(r.s>=.85){q.res=q.att>1?.75:1;LS.done++;sfx.ok();go();M.remove();T.remove();foot('ok','Well read!',r.miss.length?`I did not hear: ${lost}`:'Every word was clear.');return u2Go()}
  if(r.s>=.6){M.classList.remove('hide');T.textContent='Tap the mic to read it again, or go on.';foot('note','Good reading! Some words were not clear',lost);return setBtn('Continue',false,()=>{q.res=.5;LS.done++;u2Adv()})}
  sfx.bad();T.textContent='';start('Read it again');foot('note','Let’s try again',`I heard <b>${r.ok}</b> of <b>${r.tot}</b> words.`);if(q.att>=2)setBtn('Continue anyway',false,()=>{q.res=.25;LS.done++;u2Adv()})};
 M.onclick=()=>{if(u2rec){u2rec._end&&u2rec._end('stop');return}u2Quiet();lab(false);foot('');
  const ok=hearLong({pre:q.pre||'',done:t=>readScore(q.text,t).last,onStart:()=>{M.classList.add('hide');H.disabled=true;T.textContent='🎙 I am listening. Take your time.';setBtn('I finished',false,()=>u2rec&&u2rec._end('stop'));if(!q.pre){paint(null);body.scrollTop=0}},
   onText:t=>{if(!X.isConnected)return;paint(readScore(q.text,t));const a=$('#rdAt');if(a){const y=a.getBoundingClientRect(),b=body.getBoundingClientRect();if(y.top>b.top+b.height*.6)body.scrollBy({top:y.top-b.top-b.height*.3,behavior:'smooth'})}},onEnd:fin});
  if(!ok){T.textContent='Read it out loud, then tap "I said it".';setBtn('I said it ✓',false,()=>{q.res=.5;LS.done++;foot('ok','Marked as done','');u2Go()})}};
 return true};
