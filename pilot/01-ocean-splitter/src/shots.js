// Fixed states that copy the six reference frames.
const A = Math.PI / 180;
const setup = (G, U, o) => {
  G.frozen = true; G.warm = true; G.mode = o.under ? 'under' : 'open'; const b = (o.dir || 0) * A; U.uD.value.set(Math.sin(b), -Math.cos(b)); const e = o.eye; U.uO.value.set(e[0], e[2]); if (o.s) { U.uO.value.x += U.uD.value.y * o.s; U.uO.value.y -= U.uD.value.x * o.s; }
  U.uW.value = o.W || 0; U.uLf.value = o.Lf || 260; U.uLb.value = 60; U.uLean.value = o.lean || 0; U.uUnder.value = o.under ? 1 : 0; U.uTime.value = o.time || 20; G.t = o.time || 20; G.lean = o.lean || 0;
  G.posed = o.pose; G.ribs = o.ribs || 0; const P = [e[0], e[1] - 1.72, e[2]]; const keep = () => { G.pos.set(...P); G.vel.set(0, 0, 0); G.yaw = -o.yaw * A; G.pitch = o.pitch * A; G.roll = (o.roll || 0) * A; G.shake = G.drip = G.flash = 0; G.sinceOpen = 0; };
  const step = (n, fn) => { for (let i = 0; i < n; i++) { keep(); fn && fn(i); G.update(1 / 60); if (o.W) U.uW.value = o.W; U.uGlow.value = o.glow || .85; U.uFoamy.value = o.foamy ?? .3; U.uLean.value = o.lean || 0; if (o.pin) [U.uPin.value, U.uPinT.value, U.uPinR.value, U.uPinY.value, U.uPinL.value] = o.pin; if (o.surf) [U.uSurfS.value, U.uSurfT.value, U.uSurfY.value, U.uSurfA.value] = o.surf; } keep(); }; return step;
};
export const SHOTS = {
  a(G, U) { setup(G, U, { W: 10, glow: 1.8, foamy: 1, s: -1.1, pin: [1, 5.6, 3.95, 4.1, 1.9], eye: [-46, 1.75, -12], yaw: 0, pitch: 8, dir: -5, pose: 'push', ribs: .8 })(120); },
  b(G, U, T) { const st = setup(G, U, { W: 12, eye: [-6, 1.75, 2], yaw: 88, pitch: 12, dir: 46, s: -3, foamy: .3, pose: 'hold', ribs: 1 }); const w = G.whales[0]; st(150, i => { if (!i) { w.st = 'held'; w.air = true; G.held = w; w.p.set(14, 8, 1); } }); },
  c(G, U, T) { const st = setup(G, U, { W: 14, glow: .72, eye: [-3, 1.75, -8], yaw: 8, pitch: 12, dir: 9, foamy: .3, pose: 'raise', ribs: 1 }); st(260, i => { if (!i) { G.loose.forEach((o, k) => { if (Math.hypot(o.p.x + 3, o.p.z + 8) < 9) o.p.x -= 9; }); G.tornado(); G.torn.p.set(-1.0, 0, -27); } }); },
  d(G, U, T) { const V = (x, y, z) => new T.Vector3(x, y, z), st = setup(G, U, { W: 17, glow: .62, eye: [-15, 1.75, -30], yaw: 88, pitch: 12, dir: 61, s: -6, foamy: .3, pose: 'idle' }); st(200, i => { if (!i) { G.attack(); G.tent.fixed = [V(-3, 27, -31), V(-2.5, 21, -28.8), V(-1.5, 15.5, -26.3), V(.2, 11, -23.4), V(3, 9.0, -21)]; G.tent.coil = [V(9, 0, -36), V(4.6, 2, -35.6), V(3.4, 4.2, -35.0), V(3.2, 7, -33.6), V(3.2, 10, -32), V(3.2, 11.2, -30.8), V(3.0, 10.2, -29.7), V(3.0, 8.8, -29.5), V(3.1, 8.2, -30.3), V(3.2, 8.8, -30.8)]; G.tent.under = V(-.7, -.6, -.6).normalize(); G.tent.t = 3; } G.tent.t = 3; }); },
  e(G, U) { setup(G, U, { W: 10, glow: .75, eye: [5.2, 16.6, -40], yaw: -2, pitch: -9, roll: -9, dir: 0, foamy: .5, pose: 'surf', surf: [1, 6, 14.6, 9.5] })(120); },
  f(G, U) { const st = setup(G, U, { under: true, eye: [-61.5, 7.5, -21], yaw: 6, pitch: 13, pose: 'swim' }); const w = G.whales[0]; st(120, i => { if (!i) { w.p.set(-57, 17.5, -40); w.st = 'fix'; } }); },
};
