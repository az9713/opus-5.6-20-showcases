// film time -> shot, fight time (tau), slider, technique switches, camera. Pure JavaScript.
import { curve, sm, clamp, lerp } from './util.js';
export const FPS = 30, INTRO = 8, TERM = 16, PLAY = 3, RES = 15.4, OUTRO = 12, OUT_GO = 7.6, DUR = INTRO + 10 * TERM + OUTRO, FRAMES = DUR * FPS;
// flag = the switch of the renderer that the term changes; show = 1: the technique is an overlay of the real scene data
export const TERMS = [
  { id: 'fog', name: 'Volumetric fog', say: 'Mist that glows in firelight and moonlight', off: 'No fog', on: 'Fog' },
  { id: 'ao', name: 'Ambient occlusion', say: 'Soft shade where two surfaces come close', off: 'No occlusion', on: 'Occlusion' },
  { id: 'dof', name: 'Depth of field', say: 'One distance is sharp, the rest is soft', off: 'All sharp', on: 'Lens blur' },
  { id: 'wire', name: 'Polygon mesh', say: 'Every surface is a net of flat triangles', off: 'Final picture', on: 'Triangles', show: 1 },
  { id: 'rig', name: 'Skeletal rig', say: 'Hidden bones that bend the mesh', off: 'Final picture', on: 'Bones', show: 1 },
  { id: 'tex', name: 'Textures', say: 'Painted detail that lies on the bare shape', off: 'Bare shape', on: 'Textures' },
  { id: 'part', name: 'Particles', say: 'Many tiny sprites make sparks, embers and ash', off: 'No particles', on: 'Particles' },
  { id: 'hit', name: 'Hitboxes', say: 'Plain shapes that tell the game who is hit', off: 'Final picture', on: 'Hit shapes', show: 1 },
  { id: 'cloth', name: 'Cloth simulation', say: 'Fabric that swings, folds and falls by itself', off: 'Stiff cloth', on: 'Simulated' },
  { id: 'grade', name: 'Color grading', say: 'One last color change sets the mood', off: 'Neutral', on: 'Graded' }];
const ALL = { fog: 1, ao: 1, dof: 1, tex: 1, part: 1, cloth: 1, grade: 1, wire: 0, rig: 0, hit: 0 };
export const shotAt = t => t < INTRO ? 0 : t >= INTRO + 10 * TERM ? 11 : 1 + Math.floor((t - INTRO) / TERM + 1e-6);
export const shotStart = k => k === 0 ? 0 : INTRO + (k - 1) * TERM;
export const tauLen = k => k === 0 ? INTRO : k === 11 ? OUTRO - OUT_GO : PLAY + TERM - RES;
export const tauOf = (k, x) => k === 0 ? x : k === 11 ? Math.max(0, x - OUT_GO) : x < PLAY ? x : x < RES ? PLAY : PLAY + x - RES;
const PA = curve([[4.5, 0], [6.5, .86], [7.5, .86], [9.6, .27], [10.6, .27], [12.0, .54], [14.0, .54], [15.1, 0]]);
export const slider = (k, x) => { if (k < 1 || k > 10 || x <= 4.5 || x >= 15.1) return -1; const p = clamp(PA(x)); return TERMS[k - 1].show ? 1 - p : p; };
// order in which the last shot switches the techniques on
export const BUILD = [['wire', .5], ['rig', 1.15], ['hit', 1.8], ['cloth', 2.5], ['tex', 3.15], ['ao', 3.8], ['fog', 4.45], ['part', 5.1], ['dof', 5.75], ['grade', 6.4]];
export function sides(t) { const ALL_ON = { ...ALL }; const k = shotAt(t), x = t - shotStart(k); if (k === 0) return { sx: 0, on: ALL_ON }; if (k === 11) { const s = { ...ALL_ON }; for (const [n, a] of BUILD) s[n] = x >= a ? 1 : 0; const late = x >= 3.15 ? 0 : 1; s.wire = late * (x >= .5 ? 1 : 0); s.rig = s.rig * (x < 2.5 ? 1 : 0); s.hit = s.hit * (x < 2.5 ? 1 : 0); return { sx: 0, on: s }; }
  const T = TERMS[k - 1], q = slider(k, x); if (T.show) { const on = { ...ALL_ON, [T.id]: 1 }; return q < 0 ? { sx: 0, on: ALL_ON } : { sx: q, off: ALL_ON, on }; } return q < 0 ? { sx: 0, on: ALL_ON } : { sx: q, off: { ...ALL_ON, [T.id]: 0 }, on: ALL_ON }; }
