// The city: cars on lanes and connectors. No drawing here. Runs in a worker and in node.
import { idm, rng, P0 } from './ring.js';
const HN = 24, LEN = 4.5, NEED = 6.5, DVG = 2.7;
export const DT = .05;
const at = (E, q) => { let a = 0; while (a < E.n - 2 && E.S[a + 1] <= q) a++; const f = (q - E.S[a]) / Math.max(1e-6, E.S[a + 1] - E.S[a]), A = a * 3; return [E.P[A] + (E.P[A + 3] - E.P[A]) * f, E.P[A + 1] + (E.P[A + 4] - E.P[A + 1]) * f]; };
export class City {
  constructor(D, o = {}) {
    Object.assign(this, { max: 5200, seed: 7, target: 3000, delay: .4, T: P0.T, a: P0.a, b: 1.5, s0: 2, lc: true, signals: true, steadyPct: 0 }, o); const M = this.max; this.R = rng(this.seed); this.t = 0; this.k = 0; this.D = D;
    // elements: first the lanes, then the connectors
    const E = this.E = []; const add = (p, o) => { const n = p.length / 3, P = new Float32Array(n * 3), S = new Float32Array(n); for (let i = 0; i < n * 3; i++) P[i] = p[i] / 100; for (let i = 1; i < n; i++) S[i] = S[i - 1] + Math.hypot(P[i * 3] - P[i * 3 - 3], P[i * 3 + 1] - P[i * 3 - 2]); E.push({ P, S, n, L: S[n - 1], head: -1, tail: -1, ...o }); return E.length - 1; };
    this.edges = D.edges.map((e, i) => ({ n: e.n, c: e.c, v: Math.min(e.v, 60) / 3.6, in: e.i, out: e.o, j: e.j, l0: e.l.map((l, q) => add(l, { edge: i, li: q, con: [] }))[0], to: [], from: [], spd: 10 }));
    this.NL = E.length; D.conn.forEach(c => { const l = this.edges[c[0]].l0 + c[1]; const id = add(c[6], { from: l, to: this.edges[c[2]].l0 + c[3], g: c[2], e0: c[0], j: c[4], T: c[5], x: c[7].map(q => q + this.NL), cnt: 0 }); const v = Math.abs(c[5]) > 60 ? 6.5 : Math.abs(c[5]) > 30 ? 9 : 17; E[id].v = Math.min(v, 17); E[l].con.push(id); (E[E[id].to].feed ||= []).push(id); const e = this.edges[c[0]]; let t = e.to.find(t => t.g === c[2]); if (!t) e.to.push(t = { g: c[2], ls: 0 }); t.ls |= 1 << c[1]; if (!this.edges[c[2]].from.includes(c[0])) this.edges[c[2]].from.push(c[0]); });
    this.gh = E.map(() => []); this.inb = new Int32Array(E.length); // cars that hold a place in this lane but are not in it yet
    this.edges.forEach(e => e.L = E[e.l0].L); this.laneM = 0; for (let i = 0; i < this.NL; i++) this.laneM += E[i].L; this.allM = this.laneM; for (let i = this.NL; i < E.length; i++) if (!E[i].x.length) this.allM += E[i].L;
    this.J = D.junc.map((j, q) => { const ph = new Int8Array(D.edges.length).fill(-1); j.ph.forEach((p, k) => p.forEach(e => ph[e] = k)); const g = j.ph.map(p => Math.min(42, 14 + 5 * Math.max(...p.map(e => D.edges[e].n)))); return { s: j.s, ph, g, p: q % j.ph.length, u: this.R() * 10, len: g[q % j.ph.length], al: j.ph.map(p => p.flatMap(e => D.edges[e].l.map((_, k) => this.edges[e].l0 + k))), claim: -1, claimT: 0, last: 0, wait: 0, worst: 0, cross: 0, np: g.length }; });
    for (let i = this.NL; i < E.length; i++) if (E[i].x.length) this.J[E[i].j].cross = 1;
    for (let i = this.NL; i < E.length; i++) { const C = E[i]; C.xe = []; C.mg = []; C.dv = {}; for (const q of E[C.from].con) if (q !== i) { const Q = E[q]; let e = 0; for (let s = 0; s <= Q.L; s += .5) { const a = at(Q, s); let m = 9; for (let t = 0; t <= C.L; t += .5) { const b = at(C, t); m = Math.min(m, Math.hypot(b[0] - a[0], b[1] - a[1])); } if (m < DVG) e = s; else break; } C.dv[q] = e; } for (const q of C.x) { const Q = E[q]; if (Q.to === C.to) { C.mg.push(q); C.xe.push(-1); continue; } let e = 0; for (let s = 0; s <= Q.L; s += .5) { const a = at(Q, s); for (let k = 0; k < C.n; k++) if (Math.hypot(C.P[k * 3] - a[0], C.P[k * 3 + 1] - a[1]) < 3) { e = s; break; } } C.xe.push(e); } }
    this.folds();
    const F = () => new Float32Array(M), I = v => new Int32Array(M).fill(v);
    this.x = F(); this.v = F(); this.ac = F(); this.el = I(-1); this.ah = I(-1); this.be = I(-1); this.nc = I(-1); this.rs = I(-1); this.hold = I(-1); this.dst = I(0); this.wait = F(); this.lat = F(); this.vf = F(); this.gen = I(0); this.brake = F(); this.steady = new Uint8Array(M); this.vm = F(); this.trav = F(); this.born = F(); this.ev = I(-1); for (const k of ['px', 'py', 'pz', 'rx', 'rz']) this[k] = F(); this.sg = I(-1); this.chL = I(-1); this.chT = F(); this.why = I(0); this.block = I(-1);
    this.hs = new Float32Array(M * HN); this.hd = new Float32Array(M * HN); this.hv = new Float32Array(M * HN); this.free = []; for (let i = M - 1; i >= 0; i--) this.free.push(i); this.N = 0; this.in = 0; this.outN = 0; this.over = 0; this.laneT = new Float32Array(this.NL).fill(-9);
    this.EM = 1 << 18; this.eP = new Int32Array(this.EM).fill(-1); this.eT = new Float32Array(this.EM); this.eX = new Float32Array(this.EM * 3); this.eK = new Uint8Array(this.EM); this.eR = new Int32Array(this.EM); this.eD = new Int32Array(this.EM); this.eS = new Int32Array(this.EM); this.eN = 0;
    this.gin = []; this.edges.forEach((e, i) => { if (e.in && e.L > 14) for (let q = 0; q < e.n; q++) this.gin.push(e.l0 + q); }); this.gout = []; this.edges.forEach((e, i) => { if (e.out) this.gout.push(i); });
    this.cost = this.gout.map(() => new Float32Array(this.edges.length)); this.gout.forEach((_, i) => this.route(i)); this.flowM = 0; this.flowT = 0; this.changes = 0;
    if (this.target) this.scatter(this.target);
  }
  folds() { // tight turns: a car that comes out can touch the car behind it that goes in. fold = [first place, last place] of such pairs, from the start of the connector. Only one car at a time may be there.
    const E = this.E, W = 1.1, H = 2.25; this.nFold = 0; const over = (a, b) => { const X = a[0] - b[0], Z = a[1] - b[1]; if (X * X + Z * Z > 25) return false; for (const [u, v] of [[a[2], a[3]], [-a[3], a[2]], [b[2], b[3]], [-b[3], b[2]]]) { const r = q => H * Math.abs(q[2] * u + q[3] * v) + W * Math.abs(-q[3] * u + q[2] * v); if (Math.abs(X * u + Z * v) > r(a) + r(b)) return false; } return true; };
    for (let i = this.NL; i < E.length; i++) { const C = E[i], F = E[C.from], O = E[C.to], w = s => s < 0 ? at(F, Math.max(0, F.L + s)) : s > C.L ? at(O, Math.min(O.L, s - C.L)) : at(C, s), B = []; let rx, rz; for (let s = -Math.min(30, F.L - 5); s < C.L + Math.min(30, O.L); s += .5) { const a = w(s); if (!B.length) [rx, rz] = w(s - LEN); const l = Math.hypot(a[0] - rx, a[1] - rz) || 1, ux = (a[0] - rx) / l, uz = (a[1] - rz) / l; rx = a[0] - ux * LEN; rz = a[1] - uz * LEN; B.push([a[0] - ux * H, a[1] - uz * H, ux, uz, s]); }
      C.bd = B.filter(b => b[4] >= 0 && b[4] < C.L + 9);
      let lo = 1e9, hi = -1e9; for (let a = 0; a < B.length; a++) for (let b = a + 16; b < B.length; b++) if (over(B[a], B[b])) { lo = Math.min(lo, B[a][4]); hi = Math.max(hi, B[b][4]); } if (hi > lo) { C.fold = [lo - .5, hi + .5]; E[C.from].fold = true; this.nFold++; } }
    // a car that turns can touch a car that stands at the stop line of another street. That street then stops up to 4 m earlier.
    const byJ = {}; for (let i = this.NL; i < E.length; i++) (byJ[E[i].j] ||= []).push(E[i]); this.nBack = 0; for (let l = 0; l < this.NL; l++) { const F = E[l]; F.sb = 0; if (!F.con.length || F.L < 14) continue; const Q = byJ[E[F.con[0]].j].filter(q => q.from !== l); for (let b = 0; b <= 4; b += .5) { const p = at(F, F.L - .4 - b), t = at(F, F.L - .4 - b - LEN), h = Math.hypot(p[0] - t[0], p[1] - t[1]) || 1, me = [(p[0] + t[0]) / 2, (p[1] + t[1]) / 2, (p[0] - t[0]) / h, (p[1] - t[1]) / h]; if (!Q.some(q => q.bd.some(z => over(me, z)))) { F.sb = b; if (b) this.nBack++; break; } } } for (let i = this.NL; i < E.length; i++) delete E[i].bd;
  }
  gate(i) { // distance to the start of a tight turn that is not free
    const x = this.x, l = this.el[i], c = l >= this.NL ? l : this.nc[i]; if (c < 0) return 1e9; const C = this.E[c], f = C.fold; if (!f) return 1e9; const s = l === c ? x[i] : x[i] - this.E[C.from].L; if (s >= f[0]) return 1e9; let j = this.ah[i]; if (l === c) { if (j >= 0) return f[0] - s; }
    else { for (; j >= 0; j = this.ah[j]) if (this.nc[j] === c && x[j] - this.E[l].L >= f[0]) return f[0] - s; if (C.head >= 0) return f[0] - s; }
    for (j = this.E[C.to].tail; j >= 0 && x[j] + C.L <= f[1]; j = this.ah[j]) return f[0] - s; return 1e9;
  }
  route(k) { // travel time from each edge to way out k, with the present speeds
    const C = this.cost[k].fill(1e9), G = this.edges, q = [this.gout[k]], inq = new Uint8Array(G.length); C[q[0]] = 0; let h = 0; while (h < q.length) { const e = q[h++]; inq[e] = 0; const c = C[e] + G[e].L / Math.max(1.2, G[e].spd) + 3; for (const f of G[e].from) if (c < C[f] - .01) { C[f] = c; if (!inq[f]) { inq[f] = 1; q.push(f); } } }
  }
  pickDst(e) { let b = 0; for (let t = 0; t < 14; t++) { let r = this.R() * this.gout.length | 0; if (this.R() * 5 > this.edges[this.gout[r]].n + .8) continue; if (this.cost[r][e] < 1e8) { b = r; if (this.cost[r][e] > 45) return r; } } if (this.cost[b][e] > 1e8) for (let r = 0; r < this.gout.length; r++) if (this.cost[r][e] < 1e8) return r; return b; }
  put(l, x, v) { // new car in lane l
    const i = this.free.pop(); if (i === undefined) return -1; const e = this.E[l].edge; this.x[i] = x; this.v[i] = v; this.ac[i] = 0; this.nc[i] = this.rs[i] = this.hold[i] = -1; this.dst[i] = this.pickDst(e); this.wait[i] = 0; this.lat[i] = 0; this.vf[i] = .92 + this.R() * .16; this.gen[i]++; this.chL[i] = -1; this.brake[i] = 0; this.trav[i] = 0; this.born[i] = this.t; this.ev[i] = -1; this.vm[i] = v; this.steady[i] = this.R() * 100 < this.steadyPct ? 1 : 0; this.link(i, l); this.N++; this.choose(i); this.fresh(i); return i;
  }
  fresh(i) { const g = this.look(i); for (let h = 0; h < HN; h++) { const q = i * HN + h; this.hs[q] = g; this.hd[q] = this.v[i] - this.lv; this.hv[q] = this.v[i]; } }
  link(i, l) { const E = this.E[l]; this.el[i] = l; let b = -1, a = E.tail; while (a >= 0 && this.x[a] < this.x[i]) { b = a; a = this.ah[a]; } this.ah[i] = a; this.be[i] = b; if (a >= 0) this.be[a] = i; else E.head = i; if (b >= 0) this.ah[b] = i; else E.tail = i; }
  unlink(i) { const E = this.E[this.el[i]], a = this.ah[i], b = this.be[i]; if (a >= 0) this.be[a] = b; else E.head = b; if (b >= 0) this.ah[b] = a; else E.tail = a; }
  kill(i) { this.unlink(i); this.letgo(i); this.unres(i); this.el[i] = -1; this.N--; this.free.push(i); }
  letgo(i) { if (this.hold[i] >= 0) { this.E[this.hold[i]].cnt--; this.hold[i] = -1; } }
  unres(i) { if (this.rs[i] >= 0) { this.E[this.rs[i]].cnt--; this.inb[this.E[this.rs[i]].to]--; this.rs[i] = -1; } }
  scatter(n) { const w = []; for (let l = 0; l < this.NL; l++) { const E = this.E[l]; for (let x = 6 + this.R() * 4; x < E.L - 3; x += this.pack || 8.2) w.push([l, x]); } for (let i = w.length - 1; i > 0; i--) { const j = this.R() * (i + 1) | 0; [w[i], w[j]] = [w[j], w[i]]; } for (const [l, x] of w.slice(0, n)) { this.put(l, x, 3); this.in++; } for (let i = 0; i < this.max; i++) if (this.el[i] >= 0) this.fresh(i); }
  want(i, e) { let b = -1, m = 1e9; for (const t of this.edges[e].to) { const c = this.cost[this.dst[i]][t.g]; if (c < m) { m = c; b = t; } } return b; } // best next edge
  choose(i, room = false) { // connector at the end of this lane
    const E = this.E[this.el[i]]; let b = -1, m = 4e9; for (const c of E.con) { const C = this.E[c]; let w = this.cost[this.dst[i]][C.g] + (C.to % 7) * .001; if (room && !this.room(C)) w += 5e8; if (w < m) { m = w; b = c; } } this.nc[i] = b; if (m > 1e8 && b >= 0 && !room) this.dst[i] = this.pickDst(this.E[b].g);
  }
  room(C) { // is there a place for one more car, also when every car in front must stop?
     const O = this.E[C.to]; if (this.edges[O.edge].out && O.L < 30) return true; let a = O.L, n = this.inb[C.to]; for (let t = O.tail; t >= 0; t = this.ah[t]) { if (this.v[t] < 2) { a = this.x[t] - LEN; break; } n++; } return a - n * NEED >= Math.min(NEED, O.L - 1); }
  green(C) { const J = this.J[C.j]; if (!J.s || !this.signals) return 2; if (J.ph[C.e0] !== J.p) return 0; return J.u < J.len ? 2 : J.u < J.len + 3 ? 1 : 0; } // 2 green, 1 amber, 0 red
  demand(J, p) { // a car near the line that has room to go
    for (const l of J.al[p]) { const L = this.E[l], i = L.head; if (i >= 0 && L.L - this.x[i] < 22 + this.v[i] * 2) { const c = this.nc[i]; if (this.rs[i] >= 0 || c < 0 || this.room(this.E[c])) return true; } } return false; }
  lights(dt) { for (const J of this.J) { if (!J.s) continue; J.u += dt; if (J.u >= J.len + 5) { let p = J.p; for (let k = 1; k <= J.np; k++) { const q = (J.p + k) % J.np; if (this.demand(J, q)) { p = q; break; } if (k === J.np) p = (J.p + 1) % J.np; } J.p = p; J.u = 0; J.len = J.g[p]; } else if (J.u > 7 && J.u < J.len && !this.demand(J, J.p)) { for (let k = 1; k < J.np; k++) if (this.demand(J, (J.p + k) % J.np)) { J.len = J.u; break; } } } }
  grant(i, c, d) { // may car i use connector c?
    const C = this.E[c]; const J = this.J[C.j], O = this.E[C.to]; { const q = O.cl ?? -1; if (q >= 0 && (this.el[q] < 0 || this.nc[q] < 0 || this.rs[q] >= 0 || this.E[this.nc[q]].to !== C.to || this.wait[q] < 5)) O.cl = -1; else if (q >= 0 && q !== i && C.from !== this.el[q] && this.wait[i] <= this.wait[q] && this.green(this.E[this.nc[q]]) === 2) { this.why[i] = 4; return false; } if (this.wait[i] > 60 && d < 6 && this.green(C) === 2) O.cl = i; } if (this.green(C) < 2) { this.why[i] = 1; return false; } this.why[i] = 2; if (J.claim >= 0 && J.claim !== i) { const q = this.nc[J.claim]; if (this.el[J.claim] < 0 || q < this.NL || this.E[q].j !== C.j || this.t - J.claimT > 25 || this.green(this.E[q]) < 2) J.claim = -1; else if ((J.cr ? C.x : C.mg).includes(q) && this.wait[i] <= this.wait[J.claim] + 3) return false; }
    if (!this.room(C)) { this.why[i] = 4; if (J.claim === i) { if (this.t - J.claimT > 10) J.claim = -1; } else if (this.wait[i] > 15 && d < 6 && C.mg.length && (J.claim < 0 || this.wait[i] > this.wait[J.claim] + 3)) { J.claim = i; J.claimT = this.t; J.cr = 0; } return false; }
    const rem = d + C.L; for (let z = 0; z < C.x.length; z++) if (this.busy(C, C.x[z], C.xe[z], rem, i)) { if (this.wait[i] > 5 && d < 6 && (J.claim < 0 || (J.claim !== i && this.wait[i] > this.wait[J.claim] + 3))) { J.claim = i; J.claimT = this.t; J.cr = 1; } return false; }
    const sg = J.s && this.signals; if (!sg && d > 14) { let my = this.edges[C.e0].c; for (const q of C.x) if (this.edges[this.E[q].e0].c > my) return false; } // the smaller street reserves only at the line
    if (J.claim === i) J.claim = -1; C.cnt++; this.inb[C.to]++; this.rs[i] = c; J.last = this.t; return true;
  }
  stuck(i, L) { const b = this.block[i]; return this.v[i] < .3 && this.wait[i] > 1.5 && L.L - this.x[i] > 1.5 && b >= 0 && this.el[b] >= 0 && this.el[b] < this.NL && this.rs[b] < 0 && this.E[this.el[b]].edge === L.edge; } // stands behind a car that has no permission itself
  busy(C, q, xe, rem, i) { // is a car on connector q in the way of a new car that needs rem metres to the end of C?
    const Q = this.E[q], x = this.x; if (Q.cnt <= 0) return false; const F = this.E[Q.from]; const v = this.v[i];
    if (xe < 0) { // merge: enough room between the two, as in a zip
      const near = (r, j) => r < rem ? rem - r < LEN + 2 + Math.max(0, v - this.v[j]) * 1.6 : r - rem < LEN + 2 + Math.max(0, this.v[j] - v) * 1.6 + this.v[j] * .4;
      for (let j = Q.tail; j >= 0; j = this.ah[j]) if (near(Q.L - x[j], j)) return true; for (let j = F.head; j >= 0; j = this.be[j]) { if (this.rs[j] < 0) break; if (this.rs[j] === q && near(F.L - x[j] + Q.L, j)) return true; } return false; }
    for (let j = F.head; j >= 0; j = this.be[j]) { if (this.rs[j] < 0) break; if (this.rs[j] === q) return true; } for (let j = Q.tail; j >= 0; j = this.ah[j]) if (x[j] - LEN <= xe + .5) return true;
    for (let j = this.E[Q.to].tail; j >= 0 && x[j] < LEN + 1; j = this.ah[j]) if (this.hold[j] === q && Q.L + x[j] - LEN <= xe + .5) return true; return false;
  }
  sib(C, rem, i) { // the nearest car in front on a connector that ends in the same lane
    let g = 1e9; const x = this.x; this.sj = -1; for (const q of C.mg) { const Q = this.E[q]; if (Q.cnt <= 0) continue; const F = this.E[Q.from]; for (let j = Q.tail; j >= 0; j = this.ah[j]) { const r = Q.L - x[j]; if ((r < rem || (r === rem && j < i)) && rem - r - LEN < g) { g = rem - r - LEN; this.sj = j; } } for (let j = F.head; j >= 0; j = this.be[j]) { if (this.rs[j] < 0) break; if (this.rs[j] !== q) continue; const r = Q.L + F.L - x[j]; if ((r < rem || (r === rem && j < i)) && rem - r - LEN < g) { g = rem - r - LEN; this.sj = j; } } } return g;
  }
  past(q) { // the last car of connector q that has its nose in the next lane and its tail still in the junction: [car, place of its tail on q]
    const Q = this.E[q], j = this.E[Q.to].tail; return j >= 0 && this.x[j] < LEN && (this.hold[j] === q || !Q.x.length) ? j : -1;
  }
  look(i) { const g = this.look1(i); if (!this.E[this.el[i]].fold) return g; const d = this.gate(i); if (d < g) { this.lv = 0; return d; } return g; }
  look1(i) { // gap to the next thing in front. Sets lv (its speed) and lc_ (its car, or -1)
    const x = this.x, a = this.ah[i], c0 = this.el[i] >= this.NL ? this.el[i] : this.rs[i]; let sg = 1e9, sj = -1; if (c0 >= 0 && this.E[c0].mg.length) { const C = this.E[c0]; sg = this.sib(C, this.el[i] === c0 ? C.L - x[i] : this.E[this.el[i]].L - x[i] + C.L, i); sj = this.sj; }
    let g = this.look0(i); if (this.el[i] >= this.NL) { const C = this.E[c0]; for (const q in C.dv) { let t = this.E[q].tail; while (t >= 0 && (x[t] < x[i] || (x[t] === x[i] && t > i))) t = this.ah[t]; if (t >= 0 && x[t] - LEN < C.dv[q] && x[t] - LEN - x[i] < g) { g = x[t] - LEN - x[i]; this.lv = this.v[t]; this.ld = t; } if (t < 0 && (t = this.past(+q)) >= 0) { const y = this.E[q].L + x[t] - LEN; if (y < C.dv[q] && y > x[i] - LEN && y - x[i] < g) { g = y - x[i]; this.lv = this.v[t]; this.ld = t; } } } } if (sg < g) { this.lv = this.v[sj]; this.ld = sj; g = sg; } const l = this.el[i]; if (l < this.NL) { // a car that changes lane fills both lanes until it is across
      const G = this.gh[l]; for (let k = G.length - 1; k >= 0; k--) { const j = G[k], m = this.el[j]; if ((!this.lat[j] && (this.trav[j] - this.chT[j] > 13 || this.wait[j] > 19)) || this.chL[j] !== l || (m !== l + 1 && m !== l - 1) || m >= this.NL || this.E[m].edge !== this.E[l].edge) { G[k] = G[G.length - 1]; G.pop(); continue; } const y = this.map(m, l, x[j]); if (y > x[i] && y - LEN - x[i] < g) { g = y - LEN - x[i]; this.lv = this.v[j]; this.ld = j; } }
      if (this.chL[i] >= 0 && (Math.abs(this.lat[i]) > .1 || (this.trav[i] - this.chT[i] < 13 && this.wait[i] < 19))) { const o = this.chL[i], O = this.E[o]; if (o !== l && O.edge === this.E[l].edge) { const y = this.map(l, o, x[i]); let p = O.tail; while (p >= 0 && x[p] <= y) p = this.ah[p]; if (p >= 0 && x[p] - LEN - y < g) { g = x[p] - LEN - y; this.lv = this.v[p]; this.ld = p; } } } }
    return g;
  }
  look0(i) {
    const x = this.x, a = this.ah[i]; if (a >= 0) { this.lv = this.v[a]; this.ld = a; return x[a] - LEN - x[i]; }
    let E = this.E[this.el[i]], d = E.L - x[i], l = this.el[i], first = true, dst = this.dst[i]; this.ld = -1; this.lv = 0;
    for (let hop = 0; hop < 7 && d < 130; hop++) {
      if (l >= this.NL) { l = E.to; E = this.E[l]; if (E.tail >= 0) { this.ld = E.tail; this.lv = this.v[E.tail]; return d + x[E.tail] - LEN; } d += E.L; first = false; continue; }
      const e = this.edges[E.edge]; if (e.out) { this.lv = 30; return 1e3; }
      let c = first ? this.nc[i] : -1; if (!first) { let m = 1e9; for (const q of E.con) { const w = this.cost[dst][this.E[q].g]; if (w < m) { m = w; c = q; } } if (c < 0) c = E.con[0]; }
      const C = this.E[c], sb = E.sb; if (first && C.x.length && this.rs[i] !== c) { let g = 1e9, w = -1; for (const q of E.con) { const t = this.E[q].tail; if (t >= 0 && x[t] < LEN && d + x[t] - LEN < g) { g = d + x[t] - LEN; w = t; } } if (w >= 0) { this.why[i] = this.green(C) < 2 ? 1 : this.why[i]; this.ld = w; this.lv = this.v[w]; return Math.min(g, d + 1.2 - sb); } } if (C.x.length && !(first && this.rs[i] === c)) { if (first) { const D = Math.max(16, this.v[i] * this.v[i] / 3 + this.v[i] * 1.3); if (this.green(C) < 2) { this.lv = 0; this.why[i] = 1; return d + 1.2 - sb; } if (d > D) { this.lv = 30; return 1e3; } this.lv = 0; return d + 1.2 - sb; } if (this.green(C) < 1 || E.L < this.v[i] * this.v[i] / 3.4 + 4) { this.lv = 0; return d + 1.2 - sb; } this.lv = 30; return 1e3; }
      let g = 1e9, w = -1; for (const q of E.con) { const t = this.E[q].tail; if (t >= 0 && (q === c || x[t] - LEN < (C.dv[q] ?? 3))) { const s = d + x[t] - LEN; if (s < g) { g = s; w = t; } } else if (q !== c) { const j = this.past(q), y = j >= 0 ? this.E[q].L + x[j] - LEN : 0; if (j >= 0 && y < (C.dv[q] ?? 3) && d + y < g) { g = d + y; w = j; } } } if (w >= 0) { this.ld = w; this.lv = this.v[w]; return g; }
      d += C.L; l = c; E = C;
    }
    this.lv = 30; return 1e3;
  }
  vlim(i) { const E = this.E[this.el[i]]; let v; if (this.el[i] < this.NL) { v = this.edges[E.edge].v * this.vf[i]; const c = this.nc[i]; if (c >= 0) { const w = this.E[c].v, d = E.L - this.x[i]; if (w < v) v = Math.min(v, Math.sqrt(w * w + 2 * 1.4 * Math.max(0, d))); } } else v = Math.min(E.v, this.edges[E.g].v * this.vf[i]); if (this.steady[i]) v = Math.min(v, this.vm[i] + 1); return Math.max(v, 1.5); }
  acc(v, s, dv, v0) { return Math.max(-9, idm(v, Math.max(s, .1), dv, v0, this.T, this.a, this.b, this.s0)); }
  change(i) { // lane change, MOBIL (Kesting, Treiber, Helbing 2007)
    const l = this.el[i], E = this.E[l], e = this.edges[E.edge]; if (e.n < 2 || this.rs[i] >= 0 || this.hold[i] >= 0 || this.lat[i] || (this.chL[i] >= 0 && this.trav[i] - this.chT[i] < 16)) return; const x = this.x[i], v = this.v[i], rem = E.L - x; if (rem < 12 || x < LEN + 7 || v < .3) return; const t = this.want(i, E.edge); const need = t.ls, li = E.li; const ok = !need || (need >> li & 1) || e.out, v0 = this.vlim(i); const g0 = this.look(i); const a0 = this.acc(v, g0, v - this.lv, v0); let best = -1, bg = ok ? .25 : .05, urg = ok ? 0 : Math.min(1, 60 / rem);
    for (const j of this.gh[l]) if (this.chL[j] === l && this.el[j] >= 0 && this.el[j] < this.NL && this.E[this.el[j]].edge === E.edge && Math.abs(this.map(this.el[j], l, this.x[j]) - x) < 8 + v) return; // one car at a time leaves this place
    for (const s of [-1, 1]) {
      const q = li + s; if (q < 0 || q >= e.n) continue; const F = this.E[l + s], y = this.map(l, l + s, x); let a = F.head, f; { let p = F.tail; f = -1; while (p >= 0 && this.x[p] < y) { f = p; p = this.ah[p]; } a = p; } if ((f >= 0 && this.rs[f] >= 0) || F.cl >= 0) continue; // the car behind already has permission to cross
      let ga = a >= 0 ? this.x[a] - LEN - y : 1e3; if (a < 0) for (const c of F.con) { const j = this.E[c].tail; if (j >= 0) { const z = F.L - y + this.x[j] - LEN; if (z < ga && (this.x[j] < LEN + 3 || F.con.length === 1)) { ga = z; a = j; } } } const gf = f >= 0 ? y - LEN - this.x[f] : 1e3; if (f < 0 && y < 45 && F.feed) { let bad = false; for (const c of F.feed) { const C = this.E[c]; if (C.head >= 0) { const h = C.head, z = y - LEN + C.L - this.x[h]; if (z < 2 + Math.max(0, this.v[h] - v) * 2 + this.v[h] * .4) bad = true; } if (C.cnt > 0 && C.head < 0 && y < 22) bad = true; } if (bad || y < LEN + 3) continue; } { let bad = false; for (const j of this.gh[l + s]) if (this.chL[j] === l + s && this.el[j] >= 0 && this.el[j] < this.NL && this.E[this.el[j]].edge === F.edge && Math.abs(this.map(this.el[j], l + s, this.x[j]) - y) < 7 + v) bad = true; if (bad) continue; } const mg = 1.2 + .25 * v; if (ga < Math.max(Math.min(mg, 3 + v * .2), v < 3 ? 6 : 0) || gf < 1.2 + (f >= 0 ? Math.max(0, this.v[f] - v) * 1.2 : 0)) continue; const an = this.acc(v, ga, a >= 0 ? v - this.v[a] : -20, v0); if (an < -2.5 - urg * 1.5) continue; let dn = 0; if (f >= 0) { const v1 = this.vlim(f), af = this.acc(this.v[f], gf, this.v[f] - v, v1); if (af < -2 - urg * 2) continue; dn = this.acc(this.v[f], ga + gf + LEN, a >= 0 ? this.v[f] - this.v[a] : -20, v1) - af; }
      let bias = 0; if (!ok) { let to = 9; for (let m = 0; m < e.n; m++) if (need >> m & 1) { if (Math.abs(m - li) < Math.abs(to)) to = m - li; } bias = Math.sign(to) === s ? .4 + 5 * urg : -1; } else if (need && !(need >> q & 1)) bias = -.6 - 200 / (rem + 20);
      const gain = an - a0 - .2 * dn + bias; if (gain > bg) { bg = gain; best = s; this.nx = y; }
    }
    if (best > -1 && bg > -1 && (best === 1 || best === -1)) { } else if (best !== -1) return; if (bg <= (ok ? .25 : .05)) return;
    const y = this.nx; this.unlink(i); this.x[i] = y; this.link(i, l + best); this.lat[i] = -best * 3.3; this.gh[l].push(i); this.chL[i] = l; this.chT[i] = this.trav[i]; this.changes++; this.wait[i] = 0; this.choose(i); this.fresh(i); const b = this.be[i]; if (b >= 0) this.fresh(b);
  }
  step() {
    const { E, NL, x, v, ac, el, hs, hd, hv } = this, dt = DT, h = this.k % HN, d = (this.k - Math.min(HN - 1, Math.round(this.delay / dt)) + HN * 2) % HN, M = this.max;
    // ways in
    if (this.N < this.target) { const m = this.gin.length; let n = Math.min(this.target - this.N, 6); for (let q = 0; q < 10 && n > 0; q++) { const l = this.gin[this.R() * m | 0], T = E[l].tail; if (this.t - this.laneT[l] < 1.6 || (T >= 0 && x[T] - LEN < 5 + v[T] * .4)) continue; if (this.put(l, 0, T >= 0 ? Math.min(v[T] + 1, 9) : 9) < 0) break; this.in++; this.laneT[l] = this.t; n--; } }
    if (this.k % 20 === 0) { this.route((this.k / 20) % this.gout.length); }
    if (this.k % 40 === 0) { const n = this.edges.length, s = this.sv || (this.sv = new Float32Array(n)), c = this.sc || (this.sc = new Float32Array(n)); s.fill(0); c.fill(0); for (let i = 0; i < M; i++) if (el[i] >= 0 && el[i] < NL) { const e = E[el[i]].edge; s[e] += v[i]; c[e]++; } for (let e = 0; e < n; e++) { const g = this.edges[e], w = c[e] ? s[e] / c[e] : g.v; g.spd += (w - g.spd) * .12; } }
    if (this.k % 10 === 0) this.lights(.5);
    // reservations: the first car without one
    for (let l = 0; l < NL; l++) { const L = E[l]; let i = L.head; if (i < 0 || this.edges[L.edge].out) continue; let n = 0; while (i >= 0 && this.rs[i] >= 0) { if (this.stuck(i, L)) { for (let z = i; z >= 0; z = this.be[z]) this.unres(z); break; } i = this.be[i]; if (++n > 6) break; } if (i < 0 || n > 6) continue; const c = this.nc[i]; if (c < 0) { this.choose(i); continue; } if (!E[c].x.length) continue; const D = L.L - x[i], w = v[i]; if (D < Math.max(16, w * w / 3 + w * 1.3) && !this.stuck(i, L)) { if (!this.grant(i, c, D) && this.wait[i] > 22 && D < 8 && this.k % 40 === 0) { this.choose(i, true); if (this.nc[i] !== c) this.wait[i] = 8; } } }
    // what each driver sees
    for (let i = 0; i < M; i++) { if (el[i] < 0) continue; const g = this.look(i), q = i * HN; hs[q + h] = g; hv[q + h] = v[i]; hd[q + h] = v[i] - this.lv; this.block[i] = this.ld;
      const v0 = this.vlim(i); let a = this.acc(hv[q + d], hs[q + d], hd[q + d], v0); if (v[i] > v0 + .5) a = Math.min(a, -1.5);
      const w = v[i] - this.lv; if (w > 0 || g < 1) { const n = (v[i] * v[i] - this.lv * this.lv) / (2 * Math.max(g - .8, .05)); if (n > 3.2) a = Math.min(a, -n); } if (g < .6) a = -9; // guard without delay, city only
      if (this.brake[i] > 0) a = Math.min(a, -this.brake[i]); ac[i] = Math.max(-9, a); }
    // move
    let fl = 0; for (let i = 0; i < M; i++) {
      if (el[i] < 0) continue; let w = v[i] + ac[i] * dt, s; if (w < 0) { s = ac[i] < 0 ? -v[i] * v[i] / (2 * ac[i]) : 0; w = 0; } else s = (v[i] + w) * .5 * dt; v[i] = w; x[i] += s; fl += s; this.trav[i] += s; this.vm[i] += (w - this.vm[i]) * dt / 38; if (this.lat[i]) { const z = Math.min(1.5, (this.wait[i] > 4 ? .3 : .04) + w * .34) * dt; this.lat[i] = Math.abs(this.lat[i]) <= z ? 0 : this.lat[i] - Math.sign(this.lat[i]) * z; }
      this.wait[i] = w < .5 ? this.wait[i] + dt : Math.max(0, this.wait[i] - dt * 3); 
      let L = E[el[i]]; if (this.hold[i] >= 0 && el[i] < NL && x[i] > LEN + .3) this.letgo(i);
      while (x[i] >= L.L) {
        if (el[i] < NL) { if (this.edges[L.edge].out) { if (x[i] > L.L + LEN || L.L < 9) { this.kill(i); this.outN++; } break; } const c = this.nc[i]; if (c < 0 || (E[c].x.length && this.rs[i] !== c)) { if (x[i] > L.L + .01) this.over++; x[i] = L.L - .001; v[i] = 0; break; }
          this.letgo(i); if (E[c].x.length) { this.hold[i] = c; this.rs[i] = -1; } const y = x[i] - L.L; this.unlink(i); x[i] = y; this.link(i, c); this.J[E[c].j].last = this.t; L = E[c]; }
        else { const y = x[i] - L.L, o = L.to; if (L.x.length) this.inb[o]--; this.unlink(i); x[i] = y; this.link(i, o); L = E[o]; this.choose(i); }
      }
    }
    this.flowM += fl; this.flowT += dt;
    // lane changes, one car in 20 for each step
    if (this.lc) for (let i = this.k % 20; i < M; i += 20) if (el[i] >= 0 && el[i] < NL) this.change(i);
    // where does each stop come from?
    for (let i = 0; i < M; i++) if (el[i] >= 0) { if (this.ev[i] < 0) { if (v[i] < .4) { const b = this.block[i], p = b >= 0 ? this.ev[b] : -1; const id = this.eN++, q = id % this.EM; const live = p >= 0 && this.eN - p < this.EM; this.eP[q] = live ? p : -1; this.eT[q] = this.t; const s = this.pos(i); this.eX[q * 3] = s[0]; this.eX[q * 3 + 1] = s[1]; this.eX[q * 3 + 2] = s[2]; this.eS[q] = i; const k = this.brake[i] > 0 ? 3 : b < 0 && el[i] < NL ? this.why[i] === 1 ? 1 : 2 : 0; if (live) { const z = p % this.EM; this.eK[q] = this.eK[z]; this.eR[q] = this.eR[z]; this.eD[q] = this.eD[z] + 1; } else { this.eK[q] = k; this.eR[q] = id; this.eD[q] = 0; } this.ev[i] = id; } } else if (v[i] > 2.2) this.ev[i] = -1; }
    if (this.k % 20 === 0) for (let c = NL; c < E.length; c++) { const C = E[c]; if (!C.x.length) continue; const J = this.J[C.j], i = E[C.from].head; if (J.chk !== this.k) { J.chk = this.k; J.w = 0; } if (i >= 0 && E[C.from].L - x[i] < 8 && v[i] < .5) { J.w = 1; J.worst = Math.max(J.worst, this.t - J.last); } else if (!J.w) { } } if (this.k % 20 === 0) for (const J of this.J) if (J.cross && J.chk === this.k && !J.w) J.last = this.t;
    this.k++; this.t = this.k * dt; this.pose();
  }
  map(l, m, q) { // the same place across the street in another lane: both lanes have one point for each point of the centre line
    const A = this.E[l], B = this.E[m], S = A.S; if (A.n !== B.n) return q * B.L / A.L; let a = 0, b = A.n - 1; while (b - a > 1) { const k = a + b >> 1; if (S[k] <= q) a = k; else b = k; } return B.S[a] + (q - S[a]) / Math.max(1e-6, S[b] - S[a]) * (B.S[b] - B.S[a]); }
  pose() { // front point on the lane, rear point pulled behind it like a trailer
    const { el, px, py, pz, rx, rz, sg } = this; for (let i = 0; i < this.max; i++) { if (el[i] < 0) continue; const p = this.pos(i); let dx = p[0] - rx[i], dz = p[2] - rz[i], l = Math.hypot(dx, dz); if (sg[i] !== this.gen[i] || l > 12 || l < .01) { sg[i] = this.gen[i]; dx = Math.cos(p[3]); dz = Math.sin(p[3]); l = 1; } else if (this.wait[i] > 4) { const E = this.E[el[i]], y = this.x[i] - LEN; let q = null; if (y >= 0) q = at(E, y); else if (el[i] >= this.NL) { const F = this.E[E.from]; q = at(F, Math.max(0, F.L + y)); } if (q) { const k = .012, ux = p[0] - q[0], uz = p[2] - q[1], m = Math.hypot(ux, uz) || 1; dx = dx / l * (1 - k) + ux / m * k; dz = dz / l * (1 - k) + uz / m * k; l = Math.hypot(dx, dz); } } px[i] = p[0]; py[i] = p[1]; pz[i] = p[2]; rx[i] = p[0] - dx / l * LEN; rz[i] = p[2] - dz / l * LEN; }
  }
  pos(i) { const E = this.E[this.el[i]], P = E.P, S = E.S, q = this.x[i]; let a = 0, b = E.n - 1; while (b - a > 1) { const m = a + b >> 1; if (S[m] <= q) a = m; else b = m; } const f = (q - S[a]) / Math.max(1e-6, S[b] - S[a]), A = a * 3, B = b * 3; const dx = P[B] - P[A], dz = P[B + 1] - P[A + 1], l = Math.hypot(dx, dz) || 1; const L = this.lat[i], rx = -dz / l, rz = dx / l; return [P[A] + dx * f + rx * L, P[A + 2] + (P[B + 2] - P[A + 2]) * f, P[A + 1] + dz * f + rz * L, Math.atan2(dz, dx)]; }
}
