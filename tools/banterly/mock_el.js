
window.ElevenLabsClient={Conversation:{startSession:async(o)=>{if(o.textOnly){if(window.__chkOff)throw new Error('offline');return {endSession:async()=>{},sendUserMessage:t=>{const m=JSON.parse(t);(window.__chks=window.__chks||[]).push(m);const r=window.__chk?window.__chk(m):{ok:true,fixed:'',why:'',on_task:true};setTimeout(()=>o.onMessage({message:JSON.stringify(Object.assign({id:m.id},r)),role:'agent',source:'ai'}),60)}}}window.__o=o;window.__ctx=[];
 const conv={endSession:async()=>{window.__ended=(window.__ended||0)+1;o.onDisconnect&&o.onDisconnect()},sendContextualUpdate:t=>window.__ctx.push(t),setMicMuted:m=>window.__muted=m,sendUserMessage:t=>{(window.__sent=window.__sent||[]).push(t)}};
 setTimeout(()=>{o.onConnect&&o.onConnect({});o.onModeChange({mode:'speaking'});o.onMessage({message:'Hi! Ready to practise?',role:'agent',source:'ai'});o.onModeChange({mode:'listening'})},50);
 window.__conv=conv;return conv}}};
