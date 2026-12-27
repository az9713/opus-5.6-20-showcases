import * as T from 'three';
import { makeWaterJS, WATER_UNIFORMS, WATER_SRC } from './water.js';
import { bakeTextures } from './textures.js';
import { makeWaterView } from './water-view.js';
import { makeSky, makeSeabed } from './seabed.js';
import { makeProps, bakeShadow } from './props.js';
import { makeFish } from './creatures.js';
import { makeSpray, makeGlass, Bursts } from './powers.js';
import { Post } from './post.js';
import { Hands } from './hands.js';
import { Sound } from './audio.js';
import { Game } from './game.js';
import { COMMON, FSQ_VS } from './glsl.js';
import { SHOTS } from './shots.js';

const Q = new URLSearchParams(location.search), SHOT = SHOTS[Q.get('shot')] ? Q.get('shot') : null;
let seed = 1234567; Math.random = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const v2 = (x = 0, y = 0) => ({ value: new T.Vector2(x, y) }), f = x => ({ value: x }), U = {};
for (const n of WATER_UNIFORMS) U[n] = f(0);
Object.assign(U, { uO: v2(), uD: v2(0, -1), uCam: { value: new T.Vector3() }, uSun: { value: new T.Vector3(-0.165, 0.52, -0.84).normalize() }, uUnder: f(0), uCamT: f(0), uCamWet: f(0),
  uNoise: f(null), uFoam: f(null), uStreak: f(null), uWN: f(null), uSky: f(null), uRes: v2(), uShadow: f(null), uShadowM: { value: new T.Matrix4() },
  uScene: f(null), uDepth: f(null), uGrab: f(null), uNF: v2(0.1, 1200), uFwd: { value: new T.Vector3() }, uInvVP: { value: new T.Matrix4() }, uVPM: { value: new T.Matrix4() }, uLow: f(0), uFoamy: f(0.3), uGlow: f(1) });
U.uPinL.value = 2; U.uPinR.value = 3; U.uPinY.value = 2.5; U.uLf.value = 260; U.uLb.value = 60; U.uBend.value = 1; U.uTime.value = 20;
const msg = document.getElementById('load'), fail = t => { msg.textContent = t; msg.style.display = 'grid'; };
let r; try { r = new T.WebGLRenderer({ antialias: false, powerPreference: 'high-performance', depth: false, stencil: false }); } catch (e) { fail('This game needs WebGL2. Turn on hardware acceleration in the browser.'); throw e; }
r.autoClear = false; r.outputColorSpace = T.LinearSRGBColorSpace; r.info.autoReset = false; r.debug.checkShaderErrors = Q.has('shot') || Q.has('debug'); document.body.prepend(r.domElement);
const gl = r.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.__gpu = gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
const cam = new T.PerspectiveCamera(64, 16 / 9, .1, 1200), hcam = new T.PerspectiveCamera(64, 16 / 9, .02, 5); cam.rotation.order = 'YXZ';
const opaque = new T.Scene(), water = new T.Scene(), glassS = new T.Scene(), sprayS = new T.Scene(), handS = new T.Scene(), ribS = new T.Scene();
bakeTextures(r, U); const W = makeWaterJS(U); makeSky(U, opaque); makeSeabed(U, opaque); const props = makeProps(U, opaque, W.bedH); bakeShadow(r, U, props); const fish = makeFish(U, opaque), view = makeWaterView(U, water), glass = makeGlass(U, glassS), spray = makeSpray(U, sprayS), bursts = new Bursts(U, sprayS), hands = new Hands(U, handS, ribS), sound = new Sound(), post = new Post(r, U);
const G = new Game(U, W, { opaque, props, glass, bursts, hands, sound });

// quality: the scale moves by itself; L switches between high and low
let high = Q.get('q') !== 'low', scale = +(Q.get('scale') || 1), fixed = Q.has('scale') || !!SHOT; const lim = () => high ? [.6, 1.2] : [.45, .7];
function resize() { const w = innerWidth, h = innerHeight; r.setPixelRatio(1); r.setSize(w, h); post.msaa = high ? 4 : 0; post.size(Math.max(Math.round(w * scale), 16), Math.max(Math.round(h * scale), 16)); for (const c of [cam, hcam]) { c.aspect = w / h; c.updateProjectionMatrix(); } }
function quality() { spray.air.geometry.instanceCount = high ? 6400 : 2600; fish.geometry.instanceCount = high ? 2600 : 1200; if (!fixed) scale = high ? 1 : .7; resize(); }
addEventListener('resize', resize); quality();

// input
const list = document.getElementById('keys'); let t0 = 0, playing = !SHOT;
const look = (x, y) => { G.yaw -= x * .0021; G.pitch = Math.min(Math.max(G.pitch - y * .0021, -1.45), 1.45); G.sway[0] = Math.min(Math.max(G.sway[0] - x * .00012, -.04), .04); G.sway[1] = Math.min(Math.max(G.sway[1] + y * .00012, -.04), .04); };
if (playing) {
  const el = r.domElement, lock = () => { sound.start(); if (document.pointerLockElement !== el) { const p = el.requestPointerLock?.(); p?.catch?.(() => { }); } }; let freed = false; // freed: the player had the mouse lock and gave it back
  const letGo = () => { G.key = {}; G.lmb = G.rmb = false; if (G.held) G.drop(); };
  document.addEventListener('pointerlockchange', () => { freed = document.pointerLockElement !== el; if (freed) { letGo(); fail('Mouse released. Click to continue.'); } else msg.style.display = 'none'; list.classList.toggle('on', freed); });
  addEventListener('mousedown', e => { lock(); e.preventDefault(); if (freed) return; if (e.button === 0) G.lmb = true; if (e.button === 2) { G.rmb = true; if (!G.held) G.grab(); } });
  addEventListener('mouseup', e => { if (e.button === 0) G.lmb = false; if (e.button === 2) { G.rmb = false; G.drop(); } });
  addEventListener('mousemove', e => { if (document.pointerLockElement === el || (!freed && (G.lmb || G.rmb))) look(e.movementX, e.movementY); }); addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('keydown', e => { if (e.repeat) return; if (e.code === 'Escape') { document.exitPointerLock(); return; } if (freed) return; sound.start(); G.key[e.code] = true; if (e.code === 'KeyQ') G.tornado(); if (e.code === 'KeyE') G.clap(); if (e.code === 'KeyL') { high = !high; quality(); } if (['Space', 'KeyW', 'KeyA', 'KeyS', 'KeyD', 'Tab'].includes(e.code)) e.preventDefault(); });
  addEventListener('keyup', e => { G.key[e.code] = false; }); addEventListener('blur', letGo);
}
function render() {
  const s = G.shake * G.shake * .06, t = G.t; cam.position.copy(G.eye()); if (!G.surf && G.mode === 'open') cam.position.y += Math.abs(Math.sin(G.bob)) * .055 * (G.step || 0); cam.rotation.set(G.pitch + s * Math.sin(t * 47), G.yaw + s * Math.sin(t * 39 + 1), G.roll + s * .7 * Math.sin(t * 53 + 2)); cam.updateMatrixWorld();
  U.uCam.value.copy(cam.position); U.uCamT.value = G.ts(cam.position)[0]; U.uVPM.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); U.uInvVP.value.copy(U.uVPM.value).invert(); cam.getWorldDirection(U.uFwd.value);
  const under = U.uUnder.value > .5; view.walls.visible = U.uW.value > .05; view.sea.visible = under || cam.position.y > 36; spray.air.visible = !under && U.uW.value > 1; spray.under.visible = under;
  r.info.reset(); r.setRenderTarget(post.scn); r.clear(); r.render(opaque, cam); post.copyScene(); r.render(water, cam);
  if (glass.bub.visible || glass.col.visible) { post.grabMain(); r.setRenderTarget(post.main); r.render(glassS, cam); } r.render(sprayS, cam);
  const rb = hands.h.some(h => h.amt.value > .02); ribS.visible = rb; if (rb) { post.grabMain(); r.setRenderTarget(post.main); }
  r.clearDepth(); hands.camM.value.copy(cam.matrixWorld); r.render(handS, hcam); if (rb) r.render(ribS, hcam);
  post.flash.value = G.flash * .75; post.drip.value = G.drip; post.finish();
}
let last = 0, ema = 16, chk = 0, n = 0; const dts = [];
function frame(now) {
  requestAnimationFrame(frame); const ms = Math.min(now - last || 16, 200); last = now;
  if (SHOT) { render(); if (++n === 6) window.__ready = true; return; }
  dts.push(ms); if (dts.length > 2000) dts.shift(); const st = Math.min(ms / 1000, .05); G.update(st); render();
  ema += (ms - ema) * .05; if (!fixed && now - chk > 900 && n > 60) { chk = now; const [a, b] = lim(), o = scale; if (ema > 18.6) scale = Math.max(a, scale - .07); else if (ema < (scale < 1 ? 14.5 : 11) && scale < b) scale = Math.min(b, scale + .035); if (Math.abs(o - scale) > .001) resize(); }
  if (++n === 3) { window.__ready = true; t0 = now; list.classList.add('on'); setTimeout(() => { if (msg.style.display === 'none') list.classList.remove('on'); }, 8000); }
}
// test access: read-only state, the water parity check and the GPU timer
window.__game = { G, U, glass, opaque, view, sound, get s() { return { mode: G.mode, W: U.uW.value, lean: U.uLean.value, Lf: U.uLf.value, D: U.uD.value.toArray(), pos: G.pos.toArray(), yaw: G.yaw, pitch: G.pitch, roll: G.roll, held: !!G.held, whales: G.whales.map(w => ({ st: w.st, p: w.p.toArray() })), torn: G.torn.a, lifted: G.lifted, surf: !!G.surf, tent: G.tent.t, attacks: G.attacks || 0, pose: G.poseName, scale, high, keys: list.classList.contains('on'), sound: sound.level(), lastSplash: G.lastSplash && G.lastSplash.t, t: G.t, calls: r.info.render.calls, tris: r.info.render.triangles, lock: !!document.pointerLockElement }; }, dts,
  parity() { // the GLSL and the JavaScript water functions at the same 256 points
    const N = 256, a = new Float32Array(N * 4), b = new Float32Array(N * 4); for (let i = 0; i < N; i++) { a.set([Math.random() * 300 - 50, Math.random() * 44, i % 2 ? 1 : -1, Math.random() * 80 - 40], i * 4); } const ta = new T.DataTexture(a, N, 1, T.RGBAFormat, T.FloatType); ta.needsUpdate = true;
    const rt = new T.WebGLRenderTarget(N, 1, { type: T.FloatType, depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), m = new T.ShaderMaterial({ uniforms: { ...U, ta: { value: ta } }, depthTest: false, vertexShader: FSQ_VS, fragmentShader: COMMON + `uniform sampler2D ta; void main(){ vec4 p=texelFetch(ta,ivec2(gl_FragCoord.xy),0); gl_FragColor=vec4(waterHalf(p.x,p.y,p.z),waterCrest(p.x,p.z),waterMid(p.x),bedH(p.x,p.w)); }` }); post.draw(m, rt); r.readRenderTargetPixels(rt, 0, 0, N, 1, b); r.setRenderTarget(null);
    let e = 0, mx = 0; for (let i = 0; i < N; i++) { const [t, y, s, z] = a.slice(i * 4, i * 4 + 4), j = [W.waterHalf(t, y, s), W.waterCrest(t, s), W.waterMid(t), W.bedH(t, z)]; j.forEach((v, k) => { e = Math.max(e, Math.abs(v - b[i * 4 + k])); mx = Math.max(mx, Math.abs(v)); }); } return { points: N, maxError: e, maxValue: mx }; },
  async gpuMs(k = 40) { const x = gl.getExtension('EXT_disjoint_timer_query_webgl2'); if (!x) return null; const o = []; for (let i = 0; i < k; i++) { await new Promise(requestAnimationFrame); const q = gl.createQuery(); gl.beginQuery(x.TIME_ELAPSED_EXT, q); render(); gl.endQuery(x.TIME_ELAPSED_EXT); while (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) await new Promise(requestAnimationFrame); if (!gl.getParameter(x.GPU_DISJOINT_EXT)) o.push(gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6); } o.sort((a, b) => a - b); return { median: o[o.length >> 1], p90: o[Math.floor(o.length * .9)] }; },
  goto(p, yaw, pitch) { G.pos.set(...p); G.yaw = yaw; G.pitch = pitch; G.vel.set(0, 0, 0); } };
if (SHOT) SHOTS[SHOT](G, U, T, W);
(async () => { const vis = []; for (const s of [glassS, opaque]) s.traverse(o => { if (!o.visible) { vis.push(o); o.visible = true; } }); for (const [s, c] of [[opaque, cam], [water, cam], [glassS, cam], [sprayS, cam], [handS, hcam], [ribS, hcam]]) { r.setRenderTarget(post.main); await r.compileAsync(s, c); } for (const o of vis) o.visible = false; msg.style.display = 'none'; requestAnimationFrame(frame); })();
