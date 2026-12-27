# The walk: input, the man, the dog, the gates, the picture on the screen, the titles and the menu.
extends Control
const Y = preload("res://layout.gd")
const X = preload("res://render.gd")
const Dog = preload("res://dog.gd")
const Music = preload("res://music.gd")
const FILES = ["point", "wood", "tene", "deco", "op", "dada"]
const RESF = 1.0
var rmax := 1.0; var N := 6; var LW: float = 5 * Y.L + Y.END
var styles := []; var worlds := []; var dog := Dog.new(); var dogm := {}; var rd: RenderingDevice
var ms := 1.2; var mu := 0.0; var mv := 0.0; var yaw := 0.0; var pitch := .075; var mt := 0.0; var mph := 0.0; var bob := 0.0; var smv := 0.0; var smu := 0.0 # the man
var W := 1920; var H := 1080; var res := 1.0; var tgs := {}; var outT: RID; var outZ: RID; var fout: RID; var tex2 := Texture2DRD.new(); var comp := {}; var csets := {}; var open_box; var view_rect := TextureRect.new()
var args := {}; var only := -1; var mode := "load"; var auto := false; var hud := true; var acc := 0.0; var entered := [-1, 0.0]; var music = Music.new(); var want_mouse := false; var fps := 60.0; var lastT; var lastK := 0; var chk := 0.0; var ui
func _ready():
	for a in OS.get_cmdline_user_args(): var q = a.split("=", true, 1); args[q[0]] = q[1] if q.size() > 1 else "1"
	RenderingServer.set_default_clear_color(Color(.08, .067, .05)); add_child(view_rect); view_rect.stretch_mode = TextureRect.STRETCH_SCALE; view_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; view_rect.flip_v = false; add_child(music); ui = preload("res://ui.gd").new(); ui.main = self; add_child(ui); ui.build()
	if args.has("test"): W = int(args.get("w", 1920)); H = int(args.get("h", 1080)); get_window().borderless = true; get_window().size = Vector2i(W, H); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	else: get_window().mode = Window.MODE_MAXIMIZED
	if args.has("only"): only = int(args.only)
	await get_tree().process_frame; boot()
func boot():
	if not args.has("test"): Engine.max_fps = 72
	var t0 = Time.get_ticks_msec(); X.setup(); rd = X.rd; print("GPU ", rd.get_device_name()); var g = preload("res://geo.gd").new(); g.box(Vector3(0, Y.GH / 2 - .25, 0), Vector3(Y.GW * 2, Y.GH + .5, 1), Y.PORTAL); open_box = X.Mesh0.new(g.bytes(), g.I.to_byte_array(), X.VF.mesh)
	var D = FileAccess.open_compressed("res://baked/dog.bin", FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var(); dogm.mesh = X.Mesh0.new(D.v, D.i, X.VF.skin); size_out(); var dim = X.Targets.new(64, 64); dim.dabs()
	var fs = FILES if not args.has("grey") else ["grey", "grey", "grey", "grey", "grey", "grey"]
	for i in N if not args.has("art") else 0:
		var S = load("res://styles/%s.gd" % fs[i]).new(); styles.append(S); ui.loading(S.name, float(i) / N)
		if not args.has("test"): await get_tree().process_frame; await get_tree().process_frame
		worlds.append(X.new(S, dogm, dim) if only < 0 or only == i else null)
	music.setup(styles); print("load ms ", Time.get_ticks_msec() - t0, " shader errors ", X.errors, " texture MiB ", rd.get_memory_usage(RenderingDevice.MEMORY_TOTAL) / 1048576); dog.reset(1.2)
	if args.has("test"): mode = "test"; ui.hide_all(); var T = load("res://tests.gd").new(); T.m = self; add_child(T); await T.run(); get_tree().quit(1 if X.errors else 0)
	else: ui.set_mode("start")
func size_out():
	for r in [outT, outZ]: if r.is_valid(): rd.free_rid(r)
	csets.clear(); outT = X.tex(W, H, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, RenderingDevice.TEXTURE_USAGE_COLOR_ATTACHMENT_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT); outZ = X.tex(W, H, RenderingDevice.DATA_FORMAT_D32_SFLOAT_S8_UINT, RenderingDevice.TEXTURE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT); fout = rd.framebuffer_create([outT, outZ]); tex2 = Texture2DRD.new(); tex2.texture_rd_rid = outT; view_rect.texture = tex2; view_rect.position = Vector2.ZERO; view_rect.size = Vector2(W, H)
	if comp.is_empty():
		var h = "#version 450\nlayout(set=0,binding=0) uniform sampler2D a; layout(push_constant) uniform PC{ vec2 out2; float fx,big; }; layout(location=0) out vec4 o; vec3 at(vec2 u){ return texture(a,vec2(u.x,1.-u.y)).rgb; } float lu(vec3 c){ return dot(c,vec3(.3,.59,.11)); }\n"; var v = "#version 450\n" + X.FSV
		var f = h + "void main(){ bool bg=big>1.5; float al=bg?big-2.:big; vec2 uv=gl_FragCoord.xy/out2,px=1./out2; if(bg){ vec2 q=px*.27; o=vec4((at(uv+vec2(-q.x,-q.y))+at(uv+vec2(q.x,-q.y))+at(uv+vec2(-q.x,q.y))+at(uv+q))*.25,al); if(fx<.5) return; px*=.8; }
			vec3 col=at(uv),A=at(uv+px*vec2(-1,-1)),B=at(uv+px*vec2(1,-1)),C=at(uv+px*vec2(-1,1)),D=at(uv+px); float la=lu(A),lb=lu(B),lc=lu(C),ld=lu(D),lm=lu(col),mn=min(lm,min(min(la,lb),min(lc,ld))),mx=max(lm,max(max(la,lb),max(lc,ld))); if(fx>.5&&mx-mn>.06){ vec2 d=vec2(-((la+lb)-(lc+ld)),(la+lc)-(lb+ld)); d=clamp(d/(min(abs(d.x),abs(d.y))+max((la+lb+lc+ld)*.03,.008)),-6.,6.)*px; vec3 a1=.5*(at(uv+d*(1./3.-.5))+at(uv+d*(2./3.-.5))),b1=a1*.5+.25*(at(uv-d*.5)+at(uv+d*.5)); float l=lu(b1); col=l<mn||l>mx?a1:b1; } o=vec4(col,al); }"
		comp.s = X.shader(v, f, "comp"); comp.ms = X.shader(v, h + "void main(){ if(texture(a,vec2(gl_FragCoord.x/out2.x,1.-gl_FragCoord.y/out2.y)).a>.5) discard; o=vec4(1.); }", "stencil"); var fb = rd.framebuffer_get_format(fout); var T = RenderingDevice.RENDER_PRIMITIVE_TRIANGLES
		comp.stencil = X.pipe(comp.ms, fb, null, T, -1, false, 1, false, 1); comp.main = X.pipe(comp.s, fb, null, T, -1, false, 1, false, 2); comp.under = X.pipe(comp.s, fb, null, T, -1, false, 1, false, 3); comp.next = X.pipe(comp.s, fb, null, T, -1, false, 1, true, 3)
func target(slot: String, k: int):
	var r = styles[k].ssaa; var w = roundi(W * res * r / 2) * 2; var h = roundi(H * res * r / 2) * 2; var n = slot + str(r); var t = tgs.get(n)
	if t == null or t.w != w or t.h != h:
		if t: t.free_all()
		csets.clear(); t = X.Targets.new(w, h); tgs[n] = t
	return t
const FRAME = [0x9a7a40, 0xb83a28, 0x6a4a1c, 0xc8a048, 0x808080, 0xb0a070] # mean colour of each gate frame
func head(s: float, k: int) -> float: return Y.line(s - Y.L if s > Y.L and k < N - 1 else (s + Y.L if s < 0 and k > 0 else s)).z # heading of the path, the same in both worlds at a gate
func view(off: float) -> Dictionary: # the camera in the frame of one world
	var s = ms - off; var q = Y.line(s); var k = roundi(off / Y.L); var h = (head(s - 1, k) + head(s + 1, k) + head(s + 3, k) + head(s + 5, k)) / 4 * .8 + yaw; var p = Vector3(q.x + cos(q.z) * mu, Y.path_y(clampf(s, 0, Y.END + 5)) + 1.62 + bob, q.y + sin(q.z) * mu)
	var F = Vector3(sin(h) * cos(pitch), sin(pitch), -cos(h) * cos(pitch)); var r = Vector3(cos(h), 0, sin(h)); return cam(p, F, r)
func cam(p: Vector3, F: Vector3, r: Vector3) -> Dictionary:
	var u = r.cross(F); var ty = tan(deg_to_rad(50.0) / 2) if W >= H else tan(deg_to_rad(68.0) / 2); var tx = ty * W / H; return { cam = p, F = F, R = r * tx, U = u * ty, r = r, u = u, tx = tx, ty = ty, t = mt, VP = PackedFloat32Array([r.x / tx, u.x / ty, 0, F.x, r.y / tx, u.y / ty, 0, F.y, r.z / tx, u.z / ty, 0, F.z, -r.dot(p) / tx, -u.dot(p) / ty, .06, -F.dot(p)]) }
func gate_rect(v: Dictionary, z0: float): # box of a gate on the screen, 0 to 1
	var a = Vector2(1e9, 1e9); var b = -a; var f = 0; var back = 0
	for p in Y.gate_pts():
		var d = p + Vector3(0, 0, z0) - v.cam; var w = d.dot(v.F)
		if w < .1: back += 1; continue
		f += 1; var q = Vector2(d.dot(v.r) / v.tx, d.dot(v.u) / v.ty) / w; a = a.min(q); b = b.max(q)
	if f == 0: return null
	if back: return Rect2(0, 0, 1, 1)
	a = (a * .5 + Vector2(.5, .5)).clamp(Vector2.ZERO, Vector2.ONE); b = (b * .5 + Vector2(.5, .5)).clamp(Vector2.ZERO, Vector2.ONE)
	return Rect2(a, b - a) if b.x - a.x > .001 and b.y - a.y > .001 else null
func world_at(s: float) -> int: return clampi(int(s / Y.L), 0, N - 1)
func paint_frame():
	var k = world_at(ms); var v = view(k * Y.L); var fwd = v.F.z < 0; var nb = -1; var mask = null; var t = target("m", k); var eye = v.cam
	if only < 0 and (k < N - 1 if fwd else k > 0):
		var z0 = -Y.L if fwd else 0.0
		if gate_rect(v, z0) != null: nb = k + 1 if fwd else k - 1; mask = { z = z0, s = 1.0 if fwd else -1.0, geo = worlds[nb].gate if fwd else null, open = open_box, col = nb, fr = FRAME[nb] }
	var dl = dog.s - k * Y.L; var p0 = dog.pose(k * Y.L, eye); var on = dl > -1 and (nb < 0 or not fwd or dl < Y.L + .7) and (dl < Y.L + .7 or k == N - 1) and not args.has("nodog")
	var o = { dog = p0, bones = dog.B, dog_on = on, gate = k > 0, dog_clip = Vector3(-Y.L, 0, -1) if fwd and k < N - 1 else (Vector3(0, 0, 1) if k > 0 else Vector3.ZERO) }
	if mask: o.mask = mask
	worlds[k].render(t, v, o); lastT = t; lastK = k; var t2 = null
	if nb >= 0:
		var sh = Y.L if fwd else -Y.L; var v2 = cam(v.cam + Vector3(0, 0, sh), v.F, v.r); t2 = target("n", nb); var r = gate_rect(v2, 0.0 if fwd else -Y.L); var d2 = dog.s - nb * Y.L; var on2 = (d2 > -.8 if fwd else d2 < Y.L + .7) and not args.has("nodog"); var p2 = dog.pose(nb * Y.L, v2.cam)
		var px = Vector2(4.0 / t2.w, 4.0 / t2.h); var rr = Rect2(r.position - px, r.size + px * 2).intersection(Rect2(0, 0, 1, 1)); worlds[nb].render(t2, v2, { dog = p2, bones = dog.B, dog_on = on2, gate = nb > 0, rect = rr, clip = Vector3(.5, 0, 1) if fwd else Vector3(-Y.L, 0, -1), dog_clip = Vector3(0, 0, 1) if fwd else Vector3(-Y.L, 0, -1) }.merged({ mask = { z = -Y.L, s = 1.0, geo = worlds[nb + 1].gate, open = open_box, col = nb + 1, fr = FRAME[nb + 1] } } if fwd and nb < N - 1 else {}))
	var l = rd.draw_list_begin(fout, RenderingDevice.DRAW_CLEAR_ALL, [Color(0, 0, 0, 1)], 1.0, 0)
	if t2: blit(l, "stencil", comp.ms, t, k)
	blit(l, "main", comp.s, t, k)
	var al = Y.ss(.3, 3.2, ms - k * Y.L) if fwd and k > 0 else 1.0 # the far gate appears slowly after the change of the world
	if t2 and al < 1: blit(l, "under", comp.s, t, k)
	if t2: blit(l, "next", comp.s, t2, nb, al)
	rd.draw_list_end()
func blit(l: int, n: String, sh: RID, t, k: int, al := 1.0):
	var key = [n, t.w, "m" if n != "next" else "n"]
	if not csets.has(key): csets[key] = X.uni(sh, 0, [[0, X.sN if n == "stencil" else X.sL, t.o]])
	rd.draw_list_bind_render_pipeline(l, comp[n]); rd.draw_list_bind_uniform_set(l, csets[key], 0); rd.draw_list_set_push_constant(l, PackedFloat32Array([W, H, 1.0 if styles[k].fxaa else 0.0, 2.0 + al if t.w > W * 1.05 else al]).to_byte_array(), 16); rd.draw_list_draw(l, false, 1, 3)
# one fixed step of the man and the dog. f, a = -1 to 1
func step(dt: float, f: float, a: float, run := false):
	mt += dt; var tv = f * (4.3 if run else 1.65); smv += clampf(tv - smv, -7 * dt, 4 * dt); smu += clampf(a * 1.1 - smu, -6 * dt, 6 * dt); var s0 = ms; ms = clampf(ms + smv * dt, .4, LW); mv = (ms - s0) / dt
	if mv == 0 and absf(smv) > .1: smv = 0
	mu = clampf(mu + smu * dt, -1.25, 1.25); mph += mv * dt / 1.45; bob = .018 * sin(mph * TAU * 2) * clampf(absf(mv), 0, 1); dog.step(dt, ms, mv, LW + 3.4)
func place(s: float): ms = s; mu = 0; yaw = 0; pitch = .075; smv = 0; smu = 0; mv = 0; bob = 0; mph = 0; dog.reset(s)
func _process(dt: float):
	if mode in ["load", "test"]: return
	var sz = Vector2i(get_viewport().get_visible_rect().size)
	if sz.x > 15 and sz.y > 15 and (sz.x != W or sz.y != H): W = sz.x; H = sz.y; size_out()
	fps = lerpf(fps, 1.0 / maxf(dt, .0005), .05); dt = minf(dt, .1)
	if mode == "play":
		acc += dt; var f = float(held(KEY_W) or held(KEY_UP)) - float(held(KEY_S) or held(KEY_DOWN)); var a = float(held(KEY_D) or held(KEY_RIGHT)) - float(held(KEY_A) or held(KEY_LEFT)); var n = 0
		while acc >= 1.0 / 60 and n < 6: step(1.0 / 60, 1.0 if auto and f == 0 else f, a, held(KEY_SHIFT)); acc -= 1.0 / 60; n += 1
		if auto and mv > .5: yaw *= exp(-dt * .5)
		if not args.has("fix"): # hold 45 frames per second: fewer picture points when the GPU is slow
			chk += dt
			if chk > 2.5: chk = 0; res = maxf(.6, res * .88) if fps < 44 and res > .6 else (minf(rmax, res / .88) if fps > 64 else res)
	music.tick(world_at(ms), mode == "play", dt); paint_frame(); ui.tick()
func held(k: int) -> bool: return Input.is_key_pressed(k)
func mouse(on: bool): want_mouse = on; if not args.has("sim"): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if on else Input.MOUSE_MODE_VISIBLE
func _notification(w): if w == NOTIFICATION_APPLICATION_FOCUS_OUT and mode == "play" and not args.has("sim"): ui.set_mode("pause")
func _input(e):
	if e is InputEventMouseMotion and mode == "play": yaw = clampf(yaw + e.relative.x * .0022, -PI, PI); pitch = clampf(pitch - e.relative.y * .0020, -.75, .75)
	if e is InputEventKey and e.pressed and not e.echo:
		var k = e.keycode
		if k == KEY_ESCAPE or k == KEY_M: if mode in ["play", "pause"]: ui.set_mode("pause" if mode == "play" else "play"); get_viewport().set_input_as_handled(); return
		if k == KEY_F11: get_window().mode = Window.MODE_MAXIMIZED if get_window().mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		if mode != "play": return
		match k:
			KEY_F: dog.cal = 4; ui.msg("You call the dog")
			KEY_C: auto = not auto; ui.msg("Automatic walk on" if auto else "Automatic walk off")
			KEY_H: hud = not hud; ui.msg("Titles on" if hud else "Titles off")
			KEY_N: music.mute = not music.mute; ui.msg("Music off" if music.mute else "Music on")
			KEY_Q: rmax = .72 if rmax > .9 else 1.0; res = rmax; ui.msg("Low picture quality" if res < .9 else "High picture quality")
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6: place((k - KEY_1) * Y.L + 1.2); entered = [-1, 0.0]
