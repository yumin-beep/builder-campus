import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { url } from './base.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';

const draco = new DRACOLoader().setDecoderPath(url('draco/'));
export const gltf = new GLTFLoader().setDRACOLoader(draco);
const TL = new THREE.TextureLoader();

const TILE = ['brick', 'block', 'jang', 'roof', 'terr', 'woodD', 'woodL', 'prints', 'floral', 'paver', 'vinyl', 'check', 'plank', 'asph', 'stone'];
const EMIT = { glow: 1.35, neon: 4.2, glowlow: .75, wire: .3 };
const SURF = { matte: [.88, 0], satin: [.42, 0], gloss: [.12, 0], metal: [.36, 1], leaf: [.62, 0], brick: [.85, 0], block: [.85, 0], jang: [.4, 0], roof: [.8, 0], terr: [.3, 0], woodD: [.5, 0], woodL: [.5, 0], prints: [.7, 0], floral: [.8, 0], paver: [.55, 0], vinyl: [.24, 0], check: [.12, 0], plank: [.34, 0], stone: [.5, 0], asph: [.5, 0] };

// 구운 조명만 쓰고, 환경 반사는 그 자리 밝기만큼만 섞음
const LM_PATCH = /* glsl */`
#ifdef USE_LIGHTMAP
  vec3 lmE = texture2D( lightMap, vLightMapUv ).rgb * lightMapIntensity;
  irradiance += lmE;
  float lmL = dot( lmE, vec3( .3333 ) );
#else
  float lmL = 1.;
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
  radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * clamp( lmL * 1.6 + .12, 0., 1. );
#endif
`;

export async function loadWorld({ scene, renderer, small, onProgress, reflect }) {
  const data = await fetch(url('world.json')).then(r => r.json());
  const probes = await fetch(url('probes.json')).then(r => r.json());
  const total = data.zones.length + TILE.length + 1; let done = 0;
  const tick = () => onProgress?.(++done / total);
  const tex = (p, srgb = true) => TL.loadAsync(url(p)).then(t => { t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; tick(); return t; });
  const [glb, tiles, lms] = await Promise.all([
    gltf.loadAsync(url('world.glb')).then(g => { tick(); return g; }),
    Promise.all(TILE.map(n => tex(`t/${n}.webp`).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = small ? 4 : 12; return [n, t]; }))).then(Object.fromEntries),
    Promise.all(data.zones.map(n => tex(`l/${n}${small ? '_s' : ''}.webp`).then(t => { t.channel = 1; t.anisotropy = 4; return [n, t]; }))).then(Object.fromEntries),
  ]);
  const shared = { uTime: { value: 0 }, tReflect: { value: null }, uReflM: { value: new THREE.Matrix4() }, uRefl: { value: reflect ? 1 : 0 }, uRain: { value: 1 } };
  const zones = {}; const mats = []; let street = null;
  const root = glb.scene; scene.add(root);
  for (const g of [...root.children]) {
    const zone = g.name.split('_')[0]; (zones[zone] ||= []).push(g);
    g.traverse(m => {
      if (!m.isMesh) return;
      const cls = m.material.name; let mat;
      if (EMIT[cls]) { mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: cls === 'glow' ? THREE.DoubleSide : THREE.FrontSide }); mat.color.setScalar(EMIT[cls]); }
      else if (cls === 'glass') mat = new THREE.MeshBasicMaterial({ color: '#bcd8ff', transparent: true, opacity: .09, depthWrite: false });
      else {
        const [r, me] = SURF[cls] || [.8, 0];
        mat = new THREE.MeshStandardMaterial({ vertexColors: true, map: tiles[cls] || null, roughness: r, metalness: me, lightMap: lms[zone], lightMapIntensity: Math.PI * data.maxv, side: cls === 'leaf' ? THREE.DoubleSide : THREE.FrontSide });
        mat.userData.zone = zone;
        mat.onBeforeCompile = s => {
          s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', LM_PATCH);
          if (cls === 'asph') patchAsphalt(s, shared);
        };
        mat.customProgramCacheKey = () => 'lm' + (cls === 'asph' ? 'a' : '');
        if (cls === 'asph') street = m;
      }
      m.material = mat; mats.push(mat); m.matrixAutoUpdate = false; m.updateMatrix(); m.userData.cls = cls;
    });
  }
  return { data, probes: makeProbes(probes), zones, mats, street, shared, tiles, lms };
}

function patchAsphalt(s, U) {
  Object.assign(s.uniforms, U);
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp; varying vec4 vRef; uniform mat4 uReflM;')
    .replace('#include <project_vertex>', '#include <project_vertex>\n vWp = ( modelMatrix * vec4( transformed, 1. ) ).xyz; vRef = uReflM * vec4( vWp, 1. );');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
    varying vec3 vWp; varying vec4 vRef; uniform sampler2D tReflect; uniform float uRefl, uTime;
    float h21( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
    float vn( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h21( i ), h21( i + vec2( 1, 0 ) ), f.x ), mix( h21( i + vec2( 0, 1 ) ), h21( i + vec2( 1, 1 ) ), f.x ), f.y ); }
    float fbm( vec2 p ){ return vn( p ) * .5 + vn( p * 2.03 + 7. ) * .28 + vn( p * 4.1 + 3. ) * .15 + vn( p * 8.3 ) * .07; }`)
    .replace('#include <opaque_fragment>', `
    {
      vec2 w = vWp.xz; float n = fbm( w * vec2( .42, .7 ) + 2. );
      float pud = smoothstep( .47, .60, n ) ; float damp = .30 + .25 * vn( w * 1.7 );
      vec3 V = normalize( cameraPosition - vWp ); float fr = .035 + .965 * pow( 1. - max( V.y, 0. ), 4.2 );
      float grain = vn( w * 38. ) - .5, g2 = vn( w * 31. + 9. ) - .5;
      vec2 uv = vRef.xy / vRef.w; float rough = mix( 1., .06, pud );
      vec2 off = vec2( grain, g2 ) * ( .012 * rough + .0016 );
      vec3 r = vec3( 0. ); float lod = mix( 4.2, .4, pud );
      r += textureLod( tReflect, uv + off, lod ).rgb * .4; r += textureLod( tReflect, uv + off * 1.7 + vec2( 0., .018 * rough ), lod + .6 ).rgb * .3; r += textureLod( tReflect, uv + off + vec2( 0., -.022 * rough ), lod + .9 ).rgb * .3;
      float k = mix( damp * fr * 1.35, min( 1., fr * 1.5 + .05 ), pud ) * uRefl;
      outgoingLight = outgoingLight * mix( 1., .55, pud ) + r * k;
    }
    #include <opaque_fragment>`);
}

function makeProbes({ x0, dx, nx, ys, sh }) {
  const a = new Float32Array(sh), ny = ys.length, out = new Float32Array(27);
  // three 좌표 (x, z) → 바닥 격자 보간
  return (x, z) => {
    const u = THREE.MathUtils.clamp((x - x0) / dx, 0, nx - 1.001), i = Math.floor(u), fx = u - i, y = -z;
    let j = 0; while (j < ny - 2 && y > ys[j + 1]) j++;
    const fy = THREE.MathUtils.clamp((y - ys[j]) / (ys[j + 1] - ys[j]), 0, 1);
    for (let k = 0; k < 27; k++) {
      const A = a[(j * nx + i) * 27 + k], B = a[(j * nx + i + 1) * 27 + k], C = a[((j + 1) * nx + i) * 27 + k], D = a[((j + 1) * nx + i + 1) * 27 + k];
      out[k] = (A * (1 - fx) + B * fx) * (1 - fy) + (C * (1 - fx) + D * fx) * fy;
    }
    return out;
  };
}
export const probeLum = s => Math.max(.02, (s[0] + s[1] + s[2]) / 3);
export function probeIrr(s, n, out = new THREE.Color()) {
  const { x, y, z } = n, b = [1, y, z, x, x * y, y * z, 3 * z * z - 1, x * z, x * x - y * y]; const c = [0, 0, 0];
  for (let i = 0; i < 9; i++) for (let k = 0; k < 3; k++) c[k] += s[i * 3 + k] * b[i];
  return out.setRGB(Math.max(0, c[0]), Math.max(0, c[1]), Math.max(0, c[2]));
}

// 하늘: 해 진 직후
export function makeSky() {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, uniforms: { uTime: { value: 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4( mat3( modelViewMatrix ) ) * vec4( position, 1. ); gl_Position = p.xyww; }',
    fragmentShader: /* glsl */`varying vec3 d; uniform float uTime;
      float h( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
      float n( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f*f*(3.-2.*f); return mix( mix( h(i), h(i+vec2(1,0)), f.x ), mix( h(i+vec2(0,1)), h(i+vec2(1,1)), f.x ), f.y ); }
      float fb( vec2 p ){ float a = .5, r = 0.; for( int i = 0; i < 5; i++ ){ r += a * n( p ); p = p * 2.03 + 11.; a *= .5; } return r; }
      void main(){ vec3 v = normalize( d ); float y = v.y;
        vec3 zen = vec3( .006, .016, .060 ), mid = vec3( .018, .046, .145 ), hor = vec3( .050, .082, .185 ), low = vec3( .010, .013, .030 );
        vec3 c = mix( hor, mid, smoothstep( -.02, .24, y ) ); c = mix( c, zen, smoothstep( .16, .62, y ) ); c = mix( low, c, smoothstep( -.28, -.01, y ) );
        c += vec3( .26, .105, .055 ) * exp( -abs( y + .01 ) * 17. ) * smoothstep( .75, -.55, v.x );
        float cl = fb( vec2( atan( v.x, -v.z ) * 3.2 + uTime * .004, y * 11. ) ); cl = smoothstep( .48, .78, cl ) * smoothstep( .02, .12, y ) * smoothstep( .6, .2, y ); c = mix( c, c * .6 + vec3( .070, .060, .095 ), cl * .5 );
        vec2 g = v.xy * 210. / max( .25, abs( v.z ) ); float s = h( floor( g ) ); vec2 q = fract( g ) - .5; c += step( .9965, s ) * smoothstep( .3, .0, length( q ) ) * smoothstep( .16, .42, y ) * ( .35 + .3 * sin( uTime * 1.5 + s * 900. ) ) * ( 1. - cl );
        gl_FragColor = vec4( c, 1. ); }`,
  });
  const s = new THREE.Mesh(new THREE.SphereGeometry(200, 48, 24), m); s.frustumCulled = false; s.renderOrder = -10; return s;
}
