/* ---------- home ---------- */
function due(){const k=dkey();return S.phrases.filter(p=>(p.due||k)<=k).sort((a,b)=>(a.seen||0)-(b.seen||0))}
