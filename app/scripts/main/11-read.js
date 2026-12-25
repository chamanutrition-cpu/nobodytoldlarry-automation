/* ---------- read ---------- */
let cur=null,sIdx=0,rRate=1,reading=false;
const sentences=t=>t.match(/[^.!?]+[.!?]+["”]?\s*/g)||[t];
const allP=()=>PASSAGES.concat(u2Lib(),S.custom||[]);
function renderPlist(){$('#plist').innerHTML=allP().map((p,i)=>{const best=S.reads.filter(r=>r.n===p.n).map(r=>r.wpm);return `<button class="pitem ${best.length?'done':''}" data-i="${i}"><span class="n">${typeof p.n==='number'?p.n:'★'}</span><span><b style="font-family:Bricolage Grotesque,system-ui,sans-serif">${esc(p.title)}</b><br><span class="small muted">${esc(p.level)}${best.length?' · best '+Math.max(...best)+' wpm':''}</span></span><span class="pill">${esc(p.level)}</span></button>`}).join('');
 $$('#plist .pitem').forEach(b=>b.onclick=()=>openReader(allP()[+b.dataset.i]))}
function openReader(p){cur=p;sIdx=0;$('#rCmp').innerHTML='';$('#rRec').classList.remove('hide');$('#readList').classList.add('hide');$('#reader').classList.remove('hide');$('#rTitle').textContent=p.title;$('#rLevel').textContent=p.level;
 if(typeof p.n==='number'){pack('p'+p.n);pack('w'+p.n)}
 $('#rText').innerHTML=sentences(p.text).map((s,i)=>`<span class="s" data-s="${i}">`+s.split(/(\s+)/).map(w=>/\S/.test(w)?`<span class="w">${esc(w)}</span>`:w).join('')+'</span>').join('');
 $('#rSay').textContent=typeof p.n==='number'?`"Reading, passage ${p.n}"`:'"Reading coach"';$('#copyBox').classList.toggle('hide',typeof p.n==='number');
 $('#rHard').innerHTML=(p.hard||[]).map(h=>`<button class="chip" data-w="${esc(h)}">🔊 ${esc(h)}</button>`).join('')||'<p class="muted small">None listed.</p>';
 $('#tOut').textContent='';$('#dOut').textContent='';resetTimer();setPlayIcon(false);window.scrollTo(0,0)}
$('#rCopy').onclick=async()=>{try{await navigator.clipboard.writeText(cur.text);toast('Copied. Paste it in the message box on Lumbli\'s page.')}catch(e){toast('Copy did not work. Press and hold the text to copy it.')}};
function readerCmp(i){const ss=sentences(cur.text);i=Math.max(0,Math.min(ss.length-1,i));sIdx=i;hl(i);const t=ss[i].trim();
 $('#rCmp').innerHTML=`<div class="card" style="margin-top:12px"><div class="row" style="justify-content:space-between;flex-wrap:nowrap"><b>Record &amp; compare</b><span class="small muted">Sentence ${i+1} of ${ss.length}</span></div><p style="font-size:18px;line-height:1.5;margin:8px 0">${esc(t)}</p><div class="row" style="gap:8px;margin-bottom:8px"><button class="ghost sm" id="rcP" ${i?'':'disabled'}>‹ Previous</button><button class="ghost sm" id="rcN" ${i<ss.length-1?'':'disabled'}>Next ›</button><button class="ghost sm" id="rcX" style="margin-left:auto">Close</button></div>${cmpHtml('cmpR','Native vs you')}</div>`;
 cmpWire('cmpR',()=>typeof cur.n==='number'?play('p'+cur.n,'p'+cur.n+'s'+i,t,1):fallbackSay(t,1),()=>{uDone('read');mark('readrec')});
 $('#rcP').onclick=()=>readerCmp(i-1);$('#rcN').onclick=()=>readerCmp(i+1);$('#rcX').onclick=()=>{stopVoice();$('#rCmp').innerHTML='';$('#rRec').classList.remove('hide')};$('#rRec').classList.add('hide');
 $('#rCmp').scrollIntoView({behavior:'smooth',block:'center'})}
$('#rRec').onclick=()=>{stopReading();readerCmp(sIdx||0)};
$('#rBack').onclick=()=>{stopReading();stopVoice();$('#rCmp').innerHTML='';$('#reader').classList.add('hide');$('#readList').classList.remove('hide');renderPlist()};
$('#rText').addEventListener('click',e=>{const w=e.target.closest('.w');if(!w)return;stopReading();const k=wkey(w.textContent);if(!k)return;w.classList.add('lit');setTimeout(()=>w.classList.remove('lit'),700);
 const pop=$('#wpop');pop.textContent='🔊 '+k+' — saved to Words';pop.classList.remove('hide');clearTimeout(pop._t);pop._t=setTimeout(()=>pop.classList.add('hide'),1800);sayWord(k);addWord(k,'');save()});
$('#rHard').addEventListener('click',e=>{const c=e.target.closest('[data-w]');if(c){sayWord(c.dataset.w);addWord(c.dataset.w,'');save()}});
function setPlayIcon(on){$('#rPlay').textContent=on?'⏸':'▶';$('#rPlay').classList.toggle('playing',on);$('#rPlay').setAttribute('aria-label',on?'Pause':'Play')}
function hl(i){$$('#rText .s').forEach(s=>s.classList.toggle('now',+s.dataset.s===i));const el=$(`#rText .s[data-s="${i}"]`);if(el){const r=el.getBoundingClientRect();if(r.top<110||r.bottom>innerHeight-100)el.scrollIntoView({block:'center',behavior:'smooth'})}}
async function readFrom(i){const ss=sentences(cur.text);reading=true;setPlayIcon(true);mark('read');
 for(sIdx=i;sIdx<ss.length;sIdx++){hl(sIdx);const ok=await play(typeof cur.n==='number'?'p'+cur.n:'none','p'+cur.n+'s'+sIdx,ss[sIdx].trim(),rRate);if(!reading)return;if(!ok){toast('Sound did not play. Turn the volume up and check silent mode, then press ▶ again.');break}}
 reading=false;setPlayIcon(false);if(sIdx>=ss.length){sIdx=0;hl(-1)}}
function stopReading(){reading=false;stopAll();setPlayIcon(false)}
$('#rPlay').onclick=()=>{if(reading){stopReading()}else readFrom(sIdx)};
$('#rPrev').onclick=()=>{stopReading();sIdx=Math.max(0,sIdx-1);readFrom(sIdx)};
$('#rNext').onclick=()=>{stopReading();sIdx=Math.min(sentences(cur.text).length-1,sIdx+1);readFrom(sIdx)};
$$('#speed button').forEach(b=>b.onclick=()=>{rRate=+b.dataset.r;$$('#speed button').forEach(x=>x.classList.toggle('on',x===b));AUD.playbackRate=rRate});
$$('#rTabs button').forEach(b=>b.onclick=()=>{$$('#rTabs button').forEach(x=>x.classList.toggle('on',x===b));$$('#reader [data-p]').forEach(p=>p.classList.toggle('hide',p.dataset.p!==b.dataset.t))});
let t0=0,tInt=null;
function resetTimer(){clearInterval(tInt);t0=0;$('#tShow').textContent='0:00';$('#tBtn').textContent='Start timer'}
$('#tBtn').onclick=()=>{if(!t0){stopReading();t0=Date.now();$('#tBtn').textContent='I finished';tInt=setInterval(()=>{const s=Math.floor((Date.now()-t0)/1000);$('#tShow').textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0')},250);return}
 const secs=(Date.now()-t0)/1000;clearInterval(tInt);t0=0;$('#tBtn').textContent='Try again';if(secs<8){$('#tOut').textContent='That was very fast. Did you read it all? Try again.';return}
 const wpm=Math.round(norm(cur.text).length/(secs/60)),prev=S.reads.filter(r=>r.n===cur.n).map(r=>r.wpm);S.reads.push({n:cur.n,wpm,date:dkey()});mark('read');
 $('#tOut').innerHTML=`<b style="font:800 22px Bricolage Grotesque,system-ui,sans-serif">${wpm} words per minute</b><br>`+(prev.length?(wpm>Math.max(...prev)?'🎉 New best for this text!':`Your best here is ${Math.max(...prev)}. Read it once more.`):'Now read it again and beat it.')};
let dOn=false,heard='';
$('#dBtn').onclick=()=>{if(!dict)return;if(dOn){dict.stop().catch(()=>{});return}heard='';stopReading();dict.start().catch(e=>$('#dOut').textContent=e&&e.code==='not_granted'?'The microphone is off for this page. Use "Read to Lumbli".':'Could not start the microphone.')};
function lcs(target,got){const a=norm(target),b=norm(got),n=a.length,m=b.length,L=Array.from({length:n+1},()=>new Uint16Array(m+1));
 for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)L[i][j]=a[i]===b[j]?L[i+1][j+1]+1:Math.max(L[i+1][j],L[i][j+1]);
 const ok=new Array(n).fill(false);let i=0,j=0;while(i<n&&j<m){if(a[i]===b[j]){ok[i]=true;i++;j++}else if(L[i+1][j]>=L[i][j+1])i++;else j++}return{words:a,ok}}
function checkReading(){const {words,ok}=lcs(cur.text,heard);let k=0;const miss=[];$$('#rText .w').forEach(sp=>{if(!norm(sp.textContent)[0])return;sp.classList.toggle('miss',!ok[k]);if(!ok[k])miss.push(norm(sp.textContent)[0]);k++});
 const u=[...new Set(miss)].slice(0,12);u.forEach(w=>addWord(w,''));mark('read');save();
 $('#dOut').innerHTML=`<b>${Math.round(ok.filter(Boolean).length/Math.max(1,words.length)*100)}% matched.</b> `+(u.length?'Red words to practise: '+u.map(w=>`<button class="chip" data-w="${esc(w)}">🔊 ${esc(w)}</button>`).join(''):'Excellent!');
 $$('#dOut .chip').forEach(c=>c.onclick=()=>sayWord(c.dataset.w))}
$('#btnGen').onclick=async()=>{if(!sample)return;const topic=$('#genTopic').value.trim()||'everyday life';$('#genNote').textContent='Writing your text…';$('#btnGen').disabled=true;
 try{const r=await sample.json(`Write an original reading text for an adult English learner at level ${level()==='?'?'B1+':level()}. Topic: ${topic}. 80-110 words, plain English, interesting, few idioms. Return JSON only: {"title": string (2-5 words), "text": string, "hard": array of 5 words from the text that are hard to pronounce}.`,{modelTier:'quick'});
  if(!r||!r.text)throw 0;S.custom=(S.custom||[]).concat([{n:'c'+Date.now(),level:'New',title:String(r.title||topic).slice(0,40),text:String(r.text).slice(0,1200),hard:(r.hard||[]).map(String).slice(0,6)}]).slice(-10);save();renderPlist();openReader(S.custom.at(-1));$('#genNote').textContent=''}
 catch(e){$('#genNote').textContent='Could not make a text right now.'}$('#btnGen').disabled=false};

