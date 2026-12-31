/* ---------- start each part ---------- */
function u2Speed(){const n=Math.min(U2.P.length,Math.max(4,((u2P()||{}).l||1)*2)),ps=U2.P.slice(0,n).sort(()=>Math.random()-.5).slice(0,6);const q=ps.map(P=>{const others=U2.P.filter(x=>x!==P).sort(()=>Math.random()-.5).slice(0,2).map(x=>x.m);return {t:'spd',q:'“'+core(P.p)+'” means…',o:[P.m].concat(others)}});u2Open('u2sp',q,{L:U2.lessons[0]})}
function u2QuietBtn(q){const on=()=>S.quietUntil>Date.now();const b=document.createElement('button');b.className='linkbtn';b.id='u2Quiet';b.textContent=on()?'🤫 Quiet mode: I said it in my head':'Can’t talk right now? Use quiet mode';b.onclick=()=>{if(!on()){S.quietUntil=Date.now()+36e5;save();b.textContent='🤫 Quiet mode: I said it in my head';return}q.res=.5;LS.done++;b.remove();const M=document.getElementById('u2Mic');M&&M.remove();foot('ok','Done quietly','Say it out loud later for full points.');u2Go()};const T=document.getElementById('u2MicT');T&&T.after(b)}
function u2TestOut(){const q=[];U2.lessons.forEach(L=>{const c=L.q.filter(x=>['best','fix'].includes(x.t));c.sort(()=>Math.random()-.5).slice(0,2).forEach(x=>q.push(Object.assign({},x)))});u2Open('u2x',q.slice(0,10),{L:U2.lessons[0]})}
function u2Lesson(i){const P=u2Plan(i);LS=null;u2Open('u2l',P.q,{L:U2.lessons[i],li:i,T:P.T})}
function u2Extra(i){const q=u2Plan(i).rest.map(x=>Object.assign({},x));if(!q.length)return;LS=null;u2Open('u2e',q,{L:U2.lessons[i],li:i})}
function u2Story(){const q=[];U2.story.forEach((P,n)=>{q.push({t:'pass',n});P.q.forEach(x=>q.push({t:'sq',q:x.q,o:x.o}));q.push({t:'read',text:P.read})});u2Open('u2s',q)}
function u2Review(){const p=u2P(),pool=U2.lessons.slice(0,Math.max(1,p.l)).flatMap((L,li)=>L.q.filter(x=>['notice','best','fix','rev','revl'].includes(x.t)).map(x=>Object.assign({},x,{src:x.src?null:'Lesson '+(li+1),L})));
 const q=shuffle(pool).slice(0,6).map(x=>Object.assign(x,{src:x.src||'Lesson'}));u2Open('u2r',q,{L:U2.lessons[0]})}
function u2Tasks(){const n=u2Cnt('tasks'),start=n<8?n:Math.floor(Math.random()*5),q=U2.tasks.slice(start,start+4).map(x=>({t:'play',task:1,sit:x.q,ph:x.ph,ex:x.ex,min:12}));u2Open('u2t',q)}
function u2Write(){const n=u2Cnt('write'),q=(n<3?U2.write.slice(n):U2.write).map(x=>Object.assign({t:'write'},x));u2Open('u2w',q)}
function u2ListenSet(){const n=u2Cnt('listen')%U2.listen.length,c=U2.listen[n],q=[{t:'clip',title:c.t,lines:c.lines}].concat(c.q.map(x=>({t:'cq',q:x.q,o:x.o})));u2Open('u2li',q,{clip:c})}
function u2Shadow(){const n=u2Cnt('shadow')%3,qs=U2.shadow.slice(n*5,n*5+5).map(d=>({t:'shadow',pk:'u2b',key:d[0],text:d[0],note:d[1]}));LS={kind:'shadow',u2:'shadow',q:qs,i:0,done:0,errs:0,t0:Date.now(),total:qs.length,recs:0,close:0};pack('u2b');$('#lesson').classList.remove('hide');document.body.style.overflow='hidden';renderQ()}
function u2QR(){const n=u2Cnt('qr')%3,qs=U2.qr.slice(n*4,n*4+4).map(x=>({t:'quick',qq:x[0],ans:x[1]}));LS={kind:'qr',u2:'qr',qi:[],round:1,prevAvg:0,q:qs,i:0,done:0,errs:0,t0:Date.now(),total:qs.length,rts:[],words:0,passed:0};$('#lesson').classList.remove('hide');document.body.style.overflow='hidden';renderQ()}
function u2Call(k){const c=U2.calls.find(x=>x.k===k);openSheet('sam',c.t,c.say,U2.P.slice(0,6).map(p=>[p.p,p.m]));sheetSel.u2=k}
/* what counts as done in the checkpoint: a written step on the first try, a speaking step when the learner answered with the phrase */
const ckOk=(x,r)=>x.t==='play'?r>=.5:r>=1;
function ckLeft(){const c=u2P().ck||{};return U2.check.map((x,i)=>i).filter(i=>!ckOk(U2.check[i],c[i]||0))}
/* a second try asks only the steps that are still open */
function u2Checkpoint(){const L=u2P().ck?ckLeft():U2.check.map((x,i)=>i),q=(L.length?L:U2.check.map((x,i)=>i)).map(i=>Object.assign({},U2.check[i],{ci:i,sit:U2.check[i].sit}));u2Open('u2c',q,{L:U2.lessons[0]})}
function u2Start(k){const p=u2P();if(k==='lesson')return p.l>=5?toast('All 5 lessons done ✓ You can replay any lesson from the path.',3000):u2Lesson(p.l);if(k==='story')return p.l<5?toast('Finish Lesson 5 to open the story.',3000):u2Story();
 if(k==='check')return !p.story?toast('Finish the story and the unit call first.',3000):!u2PBdone()?toast('Finish the unit call to open the checkpoint.',3000):u2Checkpoint();
 if(k.startsWith('call_'))return u2Call(k.slice(5));
 if(!p.story)return toast(p.l<5?'Finish the 5 lessons and the story to open the practice block.':'Finish the unit story to open the practice block.',3500);
 if(k.startsWith('call_'))return u2Call(k.slice(5));return ({tasks:u2Tasks,shadow:u2Shadow,qr:u2QR,listen:u2ListenSet,review:u2Review,write:u2Write})[k]()}

