
/* b7: line icons instead of emoji + iPhone haptics */
(function(){
const P={
flame:'<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
vol:'<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a10 10 0 0 1 0 14"/>',
mute:'<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="m22 9-6 6"/><path d="m16 9 6 6"/>',
mic:'<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>',
head:'<path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3"/>',
ear:'<path d="M6 8.5a6.5 6.5 0 1 1 13 0c0 6-6 6-6 10a3.5 3.5 0 1 1-7 0"/><path d="M15 8.5a2.5 2.5 0 0 0-5 0v1a2 2 0 1 1 0 4"/>',
bulb:'<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
spark:'<path d="M12 3l1.8 5.4L19 10l-5.2 1.6L12 17l-1.8-5.4L5 10l5.2-1.6z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
zap:'<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
book:'<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
cc:'<circle cx="12" cy="12" r="10"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
rep:'<path d="M21 12a9 9 0 1 1-2.64-6.36L21 8"/><path d="M21 3v5h-5"/>',
msg:'<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22z"/>',
lock:'<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
stop:'<rect x="6" y="6" width="12" height="12" rx="2"/>',
flag:'<path d="M4 22V4a1 1 0 0 1 1-1h13l-2 5 2 5H5"/>',
pen:'<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
phone:'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.9.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
target:'<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
cup:'<path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path d="M6 2v2M10 2v2M14 2v2"/>',
save:'<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/>',
brief:'<rect width="20" height="14" x="2" y="7" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
cap:'<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
rocket:'<path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9a2.2 2.2 0 0 0-2.9-.1z"/><path d="M12 15l-3-3a22 22 0 0 1 2-4A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22.4 22.4 0 0 1-4 2z"/>',
sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M6.3 17.7l-1.4 1.4M19.1 4.9l-1.4 1.4"/>',
moon:'<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9z"/>',
speak:'<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22z"/><path d="M8 12h.01M12 12h.01M16 12h.01"/>',
mask:'<path d="M3 11c0-4 4-7 9-7s9 3 9 7-4 9-9 9-9-5-9-9z"/><path d="M8 10h.01M16 10h.01"/><path d="M9 15c1.5 1 4.5 1 6 0"/>',
shh:'<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="m22 9-6 6"/><path d="m16 9 6 6"/>',
timer:'<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2 2"/><path d="M9 2h6"/>',
heart:'<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/>',
check:'<path d="M20 6 9 17l-5-5"/>',
x:'<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
play:'<path d="M6 4l14 8-14 8z"/>',
pause:'<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>',
trash:'<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
search:'<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
tool:'<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
cal:'<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
brain:'<path d="M12 5a3 3 0 1 0-6 .1 4 4 0 0 0-2.5 5.8 4 4 0 0 0 .6 6.6A4 4 0 1 0 12 18z"/><path d="M12 5a3 3 0 1 1 6 .1 4 4 0 0 1 2.5 5.8 4 4 0 0 1-.6 6.6A4 4 0 1 1 12 18z"/>',
dumb:'<path d="M6.5 6.5 17.5 17.5"/><path d="m21 21-1-1M3 3l1 1"/><path d="m18 22 4-4M2 6l4-4M3 10l7-7M14 21l7-7"/>',
plane:'<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
film:'<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M7 3v18M17 3v18M3 7.5h4M3 12h18M3 16.5h4M17 7.5h4M17 16.5h4"/>',
bank:'<path d="M3 22h18M6 18v-7M10 18v-7M14 18v-7M18 18v-7"/><path d="m12 2 8 5H4z"/>',
cut:'<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
thumb:'<path d="M7 10v12"/><path d="M15 5.9 14 10h5.8a2 2 0 0 1 1.9 2.6l-2.3 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.8a2 2 0 0 0 1.8-1.1L12 2a3.1 3.1 0 0 1 3 3.9z"/>',
clap:'<path d="M12 22c4.4 0 8-3.6 8-8V9a2 2 0 0 0-4 0"/><path d="M16 9V7a2 2 0 0 0-4 0v1"/><path d="M12 8V6a2 2 0 0 0-4 0v8"/><path d="M8 14l-1.9-2a2 2 0 0 0-3 2.8L7 19c1.3 1.8 3 3 5 3"/>',
down:'<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
bus:'<rect width="16" height="16" x="4" y="3" rx="2"/><path d="M4 11h16M8 19v2M16 19v2"/><path d="M8 15h.01M16 15h.01"/>',
food:'<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3zm0 0v7"/>',
star:'<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2-6.2 3.2L7 14.2 2 9.3l6.9-1z"/>',
fwd:'<path d="m13 19 9-7-9-7z"/><path d="m2 19 9-7-9-7z"/>',
back:'<path d="m11 19-9-7 9-7z"/><path d="m22 19-9-7 9-7z"/>',
phone2:'<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>'
};
const M={'🔥':'flame','🔊':'vol','🔇':'mute','🎙️':'mic','🎙':'mic','🎤':'mic','🎧':'head','👂':'ear','💡':'bulb','🎉':'spark','✨':'spark','🌟':'spark','⚡':'zap','📖':'book','📚':'book','✅':'cc','🔁':'rep','💬':'msg','🗣️':'speak','🗣':'speak','🔒':'lock','⏹':'stop','🏁':'flag','✍️':'pen','✏️':'pen','✎':'pen','📝':'pen','📞':'phone','🎯':'target','☕':'cup','💾':'save','💼':'brief','🎓':'cap','🚀':'rocket','☀️':'sun','🌙':'moon','🎭':'mask','🤫':'shh','⏱️':'timer','⏱':'timer','💛':'heart','🗑':'trash','🔎':'search','🛠️':'tool','🛠':'tool','📅':'cal','🧠':'brain','🏋️':'dumb','💪':'zap','✈️':'plane','🎬':'film','🏦':'bank','💈':'cut','👍':'thumb','👏':'clap','👇':'down','🚌':'bus','🥪':'food','🍽️':'food','⭐':'star','⏩':'fwd','⏭':'fwd','⏮':'back','⏸':'pause','📲':'phone2','📱':'phone2'};
const keys=Object.keys(M).sort((a,b)=>b.length-a.length).map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'));
const RE=new RegExp('('+keys.join('|')+')\\ufe0f?','g');
const SKIP=/^(SCRIPT|STYLE|TEXTAREA|INPUT|TITLE|svg|path|OPTION)$/;
function svg(n){const fill=n==='star'||n==='play';return '<svg class="ic ic-'+n+(fill?' fill':'')+'" viewBox="0 0 24 24" aria-hidden="true">'+P[n]+'</svg>'}window.__icon=svg;
function swap(node){if(node.nodeType!==3){return}const t=node.nodeValue;if(!t||!RE.test(t)){RE.lastIndex=0;return}RE.lastIndex=0;const p=node.parentNode;if(!p||SKIP.test(p.nodeName)||p.closest&&p.closest('[contenteditable],.noic'))return;
 const span=document.createElement('span');span.className='icw';span.innerHTML=t.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])).replace(RE,(m,k)=>svg(M[k]));p.replaceChild(span,node)}
function walk(root){if(!root)return;if(root.nodeType===3)return swap(root);if(root.nodeType!==1||SKIP.test(root.nodeName))return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const list=[];let n;while(n=w.nextNode())list.push(n);list.forEach(swap)}
let q=new Set(),sch=false;
function flush(){sch=false;const a=[...q];q.clear();a.forEach(walk)}
new MutationObserver(ms=>{ms.forEach(m=>{if(m.type==='characterData')q.add(m.target);m.addedNodes&&m.addedNodes.forEach(x=>q.add(x))});if(!sch){sch=true;requestAnimationFrame(flush)}}).observe(document.body,{childList:true,subtree:true,characterData:true});
walk(document.body);
/* iPhone haptic (iOS 18+ switch trick) + Android vibrate */
let hl=null;window.haptic=function(kind){try{if(navigator.vibrate){navigator.vibrate(kind==='bad'?[30,50,30]:kind==='light'?8:18);return}
 if(!hl){hl=document.createElement('label');hl.style.cssText='position:fixed;left:-99px;top:-99px;opacity:0;pointer-events:none';const i=document.createElement('input');i.type='checkbox';i.setAttribute('switch','');hl.appendChild(i);document.body.appendChild(hl)}
 hl.click();if(kind==='bad')setTimeout(()=>hl.click(),90)}catch(e){}};
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.main,.opt,.lvopt,nav.tabs a,.prow,.chip');if(b)haptic('light')},{capture:true,passive:true});
})();

/* mode tile icons */
(function(){const MAP=[[/daily|chat/i,'msg'],[/interview|job/i,'brief'],[/scene|real-life/i,'film'],[/phone/i,'phone'],[/deep|think/i,'brain'],[/debate|opinion/i,'speak'],[/listen/i,'head'],[/accent|sound|pronun/i,'ear'],[/fix|correct/i,'tool'],[/story/i,'book'],[/fluen|fast/i,'zap'],[/mission/i,'target'],[/small talk/i,'cup'],[/humou?r|joke|funny/i,'mask'],[/dat/i,'heart'],[/test|level/i,'cap']];
function deco(){document.querySelectorAll('.mode:not([data-ic])').forEach(m=>{const t=(m.querySelector('b')||{}).textContent||'';const k=(MAP.find(x=>x[0].test(t))||[0,'spark'])[1];const q=m.querySelector('.sq');if(q&&window.__icon){q.innerHTML=window.__icon(k);m.dataset.ic=k}})}
new MutationObserver(()=>requestAnimationFrame(deco)).observe(document.body,{childList:true,subtree:true});deco()})();
