# The ground plan. It is the same in each style. Metres, y up, the path runs to -z. One world is L metres long.
const NAMES = ["SKY", "SEA", "GROUND", "PATH", "WALL", "ROOF", "WIN", "DOOR", "SHUT", "LEAF", "CYP", "PINE", "TRUNK", "FLOWER", "ROCK", "MOUNT", "HILL", "TWALL", "TROOF", "HULL", "SAIL", "DOG", "COLLAR", "DARK", "TERR", "GATE", "PORTAL", "GRASS", "PERSON", "EXTRA", "EXTRB", "EXTRC"]
enum { SKY, SEA, GROUND, PATH, WALL, ROOF, WIN, DOOR, SHUT, LEAF, CYP, PINE, TRUNK, FLOWER, ROCK, MOUNT, HILL, TWALL, TROOF, HULL, SAIL, DOG, COLLAR, DARK, TERR, GATE, PORTAL, GRASS, PERSON, EXTRA, EXTRB, EXTRC }
const L = 40.0
const SEAY = -3.6
const HW = 1.75 # half width of the path
const GW = 2.5 # half width and height of the gate opening
const GH = 3.1
const HOUSE = Vector3(-15.0, 4.2, -58.0)
const HA = 0.36 # turn of the front
const HS = 1.36 # size of the house
const PINE1 = [6.2, -29.0, 1.0]
const PINE2 = [4.9, -10.8, 1.25]
const OLIVE = [-10.3, -20.5, 1.05]
const CYPS = [[-24.5, -66.0, 11.0], [-10.6, -66.5, 9.4], [-5.2, -58.5, 6.6], [-2.6, -61.5, 5.2], [-28.0, -54.0, 9.0]]
const BZ = [Vector2(0, -40), Vector2(0, -47), Vector2(-4.2, -49.5), Vector2(-12.9, -52.8)]
static var BP: Array = _bz() # points of the path to the house: x, z, length
static var BL: float = BP[60].z
static var END: float = L + BL - 6.8 # the walk stops in front of the house
static func _bz() -> Array:
	var r = []; var l = 0.0; var p = BZ[0]
	for i in 61:
		var q: Vector2 = BZ[0].bezier_interpolate(BZ[1], BZ[2], BZ[3], i / 60.0); l += q.distance_to(p); p = q; r.append(Vector3(q.x, q.y, l))
	return r
static func ss(a: float, b: float, x: float) -> float:
	x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
static func px(z: float) -> float: # the same formula is in pathAt() in head.txt
	return 0.0 if z > 0 or z < -L else -0.75 * (1 - cos(z / L * TAU))
static func _at(q: float) -> Vector2:
	if q <= L: return Vector2(px(-q), -q)
	var l = minf(q - L, BL); var i = 1
	while i < 60 and BP[i].z < l: i += 1
	var a: Vector3 = BP[i - 1]; var b: Vector3 = BP[i]; var k = (l - a.z) / (b.z - a.z); return Vector2(lerpf(a.x, b.x, k), lerpf(a.y, b.y, k))
# centre line: s -> x, z, heading. heading 0 = -z, positive = to the right
static func line(s: float) -> Vector3:
	var a = _at(s - 0.05); var b = _at(s + 0.05); var c = _at(s); return Vector3(c.x, c.y, atan2(b.x - a.x, -(b.y - a.y)))
# signed distance from the centre line (right = +) and position along it
static func info(x: float, z: float) -> Vector2:
	if z >= -L: return Vector2(x - px(z), -z)
	var m = 1e9; var r = Vector2(x, -z)
	for i in 60:
		var a: Vector3 = BP[i]; var b: Vector3 = BP[i + 1]; var dx = b.x - a.x; var dz = b.y - a.y
		var k = clampf(((x - a.x) * dx + (z - a.y) * dz) / (dx * dx + dz * dz), 0, 1); var ex = x - a.x - dx * k; var ez = z - a.y - dz * k; var d = ex * ex + ez * ez
		if d < m: m = d; r = Vector2(sqrt(d) * (1.0 if dx * ez - dz * ex >= 0 else -1.0), L + lerpf(a.z, b.z, k))
	return r
static func path_y(s: float) -> float:
	return 0.3 * pow(sin(PI * clampf(s / L, 0, 1)), 2) if s <= L else HOUSE.y * ss(L + 2.5, L + BL - 2.5, s)
static func h2(x: float, z: float) -> float:
	var s = sin(x * 127.1 + z * 311.7) * 43758.5453; return s - floorf(s)
static func vn(x: float, z: float) -> float:
	var i = floorf(x); var j = floorf(z); var a = x - i; var b = z - j; var u = a * a * (3 - 2 * a); var v = b * b * (3 - 2 * b)
	return lerpf(lerpf(h2(i, j), h2(i + 1, j), u), lerpf(h2(i, j + 1), h2(i + 1, j + 1), u), v)
static func fb(x: float, z: float, o := 4) -> float:
	var s = 0.0; var a = 0.5; var k = 1.0
	for i in o: s += a * vn(x * k + i * 7.3, z * k - i * 3.1); a *= 0.5; k *= 2.03
	return s
static func ground(x: float, z: float) -> float:
	var q = info(x, z); var d = q.x; var dl = maxf(0, -d - 2.3); var dr = maxf(0, d - 2.1)
	var h = 2.7 * (1 - exp(-dl * dl / 46)) + 6 * ss(20, 62, dl) - 7.2 * ss(1.2, 17, dr + 2.4 * (fb(x * .1 + 9, z * .1) - .5))
	if dl > 0: h += (fb(x * .22, z * .22) - .47) * 1.1 * ss(0, 4, dl)
	if dr > 0: h += (fb(x * .3, z * .3) - .47) * .5 * ss(0, 3, dr)
	h = lerpf(-7, h, ss(-108, -70, z + 8 * fb(x * .05, 3)))
	h = lerpf(h, HOUSE.y, ss(15.2, 12.6, Vector2(x - HOUSE.x, (z - HOUSE.z) * 1.05).length()))
	return lerpf(h, path_y(q.y), ss(HW + 1.6, HW * .8, absf(d))) if z < 12 else h
static func gate_pts() -> Array:
	var r = []
	for x in [-1, 1]:
		for y in [-.2, GH + 1.8]:
			for z in [-.5, .5]: r.append(Vector3(x * (GW + 1.5), y, z))
	return r
