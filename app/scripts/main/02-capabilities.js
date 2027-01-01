/* ---------- capabilities ---------- */
let tts=null,dict=null,sample=null,mcp=null;
const use=n=>window.claude?.use?window.claude.use(n).catch(()=>null):Promise.resolve(null);
use('tts').then(t=>tts=t);use('sample').then(s=>{sample=s;if(s)$('#genBox').classList.remove('hide')});use('mcp').then(m=>mcp=m);
use('dictation').then(d=>{dict=d;if(!d)return;$('#dictBox').classList.remove('hide');d.onFinal(({text})=>heard+=' '+text);d.onState(({state})=>{dOn=state==='listening';$('#dBtn').textContent=dOn?'⏹ Stop and check':'🎤 Check my reading here';if(!dOn&&heard.trim())checkReading()})});
(async()=>{const [d,u]=await Promise.all([use('db'),use('user')]);if(!d||!u)return;let id=null;try{id=await u.id()}catch(e){}if(!id)return;db=d;docRef=db.doc('coach/state');
 try{const snap=await docRef.get();let src=snap;if(!snap.exists){try{const o=await db.doc('data/users/'+id+'/coach').get();if(o.exists)src=o}catch(e){}}
  if(src.exists){const r=JSON.parse(JSON.stringify(src.data()||{}));S=Object.assign(S,r);try{localStorage.setItem('ec_state',JSON.stringify(S))}catch(e){};dirty=src!==snap;renderAll();flush()}else{dirty=true;flush()}}catch(e){}})();

