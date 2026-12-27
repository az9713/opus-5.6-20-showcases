// One source for scene, sound, render and tests. No three.js here.
export const FPS = 30, DUR = 40, FRAMES = FPS * DUR;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
// monotone cubic curve (Fritsch-Carlson): no overshoot, no jump
export function curve(p) {
  const n = p.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]));
  for (let i = 0; i < n; i++) { const a = d[i - 1], b = d[i]; m.push(i === 0 || i === n - 1 ? 0 : a * b <= 0 ? 0 : 2 * a * b / (a + b)); }
  return t => { if (t <= p[0][0]) return p[0][1]; if (t >= p[n - 1][0]) return p[n - 1][1]; let i = 0; while (t > p[i + 1][0]) i++; const h = p[i + 1][0] - p[i][0], s = (t - p[i][0]) / h, s2 = s * s, s3 = s2 * s; return p[i][1] * (2 * s3 - 3 * s2 + 1) + m[i] * h * (s3 - 2 * s2 + s) + p[i + 1][1] * (3 * s2 - 2 * s3) + m[i + 1] * h * (s3 - s2); };
}
export const SHOTS = [['dawn', 0, 4, 'Year 0'], ['macro', 4, 8, 'Year 1'], ['young', 8, 14, 'Year 5 to 15'], ['storm', 14, 20, 'Year 30'], ['summer', 20, 27, 'Year 50'], ['autumn', 27, 32, 'Year 70'], ['snow', 32, 36, 'Year 85'], ['spring', 36, 40, 'Year 100']];
export const T_IMPACT = 2.35, T_BREAK = 17.3, FLASH = [[14.9, .5], [17.18, 1], [18.75, .7]]; // lightning: time, strength
export const age = curve([[0, 0], [4, 0], [8, 1], [9, 5], [13.5, 15], [14.6, 29.2], [17.3, 30], [19.5, 31], [20.8, 49], [26.4, 51.5], [27.6, 69], [31.4, 71.5], [32.6, 84], [35.2, 86.3], [36.45, 99.5], [37.2, 100], [40, 100]]);
export const yearText = t => t < 4 ? 0 : Math.max(1, Math.round(age(t)));
// leaves: grow = size after the winter, aut = colour change, fall = part of the leaves that has gone
export const grow = curve([[0, 1], [10.9, 1], [10.95, 0], [11.6, 1], [13.3, 1], [13.35, 0], [14.1, 1], [33, 1], [33.05, 0], [35.75, 0], [37.2, .92], [40, .97]]);
export const aut = curve([[9.1, 0], [10.0, 1], [10.92, 1], [10.94, 0], [11.8, 0], [12.6, 1], [13.32, 1], [13.34, 0], [26.7, 0], [28.0, .93], [31, 1], [33.01, 1], [33.04, 0], [40, 0]]);
export const fall = curve([[9.9, 0], [10.85, 1], [10.92, 1], [10.94, 0], [12.5, 0], [13.28, 1], [13.32, 1], [13.34, 0], [27.6, 0], [28.6, .10], [31.2, .30], [32.7, 1], [33.02, 1], [33.05, 0], [40, 0]]);
export const snow = curve([[31.9, 0], [33.4, 1], [35.2, 1], [36.3, 0], [40, 0]]);
export const wet = curve([[13.9, 0], [15, 1], [19.6, 1], [20.8, 0], [40, 0]]);
export const rain = curve([[13.9, 0], [14.7, 1], [19.3, 1], [20.2, 0], [40, 0]]);
export const wind = curve([[0, .10], [8, .10], [9, .22], [13.6, .3], [14.8, .85], [16.9, 1], [17.6, 1.05], [19.4, .85], [20.6, .12], [26.6, .12], [27.8, .34], [31.5, .38], [32.6, .14], [36, .08], [40, .08]]);
export const flash = t => FLASH.reduce((s, [a, g]) => { const x = t - a; return s + (x < 0 ? 0 : g * (Math.exp(-x * 16) + (x > .11 ? .75 * Math.exp(-(x - .11) * 9) : 0) + (x > .3 ? .35 * Math.exp(-(x - .3) * 5) : 0))); }, 0);
// camera: one axis (it looks along -z to the tree). Only distance, height and tilt change. fz = focus distance
const K = [ // t, z, y, x, targetY, fov, aperture, focus
  [0, 1.55, .26, .0, .62, 38, .004, 1.55], [1.5, 1.35, .21, .0, .42, 37, .004, 1.35], [2.7, .8, .12, .0, .06, 33, .0045, .8], [4.0, .345, .068, .0, .036, 30, .0036, .345], [7.4, .305, .066, .004, .046, 30, .0034, .305], [8.0, .36, .085, .0, .075, 30, .0034, .36], [9.2, 3.3, .62, -.05, .72, 32, .010, 3.3], [13.4, 9.6, 1.15, -.1, 2.35, 34, .014, 9.6], [14.8, 15.0, 1.75, -.1, 3.5, 39, .010, 14.6], [19.4, 14.0, 1.6, -.1, 3.55, 39, .010, 13.9], [21.0, 20.5, 1.9, -.2, 5.5, 37, .012, 20], [26.4, 15.5, 1.6, -.9, 4.3, 37, .012, 15], [28.0, 28.0, 4.6, -.2, 6.7, 37, .012, 25], [31.4, 26.2, 5.0, -.1, 6.6, 37, .012, 24], [33.2, 28.5, 10.6, -.1, 5.9, 38, .012, 28], [35.2, 27.0, 10.2, -.1, 6.0, 38, .012, 26], [36.35, 26.5, 4.6, -.1, 6.9, 37, .012, 25], [38.7, 2.66, .125, -.66, .09, 32, .005, .56], [39.4, 2.42, .070, -.648, .048, 30, .0032, .31], [40, 2.385, .066, -.646, .046, 30, .0030, .275]];
const cz = curve(K.map(k => [k[0], Math.log(k[1])])), cc = [2, 3, 4, 5, 6].map(i => curve(K.map(k => [k[0], k[i]]))), cf = curve([...K.map(k => [k[0], k[7]]), [37.6, 5.2], [38.2, 2.7]].sort((a, b) => a[0] - b[0]).map(k => [k[0], Math.log(k[1])]));
export const cam = t => ({ z: Math.exp(cz(t)), y: cc[0](t), x: cc[1](t), ty: cc[2](t), fov: cc[3](t), ap: cc[4](t), fz: Math.exp(cf(t)) });
