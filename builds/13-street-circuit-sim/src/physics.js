// Car dynamics. Pure module: no three.js. Units: m, s, N, rad. Forward = (cos yaw, sin yaw) in (x, z); positive steer and positive lateral values point to the right.
export const DT = 1 / 480, G = 9.81, RHO = 1.2;
export const P = { m: 800, Iz: 1150, a: 1.86, b: 1.54, h: .27, tw: 1.60, r: .36, Iw: 1.05, ClA: 5.1, bal: .44, CdA: 1.46, pw: 745e3, mu: 1.86, ls: .105, Fz0: 1960, kp: .105, ap: .125, C: 1.42, brk: 8900, bb: .57, roll: 130, top: [92, 128, 165, 203, 242, 281, 318, 352].map(v => v / 3.6), rmax: 12500, idle: 4200 };
const L = P.a + P.b, B = Math.tan(Math.PI / 2 / P.C), cl = (x, a, b) => x < a ? a : x > b ? b : x;
export const tyre = s => Math.sin(P.C * Math.atan(B * s));
// power share against engine speed: turbo hybrid, flat from 10000 to 12000
const pow = n => n < 10000 ? .30 + .70 * Math.pow(Math.max(n, 0) / 10000, 1.25) : n < 12000 ? 1 : Math.max(0, 1 - (n - 12000) / 900);
export class Car {
  constructor(o = {}) { this.x = this.z = this.yaw = this.vx = this.vy = this.r = 0; this.w = [0, 0, 0, 0]; this.ax = this.ay = 0; this.fz = [0, 0, 0, 0]; this.sx = [0, 0, 0, 0]; this.sy = [0, 0, 0, 0]; this.mug = [1, 1, 1, 1]; this.steer = 0; this.thr = this.brk = 0; this.gear = 1; this.cut = 0; this.rpm = P.idle; this.auto = true; this.tc = this.abs = true; this.drs = 0; this.drsOn = false; this.boost = false; this.bat = 1; this.tow = 0; this.grade = this.bank = 0; this.grip = 1; this.temp = [88, 88, 88, 88]; this.wear = [0, 0, 0, 0]; this.dmg = { fw: 0, rw: 0, sus: [0, 0, 0, 0], off: [0, 0, 0, 0], floor: 0 }; this.t = 0; this.ang = [0, 0, 0, 0]; Object.assign(this, o); }
  get v() { return Math.hypot(this.vx, this.vy); }
  // the largest useful steer angle at the present speed (assist for keyboard and opponents)
  get smax() { const v = Math.max(this.vx, 4), a = (P.mu * .92 * (G + .5 * RHO * P.ClA * v * v / P.m)); return Math.min(.50, L * a / (v * v) + P.ap * 1.05); }
  step(dt = DT) {
    const c = this, D = c.dmg, vx = c.vx, vy = c.vy, r = c.r, q = .5 * RHO * vx * Math.abs(vx), tow = c.tow;
    c.drs += cl((c.drsOn && c.brk < .05 ? 1 : 0) - c.drs, -dt * 8, dt * 5);
    const df = Math.abs(q) * P.ClA * (1 - .12 * tow), dF = df * P.bal * (1 - .72 * D.fw) * (1 - .15 * D.floor), dR = df * (1 - P.bal) * (1 - .55 * D.rw - .2 * c.drs * (1 - D.rw)) * (1 - .15 * D.floor), drag = q * P.CdA * (1 - .34 * tow) * (1 - .17 * c.drs) * (1 + .10 * D.fw - .08 * D.rw);
    // vertical loads: static + downforce + load transfer
    const wt = P.m * G, lx = P.m * c.ax * P.h / L, ly = P.m * c.ay * P.h / P.tw, F = Math.max(wt * P.b / L + dF - lx, 80), R = Math.max(wt * P.a / L + dR + lx, 80), fl = .53;
    const T = [F / 2 + ly * fl, F / 2 - ly * fl, R / 2 + ly * (1 - fl), R / 2 - ly * (1 - fl)];
    // gearbox
    const wr = (c.w[2] + c.w[3]) / 2, gt = P.top[c.gear - 1] / P.r; c.rpm = cl(Math.abs(wr) / gt * P.rmax, P.idle, 13200); c.cut = Math.max(0, c.cut - dt);
    if (c.auto && !c.cut) { if (c.gear < 8 && c.rpm > 11900 && c.thr > .05) c.shift(1); else if (c.gear > 1 && vx < P.top[c.gear - 2] * (c.brk > .1 ? .86 : .70)) c.shift(-1); }
    const es = c.boost && c.bat > 0 && c.thr > .3 ? 60e3 : 0; c.bat = cl(c.bat + (c.brk > .1 && vx > 15 ? .075 : es ? -.055 : .004) * dt, 0, 1); let thr = c.thr;
    const slipR = Math.max(c.sx[2], c.sx[3]); if (c.tc) thr *= cl(1.35 - Math.max(0, slipR - .75) * 2.6, .04, 1);
    let te = c.cut ? 0 : Math.min((P.pw + es) * pow(c.rpm) / Math.max(wr, 6), 7200) * thr * .95; if (c.thr < .02 && vx > 3) te -= 520 * c.rpm / 12000; if (c.rpm > 12600 && te > 0) te = 0;
    const cs = Math.cos(c.steer), sn = Math.sin(c.steer), pX = [P.a, P.a, -P.b, -P.b], pY = [-P.tw / 2, P.tw / 2, -P.tw / 2, P.tw / 2]; let FX = 0, FY = 0, MZ = 0; const lock = cl((c.w[2] - c.w[3]) * 260, -1500, 1500);
    for (let i = 0; i < 4; i++) {
      const f = i < 2, off = D.off[i], su = D.sus[i], fz = Math.max(T[i], 30) * (off ? .55 : 1); c.fz[i] = fz; const toe = su * (i % 2 ? .035 : -.035), C = f ? Math.cos(c.steer + toe) : 1, S = f ? Math.sin(c.steer + toe) : 0;
      const ux = vx - r * pY[i], uy = vy + r * pX[i], lx_ = ux * C + uy * S, ly_ = -ux * S + uy * C; let fx, fy;
      if (off) { const v = Math.hypot(ux, uy) + .5, m = .42 * fz; fx = -m * ux / v; fy = -m * uy / v; c.w[i] = 0; c.sx[i] = c.sy[i] = 0; }
      else {
        const vr = Math.max(Math.abs(lx_), 2.5), k = (c.w[i] * P.r - lx_) / vr / P.kp, a = ly_ / vr / P.ap, s = Math.max(Math.hypot(k, a), 1e-4);
        const tq = 1 - Math.pow((c.temp[i] - 98) / 130, 2) * .8, mu = P.mu * (1 - P.ls * (fz / P.Fz0 - 1) * (fz > P.Fz0 ? .62 : 1)) * c.mug[i] * c.grip * tq * (1 - .13 * c.wear[i]) * (1 - .30 * su), g = tyre(s), Fm = Math.max(mu, .6) * fz, fl_ = Fm * g * k / s, ft = -Fm * g * a / s; c.sx[i] = k; c.sy[i] = a;
        // wheel speed: semi-implicit step, because the slip stiffness is high at low speed
        let bt = c.brk * P.brk * (f ? P.bb : 1 - P.bb) / 2 * P.r * 3.1 + P.roll * P.r / 4; if (c.abs && c.brk > .05) bt *= cl(1.6 - Math.max(0, -k - .55) * 1.6, .05, 1);
        const I = f ? P.Iw : P.Iw + .55 * Math.pow(8.5 / (c.gear + .8), 1.2) * .3, dr = f ? 0 : te / 2 + (i === 2 ? -lock : lock), K = Fm * (s < .05 ? P.C * B : g / s) / P.kp / vr * P.r * P.r, brk = -Math.sign(c.w[i] || lx_) * bt, w0 = c.w[i]; c.w[i] += dt * (dr + brk - fl_ * P.r) / (I + dt * K); if (bt > 30 && w0 * c.w[i] < 0 && Math.abs(dr) < bt) c.w[i] = 0;
        fx = fl_ * C - ft * S; fy = fl_ * S + ft * C;
        const e = Math.abs(fl_ * (c.w[i] * P.r - lx_)) + Math.abs(ft * ly_); c.temp[i] += dt * (e * 1.15e-4 + fz * Math.abs(lx_) * 8.5e-6 - (c.temp[i] - 30) * (.020 + .0011 * vr)); c.temp[i] = cl(c.temp[i], 30, 190); c.wear[i] = Math.min(1, c.wear[i] + dt * e * 5.5e-9);
      }
      FX += fx; FY += fy; MZ += pX[i] * fy - pY[i] * fx; c.ang[i] += c.w[i] * dt;
    }
    const ax = (FX - drag) / P.m - G * c.grade, ay = FY / P.m - G * c.bank; let nvx = vx + dt * (ax + r * vy), nvy = vy + dt * (ay - r * vx); c.r += dt * (MZ - r * Math.abs(vx) * 26) / P.Iz; if (Math.abs(nvx) < .25 && c.thr < .02 && c.brk > .1) { nvx *= .9; nvy *= .9; c.r *= .9; } if (Math.abs(vx) < 3) { nvy *= 1 - dt * 6; c.r *= 1 - dt * 2; }
    c.vx = nvx; c.vy = nvy; const kf = Math.min(1, dt * 55); c.ax += (ax - c.ax) * kf; c.ay += (ay - c.ay) * kf; c.yaw += c.r * dt; const C = Math.cos(c.yaw), S = Math.sin(c.yaw); c.x += (c.vx * C - c.vy * S) * dt; c.z += (c.vx * S + c.vy * C) * dt; c.t += dt;
  }
  shift(d) { const g = cl(this.gear + d, 1, 8); if (g === this.gear || this.cut) return; if (d < 0 && Math.abs(this.w[2] + this.w[3]) / 2 * P.r > P.top[g - 1] * 1.04) return; this.gear = g; this.cut = d > 0 ? .035 : .05; }
  set(x, z, yaw, v = 0) { this.x = x; this.z = z; this.yaw = yaw; this.vx = v; this.vy = this.r = 0; this.ax = this.ay = 0; this.w = [v, v, v, v].map(a => a / P.r); this.gear = 1; while (this.gear < 8 && v > P.top[this.gear - 1] * .93) this.gear++; }
  // damage by impact energy (J, from the normal speed). lx, ly: contact point in the car frame
  hit(E, lx, ly) {
    const D = this.dmg, ev = [], e = E / 1000, i = (lx > 0 ? 0 : 2) + (ly > 0 ? 1 : 0);
    const add = (n, k) => { const o = D[n]; D[n] = Math.min(1, o + k); if (o < 1 && D[n] >= 1) ev.push(n); };
    if (e < 1.2) return ev;
    if (lx > 1.9) add('fw', e / 14); else if (lx < -1.7) add('rw', e / 30); if (e > 6) add('floor', e / 200);
    if (Math.abs(ly) > .55 && Math.abs(lx) > .9 || e > 45) { const o = D.sus[i]; D.sus[i] = Math.min(1, o + e / 38); if (D.sus[i] >= 1 && !D.off[i] && e > 16) { D.off[i] = 1; ev.push('wheel' + i); } }
    return ev;
  }
}
