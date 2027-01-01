/* ---------- speaking time ---------- */
function wcount(t){return String(t||'').trim().split(/\s+/).filter(Boolean).length}
function addSpeak(sec){if(!(sec>0))return;const k=dkey();S.speak=S.speak||{};S.speak[k]=Math.round((S.speak[k]||0)+sec);save()}
function speakToday(){return (S.speak&&S.speak[dkey()])||0}
function speakTotal(){return Object.values(S.speak||{}).reduce((a,b)=>a+b,0)}
function fmtMin(sec){const m=sec/60;return m<1&&sec>0?'<1':String(Math.round(m))}

