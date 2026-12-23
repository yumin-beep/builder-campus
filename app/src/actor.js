import * as THREE from 'three';
import { gltf } from './world.js';
import { url } from './base.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const D2R = Math.PI / 180, _e = new THREE.Euler(), _q = Q(), _q2 = Q(), _v = V(), _m = new THREE.Matrix4();
const damp = THREE.MathUtils.damp, clamp = THREE.MathUtils.clamp, sin = Math.sin, cos = Math.cos;

const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 4, 64, 64, 62); r.addColorStop(0, 'rgba(0,0,0,.95)'); r.addColorStop(.35, 'rgba(0,0,0,.62)'); r.addColorStop(.7, 'rgba(0,0,0,.18)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const blobGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);

/** 게임 리그(41본)를 코드로 움직임. 각도는 '모델 축 기준 도' 단위이고 부모 회전을 따라감 */
export class Actor {
  static async load(name, o = {}) { const g = await gltf.loadAsync(url(`c/${name}.glb`)); return new Actor(g.scene, o); }
  constructor(model, { lift = 1, rim = 1 } = {}) {
    this.root = new THREE.Group(); this.model = model; model.scale.setScalar(.01); this.root.add(model); this.yaw = 0; this.speed = 0; this.phase = Math.random() * 6; this.t = Math.random() * 100; this.w = { walk: 0, run: 0, sit: 0, talk: 0, wave: 0, type: 0, cheer: 0, sad: 0, look: 0 }; this.goal = { ...this.w }; this.sitH = 0; this.lookYaw = 0; this.lookPitch = 0; this.lookAt = null; this.blink = 0;
    this.uSH = { value: new Float32Array(27) }; this.uLift = { value: lift }; this.uRim = { value: rim }; this.mats = [];
    model.updateMatrixWorld(true); this.b = {};
    model.traverse(n => {
      if (n.isBone) this.b[n.name] = { n, L: n.quaternion.clone(), p: n.position.clone() };
      if (n.isSkinnedMesh) {
        n.frustumCulled = false; const m = n.material = new THREE.MeshStandardMaterial({ map: n.material.map, roughness: .72, metalness: 0 }); m.map.anisotropy = 8; this.mats.push(m);
        m.onBeforeCompile = s => {
          Object.assign(s.uniforms, { uSH: this.uSH, uLift: this.uLift, uRim: this.uRim });
          s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uSH[27]; uniform float uLift, uRim;\nvec3 shE( vec3 n ){ float b[9]; b[0] = 1.; b[1] = n.y; b[2] = n.z; b[3] = n.x; b[4] = n.x*n.y; b[5] = n.y*n.z; b[6] = 3.*n.z*n.z-1.; b[7] = n.x*n.z; b[8] = n.x*n.x-n.y*n.y; vec3 c = vec3( 0. ); for( int i = 0; i < 9; i++ ) c += vec3( uSH[i*3], uSH[i*3+1], uSH[i*3+2] ) * b[i]; return max( c, vec3( 0. ) ); }')
            .replace('#include <lights_fragment_maps>', `vec3 wn = inverseTransformDirection( geometryNormal, viewMatrix ); vec3 e0 = shE( wn ); vec3 amb = vec3( uSH[0], uSH[1], uSH[2] );
              irradiance += ( e0 * 1.05 + amb * .18 + vec3( .020, .026, .040 ) ) * PI * uLift;
              #if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
              radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * clamp( dot( e0, vec3( 1.5 ) ) + .1, 0., 1. );
              #endif`)
            .replace('#include <opaque_fragment>', 'float rm = pow( 1. - max( dot( normalize( vViewPosition ), normal ), 0. ), 3.2 ); outgoingLight += diffuseColor.rgb * rm * ( vec3( .16, .24, .46 ) * .55 + vec3( uSH[0], uSH[1], uSH[2] ) * 1.3 ) * uRim * ( .35 + .65 * max( inverseTransformDirection( normal, viewMatrix ).y, 0. ) );\n#include <opaque_fragment>');
        };
        m.customProgramCacheKey = () => 'actor';
      }
    });
    for (const k in this.b) { const o = this.b[k]; o.Wp = o.n.parent.getWorldQuaternion(Q()); o.WpI = o.Wp.clone().invert(); }
    // 바인드 자세에서 팔을 몸 옆으로 내림
    const pos = n => this.b[n].n.getWorldPosition(V());
    for (const s of ['l', 'r']) {
      const sg = s === 'l' ? 1 : -1, dir = pos('hand_' + s).sub(pos('upperarm_' + s)).normalize(); const side = Math.sign(dir.x) || sg;
      this.b['upperarm_' + s].base = Q().setFromUnitVectors(dir, V(side * .2, -1, .03).normalize()); this.b['upperarm_' + s].side = side;
    }
    this.hip = pos('thigh_l').y; this.knee = pos('calf_l').y; this.height = pos('head').y; this.legL = this.hip - pos('foot_l').y; this.sideL = Math.sign(pos('thigh_l').x) || 1;
    this.pelvisUp = V(0, 1, 0).applyQuaternion(this.b.pelvis.WpI); this.pelvisR = V(1, 0, 0).applyQuaternion(this.b.pelvis.WpI); this.unit = this.b.pelvis.n.parent.getWorldScale(V()).x;
    this.blobs = [0, 1, 2].map(i => { const m = new THREE.Mesh(blobGeo, new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, opacity: i ? .55 : .42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.renderOrder = 1; m.scale.setScalar(i ? .34 : 1.05); if (i) m.scale.z = .42; this.root.add(m); return m; });
  }
  get pos() { return this.root.position; }
  set(b, x = 0, y = 0, z = 0) { const a = this.A[b] || (this.A[b] = [0, 0, 0]); a[0] += x; a[1] += y; a[2] += z; }
  update(dt, probes) {
    dt = Math.min(dt, .05); this.t += dt; const t = this.t, w = this.w, g = this.goal;
    g.walk = this.speed > .1 ? 1 : 0; g.run = clamp((this.speed - 2.6) / 1.6, 0, 1);
    for (const k in w) w[k] = damp(w[k], g[k], k === 'walk' ? 11 : 7, dt);
    const L = this.legL, amp = 27 + 17 * w.run, stride = 4 * L * sin(amp * D2R) * (1 + .28 * w.run); this.phase += this.speed / stride * Math.PI * 2 * dt; const p = this.phase;
    this.A = {}; const S = (b, x, y, z) => this.set(b, x, y, z), W = w.walk * (1 - w.sit), R = w.run * W, I = 1 - W, sit = w.sit;
    const sl = this.sideL; // 왼다리가 +x
    // --- 걷기/뛰기
    if (W > .001) for (const [s, o] of [['l', 0], ['r', Math.PI]]) {
      const c = cos(p + o), sw = sin(p + o); // c>0: 앞
      const lift = Math.max(0, -sw); S('thigh_' + s, -W * (amp * c - 4 - 10 * R * lift - 6 * R)); S('calf_' + s, W * (7 + (38 + 48 * R) * Math.pow(lift, 1.2) + 9 * Math.max(0, sw) * (1 - R))); S('foot_' + s, W * (-(c > 0 ? 9 * c : 0) + 16 * Math.max(0, -c) * lift + 5 * c));
      const ac = cos(p + o + Math.PI); S('upperarm_' + s, -W * ((21 + 24 * R) * ac - 2)); S('lowerarm_' + s, -W * (16 + 58 * R + 11 * ac)); S('clavicle_' + s, 0, W * 4 * ac * (s === 'l' ? -1 : 1) * sl, 0);
    }
    const bob = W * (.014 + .03 * R) * cos(2 * p + .5), tw = sin(p) * 0 + cos(p);
    S('pelvis', W * (3 + 7 * R), -W * (6 + 5 * R) * tw * sl, W * 2.4 * sin(p) * sl); S('spine_03', W * (1 + 6 * R), W * (7 + 7 * R) * tw * sl, -W * 1.5 * sin(p) * sl); S('spine_01', 0, W * 2.5 * tw * sl, 0); S('head', -W * (3 + 9 * R), -W * 2.4 * tw * sl, 0);
    // --- 가만히
    const br = sin(t * 1.7); S('spine_02', -.8 * br); S('spine_04', -1.1 * br); S('head', .9 * br); S('clavicle_l', 0, 0, .8 * br); S('clavicle_r', 0, 0, -.8 * br);
    const sh = I * (1 - sit); const ws = sin(t * .43) + .4 * sin(t * .27); S('pelvis', 0, 1.6 * ws * sh, .9 * ws * sh); S('spine_02', 0, -1 * ws * sh, -1.3 * ws * sh); S('thigh_l', 0, 0, -.9 * ws * sh); S('thigh_r', 0, 0, -.9 * ws * sh);
    S('lowerarm_l', -9 * I * (1 - sit) - 2 * br); S('lowerarm_r', -9 * I * (1 - sit) - 2 * br);
    // --- 앉기
    if (sit > .001) {
      for (const s of ['l', 'r']) { const k = (s === 'l' ? 1 : -1) * sl; S('thigh_' + s, -84 * sit, -k * 6 * sit, k * 4 * sit); S('calf_' + s, 82 * sit); S('foot_' + s, 2 * sit); S('upperarm_' + s, -24 * sit * (1 - w.type), 0, 0); S('lowerarm_' + s, -44 * sit * (1 - w.type), k * -22 * sit, 0); }
      S('spine_01', -3 * sit); S('spine_03', 5 * sit); S('head', -2 * sit);
    }
    // --- 말하기 / 손짓
    if (w.talk > .001) { const k = w.talk, a = sin(t * 3.1), b = sin(t * 2.3 + 1); S('head', 3 * sin(t * 5.2) * k, 4 * b * k, 2.5 * a * k); S('upperarm_r', -16 * k + 7 * a * k, 0, 0); S('lowerarm_r', (-52 + 16 * b) * k, 14 * a * k, 0); S('hand_r', 14 * b * k); S('spine_03', 0, 3 * b * k, 0); }
    if (w.type > .001) { const k = w.type; for (const s of ['l', 'r']) { const f = s === 'l' ? 0 : 1.7, q = (s === 'l' ? 1 : -1) * sl; S('upperarm_' + s, -36 * k, 0, 0); S('lowerarm_' + s, (-56 + 3 * sin(t * 11 + f * 3)) * k, q * -14 * k, 0); S('hand_' + s, 9 * Math.max(0, sin(t * 13 + f * 2)) * k); } S('head', 9 * k, 3 * sin(t * .7) * k, 0); S('spine_03', 6 * k); }
    if (w.wave > .001) { const k = w.wave, q = this.b.upperarm_r.side; S('upperarm_r', -18 * k, 0, q * 128 * k); S('lowerarm_r', 0, 0, q * (26 + 24 * sin(t * 9)) * k); S('head', 0, 0, 5 * k); }
    if (w.cheer > .001) { const k = w.cheer; for (const s of ['l', 'r']) { const q = this.b['upperarm_' + s].side; S('upperarm_' + s, -14 * k, 0, q * (146 + 10 * sin(t * 13)) * k); S('lowerarm_' + s, 0, 0, q * 18 * k); } S('head', -10 * k); S('spine_03', -6 * k); }
    if (w.sad > .001) { const k = w.sad; S('head', 26 * k); S('neck_01', 8 * k); S('spine_03', 13 * k); S('spine_02', 6 * k); S('clavicle_l', 5 * k); S('clavicle_r', 5 * k); }
    // --- 시선
    let ly = 0, lp = 0; if (this.lookAt) { _v.copy(this.lookAt).sub(this.root.position); const a = Math.atan2(_v.x, _v.z) - this.yaw; ly = clamp(Math.atan2(sin(a), cos(a)) / D2R, -68, 68); lp = clamp(-Math.atan2(_v.y - this.height * 1.02 - (this.sitH ? this.sitH - this.hip : 0), Math.hypot(_v.x, _v.z)) / D2R, -30, 32); if (Math.abs(a) > 2.4 && Math.abs(Math.atan2(sin(a), cos(a))) > 2.2) ly = 0; }
    else if (I > .5) { ly = 13 * sin(t * .31) * Math.max(0, sin(t * .17)); lp = 2 * sin(t * .4); }
    this.lookYaw = damp(this.lookYaw, ly, 5, dt); this.lookPitch = damp(this.lookPitch, lp, 5, dt); S('head', this.lookPitch * .6, this.lookYaw * .55, 0); S('neck_01', this.lookPitch * .25, this.lookYaw * .25, 0); S('spine_04', 0, this.lookYaw * .16, 0);
    // --- 귀·꼬리
    const ef = Math.pow(Math.max(0, sin(t * .9 + 2)), 30); S('ear_l', -6 * R, 0, 10 * ef); S('ear_r', -6 * R, 0, -7 * Math.pow(Math.max(0, sin(t * .73)), 30));
    for (let i = 1; i <= 6; i++) S('tail_0' + i, (sit ? 0 : 2 * sin(t * 1.1 + i * .5)) + (i < 3 ? -4 * R : 5 * R), (6 + 5 * W) * sin(t * (1.3 + W * 3) - i * .62) * (.5 + i * .12), 0);
    // --- 적용
    for (const k in this.b) {
      const o = this.b[k], a = this.A[k]; if (!a && !o.base) { continue; }
      _q.identity(); if (a) _q.setFromEuler(_e.set(a[0] * D2R, a[1] * D2R, a[2] * D2R, 'YXZ')); if (o.base) _q.multiply(o.base);
      o.n.quaternion.copy(o.L).premultiply(_q2.copy(o.WpI).multiply(_q).multiply(o.Wp));
    }
    const drop = sit * (this.sitH - this.hip + .07); const run = W * (-.018 - .03 * R) + bob; const pl = this.b.pelvis; pl.n.position.copy(pl.p).addScaledVector(this.pelvisUp, (run + drop) / this.unit).addScaledVector(this.pelvisR, sl * W * .012 * sin(p) / this.unit);
    this.root.rotation.y = this.yaw;
    if (probes) this.uSH.value.set(probes(this.root.position.x, this.root.position.z));
    const [b0, b1, b2] = this.blobs; b0.position.y = .012; b0.material.opacity = .46 - .1 * sit; b0.scale.set(.95, 1, .95 + .15 * W);
    for (const [m, s] of [[b1, 'l'], [b2, 'r']]) { this.b['foot_' + s].n.getWorldPosition(_v); this.root.worldToLocal(_v); m.position.set(_v.x, .014, _v.z + .06); m.material.opacity = .6 * clamp(1 - (_v.y - .1) * 5, 0, 1); }
  }
  face(x, z, dt, k = 10) { const a = Math.atan2(x, z); let d = a - this.yaw; d = Math.atan2(sin(d), cos(d)); this.yaw += d * (1 - Math.exp(-k * dt)); }
}
