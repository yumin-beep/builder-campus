import { url } from './base.js';
/** 소리는 전부 SURVIVE: CAT JOB용으로 합성한 것. 기본은 꺼짐 */
export class Sound {
  constructor() { this.on = false; this.buf = {}; this.track = null; this.want = 'hub'; }
  async load(n) { return this.buf[n] ||= fetch(url(`m/s-${n}.m4a`)).then(r => r.arrayBuffer()).then(b => this.c.decodeAudioData(b)).catch(() => null); }
  toggle() { if (!this.c) { this.c = new (window.AudioContext || window.webkitAudioContext)(); this.master = this.c.createGain(); this.master.gain.value = 0; this.master.connect(this.c.destination); } this.on = !this.on; this.c.resume(); this.master.gain.setTargetAtTime(this.on ? .8 : 0, this.c.currentTime, .15); if (this.on) { this.music(this.want, true); ['Footstep1', 'Footstep2', 'Footstep3', 'Tap', 'DialogNext'].forEach(n => this.load(n)); } }
  async play(n, v = .5, rate = 1) { if (!this.on) return; const b = await this.load(n); if (!b || !this.on) return; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = v; s.connect(g).connect(this.master); s.start(); }
  async music(n, force) { this.want = n; if (!this.on || (!force && this.track?.n === n) || (force && this.track?.n === n)) return; const b = await this.load(n); if (!b || this.want !== n || this.track?.n === n) return; const t = this.c.currentTime, old = this.track; if (old) { old.g.gain.setTargetAtTime(0, t, .5); old.s.stop(t + 3); } const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; s.loop = true; g.gain.value = 0; g.gain.setTargetAtTime(.34, t, .8); s.connect(g).connect(this.master); s.start(); this.track = { n, s, g }; }
}
