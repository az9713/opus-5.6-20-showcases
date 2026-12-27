import * as T from 'three';
import { POSES, side, lerpPose } from './poses.js';
import { makeWhale, Tentacle } from './creatures.js';
const V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = (x, a, b) => Math.min(Math.max(x, a), b), ss = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), D2R = Math.PI / 180;
const EYE = 1.72, SHIP = V3(8.4, 0, -30);
// solid things for the player: circles [x,z,r,height]; the ship is a box in its own frame
const SOLID = [[-8.4, -15.3, 1.5, 6], [-5.55, -14.6, .8, 1.4], [-11, -48, 1.4, 4], [-9, -60, 1.3, 2.4], [9, -64, 1.4, 6.4], [11, 12, 1.4, 4], [-13, 14, 1.3, 2.7], [-67, -30.5, 1.3, 9.6], [-73, -29, 1.3, 12], [-50, -52, 1.3, 6], [2.1, 3.6, 1.0, 1.3]];
export class Game {
  constructor(U, W, S) { // U uniforms, W water in JavaScript, S scene parts
    Object.assign(this, { U, W, S, t: 0 }); this.pos = V3(0, 9, 8); this.vel = V3(); this.yaw = 0; this.pitch = .12; this.roll = 0; this.mode = 'under'; this.key = {}; this.lmb = this.rmb = false; this.hold = 0; this.lean = 0; this.open = 0; this.close = 0; this.shake = 0; this.drip = 0; this.flash = 0; this.bob = 0; this.sway = [0, 0]; this.fx = { push: 0, surf: 0, clap: 0, rib: 0 }; this.sinceOpen = 0;
    this.pose = [side(POSES.swim, 1), POSES.swim]; this.torn = { on: false, t: 0, p: V3(), a: 0 }; this.surf = null; this.shipTime = 0; this.tent = { t: -1, target: V3(), hit: false }; this.tents = [new Tentacle(U, S.opaque), new Tentacle(U, S.opaque)];
    this.whales = [0, 1, 2].map(i => { const w = makeWhale(U, S.opaque); w.st = 'swim'; w.sd = i % 2 ? 1 : -1; w.off = [26, -14, 78][i]; w.y = [17, 20, 13][i]; w.sp = [2.1, 1.7, 2.4][i]; w.p = V3(0, -100, 0); w.v = V3(); w.q = new T.Quaternion(); w.ph = i * 2; w.b = 0; w.out = 11; return w; });
    this.loose = Array.from({ length: 24 }, (_, i) => { const a = i * 2.4, r = 5 + i * .9; const p = V3(Math.cos(a) * r - 1, 0, -20 + Math.sin(a) * r * 1.5); p.y = W.bedH(p.x, p.z) + .15; return { p, v: V3(), q: new T.Quaternion().setFromAxisAngle(V3(0, 1, 0), a), w: V3(), rest: true }; }); this.syncLoose(true);
  }
  ts(p) { const o = this.U.uO.value, d = this.U.uD.value, x = p.x - o.x, z = p.z - o.y; return [x * d.x + z * d.y, -x * d.y + z * d.x]; }
  xz(t, s) { const o = this.U.uO.value, d = this.U.uD.value; return [o.x + d.x * t - d.y * s, o.y + d.y * t + d.x * s]; }
  inAir(p) { if (this.U.uW.value < .05 || p.y > 40) return p.y > 40; const [t, s] = this.ts(p); return Math.abs(s - this.W.waterMid(t)) < this.W.waterHalf(t, p.y, s < this.W.waterMid(t) ? -1 : 1); }
  fwd() { const c = Math.cos(this.pitch); return V3(-Math.sin(this.yaw) * c, Math.sin(this.pitch), -Math.cos(this.yaw) * c); }
  get u() { return this.U; }
  // ---- powers
  split() { // open the sea in the view direction, first as a round tunnel
    const U = this.U, f = this.fwd().setY(0).normalize(); U.uD.value.set(f.x, f.z); U.uO.value.set(this.pos.x, this.pos.z); U.uW.value = 2.4; U.uLf.value = 24; U.uLb.value = 34; U.uPin.value = 1; U.uPinT.value = 5.5; U.uPinR.value = 3.95; U.uPinY.value = 4.05 + this.W.bedH(this.pos.x, this.pos.z); U.uPinL.value = 1.9; U.uLean.value = 0; this.lean = 0; this.close = 0; this.mode = 'open'; this.drip = 1; this.flash = .55; this.shake = .5; this.S.sound.boom(.8, 70, 2.2); this.vel.set(0, 0, 0); this.surf = null;
  }
  clap() { if (this.mode !== 'open' || this.close > 0 || this.fx.clap > 0) return; this.fx.clap = 1; }
  grab() { let best = null, bd = .30; const f = this.fwd(); for (const w of this.whales) { const d = w.p.clone().sub(this.eye()), l = d.length(); if (l > 95) continue; const a = Math.acos(cl(d.dot(f) / l, -1, 1)) - Math.atan(4 / l); if (a < bd) { bd = a; best = w; } } if (best) { this.held = best; best.st = 'held'; best.air = this.inAir(best.p); this.S.sound.whale(.35); } return best; }
  drop() { const w = this.held; if (!w) return; this.held = null; w.st = 'thrown'; w.v.copy(this.fwd()).multiplyScalar(34).add(V3(0, 9, 0)); w.t = 0; this.S.sound.splash(.4, .8); this.shake = Math.max(this.shake, .25); }
  tornado() { const o = this.eye(), f = this.fwd(), T0 = this.torn; let d = f.y < -.02 ? Math.min((o.y - .2) / -f.y, 30) : 20; d = cl(d, 7, 30); const p = o.addScaledVector(f.setY(0).normalize(), d); if (this.mode === 'open') { const [t, s] = this.ts(p), m = this.W.waterMid(t), h = Math.max(this.W.waterHalf(t, 1, s < m ? -1 : 1) - 2.5, 0); [p.x, p.z] = this.xz(t, m + cl(s - m, -h, h)); } p.y = this.W.bedH(p.x, p.z); T0.p.copy(p); T0.on = true; T0.t = 0; this.fx.rib = 3; this.S.sound.boom(.5, 60, 1.5); }
  eye() { return V3(this.pos.x, this.pos.y + EYE, this.pos.z); }
  bigSplash(p, pw) { const S = this.S; S.bursts.splash(p, pw, 520); S.bursts.splash(p, pw * .55, 260); S.sound.boom(1, 80, 2); this.shake = Math.max(this.shake, cl(26 / (6 + p.distanceTo(this.pos)), .1, 1)); if (p.distanceTo(this.pos) < 14) this.drip = 1; }
  // ---- step
  update(dt) {
    const U = this.U, W = this.W, k = this.key; this.t += dt; U.uTime.value += dt;
    const run = k.ShiftLeft || k.ShiftRight, mx = (k.KeyD ? 1 : 0) - (k.KeyA ? 1 : 0), mz = (k.KeyW ? 1 : 0) - (k.KeyS ? 1 : 0); this.moving = !!(mx || mz);
    // split
    const pushing = this.lmb && !(this.fx.clap > 0) && this.close <= 0;
    if (pushing) {
      if (this.mode === 'under') this.split(); this.hold += dt; this.sinceOpen = 0; this.lean = damp(this.lean, 0, 1.6, dt);
      U.uW.value += dt * (U.uW.value < 9 ? 3.6 : 2.2) * ss(27, 20, U.uW.value); U.uLf.value = Math.min(U.uLf.value + dt * 85, 270); U.uLb.value = Math.min(U.uLb.value + dt * 12, 60);
      // turn the opening to the view direction around the player
      const f = this.fwd().setY(0).normalize(), d = U.uD.value, a = Math.atan2(d.x * f.z - d.y * f.x, d.x * f.x + d.y * f.z), st = cl(a, -.5 * dt, .5 * dt), [t, s] = this.ts(this.pos), c = Math.cos(st), n = Math.sin(st); d.set(d.x * c - d.y * n, d.x * n + d.y * c).normalize(); const s2 = damp(s, W.waterMid(t), .4, dt); U.uO.value.set(this.pos.x - d.x * t + d.y * s2, this.pos.z - d.y * t - d.x * s2);
      this.shake = Math.max(this.shake, .16);
    } else { this.hold = 0; if (this.mode === 'open' && this.close <= 0) { this.sinceOpen += dt; if (this.sinceOpen > 4) { this.lean = Math.min(this.lean + dt * .011, .62); U.uW.value = Math.max(U.uW.value - dt * .055, Math.min(U.uW.value, 7)); } if (U.uLf.value < 200) U.uLf.value += dt * 20; } }
    this.fx.push = damp(this.fx.push, pushing ? 1 : 0, 4, dt); U.uLean.value = this.lean; U.uPin.value *= Math.exp(-dt * (U.uW.value > 9 ? 1.6 : .12)); U.uGlow.value = .85 - (this.tent.t >= 0 ? .2 * ss(0, 2, this.tent.t) * ss(15, 12.5, this.tent.t) : 0) + .8 * this.fx.push; U.uFoamy.value = .3 + .75 * this.fx.push;
    // clap: hands meet, then the walls run together
    if (this.fx.clap > 0) { const a = this.fx.clap; this.fx.clap = Math.max(a - dt * 1.5, 0); if (a > .55 && this.fx.clap <= .55) { this.close = .001; this.S.sound.boom(1, 120, 1.2); this.shake = .8; } }
    if (this.close > 0) { this.close += dt * 1.15; U.uW.value = Math.max(U.uW.value - dt * (5 + this.close * 38), 0); U.uPin.value = 0; const [t, s] = this.ts(this.pos), m = W.waterMid(t), h = W.waterHalf(t, this.pos.y + EYE, s < m ? -1 : 1);
      if (Math.abs(s - m) > h - .25 || U.uW.value < 1) { U.uW.value = 0; this.close = 0; this.mode = 'under'; this.flash = 1; this.drip = 1; this.shake = 1; this.surf = null; this.vel.y = 3; this.S.sound.boom(1.2, 60, 3); for (const w of this.whales) if (w.st === 'swim') w.st = 'back'; if (this.tent.t >= 0) this.tent.t = 99; } }
    U.uUnder.value = this.mode === 'under' ? 1 : 0;
    // player
    const f = this.fwd(), r = V3(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), bed = W.bedH(this.pos.x, this.pos.z); let rollT = 0;
    if (this.mode === 'under') {
      const a = f.clone().multiplyScalar(mz).addScaledVector(r, mx); if (k.Space) a.y += .8; if (a.lengthSq()) a.normalize(); this.vel.addScaledVector(a, dt * (run ? 26 : 15)); this.vel.multiplyScalar(Math.exp(-dt * 1.9)); this.vel.y += dt * .25 * Math.sin(this.t * .8); this.pos.addScaledVector(this.vel, dt); this.pos.y = cl(this.pos.y, bed + .1, 36.5); rollT = -mx * .10 + .02 * Math.sin(this.t * .6);
    } else if (this.surf) {
      const q = this.surf, dir = q.dir; let [t] = this.ts(this.pos); q.v = damp(q.v, 19, .8, dt); t += dir * q.v * dt; q.y = damp(q.y, 13.5 + 2.2 * Math.sin(this.t * .55) + f.y * 5, .9, dt); q.a = damp(q.a, 5.2, 1.6, dt); U.uSurfA.value = q.a; U.uSurfS.value = q.sd; U.uSurfT.value = t; U.uSurfY.value = q.y - .4;
      const m = W.waterMid(t), h = W.waterHalf(t, q.y - 5, q.sd), h2 = W.waterHalf(t, q.y + 1.2, q.sd), s = m + q.sd * Math.min(h + 1.2, h2 - .7), [x, z] = this.xz(t, s); this.pos.x = damp(this.pos.x, x, 9, dt); this.pos.z = damp(this.pos.z, z, 9, dt); this.pos.y = damp(this.pos.y, q.y + .55, 6, dt); this.vel.set((x - this.pos.x) * 9, 0, (z - this.pos.z) * 9); rollT = q.sd * dir * .30 + .05 * Math.sin(this.t * 1.3);
      if (Math.random() < dt * 90) this.S.bursts.add(V3(this.pos.x, this.pos.y + .2, this.pos.z).addScaledVector(V3(U.uD.value.x, 0, U.uD.value.y), dir * (2 + Math.random() * 5)).addScaledVector(V3(-U.uD.value.y, 0, U.uD.value.x), q.sd * (Math.random() * 3 - .5)), V3(-U.uD.value.y * -q.sd * 5, 4 + Math.random() * 5, U.uD.value.x * -q.sd * 5).addScaledVector(V3(U.uD.value.x, 0, U.uD.value.y), dir * 9), Math.random() < .12 ? .7 : .25, Math.random() < .12);
      if (!run || !this.moving || t > U.uLf.value - 40 || t < -U.uLb.value + 14 || U.uW.value < 5) { this.surf = null; const n = V3(-U.uD.value.y, 0, U.uD.value.x).multiplyScalar(-q.sd * 6); this.vel.copy(n).addScaledVector(V3(U.uD.value.x, 0, U.uD.value.y), dir * 12); this.vel.y = 3; }
    } else {
      const g = this.pos.y <= bed + .02, a = V3(f.x, 0, f.z).normalize().multiplyScalar(mz).addScaledVector(r, mx); if (a.lengthSq()) a.normalize(); const sp = run ? 9 : 4.4, ac = g ? 11 : 2.2; this.vel.x = damp(this.vel.x, a.x * sp, ac, dt); this.vel.z = damp(this.vel.z, a.z * sp, ac, dt); if (g && k.Space && this.vel.y <= 0) this.vel.y = 6.4; this.vel.y -= 15 * dt; const vy = this.vel.y; this.pos.addScaledVector(this.vel, dt); const b2 = W.bedH(this.pos.x, this.pos.z); if (this.pos.y < b2 || (g && vy <= 0 && this.pos.y < b2 + .35)) { if (vy < -9) { this.shake = Math.max(this.shake, .3); this.S.bursts.splash(this.pos, 4, 60); this.S.sound.splash(.3, .5); } this.pos.y = b2; this.vel.y = Math.max(this.vel.y, 0); }
      const v = Math.hypot(this.vel.x, this.vel.z); this.bob += v * dt * 1.55; this.step = g ? cl(v / 9, 0, 1) : 0;
      const [t0, s] = this.ts(this.pos), t = cl(t0, -U.uLb.value + 5, U.uLf.value - 8), m = W.waterMid(t), sd = s < m ? -1 : 1, h = Math.min(W.waterHalf(t, this.pos.y + .4, sd), W.waterHalf(t, this.pos.y + EYE, sd)) - .55;
      if (Math.abs(s - m) > h || t !== t0) { const n = m + cl(s - m, -Math.max(h, 0), Math.max(h, 0)); [this.pos.x, this.pos.z] = this.xz(t, n); if (Math.random() < dt * 40) this.S.bursts.add(this.eye().add(V3(0, -1, 0)), V3(Math.random() * 4 - 2, 3, Math.random() * 4 - 2), .3, false);
        if (run && this.moving && this.close <= 0 && U.uW.value > 5.5 && t > -U.uLb.value + 18 && t < U.uLf.value - 45) { const al = f.x * U.uD.value.x + f.z * U.uD.value.y; this.surf = { sd, dir: al >= 0 ? 1 : -1, v: 9, y: this.pos.y + 1, a: 0 }; this.S.sound.splash(.5, 1); this.drip = .6; } }
    }
    if (!this.surf) U.uSurfA.value = damp(U.uSurfA.value, 0, 2.5, dt);
    if (!this.frozen && !this.surf) this.collide(); this.fx.surf = damp(this.fx.surf, this.surf ? 1 : 0, 3, dt); this.roll = damp(this.roll, rollT, 2.6, dt);
    this.whaleStep(dt); this.tornStep(dt); this.tentStep(dt); this.syncLoose(); this.handStep(dt);
    this.shake = damp(this.shake, 0, 2.6, dt); this.drip = damp(this.drip, 0, .9, dt); this.flash = damp(this.flash, 0, 3.4, dt); this.S.bursts.flush();
    this.S.sound.update({ under: this.mode === 'under', W: U.uW.value, push: this.fx.push, surf: this.fx.surf, torn: this.torn.a, t: this.t });
  }
  collide() {
    for (const [x, z, r, h] of SOLID) { const d = Math.hypot(this.pos.x - x, this.pos.z - z), q = r + .35; if (d < q && this.pos.y < h) { const e = Math.max(d, .001); this.pos.x = x + (this.pos.x - x) / e * q; this.pos.z = z + (this.pos.z - z) / e * q; } }
    const x = this.pos.x - SHIP.x, z = this.pos.z - SHIP.z; if (this.pos.y < 7 && Math.abs(z) < 14.6) { const w = 4.3 * Math.pow(Math.max(1 - Math.pow(Math.abs(z) / 14.6, 4), 0), .6) + .35; if (Math.abs(x) < w) this.pos.x = SHIP.x + Math.sign(x || -1) * w; }
  }
  whaleStep(dt) {
    const U = this.U, W = this.W, under = this.mode === 'under';
    for (const w of this.whales) {
      const old = w.p.clone(); let face = null; w.u.uBob.value += dt * (w.st === 'held' ? 2.6 : 1.7);
      if (w.st === 'swim' || w.st === 'back') {
        w.off += dt * w.sp * -w.sd; const [ct] = this.ts(this.pos); let t = w.off; const rel = t - ct; if (rel > 110) w.off -= 170; if (rel < -60) w.off += 170; t = w.off;
        const h = under ? 0 : W.waterHalf(t, w.y, w.sd), m = W.waterMid(t), [x, z] = this.xz(t, m + w.sd * (under ? 15 + w.out * .5 : h + w.out)); const T1 = V3(x, w.y + 1.6 * Math.sin(this.t * .23 + w.ph), z); if (w.st === 'swim' || w.p.y < -50) w.p.lerp(T1, w.p.y < -50 ? 1 : 1 - Math.exp(-dt * 1.2)); else { const d = T1.sub(w.p); if (d.length() < 3) w.st = 'swim'; w.p.addScaledVector(d.normalize(), dt * 9); }
        const d = U.uD.value; face = V3(d.x * -w.sd, .08 * Math.sin(this.t * .23 + w.ph), d.y * -w.sd); if (w.st === 'back') face.lerp(w.p.clone().sub(old).normalize(), .8);
      } else if (w.st === 'held') {
        const f = this.fwd(), r = V3(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), G = this.eye().addScaledVector(f, 17).add(V3(0, 1.6 + .5 * Math.sin(this.t * .9), 0)).addScaledVector(r, .9); G.y = Math.max(G.y, 7.2); w.v.addScaledVector(G.sub(w.p), dt * 7).multiplyScalar(Math.exp(-dt * 3.4)); w.p.addScaledVector(w.v, dt);
        const a = under || this.inAir(w.p); if (a !== w.air) { w.air = a; if (!under) { this.S.bursts.splash(w.p, 9, 260, r.clone().multiplyScalar(-w.sd * .3)); this.S.sound.splash(.8, 1.6); this.shake = Math.max(this.shake, .3); } }
        face = r.clone().multiplyScalar(.92).add(V3(0, .42 + .1 * Math.sin(this.t * .7), 0)).addScaledVector(f, -.12);
      } else if (w.st === 'fix') face = V3(1, .03, .12); else { // thrown
        w.t += dt; w.v.y -= 13 * dt; w.p.addScaledVector(w.v, dt); face = w.v.clone(); const bed = W.bedH(w.p.x, w.p.z); const hitW = !under && !this.inAir(w.p) && w.t > .25 && w.p.y < 40;
        if (w.p.y < bed + 1.8 || hitW || (under && w.t > 1.4) || w.t > 7) { w.p.y = Math.max(w.p.y, bed + 1.8); this.bigSplash(w.p, 17); this.lastSplash = { p: w.p.clone(), t: this.t }; w.st = 'back'; w.sd = this.ts(w.p)[1] < 0 ? -1 : 1; w.off = this.ts(w.p)[0]; w.b = 0; }
      }
      w.b = damp(w.b, w.st === 'held' || w.st === 'thrown' ? 1 : 0, 3.2, dt); face.normalize(); const z = V3().crossVectors(face, V3(0, 1, 0)).normalize(), y = V3().crossVectors(z, face), q = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(face, y, z)); if (w.st === 'held') q.multiply(new T.Quaternion().setFromAxisAngle(V3(1, 0, 0), this.rollK ?? .75)); w.q.slerp(q, 1 - Math.exp(-dt * (w.st === 'thrown' ? 5 : 1.8))); if (this.frozen && this.warm) w.q.copy(q); w.u.uCurl.value = damp(w.u.uCurl.value, w.st === 'held' ? .75 : 0, 2, dt); w.mesh.position.copy(w.p); w.mesh.scale.setScalar(1.14); if (w.st === 'held' && Math.random() < dt * 60) this.S.bursts.add(w.p.clone().add(V3(Math.random() * 12 - 6, -4.6 - Math.random(), Math.random() * 8 - 4)), V3(0, -1, 0), .35 + Math.random() * .4, false); w.mesh.quaternion.copy(w.q);
    }
    const b = this.S.glass.bub, w = this.whales.reduce((a, c) => c.b > a.b ? c : a); b.visible = w.b > .03; if (b.visible) { b.position.copy(w.p).add(V3(0, .1, 0)); b.quaternion.copy(w.q).slerp(new T.Quaternion().setFromAxisAngle(V3(0, 1, 0), this.yaw), .45); const s = w.b * (1 + .3 * Math.sin(Math.min(w.b, 1) * Math.PI)); b.scale.set(9.4 * s, 6.0 * s, 6.2 * s); }
  }
  tornStep(dt) {
    const T0 = this.torn, G = this.S.glass; if (T0.on) { T0.t += dt; if (T0.t > 11) T0.on = false; } T0.a = damp(T0.a, T0.on ? 1 : 0, T0.on ? 1.8 : 1.3, dt); const v = T0.a > .02; G.col.visible = G.rib.visible = v;
    if (v) { G.col.material.uniforms.uAmt.value = T0.a; G.col.material.uniforms.uTor.value.copy(T0.p); for (let i = 0; i < 4; i++) if (Math.random() < dt * 60 * T0.a) { const a = Math.random() * 6.28, r = 1.2 + Math.random() * 1.6; this.S.bursts.add(V3(T0.p.x + Math.cos(a) * r, T0.p.y + .1, T0.p.z + Math.sin(a) * r), V3(-Math.sin(a) * 5, 2 + Math.random() * 7, Math.cos(a) * 5), i ? .3 : .8, !i && Math.random() < .4); } }
    let up = 0; for (const o of this.loose) {
      const dx = T0.p.x - o.p.x, dz = T0.p.z - o.p.z, d = Math.hypot(dx, dz) || 1, bed = this.W.bedH(o.p.x, o.p.z) + .15;
      if (T0.on && d < 26 && T0.a > .3) { o.rest = false; const e = o.p.y - T0.p.y, R = 1.9 + e * .11, k = cl(1 - d / 28, 0, 1); o.v.x += dt * (dx / d * (d - R) * 6 * k - dz / d * 26 * k * cl(3 / d, .15, 1)); o.v.z += dt * (dz / d * (d - R) * 6 * k + dx / d * 26 * k * cl(3 / d, .15, 1)); if (d < R + 3.5) o.v.y += dt * (e < 22 ? 25 : 6); o.w.set(2, 3, 1.4); o.v.multiplyScalar(Math.exp(-dt * .9)); }
      if (o.rest) continue; o.v.y -= dt * (this.mode === 'under' ? 3 : 12); o.p.addScaledVector(o.v, dt); if (o.p.y < bed) { o.p.y = bed; if (o.v.y < -5) this.S.bursts.splash(o.p, 3, 24); o.v.y *= -.25; o.v.x *= .8; o.v.z *= .8; o.w.multiplyScalar(.8); if (!T0.on && o.v.length() < .5) o.rest = true; } const n = o.w.length(); if (n > .01) o.q.premultiply(new T.Quaternion().setFromAxisAngle(o.w.clone().divideScalar(n), n * dt)); if (o.p.y > bed + 2) up++;
    } this.lifted = up;
  }
  syncLoose() { this.loose.forEach((o, i) => this.S.props.mats[i].compose(o.p, o.q, V3(1, 1, 1))); }
  tentStep(dt) {
    const q = this.tent, near = Math.hypot(this.pos.x - SHIP.x, this.pos.z - SHIP.z) < 27; if (this.mode === 'open' && near && q.t < 0) this.shipTime += dt; if (q.t < 0 && this.shipTime > 14 && this.close <= 0) this.attack(); const [A, B] = this.tents;
    if (q.t < 0) { A.visible = B.visible = false; return; } q.t += dt; if (q.t > 15) { q.t = -1; this.shipTime = -25; return; }
    const g = ss(0, 2.2, q.t) * ss(15, 12.5, q.t), aim = q.t < 3.6 ? this.pos : null; if (aim) q.target.lerp(this.fwd().setY(0).normalize().multiplyScalar(5.5).add(aim), 1 - Math.exp(-dt * 2)); const hit = ss(4.3, 5.0, q.t) * ss(9.2, 6.8, q.t), w1 = Math.sin(this.t * 1.1), w2 = Math.sin(this.t * .83 + 1);
    // A: comes out of the wall above the ship, rises, then hits the place where the player stood
    const r = q.root, up = q.dir, L = p => V3(...p); const tip = r.clone().addScaledVector(up, 15).add(V3(0, 1 + 2 * w1, 0)).lerp(q.target.clone().add(V3(0, .5, 0)), hit), mid = r.clone().addScaledVector(up, 8).add(V3(w2 * 1.2, 8 * (1 - hit * .1) + w1, 0)); const mid2 = mid.clone().lerp(tip, .5).add(V3(0, 5.5 - hit * 1.5, w2 * 1.4)); const base = r.clone().addScaledVector(up, -9);
    const end = tip.clone().addScaledVector(up, 1.4).add(V3(w1 * .6, -1.2 * (1 - hit) + .1, 0)), ret = p => base.clone().lerp(p, g); if (q.fixed) A.update(q.fixed.map(p => p.clone().add(V3(w1 * .2, w2 * .2, 0))), 2.3, q.under); else A.update([base, r, ret(mid), ret(mid2), ret(tip), ret(end)], 1.45, V3(0, -1, 0)); A.visible = true;
    if (!q.hit && q.t > 4.95 && !q.fixed) { q.hit = true; this.bigSplash(A.tip.clone().setY(this.W.bedH(A.tip.x, A.tip.z) + .3), 12); const d = this.pos.clone().sub(A.tip).setY(0); if (d.length() < 5) { this.vel.addScaledVector(d.normalize(), 14); this.vel.y = 6; this.drip = 1; } }
    if (Math.random() < dt * 9) this.S.bursts.add(V3(SHIP.x - 3 - Math.random() * 3, 3 + Math.random() * 8, SHIP.z + Math.random() * 26 - 13), V3(-1, 2 + Math.random() * 2, 0), .9 + Math.random() * .8, true);
    if (q.t > 1.4 || q.fixed) { const g2 = q.fixed ? 1 : ss(1.4, 4, q.t) * ss(15, 12.5, q.t), m = V3(SHIP.x - .5, 0, SHIP.z), P = q.coil || [[7, -2, 6], [4.6, 5, 4.2], [2.2, 9, 1.6], [1.1, 10.4, -.5], [-.7, 10.9, .2], [-.5, 11.6, 1.5], [1.2, 12.3, 1.1], [2.4, 14.2, -.2], [3.4, 16.4 + w1 * .5, -1.6], [2.6 + w2 * .3, 17.3 + w1 * .6, -3.1], [1.4, 16.4 + w1 * .6, -3.6]].map(p => V3(...p).add(m)); const b0 = P[0]; B.update(P.map((p, i) => b0.clone().lerp(p, i ? ss(0, 1, g2 * 1.6 - i / P.length * .6) : 1)), .72, V3(-1, 0, .2).normalize()); B.visible = true; }
  }
  attack() { const q = this.tent, U = this.U; q.t = 0; q.hit = false; q.fixed = null; q.coil = null; q.target.copy(this.pos); const [t] = this.ts(SHIP), [, s0] = this.ts(SHIP), sd = s0 < this.W.waterMid(t) ? -1 : 1, y = 21, s = this.W.waterMid(t) + sd * this.W.waterHalf(t, y, sd), [x, z] = this.xz(t, s); q.root = V3(x, y, z); q.dir = V3(-U.uD.value.y, 0, U.uD.value.x).multiplyScalar(-sd); this.S.bursts.splash(q.root, 11, 320, q.dir); this.S.sound.growl(); this.S.sound.splash(.8, 2); this.shake = .6; this.attacks = (this.attacks || 0) + 1; }
  handStep(dt) {
    const S = this.S, fx = this.fx; let P = [side(POSES.idle, 1), POSES.idle], n = 'idle', rate = 7;
    if (this.posed) n = this.posed; else if (fx.clap > 0) { n = fx.clap > .8 ? 'push' : 'clap'; rate = 16; } else if (this.lmb && this.mode === 'open') n = 'push'; else if (this.held) n = 'hold'; else if (this.torn.on && this.torn.t < 3.2) n = 'raise'; else if (this.surf) n = 'surf'; else if (this.mode === 'under') n = 'swim';
    P = [side(POSES[n], 1), POSES[n]]; if (n === 'surf' && this.surf && this.surf.sd * this.surf.dir < 0) P = [POSES.surf, POSES.surf.L];
    if (n === 'swim' && this.moving && !this.posed) { const a = (Math.sin(this.t * 3.1) * .5 + .5); P = P.map((p, i) => lerpPose(p, side(POSES.stroke, !i), ss(.15, .85, a))); }
    this.poseName = n; const a = 1 - Math.exp(-dt * rate); this.pose = this.pose.map((p, i) => lerpPose(p, P[i], a));
    const w = this.posed ? 0 : 1, st = (this.step || 0) * w, b = this.bob, jit = fx.push * .004 * w; this.sway[0] = damp(this.sway[0], 0, 9, dt); this.sway[1] = damp(this.sway[1], 0, 9, dt);
    this.pose.forEach((p, i) => { const q = lerpPose(p, p, 0), m = i ? 1 : -1; q.p[0] += m * this.sway[0] + m * Math.sin(b) * .010 * st + (Math.random() - .5) * jit; q.p[1] += this.sway[1] + Math.abs(Math.cos(b + (i ? 0 : 1.57))) * .022 * st + Math.sin(this.t * 1.3 + i) * .003 + (Math.random() - .5) * jit; q.p[2] += Math.sin(b + i * Math.PI) * .03 * st; const l = Math.sin(this.t * 1.1 + i * 2) * .03; q.c.forEach((c, k) => { c[0] += l + .02 * Math.sin(this.t * 1.7 + k); c[1] += l; }); S.hands.set(i, q); });
    const act = this.ribs ?? (n === 'push' || n === 'hold' || n === 'raise' ? 1 : 0); for (const h of S.hands.h) { h.amt.value = damp(h.amt.value, act, 5, dt); h.free.value = damp(h.free.value, n === 'raise' ? 1 : .25, 3, dt); }
  }
}
