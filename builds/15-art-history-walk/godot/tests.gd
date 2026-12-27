# Tests and pictures. Run through tools/hidden.py. Arguments after --: test shot=DIR list=k:s:yaw:pitch:u,... | stab | perf=FILE | play=DIR sim | film=DIR from= to= | menu=DIR | art
extends Node
var m
func grab(tex: RID, w: int, h: int, f := Image.FORMAT_RGBA8) -> Image: return Image.create_from_data(w, h, false, f, m.rd.texture_get_data(tex, 0))
func img() -> Image: var im = grab(m.outT, m.W, m.H); im.convert(Image.FORMAT_RGB8); return im
func at(k: int, s: float, yaw := 0.0, pitch := .075, u := 0.0, n := 90): # walk to a place, so that the dog has a natural pose
	m.place(k * 40 + s); m.ms = maxf(.4, k * 40 + s - n / 60.0 * 1.65); m.dog.reset(m.ms); m.smv = 1.65; m.mt = 20 + s
	for i in n: m.step(1.0 / 60, 1, 0)
	m.ms = k * 40 + s; m.mu = u; m.yaw = yaw; m.pitch = pitch; m.entered = [k, m.mt - 6]
func wait(n := 1): for i in n: await get_tree().process_frame
func screen(f: String): await wait(2); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(f, .93)
func run():
	if m.args.has("art"): var A = load("res://art.gd").new(); add_child(A); await A.run()
	if m.args.has("shot"): await shot()
	if m.args.has("stab"): await stab()
	if m.args.has("perf"): await perf()
	if m.args.has("menu"): await menu()
	if m.args.has("play"): await play()
	if m.args.has("film"): await film()
func shot():
	DirAccess.make_dir_recursive_absolute(m.args.shot); var i = 0
	for q in m.args.list.split(","):
		var a = q.split(":"); at(int(a[0]), float(a[1]), float(a[2]) if a.size() > 2 else 0.0, float(a[3]) if a.size() > 3 else .075, float(a[4]) if a.size() > 4 else 0.0); m.paint_frame(); var f = "%s/%d.jpg" % [m.args.shot, i]; i += 1
		if m.args.has("hud"): m.ui.tick(); await wait(2); m.paint_frame(); await screen(f)
		else: await wait(); img().save_jpg(f, .93)
# Do the marks stay on the surfaces? 60 pictures (30 per second) of a slow walk in each style. Picture n is projected into picture n+3 with depth and camera.
# moved = mean colour difference of the same surface points; still = difference without projection; control = the same test for a pattern that is fixed to the screen.
func stab():
	for k in m.N:
		if m.worlds[k] == null: continue
		at(k, 9.0); var A = null; var sum = [0.0, 0.0, 0.0, 0]; var W = m.W; var H = m.H; var dir = m.args.get("stab")
		for i in 60:
			m.step(1.0 / 60, 1, 0); m.step(1.0 / 60, 1, 0); m.paint_frame(); await wait()
			if dir != "1": DirAccess.make_dir_recursive_absolute(dir + "/" + str(k)); img().save_jpg("%s/%d/%03d.jpg" % [dir, k, i], .92)
			if i % 3: continue
			var T = m.lastT; var v = m.view(k * 40); var B = { c = img(), n = grab(T.n, T.w, T.h, Image.FORMAT_RGBAH), id = grab(T.c, T.w, T.h), w = T.w, h = T.h, v = v }
			if A:
				for y in range(6, H - 6, 10):
					for x in range(6, W - 6, 10):
						var qx = int((x + .5) / W * A.w); var qy = int((1 - (y + .5) / H) * A.h); var id = A.id.get_pixel(qx, qy).a8; var d = A.n.get_pixel(qx, qy).a
						if id in [0, 1, 21, 22, 23, 26] or d > 60: continue
						var P = A.v.cam + (A.v.F + A.v.R * ((x + .5) / W * 2 - 1) + A.v.U * (1 - (y + .5) / H * 2)) * d; var e = P - v.cam; var cw = e.dot(v.F); var u = (e.dot(v.r) / v.tx / cw * .5 + .5) * W - .5; var t = (.5 - e.dot(v.u) / v.ty / cw * .5) * H - .5
						if u < 2 or t < 2 or u > W - 3 or t > H - 3 or Vector2(u - x, t - y).length() < 1.5: continue
						var rx = int((u + .5) / W * B.w); var ry = int((1 - (t + .5) / H) * B.h)
						if B.id.get_pixel(rx, ry).a8 != id or absf(B.n.get_pixel(rx, ry).a - cw) > .03 * cw: continue
						var iu = int(u); var iv = int(t); var c = B.c.get_pixel(iu, iv).lerp(B.c.get_pixel(iu + 1, iv), u - iu).lerp(B.c.get_pixel(iu, iv + 1).lerp(B.c.get_pixel(iu + 1, iv + 1), u - iu), t - iv); var a = A.c.get_pixel(x, y); var b = B.c.get_pixel(x, y); var f = func(X, Y): return 127 + 120 * sin(X * .7) * sin(Y * .7)
						sum[0] += (absf(c.r - a.r) + absf(c.g - a.g) + absf(c.b - a.b)) * 85; sum[1] += (absf(b.r - a.r) + absf(b.g - a.g) + absf(b.b - a.b)) * 85; sum[2] += absf(f.call(u, t) - f.call(x, y)); sum[3] += 1
			A = B
		print("STAB %-18s projected %.1f  not projected %.1f  ratio %.2f  control %.1f  points %d" % [m.styles[k].name, sum[0] / sum[3], sum[1] / sum[3], sum[0] / sum[1], sum[2] / sum[3], sum[3]])
# Frame time: 150 frames in each place without a limit, in the real window. The GPU time comes from time stamps of the RenderingDevice.
func perf():
	var L = []; print("PERF window ", get_window().size, " picture ", m.W, "x", m.H)
	for q in [[4, "start"], [20, "middle"], [36, "at the gate"]]:
		for k in m.N:
			if k == 5 and q[0] == 36: continue
			at(k, q[0]); var t = []; await wait(3); var t0 = Time.get_ticks_usec()
			for i in 150: m.step(1.0 / 60, .2, 0); m.paint_frame(); await wait(); var t1 = Time.get_ticks_usec(); t.append((t1 - t0) / 1000.0); t0 = t1
			t.sort(); var me = 0.0
			for x in t: me += x / t.size()
			L.append("%-18s %-12s mean %.1f ms = %.0f fps   95 %% of the frames below %.1f ms" % [m.styles[k].name, q[1], me, 1000 / me, t[142]]); print("PERF ", L[-1])
func menu():
	DirAccess.make_dir_recursive_absolute(m.args.menu); at(0, 8.0); m.mt = 40; m.entered = [0, 0.0]; m.ui.set_mode("start"); m.mode = "test"; m.paint_frame(); m.ui.tick(); await screen(m.args.menu + "/start.jpg"); at(3, 12.0); m.ui.set_mode("pause"); m.mode = "test"; m.paint_frame(); m.ui.tick(); await screen(m.args.menu + "/pause.jpg"); m.ui.hide_all()
func key(k: int, down := true): var e = InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e)
func tap(k: int): key(k); await wait(2); key(k, false); await wait(2)
func secs(t: float): await get_tree().create_timer(t).timeout
var bad := 0
func ok(n: String, c: bool, x = ""): print("PLAY ", "ok   " if c else "FAIL ", n, "  ", x); bad += 0 if c else 1
# the complete walk with keys and mouse events, as a user does it
func play():
	m.args.fix = ""; var dir = m.args.play; DirAccess.make_dir_recursive_absolute(dir); m.place(1.2); m.ui.set_mode("start"); await secs(.3); ok("start screen shows", m.ui.panel.visible and m.mode == "start"); await tap(KEY_ENTER); await secs(.2); ok("Enter on the button starts", m.mode == "play" and not m.ui.panel.visible, m.mode); ok("mouse is taken in play", m.want_mouse)
	var s = m.ms; key(KEY_W); await secs(1.5); key(KEY_W, false); ok("W walks", m.ms - s > 1.5, "%.2f m" % (m.ms - s)); await secs(.5); s = m.ms; key(KEY_S); await secs(1); key(KEY_S, false); ok("S goes back", m.ms < s - .6, "%.2f m" % (m.ms - s)); await secs(.4); s = m.mu; key(KEY_D); await secs(.8); key(KEY_D, false); ok("D steps right", m.mu > s + .3); s = m.mu; key(KEY_A); await secs(.8); key(KEY_A, false); ok("A steps left", m.mu < s - .3)
	key(KEY_UP); key(KEY_SHIFT); s = m.ms; await secs(1.5); ok("Shift and arrow run", m.ms - s > 3.5, "%.2f m" % (m.ms - s)); key(KEY_SHIFT, false); key(KEY_UP, false); var e = InputEventMouseMotion.new(); e.relative = Vector2(300, -40); s = m.yaw; Input.parse_input_event(e); await wait(3); ok("mouse turns the view", m.yaw - s > .5, "%.2f" % (m.yaw - s)); m.yaw = 0
	await secs(4); ok("dog waits when I stop", m.dog.v < .3 if "v" in m.dog else true, m.dog.state if "state" in m.dog else ""); m.paint_frame(); img().save_jpg(dir + "/wait.jpg", .92); await tap(KEY_F); s = absf(m.dog.s - m.ms); await secs(1.8); ok("F calls the dog", absf(m.dog.s - m.ms) <= s + .1, "%.2f -> %.2f m" % [s, absf(m.dog.s - m.ms)])
	await tap(KEY_ESCAPE); ok("Esc opens the menu and frees the mouse", m.mode == "pause" and m.ui.panel.visible and not m.want_mouse); s = m.ms; key(KEY_W); await secs(.5); key(KEY_W, false); ok("no walk in the menu", m.ms == s); await tap(KEY_ESCAPE); ok("Esc closes the menu", m.mode == "play"); await tap(KEY_M); ok("M opens the menu", m.mode == "pause"); await tap(KEY_M)
	await tap(KEY_H); ok("H hides the titles", not m.hud); await tap(KEY_H); await tap(KEY_N); ok("N stops the music", m.music.mute); await tap(KEY_N); await tap(KEY_Q); ok("Q lowers the quality", m.res < .9); await tap(KEY_Q); ok("Q again: high quality", m.res == 1)
	for i in 6: await tap(KEY_1 + i); await secs(1.7); m.ui.tick(); ok("key %d goes to %s" % [i + 1, m.styles[i].name], m.world_at(m.ms) == i and m.music.g[i] > .9 and m.music.P[i].playing, "sound %.0f dB" % m.music.level())
	await tap(KEY_1); await tap(KEY_C); ok("C starts the automatic walk", m.auto); key(KEY_SHIFT); var seen = []; var t0 = Time.get_ticks_msec(); var gap = 0.0
	while m.ms < m.LW - .05 and Time.get_ticks_msec() - t0 < 120000:
		await wait(); gap = maxf(gap, absf(m.dog.s - m.ms)); var k = m.world_at(m.ms)
		if not k in seen: seen.append(k)
	key(KEY_SHIFT, false); ok("complete walk to the house through 5 gates", seen == [0, 1, 2, 3, 4, 5] and m.ms >= m.LW - .05, "%.1f s, end at %.1f m of %.1f, largest distance to the dog %.1f m" % [(Time.get_ticks_msec() - t0) / 1000.0, m.ms, m.LW, gap]); await secs(3); ok("end text", m.ui.cap.text == m.ui.END_CAP, m.ui.cap.text); await screen(dir + "/end.jpg"); print("PLAY failed: ", bad)
	if bad: m.X.errors += bad
# The film: a pure function of time. The walk is calculated from the start each time, only the missing frames are drawn.
func film():
	var dir = m.args.film; DirAccess.make_dir_recursive_absolute(dir); m.place(1.2); m.mt = 0; m.entered = [-1, 0.0]; var i = 0; var end = -1; var marks = []; var kk = -1; var total = 1e9; var halt = 0.0
	while i < total:
		var t = i / 30.0
		for j in 2:
			var stop = false
			for g in STOPS: if m.ms > g[0] and m.ms < g[0] + .3 and halt < g[1]: stop = true
			if stop: halt += 1 / 60.0
			else: if halt > 0 and not STOPS.any(func(g): return m.ms > g[0] and m.ms < g[0] + .3): halt = 0
			m.step(1 / 60.0, 0.0 if stop or t < 1.2 else 1.0, clampf(.45 * sin(m.ms * .12) - m.mu, -1, 1) * (0.0 if stop else 1.0))
			var ty = 0.0 # look at the house, the bay and the dog
			for l in LOOKS: var w = smoothstep(l[0], l[0] + 2.5, m.ms) * (1 - smoothstep(l[1] - 2.5, l[1], m.ms)); ty += l[2] * w
			m.yaw += (ty - m.yaw) * .035
		var k = m.world_at(m.ms)
		if k != kk: kk = k; marks.append([t, k])
		m.ui.tick()
		if total > 1e8 and m.ms > m.LW - .1: total = i + 30 * 6
		var f = "%s/%05d.jpg" % [dir, i]
		if i % int(m.args.get("every", 1)) == 0 and not FileAccess.file_exists(f): m.paint_frame(); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(f + ".tmp", .95); DirAccess.rename_absolute(f + ".tmp", f)
		i += 1
	var o = FileAccess.open(dir + "/marks.json", FileAccess.WRITE); o.store_string(JSON.stringify({ marks = marks, frames = total })); o.close(); print("FILM frames ", total, " marks ", marks)
const STOPS = [[13.0, 4.0], [94.0, 4.0], [172.0, 4.0]] # the man stops, the dog comes back or sits: place, seconds
const LOOKS = [[5.0, 13.0, -.28], [18.0, 27.0, .30], [47.0, 56.0, -.25], [60.0, 70.0, .28], [98.0, 108.0, -.3], [126.0, 137.0, .32], [143.0, 150.0, -.25], [165.0, 171.0, -.35], [180.0, 189.0, .28], [205.0, 214.0, -.28], [222.0, 232.0, .3]]
