import * as T from 'three';
import { VCOMMON, COMMON, FSQ } from './glsl.js'; import { X, U, pose, steps } from './walker.js'; import { PERIODS, CREDIT, CREDIT_T, DUR, FPS, P, BEAT, keyed, sm, lerp, clamp } from './timeline.js'; import { noise3DTexture } from './util.js'; import { makeFigure } from './figure.js'; import { makeWorld } from './world.js'; import { makeGround } from './ground.js'; import { makePost } from './post.js'; import { LOOK, CAM } from './look.js';
const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 1920), H = +(Q.get('h') || 1080), N = +(Q.get('n') || 16), only = Q.get('only');
const cv = document.createElement('canvas'); document.body.append(cv);
const R = new T.WebGLRenderer({ canvas: cv, antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(W, H, false); cv.style.cssText = 'width:100vw;height:100vh;object-fit:contain'; R.autoClear = false; T.ColorManagement.enabled = false; R.outputColorSpace = T.LinearSRGBColorSpace; const gl = R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.__gpu = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : ''; gl.getExtension('EXT_float_blend');
const v3 = () => ({ value: new T.Vector3() }), f = (x = 0) => ({ value: x });
const C = { uT: f(), uU: f(), uCamX: f(), uD: f(14), uSeed: f(), uPass: f(), uFogD: f(.1), uFogH: f(6), uHalo: f(1), uDisc: f(.02), uDiscI: f(0), uStar: f(), uCloud: f(), uWind: f(1), uGap: f(8), uEye: v3(), uSun: v3(), uL: v3(), uSunC: v3(), uZen: v3(), uHor: v3(), uGlow: v3(), uAmbT: v3(), uAmbB: v3(), uCloudC: v3(), uXb: { value: [] }, uFK: { value: [1, 1, 1, .7, .5, 1.3, .7, .12, .1, 0, .12, .1, .1, .1] }, uPL: { value: Array.from({ length: 5 }, () => new T.Vector4()) }, uPC: { value: Array.from({ length: 5 }, () => new T.Vector3()) }, uN3: { value: noise3DTexture() }, uSh: { value: null }, uShM: { value: new T.Matrix4() }, uRes: { value: new T.Vector2(W, H) }, uMirY: f(0), uEarth: { value: new T.Vector2() } };
for (let i = 0; i <= 13; i++) C.uXb.value.push(X(i * P)); // the front of period i passes the figure at i*P
export const cam = t => { const c = CAM(U(t)); return { ...c, x: X(t) + c.ahead }; };
const scene = new T.Scene(); scene.matrixAutoUpdate = false; const camO = new T.PerspectiveCamera(), camS = new T.OrthographicCamera(-9.5, 9.5, 9, -9, .1, 90), camM = new T.PerspectiveCamera();
const HF = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false }, FF = { ...HF, type: T.FloatType, depthBuffer: false };
const rtS = new T.WebGLRenderTarget(2048, 2048, { minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthTexture: new T.DepthTexture(2048, 2048, T.UnsignedIntType) }); C.uSh.value = rtS.depthTexture;
const rtA = new T.WebGLRenderTarget(W, H, HF), rtR = new T.WebGLRenderTarget(W >> 1, H >> 1, HF), acc = new T.WebGLRenderTarget(W, H, FF), accF = new T.WebGLRenderTarget(W, H, FF);
const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
const skyM = new T.Mesh(tri, new T.ShaderMaterial({ uniforms: { ...C, uInvP: { value: new T.Matrix4() }, uInvV: { value: new T.Matrix4() } }, depthWrite: false, depthFunc: T.LessEqualDepth, vertexShader: `varying vec3 vD; uniform mat4 uInvP,uInvV; void main(){ vec4 v=uInvP*vec4(position.xy,1.,1.); vD=mat3(uInvV)*(v.xyz/v.w); gl_Position=vec4(position.xy,.99999,1.); }`, fragmentShader: COMMON + `varying vec3 vD; void main(){ gl_FragColor=vec4(sky(normalize(vD)),1.); }` })); skyM.frustumCulled = false; skyM.renderOrder = 50;
// layer 0: opaque, 1: transparent, 2: foreground
scene.add(skyM); skyM.layers.set(3);
const figure = makeFigure(C); if (!Q.has('nofig')) scene.add(figure.grp);
const ground = makeGround(C, rtR.texture); if (only !== 'walk') scene.add(ground);
const world = makeWorld(C, cam, figure); if (only !== 'walk') scene.add(world.grp);
const addM = new T.Mesh(tri, new T.ShaderMaterial({ uniforms: { a: { value: null }, k: f() }, depthTest: false, depthWrite: false, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, vertexShader: FSQ, fragmentShader: `precision highp float; uniform sampler2D a; uniform float k; void main(){ vec4 c=texelFetch(a,ivec2(gl_FragCoord.xy),0); gl_FragColor=clamp(c,0.,60.)*k; }` })); addM.frustumCulled = false; const scA = new T.Scene(); scA.add(addM); const cam0 = new T.Camera();
const post = makePost(R, C, W, H, acc, accF);
const S3 = (u, a) => u.value.set(a[0], a[1], a[2]);
function frustum(c, eye, k, jx, jy) { // off-axis: the plane z=0 stays fixed, so the lens offset gives depth of field
  const w = c.h * W / H, n = .3, far = 400, s = n / (c.D - (eye[2] || 0)); const l = (c.x - w / 2 - eye[0]) * s, r = (c.x + w / 2 - eye[0]) * s, b = (c.y0 - eye[1]) * s, tp = (c.y0 + c.h - eye[1]) * s, px = (r - l) / W * jx, py = (tp - b) / H * jy;
  k.projectionMatrix.makePerspective(l + px, r + px, tp + py, b + py, n, far); k.projectionMatrixInverse.copy(k.projectionMatrix).invert(); k.matrixAutoUpdate = false; k.matrixWorldAutoUpdate = false; k.matrixWorld.makeTranslation(eye[0], eye[1], c.D); k.matrixWorldInverse.copy(k.matrixWorld).invert(); }
function setTime(t) {
  const u = U(t), L = LOOK(u), c = cam(t); C.uT.value = t; C.uU.value = u; C.uCamX.value = c.x; C.uD.value = c.D;
  for (const [n, v] of [['uFogD', L.fog], ['uFogH', L.fogH], ['uHalo', L.halo], ['uDisc', L.disc], ['uDiscI', L.discI], ['uStar', L.star], ['uCloud', L.cloud], ['uWind', L.wind], ['uGap', L.gap]]) C[n].value = v;
  C.uSun.value.set(L.sx, L.sy, -14).normalize(); C.uL.value.set(L.sx, L.sy + L.lift, -14 * L.back).normalize(); S3(C.uSunC, L.sun); S3(C.uZen, L.zen); S3(C.uHor, L.hor); S3(C.uGlow, L.glow); S3(C.uAmbT, L.ambT); S3(C.uAmbB, L.ambB); S3(C.uCloudC, L.cloudC); C.uMirY.value = lerp(-.12, 0, sm(8.9, 9.1, u)); C.uEarth.value.set(sm(10.72, 11.0, u), lerp(-.22, .010, sm(10.8, 11.75, u)));
  figure.update(t); world.update(t, u, c, L); return { u, L, c };
}
const HALT = (i, b) => { let q = 0, k = 1 / b; for (let n = i; n > 0; n = Math.floor(n / b)) { q += (n % b) * k; k /= b; } return q; };
function lens(i, n) { const a = i * 2.399963, r = Math.sqrt((i + .5) / n); return [Math.cos(a) * r, Math.sin(a) * r]; }
export function renderFrame(t, n = N) {
  for (const r of [acc, accF]) { R.setRenderTarget(r); R.setClearColor(0, 0); R.clear(); } let S;
  for (let i = 0; i < n; i++) {
    const g = n > 1 ? (i + .5) / n - .5 : 0, ts = Math.max(0, t + g * .55 / FPS); S = setTime(ts); const { L, c } = S; C.uSeed.value = i * .61803399 % 1;
    const e = lens(i * 7 % n, n), eye = [c.x + e[0] * c.ap, c.eye + e[1] * c.ap], jx = HALT(i + 1, 2) - .5, jy = HALT(i + 1, 3) - .5;
    // shadow
    const j = lens((i * 5 + 3) % n, n), lv = C.uL.value.clone(), lj = lv.clone().add(new T.Vector3(j[0], j[1], 0).multiplyScalar(.020)).normalize(); camS.position.set(c.x, 1.0, -3).addScaledVector(lj, 42); camS.up.set(0, 1, 0); camS.lookAt(c.x, 1.0, -3); camS.updateMatrixWorld(); camS.updateProjectionMatrix(); C.uShM.value.multiplyMatrices(camS.projectionMatrix, camS.matrixWorldInverse);
    C.uPass.value = 1; camS.layers.set(0); C.uSh.value = null; ground.visible = false; R.setRenderTarget(rtS); R.clear(); R.render(scene, camS); ground.visible = true; C.uSh.value = rtS.depthTexture;
    // mirror
    const wet = S.u > 5.6 && S.u < 10.4; if (wet) { frustum(c, eye, camM, 0, 0); const m = C.uMirY.value; camM.matrixWorldInverse.multiply(new T.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * m, 0, 0, 1, 0, 0, 0, 0, 1)); camM.matrixWorld.copy(camM.matrixWorldInverse).invert(); C.uEye.value.set(eye[0], 2 * m - eye[1], c.D); C.uPass.value = 2; ground.visible = false; R.setRenderTarget(rtR); R.clear(); skyM.material.uniforms.uInvP.value.copy(camM.projectionMatrixInverse); skyM.material.uniforms.uInvV.value.copy(camM.matrixWorld); camM.layers.set(0); R.render(scene, camM); camM.layers.set(3); R.render(scene, camM); camM.layers.set(1); R.render(scene, camM); ground.visible = true; }
    // main
    frustum(c, eye, camO, jx, jy); C.uEye.value.set(eye[0], eye[1], c.D); C.uPass.value = 0; skyM.material.uniforms.uInvP.value.copy(camO.projectionMatrixInverse); skyM.material.uniforms.uInvV.value.copy(camO.matrixWorld); R.setRenderTarget(rtA); R.setClearColor(0, 0); R.clear(); camO.layers.set(0); R.render(scene, camO); camO.layers.set(3); R.render(scene, camO); camO.layers.set(1); R.render(scene, camO);
    addM.material.uniforms.a.value = rtA.texture; addM.material.uniforms.k.value = 1 / n; R.setRenderTarget(acc); R.render(scA, cam0);
    if (world.fgOn) { frustum(c, [c.x, c.eye], camO, jx, jy); R.setRenderTarget(rtA); R.clear(); camO.layers.set(2); R.render(scene, camO); R.setRenderTarget(accF); R.render(scA, cam0); }
  }
  S = setTime(t); post.render(t, S.u, S.L, S.c); }
window.seek = t => { renderFrame(t); gl.finish(); return true; };
window.grab = async () => { const b = await new Promise(r => cv.toBlob(r, 'image/png')); const a = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 32768) s += String.fromCharCode.apply(null, a.subarray(i, i + 32768)); return btoa(s); };
window.info = () => ({ gpu: window.__gpu, tris: R.info.render.triangles, calls: R.info.render.calls, geo: R.info.memory.geometries, tex: R.info.memory.textures, err: gl.getError() });
document.fonts.ready.then(() => { window.__ready = true; if (Q.has('play')) { const t0 = performance.now(); const l = () => { renderFrame((performance.now() - t0) / 1000 % DUR, 1); requestAnimationFrame(l); }; l(); } });
