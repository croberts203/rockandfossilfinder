// Runs the app on its own website: finds and photos live on this device (IndexedDB), the AI goes through our own service.
{
const API = 'https://rkxzfzzjzrnkiyopbdke.supabase.co/functions/v1/rock-ai';
const open = new Promise((ok, no) => { const q = indexedDB.open('rockfinder', 2); q.onupgradeneeded = () => { for (const n of ['docs', 'photos', 'meta']) if (!q.result.objectStoreNames.contains(n)) q.result.createObjectStore(n); }; q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); });
const tx = async (s, mode, f) => { const d = await open; return new Promise((ok, no) => { const t = d.transaction(s, mode), r = f(t.objectStore(s)); t.oncomplete = () => ok(r?.result); t.onerror = t.onabort = () => no(t.error); }); };
const all = async s => { const [k, v] = await Promise.all([tx(s, 'readonly', o => o.getAllKeys()), tx(s, 'readonly', o => o.getAll())]); return k.map((x, i) => [x, v[i]]); };
const urls = new Map(), subs = [], snap = (k, v) => ({ id: k.split('/').pop(), exists: v !== undefined, data: () => v });
const ready = all('photos').then(l => l.forEach(([k, b]) => urls.set(k, URL.createObjectURL(new Blob([b], { type: 'image/jpeg' }))))).catch(() => { });
const push = async s => { await ready; const l = (await all('docs')).filter(([k]) => k.startsWith(s.p + '/') && k.split('/').length === s.p.split('/').length + 1); s.cb({ docs: l.map(([k, v]) => snap(k, v)) }); };
const fire = p => Promise.all(subs.filter(s => p.startsWith(s.p + '/')).map(push));
const db = {
  collection: p => ({ onSnapshot: (cb, err) => { const s = { p, cb }; subs.push(s); push(s).catch(e => err?.(e)); } }),
  doc: p => ({ set: async v => { await tx('docs', 'readwrite', o => o.put(JSON.parse(JSON.stringify(v)), p)); await touch(p); navigator.storage?.persist?.().catch(() => { }); await fire(p); }, get: async () => snap(p, await tx('docs', 'readonly', o => o.get(p))), delete: async () => { await tx('docs', 'readwrite', o => o.delete(p)); await touch(p); await fire(p); } })
};
const assets = {
  upload: async b => { const id = 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8); await tx('photos', 'readwrite', o => o.put(b, id)); urls.set(id, URL.createObjectURL(b)); return { id }; },
  delete: async id => { if (sess) { await tx('meta', 'readwrite', o => o.put(1, 'gone:' + id)); later(); } await tx('photos', 'readwrite', o => o.delete(id)); URL.revokeObjectURL(urls.get(id)); urls.delete(id); }
};
/* optional account: finds sync to the owner's private rows and photo folder */
const SB = 'https://rkxzfzzjzrnkiyopbdke.supabase.co', KEY = 'sb_publishable_ypQ91HrykMCwgI59OCRFYg_MFGOgzi9', HOME = 'https://rockandfossilfinder.com/', ROOT = 'data/users/me/', SK = 'rockfinder.session';
let sess = null, status = '', syncing = null, timer; try { sess = JSON.parse(localStorage.getItem(SK)); } catch { }
const keep = s => { sess = s && { t: s.access_token, r: s.refresh_token, x: Date.now() + (s.expires_in || 3600) * 1000, id: s.user?.id || sess?.id, email: s.user?.email || sess?.email }; try { sess ? localStorage.setItem(SK, JSON.stringify(sess)) : localStorage.removeItem(SK); } catch { } auth.onchange?.(); };
const AE = { invalid_credentials: 'That email and password do not match.', email_not_confirmed: 'Confirm your email first. Look for the link we sent you.', user_already_exists: 'That email already has an account. Sign in instead. It may be from one of our sister sites, such as Fish Bite Forecast or Fly Bench.', weak_password: 'Choose a longer or less common password.', over_email_send_rate_limit: 'Too many emails were sent. Wait a few minutes and try again.', same_password: 'Choose a password you have not used here before.' };
async function au(path, body, token, method = 'POST') { let r; try { r = await fetch(SB + '/auth/v1/' + path, { method, headers: { apikey: KEY, 'content-type': 'application/json', ...(token ? { authorization: 'Bearer ' + token } : {}) }, body: body && JSON.stringify(body) }); } catch { throw Error('No connection. Try again when you are online.'); } const j = await r.json().catch(() => ({})); if (!r.ok) { const e = Error(AE[j.error_code] || j.msg || 'That did not work. Try again.'); e.status = r.status; throw e; } return j; }
let refreshing; const token = async () => { if (!sess) throw Error('Sign in first.'); if (sess.x - Date.now() > 60000) return sess.t; refreshing ||= au('token?grant_type=refresh_token', { refresh_token: sess.r }).then(keep, e => { if (e.status === 400 || e.status === 401 || e.status === 403) { keep(null); throw Error('You were signed out. Sign in again.'); } throw e; }).finally(() => refreshing = null); await refreshing; return sess.t; };
const api = async (path, o = {}) => { const r = await fetch(SB + path, { ...o, headers: { apikey: KEY, authorization: 'Bearer ' + await token(), ...o.headers } }); if (!r.ok) { const e = Error('The sync service did not accept that. Try again.'); e.status = r.status; throw e; } return r; };
const rest = async (q, method = 'GET', body, extra) => { const r = await api('/rest/v1/' + q, { method, headers: { 'content-type': 'application/json', ...extra }, body: body && JSON.stringify(body) }), t = await r.text(); return t ? JSON.parse(t) : null; };
const pho = id => `/storage/v1/object/rock-photos/${sess.id}/${id}.jpg`, later = () => { clearTimeout(timer); if (sess) timer = setTimeout(() => auth.sync().catch(() => { }), 1500); };
const isFind = p => p.startsWith(ROOT) && !p.slice(ROOT.length).includes('/');
async function touch(p) { if (sess && isFind(p)) { await tx('meta', 'readwrite', o => o.put(Date.now() + Math.random(), 'dirty:' + p.slice(ROOT.length))); later(); } }
async function doSync() {
  const me = sess.id, meta = new Map(await all('meta'));
  if (meta.get('owner') !== me) { for (const [k] of await all('docs')) if (isFind(k)) { await tx('meta', 'readwrite', o => o.put(1, 'dirty:' + k.slice(ROOT.length))); } await tx('meta', 'readwrite', o => { o.delete('since'); o.put(me, 'owner'); }); return doSync(); }
  const sent = new Set(meta.get('sent') || []);
  for (const [k, stamp] of meta) if (k.startsWith('dirty:')) {
    const id = k.slice(6), v = await tx('docs', 'readonly', o => o.get(ROOT + id));
    for (const p of v?.photos || []) if (!sent.has(p)) { const b = await tx('photos', 'readonly', o => o.get(p)); if (b) await api(pho(p), { method: 'POST', headers: { 'content-type': 'image/jpeg' }, body: b }).catch(e => { if (![400, 409, 413].includes(e.status)) throw e; }); sent.add(p); await tx('meta', 'readwrite', o => o.put([...sent], 'sent')); }
    await rest('rock_finds?on_conflict=user_id,id', 'POST', { user_id: me, id, data: v || {}, deleted: !v }, { prefer: 'resolution=merge-duplicates,return=minimal' });
    if (await tx('meta', 'readonly', o => o.get(k)) === stamp) await tx('meta', 'readwrite', o => o.delete(k));
  } else if (k.startsWith('gone:')) { await api(pho(k.slice(5)), { method: 'DELETE' }).catch(e => { if (e.status !== 400 && e.status !== 404) throw e; }); await tx('meta', 'readwrite', o => o.delete(k)); }
  let since = meta.get('since') || '1970-01-01T00:00:00Z', changed = false;
  for (; ;) {
    const l = await rest(`rock_finds?select=id,data,deleted,updated_at&updated_at=gt.${encodeURIComponent(since)}&order=updated_at.asc&limit=200`);
    for (const r of l) {
      since = r.updated_at; if (!/^[\w-]{4,40}$/.test(r.id) || await tx('meta', 'readonly', o => o.get('dirty:' + r.id))) continue; const cur = await tx('docs', 'readonly', o => o.get(ROOT + r.id));
      if (r.deleted) { if (cur) { for (const p of cur.photos || []) await tx('photos', 'readwrite', o => o.delete(p)); await tx('docs', 'readwrite', o => o.delete(ROOT + r.id)); changed = true; } continue; }
      for (const p of r.data.photos || []) if (!(await tx('photos', 'readonly', o => o.get(p)))) { const b = await api(pho(p)).then(x => x.blob()).catch(e => { if (e.status) return null; throw e; }); if (b) { await tx('photos', 'readwrite', o => o.put(b, p)); urls.set(p, URL.createObjectURL(b)); sent.add(p); } }
      if (JSON.stringify(cur) !== JSON.stringify(r.data)) { await tx('docs', 'readwrite', o => o.put(r.data, ROOT + r.id)); changed = true; }
    }
    await tx('meta', 'readwrite', o => { o.put(since, 'since'); o.put([...sent], 'sent'); }); if (l.length < 200) break;
  }
  if (changed) await fire(ROOT + 'x'); status = 'Last synced ' + new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) + '.';
}
const left = async () => (await all('meta')).some(([k]) => k.startsWith('dirty:'));
const forget = async () => { for (const [k] of await all('docs')) if (isFind(k)) await tx('docs', 'readwrite', o => o.delete(k)); await tx('photos', 'readwrite', o => o.clear()); await tx('meta', 'readwrite', o => o.clear()); await fire(ROOT + 'x'); };
const auth = {
  onchange: null, user: () => sess && { id: sess.id, email: sess.email }, state: () => status, rest,
  blob: async (b, p) => (await api(`/storage/v1/object/${b}/${p}`)).blob(),
  sync: () => syncing ||= (async () => { status = 'Syncing…'; auth.onchange?.(); try { await doSync(); if (await left()) later(); } catch (e) { status = navigator.onLine ? 'Sync did not finish. It will try again.' : 'Offline. It will sync when you have a signal.'; throw Error(status); } finally { syncing = null; auth.onchange?.(); } })(),
  signUp: async (email, password) => { const j = await au('signup?redirect_to=' + encodeURIComponent(HOME), { email, password, data: { display_name: 'Rock collector' } }); if (j.access_token) { keep(j); auth.sync().catch(() => { }); return true; } if (j.identities && !j.identities.length) throw Error(AE.user_already_exists); return false; },
  signIn: async (email, password) => { const j = await au('token?grant_type=password', { email, password }), o = await tx('meta', 'readonly', m => m.get('owner')); if (o && o !== j.user.id) throw Error('This device still holds finds from another account. Sign in to that one and sign out first.'); keep(j); status = 'Syncing…'; auth.sync().catch(() => { }); },
  recover: e => au('recover?redirect_to=' + encodeURIComponent(HOME), { email: e }),
  setPassword: async password => { await au('user', { password }, await token(), 'PUT'); },
  signOut: async () => { await auth.sync(); if (await left()) await auth.sync(); const t = sess.t; clearTimeout(timer); keep(null); await forget(); au('logout?scope=local', null, t).catch(() => { }); },
  clear: async () => { if (syncing) await syncing.catch(() => { }); clearTimeout(timer); for (let n = 0; n < 40; n++) { const l = await (await api('/storage/v1/object/list/rock-photos', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ prefix: sess.id, limit: 100 }) })).json(); if (!l.length) break; await api('/storage/v1/object/rock-photos', { method: 'DELETE', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ prefixes: l.map(f => `${sess.id}/${f.name}`) }) }); } await rest('rock_finds?user_id=eq.' + sess.id, 'DELETE'); },
  wipe: async () => { await auth.clear(); const t = sess.t; keep(null); await tx('meta', 'readwrite', o => o.clear()); au('logout?scope=local', null, t).catch(() => { }); },
  /* deletes the sign-in itself; it is shared with Fish Bite Forecast and Fly Bench */
  remove: async () => { await auth.clear(); await api('/functions/v1/delete-account', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ confirm: 'DELETE' }) }).catch(() => { throw Error('Your finds were deleted from the server, but the account was not. Try again.'); }); keep(null); await tx('meta', 'readwrite', o => o.clear()); }
};
let recovery = false, notice = ''; { const h = new URLSearchParams(location.hash.slice(1)); if (h.get('access_token') || h.get('error_description')) { history.replaceState(null, '', location.pathname + '#finds'); if (h.get('access_token')) { keep({ access_token: h.get('access_token'), refresh_token: h.get('refresh_token'), expires_in: +h.get('expires_in'), user: (() => { try { const c = JSON.parse(atob(h.get('access_token').split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))); return { id: c.sub, email: c.email }; } catch { } })() }); recovery = h.get('type') === 'recovery'; notice = 'You are signed in'; } else notice = 'That link has expired. Ask for a new one.'; } }
if (sess) addEventListener('load', () => auth.sync().catch(() => { })); addEventListener('online', later); document.addEventListener('visibilitychange', () => { if (!document.hidden) later(); });
const data = b => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(b); });
window.site = { auth, recovery, notice, photo: id => urls.get(id) || '', photoData: async id => { const b = await tx('photos', 'readonly', o => o.get(id)); return b ? data(b) : null; } };
const small = async b => { const m = await createImageBitmap(b), k = Math.min(1, 1200 / Math.max(m.width, m.height)), c = document.createElement('canvas'); c.width = m.width * k; c.height = m.height * k; c.getContext('2d').drawImage(m, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', .85).split(',')[1]; };
const fail = message => { throw { code: 'site', message }; };
async function sample(_, o = {}) {
  if (!navigator.onLine) fail('You are offline. The guide and your log still work, and you can identify this photo when you have a signal.');
  const body = { ...o.site }; if (o.images) body.images = await Promise.all([...o.images].map(small));
  let r; try { r = await fetch(API, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body), signal: o.signal }); } catch { if (o.signal?.aborted) throw { code: 'cancelled' }; fail('The AI could not be reached. Check your connection and try again.'); }
  if (!r.ok) fail((await r.json().catch(() => ({}))).message || 'The AI cannot answer right now. Try again in a few minutes.');
  const rd = r.body.getReader(), td = new TextDecoder(); let buf = '', text = '', truncated = false;
  try { for (; ;) { const { done, value } = await rd.read(); if (done) break; buf += td.decode(value, { stream: true }); const l = buf.split('\n'); buf = l.pop(); for (const x of l) { if (!x.startsWith('data:')) continue; let e; try { e = JSON.parse(x.slice(5)); } catch { continue; } if (e.type === 'error') fail('The AI stopped part way. Try again.'); if (e.type === 'content_block_delta' && e.delta?.text) { text += e.delta.text; o.onText?.({ text, delta: e.delta.text }); } if (e.type === 'message_delta' && e.delta?.stop_reason === 'max_tokens') truncated = true; } } }
  catch (e) { throw o.signal?.aborted ? { code: 'cancelled', text } : e?.code ? e : { code: 'site', message: 'The connection dropped. Try again.', text }; }
  if (!text.trim()) fail('The AI gave no answer. Try again.'); return { text, truncated, sources: [] };
}
sample.limits = async () => ({ images: { maxCount: 4 } });
sample.json = async (p, o) => { const { text } = await sample(p, o); try { return JSON.parse(text.slice(text.indexOf('{'), text.lastIndexOf('}') + 1)); } catch { throw { code: 'invalid_json', text }; } };
const downloads = { save: async ({ filename, data }) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data])); a.download = filename; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); return { status: 'saved' }; } };
window.claude = { use: async n => ({ db, assets, downloads, sample, user: { id: async () => 'me' } })[n] ?? null };
if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => { }));
}
