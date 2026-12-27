// 2D canvas thread work: twisted rope on a path, and the four string-art drawings
import { COL, mix } from './gl.js';
const rgb = (c, k = 1, w = 0) => `rgb(${c.map(v => Math.round(Math.min(1, mix(v * k, 1, w)) * 255))})`;
export const css = n => rgb(COL[n]);
export function fit(cv, w, h, d) { const W = Math.round(w * d), H = Math.round(h * d); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; } const c = cv.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h); return c; }
// cubic path through points with given tangents: [[x,y,dx,dy], ...] -> dense points with arc length
export function curve(k, step = 5) {
  const o = []; let L = 0; for (let i = 0; i < k.length - 1; i++) { const [x0, y0, a, b] = k[i], [x1, y1, c, d] = k[i + 1], n = Math.max(4, Math.ceil((Math.hypot(x1 - x0, y1 - y0) + Math.hypot(a, b) * .3) / step)); for (let j = i ? 1 : 0; j <= n; j++) { const t = j / n, u = 1 - t, x = u * u * (1 + 2 * t) * x0 + t * u * u * a + t * t * (3 - 2 * t) * x1 - t * t * u * c, y = u * u * (1 + 2 * t) * y0 + t * u * u * b + t * t * (3 - 2 * t) * y1 - t * t * u * d; if (o.length) L += Math.hypot(x - o[o.length - 1][0], y - o[o.length - 1][1]); o.push([x, y, L]); } }
  return o;
}
export function rope(c, pts, w, name, o = {}) {
  const col = COL[name], end = pts[pts.length - 1][2], a = (o.from || 0) * end, b = (o.to ?? 1) * end; if (b - a < 1) return; let i = 0;
  const at = l => { while (i < pts.length - 2 && pts[i + 1][2] < l) i++; while (i > 0 && pts[i][2] > l) i--; const p = pts[i], q = pts[i + 1], t = (l - p[2]) / (q[2] - p[2] || 1), d = q[2] - p[2] || 1; return [mix(p[0], q[0], t), mix(p[1], q[1], t), (q[0] - p[0]) / d, (q[1] - p[1]) / d]; };
  const line = (ox, oy) => { c.beginPath(); let f = at(a); c.moveTo(f[0] + ox, f[1] + oy); for (const p of pts) if (p[2] > a && p[2] < b) c.lineTo(p[0] + ox, p[1] + oy); f = at(b); c.lineTo(f[0] + ox, f[1] + oy); c.stroke(); };
  c.lineCap = o.cap || 'round'; c.lineJoin = 'round';
  if (o.shadow !== 0) { const s = o.shadow || .13; c.strokeStyle = `rgba(6,48,32,${s})`; c.lineWidth = w * 1.5; line(w * .12, w * .42); c.lineWidth = w * 1.05; line(w * .12, w * .36); }
  c.strokeStyle = rgb(col, .52); c.lineWidth = w; line(0, 0);
  // plies: short slanted lens strokes across the rope
  const P = w * .74; c.lineCap = 'round';
  for (const [lw, k, wh, sh] of [[.47, .92, 0, 0], [.26, 1.08, .16, -.06], [.09, 1.1, .55, -.12]]) {
    c.strokeStyle = rgb(col, k, wh); c.lineWidth = w * lw; c.beginPath();
    for (let l = Math.ceil(a / P) * P; l < b - P * .6; l += P) { const m = at(l + P * .5), r = w * (lw > .4 ? .27 : .25), al = w * .50, nx = -m[3], ny = m[2], s = sh * w; c.moveTo(m[0] - nx * r - m[2] * al + nx * s, m[1] - ny * r - m[3] * al + ny * s); c.quadraticCurveTo(m[0] + nx * s, m[1] + ny * s, m[0] + nx * r + m[2] * al + nx * s, m[1] + ny * r + m[3] * al + ny * s); }
    c.stroke();
  }
}
// string art. k 0..1 moves with scroll and pointer
const lineSet = (c, L, col, a, w) => { c.strokeStyle = col; c.globalAlpha = a; c.lineWidth = w; c.beginPath(); for (const [x, y, X, Y] of L) { c.moveTo(x, y); c.lineTo(X, Y); } c.stroke(); c.globalAlpha = 1; };
const pins = (c, P, col, r) => { c.fillStyle = col; c.beginPath(); for (const [x, y] of P) { c.moveTo(x + r, y); c.arc(x, y, r, 0, 7); } c.fill(); };
export const ART = {
  contracts(c, w, h, k) { // two pages, each clause tied to its pair: ruled surfaces from page edge to page edge
    const n = 46, m = w * .11, t = h * .12, H = h * .76, P = [], q = 1 - Math.abs(k * 2 - 1) * .35;
    const L = i => [m, t + H * i / n], R = i => [w - m, t + H * i / n], M = i => [w * .5, t + H * i / n], a = [], b = [], d = [];
    for (let i = 0; i <= n; i++) { P.push(L(i), R(i), M(i)); a.push([...L(i), ...M(Math.max(0, Math.min(n, n - i * q * 1.0)))]); b.push([...M(i), ...R(Math.max(0, Math.min(n, n - i * q)))]); if (i % 2 < 1) d.push([...L(i), ...R(Math.max(0, Math.min(n, (i * 1.0 + n * .5 * k) % (n + 1))))]); }
    lineSet(c, d, css('forest'), .55, 1); lineSet(c, a, '#fff', .95, 1.3); lineSet(c, b, '#ffd98a', 1, 1.3); pins(c, P, css('forest'), 2);
  },
  maths(c, w, h, k) { // times table on a circle: line from i to i*m
    const n = 220, r = Math.min(w, h) * .44, f = 2 + 1.0 * k, X = w / 2, Y = h / 2, p = i => { const a = i / n * 2 * Math.PI + Math.PI; return [X + r * Math.cos(a), Y + r * Math.sin(a)]; }, S = [[], [], []], P = [];
    for (let i = 0; i < n; i++) { S[Math.floor(i / n * 3)].push([...p(i), ...p(i * f)]); P.push(p(i)); }
    lineSet(c, S[0], '#f9c04a', .85, 1.1); lineSet(c, S[1], '#ff8fc4', .85, 1.1); lineSet(c, S[2], '#b8e35a', .85, 1.1); pins(c, P, '#e9f9ec', 1.3);
  },
  code(c, w, h, k) { // an open and a close angle bracket; each string joins one arm to the other
    const n = 40, P = [], off = Math.round(k * 12), arm = (d, u, i) => { const f = i / n; return [w * .5 + d * (w * .10 + w * .33 * (1 - f)), h * .5 + u * h * .40 * f]; };
    for (const d of [-1, 1]) { const a = [], b = []; for (let i = 0; i <= n; i++) { P.push(arm(d, -1, i), arm(d, 1, i)); a.push([...arm(d, -1, i), ...arm(d, 1, n - i)]); if (i + off + 8 <= n) b.push([...arm(d, -1, i + off + 8), ...arm(-d, -1, n - i)], [...arm(d, 1, i + off + 8), ...arm(-d, 1, n - i)]); } lineSet(c, b, css('forest'), .55, 1); lineSet(c, a, d < 0 ? '#fff' : '#ffd98a', .95, 1.4); }
    pins(c, P, '#fff', 2.8);
  },
  plans(c, w, h, k) { // bundles of tasks go through three gates; the last gate waits for one thread
    const G = [.09, .36, .64, .91].map(v => v * w), n = 34, y = (a, b, i) => h * (a + (b - a) * i / n), P = [], q = .5 + .5 * Math.sin(k * 3);
    const seg = (g, a, b, c2, d) => { const o = []; for (let i = 0; i <= n; i++) { const p = [G[g], y(a, b, i)], r = [G[g + 1], y(c2, d, i)]; o.push([...p, ...r]); P.push(p, r); } return o; };
    lineSet(c, seg(0, .10, .44, .62, .30), css('forest'), .9, 1.1); lineSet(c, seg(0, .56, .90, .88, .66), '#fff', .95, 1.1);
    lineSet(c, seg(1, .30, .62, .46, .12), '#fff', .95, 1.1); lineSet(c, seg(1, .66, .88, .60, .90), css('blue'), .9, 1.1); lineSet(c, seg(1, .30, .88, .90, .46), css('coral'), .75, 1.0);
    lineSet(c, seg(2, .12, .90, .5 + .36 * q, .5 - .36 * q), css('forest'), .9, 1.1); pins(c, P, css('forest'), 1.7);
  },
};
