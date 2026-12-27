import * as T from 'three';
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const P = new Uint8Array(512); { const r = rng(1806); const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = r() * (i + 1) | 0; [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
export const hash = (a, b = 0) => { let h = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const G = [1, 1, 0, -1, 1, 0, 1, -1, 0, -1, -1, 0, 1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, -1, 0, 1, 1, 0, -1, 1, 0, 1, -1, 0, -1, -1, 1, 1, 0, 0, -1, 1, -1, 1, 0, 0, -1, -1];
export function n3(x, y, z) {
  const fx = Math.floor(x), fy = Math.floor(y), fz = Math.floor(z), X = fx & 255, Y = fy & 255, Z = fz & 255; x -= fx; y -= fy; z -= fz;
  const u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10), w = z * z * z * (z * (z * 6 - 15) + 10);
  const g = (h, a, b, c) => { h = (h & 15) * 3; return G[h] * a + G[h + 1] * b + G[h + 2] * c; };
  const A = P[X] + Y, B = P[X + 1] + Y, AA = P[A] + Z, AB = P[A + 1] + Z, BA = P[B] + Z, BB = P[B + 1] + Z;
  const a = g(P[AA], x, y, z), b = g(P[BA], x - 1, y, z), c = g(P[AB], x, y - 1, z), d = g(P[BB], x - 1, y - 1, z), e = g(P[AA + 1], x, y, z - 1), f = g(P[BA + 1], x - 1, y, z - 1), h = g(P[AB + 1], x, y - 1, z - 1), i = g(P[BB + 1], x - 1, y - 1, z - 1);
  const p = a + u * (b - a), q = c + u * (d - c), r = e + u * (f - e), s = h + u * (i - h), m = p + v * (q - p), n = r + v * (s - r); return m + w * (n - m);
}
export const fbm = (x, y, z, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += a * n3(x, y, z); x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; z = z * 2.03 + 1.3; a *= .5; } return s; };
export const ridge = (x, y, z, o = 5) => { let s = 0, a = .5, w = 1; for (let i = 0; i < o; i++) { let n = 1 - Math.abs(n3(x, y, z)) * 1.9; n = Math.max(n, 0); n *= n; s += a * n * w; w = clamp(n * 1.6); x = x * 2.07 + 5.1; y = y * 2.07; z = z * 2.07 + 9.3; a *= .5; } return s; };
// smooth curve through [x,y] points
export const curve = p => x => { const n = p.length; if (x <= p[0][0]) return p[0][1]; if (x >= p[n - 1][0]) return p[n - 1][1]; let i = 0; while (x > p[i + 1][0]) i++; const m = k => k <= 0 || k >= n - 1 ? (k <= 0 ? (p[1][1] - p[0][1]) / (p[1][0] - p[0][0]) : (p[n - 1][1] - p[n - 2][1]) / (p[n - 1][0] - p[n - 2][0])) : (p[k + 1][1] - p[k - 1][1]) / (p[k + 1][0] - p[k - 1][0]); const h = p[i + 1][0] - p[i][0], t = (x - p[i][0]) / h, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * p[i][1] + (t3 - 2 * t2 + t) * h * m(i) + (3 * t2 - 2 * t3) * p[i + 1][1] + (t3 - t2) * h * m(i + 1); };
// parametric surface. f(u,v) -> [x,y,z]; id = paint part; closed shapes are turned to face outward
export function grid(nu, nv, f, { id = 0, wrap = false, orient = true, uv = null } = {}) {
  const pos = [], M = [], UV = [], ix = []; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { const u = i / nu, v = j / nv; pos.push(...f(u, v)); M.push(id); UV.push(...(uv ? uv(u, v) : [u, v])); }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; ix.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('aM', new T.Float32BufferAttribute(M, 1)); g.setAttribute('uv', new T.Float32BufferAttribute(UV, 2));
  if (orient) turn(pos, ix); g.setIndex(ix); g.computeVertexNormals(); const n = g.attributes.normal;
  if (wrap) for (let i = 0; i <= nu; i++) { const a = i * (nv + 1), b = a + nv, v = new T.Vector3(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize(); n.setXYZ(a, v.x, v.y, v.z); n.setXYZ(b, v.x, v.y, v.z); }
  return g;
}
function turn(p, ix) { let cx = 0, cy = 0, cz = 0; const n = p.length / 3; for (let i = 0; i < n; i++) { cx += p[i * 3]; cy += p[i * 3 + 1]; cz += p[i * 3 + 2]; } cx /= n; cy /= n; cz /= n; let V = 0; for (let i = 0; i < ix.length; i += 3) { const [a, b, c] = [ix[i] * 3, ix[i + 1] * 3, ix[i + 2] * 3], ax = p[a] - cx, ay = p[a + 1] - cy, az = p[a + 2] - cz, bx = p[b] - cx, by = p[b + 1] - cy, bz = p[b + 2] - cz, dx = p[c] - cx, dy = p[c + 1] - cy, dz = p[c + 2] - cz; V += ax * (by * dz - bz * dy) + ay * (bz * dx - bx * dz) + az * (bx * dy - by * dx); } if (V < 0) for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; } }
export function mirrorX(g) { const h = g.clone(), p = h.attributes.position, n = h.attributes.normal, ix = [...h.index.array]; for (let i = 0; i < p.count; i++) { p.setX(i, -p.getX(i)); n.setX(i, -n.getX(i)); } for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; } h.setIndex(ix); return h; }
export function merge(gs) { let n = 0, m = 0; for (const g of gs) { n += g.attributes.position.count; m += g.index.count; } const o = new T.BufferGeometry(), names = Object.keys(gs[0].attributes), ix = new Uint32Array(m); for (const k of names) { const s = gs[0].attributes[k].itemSize, a = new Float32Array(n * s); let q = 0; for (const g of gs) { a.set(g.attributes[k].array, q); q += g.attributes[k].array.length; } o.setAttribute(k, new T.BufferAttribute(a, s)); } let v = 0, q = 0; for (const g of gs) { const a = g.index.array; for (let i = 0; i < a.length; i++) ix[q++] = a[i] + v; v += g.attributes.position.count; } o.setIndex(new T.BufferAttribute(ix, 1)); return o; }
