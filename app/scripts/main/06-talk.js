/* ---------- talk ---------- */
let coach='sam';
const MICON={sam:['m_daily','m_test','m_scene','m_phone','m_deep','m_debate','m_listen','m_accent','m_fix','m_story','m_fluency','m_mission','m_test'],chloe:['m_small','m_humour','m_date','m_phone','m_daily','m_scene']};
const MBG=['#FEF3C7','#D1FAE5','#DBEAFE','#EDE9FE','#FFE4E6','#CCFBF1','#FCE7F3','#FEF9C3','#F3E8FF','#ECFCCB','#FFEDD5','#E0E7FF'];
if(MODES.chloe&&!MODES._m){MODES._m=1;MODES.sam=MODES.sam.concat(MODES.chloe);if(MICON.chloe)MICON.sam=(MICON.sam||[]).concat(MICON.chloe)}
function renderTalk(){try{setTimeout(todayCall,0)}catch(e){}coach='sam';const c=COACH[coach];$('#cSam').classList.toggle('on',coach==='sam');$('#cChloe').classList.toggle('on',coach==='chloe');
 avatar($('#coachAv'),coach);$('#coachName').textContent=c.n;$('#coachDesc').textContent=c.d;
 $('#modes').innerHTML=MODES[coach].map((m,i)=>`<button class="mode" data-i="${i}" style="background:linear-gradient(180deg,${MBG[i%MBG.length]}99,var(--card) 70%)"><span class="sq" style="${sq(MICON[coach][i]||'m_daily')}"></span><b>${esc(m[1])}</b><span>${esc(m[2])}</span></button>`).join('');
 $$('#modes .mode').forEach(b=>b.onclick=()=>{const m=MODES[coach][+b.dataset.i];openSheet(coach,m[1],m[3])})}
$('#cSam').onclick=()=>{coach='sam';renderTalk()};$('#cChloe').onclick=()=>{coach='chloe';renderTalk()};
let sheetSel=null;
function openSheet(who,title,sayTxt,warm){who='sam';sheetSel={who,title,say:sayTxt,warm:warm||warmFor(title)};$('#shNerveBox').innerHTML=nervHtml('shNerv');nervWire('shNerv',n=>{sheetSel.nb=n});$('#shWarm').innerHTML=warmHtml(sheetSel.warm);$('#shT').textContent=title+' with '+COACH[who].n;$('#shSay').textContent='"'+sayTxt+'"';$('#sheet').classList.remove('hide');$('#shGo').focus()}
$('#shX').onclick=()=>$('#sheet').classList.add('hide');$('#sheet').onclick=e=>{if(e.target.id==='sheet')$('#sheet').classList.add('hide')};
function opened(){S.lastOpen=Date.now();mark('talk')}
$('#shGo').addEventListener('click',()=>{$('#sheet').classList.add('hide');if(sheetSel)startCall(sheetSel.who,{title:sheetSel.title,say:sheetSel.say,warm:sheetSel.warm,nb:sheetSel.nb,u2:sheetSel.u2})});
document.addEventListener('click',e=>{const a=e.target.closest('a[data-agent]');if(a&&a.id!=='shGo')opened()});

