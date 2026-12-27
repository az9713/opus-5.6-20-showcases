// Pure physics, units: rs = 1, c = 1 (one time unit = rs/c = 0.985 s for a hole of 100 000 suns). No three.js, so node can test it.
export const RS = 2.953e8, TU = RS / 2.99792458e8, C = 2.99792458e8, BC2 = 27 / 4;
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(a[0], a[1], a[2]);
export const river = r => Math.sqrt(1 / r); // speed of the falling frame (Painleve-Gullstrand)
// Orbit table for one camera radius: u = 1/r over the angle phi, for each start angle psi (0 = towards the hole). Finer near the shadow edge.
export const psiC = r0 => Math.atan(Math.sqrt(BC2 / (r0 * r0 - BC2 * (1 - 1 / r0)))), PMAX = 3.5 * Math.PI, TW = 1024, TH = 512;
export const psiOf = (x, pc) => { const y = 2 * x - 1, k = Math.abs(y) ** 3; return y < 0 ? pc - k * pc : pc + k * (Math.PI - pc); };
export function table(r0) { const U = new Float32Array(TW * TH), F = new Float32Array(TW), pc = psiC(r0), h = PMAX / (TH - 1), f = u => 1.5 * u * u - u;
  for (let i = 0; i < TW; i++) { const ps = Math.min(Math.max(psiOf((i + .5) / TW, pc), .0005), Math.PI - .0005); let u = 1 / r0, w = Math.cos(ps) / Math.sin(ps) / r0, end = 0, inf = 40, done = 0;
    for (let j = 0; j < TH; j++) { U[j * TW + i] = done === 1 ? 0 : done === 2 ? 1.6 : Math.min(u, 1.6); if (done) continue; const n = w > .15 || u > .5 ? 6 : 2, d = h / n;
      for (let q = 0; q < n && !done; q++) { const a1 = f(u), u2 = u + d / 2 * w, w2 = w + d / 2 * a1, a2 = f(u2), u3 = u + d / 2 * w2, w3 = w + d / 2 * a2, a3 = f(u3), u4 = u + d * w3, w4 = w + d * a3, a4 = f(u4), un = u + d / 6 * (w + 2 * w2 + 2 * w3 + w4), wn = w + d / 6 * (a1 + 2 * a2 + 2 * a3 + a4); if (un <= 0) { inf = j * h + q * d + d * u / (u - un); done = 1; } else if (un > 1.5) done = 2; u = un; w = wn; } }
    F[i] = done === 2 ? -1 : inf; }
  return { U, F, pc }; }
// One light path, RK4, backwards from the camera. x = place, d = view direction in the falling frame. Same formula as the shader.
export function trace(x, d, eps = .02, rmax = 1e4) { const r0 = len(x), v = river(r0), dr = dot(x, d) / r0, E = 1 + v * dr; let p = [...x], q = d.map((a, i) => a + v * x[i] / r0); const cr = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]], h2 = dot(cr, cr), b = Math.sqrt(h2) / Math.abs(E);
  if (E <= 0) return { cap: true, b, E }; const acc = p => { const r = len(p), k = -1.5 * h2 / r ** 5; return p.map(a => a * k); }, add = (a, b, k) => a.map((z, i) => z + b[i] * k); let out = r0 > 1;
  for (let i = 0; i < 200000; i++) { const r = len(p); if (r > 1.02) out = true; if (out && r < 1.0005) return { cap: true, b, E }; if (r > rmax && dot(p, q) > 0) { const l = len(q); return { cap: false, b, E, dir: q.map(a => a / l) }; } const h = eps * r, a1 = acc(p), p2 = add(p, q, h / 2), q2 = add(q, a1, h / 2), a2 = acc(p2), p3 = add(p, q2, h / 2), q3 = add(q, a2, h / 2), a3 = acc(p3), p4 = add(p, q3, h), q4 = add(q, a3, h), a4 = acc(p4); p = p.map((a, i) => a + h / 6 * (q[i] + 2 * q2[i] + 2 * q3[i] + q4[i])); q = q.map((a, i) => a + h / 6 * (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i])); }
  return { cap: true, b, E }; }
export const secondsLeft = r => 2 / 3 * r ** 1.5 * TU; // free fall from rest at infinity, own clock
// Free motion in the river model. x in rs, w = velocity against the falling frame. acc = own thrust. Returns the step of the own clock and of the far clock.
export function fall(x, w, acc, dt) { const r = len(x), v = river(r), n = x.map(a => a / r), wr = dot(w, n); // river field -v n : gradient along n is +v/(2r), across is -v/r
  const g = Math.max(1 - dot(w, w), .02), s = Math.sqrt(g); for (let i = 0; i < 3; i++) { const par = wr * n[i], per = w[i] - par; w[i] += dt * (-(v / (2 * r)) * par * 1 + (v / r) * per * 1) ; } const wa = dot(w, acc); for (let i = 0; i < 3; i++) w[i] += dt * s * (acc[i] - wa * w[i]); const l = len(w); if (l > .96) for (let i = 0; i < 3; i++) w[i] *= .96 / l;
  const o = r; for (let i = 0; i < 3; i++) x[i] += dt * (w[i] - v * n[i]); const r1 = len(x), dr = r1 - o; return { own: dt * s, far: o > 1.0001 ? dt - v / (1 - v * v) * dr : Infinity, signal: o > 1.0001 ? dt - v / (1 - v * v) * dr - dr / (1 - 1 / o) : Infinity }; }
// What a far observer sees: ratio of received to sent frequency for a ship that moves with w against the river.
export function shift(x, w) { const r = len(x), v = river(r), n = x.map(a => a / r), g = 1 / Math.sqrt(Math.max(1 - dot(w, w), .02)); return Math.max(0, 1 - v) / (g * (1 - dot(w, n))); }
