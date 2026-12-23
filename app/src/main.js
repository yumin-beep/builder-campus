import './style.css';
import { UI } from './ui.js';
import { Sound } from './audio.js';
import { NPC, PLACES, byId } from './content.js';

const Q = new URLSearchParams(location.search), touch = matchMedia('(pointer: coarse)').matches, small = Math.min(innerWidth, innerHeight) < 620 || (touch && (navigator.deviceMemory || 8) <= 4), reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* 저장 못 하면 그냥 넘어감 */ } } };
const canvas = document.querySelector('#gl');
const app = {
  lang: Q.has('en') ? 1 : store.get('lang') != null ? +store.get('lang') : /^ko/i.test(navigator.language) ? 0 : 1, touch, small, reduced, progress: 0, flat: false, audio: new Sound(), started: false,
  setLang(l) { this.lang = l; store.set('lang', l); this.ui.hush(); this.ui.tags = {}; this.ui.build(); this.game?.ready && this.game.signs.draw(l); route(true); },
  speaking(v) { if (this.game) { this.game.speaking = v; if (this.game.mode === 'interview') this.game.hero.goal.talk = v ? 1 : 0; } },
  mood(k) { const g = this.game?.hero?.goal; if (!g) return; clearTimeout(this._m); g.cheer = k === 'pass' ? 1 : 0; g.sad = k === 'fail' ? 1 : 0; if (k === 'pass') this._m = setTimeout(() => { g.cheer = 0; }, 4200); },
  start() { this.started = true; this.audio.play('TitleConfirm'); go('walk'); },
  back() { if (this.flat || !this.started) go(this.from === 'list' ? 'list' : ''); else go('walk'); },
  /** 이름표나 물건을 눌렀을 때 */
  use(it) { const g = this.game; if (it.type === 'npc') { g.setMode('walk'); return g.goTo(it, () => talk(it)); } const p = it.type === 'project' ? 'p/' + it.id : it.id; g.goTo(it, () => go(p)); },
  visit(id) { const pl = PLACES.find(p => p.id === id), g = this.game; if (id === 'office') return go('interview'); if (!g?.ready) return go({ club: 'club', plaza: 'awards' }[id] || 'list'); this.started = true; if (location.hash !== '#/walk') { this.after = () => walkPlace(pl); return go('walk'); } walkPlace(pl); },
};
const go = p => { const n = '#/' + p; if (location.hash === n) route(); else location.hash = n; };
const ui = app.ui = new UI(document.querySelector('#ui'), app);
const zoneOf = id => byId[id] ? byId[id].at : { club: 'club', awards: 'plaza', contact: 'plaza', interview: 'office' }[id];

const ACT = { sister: [['상장 보기', 'See the awards'], () => go('awards')], student: [['활동 사진 보기', 'See club photos'], () => go('club')], redpanda: [['게임 목록 보기', 'List the games'], () => go('list')], post: [['연락처 보기', 'See contact'], () => go('contact')], wait: [['면접장 들어가기', 'Enter the interview'], () => go('interview')], grand: [['붕어빵 먹기', 'Eat one'], () => { app.ui.hush(); endTalk(); app.audio.play('StingPass'); const G = app.game.hero.goal; G.cheer = 1; setTimeout(() => { G.cheer = 0; }, 2200); ui.toast(ui.t('붕어빵을 먹었음. 면접 볼 힘이 생김', 'You ate a bungeoppang. Ready for the interview')); }] };
function talk(it) { const g = app.game; g.setMode('dialog', it); ui.clearTags(); app.audio.play('ChoiceShow'); const a = ACT[it.id]; ui.say(ui._(NPC[it.id].n), NPC[it.id].l, { after: a ? [[ui._(a[0]), a[1]], [ui.t('그만하기', 'Bye'), () => { ui.hush(); endTalk(); }, 1]] : [], done: endTalk }); }
function endTalk() { app.game.speaking = false; app.game.setMode('walk'); }
async function dark(f) { const g = app.game; if (reduced) { f(); g.snap = true; return; } g.dark = true; await new Promise(r => setTimeout(r, 230)); f(); g.snap = true; g.dark = false; }
function walkPlace(pl) { moved(); const g = app.game, tz = pl.id === 'plaza' ? -.6 : -3.4, d = Math.abs(g.hero.pos.x - pl.x); if (d > 13) dark(() => { g.warp(pl.x + (g.hero.pos.x < pl.x ? -2.2 : 2.2), 1.2); g.walkTo(pl.x, tz); }); else g.walkTo(pl.x, tz); }

let last = '';
function route(same) {
  const r = location.hash.replace(/^#\/?/, ''), g = app.game, ready = g?.ready; const [k, id] = r.split('/'); const prev = last; if (!same) { if (prev === 'list' && k === 'p') app.from = 'list'; else if (k !== 'p') app.from = null; } last = k;
  ui.hush(); ui.closePage(); if (k !== 'p' && !['awards', 'club', 'contact', 'interview'].includes(k)) ui.closePanel(); if (ready && k !== 'interview') g.sit(false); if (g) g.pad.r = g.pad.b = g.pad.l = 0;
  document.body.classList.toggle('reading', false);
  if (k === 'list' || k === 'resume') { ui.showIntro(false); ui.hud(false); ui.clearTags(); ui.openPage(k); if (g) g.setMode('page'); return; }
  const panel = k === 'p' && byId[id] ? id : ['awards', 'club', 'contact'].includes(k) ? k : null;
  if (panel || k === 'interview') {
    ui.showIntro(false); ui.hud(!app.flat); ui.clearTags(); document.body.classList.add('reading'); app.started = true; ui.stamp(zoneOf(panel || 'interview')); ui.showHint(false);
    if (panel) ui.openPanel(panel); else ui.interview(); layout();
    if (ready) { const it = g.item(panel || 'interview'); if (panel) { const d = Math.hypot(g.hero.pos.x - it.stand.x, g.hero.pos.z - it.stand.z); if (d > 6 || prev === '' ) dark(() => { g.warp(it.stand.x, it.stand.z); g.hero.yaw = Math.PI; g.faceTo = it.face; g.setMode('focus', it); }); else { g.setMode('focus', it); g.goTo(it); } } else dark(() => { g.sit(true); g.setMode('interview'); }); }
    return;
  }
  if (k === 'walk' && !app.flat) { app.started = true; ui.showIntro(false); ui.hud(true); if (ready) { g.setMode('walk'); canvas.focus({ preventScroll: true }); if (!app.moved) ui.showHint(true); app.after?.(); app.after = null; } return; }
  ui.hud(false); ui.clearTags(); ui.showHint(false); ui.showIntro(true); ui.progress(app.progress); if (g) g.setMode('intro'); layout();
}
function layout() {
  const w = innerWidth, h = innerHeight, g = app.game; if (!g) return; const s = document.querySelector('.panel:not([hidden])'); g.pad = { l: 0, r: 0, b: 0 };
  if (s) { if (w > 820) { g.pad.r = s.offsetWidth; if (last === 'interview') g.pad.b = 190; } else g.pad.b = s.offsetHeight + (last === 'interview' ? 110 : 0); } else if (!ui.introEl.hidden) { const f = ui.introEl.firstChild; if (w > 900) g.pad.l = f.offsetLeft + f.offsetWidth; else g.pad.b = h * .52; }
}
const resize = () => { app.game?.resize(innerWidth, innerHeight); layout(); };

// ---------- 입력
const KEY = { ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd', ShiftLeft: 'run', ShiftRight: 'run' };
addEventListener('keydown', e => {
  if (e.target.matches?.('input,textarea,select') || e.metaKey || e.ctrlKey || e.altKey) return; const g = app.game, inPanel = e.target.closest?.('.panel,.page');
  if (e.key === 'Escape') { if (!ui.dlg.hidden && g?.mode === 'dialog') { ui.hush(); endTalk(); } else if (location.hash.length > 2 && location.hash !== '#/walk') app.back(); return; }
  if (!ui.dlg.hidden && (e.code === 'KeyE' || ((e.key === 'Enter' || e.key === ' ') && !e.target.closest('button,a')))) { e.preventDefault(); const c = ui.dlg.querySelector('.ch button'); if (c && !ui._typing()) c.click(); else ui.next?.(); return; }
  if (!g?.ready || g.mode !== 'walk') return; const k = KEY[e.code]; if (k && !inPanel) { g.keys.add(k); if (k !== 'run') { e.preventDefault(); moved(); } return; }
  if (e.code === 'KeyE' || (e.key === 'Enter' && e.target === canvas)) { if (g.nr) { e.preventDefault(); app.use(g.nr); } return; } const n = +e.key; if (n >= 1 && n <= 5) app.visit(PLACES[n - 1].id);
});
addEventListener('keyup', e => { const k = KEY[e.code]; if (k) app.game?.keys.delete(k); }); addEventListener('blur', () => app.game?.keys.clear());
ui._typing = () => !!ui.dlg.querySelector('.tx p') && app.game?.speaking;
function moved() { if (app.moved) return; app.moved = true; setTimeout(() => ui.showHint(false), 2600); }
let down = null; canvas.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY }; }); canvas.addEventListener('pointerup', e => { const g = app.game; if (!down || !g?.ready) return; const far = Math.hypot(e.clientX - down.x, e.clientY - down.y) > 12; down = null; if (far) return; if (g.mode === 'intro') return app.start(); if (g.mode === 'dialog') return ui.next?.(); if (g.mode === 'focus') return app.back(); if (g.mode !== 'walk') return; const it = g.pick(e.clientX, e.clientY); moved(); if (it) return app.use(it); const p = g.ground(e.clientX, e.clientY); if (p) { g.walkTo(p.x, p.z); app.audio.play('Tap', .3); } });
canvas.addEventListener('pointermove', e => { const g = app.game; if (!g?.ready || touch) return; if (g.mode === 'walk') { app.hover = g.pick(e.clientX, e.clientY); canvas.style.cursor = app.hover ? 'pointer' : 'default'; } else canvas.style.cursor = g.mode === 'intro' ? 'pointer' : 'default'; });

// ---------- 반복
let t0 = 0, n = 0;
function frame(t) {
  requestAnimationFrame(frame); const g = app.game, ms = t - t0; t0 = t; if (!g || document.hidden) return; if (g.mode === 'page' && !g.dark) return; g.tick(ms / 1000); if (!app.noAdapt) g.adapt(ms); if (!g.ready) return; n++;
  if (g.mode === 'walk') { const hx = g.hero.pos; ui.place(near5(hx.x), hx.x); const L = []; for (const it of g.items) { const nr = it === g.nr || it === app.hover, d = Math.hypot(it.stand.x - hx.x, it.stand.z - hx.z); if (!nr && (d > 5.2 || it.type === 'project' || (it.type === 'npc' && d > 3.2))) continue; const p = g.marker(it); if (p.ok && p.x > 20 && p.x < g.W - 20 && p.y > 60 && p.y < g.H - 110) L.push({ it, p }); } ui.tagsUpdate(L, g.nr); app.audio.music(hx.z < -1.3 && g.hero.env === 'work' ? 'cafe' : 'hub'); }
  else { ui.clearTags(); if (g.mode === 'dialog') return; ui.place(near5(g.hero.pos.x), g.hero.pos.x); app.audio.music(g.mode === 'interview' ? 'night' : g.hero.env === 'work' ? 'cafe' : 'hub'); }
}
const near5 = x => PLACES.reduce((a, b) => Math.abs(b.x - x) < Math.abs(a.x - x) ? b : a).id;

window.app = app;
async function boot() {
  const gl = document.createElement('canvas').getContext('webgl2'); app.flat = !gl || Q.has('flat'); document.body.classList.toggle('flat', app.flat); document.body.classList.toggle('touch', touch); ui.build(); addEventListener('hashchange', () => route()); route(); if (app.flat) return;
  try {
    const { Game } = await import('./game.js'); const g = new Game(canvas, { small, reduced }); app.game = g; g.on('step', () => app.audio.play('Footstep' + (1 + Math.floor(Math.random() * 3)), .22, .92 + Math.random() * .16)); addEventListener('resize', resize); resize(); requestAnimationFrame(frame);
    await g.load(app.lang, p => { app.progress = Math.min(1, p); ui.progress(app.progress); }); app.progress = 1; ui.progress(1); document.body.classList.add('ready'); resize(); g.snap = true; route(true); window.game = g;
  } catch (e) { console.error(e); app.flat = true; document.body.classList.add('flat'); ui.build(); route(true); }
}
boot();
