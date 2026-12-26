(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const seen=[];const btn=()=>document.getElementById('lBtn');
 const waitBtn=async(txt)=>{for(let k=0;k<120;k++){const b=btn();if(!b.disabled&&(!txt||b.textContent.startsWith(txt)))return true;await W(100)}return false};
 for(let n=0;n<80;n++){const L=__ls();if(!L||L.fin)return seen;const q=L.q[L.i];seen.push(q.t);window.__sayFn=null;
  if(q.t==='warm'||q.t==='turn'||q.t==='again'){window.__say=q.t==='warm'?q.p:q.ex;document.getElementById('u2Mic').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK '+q.t,document.getElementById('lFb').textContent]);btn().click()}
  else if(q.t==='new'){await waitBtn('Continue');btn().click()}
  else if(['gist','notice','best','fix','rev','revl','sq','cq','gap','judge','lie','where','who','finish'].includes(q.t)){await W(150);const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[0]);o.click();btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='build'){for(const w of q.text.split(/\s+/)){const b=[...document.querySelectorAll('#lBank .wt:not(.used)')].find(x=>x.textContent===w);b&&b.click()}btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='say'||q.t==='read'){window.__say=q.text;document.getElementById('u2Mic').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK say',document.getElementById('lFb').textContent]);btn().click()}
  else if(q.t==='play'||q.t==='mine'){window.__say=q.ex;document.getElementById('u2Mic').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK play',document.getElementById('lFb').textContent]);btn().click()}
  else if(q.t==='roleread'){window.__sayFn=()=>{const e=document.querySelector('#u2Sc .sl.on span');return e?e.textContent:''};document.getElementById('u2RR').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK rr']);btn().click()}
  else if(q.t==='spot'){document.querySelector(`#lBody .spw[data-k="${q.k}"]`).click();btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='order'){for(let i=1;i<q.lines.length;i++)document.querySelector(`#ordB [data-i="${i}"]`).click();btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='type'){const t=document.getElementById('u2W');t.value=q.text;t.dispatchEvent(new Event('input'));btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='talk'){window.__say=q.ex||'They talk about a big problem and then they find a good idea together.';document.getElementById('u2Mic').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK talk',document.getElementById('lFb').textContent]);btn().click()}
  else if(q.t==='match'){for(const i of q.ids){document.querySelector(`#lBody [data-a="${i}"]`).click();document.querySelector(`#lBody [data-b="${i}"]`).click()}await waitBtn('Continue');btn().click()}
  else if(q.t==='pass'){await W(100);btn().click()}
  else if(q.t==='clip'){document.getElementById('u2Play').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK clip']);btn().click()}
  else if(q.t==='write'){const t=document.getElementById('u2W');t.value=q.ex;t.dispatchEvent(new Event('input'));btn().click();await waitBtn('Continue');btn().click()}
  else return seen.concat(['UNKNOWN '+q.t]);
  await W(120)}return seen})()