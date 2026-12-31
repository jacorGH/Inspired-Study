// Two phones in one study, over a stand-in for PeerJS that the test can cut and restore.
const { start, ok, finish, net, S } = require('./lib');
// Runs in the page. Same surface as PeerJS 1.5: ids, connect, disconnected/close/error events.
net.peer = `(() => {
  class Emitter { constructor() { this.h = {}; } on(n, f) { (this.h[n] = this.h[n] || []).push(f); return this; } emit(n, ...a) { (this.h[n] || []).slice().forEach((f) => f(...a)); } }
  const peers = new Map(); let n = 0;
  const wire = (m) => window.relay(JSON.stringify(m));
  class Conn extends Emitter {
    constructor(owner, peer, cid) { super(); this.owner = owner; this.peer = peer; this.cid = cid; this.open = false; owner.conns.set(cid, this); }
    send(d) { if (!this.open) throw new Error('not open'); wire({ t: 'data', from: this.owner.id, to: this.peer, cid: this.cid, d }); }
    close(quiet) { if (this.gone) return; this.gone = true; const was = this.open; this.open = false; this.owner.conns.delete(this.cid); if (!quiet) wire({ t: 'bye', from: this.owner.id, to: this.peer, cid: this.cid }); if (was) this.emit('close'); }
  }
  window.Peer = class Peer extends Emitter {
    constructor(id) { super(); this.conns = new Map(); this.disconnected = false; this.destroyed = false; this.id = null; this.want = id || 'guest-' + Math.random().toString(36).slice(2, 9); peers.set(this.want, this); setTimeout(() => this.register(), 10); }
    async register() { if (this.destroyed) return; const r = await window.relay(JSON.stringify({ t: 'open', id: this.want }));
      if (r === 'ok') { this.id = this.want; this.disconnected = false; this.emit('open', this.id); } else { const e = new Error(r); e.type = r; this.disconnected = true; this.emit('error', e); if (r === 'unavailable-id') this.destroy(); } }
    connect(to) { const c = new Conn(this, to, this.want + ':' + (++n)); wire({ t: 'call', from: this.id, to, cid: c.cid }).then((r) => { if (r !== 'ok') { const e = new Error('Could not connect to peer ' + to); e.type = 'peer-unavailable'; this.emit('error', e); } }); return c; }
    reconnect() { if (this.destroyed) throw new Error('destroyed'); this.register(); }
    disconnect() { if (this.disconnected) return; this.disconnected = true; wire({ t: 'gone', id: this.id }); this.emit('disconnected', this.id); }
    destroy() { if (this.destroyed) return; this.destroyed = true; this.conns.forEach((c) => c.close()); peers.delete(this.want); this.disconnected = true; wire({ t: 'gone', id: this.want }); this.emit('close'); }
  };
  window.wireIn = (m) => { const p = peers.get(m.to); if (!p) return;
    if (m.t === 'call') { const c = new Conn(p, m.from, m.cid); p.emit('connection', c); c.open = true; c.emit('open'); wire({ t: 'pick', from: p.id, to: m.from, cid: m.cid }); }
    else { const c = p.conns.get(m.cid); if (!c) return; if (m.t === 'pick') { c.open = true; c.emit('open'); } if (m.t === 'data') c.emit('data', m.d); if (m.t === 'bye') c.close(true); } };
  window.wireLost = (ids) => peers.forEach((p) => p.conns.forEach((c) => { if (ids.includes(c.peer)) c.close(true); }));
  window.wireCut = () => peers.forEach((p) => { p.conns.forEach((c) => c.close(true)); if (!p.disconnected && p.id) { p.disconnected = true; p.emit('disconnected', p.id); } });
})();`;
const phones = [], where = new Map();      // id -> phone holding it
const online = (ph) => !ph.cut;
async function relay(ph, raw) {
  const m = JSON.parse(raw); if (!online(ph)) return 'network';
  if (m.t === 'open') { const at = where.get(m.id); if (at && at !== ph) return 'unavailable-id'; where.set(m.id, ph); return 'ok'; }
  if (m.t === 'gone') { if (where.get(m.id) === ph) where.delete(m.id); return 'ok'; }
  const to = where.get(m.to); if (!to || !online(to)) return 'peer-unavailable';
  if (ph.walled && m.t === 'call') return 'ok'; // the service knows the leader, but no path opens between the phones
  to.page.evaluate((x) => window.wireIn(x), m).catch(() => {}); return 'ok';
}
async function phone(name, hash) {
  const ph = { name };
  const a = await start({ w: 390, h: 844, hash, before: async (page) => { ph.page = page;
    await page.exposeFunction('relay', (raw) => relay(ph, raw));
    await page.addInitScript((nm) => { localStorage.setItem('berea.name', nm); const st = window.setTimeout; window.setTimeout = (f, ms, ...x) => st(f, (ms || 0) / 10, ...x); }, name);
  } });
  Object.assign(ph, a); phones.push(ph);
  ph.ids = () => ph.had || []; ph.lose = async () => { ph.cut = true; ph.had = [...where].filter(([, p]) => p === ph).map(([id]) => id); ph.had.forEach((id) => where.delete(id)); const gone = ph.ids(); await ph.page.evaluate(() => window.wireCut()); for (const o of phones) if (o !== ph) await o.page.evaluate((ids) => window.wireLost(ids), gone); };
  ph.study = async () => { if (!(await ph.page.locator('#view-study, #studyBody').first().isVisible())) await ph.page.tap('#bottomnav [data-view="study"]'); return (await ph.page.locator('#studyBody').innerText()).replace(/\n+/g, ' | '); };
  ph.until = async (re, ms = 15000) => { const t0 = Date.now(); let s = ''; while (Date.now() - t0 < ms) { s = await ph.study(); if (re.test(s)) return s; await ph.page.waitForTimeout(100); } return null; };
  return ph;
}
(async () => {
  const host = await phone('Jacob');
  console.log('before:', (await host.study()).slice(0, 220));
  await host.page.tap('#startStudyBtn'); const s = await host.until(/[A-Z2-9]{6}/); const code = s.match(/\b[A-HJ-NP-Z2-9]{6}\b/)[0]; console.log('code', code);
  const guest = await phone('Maria', '#study=' + code);
  ok(await guest.until(/Jacob/), 'guest sees the host', await guest.study()); ok(await host.until(/Maria/), 'host sees the guest', await host.study());
  const title = (p) => p.page.locator('#readChapterTitle').textContent();
  const go = async (p, book, ch) => { await p.page.tap('#bottomnav [data-view="read"]'); await p.goto(book, ch); };
  const follows = async (p, want) => { for (let i = 0; i < 60; i++) { if ((await title(p)) === want) return true; await p.page.waitForTimeout(80); } return false; };
  await go(host, 'Mark', 4); ok(await follows(guest, 'Mark 4'), 'guest follows the leader', await title(guest));
  // 1. The guest drives through a tunnel, longer than the quick retries.
  await guest.lose(); // the far end notices too
  await host.page.evaluate(() => window.wireCut && 0);
  ok(await guest.until(/reconnecting/i, 3000), 'guest sees it is reconnecting'); const lost = await guest.until(/connection dropped/i, 20000); console.log('guest while cut off:', lost && lost.slice(0, 260)); ok(lost && /keeps trying/i.test(lost), 'guest is told, and kept waiting', lost); await guest.shot('study-waiting');
  await guest.page.waitForTimeout(3500); ok(await guest.page.locator('#rejoinNowBtn').isVisible(), 'still waiting after more tries');
  await go(host, 'Luke', 2); guest.cut = false;
  const back = await guest.until(/Jacob/, 20000); console.log('guest back:', back && back.slice(0, 200)); ok(back, 'guest gets back in alone once signal returns', await guest.study());
  ok(await host.until(/Maria/), 'host sees the guest again'); await host.page.waitForTimeout(3000);
  const roster = await host.study(); ok((roster.match(/Maria/g) || []).length === 1, 'the guest is listed once', roster.slice(0, 300));
  await go(host, 'Luke', 3); ok(await follows(guest, 'Luke 3'), 'and follows the leader again', await title(guest));
  // 2. The host drops out. Someone else carries the study on, and the host comes back into it.
  await host.lose(); await host.page.waitForTimeout(200);
  for (let i = 0; i < 120 && ![...where.keys()].some((k) => k.endsWith('-host')); i++) await guest.page.waitForTimeout(100); console.log('guest after the host left:', (await guest.study()).slice(0, 300)); ok([...where.keys()].some((k) => k.endsWith('-host')), 'someone takes over the room', [...where.keys()]);
  await host.page.waitForTimeout(6000); console.log('host while cut off:', (await host.study()).slice(0, 200));
  host.cut = false; ok(await host.until(/Maria/, 25000), 'the first host comes back into the same room', await host.study()); ok(await guest.until(/Jacob/), 'and is seen there', await guest.study());
  await host.page.waitForTimeout(2500); console.log('host now:', (await host.study()).slice(0, 260)); console.log('guest now:', (await guest.study()).slice(0, 260));
  // 3. A dead code is reported in plain words, and leaving stops the retries.
  await guest.lose(); await guest.until(/connection dropped/i, 20000); await guest.page.tap('#stopWaitingBtn'); await guest.page.waitForTimeout(300);
  ok(/Start a Study/i.test(await guest.study()), 'leaving while cut off stops the retries', await guest.study());
  // 4. Joining says what went wrong.
  const noRecap = (p) => p.page.evaluate(() => document.querySelector('#recapBackdrop').classList.remove('show'));
  const join = async (p, c) => { await p.study(); await noRecap(p); await p.page.fill('#joinCodeInput', c); await p.page.tap('#joinStudyBtn'); };
  guest.cut = false;
  // Maria was carrying the room. Once she is gone Jacob takes it back.
  for (let i = 0; i < 150 && where.get('berea-' + code.toLowerCase() + '-host') !== host; i++) await host.page.waitForTimeout(100);
  ok(where.get('berea-' + code.toLowerCase() + '-host') === host, 'whoever is left carries the room on', [...where.keys()]);
  await join(guest, 'ZZZZZZ'); const none = await guest.until(/No study is open/i); ok(none && /ZZZZZZ/.test(none) && /leader needs Berea open/i.test(none), 'a wrong code is called a wrong code', await guest.study());
  ok(await guest.page.locator('#joinCodeInput').inputValue() === 'ZZZZZZ' && !(await guest.page.evaluate(() => location.hash)), 'the code is still there to fix, and the address is clean');
  await guest.shot('study-no-code');
  guest.walled = true; await join(guest, code);
  const wall = await guest.until(/couldn.t connect to the leader/i); ok(wall && /same Wi-Fi/i.test(wall), 'phones that cannot reach each other are told to share Wi-Fi', await guest.study());
  await guest.shot('study-blocked');
  guest.walled = false; await guest.page.tap('#retryJoinBtn'); ok(await guest.until(/Jacob/), 'Try again gets in once the way is clear', await guest.study());
  ok(!/couldn.t connect/i.test(await guest.study()), 'and the warning is gone');
  await guest.page.on('dialog', (d) => d.accept()); await guest.page.tap('#leaveStudyBtn'); await guest.page.waitForTimeout(400);
  guest.cut = true; await join(guest, code); ok(await guest.until(/introduces the phones/i), 'no meeting service is said plainly', await guest.study()); guest.cut = false;
  await guest.page.tap('#bottomnav [data-view="read"]'); await guest.page.evaluate(() => localStorage.setItem('berea.uiLang', 'es')); await guest.page.reload(); await guest.page.waitForSelector('#readBody .verse');
  await join(guest, 'ZZZZZZ'); ok(await guest.until(/No hay ningún estudio abierto/i), 'and in Spanish', await guest.study());
  await host.done(); await guest.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
