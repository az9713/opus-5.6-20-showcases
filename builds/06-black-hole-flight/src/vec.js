// Small double-precision vectors: planet-centred metres need more than 32 bits.
export const V = { add: (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len: a => Math.hypot(a[0], a[1], a[2]), norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], mix: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t],
  rot: (a, k, t) => { const c = Math.cos(t), s = Math.sin(t), d = (a[0] * k[0] + a[1] * k[1] + a[2] * k[2]) * (1 - c), x = [k[1] * a[2] - k[2] * a[1], k[2] * a[0] - k[0] * a[2], k[0] * a[1] - k[1] * a[0]]; return [a[0] * c + x[0] * s + k[0] * d, a[1] * c + x[1] * s + k[1] * d, a[2] * c + x[2] * s + k[2] * d]; } };
export const basis = (f, up) => { const b = V.mul(V.norm(f), -1), r = V.norm(V.cross(up, b)), u = V.cross(b, r); return { r, u, b, f: V.mul(b, -1) }; };
import { RS } from './physics.js';
export const RP = 200000, NOX = [20 * Math.cos(3.4 * Math.PI / 180), 0, 20 * Math.sin(3.4 * Math.PI / 180)], HDIR = V.norm(V.mul(NOX, -1)); // Nox in hole space; direction from Nox to the hole
export const holeX = p => [NOX[0] + p[0] / RS, NOX[1] + p[1] / RS, NOX[2] + p[2] / RS];
// Camera basis with the hole at (ax, ay) degrees from the picture centre and the disk normal turned by roll degrees (clockwise)
export function lookHole(ax, ay, roll, H = HDIR) { const D = Math.PI / 180, B = basis(H, [0, 0, 1]), n = [Math.sin(roll * D), Math.cos(roll * D)], U = V.add(V.mul(B.u, n[1]), V.mul(B.r, -n[0])), R = V.cross(H, U); // picture axes around the hole direction
  let f = V.rot(H, U, ax * D), r = V.rot(R, U, ax * D); f = V.rot(f, r, -ay * D); return basis(f, V.cross(r, f)); }
