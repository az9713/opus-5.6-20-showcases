# The dog: one smooth skin around bones, a gait without foot slide, and a small mind (walk, run, wait, sit, look at me). Forward is -z.
const Y = preload("res://layout.gd")
const Geo = preload("res://geo.gd")
# bones: 0 pelvis 1 chest 2 neck 3 head 4 tail 5 tail tip; legs FL FR HL HR: 6,7 8,9 10,11 12,13 (upper, lower)
static var J := [Vector3(0, .50, .26), Vector3(0, .53, -.02), Vector3(0, .60, -.30), Vector3(0, .80, -.44), Vector3(0, .56, .37), Vector3(0, .47, .58)]
static var LEG := []
static var RC := [] # round cones: [bone, a, b, ra, rb]
static func _static_init():
	for i in 4:
		var x = -.105 if i % 2 == 0 else .105; var z = -.25 if i < 2 else .28
		LEG.append([Vector3(x, .40, z), Vector3(x, .235, z + .035), Vector3(x, .045, z)] if i < 2 else [Vector3(x, .43, z), Vector3(x, .215, z + .10), Vector3(x, .045, z + .055)])
	for l in LEG: J.append(l[0]); J.append(l[1])
	for q in [[0, 0, .50, .30, 0, .49, .10, .135, .13], [0, 0, .47, .24, 0, .47, .12, .12, .12], [1, 0, .49, .06, 0, .47, -.20, .135, .165], [1, 0, .44, -.12, 0, .41, -.27, .145, .135], [1, 0, .56, -.24, 0, .50, -.35, .12, .11],
		[2, 0, .57, -.29, 0, .76, -.41, .125, .095], [2, 0, .48, -.36, 0, .66, -.43, .095, .080], [3, 0, .815, -.44, 0, .825, -.49, .098, .092], [3, 0, .787, -.53, 0, .765, -.665, .062, .047], [3, 0, .755, -.52, 0, .735, -.64, .048, .034],
		[3, -.080, .848, -.425, -.112, .725, -.440, .036, .046], [3, .080, .848, -.425, .112, .725, -.440, .036, .046], [4, 0, .55, .36, 0, .47, .57, .046, .062], [5, 0, .47, .57, 0, .44, .84, .068, .020], [5, 0, .43, .60, 0, .35, .76, .055, .022]]: RC.append([q[0], Vector3(q[1], q[2], q[3]), Vector3(q[4], q[5], q[6]), q[7], q[8]])
	for i in 4:
		var l = LEG[i]; var b = 6 + i * 2; var h: Vector3 = l[0]; var k: Vector3 = l[1]; var p: Vector3 = l[2]
		if i < 2: RC.append([b, h + Vector3(0, .05, -.01), k, .082, .046]); RC.append([b, h + Vector3(0, -.02, .05), k + Vector3(0, .03, .03), .05, .028])
		else: RC.append([b, h + Vector3(0, .03, -.02), h.lerp(k, .6) + Vector3(0, 0, -.045), .116, .070]); RC.append([b, h.lerp(k, .6) + Vector3(0, 0, -.04), k, .064, .036]); RC.append([b, h + Vector3(0, -.02, .06), k + Vector3(0, .05, .02), .06, .030])
		RC.append([b + 1, k, p, .042 if i < 2 else .036, .034]); RC.append([b + 1, p + Vector3(0, -.008, .005), p + Vector3(0, -.014, -.050), .039, .036])
static func cone(p: Vector3, c: Array) -> float: var a: Vector3 = c[1]; var ab: Vector3 = c[2] - a; var t = clampf((p - a).dot(ab) / ab.length_squared(), 0, 1); return (p - a - ab * t).length() - lerpf(c[3], c[4], t)
static func sdf(p: Vector3) -> float:
	var d = 1e9
	for c in RC: var e = cone(p, c); var h = maxf(.035 - absf(d - e), 0); d = minf(d, e) - h * h / .14
	return d
# mesh by surface nets. BI, BW: 4 bones and 4 weights for each vertex
static func mesh() -> Dictionary:
	var g = Geo.new(); var BI := PackedFloat32Array(); var BW := PackedFloat32Array(); var S = .0185; var lo = Vector3(-.26, -.02, -.79); var nx = 29; var ny = 54; var nz = 95; var F := PackedFloat32Array(); F.resize(nx * ny * nz)
	for k in nz:
		for j in ny:
			for i in nx: F[(k * ny + j) * nx + i] = sdf(lo + Vector3(i, j, k) * S)
	var vi = {}; var st = [1, nx, nx * ny]; var ax = [Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)]
	for k in nz - 1:
		for j in ny - 1:
			for i in nx - 1:
				var o = (k * ny + j) * nx + i; var c = 0; var s = Vector3.ZERO
				for a in 3:
					var b = (a + 1) % 3; var d = (a + 2) % 3
					for u in 2:
						for v in 2:
							var q = o + st[b] * u + st[d] * v; var f0 = F[q]; var f1 = F[q + st[a]]
							if (f0 < 0) != (f1 < 0): s += ax[b] * u + ax[d] * v + ax[a] * (f0 / (f0 - f1)); c += 1
				if c == 0: continue
				var p = lo + (Vector3(i, j, k) + s / c) * S; var e = .006; vi[o] = g.P.size(); g.P.append(p)
				g.N.append(Vector3(sdf(p + ax[0] * e) - sdf(p - ax[0] * e), sdf(p + ax[1] * e) - sdf(p - ax[1] * e), sdf(p + ax[2] * e) - sdf(p - ax[2] * e)).normalized()); g.U.append(Vector2(p.z, p.y)); g.M.append(Vector2(Y.DARK if Vector3(p.x * 1.1, p.y - .784, p.z + .712).length() < .036 else Y.DOG, .5))
				var w = []; w.resize(14); w.fill(0.0)
				for q in RC: w[q[0]] = maxf(w[q[0]], exp(-maxf(cone(p, q), -.01) * 42))
				var ix = range(14); ix.sort_custom(func(a, b): return w[a] > w[b]); var t = w[ix[0]] + w[ix[1]] + w[ix[2]] + w[ix[3]]
				for a in 4: BI.append(ix[a]); BW.append(w[ix[a]] / t)
	for k in range(1, nz - 1):
		for j in range(1, ny - 1):
			for i in range(1, nx - 1):
				var o = (k * ny + j) * nx + i; var f0 = F[o] < 0
				for a in 3:
					if f0 == (F[o + st[a]] < 0): continue
					var b = st[(a + 1) % 3]; var c = st[(a + 2) % 3]; var A = vi.get(o, -1); var B = vi.get(o - b, -1); var C = vi.get(o - b - c, -1); var D = vi.get(o - c, -1)
					if mini(mini(A, B), mini(C, D)) < 0: continue
					g.I.append_array([A, B, C, A, C, D])
	var rigid = func(b):
		while BI.size() < g.P.size() * 4: BI.append_array([b, 0, 0, 0]); BW.append_array([1, 0, 0, 0])
	for x in [-1, 1]: g.lathe([[0, -.013], [.011, -.008], [.0145, 0], [.011, .008], [0, .013]], Vector3(x * .052, .848, -.553), Y.DARK, 8)
	rigid.call(3)
	g.surf(24, 6, func(u, v): var a = u * TAU; var b = v * TAU; var r = .124 + .012 * cos(b); return Vector3(cos(a) * r, .018 * sin(b), sin(a) * r).rotated(Vector3.RIGHT, -.60) + Vector3(0, .650, -.366), Y.COLLAR, null, .5); rigid.call(2)
	g.lathe([[0, -.02], [.017, -.012], [.017, .012], [0, .02]], Vector3(0, .550, -.492), Y.COLLAR, 8, 1.0, Basis.IDENTITY, 1.0); rigid.call(2)
	return { g = g, BI = BI, BW = BW }
# ---- the mind and the gait
var s := 5.0; var u := .55; var v := 0.0; var ph := 0.0; var amp := 0.0; var sit := 0.0; var look := 0.0; var turn := 0.0; var state := "wait"; var still := 0.0; var t := 0.0; var cal := 0.0; var wag := 0.0; var face := 0.0; var stride := 1.0
var B := []; var pos := Vector3.ZERO
func _init():
	B.resize(16); B.fill(Transform3D.IDENTITY)
func reset(at: float): s = at + 5.0; u = .55; v = 0; ph = 0; amp = 0; sit = 0; look = 0; turn = 0; state = "wait"; still = 0; t = 0; cal = 0; wag = 0; face = 0
func step(dt: float, ms: float, mv: float, end: float): # ms, mv = position and speed of the man
	t += dt; cal = maxf(0, cal - dt); var gap = s - ms; still = still + dt if absf(mv) < .15 else 0.0; var want = 2.7 if cal > 0 else 5.0
	var tv = clampf(mv + (want - gap) * (1.6 if cal > 0 else .9), -1.5 if cal > 0 else 0.0, 5.4)
	if gap > want + 1.6 and mv < 1.2: tv = 0
	if s >= end: tv = minf(tv, 0)
	if still > 1.2 and gap > want - .8: tv = -1.3 if cal > 0 and gap > want + .2 else 0.0
	if sit > .3 or absf(tv) < .12: tv = 0
	var wf = 1.0 if tv < 0 else (0.0 if tv > 0 else roundf(face)); var f0 = face; face += clampf(wf - face, -2.2 * dt, 2.2 * dt); var tr = face != f0
	if (tv < 0 and face < .8) or (tv > 0 and face > .2): tv = 0
	v += clampf(tv - v, -6 * dt, 4 * dt); s = minf(s + v * dt, end); var tu = .3 if s > Y.L * 6 else .55 + .25 * sin(s * .21); u += (tu - u) * minf(1, absf(v) * dt * .5); var sp = absf(v); stride = lerpf(.62, 1.35, Y.ss(1.2, 4, sp)); ph += (v * cos(face * PI) + (.55 if tr else 0.0)) * dt / stride
	amp += clampf((1.0 if sp > .1 else (.3 if tr else 0.0)) - amp, -3.5 * dt, 6 * dt)
	if amp < .02 and sp < .05: ph = roundf(ph * 2) / 2
	sit += clampf((1.0 if still > 2.2 and sp < .05 and cal <= 0 and face < .02 else 0.0) - sit, -2.6 * dt, 1.5 * dt); look += clampf((1.0 if (sp < .3 and (still > .5 or gap > 5.4)) or cal > 0 or gap > 6.4 else 0.0) - look, -2.2 * dt, 2.4 * dt); turn += clampf((1.0 if sit > .05 else 0.0) - turn, -1.8 * dt, 1.4 * dt)
	wag += dt * (11.0 if look > .5 else 6 + sp); state = "sit" if sit > .5 else ("run" if sp > 2.3 else ("walk" if sp > .12 else "wait"))
static func rx(a: float) -> Transform3D: return Transform3D(Basis(Vector3.RIGHT, a), Vector3.ZERO)
static func eu(x: float, y: float, z: float) -> Transform3D: return Transform3D(Basis.from_euler(Vector3(x, y, z)), Vector3.ZERO)
static func mv(p: Vector3) -> Transform3D: return Transform3D(Basis.IDENTITY, p)
# bone matrices in the frame of one world. off = metres of path before this world, eye = eye of the man in that frame
func pose(off: float, eye: Vector3) -> Vector3:
	var l = Y.line(s - off); var y0 = Y.path_y(s - off); var n = Vector3(cos(l.z), 0, sin(l.z)); var P = Vector3(l.x, 0, l.y) + n * u; P.y = y0; var S = Y.ss(0, 1, sit); var sp = absf(v); var rn = Y.ss(1.8, 3.4, sp); var yaw = -l.z - Y.ss(0, 1, turn) * 1.0 - Y.ss(0, 1, face) * PI; var a = amp; var p = ph * TAU; var br = sin(t * 2.2) * .004
	var slope = (Y.path_y(s - off + .4) - Y.path_y(s - off - .4)) / .8 * cos(face * PI); var bob = a * (.010 * sin(p * 2) * (1 - rn) + .040 * sin(p + .6) * rn); var pit = a * .05 * rn * sin(p + 2) + atan(slope) * (1 - S)
	var root = mv(P) * Transform3D(Basis(Vector3.UP, yaw), Vector3.ZERO); var W = []; W.resize(14); W[0] = root * mv(Vector3(0, J[0].y + bob - .27 * S, J[0].z - .02 * S)) * rx(pit + S * .72); var ch = func(q, b, m): return W[q] * mv(J[b] - J[q]) * m
	W[1] = ch.call(0, 1, rx(-a * rn * .10 * sin(p + 2) + S * .06 + br * 2))
	var to = eye - root * Vector3(0, .8, -.44); var ly = atan2(-to.x, -to.z) - yaw; var yy = atan2(sin(ly), cos(ly)); var lk = Y.ss(0, 1, look); var hy = clampf(yy, -2.2, 2.2) * lk; var up = clampf(atan2(to.y, Vector2(to.x, to.z).length()), -.3, .9) * lk
	W[2] = ch.call(1, 2, eu(-S * .62 - pit * .6 + a * .04 * sin(p * 2 + 1), hy * .45, 0)); W[3] = ch.call(2, 3, eu(up * .9 - S * .12 - a * .03 * sin(p * 2 + 1), hy * .58, .12 * lk * sin(t * .7)))
	var wg = sin(wag) * (.32 + .25 * lk) * (1 - rn * .5); W[4] = ch.call(0, 4, eu(-.62 * (1 - S) + rn * .30 - S * .45 + .06 * sin(p), wg, 0)); W[5] = ch.call(4, 5, eu(-.42 + rn * .2 + S * .30, wg * .8, 0)); var inv = root.affine_inverse()
	for i in 4:
		var f = i < 2; var L0 = LEG[i]; var hip: Vector3 = inv * (W[1 if f else 0] * (L0[0] - J[1 if f else 0])); var o = lerpf([.0, .5, .75, .25][i], [.0, .12, .5, .62][i], rn); var c = fposmod(ph + o, 1); var stn = lerpf(.64, .42, rn); var z = L0[2].z; var y = L0[2].y; var trv = stride * stn
		if c < stn: z += (c / stn - .5) * trv * a
		else: var q = (c - stn) / (1 - stn); z += (.5 - q * q * (3 - 2 * q)) * trv * a; y += sin(PI * q) * lerpf(.075, .13, rn) * a
		y += slope * -z * (1 - S)
		if S > 0: z = z + S * .06 if f else lerpf(z, .02, S)
		var l1 = L0[0].distance_to(L0[1]); var l2 = L0[1].distance_to(L0[2]); var r1 = atan2(L0[1].z - L0[0].z, L0[0].y - L0[1].y); var r2 = atan2(L0[2].z - L0[1].z, L0[1].y - L0[2].y)
		var dy = y - hip.y; var dz = z - hip.z; var d = clampf(Vector2(dy, dz).length(), absf(l1 - l2) + .004, l1 + l2 - .002); var t1 = atan2(dz, -dy) + acos(clampf((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); var k = Vector3(hip.x, hip.y - cos(t1) * l1, hip.z + sin(t1) * l1); var t2 = atan2(z - k.z, -(y - k.y)); var b = 6 + i * 2
		W[b] = root * mv(hip) * rx(-(t1 - r1)); W[b + 1] = root * mv(k) * rx(-(t2 - r2))
	for i in 14: B[i] = W[i] * mv(-J[i])
	pos = P; return P
