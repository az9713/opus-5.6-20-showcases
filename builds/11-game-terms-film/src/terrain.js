// ground height. Water level is y = 0. Pure JavaScript.
import { vn, fbm, sm, G } from './util.js';
export const POOLS = [[-1.4, 6.5, 5.0, 2.2], [2.9, 4.6, 1.7, .75], [-5.6, 1.6, 2.1, .9], [5.6, 7.6, 2.4, 1.0], [6.8, 1.2, 1.9, .7], [-7.8, 6.2, 2.0, 1.1], [1.5, -4.6, 2.6, .8], [-3.6, -4.0, 2.2, .7], [-1.2, 10.6, 5, .9]];
export function gh(x, z) { const r = Math.hypot(x, z - 1), far = sm(5.5, 13, r); let h = .085 + .10 * (vn(x * .9, z * .9, 3) - .5) + .05 * (vn(x * 2.7, z * 2.7, 5) - .5); h += far * (.55 * vn(x * .28, z * .28, 1) + .30 * Math.pow(vn(x * .8, z * .8, 2), 2) - .10); let p = 0; for (const [a, b, c, d] of POOLS) p = Math.max(p, 1 - Math.hypot((x - a) / c, (z - b) / d) + .55 * (vn(x * 1.1, z * 1.1, 8) - .5)); h -= .30 * sm(-.05, .45, p) * (1 + far); if (r > 40) h += sm(40, 150, r) * 22 * vn(x * .018, z * .018, 9); return h; }
// small lumps: only for the visible mesh
export const micro = (x, z) => { const n = vn(x * 6.5, z * 6.5, 11), b = 1 - Math.abs(2 * vn(x * 3.6, z * 3.6, 12) - 1); return .045 * (n - .5) + .05 * b * b * vn(x * 1.3, z * 1.3, 13) + .018 * vn(x * 17, z * 17, 14); };
