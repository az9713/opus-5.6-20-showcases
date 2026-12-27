import * as T from 'three';
import { clamp, mix, ss } from './util.js';
import { R0, TAU, DEG, pos, polar, halfW, archAt } from './terrain.js';
const V = (x, y, z) => new T.Vector3(x, y, z), UP = V(0, 1, 0);
// automatic route: [angle in degrees, distance from the centre ('o35' = 35 m from the outer shore, 'i35' = inner), height]
const ROUTE = [[-100, 0, 120], [-90, 20, 90], [-80, 10, 62], [-71, 0, 48], [-61, 0, 45], [-54, 14, 30], [-47, 'o42', 7], [-40, 'o42', 5], [-32, 20, 24], [-20, 20, 62], [-8, -10, 95], [4, -20, 108], [13, 'i58', 92], [21, 'i52', 72], [30, 'i64', 38], [38, 'i46', 9], [44, 'i42', 3.2], [50, 'i44', 2.8], [57, -20, 8], [65, 10, 32], [75, 15, 72], [85, -10, 95], [95, 0, 60], [105, 30, 24], [115, 'o44', 7], [125, 5, 20], [135, -10, 52], [147, -20, 102], [159, 0, 135], [171, 20, 95], [181, 0, 45], [191, -20, 15], [201, 0, 9], [211, 15, 32], [221, 0, 70], [233, -10, 62], [245, 5, 92], [254, 0, 118]];
export class Route {
  constructor() { const P = ROUTE.map(([a, d, y]) => { const th = a * DEG; if (typeof d === 'string') { const s = d[0] === 'o' ? 1 : -1; let w = 0; for (let k = -4; k <= 4; k++) w += halfW(th + k * .012, s) / 9; d = s * (w - +d.slice(1)); } return pos(th, d, y); }); this.c = new T.CatmullRomCurve3(P, false, 'centripetal'); this.c.arcLengthDivisions = 1500; this.len = this.c.getLength(); }
  at(s) { return this.c.getPointAt(clamp(s / this.len)); }
  pose(s, v = 150) { const e = 22, p = this.at(s), a = this.at(Math.max(s - e, 0)), b = this.at(Math.min(s + e, this.len)), f = b.clone().sub(a).normalize(), d1 = p.clone().sub(a).normalize(), d2 = b.clone().sub(p).normalize(); const k = d2.sub(d1).multiplyScalar(1 / e), r = f.clone().cross(UP).normalize(), lat = k.dot(r) * v * v / 9.8; return { p, f, roll: clamp(Math.atan(lat * .75), -1.35, 1.35), g: clamp(Math.hypot(lat, k.y * v * v / 9.8) / 3.2) }; }
}
export const quatFrom = (f, roll) => { const r = f.clone().cross(UP).normalize(), u = r.clone().cross(f), m = new T.Matrix4().makeBasis(r, u, f.clone().negate()); return new T.Quaternion().setFromRotationMatrix(m).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), -roll)); };
// arcade flight with a soft push away from ground, rock and the top of the fjord
export class Pilot {
  constructor(TR, towers) { this.TR = TR; this.tw = towers; this.p = V(); this.yaw = 0; this.pitch = 0; this.roll = 0; this.v = 150; this.g = 0; this.thr = .6; this.yr = 0; this.hit = 0; }
  set(o) { this.p.copy(o.p); this.yaw = Math.atan2(o.f.x, -o.f.z); this.pitch = Math.asin(clamp(o.f.y, -1, 1)); this.roll = o.roll; }
  get f() { const c = Math.cos(this.pitch); return V(Math.sin(this.yaw) * c, Math.sin(this.pitch), -Math.cos(this.yaw) * c); }
  clear(p) { let h = p.y - Math.max(this.TR.height(p.x, p.z), 0); const a = archAt(p); if (a > -40) h = Math.min(h, -a * 1.0); for (const t of this.tw) if (p.y < t[3] * 1.25) h = Math.min(h, Math.hypot(p.x - t[0], p.z - t[1]) - t[2] * 1.25); return h; }
  step(dt, k) {
    const x = (k.r ? 1 : 0) - (k.l ? 1 : 0), y = (k.u ? 1 : 0) - (k.d ? 1 : 0), e = (a, b, r) => mix(b, a, Math.exp(-r * dt));
    this.roll = e(this.roll, x * 1.22, x ? 3.4 : 2.3); this.v = e(this.v, k.b ? 250 : 150, 1.1); this.thr = e(this.thr, k.b ? 1 : .55, 4);
    this.yr = e(this.yr, Math.sin(this.roll) * .92, 5); this.yaw += this.yr * dt; this.pitch = e(this.pitch, y * .72, y ? 1.9 : 1.3);
    const f = this.f; let h = this.clear(this.p), push = V(); const look = .75 * this.v, r = f.clone().cross(UP).normalize();
    // rock ahead: turn to the more open side
    const ahead = this.p.clone().addScaledVector(f, look), hA = Math.min(this.clear(ahead), this.clear(this.p.clone().addScaledVector(f, look * .5))); if (hA < 12) { const L = this.clear(this.p.clone().addScaledVector(f, look * .7).addScaledVector(r, -70)), R = this.clear(this.p.clone().addScaledVector(f, look * .7).addScaledVector(r, 70)), n = clamp((12 - hA) / 25); if (Math.max(L, R) > 6 && this.TR.height(ahead.x, ahead.z) > this.p.y - 8) this.yaw += (R > L ? 1 : -1) * n * 1.5 * dt; const hh = this.TR.height(ahead.x, ahead.z); this.pitch = e(this.pitch, clamp((hh + 20 - this.p.y) / look, 0, .8), 2.6 * n); }
    this.hit = 0; if (h < 13 && this.p.y > 9 || h < 5) { const E = 7, gx = this.clear(V(this.p.x + E, this.p.y, this.p.z)) - this.clear(V(this.p.x - E, this.p.y, this.p.z)), gz = this.clear(V(this.p.x, this.p.y, this.p.z + E)) - this.clear(V(this.p.x, this.p.y, this.p.z - E)), l = Math.hypot(gx, gz); if (l > 6) { this.hit = clamp((13 - h) / 13); push.set(gx / l, 0, gz / l).multiplyScalar((13 - h) * 6); } }
    this.p.addScaledVector(f, this.v * dt).addScaledVector(push, dt);
    const gr = Math.max(this.TR.height(this.p.x, this.p.z), 0), min = gr + (gr > .5 ? 5 : 2.1); if (this.p.y < min + 9 && this.pitch < 0) this.pitch *= Math.exp(-dt * 7 * (1 - clamp((this.p.y - min) / 9))); if (this.p.y < min) { this.p.y = gr > 3 ? e(this.p.y, min, 9) : min; if (this.pitch < 0) this.pitch = 0; if (this.p.y < gr + 1.6) this.p.y = gr + 1.6; }
    if (this.p.y > 330) this.pitch = Math.min(this.pitch, mix(.72, -.12, ss(330, 430, this.p.y)));
    const a = archAt(this.p); if (a > -7) { const E = 3, n = V(archAt(V(this.p.x + E, this.p.y, this.p.z)) - archAt(V(this.p.x - E, this.p.y, this.p.z)), archAt(V(this.p.x, this.p.y + E, this.p.z)) - archAt(V(this.p.x, this.p.y - E, this.p.z)), archAt(V(this.p.x, this.p.y, this.p.z + E)) - archAt(V(this.p.x, this.p.y, this.p.z - E))).normalize(); this.p.addScaledVector(n, -(a + 7) * Math.min(1, dt * 10)); this.hit = 1; }
    this.g = e(this.g, clamp(Math.abs(this.yr) * this.v / 9.8 / 9 + Math.abs(y) * .3 + (k.b ? .15 : 0)), 4);
  }
}
// camera positions relative to the jet: [forward, right, up]
export const CAMS = [
  { n: 'Chase', off: [-22, 0, 6], look: [14, 0, 1.5], fov: 58, roll: .30 },
  { n: 'Left side', off: [-7, -18, 5.5], look: [2, 0, .3], fov: 50, roll: .12 },
  { n: 'Low front', off: [17, -13, 1.8], look: [-2, 0, .8], fov: 46, roll: 0 },
  { n: 'Right wing', off: [-9.5, 6.4, 3], look: [20, -3, 0], fov: 66, roll: .74 },
  { n: 'Fly-by', fly: 1, fov: 34, roll: 0 },
  { n: 'Canopy', off: [1.3, 0, 2.15], look: [30, 0, -.6], fov: 72, roll: .9 }];
