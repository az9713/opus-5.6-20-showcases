# One world = one style. Order: G-buffer (colour + semantic ID, normal + depth) -> brush dabs (only some styles) -> painter pass -> picture. It uses the RenderingDevice (Vulkan) of Godot directly.
const Y = preload("res://layout.gd")
const X = preload("res://render.gd")
static var rd: RenderingDevice; static var head := ""; static var samp := ""; static var hexre: RegEx; static var sN: RID; static var sL: RID; static var sS: RID; static var sM: RID; static var pathT: RID; static var white: RID; static var VF := {}; static var errors := 0
const FSV = "void main(){ gl_Position=vec4(vec2((gl_VertexIndex<<1)&2,gl_VertexIndex&2)*2.-1.,.5,1.); }"
static func hexs(s: String) -> String:
	var o = ""; var p = 0
	for m in hexre.search_all(s): o += s.substr(p, m.get_start() - p); var c = Color.html(m.get_string(1)); o += "vec3(%.4f,%.4f,%.4f)" % [c.r, c.g, c.b]; p = m.get_end()
	return o + s.substr(p)
static func setup():
	rd = RenderingServer.get_rendering_device(); hexre = RegEx.create_from_string("#([0-9a-fA-F]{6})\\b"); var t = FileAccess.get_file_as_string("res://head.txt").split("//#samplers"); var c = ""
	for i in Y.NAMES.size(): c += "const int %s=%d; " % [Y.NAMES[i], i]
	head = "#version 450\n" + c + "\nconst float WL=%.3f,HW=%.3f,SEAY=%.3f,GW=%.3f,GH=%.3f,PLEN=%.3f;\n" % [Y.L, Y.HW, Y.SEAY, Y.GW, Y.GH, Y.L + Y.BL] + t[0]; samp = t[1]
	var mk = func(f, mip, cmp, rep): var s = RDSamplerState.new(); s.mag_filter = f; s.min_filter = f; s.mip_filter = mip; s.repeat_u = rep; s.repeat_v = rep; s.max_lod = 12.0 if mip else 0.0; s.use_anisotropy = mip == 1; s.anisotropy_max = 8; s.enable_compare = cmp; s.compare_op = RenderingDevice.COMPARE_OP_LESS_OR_EQUAL; return rd.sampler_create(s)
	var E = RenderingDevice.SAMPLER_REPEAT_MODE_CLAMP_TO_EDGE; sN = mk.call(0, 0, false, E); sL = mk.call(1, 0, false, E); sS = mk.call(1, 0, true, E); sM = mk.call(1, 1, false, E)
	pathT = tex(480, 672, RenderingDevice.DATA_FORMAT_R32G32_SFLOAT, RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT, [FileAccess.get_file_as_bytes("res://baked/path.bin")]); white = tex(1, 1, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT, [PackedByteArray([255, 255, 255, 255])])
	var f3 = RenderingDevice.DATA_FORMAT_R32G32B32_SFLOAT; var f2 = RenderingDevice.DATA_FORMAT_R32G32_SFLOAT; var f4 = RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT; var b4 = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM; var f1 = RenderingDevice.DATA_FORMAT_R32_SFLOAT
	VF.mesh = vfmt([f3, 0, f3, 12, f2, 24, f2, 32], 40); VF.skin = vfmt([f3, 0, f3, 12, f2, 24, f2, 32, f4, 40, f4, 56], 72); VF.dab = vfmt([f3, 0, b4, 12, f1, 16], 20); VF.dskin = vfmt([f3, 0, b4, 12, f1, 16, b4, 20, b4, 24], 28)
static func vfmt(a: Array, stride: int) -> Array:
	var r = []
	for i in range(0, a.size(), 2): var t = RDVertexAttribute.new(); t.location = i / 2; t.format = a[i]; t.offset = a[i + 1]; t.stride = stride; r.append(t)
	return [rd.vertex_format_create(r), stride, r.size()]
static func tex(w: int, h: int, f: int, us: int, data := [], mips := 1) -> RID:
	var t = RDTextureFormat.new(); t.width = w; t.height = h; t.format = f; t.usage_bits = us; t.mipmaps = mips; return rd.texture_create(t, RDTextureView.new(), data)
static func shader(v: String, f: String, name := "") -> RID:
	var s = RDShaderSource.new(); s.source_vertex = v; s.source_fragment = f; var b = rd.shader_compile_spirv_from_source(s)
	for e in [[b.compile_error_vertex, v], [b.compile_error_fragment, f]]:
		if e[0] != "": errors += 1; print("SHADER ERROR ", name, "\n", e[0].substr(0, 900)); var m = RegEx.create_from_string("ERROR: [^:]*:(\\d+):").search(e[0]); if m: print("  LINE ", e[1].split("\n")[int(m.get_string(1)) - 1].substr(0, 1500))
	return rd.shader_create_from_spirv(b, name) if b.compile_error_vertex + b.compile_error_fragment == "" else RID()
static func pipe(sh: RID, fb: int, vf, prim := RenderingDevice.RENDER_PRIMITIVE_TRIANGLES, depth := RenderingDevice.COMPARE_OP_GREATER_OR_EQUAL, write := true, nc := 1, blend := false, st := 0) -> RID:
	if not sh.is_valid(): return RID()
	var bl = RDPipelineColorBlendState.new(); var at = []
	for i in nc:
		var a = RDPipelineColorBlendStateAttachment.new()
		if blend: a.enable_blend = true; a.src_color_blend_factor = RenderingDevice.BLEND_FACTOR_SRC_ALPHA; a.dst_color_blend_factor = RenderingDevice.BLEND_FACTOR_ONE_MINUS_SRC_ALPHA; a.src_alpha_blend_factor = RenderingDevice.BLEND_FACTOR_ONE; a.dst_alpha_blend_factor = RenderingDevice.BLEND_FACTOR_ONE_MINUS_SRC_ALPHA
		if st == 1: a.write_r = false; a.write_g = false; a.write_b = false; a.write_a = false
		at.append(a)
	bl.attachments = at; var ds = RDPipelineDepthStencilState.new(); ds.enable_depth_test = depth >= 0; ds.enable_depth_write = write and depth >= 0; ds.depth_compare_operator = maxi(depth, 0)
	if st: # 1 = write 1 to the stencil, 2 = only where the stencil is 0, 3 = only where it is 1
		ds.enable_stencil = true
		for q in ["front", "back"]: ds.set(q + "_op_compare", RenderingDevice.COMPARE_OP_ALWAYS if st == 1 else RenderingDevice.COMPARE_OP_EQUAL); ds.set(q + "_op_reference", 0 if st == 2 else 1); ds.set(q + "_op_pass", RenderingDevice.STENCIL_OP_REPLACE if st == 1 else RenderingDevice.STENCIL_OP_KEEP); ds.set(q + "_op_write_mask", 255 if st == 1 else 0); ds.set(q + "_op_compare_mask", 255)
	return rd.render_pipeline_create(sh, fb, vf[0] if vf else -1, prim, RDPipelineRasterizationState.new(), RDPipelineMultisampleState.new(), ds, bl)
static func uni(sh: RID, st: int, list: Array) -> RID: # list: [binding, buffer] or [binding, sampler, texture]
	var u = []
	for a in list:
		var x = RDUniform.new(); x.binding = a[0]
		if a.size() == 2: x.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER; x.add_id(a[1])
		else: x.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE; x.add_id(a[1]); x.add_id(a[2])
		u.append(x)
	return rd.uniform_set_create(u, sh, st)
class Mesh0:
	var va: RID; var ia: RID; var count := 0; var vb: RID; var ib: RID
	func _init(v: PackedByteArray, i: PackedByteArray, vf: Array):
		vb = X.rd.vertex_buffer_create(v.size(), v); var n = v.size() / vf[1]; var b = []
		for k in vf[2]: b.append(vb)
		va = X.rd.vertex_array_create(n, vf[0], b); count = n
		if i.size(): count = i.size() / 4; ib = X.rd.index_buffer_create(count, RenderingDevice.INDEX_BUFFER_FORMAT_UINT32, i); ia = X.rd.index_array_create(ib, 0, count)
	func draw(l: int): X.rd.draw_list_bind_vertex_array(l, va); if ia.is_valid(): X.rd.draw_list_bind_index_array(l, ia)
	func go(l: int): draw(l); X.rd.draw_list_draw(l, ia.is_valid(), 1)
class Targets:
	var w: int; var h: int; var c: RID; var n: RID; var z: RID; var d: RID; var zd: RID; var o: RID; var fg: RID; var fd: RID; var fo: RID; var sets := {}
	func _init(W: int, H: int):
		w = W; h = H; var U = RenderingDevice.TEXTURE_USAGE_COLOR_ATTACHMENT_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT; var B = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM; var Z = RenderingDevice.DATA_FORMAT_D32_SFLOAT; var UZ = RenderingDevice.TEXTURE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT
		c = X.tex(w, h, B, U); n = X.tex(w, h, RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, U); z = X.tex(w, h, Z, UZ); o = X.tex(w, h, B, U); fg = X.rd.framebuffer_create([c, n, z]); fo = X.rd.framebuffer_create([o])
	func dabs(): if not d.is_valid(): d = X.tex(w, h, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, RenderingDevice.TEXTURE_USAGE_COLOR_ATTACHMENT_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT); zd = X.tex(w, h, RenderingDevice.DATA_FORMAT_D32_SFLOAT, RenderingDevice.TEXTURE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT); fd = X.rd.framebuffer_create([d, zd])
	func free_all():
		for t in [c, n, z, d, zd, o]: if t.is_valid(): X.rd.free_rid(t)
# sections of a style text file: //#name
static func sections(path: String) -> Dictionary:
	var r = {}
	for p in FileAccess.get_file_as_string(path).split("//#").slice(1): var k = p.find("\n"); r[p.substr(0, k).strip_edges()] = hexs(p.substr(k + 1))
	return r
const SKINV = "layout(location=4) in vec4 aI; layout(location=5) in vec4 aW; mat4 skin(){ return uB[int(aI.x+.5)]*aW.x+uB[int(aI.y+.5)]*aW.y+uB[int(aI.z+.5)]*aW.z+uB[int(aI.w+.5)]*aW.w; }\n"
static func vs(sk: bool, m: String) -> String: return head + "layout(location=0) in vec3 position; layout(location=1) in vec3 normal; layout(location=2) in vec2 uv; layout(location=3) in vec2 aM; layout(location=0) out vec3 vP; layout(location=1) out vec3 vN; layout(location=2) out vec3 vL; layout(location=3) out vec2 vU; layout(location=4) flat out vec2 vM;\n" + (SKINV if sk else "") + "void main(){ vec3 P=position,N=normal; vL=P; " + ("mat4 B=skin(); P=(B*vec4(P,1.)).xyz; N=mat3(B)*N;" if sk else "P=sway(P,int(aM.x+.5));") + " vP=P; vN=N; vU=uv; vM=aM; gl_Position=" + m + "*vec4(P,1.); }"
var S; var ub: RID; var ubd := PackedFloat32Array(); var mesh: Mesh0; var gate: Mesh0; var dog: Mesh0; var p := {}; var u0 := {}; var shS: RID; var shD: RID; var fS: RID; var fD: RID; var uSM: PackedFloat32Array; var dabm := []; var key: Vector3; var sun: Vector3; var shp := {}
func _init(style, dogm: Dictionary, dim: Targets):
	S = style; var D: Dictionary = FileAccess.open_compressed("res://baked/%s.bin" % S.file, FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var(); var t = sections("res://styles/%s.txt" % S.file); var cm = t.get("common", ""); var hs = head + samp; key = S.key.normalized(); sun = S.sun.normalized(); dog = dogm.mesh
	mesh = Mesh0.new(D.v, D.i, VF.mesh); gate = Mesh0.new(D.gv, D.gi, VF.mesh); ubd.resize(16 * 3 + 4 * 9 + 256); ub = rd.uniform_buffer_create(ubd.size() * 4)
	var UZ = RenderingDevice.TEXTURE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT; shS = tex(2048, 2048, RenderingDevice.DATA_FORMAT_D32_SFLOAT, UZ); shD = tex(512, 512, RenderingDevice.DATA_FORMAT_D32_SFLOAT, UZ); fS = rd.framebuffer_create([shS]); fD = rd.framebuffer_create([shD]); var atl = S.atlas() if S.has_method("atlas") else white
	var OUT = "layout(location=0) out vec4 oC; layout(location=1) out vec4 oN;\n"; var fsurf = func(clip, cv := "uClip"): return hs + cm + OUT + "layout(location=0) in vec3 vP; layout(location=1) in vec3 vN; layout(location=2) in vec3 vL; layout(location=3) in vec2 vU; layout(location=4) flat in vec2 vM;\n" + t.surf + "\nvoid main(){ " + ("if(%s.z*(vP.z-%s.x)>0.) discard;" % [cv, cv] if clip else "") + " int id=int(vM.x+.5); vec3 N=normalize(vN); vec3 V=vP-uCam; if((id==SAIL||id==GRASS||id==PERSON)&&dot(N,V)>0.) N=-N; vec2 pd=pathAt(vP.xz); if(id==GROUND&&abs(pd.x)<HW+.22*(vn(vP.xz*vec2(1.3,.9))-.5)&&pd.y<PLEN) id=PATH; float r=vM.y; vec3 c=surf(id,vP,N,vU,r,dot(V,uF),pd,vL); oC=vec4(clamp(c,0.,1.),float(id)/255.); oN=vec4(octE(N),r,dot(V,uF)); }"
	var fg = rd.framebuffer_get_format(dim.fg); var fo = rd.framebuffer_get_format(dim.fo); var fz = rd.framebuffer_get_format(fS); var TR = RenderingDevice.RENDER_PRIMITIVE_TRIANGLES; var GE = RenderingDevice.COMPARE_OP_GREATER_OR_EQUAL; var base = [[0, ub], [1, sL, pathT], [2, sM, atl], [3, sS, shS], [4, sS, shD]]
	var add = func(n, sh, vf, prim, dc, wr, nc, bl, full): p[n] = pipe(sh, fg if nc == 2 else (fz if nc == 0 else (fo if dc < 0 else rd.framebuffer_get_format(dim.fd))), vf, prim, dc, wr, nc, bl); shp[n] = sh; u0[n] = uni(sh, 0, base if full else [[0, ub]]) if sh.is_valid() else RID()
	add.call("mesh", shader(vs(false, "uVP"), fsurf.call(false), S.file + " surf"), VF.mesh, TR, GE, true, 2, false, true); add.call("meshc", shader(vs(false, "uVP"), fsurf.call(true), S.file + " surf clip"), VF.mesh, TR, GE, true, 2, false, true); add.call("dog", shader(vs(true, "uVP"), fsurf.call(true, "uB[14][0]"), S.file + " dog"), VF.skin, TR, GE, true, 2, false, true)
	var shf = head + "layout(location=4) flat in vec2 vM; void main(){ int id=int(vM.x+.5); if(id==SEA||id==MOUNT||id==HILL) discard; }"; add.call("sh", shader(vs(false, "uSM"), shf, "shadow"), VF.mesh, TR, RenderingDevice.COMPARE_OP_LESS_OR_EQUAL, true, 0, false, false); add.call("shd", shader(vs(true, "uDM"), shf, "shadow dog"), VF.skin, TR, RenderingDevice.COMPARE_OP_LESS_OR_EQUAL, true, 0, false, false)
	add.call("mask", shader(head + "layout(push_constant) uniform PC{ vec4 q; }; layout(location=0) in vec3 position; layout(location=0) out vec3 vP; void main(){ vec3 P=position; P.z=P.z*q.y+q.x; vP=P; gl_Position=uVP*vec4(P,1.); }", head + OUT + "layout(push_constant) uniform PC{ vec4 q; }; layout(location=0) in vec3 vP; const vec3 PL[24]=vec3[24](vec3(0.604,0.478,0.251),vec3(0.604,0.478,0.251),vec3(0.604,0.478,0.251),vec3(0.604,0.478,0.251),vec3(0.725,0.800,0.796),vec3(0.435,0.525,0.659),vec3(0.498,0.690,0.604),vec3(0.933,0.886,0.800),vec3(0.110,0.086,0.063),vec3(0.137,0.133,0.118),vec3(0.165,0.125,0.063),vec3(0.478,0.353,0.204),vec3(0.941,0.812,0.376),vec3(0.478,0.373,0.690),vec3(0.184,0.604,0.471),vec3(0.965,0.918,0.816),vec3(0.847,0.847,0.839),vec3(0.416,0.416,0.416),vec3(0.549,0.549,0.549),vec3(0.722,0.722,0.714),vec3(0.561,0.706,0.706),vec3(0.541,0.604,0.612),vec3(0.490,0.541,0.353),vec3(0.847,0.812,0.722)); void main(){ int k=int(q.z+.5); vec3 c=vec3(k>>16,(k>>8)&255,k&255)/255.; if(k<9){ float x=vP.x,y=vP.y,h=1.25+.12*sin(x*2.); c=PL[k*4+(y<h?(abs(x+.5*(y/h)*(y/h))<.95*(1.-y/h)+.08?3:2):y<2.5-.9*abs(x-1.)?1:0)]; } oC=vec4(c,float(PORTAL)/255.); oN=vec4(0.,0.,0.,dot(vP-uCam,uF)); }", "mask"), VF.mesh, TR, GE, true, 2, false, false)
	add.call("sky", shader(head + FSV, hs + cm + t.sky + OUT + "void main(){ vec2 q=gl_FragCoord.xy/uRes*2.-1.; vec3 d=normalize(uF+uR*q.x+uUp*q.y); oC=vec4(clamp(sky(d),0.,1.),0.); oN=vec4(octE(-d),0.,9000.); }", S.file + " sky"), null, TR, RenderingDevice.COMPARE_OP_ALWAYS, false, 2, false, true)
	var pu = "layout(set=1,binding=0) uniform sampler2D gC; layout(set=1,binding=1) uniform sampler2D gN; layout(set=1,binding=2) uniform sampler2D dab; layout(location=0) out vec4 o; int idAt(ivec2 p){ return int(texelFetch(gC,clamp(p,ivec2(0),ivec2(uRes)-1),0).a*255.+.5); } vec4 nAt(ivec2 p){ return texelFetch(gN,clamp(p,ivec2(0),ivec2(uRes)-1),0); } vec3 cAt(ivec2 p){ return texelFetch(gC,clamp(p,ivec2(0),ivec2(uRes)-1),0).rgb; } vec3 ray(vec2 fc){ vec2 q=fc/uRes*2.-1.; return uF+uR*q.x+uUp*q.y; } vec3 posAt(ivec2 p){ return uCam+ray(vec2(p)+.5)*nAt(p).w; }\n"
	add.call("paint", shader(head + FSV, hs + pu + cm + t.sky + t.paint + "\nvoid main(){ ivec2 p=ivec2(gl_FragCoord.xy); int id=idAt(p); float a=1.; " + ("a=texelFetch(dab,p,0).a;" if S.dabs else "if(id==PORTAL) a=0.;") + " o=vec4(clamp(paint(p,id),0.,1.),a); }", S.file + " paint"), null, TR, -1, false, 1, false, true)
	if S.dabs:
		add.call("under", shader(head + FSV, hs + pu + cm + t.sky + t.get("under", "vec3 under(ivec2 p,int id){ return cAt(p); }") + "\nvoid main(){ ivec2 p=ivec2(gl_FragCoord.xy); int id=idAt(p); o=vec4(under(p,id),id==PORTAL?0.:1.); }", S.file + " under"), null, TR, RenderingDevice.COMPARE_OP_ALWAYS, false, 1, false, true)
		var d = S.dabs; var i = 0
		for kind in ["d0", "d1", "d2"]:
			var v = hs + "\n#define CL %s\n" % ("uB[14][0]" if i == 2 else "uClip") + "layout(set=1,binding=0) uniform sampler2D gC; layout(set=1,binding=1) uniform sampler2D gN; layout(location=0) in vec3 position; layout(location=1) in vec4 aQ1; layout(location=2) in float aD;\n" + (SKINV.replace("location=4", "location=3").replace("location=5", "location=4").replace("int(aI", "int(255.*aI") if i == 2 else "") + "layout(location=0) flat out vec3 vC; layout(location=1) flat out vec4 vS; layout(location=2) flat out float vR;\n" + cm + t.sky + t.dab + "
			void main(){ vec4 aQ=floor(aQ1*255.+.5); gl_Position=vec4(0.,0.,9.,1.); gl_PointSize=1.; int id=int(aQ.z); float r=aQ.w/255.,r2=fract(r*255.*.618+position.x*37.7),r3=fract(position.z*91.3+r*7.1); vec3 P=position,N,T=vec3(1,0,0); float W=1.; vC=vec3(0.); vS=vec4(1.); vR=r3;
				" + ["N=-P; P=uCam+P*5000.;", "N=octD(aQ.xy/127.5-1.); P=sway(P,id);", "mat4 B=skin(); P=(B*vec4(P,1.)).xyz; N=mat3(B)*octD(aQ.xy/127.5-1.);"][i] + " if(CL.z*(P.z-CL.x)>0.) return; vec4 c=uVP*vec4(P,1.); float d=dot(P-uCam,uF); if(d<.25) return; vec2 s=c.xy/c.w; if(max(abs(s.x),abs(s.y))>1.12) return;
				float pw=%.2f+%.2f*exp(-d/%.2f),w=pw*d/1158.;" % d.px + ("if(int(texelFetch(gC,ivec2(clamp(s*.5+.5,0.,.9999)*uRes),0).a*255.+.5)==PORTAL) return;" if i == 0 else "W=1.-w/aD; if(W<=0.) return; W=smoothstep(0.,.22,W); vec4 g=texelFetch(gN,ivec2(clamp(s*.5+.5,0.,.9999)*uRes),0); float ov=(d-g.w)/(w*%.2f+d*.012); if(ov>1.) return; W*=1.-ss(.6,1.,ov);" % d.tol) + "
				vec2 e=vec2(1.); vec3 col=dab(id,P,N,r,r2,r3,d,T,e); if(id<0) return; vec4 c2=uVP*vec4(P+T*w,1.); vec2 t=c2.xy/c2.w-s; t.x*=uRes.x/uRes.y; float tl=length(t); t=tl>1e-6?t/tl:vec2(1,0); float px=pw*uRes.y/1080.*W; vec2 h=e*px*.5; float R=max(h.x,h.y)+1.; if(px<.7) return; gl_PointSize=2.*R; vS=vec4(t,h/R); vC=col; float zj=d*(1.+(r2-.5)*.012)-w*(r2-.2)*.8; vec4 cz=uVP*vec4(uCam+(P-uCam)*(zj/d),1.); gl_Position=vec4(s," + (".000005" if i == 0 else "cz.z/cz.w") + ",1.); }"
			add.call(kind, shader(v, head + "layout(location=0) flat in vec3 vC; layout(location=1) flat in vec4 vS; layout(location=2) flat in float vR; layout(location=0) out vec4 o;\n" + t.stroke + "\nvoid main(){ vec2 q=gl_PointCoord*2.-1.; q=vec2(dot(q,vS.xy),dot(q,vec2(-vS.y,vS.x)))/vS.zw; vec4 c=stroke(q,vC,vR,1./vS.zw); if(c.a<.35) discard; o=c; }", S.file + " " + kind), VF.dskin if i == 2 else VF.dab, RenderingDevice.RENDER_PRIMITIVE_POINTS, RenderingDevice.COMPARE_OP_ALWAYS if i == 0 else GE, i > 0, 1, true, true); i += 1
		dabm = [Mesh0.new(D.d0, PackedByteArray(), VF.dab), Mesh0.new(D.d1, PackedByteArray(), VF.dab), Mesh0.new(D.d2, PackedByteArray(), VF.dskin)]
	uSM = lookm(Vector3(-3, 0, -29), 46, 80); putm(16, uSM); rd.buffer_update(ub, 0, ubd.size() * 4, ubd.to_byte_array()); var l = rd.draw_list_begin(fS, RenderingDevice.DRAW_CLEAR_DEPTH, [], 1.0); one(l, "sh"); mesh.go(l); gate.go(l); rd.draw_list_end()
func one(l: int, n: String, s1 := RID()): rd.draw_list_bind_render_pipeline(l, p[n]); rd.draw_list_bind_uniform_set(l, u0[n], 0); if s1.is_valid(): rd.draw_list_bind_uniform_set(l, s1, 1)
func putm(o: int, m: PackedFloat32Array): for i in 16: ubd[o + i] = m[i]
func putv(k: int, v: Vector3, w := 0.0): var o = 48 + k * 4; ubd[o] = v.x; ubd[o + 1] = v.y; ubd[o + 2] = v.z; ubd[o + 3] = w
func lookm(c: Vector3, hw: float, dp: float) -> PackedFloat32Array: # matrix of the light camera
	var k = key; var x = Vector3(0, 0, -1).cross(k).normalized(); var y = k.cross(x); var q = 1.0 / (2 * dp - 1); return PackedFloat32Array([x.x / hw, y.x / hw, -k.x * q, 0, x.y / hw, y.y / hw, -k.y * q, 0, x.z / hw, y.z / hw, -k.z * q, 0, -x.dot(c) / hw, -y.dot(c) / hw, (dp + k.dot(c) - 1) * q, 1])
# v = view {cam, F, R, U (scaled), VP, t}; o = {dog, bones, dog_on, gate, mask, clip, dog_clip, rect}
func render(tg: Targets, v: Dictionary, o: Dictionary):
	var clip: Vector3 = o.get("clip", Vector3.ZERO); var dcl: Vector3 = o.get("dog_clip", clip); putm(0, v.VP); putm(16, uSM); putm(32, lookm(o.dog + Vector3(0, .4, 0), 1.6, 8)); putv(0, v.cam); putv(1, v.F); putv(2, v.R); putv(3, v.U); putv(4, key); putv(5, o.dog); putv(6, sun); putv(7, Vector3(tg.w, tg.h, tg.h / 1080.0), v.t); putv(8, clip)
	for i in 14: var T: Transform3D = o.bones[i]; var b = T.basis; var k = 84 + i * 16; ubd[k] = b.x.x; ubd[k + 1] = b.x.y; ubd[k + 2] = b.x.z; ubd[k + 4] = b.y.x; ubd[k + 5] = b.y.y; ubd[k + 6] = b.y.z; ubd[k + 8] = b.z.x; ubd[k + 9] = b.z.y; ubd[k + 10] = b.z.z; ubd[k + 12] = T.origin.x; ubd[k + 13] = T.origin.y; ubd[k + 14] = T.origin.z; ubd[k + 15] = 1
	ubd[84 + 14 * 16] = dcl.x; ubd[84 + 14 * 16 + 2] = dcl.z; rd.buffer_update(ub, 0, ubd.size() * 4, ubd.to_byte_array()); var on = o.dog_on; var full = Rect2(0, 0, 1, 1); var r: Rect2 = o.get("rect", full); r = Rect2(r.position * Vector2(tg.w, tg.h), r.size * Vector2(tg.w, tg.h))
	if on: var q = rd.draw_list_begin(fD, RenderingDevice.DRAW_CLEAR_DEPTH, [], 1.0); one(q, "shd"); dog.go(q); rd.draw_list_end()
	var l = rd.draw_list_begin(tg.fg, RenderingDevice.DRAW_CLEAR_ALL, [Color(0, 0, 0, 0), Color(0, 0, 0, 0)], 0.0); rd.draw_list_enable_scissor(l, r); one(l, "sky"); rd.draw_list_draw(l, false, 1, 3); one(l, "meshc" if clip.z != 0 else "mesh"); mesh.go(l)
	if o.gate: gate.go(l)
	if on: one(l, "dog"); dog.go(l)
	if o.has("mask"): # the opening of the gate gets the ID PORTAL
		var m = o.mask; var near = absf(v.cam.z - m.z) < .8; one(l, "mask"); rd.draw_list_set_push_constant(l, PackedFloat32Array([m.z - .7 * m.s if near else m.z, 1.4 if near else .002, float(m.col), 0]).to_byte_array(), 16); m.open.go(l)
		if m.geo: rd.draw_list_set_push_constant(l, PackedFloat32Array([m.z, 1, float(m.fr), 0]).to_byte_array(), 16); m.geo.go(l)
	rd.draw_list_end()
	if S.dabs:
		tg.dabs(); l = rd.draw_list_begin(tg.fd, RenderingDevice.DRAW_CLEAR_ALL, [Color(0, 0, 0, 0)], 0.0); rd.draw_list_enable_scissor(l, r); one(l, "under", set1(tg, "under", false)); rd.draw_list_draw(l, false, 1, 3)
		for k in 3:
			if k < 2 or on: one(l, "d%d" % k, set1(tg, "d%d" % k, false)); dabm[k].go(l)
		rd.draw_list_end()
	l = rd.draw_list_begin(tg.fo, RenderingDevice.DRAW_DEFAULT_ALL); rd.draw_list_enable_scissor(l, r); one(l, "paint", set1(tg, "paint", true)); rd.draw_list_draw(l, false, 1, 3); rd.draw_list_end()
func set1(tg: Targets, n: String, dab: bool) -> RID:
	var k = S.file + n
	if not tg.sets.has(k): tg.sets[k] = uni(shp[n], 1, [[0, sN, tg.c], [1, sN, tg.n]] + ([[2, sN, tg.d if dab and S.dabs else tg.c]] if dab or n == "under" else []))
	return tg.sets[k]
