/* ---------- test ---------- */
let ans={},lans={},tRead=null;
function renderTest(){ans={};lans={};tRead=null;$('#testOut').innerHTML='';pack('listen');const p=PASSAGES[3];
 $('#testBody').innerHTML='<h3 style="margin-top:12px">Part 1 · Grammar and words</h3>'+TEST.map((q,i)=>`<div class="q"><b>${i+1}. ${esc(q[0])}</b><div class="opts">${q[1].map((o,j)=>`<button data-q="${i}" data-o="${j}">${esc(o)}</button>`).join('')}</div></div>`).join('')+
 '<h3 style="margin-top:18px">Part 2 · Listening</h3><p class="small muted">Tap ▶, then pick what it means. No sound? Skip this part; it will not lower your score.</p>'+LTEST.map((q,i)=>`<div class="q"><button class="chip" data-play="${i}">▶ Play ${i+1}</button><div class="opts">${q[1].map((o,j)=>`<button data-l="${i}" data-o="${j}">${esc(o)}</button>`).join('')}</div></div>`).join('')+
 `<h3 style="margin-top:18px">Part 3 · Reading speed</h3><p class="small muted">Tap Start, read the text at your normal speed, tap Done.</p><button id="trBtn" class="main">Start</button> <span id="trOut" class="small"></span><p class="text" style="font-size:19px">${esc(p.text)}</p>`;
 $$('#testBody [data-q]').forEach(b=>b.onclick=()=>{ans[b.dataset.q]=+b.dataset.o;$$(`#testBody [data-q="${b.dataset.q}"]`).forEach(x=>x.classList.toggle('sel',x===b))});
 $$('#testBody [data-l]').forEach(b=>b.onclick=()=>{lans[b.dataset.l]=+b.dataset.o;$$(`#testBody [data-l="${b.dataset.l}"]`).forEach(x=>x.classList.toggle('sel',x===b))});
 $$('#testBody [data-play]').forEach(b=>b.onclick=async()=>{b.classList.add('playing');const i=+b.dataset.play;await play('listen','l'+i,LTEST[i][0],1);b.classList.remove('playing')});
 let st=0;$('#trBtn').onclick=()=>{if(!st){st=Date.now();$('#trBtn').textContent='Done'}else{tRead=Math.round(norm(p.text).length/((Date.now()-st)/60000));$('#trOut').textContent=tRead+' words per minute';$('#trBtn').textContent='Again';st=0}}}
$('#testSubmit').onclick=()=>{const g=TEST.reduce((a,q,i)=>a+(ans[i]===q[2]?1:0),0),l=LTEST.reduce((a,q,i)=>a+(lans[i]===q[2]?1:0),0);
 if(Object.keys(ans).length<8){toast('Answer at least 8 grammar questions first.');return}
 const skipL=!Object.keys(lans).length,rd=tRead?Math.min(1,tRead/220):0.5,score=Math.round((skipL?(g/TEST.length*.82+rd*.18):(g/TEST.length*.65+l/LTEST.length*.2+rd*.15))*100);
 const lvl=score>=90?'C1':score>=78?'B2+':score>=65?'B2':score>=52?'B1+':score>=38?'B1':'A2';
 S.tests.push({date:dkey(),score,level:lvl,g,l,wpm:tRead||null});if(tRead)S.reads.push({n:4,wpm:tRead,date:dkey()});save();
 const weak=[];if(g/TEST.length<.75)weak.push('grammar (tenses and articles)');if(!skipL&&l/LTEST.length<.75)weak.push('understanding fast speech');if(tRead&&tRead<180)weak.push('reading speed');
 $('#testOut').innerHTML=`<div class="fcard pop" style="margin-top:14px"><div class="ph" style="font-size:48px">${lvl}</div><p>Score ${score}% · grammar ${g}/${TEST.length} · listening ${skipL?'skipped':l+'/'+LTEST.length}${tRead?' · reading '+tRead+' wpm':''}</p>${weak.length?`<p><b>Focus on:</b> ${esc(weak.join(', '))}.</p>`:''}</div><button class="main wide" id="toInterview">Next: speaking test with Lumbli</button>`;
 $('#toInterview').onclick=()=>openSheet('sam','Speaking Test','Placement interview');renderHeader()};

