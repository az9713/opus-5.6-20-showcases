// Six shots. Each one starts from its own fixed state and runs PRE seconds before the first picture.
import { V, mix, ss } from './util.js';
export const FPS = 30, DT = 1 / 60, PRE = 14;
const D = Math.PI / 180, dir = (az, el) => V(Math.cos(az * D) * Math.cos(el * D), Math.sin(el * D), Math.sin(az * D) * Math.cos(el * D));
const base = { sea: 3, seaDir: -.35, swDir: 2.75, wind: [14.5, -4.5], keyI: 1.0, amb: [.026, .034, .043], haze: [.033, .042, .050], fog: 1.7, cov: .5, expo: 1.0, sky: 1, rain: 1, lamp: 1, mtn: 0, flashes: [], tint: [1, 1, 1], T0: 193 };
// az = 0 is the bow direction, 90 is starboard
export const SHOTS = [
  { ...base, id: 'side', dur: 6, moon: [-63.9, 23.3], sky: .62, mtn: .04, still: 3.24, flashes: [3.17, 3.5], bolt: { az: -81, r: 1500, top: 760, seed: 25 }, cam: t => ({ eye: V(-31.8 + t * 1.5, 7.6, 72.5 - t * .8), at: V(3 + t * 1.5, 17.2, 0), fov: 38 }) },
  { ...base, id: 'bow', dur: 6, T0: 220, moon: [62, 34], keyI: .95, sky: .46, amb: [.022, .029, .037], mtn: .30, expo: 1.0, rain: 1.6, still: 3.7, cov: .44, cam: t => ({ eye: V(30.5 - t * .5, 4.5 + t * .12, 14.9 - t * .3), at: V(8.6 - t * .2, 8.9, .5), fov: 45 }) },
  { ...base, id: 'helm', dur: 6, T0: 340, moon: [-62, 30], sky: .8, mtn: .57, expo: 1.05, still: 2.5, on: 1, cam: t => ({ eye: V(-10.55 + t * .1, 7.4, .4), at: V(10, 7.95 + .05 * t, .2), fov: 58 }) },
  { ...base, id: 'top', dur: 5, T0: 460, moon: [150, 42], keyI: 1.25, sky: 1, mtn: .1, expo: 1.15, still: 2.5, flashes: [3.6], cam: t => ({ eye: V(-30 + t * 2.2, 60 - t * 1.0, 27 - t * 1.0), at: V(4.5 + t * .3, 6, -1.5), fov: 47 }) },
  { ...base, id: 'stern', dur: 6, T0: 580, moon: [-57, 31], sky: .85, mtn: .76, expo: 1.0, still: 3.0, cam: t => ({ eye: V(-46 + t * 1.0, 9.8 + t * .1, 26.4 + t * .5), at: V(-8.2, 11.3, -1.7), fov: 38 }) },
  { ...base, id: 'front', dur: 6, T0: 700, moon: [171, 17], sky: 1.0, mtn: .43, expo: 1.0, still: 3, flashes: [1.6, 4.9], bolt: { az: 159, r: 1700, top: 800, seed: 8 }, cam: t => ({ eye: V(60 - t * 3.2, 4.4 + t * .1, -17 + t * .9), at: V(0, 14.5 - t * .15, .5), fov: 40 }) }];
export const DUR = SHOTS.reduce((s, a) => s + a.dur, 0), FRAMES = Math.round(DUR * FPS), REF = { a: 0, b: 1, c: 2, d: 4 };
export const locate = t => { let i = 0, a = 0; while (i < SHOTS.length - 1 && t >= a + SHOTS[i].dur - 1e-6) a += SHOTS[i++].dur; return { i, t: t - a, t0: a }; };
export const moonDir = s => dir(...s.moon), azDir = (az, r) => V(Math.cos(az * D) * r, 0, Math.sin(az * D) * r);
// lightning lights the scene for 3 frames, then a weak rest
export const flashAt = (s, t) => { let f = 0; for (const a of s.flashes) { const k = Math.floor((t - a) * FPS + .001); if (k >= 0 && k < 7) f = Math.max(f, [1, .45, .8, .16, .08, .04, .02][k]); } return f; };
