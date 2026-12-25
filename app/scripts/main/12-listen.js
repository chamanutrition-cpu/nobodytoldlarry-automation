/* ---------- listen ---------- */
let dSet=[],dI=0,dGood=0,dTries=0;
function newDictSet(){const idx=[...DICT.keys()].sort(()=>Math.random()-.5).slice(0,5);dSet=idx;dI=0;dGood=0;dTries=0;showDict()}
function showDict(){$('#dRound').textContent=`Sentence ${dI+1} of 5`;$('#dProg').style.width=(dI/5*100)+'%';$('#dScore').textContent=dGood+' perfect';$('#dIn').value='';$('#dFb').innerHTML='';$('#dCheck').textContent='Check';$('#dCheck').dataset.mode='check'}
async function dPlay(rate){const b=$('#dPlay');b.classList.add('playing');mark('listen');const i=dSet[dI];await play('listen','d'+i,DICT[i][0],rate);b.classList.remove('playing')}
$('#dPlay').onclick=()=>dPlay(1);$('#dSlow').onclick=()=>dPlay(0.75);$('#dFast').onclick=()=>dPlay(1.2);
$('#dCheck').onclick=()=>{if($('#dCheck').dataset.mode==='next'){dI++;if(dI>=5){$('#dFb').innerHTML=`<div class="fb ok pop"><b style="font:800 22px Bricolage Grotesque,system-ui,sans-serif">Set done: ${dGood}/5 perfect</b><p class="small">Nice work. Another set?</p><button class="main wide" id="dAgain">New set</button></div>`;$('#dProg').style.width='100%';$('#dAgain').onclick=newDictSet;return}showDict();dPlay(1);return}
 const [s,tip]=DICT[dSet[dI]],{words,ok}=lcs(s,$('#dIn').value);if(!$('#dIn').value.trim()){toast('Type what you heard first. Tap ▶ to hear it again.');return}
 const pct=Math.round(ok.filter(Boolean).length/words.length*100);S.listen.done++;if(pct===100){S.listen.ok++;dGood++}save();
 $('#dFb').innerHTML=`<div class="fb ${pct===100?'ok':'no'} pop"><b style="font:800 20px Bricolage Grotesque,system-ui,sans-serif">${pct===100?'Perfect! 🎉':pct>=70?'Close — '+pct+'%':pct+'%'}</b><p class="diff">${words.map((w,i)=>`<span class="${ok[i]?'hit':'miss'}">${esc(w)}</span>`).join(' ')}</p><p class="small">${esc(s)}${tip?'<br><b>Tip:</b> '+esc(tip):''}</p></div>`;
 $('#dScore').textContent=dGood+' perfect';$('#dCheck').textContent=dI<4?'Next sentence →':'Finish set';$('#dCheck').dataset.mode='next'};
let pI=0,pGood=0,pCur=null;
function newPairs(){pI=0;pGood=0;nextPair()}
function nextPair(){if(pI>=10){$('#pAns').innerHTML='';$('#pFb').innerHTML=`<div class="fb ok pop"><b style="font:800 22px Bricolage Grotesque,system-ui,sans-serif">${pGood}/10 right</b><p class="small">Now say the hard pairs to Lumbli: "Accent drills".</p><button class="main wide" id="pAgain">Play again</button></div>`;$('#pProg').style.width='100%';$('#pAgain').onclick=newPairs;return}
 const pr=PAIRS[Math.floor(Math.random()*PAIRS.length)];pCur={pr,ans:Math.random()<.5?0:1};
 $('#pRound').textContent=`Word ${pI+1} of 10`;$('#pScore').textContent=pGood+' right';$('#pProg').style.width=(pI*10)+'%';$('#pFb').innerHTML='';
 $('#pAns').innerHTML=pr.map((w,i)=>`<button data-i="${i}">${esc(w)}</button>`).join('');
 $$('#pAns button').forEach(b=>b.onclick=async()=>{if(!pCur||pCur.done)return;pCur.done=true;const right=+b.dataset.i===pCur.ans;b.classList.add(right?'right':'wrong');if(!right)$(`#pAns button[data-i="${pCur.ans}"]`).classList.add('right');
  S.mp.done++;if(right){S.mp.ok++;pGood++}save();$('#pScore').textContent=pGood+' right';
  $('#pFb').innerHTML=`<div class="fb ${right?'ok':'no'} pop"><b>${right?'Right!':'It was "'+esc(pCur.pr[pCur.ans])+'"'}</b> ${right?'':'Listen to both.'}<button class="main wide" id="pNext" style="margin-top:10px">Next word →</button></div>`;
  $('#pNext').onclick=()=>{pI++;nextPair();pPlay()};if(!right){await sayWord(pCur.pr[0]);await new Promise(r=>setTimeout(r,250));await sayWord(pCur.pr[1])}})}
async function pPlay(){if(!pCur)return;const b=$('#pPlay');b.classList.add('playing');mark('listen');await sayWord(pCur.pr[pCur.ans]);b.classList.remove('playing')}
$('#pPlay').onclick=pPlay;
$('#gDict').onclick=()=>{$('#gDict').classList.add('on');$('#gPairs').classList.remove('on');$('#gameDict').classList.remove('hide');$('#gamePairs').classList.add('hide')};
$('#gPairs').onclick=()=>{$('#gPairs').classList.add('on');$('#gDict').classList.remove('on');$('#gamePairs').classList.remove('hide');$('#gameDict').classList.add('hide')};

