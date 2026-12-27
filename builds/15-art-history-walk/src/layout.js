// The ground plan. It is the same in each style. Metres, y up, the path runs to -z. One world is L metres long.
import { clamp, mix, ss } from './util.js';
export const L = 40, SEA = -3.6, END = L + 15.5, HW = 1.75; // HW = half width of the path
export const HOUSE = { x: -14, z: -55, y: 3.8, a: .36 }; // a = turn of the front
export const GATE = { w: 2.5, h: 3.1 }; // half width, height of the opening
const B = [[0, -L], [0, -L - 6.5], [-4.5, -L - 8.5], [-12.6, -51.2]], bez = t => { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t; return [a * B[0][0] + b * B[1][0] + c * B[2][0] + d * B[3][0], a * B[0][1] + b * B[1][1] + c * B[2][1] + d * B[3][1]]; };
const BP = []; { let l = 0, p = null; for (let i = 0; i <= 60; i++) { const q = bez(i / 60); if (p) l += Math.hypot(q[0] - p[0], q[1] - p[1]); BP.push([q[0], q[1], l]); p = q; } } export const BL = BP[60][2];
export const px = z => z > 0 || z < -L ? 0 : -1.5 * (1 - Math.cos(z / L * Math.PI * 2)) / 2; // the same formula is in pathAt() in glsl.js
// centre line: s -> [x, z, heading], heading 0 = -z, positive = to the right
export function line(s) { const f = q => { if (q <= L) return [px(-q), -q]; const l = Math.min((q - L), BL); let i = 1; while (i < 60 && BP[i][2] < l) i++; const a = BP[i - 1], b = BP[i], k = (l - a[2]) / (b[2] - a[2]); return [mix(a[0], b[0], k), mix(a[1], b[1], k)]; }; const a = f(s - .05), b = f(s + .05), c = f(s); return [c[0], c[1], Math.atan2(b[0] - a[0], -(b[1] - a[1]))]; }
// signed distance from the centre line (right = +) and position along it
export function info(x, z) { if (z >= -L) return [x - px(z), -z]; let m = 1e9, r = [x, -z]; for (let i = 0; i < 60; i++) { const a = BP[i], b = BP[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], k = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)), ex = x - a[0] - dx * k, ez = z - a[1] - dz * k, d = ex * ex + ez * ez; if (d < m) { m = d; r = [Math.sqrt(d) * Math.sign(dx * ez - dz * ex || 1), L + mix(a[2], b[2], k)]; } } return r; }
export const pathY = s => s <= L ? .3 * Math.sin(Math.PI * clamp(s / L)) ** 2 : HOUSE.y * ss(L + 2.5, L + BL - 2, s);
const h2 = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
export const vn = (x, z) => { const i = Math.floor(x), j = Math.floor(z), a = x - i, b = z - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return mix(mix(h2(i, j), h2(i + 1, j), u), mix(h2(i, j + 1), h2(i + 1, j + 1), u), v); };
export const fb = (x, z, o = 4) => { let s = 0, a = .5, k = 1; for (let i = 0; i < o; i++) { s += a * vn(x * k + i * 7.3, z * k - i * 3.1); a *= .5; k *= 2.03; } return s; };
export function ground(x, z) {
  const [d, s] = info(x, z), dl = Math.max(0, -d - 2.3), dr = Math.max(0, d - 2.1);
  let h = 3.0 * (1 - Math.exp(-dl * dl / 42)) + (fb(x * .22, z * .22) - .47) * 1.1 * ss(0, 4, dl) + 6 * ss(18, 60, dl) - 7.2 * ss(1.2, 17, dr + 2.4 * (fb(x * .1 + 9, z * .1) - .5)) + (fb(x * .3, z * .3) - .47) * .5 * ss(0, 3, dr);
  h = mix(-7, h, ss(-104, -66, z + 8 * fb(x * .05, 3)));
  const r = Math.hypot(x - HOUSE.x, (z - HOUSE.z) * 1.05); h = mix(h, HOUSE.y, ss(11.4, 9.2, r)); const e = ss(HW + 1.6, HW * .8, Math.abs(d)); return mix(h, pathY(s), z < 12 ? e : 0);
}
// places of the objects: x, z, size
export const PINE = { x: 6.2, z: -29, s: 1 }, PINE2 = { x: 5.6, z: -10.5, s: 1.25 }, OLIVE = { x: -9.2, z: -23, s: 1 }, CYP = [[-19.5, -61, 8.5], [-9.6, -62.5, 7.2], [-6.2, -55.5, 5.2], [-4.1, -58, 4.0], [-24, -52, 7]];
export const GATE_PTS = [-1, 1].flatMap(x => [-.2, GATE.h + 1.6].flatMap(y => [-.4, .4].map(z => [x * (GATE.w + 1.3), y, z])));
