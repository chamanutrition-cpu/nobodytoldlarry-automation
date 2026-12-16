/* ---------- install on the phone ---------- */
const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
let deferredInstall=null;
function installCard(){if(standalone||(S.installLater&&Date.now()-S.installLater<7*864e5))return $('#installCard').classList.add('hide');
 const ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
 $('#installTxt').innerHTML=deferredInstall?'Tap Install. Banterly gets its own icon on your home screen.':ios?'In <b>Safari</b>, tap the Share button <b>⬆︎</b>, then <b>Add to Home Screen</b>.':'In <b>Chrome</b>, tap <b>⋮</b>, then <b>Install app</b> or <b>Add to Home screen</b>.';
 $('#installBtn').classList.toggle('hide',!deferredInstall);$('#installCard').classList.remove('hide')}
addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferredInstall=e;installCard()});
$('#installBtn').onclick=async()=>{if(!deferredInstall)return;deferredInstall.prompt();try{await deferredInstall.userChoice}catch(e){}deferredInstall=null;installCard()};
$('#installLater').onclick=()=>{S.installLater=Date.now();save();installCard()};
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));

