import * as THREE from 'three';
import { loadWorld, makeSky } from './world.js';
import { Pipeline } from './render.js';
import { Actor } from './actor.js';
import { Signs, loadFonts } from './signs.js';
import { PLACES } from './content.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp, sstep = THREE.MathUtils.smoothstep, D2R = Math.PI / 180;
const X0 = -26.9, X1 = 26.9, Z0 = -6.3, Z1 = 5.7, R = .3, C = .25;
const CAST = { sister: 'HeroSister', student: 'Student', redpanda: 'RedPandaOwner', rat: 'RatRapper', cafe: 'CafeOwner', grand: 'Grandmother', post: 'DogPostman', wait: 'OfficeWorker', i0: 'CorpInterviewer', i1: 'BearBoss', i2: 'ShadyCEO' };
const ENV = { club: [-21.5, 1.9, -3], arcade: [-9.9, 1.9, -3], plaza: [0, 2.3, 1], work: [9.4, 1.9, -3], office: [21, 1.9, -3] };
const ENV_OF = { club: 'club', alley: 'club', arcade: 'arcade', plaza: 'plaza', hill: 'plaza', street: 'plaza', ground: 'plaza', work: 'work', alley2: 'work', office: 'office' };
export const zoneAt = x => x < -16.5 ? 'club' : x < -4.2 ? 'arcade' : x < 4.2 ? 'plaza' : x < 15.2 ? 'work' : 'office';

export class Game {
  constructor(canvas, { small, reduced }) {
    this.small = small; this.reduced = reduced; this.canvas = canvas; this.t = 0; this.mode = 'intro'; this.listeners = {}; this.keys = new Set(); this.vec = { x: 0, y: 0 }; this.vel = V(); this.path = null; this.goal = null; this.focus = null; this.pad = { l: 0, r: 0, b: 0 };
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 1, .12, 420); this.sky = makeSky(); this.scene.add(this.sky);
    this.cp = V(3, 13, 46); this.ct = V(0, 4.4, 0); this.cf = 27; this.shift = { x: 0, y: 0 }; this.pipe = new Pipeline(r, this.scene, this.cam, { small, reflect: true }); this.actors = {}; this.ms = 16; this.dprMax = Math.min(devicePixelRatio || 1, small ? 1.6 : 2); this.dpr = this.dprMax;
  }
  on(n, f) { this.listeners[n] = f; return this; }
  emit(n, ...a) { return this.listeners[n]?.(...a); }

  async load(lang, prog) {
    const w = this.w = await loadWorld({ scene: this.scene, renderer: this.r, small: this.small, reflect: true, onProgress: p => prog(p * .62) }); this.data = w.data; this.solids = w.data.solids.map(([a, b, c, d]) => [a, -d, c, -b]); // x0 z0 x1 z1
    const an = this.an = {}; for (const k in w.data.anchors) { const a = w.data.anchors[k]; an[k] = { x: a.p[0], y: a.p[2], z: -a.p[1], r: a.r * D2R, sit: a.sit }; }
    this.buildGrid(); await loadFonts(); prog(.68); this.signs = new Signs(this.scene, w.data, w.probes, { small: this.small }); await this.signs.draw(lang); prog(.78);
    const hero = this.hero = await Actor.load('Hero'); this.scene.add(hero.root); hero.pos.set(an.spawn.x, 0, an.spawn.z); hero.yaw = .25; prog(.84);
    const names = Object.keys(CAST); let n = 0; await Promise.all(names.map(async k => { const a = await Actor.load(CAST[k]); const p = an['npc_' + k]; a.pos.set(p.x, p.y, p.z); a.yaw = p.r; a.home = p.r; a.id = k; if (p.sit) { a.goal.sit = 1; a.w.sit = 1; a.sitH = p.sit; } this.actors[k] = a; this.scene.add(a.root); prog(.84 + .1 * ++n / names.length); }));
    this.actors.rat.goal.type = 1; this.solids.push(...['sister', 'student', 'redpanda', 'cafe', 'post'].map(k => { const p = this.actors[k].pos; return [p.x - .28, p.z - .28, p.x + .28, p.z + .28]; })); this.buildGrid();
    this.bakeEnv(); this.items = this.makeItems(); prog(1); this.ready = true;
  }
  bakeEnv() {
    const pm = new THREE.PMREMGenerator(this.r); this.envs = {}; const acts = [this.hero, ...Object.values(this.actors)]; acts.forEach(a => { a.root.visible = false; });
    for (const k in ENV) { if (this.small && k !== 'arcade' && k !== 'plaza') { continue; } this.envs[k] = pm.fromScene(this.scene, .01, .1, 300, { size: this.small ? 128 : 256, position: V(...ENV[k]) }).texture; }
    for (const k in ENV) this.envs[k] ||= this.envs.plaza; pm.dispose(); acts.forEach(a => { a.root.visible = true; }); this.r.setRenderTarget(null);
    for (const m of this.w.mats) if (m.isMeshStandardMaterial) { m.envMap = this.envs[ENV_OF[m.userData.zone] || 'plaza']; m.needsUpdate = true; }
    for (const a of acts) { a.env = zoneAt(a.pos.x); a.mats.forEach(m => { m.envMap = this.envs[a.env]; m.needsUpdate = true; }); }
  }
  makeItems() {
    const an = this.an, I = []; const add = (id, type, x, y, z, w, h, d, stand, face, cam) => I.push({ id, type, c: V(x, y, z), half: V(w / 2, h / 2, d / 2), stand, face, cam });
    const S = k => ({ x: an[k].x, z: an[k].z });
    for (const k of ['cut', 'survive', 'orc', 'standoff', 'purify', 'cook', 'fate', 'derby', '3c']) { const a = an['cab_' + k], big = k === 'cut' || k === 'survive', left = k === 'cook' || k === 'derby' || k === '3c'; // 단골이나 뽑기 기계가 가리는 곳은 왼쪽에서 봄
      add(k, 'project', a.x, 1.25, -5.7, big ? 1.12 : .86, 2.3, 1, { x: a.x + (left ? .5 : big ? -.4 : -.33), z: a.z + .02 }, Math.PI, { p: [a.x + (left ? -.95 : 1.05), 1.98, a.z + 2.5], t: [a.x + .02, 1.36, -5.6], f: 35 }); }
    // 화면이 보이게 고양이는 옆으로 비켜 서고 카메라는 반대쪽에서 봄: [물건 x, y, 폭, 선 자리 x, 카메라 x, 카메라 y, 보는 x, 보는 y]
    const W = { widget: [5.55, 1.2, 1.9, 6.4, 5.0, 1.9, 5.7, 1.3], ongeul: [7.55, 1.0, 1.6, 8.3, 7.0, 1.8, 7.75, 1.12], babsang: [9.5, 1.2, 1.8, 9.1, 10.4, 1.95, 9.65, 1.3], stay: [11.45, 1.25, 1.5, 10.7, 12.2, 2.05, 11.35, 1.5], ncp: [13.3, 1.25, 1.5, 12.7, 13.85, 1.95, 13.2, 1.35] };
    for (const k in W) { const [x, y, w, sx, cx, cy, tx, ty] = W[k]; add(k, 'project', x, y, -5.8, w, 2.3, 1, { x: sx, z: -4.6 }, Math.PI, { p: [cx + (tx - cx) * .2, cy + .06, -2.75], t: [tx, ty, -5.7], f: 46 }); }
    add('awards', 'awards', -1.2, 1.6, -5.6, 4.2, 2.0, .5, { x: -2.85, z: -4.55 }, Math.PI - .5, { p: [-.3, 1.95, -1.3], t: [-1.35, 1.62, -5.6], f: 40 });
    add('club', 'club', -22.45, 2.1, -6.3, 4.2, 1.7, .5, { x: -24.0, z: -5.2 }, Math.PI - .5, { p: [-21.7, 2.15, -2.0], t: [-22.5, 2.0, -6.3], f: 42 });
    add('contact', 'contact', 3.35, .8, .24, .7, 1.4, .7, S('contact'), -.25, { p: [1.75, 1.7, 4.0], t: [3.0, 1.0, .1], f: 34 });
    add('interview', 'interview', 20.6, .7, -3.85, 1.0, 1.5, 1.4, S('interview'), Math.PI, null);
    for (const k of ['sister', 'student', 'redpanda', 'rat', 'cafe', 'grand', 'post', 'wait']) { const a = this.actors[k], p = a.pos, f = V(Math.sin(a.home), 0, Math.cos(a.home)); const S = { sister: [-1.05, .25], student: [1.15, .2], redpanda: [1.15, .3], rat: [-1.0, .5], cafe: [1.15, .3], grand: [-.95, .95], post: [-1.1, .1], wait: [1.2, .55] }[k]; let st = { x: p.x + S[0], z: p.z + S[1] }; st = this.free(st.x, st.z); add(k, 'npc', p.x, p.y + (a.sitH ? .75 : .7), p.z, .7, 1.45, .7, st, null, null); }
    return I;
  }

  // --- 지형·길찾기
  hit(x, z, r = R) { if (x < X0 || x > X1 || z < Z0 || z > Z1) return true; for (const [a, b, c, d] of this.solids) { const dx = x - clamp(x, a, c), dz = z - clamp(z, b, d); if (dx * dx + dz * dz < r * r) return true; } return false; }
  buildGrid() { const nx = this.nx = Math.round((X1 - X0) / C) + 1, nz = this.nz = Math.round((Z1 - Z0) / C) + 1, g = this.grid = new Uint8Array(nx * nz); for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) g[j * nx + i] = this.hit(X0 + i * C, Z0 + j * C, R + .02) ? 1 : 0; }
  free(x, z) { const { nx, nz } = this; let i = clamp(Math.round((x - X0) / C), 0, nx - 1), j = clamp(Math.round((z - Z0) / C), 0, nz - 1); if (!this.grid[j * nx + i]) return { x, z, i, j }; let b = null, bd = 1e9; for (let r = 1; r < 40; r++) { for (let q = -r; q <= r; q++) for (const [a, c] of [[i + q, j - r], [i + q, j + r], [i - r, j + q], [i + r, j + q]]) { if (a < 0 || c < 0 || a >= nx || c >= nz || this.grid[c * nx + a]) continue; const d = (a - i) ** 2 + (c - j) ** 2; if (d < bd) { bd = d; b = [a, c]; } } if (b) break; } return b ? { x: X0 + b[0] * C, z: Z0 + b[1] * C, i: b[0], j: b[1] } : { x: 0, z: 2, i: 0, j: 0 }; }
  clear(a, b) { const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(d / .12); for (let i = 1; i < n; i++) if (this.hit(lerp(a.x, b.x, i / n), lerp(a.z, b.z, i / n), R - .02)) return false; return true; }
  route(tx, tz) {
    const { nx, nz, grid } = this, s = this.free(this.hero.pos.x, this.hero.pos.z), e = this.free(tx, tz); if (this.clear(s, e)) return [e];
    const N = nx * nz, G = new Float32Array(N).fill(1e9), P = new Int32Array(N).fill(-1), S = s.j * nx + s.i, E = e.j * nx + e.i, B = []; const push = (f, k) => { let i = B.length; B.push([f, k]); while (i) { const p = (i - 1) >> 1; if (B[p][0] <= B[i][0]) break; [B[p], B[i]] = [B[i], B[p]]; i = p; } }; const pop = () => { const t = B[0], l = B.pop(); if (B.length) { B[0] = l; let i = 0; for (;;) { let c = i * 2 + 1; if (c >= B.length) break; if (c + 1 < B.length && B[c + 1][0] < B[c][0]) c++; if (B[i][0] <= B[c][0]) break; [B[c], B[i]] = [B[i], B[c]]; i = c; } } return t; };
    G[S] = 0; push(0, S); const h = k => { const a = Math.abs(k % nx - e.i), b = Math.abs(((k / nx) | 0) - e.j); return Math.max(a, b) + .414 * Math.min(a, b); };
    while (B.length) { const [, k] = pop(); if (k === E) break; const i = k % nx, j = (k / nx) | 0; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { if (!a && !b) continue; const x = i + a, y = j + b; if (x < 0 || y < 0 || x >= nx || y >= nz) continue; const q = y * nx + x; if (grid[q] || (a && b && (grid[j * nx + x] || grid[y * nx + i]))) continue; const c = G[k] + (a && b ? 1.414 : 1); if (c < G[q]) { G[q] = c; P[q] = k; push(c + h(q), q); } } }
    if (P[E] < 0) return null; const pts = []; for (let k = E; k >= 0; k = P[k]) pts.push({ x: X0 + (k % nx) * C, z: Z0 + ((k / nx) | 0) * C }); pts.reverse(); const out = []; let c = 0; while (c < pts.length - 1) { let n = pts.length - 1; while (n > c + 1 && !this.clear(pts[c], pts[n])) n--; out.push(pts[n]); c = n; } return out;
  }
  floorY(x, z) { const y = -z; const up = sstep(y, -1.02, -.86) * .12; return up + (Math.abs(x) > 4.3 ? sstep(y, 1.12, 1.26) * .04 : 0); }

  // --- 조작
  goTo(item, cb) { const h = this.hero, s = item.stand; this.goal = { item, cb }; if (Math.hypot(h.pos.x - s.x, h.pos.z - s.z) < .22) { this.arrive(); return; } this.path = this.route(s.x, s.z); this.fast = this.pathLen() > 5.5; if (!this.path) this.warp(s.x, s.z), this.arrive(); }
  walkTo(x, z) { this.goal = null; this.path = this.route(x, z); this.fast = this.pathLen() > 5.5; }
  pathLen() { let d = 0, p = this.hero.pos; for (const q of this.path || []) { d += Math.hypot(q.x - p.x, q.z - p.z); p = q; } return d; }
  arrive() { const g = this.goal; this.goal = null; this.path = null; if (g?.item.face != null) this.faceTo = g.item.face; g?.cb?.(); }
  warp(x, z) { const f = this.free(x, z); this.hero.pos.x = f.x; this.hero.pos.z = f.z; this.path = null; this.vel.set(0, 0, 0); }
  stop() { this.path = null; this.goal = null; }
  ray(px, py) { const r = this._rc ||= new THREE.Raycaster(); const b = this.canvas.getBoundingClientRect(); r.setFromCamera(new THREE.Vector2((px - b.left) / b.width * 2 - 1, 1 - (py - b.top) / b.height * 2), this.cam); return r.ray; }
  pick(px, py) { const ray = this.ray(px, py), bx = new THREE.Box3(), o = V(); let best = null, bd = 1e9; for (const it of this.items) { bx.min.copy(it.c).sub(it.half); bx.max.copy(it.c).add(it.half); if (ray.intersectBox(bx, o)) { const d = o.distanceTo(ray.origin) - (it.type === 'npc' ? .6 : 0); if (d < bd) { bd = d; best = it; } } } return best; }
  ground(px, py) { const ray = this.ray(px, py), o = V(); return ray.intersectPlane(this._pl ||= new THREE.Plane(V(0, 1, 0), -.1), o) && o.z < 7.5 && o.z > -30 ? o : null; }
  item(id) { return this.items.find(i => i.id === id); }
  near() { const h = this.hero.pos; let b = null, bd = 1.35; for (const it of this.items) { const d = Math.hypot(h.x - it.stand.x, h.z - it.stand.z) + (it.type === 'npc' ? .25 : 0); if (d < bd) { bd = d; b = it; } } return b; }
  project(v) { const p = v.clone().project(this.cam); return { x: (p.x * .5 + .5) * this.W, y: (.5 - p.y * .5) * this.H, ok: p.z < 1 }; }
  marker(it) { return this.project(V(it.c.x, it.type === 'npc' ? it.c.y + 1.02 + (this.actors[it.id]?.sitH ? -.1 : 0) : it.c.y + it.half.y + .12, it.c.z + (it.type === 'npc' ? 0 : it.half.z))); }

  // --- 카메라
  setMode(m, focus = null) { this.mode = m; this.focus = focus; if (m !== 'walk') { this.path = null; } }
  want() {
    const h = this.hero?.pos || V(), por = clamp((1.35 - this.aspect) / .85, 0, 1);
    if (this.mode === 'intro') { const s = this.reduced ? 0 : Math.sin(this.t * .07) * 2.2; return { p: V(1.5 + s, 10.5 + 3 * por, 42 + 10 * por), t: V(s * .3, 4.3 - 1.2 * por, 0), f: 26 + 14 * por }; }
    if (this.mode === 'interview') return { p: V(24.5, 1.66, -3.8), t: V(20.6, 1.06, -3.86), f: 37 + 20 * por };
    if (this.focus?.cam) { const c = this.focus.cam, p = V(...c.p), t = V(...c.t); if (por > 0) p.sub(t).multiplyScalar(1 + .5 * por).add(t); return { p, t, f: c.f }; }
    if (this.mode === 'dialog' && this.focus) { const a = this.focus.c, m = V((h.x + a.x) / 2, 1.2, (h.z + a.z) / 2); const w = this.focus.id === 'wait'; return { p: V(m.x + (w ? .5 : .25), 1.75, m.z + (w ? 3.1 : 4.3) + (w ? .3 : 2.4) * por), t: V(m.x, .98 - .1 * por, m.z), f: w ? 44 + 16 * por : 33 }; }
    const y = -h.z, k = sstep(y, .7, 2.3); const zc = [[-25.5, -17.5], [-15.5, -4.2], [-4.2, 4.2], [4.2, 14.5], [16, 26]].find(([a, b]) => h.x > a - .4 && h.x < b + .4); let cx = h.x, room = h.x;
    const halfV = 5.2 * this.aspect * .5; if (zc) { const a = zc[0] + halfV * .86, b = zc[1] - halfV * .86; room = a < b ? clamp(h.x, a, b) : (zc[0] + zc[1]) / 2; } cx = clamp(h.x, -20.5, 20.5);
    const p = V(lerp(cx, lerp(room, h.x, .12), k), lerp(3.15, 2.35, k), lerp(h.z * .28 + 11.8, 4.55 + h.z * .1, k)), t = V(lerp(cx, room, k), lerp(1.62, 1.22, k), lerp(h.z * .4, -4.4, k)); if (por > 0) { p.z += (2.2 - .4 * k) * por; p.y += .3 * por; }
    return { p, t, f: lerp(31, 36, k) + 6 * por };
  }
  camera(dt) {
    const w = this.want(), k = this.snap ? 1 : 1 - Math.exp(-(this.mode === 'walk' ? 4.2 : 3.1) * dt); this.cp.lerp(w.p, k); this.ct.lerp(w.t, k); this.cf = lerp(this.cf, w.f, k); this.snap = false;
    const tx = (this.pad.l - this.pad.r) / 2, ty = this.pad.b / 2; const q = 1 - Math.exp(-6 * dt); this.shift.x = lerp(this.shift.x, tx, q); this.shift.y = lerp(this.shift.y, ty, q);
    const c = this.cam; c.position.copy(this.cp); if (!this.reduced && this.mode !== 'walk') { c.position.x += Math.sin(this.t * .43) * .018; c.position.y += Math.sin(this.t * .57) * .012; } c.lookAt(this.ct); c.fov = this.cf; c.aspect = this.aspect;
    if (Math.abs(this.shift.x) > .5 || Math.abs(this.shift.y) > .5) c.setViewOffset(this.W, this.H, -this.shift.x, this.shift.y, this.W, this.H); else { c.clearViewOffset(); } c.updateProjectionMatrix(); c.updateMatrixWorld();
    const U = this.pipe.comp.uniforms; const f = this.ready ? this.project(this.mode === 'walk' ? V(this.hero.pos.x, .8, this.hero.pos.z) : this.ct) : null; U.focus.value = f ? clamp(1 - f.y / this.H, .3, .7) : .45; U.tilt.value = lerp(U.tilt.value, this.mode === 'intro' ? 1 : this.mode === 'interview' ? .25 : .72, .05);
  }
  resize(w, h) { this.W = w; this.H = h; this.aspect = w / h; this.pipe.setSize(w, h, this.dpr); }

  // --- 매 프레임
  move(dt) {
    const h = this.hero, K = this.keys; let ix = (K.has('r') ? 1 : 0) - (K.has('l') ? 1 : 0) + this.vec.x, iz = (K.has('d') ? 1 : 0) - (K.has('u') ? 1 : 0) + this.vec.y, sp = 0; const n = Math.hypot(ix, iz);
    if (this.mode !== 'walk' && !this.path) { ix = iz = 0; }
    if (n > .12 && this.mode === 'walk') { if (this.path) this.stop(); this.faceTo = null; ix /= Math.max(1, n); iz /= Math.max(1, n); sp = K.has('run') ? 5.4 : 3.3; }
    else if (this.path) { const q = this.path[0], dx = q.x - h.pos.x, dz = q.z - h.pos.z, d = Math.hypot(dx, dz); if (d < .14) { this.path.shift(); if (!this.path.length) { this.path = null; ix = iz = 0; if (this.goal) this.arrive(); } } else { ix = dx / d; iz = dz / d; sp = this.fast ? 5.2 : 3; if (this.path.length === 1) sp = Math.min(sp, .9 + d * 3.4); } }
    const tv = V(ix * sp, 0, iz * sp); this.vel.lerp(sp ? tv : V(), 1 - Math.exp(-(sp ? 10 : 14) * dt)); let v = this.vel.length(); if (v < .04) { this.vel.set(0, 0, 0); v = 0; }
    if (v) { const nx = h.pos.x + this.vel.x * dt, nz = h.pos.z + this.vel.z * dt; const ox = h.pos.x, oz = h.pos.z; if (!this.hit(nx, h.pos.z)) h.pos.x = nx; if (!this.hit(h.pos.x, nz)) h.pos.z = nz; v = Math.hypot(h.pos.x - ox, h.pos.z - oz) / dt; if (this.path) { this.stuck = v < .3 ? (this.stuck || 0) + dt : 0; if (this.stuck > .5) { this.stuck = 0; const q = this.path[this.path.length - 1]; this.warp(q.x, q.z); if (this.goal) this.arrive(); } } h.face(this.vel.x, this.vel.z, dt, 11); }
    else if (this.faceTo != null) h.face(Math.sin(this.faceTo), Math.cos(this.faceTo), dt, 9);
    h.speed = lerp(h.speed, v, .3); h.pos.y = h.goal.sit > .5 ? this.floorY(h.pos.x, h.pos.z) : lerp(h.pos.y, this.floorY(h.pos.x, h.pos.z), 1 - Math.exp(-16 * dt));
    const st = Math.floor(h.phase / Math.PI + .5); if (st !== this.step && v > .8) this.emit('step'); this.step = st;
  }
  sit(on) { const h = this.hero, a = this.an.seat; if (on) { this.back = { x: this.an.interview.x, z: this.an.interview.z }; h.pos.set(a.x, a.y, a.z); h.yaw = a.r; h.goal.sit = 1; h.w.sit = 1; h.sitH = .47; this.vel.set(0, 0, 0); this.faceTo = null; h.speed = 0; } else if (h.goal.sit) { h.goal.sit = 0; h.sitH = 0; h.goal.talk = 0; h.goal.cheer = 0; h.goal.sad = 0; if (this.back) { h.pos.x = this.back.x; h.pos.z = this.back.z; } } }
  tick(dt) {
    dt = Math.min(dt, .05); this.t += dt; if (this.ready) {
      this.move(dt); const h = this.hero, hp = h.pos, z = zoneAt(hp.x); if (h.env !== z) { h.env = z; h.mats.forEach(m => { m.envMap = this.envs[z]; }); }
      h.lookAt = this.mode === 'interview' ? V(24.6, 1.5, -3.8) : this.mode === 'dialog' && this.focus ? V(this.focus.c.x, this.focus.c.y + .5, this.focus.c.z) : null; h.goal.type = this.focus?.type === 'project' && this.focus.cam && Math.hypot(hp.x - this.focus.stand.x, hp.z - this.focus.stand.z) < .4 && !['stay', 'babsang'].includes(this.focus.id) ? 1 : 0; h.update(dt, this.w.probes);
      for (const k in this.actors) { const a = this.actors[k]; const far = Math.abs(a.pos.x - this.cp.x) > (this.mode === 'intro' ? 60 : 17); const cl = (this.mode === 'focus' && Math.hypot(a.pos.x - this.cp.x, a.pos.z - this.cp.z) < 2.1) || (this.mode === 'dialog' && this.focus?.id !== k && a.pos.z > Math.min(hp.z, this.focus.c.z) - .2 && Math.abs(a.pos.x - (hp.x + this.focus.c.x) / 2) < 1.9); a.root.visible = !far && !cl && !(k === 'i1' && this.mode === 'interview'); if (!a.root.visible) continue; const d = Math.hypot(a.pos.x - hp.x, a.pos.z - hp.z), talking = this.mode === 'dialog' && this.focus?.id === k; a.lookAt = (d < 3.4 && k !== 'rat') || talking ? V(hp.x, hp.y + 1.15, hp.z) : null; a.goal.talk = talking && this.speaking ? 1 : 0; if (k === 'rat') a.goal.type = talking ? 0 : 1; if (!a.goal.sit) { const y = talking ? Math.atan2(hp.x - a.pos.x, hp.z - a.pos.z) : a.home; a.face(Math.sin(y), Math.cos(y), dt, 5); } a.update(dt, this.w.probes); }
      const vid = this.mode !== 'page'; this.signs.update(this.t); this.signs.video('cut', ['cut'], vid && this.mode !== 'intro' && z === 'arcade'); this.signs.video('orc', ['orc'], vid && this.mode !== 'intro' && z === 'arcade'); this.signs.video('survive', ['survive', 'billboard'], vid && (this.mode === 'intro' || Math.abs(hp.x + 9.9) < 14));
      const nr = this.mode === 'walk' ? this.near() : null; if (nr !== this.nr) { this.nr = nr; this.emit('near', nr); }
      this.sky.material.uniforms.uTime.value = this.t; this.w.shared.uTime.value = this.t;
    }
    this.camera(dt); if (!this.ready) return; const U = this.pipe.comp.uniforms; U.fade.value = lerp(U.fade.value, this.dark ? 0 : 1, 1 - Math.exp(-(this.dark ? 14 : 3) * dt));
    // 바닥이 안 보이면 반사 생략
    this.pipe.reflect = !this.noRefl && this.cp.z > 4.2; this.w.shared.uRefl.value = this.pipe.reflect ? 1 : 0; this.r.info.reset(); this.pipe.render(this.t, this.w.shared, [this.w.street]);
  }
  /** 느린 기기에서는 해상도 → 반사 순으로 낮춤 */
  adapt(ms) { if (!this.ready || ms > 250) return; this.ms = lerp(this.ms, ms, .06); this.warm = (this.warm || 0) + ms; if (this.warm < 2600) return; if (this.ms > 24) { this.warm = 0; if (this.dpr > .8) { this.dpr = Math.max(.75, this.dpr * .8); this.resize(this.W, this.H); } else this.noRefl = true; this.ms = 16; } }
}
export { PLACES };
