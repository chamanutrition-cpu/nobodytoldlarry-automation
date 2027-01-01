// Runs the real database rules and the real server function on this computer. Only ElevenLabs is played by a stand-in.
import { execFileSync } from 'node:child_process'; import { make } from '../functions/api/core.js'; import { readFileSync } from 'node:fs'; import { randomUUID } from 'node:crypto';
const DB = process.env.LBDB, sql = q => execFileSync('psql', [DB, '-XqAt', '-v', 'ON_ERROR_STOP=1', '-c', q], { encoding: 'utf8', maxBuffer: 2e7 }).trim(), lit = v => v == null ? 'null' : typeof v === 'object' ? "'" + JSON.stringify(v).replace(/'/g, "''") + "'::jsonb" : typeof v === 'number' || typeof v === 'boolean' ? String(v) : "'" + String(v).replace(/'/g, "''") + "'";
sql(`do $$ begin create role anon; create role authenticated; create role service_role bypassrls; exception when duplicate_object then null; end $$; create schema if not exists auth; create table if not exists auth.users(id uuid primary key);`);
const schema = readFileSync(new URL('../schema.sql', import.meta.url), 'utf8'); sql(schema); sql(schema);
const users = {}, convs = {}, deleted = []; let n = 0, elDown = false;
const person = (o = {}) => { const id = randomUUID(); sql(`insert into auth.users values('${id}')`); users['t-' + id] = { id, ...o }; return 't-' + id };
const J = (x, s = 200) => new Response(x === undefined ? '' : JSON.stringify(x), { status: s });
async function fake(u, o = {}) {
  u = new URL(u); const m = o.method || 'GET', body = o.body ? JSON.parse(o.body) : null, P = u.pathname;
  if (u.host === 'api.elevenlabs.io') { if (o.headers['xi-api-key'] !== 'EL') throw new Error('no key'); if (elDown) return J({}, 500);
    if (P.endsWith('/token') || P.endsWith('/get-signed-url')) { const id = 'conv_' + ++n; convs[id] = null; return J(P.endsWith('/token') ? { token: 'tok' + n, conversation_id: id } : { signed_url: 'wss://x/?agent_id=a&conversation_signature=s&conversation_id=' + id }) }
    const id = decodeURIComponent(P.split('/').pop()); if (m === 'DELETE') { deleted.push(id); return J({}) } return convs[id] ? J(convs[id]) : J({}, 404) }
  if (P === '/auth/v1/user') { const x = users[o.headers.authorization.slice(7)]; return x ? J(x) : J({}, 401) }
  if (o.headers.apikey !== 'KEY') throw new Error('no service key');
  if (P.startsWith('/auth/v1/admin/users/')) { const id = P.split('/').pop(); sql(`delete from auth.users where id='${id}'`); delete users['t-' + id]; return J({}) }
  if (P.startsWith('/rest/v1/rpc/')) { const r = sql(`set role service_role; select public.${P.split('/').pop()}(${Object.entries(body).map(([k, v]) => k + ' => ' + lit(v)).join(',')})`); return J(r ? JSON.parse(r) : null) }
  const t = P.split('/').pop(), q = [...u.searchParams], wh = q.filter(([k]) => !['select', 'order', 'limit'].includes(k)).map(([k, v]) => v === 'is.null' ? `${k} is null` : v === 'not.is.null' ? `${k} is not null` : v.startsWith('in.') ? `${k} in (${v.slice(4, -1).split(',').map(lit)})` : `${k} ${v.startsWith('eq.') ? '=' : '<'} ${lit(v.slice(3))}`).join(' and ') || 'true';
  if (m === 'PATCH') { sql(`set role service_role; update public.${t} set ${Object.entries(body).map(([k, v]) => k + '=' + lit(v))} where ${wh}`); return J() }
  if (m === 'DELETE') { sql(`set role service_role; delete from public.${t} where ${wh}`); return J() }
  return J(JSON.parse(sql(`set role service_role; select coalesce(json_agg(x),'[]') from (select ${u.searchParams.get('select')} from public.${t} where ${wh} limit ${u.searchParams.get('limit') || 100}) x`)));
}
console.error = () => {};
const h = make({ url: 'https://sb.test', key: 'KEY', el: 'EL', fetch: fake });
const call = async (t, b, H = {}) => { const r = await h(new Request('https://sb.test/functions/v1/api', { method: 'POST', body: typeof b === 'string' ? b : JSON.stringify(b), headers: { origin: 'https://lumbli.com', ...(t ? { authorization: 'Bearer ' + t } : {}), ...H } })); return { s: r.status, h: r.headers, ...(await r.json()) } };
let bad = 0; const ok = (name, v, x) => { console.log(v ? 'PASS' : 'FAIL', name, v ? '' : JSON.stringify(x)); if (!v) bad++ }, lastConv = () => 'conv_' + n, consent = t => call(t, { a: 'consent', v: 1 });
let r, A = person({ email: 'a@x.ca' }), G = person({ is_anonymous: true });
r = await call('', { a: 'me' }); ok('a stranger gets nothing', r.s === 401 && r.no === 'login', r); r = await call('t-fake', { a: 'start', kind: 'coach' }); ok('a false login gets nothing', r.s === 401, r);
r = await call(A, { a: 'start', kind: 'coach' }); ok('no call before the voice permission', r.no === 'consent', r); await consent(A); await consent(G);
r = await call(A, { a: 'start', kind: 'coach' }); ok('one call, one ticket, 10 minutes', r.token && r.sec === 600, r); convs[lastConv()] = { status: 'in-progress', metadata: {} };
r = await call(A, { a: 'start', kind: 'coach' }); ok('no second call at the same time', r.no === 'day', r);
convs[lastConv()] = { status: 'done', metadata: { call_duration_secs: 130 } }; r = await call(A, { a: 'end' }); ok('the real length is counted', r.left.call === 470, r);
r = await call(A, { a: 'start', kind: 'coach' }); ok('the next call only gets what is left', r.sec === 470, r); r = await call(A, { a: 'end' }); ok('a call that did not connect costs nothing', r.left.call === 470, r);
for (let i = 0; i < 3; i++) { await call(A, { a: 'start', kind: 'coach' }); await call(A, { a: 'end' }) } r = await call(A, { a: 'start', kind: 'coach' }); ok('tickets cannot be collected', r.no === 'wait', r);
sql(`update public.talks set created_at = now() - interval '25 minutes' where used is null`); convs[lastConv()] = { status: 'done', metadata: { call_duration_secs: 460 } }; r = await call(A, { a: 'end' }); ok('an old ticket that was used later is still counted', r.left.call === 10, r);
r = await call(A, { a: 'start', kind: 'coach' }); ok('the day limit stops calls', r.no === 'day', r);
sql(`update public.talks set used = 100 where person='${A.slice(2)}'`); sql(`update public.plans set call_day=9999, call_month=(select sum(used)+30 from public.talks where person='${A.slice(2)}') where plan='free'`);
r = await call(A, { a: 'start', kind: 'coach' }); ok('the month limit stops calls', r.no === 'month', r); sql(`update public.plans set call_day=600, call_month=3600 where plan='free'`);
r = await call(G, { a: 'start', kind: 'coach' }); ok('a guest needs an account to call', r.no === 'account', r); r = await call(G, { a: 'start', kind: 'hello' }); ok('a guest can say the first hello', r.token && r.sec === 210, r);
for (let i = 0; i < 8; i++) r = await call(G, { a: 'start', kind: 'check' }); ok('a guest has 8 checks', !!r.url, r); r = await call(G, { a: 'start', kind: 'check' }); ok('then an account is needed', r.no === 'account', r);
const B = person(); await consent(B); const two = await Promise.all([1, 2, 3].map(() => call(B, { a: 'start', kind: 'coach' }))); ok('three taps at once give at most 10 minutes', two.reduce((a, x) => a + (x.sec || 0), 0) <= 600, two);
elDown = true; const C = person(); await consent(C); r = await call(C, { a: 'start', kind: 'coach' }); ok('ElevenLabs is down: clear answer', r.no === 'voice', r); elDown = false; r = await call(C, { a: 'me' }); ok('and no time is lost', r.left.call === 600, r);
sql(`update public.settings set v=0 where k='open'`); r = await call(C, { a: 'start', kind: 'coach' }); ok('the off switch works', r.no === 'closed', r); sql(`update public.settings set v=1 where k='open'`); sql(`update public.settings set v=300 where k='call_day_all'`); r = await call(C, { a: 'start', kind: 'coach' }); ok('the limit for everybody together works', r.no === 'busy', r); sql(`update public.settings set v=36000 where k='call_day_all'`);
r = await call(C, { a: 'push', base: 0, state: { xp: "it's 5" } }); ok('progress is saved', r.rev === 1, r); r = await call(C, { a: 'push', base: 0, state: { xp: 1 } }); ok('another phone cannot overwrite it', r.no === 'newer' && r.state.xp === "it's 5", r); r = await call(C, { a: 'push', base: 1, state: { xp: 9 } }); ok('the next save works', r.rev === 2, r);
r = await call(C, { a: 'pull', rev: 0 }); ok('progress comes back', r.state.xp === 9, r); r = await call(C, { a: 'pull', rev: 2 }); ok('nothing is sent twice', !r.state && r.rev === 2, r); r = await call(B, { a: 'pull' }); ok('nobody sees the progress of another person', r.rev === 0 && !r.state, r);
r = await call(C, { a: 'push', base: 2, state: [1] }); ok('broken progress is refused', r.no === 'bad', r); r = await call(C, '{"a":"push","state":{"x":"' + 'a'.repeat(3.3e6) + '"}}'); ok('too big is refused', r.s === 413, r); r = await call(C, { a: 'constructor' }); ok('unknown orders are refused', r.s === 400, r); r = await call(C, { a: 'start', kind: 'toString' }); ok('unknown calls are refused', r.no === 'kind', r);
r = await call(C, { a: 'me' }, { origin: 'https://evil.com' }); ok('other websites cannot read answers', !r.h.get('access-control-allow-origin'));
await call(C, { a: 'start', kind: 'check' }); const cc = lastConv(); r = await call(C, { a: 'delete' }); ok('delete needs a clear yes', r.no === 'bad', r); r = await call(C, { a: 'delete', sure: 'DELETE' }); const c = C.slice(2); ok('delete removes everything, also at ElevenLabs', r.ok && deleted.includes(cc) && sql(`select (select count(*) from auth.users where id='${c}')+(select count(*) from public.progress where id='${c}')+(select count(*) from public.talks where person='${c}')+(select count(*) from public.people where id='${c}')+(select count(*) from public.purge)`) === '0', r);
for (const role of ['anon', 'authenticated']) for (const q of ['select * from public.progress', 'update public.people set plan=\'owner\'', `select public.lb_claim('${B.slice(2)}',false,'coach')`]) { let no = false; try { execFileSync('psql', [DB, '-XqAt', '-v', 'ON_ERROR_STOP=1', '-c', `set role ${role}; ${q}`], { stdio: 'pipe' }) } catch { no = true } ok(`${role} cannot: ${q.slice(0, 40)}`, no) }
console.log('server_test:', bad ? 'FAIL' : 'PASS'); process.exit(bad ? 1 : 0);
