import * as T from 'three'; import { U } from './glsl.js'; import { bake } from './tex.js'; import { City, makeGround } from './city.js'; import { View, makeSky } from './post.js'; import { RNG } from './util.js'; import { Game } from './game.js';
const Q = new URLSearchParams(location.search), shot = Q.get('shot'), film = !!shot || Q.has('test');
T.ColorManagement.enabled = false; const msg = document.getElementById('load'); let R;
try { R = new T.WebGLRenderer({ antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: film }); } catch (e) { msg.textContent = 'This game needs WebGL2. Turn on hardware acceleration in the browser.'; throw e; }
R.outputColorSpace = T.LinearSRGBColorSpace; R.autoClear = false; R.info.autoReset = true; R.setPixelRatio(1); R.debug.checkShaderErrors = Q.has('debug') || film; document.body.prepend(R.domElement);
const gl = R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.__gpu = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); R.setClearColor(0, 1);
setTimeout(() => { Math.random = RNG(777); bake(R); const scene = new T.Scene(), trans = new T.Scene(); scene.matrixWorldAutoUpdate = true; const view = new View(R, scene, trans); window.game = new Game({ R, scene, trans, view, Q, shot, msg, U }); }, 30);
