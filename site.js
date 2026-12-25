// Runs the app on its own website: finds and photos live on this device (IndexedDB), the AI goes through our own service.
{
const API = 'https://rkxzfzzjzrnkiyopbdke.supabase.co/functions/v1/rock-ai';
const open = new Promise((ok, no) => { const q = indexedDB.open('rockfinder', 1); q.onupgradeneeded = () => { q.result.createObjectStore('docs'); q.result.createObjectStore('photos'); }; q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); });
const tx = async (s, mode, f) => { const d = await open; return new Promise((ok, no) => { const t = d.transaction(s, mode), r = f(t.objectStore(s)); t.oncomplete = () => ok(r?.result); t.onerror = t.onabort = () => no(t.error); }); };
const all = async s => { const [k, v] = await Promise.all([tx(s, 'readonly', o => o.getAllKeys()), tx(s, 'readonly', o => o.getAll())]); return k.map((x, i) => [x, v[i]]); };
const urls = new Map(), subs = [], snap = (k, v) => ({ id: k.split('/').pop(), exists: v !== undefined, data: () => v });
const ready = all('photos').then(l => l.forEach(([k, b]) => urls.set(k, URL.createObjectURL(new Blob([b], { type: 'image/jpeg' }))))).catch(() => { });
const push = async s => { await ready; const l = (await all('docs')).filter(([k]) => k.startsWith(s.p + '/') && k.split('/').length === s.p.split('/').length + 1); s.cb({ docs: l.map(([k, v]) => snap(k, v)) }); };
const fire = p => Promise.all(subs.filter(s => p.startsWith(s.p + '/')).map(push));
const db = {
  collection: p => ({ onSnapshot: (cb, err) => { const s = { p, cb }; subs.push(s); push(s).catch(e => err?.(e)); } }),
  doc: p => ({ set: async v => { await tx('docs', 'readwrite', o => o.put(JSON.parse(JSON.stringify(v)), p)); navigator.storage?.persist?.().catch(() => { }); await fire(p); }, get: async () => snap(p, await tx('docs', 'readonly', o => o.get(p))), delete: async () => { await tx('docs', 'readwrite', o => o.delete(p)); await fire(p); } })
};
const assets = {
  upload: async b => { const id = 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8); await tx('photos', 'readwrite', o => o.put(b, id)); urls.set(id, URL.createObjectURL(b)); return { id }; },
  delete: async id => { await tx('photos', 'readwrite', o => o.delete(id)); URL.revokeObjectURL(urls.get(id)); urls.delete(id); }
};
const data = b => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(b); });
window.site = { photo: id => urls.get(id) || '', photoData: async id => { const b = await tx('photos', 'readonly', o => o.get(id)); return b ? data(b) : null; } };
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
