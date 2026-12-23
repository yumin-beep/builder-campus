import * as THREE from 'three';

const FSQ = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4( position.xy, 0., 1. ); }';
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); tri.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));

/** 젖은 바닥 반사 → 본 장면(MSAA) → 블룸 → 틸트시프트·톤매핑 */
export class Pipeline {
  constructor(renderer, scene, camera, { small, reflect }) {
    Object.assign(this, { r: renderer, scene, camera, small, reflect });
    const HF = THREE.HalfFloatType; this.main = new THREE.WebGLRenderTarget(4, 4, { type: HF, samples: small ? 2 : 4 });
    this.refl = new THREE.WebGLRenderTarget(4, 4, { type: HF, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    this.mips = Array.from({ length: small ? 5 : 6 }, () => [new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false }), new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false })]);
    this.fsScene = new THREE.Scene(); this.fsCam = new THREE.Camera(); this.quad = new THREE.Mesh(tri); this.quad.frustumCulled = false; this.fsScene.add(this.quad);
    const mk = (f, u) => new THREE.ShaderMaterial({ vertexShader: FSQ, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.down = mk(`varying vec2 u; uniform sampler2D t; uniform vec2 px; uniform float first;
      vec3 s( vec2 o ){ vec3 c = texture2D( t, u + o * px ).rgb; if( first > .5 ){ float l = max( c.r, max( c.g, c.b ) ); c *= 1. / ( 1. + l * .12 ); c = min( c, vec3( 24. ) ); } return c; }
      void main(){ vec3 c = s( vec2( 0. ) ) * .125; c += ( s( vec2( -1, -1 ) ) + s( vec2( 1, -1 ) ) + s( vec2( -1, 1 ) ) + s( vec2( 1, 1 ) ) ) * .125; c += ( s( vec2( -2, 0 ) ) + s( vec2( 2, 0 ) ) + s( vec2( 0, -2 ) ) + s( vec2( 0, 2 ) ) ) * .0625; c += ( s( vec2( -2, -2 ) ) + s( vec2( 2, -2 ) ) + s( vec2( -2, 2 ) ) + s( vec2( 2, 2 ) ) ) * .03125; gl_FragColor = vec4( c, 1. ); }`,
      { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.up = mk(`varying vec2 u; uniform sampler2D t, b; uniform vec2 px; uniform float k;
      void main(){ vec3 c = texture2D( t, u ).rgb * 4.; c += ( texture2D( t, u + vec2( px.x, 0 ) ).rgb + texture2D( t, u - vec2( px.x, 0 ) ).rgb + texture2D( t, u + vec2( 0, px.y ) ).rgb + texture2D( t, u - vec2( 0, px.y ) ).rgb ) * 2.; c += texture2D( t, u + px ).rgb + texture2D( t, u - px ).rgb + texture2D( t, u + px * vec2( 1, -1 ) ).rgb + texture2D( t, u + px * vec2( -1, 1 ) ).rgb; gl_FragColor = vec4( texture2D( b, u ).rgb + c / 16. * k, 1. ); }`,
      { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } });
    this.comp = mk(`varying vec2 u; uniform sampler2D t, bl, b1, b2; uniform float exposure, time, tilt, focus, fade, sat; uniform vec2 res;
      #include <common>
      #define toneMappingExposure 1.
      vec3 agxC( vec3 x ){ vec3 x2 = x * x, x4 = x2 * x2; return 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232; }
      vec3 agx( vec3 c ){ const mat3 A = mat3( .842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104 );
        const mat3 B = mat3( 1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116 );
        c = A * c; c = clamp( ( log2( max( c, 1e-10 ) ) + 12.47393 ) / ( 4.026069 + 12.47393 ), 0., 1. ); c = agxC( c );
        float l = dot( c, vec3( .2126, .7152, .0722 ) ); c = pow( max( c, 0. ), vec3( 1.22 ) ); l = dot( c, vec3( .2126, .7152, .0722 ) ); c = l + sat * ( c - l ); c = B * c; return clamp( c, 0., 1. ); }
      float h( vec2 p ){ return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
      void main(){
        float d = abs( u.y - focus ); float k = smoothstep( .20, .62, d ) * tilt;
        vec3 c = texture2D( t, u ).rgb; vec3 s1 = texture2D( b1, u ).rgb, s2 = texture2D( b2, u ).rgb;
        c = mix( c, s1, smoothstep( 0., .5, k ) ); c = mix( c, s2, smoothstep( .4, 1., k ) );
        c += texture2D( bl, u ).rgb * .034; c *= exposure;
        vec2 q = u - .5; c *= 1. - dot( q, q ) * .55;
        c = agx( c ); c += ( h( u * res + fract( time ) * 61. ) - .5 ) * .016; c = mix( vec3( .066, .086, .14 ), c, fade ); gl_FragColor = vec4( c, 1. ); }`,
      { t: { value: null }, bl: { value: null }, b1: { value: null }, b2: { value: null }, exposure: { value: 1.75 }, time: { value: 0 }, tilt: { value: 1 }, focus: { value: .45 }, fade: { value: 0 }, sat: { value: 1.26 }, res: { value: new THREE.Vector2() } });
    this.vcam = new THREE.PerspectiveCamera(); this.pass = 0;
  }
  setSize(w, h, dpr) {
    this.r.setPixelRatio(dpr); this.r.setSize(w, h, false); const W = Math.round(w * dpr), H = Math.round(h * dpr); this.main.setSize(W, H); this.comp.uniforms.res.value.set(W, H);
    this.refl.setSize(Math.round(W * .5), Math.round(H * .5)); let a = W, b = H; for (const [p, q] of this.mips) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); p.setSize(a, b); q.setSize(a, b); }
  }
  fs(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.fsScene, this.fsCam); }
  mirror(shared, hide) {
    const c = this.camera, v = this.vcam; c.updateMatrixWorld(); if (c.position.y < .05) return;
    // y=0 평면에 뒤집은 카메라
    const p = new THREE.Vector3().setFromMatrixPosition(c.matrixWorld), rot = new THREE.Matrix4().extractRotation(c.matrixWorld), look = new THREE.Vector3(0, 0, -1).applyMatrix4(rot).add(p);
    v.position.set(p.x, -p.y, p.z); v.up.set(0, 1, 0).applyMatrix4(rot).reflect(new THREE.Vector3(0, 1, 0)); v.lookAt(look.x, -look.y, look.z); v.far = c.far; v.near = c.near; v.updateMatrixWorld(); v.projectionMatrix.copy(c.projectionMatrix);
    shared.uReflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0).applyMatrix4(v.matrixWorldInverse), cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), m = v.projectionMatrix.elements;
    const q = new THREE.Vector4((Math.sign(cp.x) + m[8]) / m[0], (Math.sign(cp.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]); cp.multiplyScalar(2 / cp.dot(q)); m[2] = cp.x; m[6] = cp.y; m[10] = cp.z + 1 - .002; m[14] = cp.w;
    hide.forEach(o => { o.visible = false; }); this.r.setRenderTarget(this.refl); this.r.clear(); this.r.render(this.scene, v); hide.forEach(o => { o.visible = true; }); shared.tReflect.value = this.refl.texture;
  }
  render(time, shared, hide) {
    const r = this.r; if (this.reflect) this.mirror(shared, hide);
    r.setRenderTarget(this.main); r.clear(); r.render(this.scene, this.camera);
    let src = this.main.texture, w = this.main.width, h = this.main.height; this.mips.forEach(([p], i) => { this.down.uniforms.t.value = src; this.down.uniforms.px.value.set(1 / w, 1 / h); this.down.uniforms.first.value = i ? 0 : 1; this.fs(this.down, p); src = p.texture; w = p.width; h = p.height; });
    for (let i = this.mips.length - 2; i >= 0; i--) { const lo = i === this.mips.length - 2 ? this.mips[i + 1][0] : this.mips[i + 1][1]; this.up.uniforms.t.value = lo.texture; this.up.uniforms.b.value = this.mips[i][0].texture; this.up.uniforms.px.value.set(1 / lo.width, 1 / lo.height); this.fs(this.up, this.mips[i][1]); }
    const U = this.comp.uniforms; U.t.value = this.main.texture; U.bl.value = this.mips[0][1].texture; U.b1.value = this.mips[0][0].texture; U.b2.value = this.mips[1][0].texture; U.time.value = time; this.fs(this.comp, null);
  }
}
