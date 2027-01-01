/* ---------- home ---------- */
/* review: new things wait until the next day, and one day brings at most 10 cards (mistakes and phrases together). The rest waits; nothing is lost */
const RVDAY=10;
function rvDone(){const k=dkey();return S.revToday&&S.revToday.d===k?S.revToday.n:0}
function rvRoom(){const k=dkey();return Math.max(0,RVDAY+(S.rvMore&&S.rvMore.d===k?S.rvMore.n:0)-rvDone())}
function dueEvery(){const k=dkey();return S.phrases.filter(p=>(p.due||k)<=k)}
function due(){return dueEvery().sort((a,b)=>(a.box||0)-(b.box||0)||(a.seen||0)-(b.seen||0)).slice(0,Math.max(0,rvRoom()-mDue().length))}
