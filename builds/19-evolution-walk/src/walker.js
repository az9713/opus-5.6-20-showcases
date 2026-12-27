// The walk: one parametric skeleton. Feet (and knuckles) are planted from a footstep list, so they cannot slide.
import { BEAT, P, DUR, keyed, sm, lerp, clamp } from './timeline.js';
const R = Math.PI / 180, { sin, cos, sqrt, max, min, abs, PI } = Math;
export const V = { add: (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len: a => Math.hypot(...a), norm: a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], mix: (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)] };
const { add, sub, mul, dot, len, norm, cross, mix } = V;
const APE = { thigh: .33, shank: .29, torso: .56, neck: .10, upper: .36, fore: .35, hand: .20, foot: .23, hip: .80, lean: 62, curve: 16, neckA: 62, head: 6, cran: .82, snout: 1, shW: .19, hipW: .085, step: .43, roll: .35, swing: 14, elbow: 25, belly: 1.0, musc: 1.12, arm: 1.12, lift: .05, bob: .012 };
export const body = keyed([
  [0, APE], [.95, APE],
  [1.45, { lean: 34, curve: 24, neckA: 44, hip: .80, step: .43, elbow: 35, head: 2, swing: 14 }],
  [2.0, { thigh: .34, shank: .31, torso: .50, lean: 17, curve: 18, neckA: 34, hip: .87, belly: .95, musc: 1.0, snout: .92, shW: .175, step: .45, roll: .5, swing: 17, elbow: 28, arm: 1.0, upper: .32, fore: .31 }],
  [2.9, { thigh: .36, shank: .345, torso: .47, lean: 6, curve: 12, neckA: 24, hip: .95, belly: .6, musc: .86, snout: .72, shW: .17, step: .53, roll: .8, swing: 21, elbow: 20, cran: .86, arm: .84, upper: .30, fore: .30, hand: .185, foot: .235, bob: .016, neck: .10 }],
  [3.6, { thigh: .425, shank: .405, torso: .50, lean: 6, curve: 13, neckA: 24, hip: .955, belly: .45, musc: 1.02, snout: .42, shW: .195, step: .62, roll: .92, swing: 22, cran: .95, arm: .98, upper: .315, fore: .275, foot: .255, neck: .105 }],
  [4.3, { thigh: .445, shank: .425, torso: .515, lean: 3.5, curve: 10, neckA: 17, hip: .965, belly: .3, musc: .95, snout: .12, shW: .19, step: .67, roll: 1, swing: 23, elbow: 18, cran: 1.0, arm: .92, upper: .315, fore: .265, neck: .115, head: 0 }],
  [5.5, { lean: 11, curve: 16, neckA: 30, step: .62, snout: .05, musc: 1.0, swing: 15, elbow: 30, hip: .955, head: 4 }],
  [6.4, { lean: 3, curve: 8, neckA: 15, step: .69, snout: 0, musc: .93, swing: 22, elbow: 18, hip: .967, head: 0 }],
  [7.5, { lean: 1.5, curve: 7, step: .70 }], [8.5, { lean: 5, curve: 10, step: .72, neckA: 18 }], [9.5, { lean: 3, curve: 8, step: .74, neckA: 16, swing: 20 }],
  [10.5, { lean: 4, curve: 6, step: .68, swing: 16, elbow: 28, neckA: 12, hip: .955 }], [11.3, { step: .64, swing: 18, bob: .03, lift: .075, hip: .95 }], [12.7, { step: .60 }],
]);
export const U = t => t / P;
// distance: X(t) = integral of step/BEAT
const N = 960, XT = new Float64Array((DUR + 4) * N + 2), X0 = 2; { let x = 0; for (let i = 0; i < XT.length; i++) { XT[i] = x; const s = body(U(i / N - X0 + .5 / N)).step; x += s / BEAT / N; } const z = XT[X0 * N]; for (let i = 0; i < XT.length; i++) XT[i] -= z; }
export const X = t => { const f = clamp((t + X0) * N, 0, XT.length - 2), i = Math.floor(f); return XT[i] + (XT[i + 1] - XT[i]) * (f - i); };
const DUTY = .62, ST = 2 * BEAT * DUTY;
export const steps = []; // k even = right foot (+z, near the camera)
for (let k = -4; k * BEAT < DUR + 2; k++) { const t = k * BEAT, b = body(U(t)); steps.push({ k, t, foot: k & 1, x: X(t) + .49 * b.step - .05 }); }
const stepAt = k => steps[clamp(k + 4, 0, steps.length - 1)];
// foot pose from the contact point. pitch > 0: toes up, pivot is the heel; pitch < 0: heel up, pivot is the ball.
const AH = .08, AX = .05;
function footPose(x, z, pitch, L) {
  const c = cos(pitch), s = sin(pitch), ball = L * .70; const rot = (px, py) => [px * c - py * s, px * s + py * c];
  const piv = pitch < 0 ? [ball, 0] : [0, 0], f = (px, py) => { const q = rot(px - piv[0], py - piv[1]); return [x + piv[0] + q[0], piv[1] + q[1], z]; };
  const B = f(ball, .028), toeA = pitch < 0 ? pitch * .25 : pitch, T = [B[0] + L * .27 * cos(toeA), max(.018, B[1] - .008 + L * .27 * sin(toeA)), z];
  return { ankle: f(AX, AH), heel: f(.028, .034), ball: B, toe: T, pitch, contact: pitch < 0 ? f(ball, 0) : f(0, 0) };
}
const stancePitch = (s, roll) => s < .5 ? 20 * R * roll * (1 - sm(0, .2, s)) : -52 * R * roll * Math.pow((s - .5) / .5, 1.7);
function foot(t, f, b) {
  let k = Math.floor(t / BEAT + 1e-9); if ((k & 1) !== f) k--; const a = stepAt(k), n = stepAt(k + 2), z = (f ? -1 : 1) * b.hipW * .95, s = (t - a.t) / ST, ba = body(U(a.t)), bn = body(U(n.t));
  if (s <= 1) return { ...footPose(a.x, z, stancePitch(s, ba.roll), ba.foot), stance: true, k };
  const w = (t - a.t - ST) / (2 * BEAT - ST), e = footPose(a.x, z, stancePitch(1, ba.roll), ba.foot), h = footPose(n.x, z, 20 * R * bn.roll, bn.foot);
  const g = w - .75 * sin(2 * PI * w) / (2 * PI), pt = lerp(e.pitch, h.pitch, sm(.05, .85, w)) - .25 * b.roll * sin(PI * min(1, w * 2.2)) * (1 - w);
  const A = mix(e.ankle, h.ankle, g); A[1] += (b.lift + .02 * b.roll) * Math.pow(sin(PI * w), 1.3) * (1 - .45 * w); A[2] = z + (f ? 1 : -1) * .012 * sin(PI * w);
  const q = footPose(0, z, pt, lerp(ba.foot, bn.foot, w)), d = sub(A, q.ankle); const mv = p => add(p, d);
  const o = { ankle: A, heel: mv(q.heel), ball: mv(q.ball), toe: mv(q.toe), pitch: pt, stance: false, k };
  const low = min(o.heel[1] - .034, o.ball[1] - .028, o.toe[1] - .018); if (low < 0) for (const p of ['ankle', 'heel', 'ball', 'toe']) o[p] = add(o[p], [0, -low, 0]); return o;
}
function ik(a, c, l1, l2, pole) { // joint between a and c, bent to the pole side
  let d = sub(c, a), L = len(d); const m = (l1 + l2) * .9985; if (L > m) { c = add(a, d, m / L); d = sub(c, a); L = m; } L = max(L, abs(l1 - l2) + .01);
  const n = norm(d), x = (L * L + l1 * l1 - l2 * l2) / (2 * L), h = sqrt(max(0, l1 * l1 - x * x)), p = norm(sub(pole, mul(n, dot(pole, n)))); return [add(add(a, n, x), p, h), c];
}
// knuckle walk: each hand lands BEAT/2 before the foot of the other side; the last landing is before the rise
const HANDT = k => (k - .5) * BEAT, LASTHAND = [6, 7];
function knuckle(t, h, b) { // h 0 right hand
  let k = Math.floor(t / BEAT + .5 + 1e-9); if (((k + 1) & 1) !== h) k--; const at = q => X(HANDT(q)) + .57 * b.torso + .12 + .5 * b.step, z = (h ? -1 : 1) * .13, s = (t - HANDT(k)) / ST;
  const last = k >= LASTHAND[h] + 1, y = .085; if (s <= 1) return { p: [at(k), y, z], w: 1, stance: true }; const w = clamp((t - HANDT(k) - ST) / (2 * BEAT - ST)), g = w - .7 * sin(2 * PI * w) / (2 * PI);
  return { p: [lerp(at(k), at(k + 2), g), y + .10 * sin(PI * w), z], stance: false };
}
const lastLift = h => { let k = 8; if (((k + 1) & 1) !== h) k--; return HANDT(k) + ST; };
export const handLift = [lastLift(0), lastLift(1)];
const win = (u, a, b, e = .05) => sm(a - e, a + e, u) * (1 - sm(b - e, b + e, u));
// activity of each period; change times are hidden by foreground objects (see world.js WIPES)
export const act = u => ({ knap: win(u, 3.12, 3.86, .1), torch: win(u, 4.02, 5.0, .03), spear: win(u, 5.0, 6.0, .03), sickle: win(u, 6.0, 7.0, .03), jar: win(u, 7.0, 8.0, .03), hammer: win(u, 8.0, 9.0, .03), bag: win(u, 9.0, 10.0, .03), suit: sm(9.97, 10.03, u) });
export function pose(t) {
  const u = U(t), b = body(u), A = act(u), ph = t / (2 * BEAT) * 2 * PI, c1 = cos(ph), s1 = sin(ph), leg = b.thigh + b.shank, x = X(t), J = {};
  const F = [foot(t, 0, b), foot(t, 1, b)];
  // pelvis: highest in single support, lower when a leg cannot reach
  let py = AH + leg * b.hip - b.bob * cos(2 * ph - .55); const px = x - .01 * sin(2 * ph), pz = .018 * sin(ph + .5) * (b.roll * .5 + .5);
  const yaw = 7 * R * b.roll, hipOff = s => [s * yaw * b.hipW * c1 * 2.2, -s * .012 * s1, s * b.hipW];
  for (let i = 0; i < 2; i++) { const s = i ? -1 : 1, h = hipOff(s), f = F[i], d = px + h[0] - f.ankle[0], lim = f.ankle[1] + sqrt(max(.01, (leg * .994) ** 2 - d * d)) - h[1], k = .022; const g = py - lim; py = g > k ? lim : g > -k ? py - (g + k) ** 2 / (4 * k) : py; }
  J.pelvis = [px, py, pz]; const S = [1, -1];
  J.hip = S.map(s => add(J.pelvis, hipOff(s))); J.foot = F; J.knee = []; J.ankle = [];
  S.forEach((s, i) => { const [k, a] = ik(J.hip[i], F[i].ankle, b.thigh, b.shank, [1, .25, s * .10]); J.knee[i] = k; J.ankle[i] = a; });
  // spine
  const lean = (b.lean + 1.2 * sin(2 * ph)) * R, cv = b.curve * R, dir = a => [sin(a), cos(a), 0];
  J.waist = add(J.pelvis, dir(lean - cv * .5), b.torso * .36); J.chest = add(J.waist, dir(lean + cv * .25), b.torso * .40); J.neckb = add(J.chest, dir(lean + cv), b.torso * .24); J.neckb[2] = pz * .3;
  J.up = dir(lean + cv * .6); J.fw = [J.up[1], -J.up[0], 0];
  const tw = 8 * R * (b.swing / 22) * (1 - A.knap * .7), sh0 = add(J.chest, J.up, b.torso * .17);
  J.sh = S.map(s => add(add(sh0, J.fw, -s * tw * c1 * b.shW - .01), [0, s * .008 * s1, s * b.shW]));
  const nk = (b.neckA + 1.5 * sin(2 * ph + .6)) * R; J.skull = add(J.neckb, dir(nk), b.neck); J.skull[2] = pz * .15;
  const hp = (b.head + 1.2 * sin(2 * ph + 1)) * R + A.knap * .30 - A.suit * .03 - .13 * sm(11.35, 12, u); J.hf = [cos(hp), -sin(hp), 0]; J.hu = [sin(hp), cos(hp), 0]; const hr = .098 * b.cran; J.hr = hr;
  J.head = add(add(J.skull, J.hu, hr * .78), J.hf, hr * (.18 + .25 * b.snout));
  // arms
  J.elbow = []; J.wrist = []; J.hdir = []; J.curl = [];
  const M = (o, f, up, side) => add(add(add(o, J.fw, f), J.up, up), [0, 0, side]);
  S.forEach((s, i) => {
    const q = -s * c1, th = (b.swing * .88 * q + 1) * R + lean * .22, el = (b.elbow * .62 + 7 * max(0, q)) * R, sp = s * .06;
    const da = a => norm([sin(a), -cos(a), sp]); let e = add(J.sh[i], da(th), b.upper), w = add(e, da(th + el), b.fore), hd = da(th + el * .92), curl = .30, pole = [-.75, -.55, s * .5], tgt = null, k = 0;
    const setT = (p, kk, h, c) => { if (kk <= 0) return; tgt = tgt ? mix(tgt, p, kk) : mix(w, p, kk); hd = norm(mix(hd, h, kk)); curl = lerp(curl, c, kk); k = 1; };
    const kn = 1 - sm(0, .75, t - handLift[i]); if (kn > 0) { const h = knuckle(min(t, handLift[i] + BEAT * .74), i, b); setT(h.p, kn, [.25, -1, 0], 1); pole = [-1, .15, s * .35]; }
    if (i === 0) {
      const hit = Math.pow(max(0, cos(ph * 2)), 6), up = .5 - .5 * cos(ph * 2 + PI); setT(M(J.chest, .30 + .05 * up, .02 + .20 * up * (1 - hit) - .06, .05), A.knap, norm(add(J.fw, J.up, -.5 + up * .6)), 1);
      setT(M(J.sh[0], .30, .02 + .012 * s1, .03), A.torch, norm(add(J.fw, J.up, .5)), 1);
      setT(M(J.chest, .33, .02 + .015 * s1, .06), A.spear, [1, .1, -.2], 1);
      setT(M(J.pelvis, .34 + .13 * c1, .10 - .05 * s1, .16), A.sickle, norm([1, -.45, -.2]), 1);
      setT(add(add(J.head, J.hu, .235), [.07, 0, .05]), A.jar, norm([-.25, .9, -.4]), .35);
      setT(M(J.sh[0], .17, .0, -.02), A.hammer, norm([.1, 1, 0]), 1);
      if (A.bag > 0) { const a = (7 * q + 4) * R; setT(add(J.sh[0], norm([sin(a), -cos(a), .10]), (b.upper + b.fore) * .985), A.bag, norm([.02, -1, .02]), 1); }
    } else { setT(M(J.chest, .30, -.05, -.02), A.knap, norm(add(J.fw, [0, 0, .3])), .9); setT(M(J.chest, .27, -.13, .0), A.spear * .9, [1, .1, .2], 1); setT(M(J.pelvis, .20, .27, -.12), A.sickle * .9, norm([1, .2, .3]), .7); }
    if (A.suit > 0) setT(add(add(J.sh[i], da(th * .8 + .12), b.upper * .97), da(th * .8 + .40), b.fore * .97), A.suit * .8, da(th + .42), .4);
    if (k) { [e, w] = ik(J.sh[i], tgt, b.upper, b.fore, i === 0 && A.jar > .5 ? [.6, 0, .8] : pole); }
    J.elbow[i] = e; J.wrist[i] = w; J.hdir[i] = hd; J.curl[i] = curl;
  });
  return { t, u, b, A, J, x, ph };
}
// round cones [a, ra, b, rb] and ellipsoids {c, x-axis f, y-axis up, r}. The order is fixed: figure.js uses the indices.
export function prims(q) {
  const { J, b, A } = q, m = b.musc, am = b.arm, C = [], E = [], su = A.suit, fur = win(q.u, 5, 6, .03), coat = win(q.u, 8, 10, .03) * .012 + win(q.u, 6, 8, .03) * .004, T = fur * .03 + su * .045 + coat, bl = b.belly;
  const c = (a, ra, p, rb) => C.push([a, ra, p, rb]), e = (o, f, up, r) => E.push([o, f, up, r]);
  const fit = lerp(.93, 1.0, sm(2.5, 4, q.u)) * lerp(1, 1.06, m - .9), tor = b.torso / .515;
  c(J.pelvis, .112 * fit + T, J.waist, .094 * fit + bl * .03 + T); c(J.waist, .094 * fit + bl * .03 + T, J.chest, .118 * fit + T); c(J.chest, .112 * fit + T, J.neckb, .058 * fit * m + T * .8);
  c(J.sh[1], .052 * am + T * .8, J.sh[0], .052 * am + T * .8); c(J.neckb, .053 * m + su * .03 + bl * .012, J.skull, .049 * m + su * .02 + bl * .012);
  for (let i = 0; i < 2; i++) { const K = J.knee[i], An = J.ankle[i], F = J.foot[i], L = fur * .02 + su * .042 + coat * .8, d = norm(sub(An, K)), back = norm(cross(d, [0, 0, 1])), bk = back[0] < 0 ? back : mul(back, -1);
    c(J.hip[i], .082 * m + L * .8, K, .052 * m + L); c(K, .050 * m + L, An, .031 * m + L * .9 + su * .008); c(add(mix(K, An, .16), bk, .012), .046 * m + L * .8, add(mix(K, An, .5), bk, .012), .036 * m + L * .8);
    const sh = sm(4.97, 5.03, q.u) * .006 + su * .022; c(F.heel, .033 + sh, F.ball, .027 + sh); c(An, .033 + sh + su * .01, mix(F.heel, F.ball, .72), .027 + sh); c(F.ball, .027 + sh, F.toe, .017 + sh * 1.2); }
  for (let i = 0; i < 2; i++) { const s = i ? -1 : 1, W = J.wrist[i], h = J.hdir[i], L = fur * .024 + su * .036 + coat, hs = b.hand / .18, cu = J.curl[i], side = [0, 0, s], pal = norm(cross(side, h)), pn = s > 0 ? pal : mul(pal, -1);
    c(J.sh[i], .050 * am + L, J.elbow[i], .038 * am + L); c(add(J.elbow[i], sub(W, J.elbow[i]), .04), .040 * am + L, W, .025 * am + L * .7);
    const k = add(W, h, .075 * hs), fd = norm(add(mul(h, cos(cu * 2.1)), pn, sin(cu * 2.1))); c(W, .024 + su * .02, k, .031 + su * .014); c(k, .026 + su * .014, add(k, fd, .072 * hs), .015 + su * .014); c(add(W, h, .03), .015 + su * .01, add(add(W, h, .075), add(pn, side, -.3), .045), .011 + su * .012); }
  const hr = J.hr, H = J.head, f = J.hf, up = J.hu, at = (a, v) => add(add(H, f, a * hr), up, v * hr), sn = b.snout;
  e(add(J.chest, J.fw, .012 + bl * .01), J.fw, J.up, [.118 * fit + bl * .035 + T, .185 * tor + T, .150 * fit + T]);
  e(add(J.waist, J.fw, .025 + bl * .045), J.fw, J.up, [.085 + bl * .055 + T, .14 * tor + T, .115 + bl * .03 + T]);
  for (const s of [0, 1]) e(add(add(J.hip[s], J.fw, -.045), J.up, .015), J.fw, J.up, [.088 * m + T, .105 + T, .080 + T]);
  e(at(-.12, .22), f, up, [hr * 1.0 * (1 + .02 * sn), hr * lerp(.95, .74, sn), hr * .80]);                 // cranium
  e(at(lerp(.30, .48, sn), lerp(-.42, -.38, sn)), f, up, [hr * lerp(.56, .72, sn), hr * lerp(.62, .50, sn), hr * .56]); // face and jaw
  e(at(lerp(.76, 1.02, sn), lerp(-.62, -.52, sn)), f, up, [hr * lerp(.20, .40, sn), hr * lerp(.20, .30, sn), hr * lerp(.26, .40, sn)]); // chin or muzzle
  e(at(lerp(.93, .98, sn), lerp(-.10, -.22, sn)), f, up, [hr * lerp(.17, .16, sn), hr * lerp(.20, .13, sn), hr * .15]);   // nose
  e(at(lerp(.62, .66, sn), lerp(.16, .16, sn)), f, up, [hr * lerp(.22, .34, sn), hr * lerp(.14, .15, sn), hr * .50]);    // brow
  e(at(-.05, .05), f, up, [max(.001, su * .172), max(.001, su * .172), max(.001, su * .172)]);                          // helmet
  e(add(add(J.chest, J.fw, -.235 * su), J.up, .02), J.fw, J.up, [max(.001, .105 * su), max(.001, .27 * su), max(.001, .19 * su)]); // pack (box)
  return { C, E };
}
