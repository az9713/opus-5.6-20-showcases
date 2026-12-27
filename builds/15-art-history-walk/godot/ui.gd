# Start screen, menu, loading line, the title and the caption of each style.
extends CanvasLayer
var main; var panel: PanelContainer; var go: Button; var load_l: Label; var msg_l: Label; var title: TextureRect; var cap: Label; var tm: ShaderMaterial; var msg_t := 0.0; var texs := {}; var cap_k = null; var box: Control
const KEYS = [["W, S", "walk forward, back (or arrow keys)"], ["A, D", "step to the left, to the right"], ["Shift", "run"], ["Mouse", "look around"], ["F", "call the dog"], ["C", "automatic walk on or off"], ["1 to 6", "go to a style"], ["H, N", "titles, music on or off"], ["Q", "high or low picture quality"], ["F11", "full screen on or off"], ["Esc or M", "open or close this menu, free the mouse"]]
const END_CAP = "The house. The dog had the key all the time."
static var fonts := {}
static func font(names: Array, w := 400, it := false) -> SystemFont:
	var key = [names, w, it]
	if fonts.has(key): return fonts[key]
	var f = SystemFont.new(); fonts[key] = f; f.font_names = PackedStringArray(names); f.font_weight = w; f.font_italic = it; f.multichannel_signed_distance_field = false; f.antialiasing = TextServer.FONT_ANTIALIASING_GRAY; return f
func lab(t: String, size: int, col: Color, f = null) -> Label: var l = Label.new(); l.text = t; l.add_theme_font_override("font", f if f else font(["Georgia", "Times New Roman"])); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); return l
func build():
	box = Control.new(); box.set_anchors_preset(Control.PRESET_FULL_RECT); box.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(box); title = TextureRect.new(); title.mouse_filter = Control.MOUSE_FILTER_IGNORE; title.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tm = ShaderMaterial.new(); var sh = Shader.new()
	sh.code = "shader_type canvas_item; uniform float k=1.; uniform float a=1.; uniform int mode=0; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); } void fragment(){ vec4 c=texture(TEXTURE,UV); float n=h(floor(UV*vec2(150.,45.))); float x=mode==0?UV.x*.75+n*.25:mode==1?UV.x+.03*n:mode==2?UV.x*.6+.4*n*UV.y:mode==3?abs(UV.y-.6)*1.3:mode==4?distance(UV*vec2(1.,.4),vec2(.4,.2))*1.2:floor(UV.x*4.55)/4.6; COLOR=c*vec4(1.,1.,1.,smoothstep(0.,.06,k*1.1-x)*a); }"
	tm.shader = sh; title.material = tm; box.add_child(title); cap = lab("", 30, Color.WHITE); box.add_child(cap); msg_l = lab("", 24, Color("fff3d6")); msg_l.add_theme_color_override("font_outline_color", Color("14110d")); msg_l.add_theme_constant_override("outline_size", 12); msg_l.position = Vector2(40, 28); box.add_child(msg_l)
	load_l = lab("The painters mix their colours", 28, Color("f1e8d6")); load_l.set_anchors_preset(Control.PRESET_CENTER); load_l.grow_horizontal = Control.GROW_DIRECTION_BOTH; load_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; add_child(load_l)
	panel = PanelContainer.new(); var st = StyleBoxFlat.new(); st.bg_color = Color(.08, .067, .05, .92); st.set_corner_radius_all(4); st.set_content_margin_all(34); panel.add_theme_stylebox_override("panel", st); panel.set_anchors_preset(Control.PRESET_CENTER_LEFT); panel.position = Vector2(90, 0); panel.grow_vertical = Control.GROW_DIRECTION_BOTH; panel.offset_left = 90; panel.offset_right = 90; add_child(panel); panel.visible = false
	var v = VBoxContainer.new(); v.add_theme_constant_override("separation", 14); panel.add_child(v); v.add_child(lab("A Walk Through Art History", 40, Color("fff3d6"))); v.add_child(lab("One path, one house, one dog, six styles.\nWalk through each gate.", 20, Color("cbbfa8"))); var g = GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 22); g.add_theme_constant_override("v_separation", 4); v.add_child(g)
	for q in KEYS: g.add_child(lab(q[0], 19, Color("e2b25a"))); g.add_child(lab(q[1], 19, Color("f1e8d6")))
	go = Button.new(); go.text = "Start the walk"; go.add_theme_font_override("font", font(["Georgia"])); go.add_theme_font_size_override("font_size", 24); go.custom_minimum_size = Vector2(0, 54); v.add_child(go); go.pressed.connect(func(): set_mode("play"))
	for q in [["normal", "e2b25a"], ["hover", "f3cd84"], ["pressed", "c89a44"], ["focus", "00000000"]]:
		var b = StyleBoxFlat.new(); b.bg_color = Color(q[1]); b.set_corner_radius_all(3); b.set_content_margin_all(8)
		if q[0] == "focus": b.draw_center = false; b.border_color = Color("fff3d6"); b.set_border_width_all(2)
		go.add_theme_stylebox_override(q[0], b)
	for q in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: go.add_theme_color_override(q, Color("14110d"))
	var qb = Button.new(); qb.text = "Quit"; qb.flat = true; qb.add_theme_font_size_override("font_size", 18); qb.focus_mode = Control.FOCUS_NONE; v.add_child(qb); qb.pressed.connect(func(): main.get_tree().quit())
func loading(n: String, k: float): load_l.text = "The painters mix their colours\n%s  %d %%" % [n, k * 100]
func hide_all(): load_l.visible = false; panel.visible = false
func set_mode(m: String): main.mode = m; load_l.visible = false; panel.visible = m != "play"; go.text = "Start the walk" if m == "start" else "Continue"; main.mouse(m == "play"); if m != "play": go.grab_focus()
func msg(t: String): msg_l.text = t; msg_t = 1.8
func tick():
	msg_t -= main.get_process_delta_time(); msg_l.modulate.a = clampf(msg_t * 3, 0, 1); var k = main.world_at(main.ms); var S = main.styles[k]
	if main.entered[0] != k: main.entered = [k, main.mt]
	var a = main.mt - main.entered[1]; var fin = main.ms > main.LW - 1.5; box.visible = true; title.visible = main.hud and not panel.visible; cap.visible = title.visible; var al = 1.0 if fin else clampf(14 - a, 0, 1)
	if not texs.has(k):
		var f = "res://baked/title_%s.png" % S.file; var im = Image.load_from_file(f) if FileAccess.file_exists(f) else null
		if im: im.generate_mipmaps()
		texs[k] = ImageTexture.create_from_image(im) if im else null
	var q = main.H / 1080.0 * minf(1, main.W / 1.2 / main.H); title.texture = texs[k]; title.position = Vector2(150, 690) * q if main.W > main.H else Vector2(40, main.H - 390 * q); title.size = Vector2(1100, 330) * q * .80; title.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; tm.set_shader_parameter("k", clampf(a / 1.3, 0, 1)); tm.set_shader_parameter("a", al); tm.set_shader_parameter("mode", k)
	var t = END_CAP if fin else S.caption; var key = [k, q]
	if cap_k != key: cap_k = key; var c = S.capfont; cap.add_theme_font_override("font", font(c[0], c[1], c[2])); cap.add_theme_font_size_override("font_size", int(c[3] * q)); cap.add_theme_color_override("font_color", Color(c[4])); cap.add_theme_color_override("font_outline_color", Color(c[5])); cap.add_theme_constant_override("outline_size", int(c[6] * q))
	cap.position = title.position + Vector2(48, 268) * q; cap.text = t.substr(0, int(clampf((a - 1.4) * 24, 0, 200))); cap.modulate.a = al
