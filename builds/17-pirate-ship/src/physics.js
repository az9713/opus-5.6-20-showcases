// Rigid body ship. 60 hull columns read the wave height. No scripted motion.
import { V, clamp, mix } from './util.js'; import { halfB } from './ship.js'; import * as T from 'three';
const RHO = 1025, G = 9.81;
export class Ship {
  constructor() {
    this.c = []; const nx = 10, x0 = -16.6, x1 = 17.2, dx = (x1 - x0) / nx; for (let i = 0; i < nx; i++) { const x = x0 + (i + .5) * dx, B = halfB(x, 0); for (const k of [-.84, -.5, -.17, .17, .5, .84]) { const z = k * B; let y = 0; while (y > -3.1 && halfB(x, y - .1) > Math.abs(z)) y -= .1; this.c.push({ p: V(x, y, z), A: dx * B / 3, top: x > 9.4 || x < -5.4 ? 5 : 3.2, h: 0, d: 0, hp: null }); } }
    const vol = this.c.reduce((s, c) => s - c.A * c.p.y, 0); this.m = vol * RHO; const cx = this.c.reduce((s, c) => s - c.A * c.p.y * c.p.x, 0) / vol; this.cg = V(cx, -.8, 0); this.I = V(this.m * 3.9 ** 2, this.m * 9.6 ** 2, this.m * 8.9 ** 2);
    this.pos = V(0, 0, 0); this.q = new T.Quaternion(); this.v = V(6, 0, 0); this.w = V(); this.rud = 0; this.sail = 1; this.wind = V(12, 0, 4); this.wet = 0; this.slam = 0; this.hist = [];
  }
  set(x, z, head, sp) { this.pos.set(x, .3, z); this.q.setFromAxisAngle(V(0, 1, 0), -head); this.v.set(Math.cos(head) * sp, 0, Math.sin(head) * sp); this.w.set(0, 0, 0); for (const c of this.c) c.hp = null; this.hist = []; this.wet = this.slam = 0; }
  toWorld(p, o = V()) { return o.copy(p).sub(this.cg).applyQuaternion(this.q).add(this.pos).add(this.cg0 || (this.cg0 = V(this.cg.x * 0, this.cg.y, 0))); }
  points() { return this.c.map(c => { const w = this.toWorld(c.p); return [w.x, w.z]; }).concat(Array.from({ length: 4 }, (_, i) => { const w = this.toWorld(V(19.5 + i, 0, 0)); return [w.x, w.z]; })); }
  heights(buf, dt) { this.c.forEach((c, i) => { const h = buf[i * 4]; if (!Number.isFinite(h)) return; c.vh = c.hp === null || dt <= 0 ? 0 : mix(c.vh || 0, clamp((h - c.hp) / dt, -9, 9), .5); c.hp = h; c.h = h; }); }
  step(dt) {
    const F = V(0, -this.m * G, 0), M = V(), X = V(1, 0, 0).applyQuaternion(this.q), Z = V(0, 0, 1).applyQuaternion(this.q), com = V().copy(this.pos).add(V(0, this.cg.y, 0)), r = V(), f = V(), w = V(); let sub = 0, slam = 0; const spd = this.v.dot(X);
    for (const c of this.c) { this.toWorld(c.p, w); const d = c.h - w.y, H = c.top - c.p.y; if (d <= 0) { c.d = 0; continue; } r.copy(w).sub(com); const vy = this.v.y + this.w.z * r.x - this.w.x * r.z, D = Math.min(d, H), rel = vy - (c.vh || 0); let N = RHO * G * c.A * D; N -= RHO * c.A * (rel * 1.9 + rel * Math.abs(rel) * .30) * Math.min(1, D); f.set(0, N, 0); sub += c.A; F.add(f); M.add(V().crossVectors(r, f)); if (c.p.x > 10 && rel < -1.2) slam += -rel * Math.min(D / 3, 1.4); c.d = d; }
    // drag of the hull, keel, rudder, wind
    const side = this.v.dot(Z), k = sub > 0 ? 1 : 0; F.addScaledVector(X, -k * this.m * (.012 * spd + .0021 * spd * Math.abs(spd))); F.addScaledVector(Z, -k * this.m * (.35 * side + .12 * side * Math.abs(side)));
    const aw = V().copy(this.wind).sub(this.v); aw.y = 0; const al = aw.dot(X), as = aw.dot(Z), L = aw.length(); const thr = this.sail * this.m * (.0036 * L * Math.max(al + .55 * Math.abs(as), .15 * L)); F.addScaledVector(X, thr); const hs = this.sail * this.m * .00085 * L * as + this.m * .00018 * L * as; F.addScaledVector(Z, hs); M.addScaledVector(X, hs * 7); 
    const wl = this.w.clone().applyQuaternion(this.q.clone().invert()), ml = M.applyQuaternion(this.q.clone().invert()); ml.x -= this.I.x * .62 * wl.x; ml.z -= this.I.z * .30 * wl.z; ml.y -= this.I.y * (.45 + .03 * Math.abs(spd)) * wl.y; ml.y -= this.I.y * this.rud * .0105 * spd * (1 + .1 * Math.abs(spd)); 
    wl.x += ml.x / this.I.x * dt; wl.y += ml.y / this.I.y * dt; wl.z += ml.z / this.I.z * dt; this.w.copy(wl.applyQuaternion(this.q)); if (this.w.length() > 1.5) this.w.setLength(1.5); this.v.addScaledVector(F, dt / this.m); if (this.v.length() > 18) this.v.setLength(18); this.pos.addScaledVector(this.v, dt); const a = this.w.length() * dt; if (a > 1e-9) this.q.premultiply(new T.Quaternion().setFromAxisAngle(this.w.clone().normalize(), a)).normalize();
    this.slam = Math.max(this.slam * Math.exp(-dt / .45), clamp(slam / 14, 0, 1.6)); this.wet = Math.max(this.wet * Math.exp(-dt / 3.5), clamp(this.slam, 0, 1)); this.speed = spd; this.hist.push({ p: this.pos.clone(), q: this.q.clone(), s: this.slam, w: this.wet, v: spd }); if (this.hist.length > 4) this.hist.shift();
  }
  // pose k steps before the last step (k may be a fraction)
  pose(k) { const h = this.hist, n = h.length; if (!n) return { p: this.pos.clone(), q: this.q.clone(), s: 0, w: 0, v: 6 }; const x = clamp(n - 1 - k, 0, n - 1), i = Math.min(Math.floor(x), Math.max(n - 2, 0)), t = x - i, a = h[i], b = h[Math.min(i + 1, n - 1)]; return { p: a.p.clone().lerp(b.p, t), q: a.q.clone().slerp(b.q, t), s: mix(a.s, b.s, t), w: mix(a.w, b.w, t), v: mix(a.v, b.v, t) }; }
  matrix(o, po = this) { const p = po.p || this.pos, q = po.q || this.q; return o.compose(p.clone().add(V(0, this.cg.y, 0)).add(this.cg.clone().negate().applyQuaternion(q)), q, V(1, 1, 1)); }
  angles() { const X = V(1, 0, 0).applyQuaternion(this.q), Z = V(0, 0, 1).applyQuaternion(this.q); return { head: Math.atan2(X.z, X.x), pitch: Math.asin(X.y), roll: Math.atan2(Z.y, V(0, 1, 0).applyQuaternion(this.q).y) }; }
}
