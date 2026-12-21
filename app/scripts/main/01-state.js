/* ---------- state ---------- */
let S={v:2,days:{},sessions:[],syncedIds:[],phrases:[],words:[],mistakes:[],reads:[],tests:[],listen:{done:0,ok:0},mp:{done:0,ok:0},missions:{},opened:{}};
let db=null,docRef=null,saving=false,dirty=false,saveT=null;
try{const j=localStorage.getItem('ec_state');if(j)S=Object.assign(S,JSON.parse(j));}catch(e){}
if(!Array.isArray(S.done7))S.done7=[];
if(!S.fresh2){S.fresh2=1;S.u2=S.u2||{l:0,story:0,tasks:{},sec:0};try{localStorage.setItem('ec_state',JSON.stringify(S))}catch(e){}}
function mark(kind){const k=dkey();S.days[k]=S.days[k]||{};if(!S.days[k][kind]){S.days[k][kind]=1;if(['read','listen','review'].includes(kind)&&typeof addXP==='function')addXP(kind==='read'?10:5);save();renderHome()}else{S.days[k][kind]++;save()}}
function save(){try{localStorage.setItem('ec_state',JSON.stringify(S))}catch(e){};dirty=true;clearTimeout(saveT);saveT=setTimeout(flush,1500);renderHeader()}
async function flush(){if(!docRef||saving||!dirty)return;saving=true;dirty=false;try{await docRef.set(JSON.parse(JSON.stringify(S)))}catch(e){}saving=false;if(dirty)flush()}

