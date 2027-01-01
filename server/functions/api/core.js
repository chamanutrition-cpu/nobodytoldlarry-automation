// The ticket office. One door for the app: who are you, what is left, give me one call, save my progress, delete me.
export const AGENTS = { coach: 'agent_2201m9b26zkzfq1r03jc805j19jc', hello: 'agent_0801mamdcwc7f0prx2sv62eq3j41', check: 'agent_1501mam7ybhdfhyscm7vbg29wde5', test: 'agent_5201mamh30q7fsjrzt76kv079z0p' };
const EL = 'https://api.elevenlabs.io/v1/convai/';
const ORIGINS = /^(https:\/\/(www\.)?lumbli\.com|capacitor:\/\/localhost|https:\/\/localhost|http:\/\/localhost:8765)$/;
export function make({ url, key, el, fetch }) {
  const sb = async (path, o = {}) => {
    const r = await fetch(url + path, { ...o, headers: { apikey: key, authorization: 'Bearer ' + key, 'content-type': 'application/json', ...(o.headers || {}) } });
    if (!r.ok) throw new Error(path.split('?')[0] + ' ' + r.status); const t = await r.text(); return t ? JSON.parse(t) : null;
  };
  const rpc = (n, a) => sb('/rest/v1/rpc/' + n, { method: 'POST', body: JSON.stringify(a) });
  const eleven = (path, o = {}) => fetch(EL + path, { ...o, headers: { 'xi-api-key': el } });
  const who = async req => {
    const t = (req.headers.get('authorization') || '').replace(/^Bearer /i, ''); if (!t) return null;
    const r = await fetch(url + '/auth/v1/user', { headers: { apikey: key, authorization: 'Bearer ' + t } }); if (!r.ok) return null;
    const u = await r.json(); return u && u.id ? { id: u.id, guest: !!u.is_anonymous, email: u.email || '' } : null;
  };
  // the real length comes from ElevenLabs, never from the phone
  const settle = async t => {
    const r = await eleven('conversations/' + encodeURIComponent(t.conv)), old = Date.now() - Date.parse(t.created_at) > 20 * 6e4; let ch = null;
    const c = r.ok ? await r.json() : null, d = Math.ceil((c && c.metadata && c.metadata.call_duration_secs) || 0), st = c && c.status;
    if (r.status === 404 || st === 'initiated') ch = old ? { used: 0 } : { reserved: 0 };   // not used yet: give the time back. A ticket dies after 15 minutes
    else if (['done', 'failed'].includes(st) || (st === 'processing' && d)) ch = { used: d };
    else if (st) ch = { reserved: t.kind === 'hello' ? 210 : 600 };                           // somebody is talking right now
    if (!ch) return;
    if ('used' in ch) ch.closed_at = new Date().toISOString();
    await sb('/rest/v1/talks?id=eq.' + t.id, { method: 'PATCH', body: JSON.stringify(ch) });
  };
  const settleOpen = async id => {
    const L = await sb(`/rest/v1/talks?person=eq.${id}&used=is.null&conv=not.is.null&kind=in.(coach,hello)&select=id,conv,kind,created_at&order=created_at.desc&limit=12`);
    await Promise.all((L || []).map(t => settle(t).catch(e => console.error(String(e)))));
  };
  const purge = async n => {
    const L = await sb(`/rest/v1/purge?select=conv,tries&tries=lt.20&order=tries&limit=${n}`);
    await Promise.all((L || []).map(async x => { const r = await eleven('conversations/' + encodeURIComponent(x.conv), { method: 'DELETE' }).catch(() => null), q = '/rest/v1/purge?conv=eq.' + encodeURIComponent(x.conv);
      if (r && (r.ok || r.status === 404)) await sb(q, { method: 'DELETE' }); else await sb(q, { method: 'PATCH', body: JSON.stringify({ tries: x.tries + 1 }) }) }));
  };
  const acts = {
    async me(u) { await settleOpen(u.id); return { guest: u.guest, email: u.email, left: await rpc('lb_left', { p: u.id, guest: u.guest }) } },
    async consent(u, b) { if (b.v !== 1) return { no: 'bad' }; await rpc('lb_left', { p: u.id, guest: u.guest });
      await sb('/rest/v1/people?id=eq.' + u.id, { method: 'PATCH', body: JSON.stringify({ consent_v: 1, consent_at: new Date().toISOString() }) }); return { ok: 1 } },
    async start(u, b) {
      if (!Object.hasOwn(AGENTS, b.kind)) return { no: 'kind' };
      if (b.kind === 'coach' || b.kind === 'hello') await settleOpen(u.id);
      const c = await rpc('lb_claim', { p: u.id, guest: u.guest, k: b.kind }); if (c.no) return c;
      const voice = b.kind === 'coach' || b.kind === 'hello', drop = () => sb('/rest/v1/talks?id=eq.' + c.id, { method: 'DELETE' });
      try {
        const r = await eleven(voice ? 'conversation/token?agent_id=' + AGENTS[b.kind] : 'conversation/get-signed-url?include_conversation_id=true&agent_id=' + AGENTS[b.kind]);
        if (!r.ok) throw new Error('ticket ' + r.status); const j = await r.json(), conv = j.conversation_id || (j.signed_url && new URL(j.signed_url).searchParams.get('conversation_id')); if (!(voice ? j.token : j.signed_url) || !conv) throw new Error('ticket empty');
        await sb('/rest/v1/talks?id=eq.' + c.id, { method: 'PATCH', body: JSON.stringify({ conv }) });
        return voice ? { id: c.id, sec: c.sec, token: j.token } : { id: c.id, url: j.signed_url };
      } catch (e) { await drop(); console.error(String(e)); return { no: 'voice' } }
    },
    async end(u) { await settleOpen(u.id); return { left: await rpc('lb_left', { p: u.id, guest: u.guest }) } },
    async pull(u, b) { const r = await sb(`/rest/v1/progress?id=eq.${u.id}&select=rev,state`), x = r && r[0]; if (!x) return { rev: 0 }; return x.rev === b.rev ? { rev: x.rev } : x },
    async push(u, b) { if (!b.state || typeof b.state !== 'object' || Array.isArray(b.state)) return { no: 'bad' }; return rpc('lb_push', { p: u.id, base: +b.base || 0, s: b.state }) },
    async delete(u, b) { if (b.sure !== 'DELETE') return { no: 'bad' }; await rpc('lb_forget', { p: u.id }); await sb('/auth/v1/admin/users/' + u.id, { method: 'DELETE' }); await purge(25).catch(() => {}); return { ok: 1 } },
  };
  return async req => {
    const o = req.headers.get('origin') || '', H = { 'content-type': 'application/json', 'cache-control': 'no-store', vary: 'origin', ...(ORIGINS.test(o) ? { 'access-control-allow-origin': o, 'access-control-allow-headers': 'authorization,apikey,content-type', 'access-control-allow-methods': 'POST' } : {}) };
    const say = (x, s = 200) => new Response(JSON.stringify(x), { status: s, headers: H });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: H });
    if (req.method !== 'POST') return say({ no: 'bad' }, 405);
    try {
      const raw = await req.text(); if (raw.length > 3.2e6) return say({ no: 'big' }, 413); let b; try { b = JSON.parse(raw) } catch { return say({ no: 'bad' }, 400) }
      const u = await who(req); if (!u) return say({ no: 'login' }, 401);
      if (!b || !Object.hasOwn(acts, b.a)) return say({ no: 'bad' }, 400);
      return say(await acts[b.a](u, b));
    } catch (e) { console.error(String(e)); return say({ no: 'server' }, 500) }
  };
}
