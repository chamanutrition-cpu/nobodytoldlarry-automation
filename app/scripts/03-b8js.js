
/* b8: event log + Report a problem */
(function(){
const MAX=150,KEY='bl_log';let L=[];try{L=JSON.parse(sessionStorage.getItem(KEY)||'[]')}catch(e){}
function log(kind,detail){try{L.push([new Date().toISOString().slice(11,19),kind,String(detail==null?'':detail).slice(0,240)]);if(L.length>MAX)L=L.slice(-MAX);sessionStorage.setItem(KEY,JSON.stringify(L))}catch(e){}}
window.blog=log;
addEventListener('error',e=>log('error',(e.message||'')+' @'+(e.lineno||'')));
addEventListener('unhandledrejection',e=>log('promise',e.reason&&(e.reason.message||e.reason)));
addEventListener('hashchange',()=>log('screen',location.hash||'#home'));
function wrap(name,fn){const o=window[name];if(typeof o!=='function')return;window[name]=function(...a){try{fn(a)}catch(e){}const r=o.apply(this,a);if(r&&r.then)r.then(v=>{if(v===false)log(name,'failed: '+String(a[0]).slice(0,80))}).catch(err=>log(name,'error '+err));return r}}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button,a');if(b)log('tap',(b.id?'#'+b.id+' ':'')+(b.getAttribute('aria-label')||b.textContent||'').trim().slice(0,40))},{capture:true,passive:true});
function where(){const p=[location.hash||'#home'];try{if(document.querySelector('#lesson:not(.hide)')&&window.__ls){const s=__ls();p.push('lesson '+(window.__u2?__u2().U2.id:'')+' step '+(s.i+1)+' type '+((s.q[s.i]||{}).t||''))}}catch(e){}
 if(document.querySelector('#call:not(.hide),body.calling'))p.push('in a call');return p.join(' · ')}
function sheet(){if(document.getElementById('rpSheet'))return;const d=document.createElement('div');d.id='rpSheet';d.setAttribute('role','dialog');d.setAttribute('aria-label','Report a problem');
 d.innerHTML='<div class="rpin"><h2>Report a problem</h2><p class="muted small">Tell us what went wrong. The app adds what happened on this screen.</p><textarea id="rpNote" rows="4" placeholder="The speaker did not play the phrase"></textarea><p class="small muted" id="rpWhere"></p><button class="main wide" id="rpSend">Send report</button><button class="ghost wide" id="rpClose" style="margin-top:8px">Cancel</button></div>';
 document.body.appendChild(d);d.querySelector('#rpWhere').textContent='Screen: '+where();setTimeout(()=>d.querySelector('#rpNote').focus(),50);
 d.querySelector('#rpClose').onclick=()=>d.remove();d.addEventListener('click',e=>{if(e.target===d)d.remove()});
 d.querySelector('#rpSend').onclick=()=>{const note=d.querySelector('#rpNote').value.trim();if(!note){d.querySelector('#rpNote').focus();d.querySelector('#rpNote').placeholder='Write a few words first';return}
  const ver=(document.querySelector('meta[name=app-version]')||{}).content||'';
  let body='**What went wrong:** '+note+'\n\n**Screen:** '+where()+'\n**Device:** '+navigator.userAgent+'\n**App:** '+ver+'\n**Time:** '+new Date().toISOString()+'\n\n**Last steps in the app:**\n```\n'+L.slice(-60).map(x=>x.join(' | ')).join('\n')+'\n```\n';
  while(encodeURIComponent(body).length>6500&&L.length){L=L.slice(10);body=body.replace(/```\n[\s\S]*```/,'```\n'+L.slice(-60).map(x=>x.join(' | ')).join('\n')+'\n```')}
  const url='https://github.com/chamanutrition-cpu/nobodytoldlarry-automation/issues/new?title='+encodeURIComponent('[App report] '+note.slice(0,70))+'&body='+encodeURIComponent(body);
  try{navigator.clipboard&&navigator.clipboard.writeText(body)}catch(e){}log('report','sent');window.open(url,'_blank');d.remove();if(window.toast)toast('Thanks. Tap Submit on the page that opened to send it.',6000)}}
window.openReport=sheet;
function addButtons(){
 const me=document.getElementById('v-progress');if(me&&!document.getElementById('rpMe')){const b=document.createElement('button');b.id='rpMe';b.className='ghost wide';b.style.margin='18px 0 8px';b.innerHTML='Report a problem';b.onclick=sheet;me.querySelector('.col')?me.querySelector('.col').appendChild(b):me.appendChild(b)}
 const lh=document.querySelector('#lesson .lhead');if(lh&&!document.getElementById('rpL')){const b=document.createElement('button');b.id='rpL';b.className='rpbtn';b.setAttribute('aria-label','Report a problem');b.innerHTML=window.__icon?__icon('flag'):'!';b.onclick=sheet;lh.appendChild(b)}
 const ch=document.querySelector('#call .chead');if(ch&&!document.getElementById('rpC')){const b=document.createElement('button');b.id='rpC';b.className='ghost rpbtn';b.setAttribute('aria-label','Report a problem');b.innerHTML=window.__icon?__icon('flag'):'!';b.onclick=sheet;const end=document.getElementById('callEnd');end&&end.parentNode===ch?ch.insertBefore(b,end):ch.appendChild(b)}}
addButtons();setTimeout(addButtons,1500);
})();
