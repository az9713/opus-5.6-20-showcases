// all surface pictures are painted once by shaders into two texture arrays: colour + cut-out, and normal + roughness + height
import * as T from 'three';
export const LAY = { bark: 0, antler: 1, cloth: 2, skin: 3, mud: 4, moss: 5, stone: 6, iron: 7, wrap: 8, wax: 9, red: 10, leaf: 11, steel: 12 }, NLAY = 13, TS = 1024, MS = 2048;
const N = `precision highp float; precision highp int; uniform float px; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
float h2(vec2 p){ uvec2 q=uvec2(ivec2(p)+4096)*uvec2(1597334673u,3812015801u); uint n=(q.x^q.y)*1597334673u; n^=n>>15; n*=2246822519u; n^=n>>13; return float(n>>8)/16777215.; }
vec2 h22(vec2 p){ return vec2(h2(p),h2(p+vec2(71.,133.))); }
float n(vec2 p,vec2 P){ vec2 i=floor(p),f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); vec2 a=mod(i,P),b=mod(i+1.,P); return mix(mix(h2(a),h2(vec2(b.x,a.y)),f.x),mix(h2(vec2(a.x,b.y)),h2(b),f.x),f.y); }
float n(vec2 p,float P){ return n(p,vec2(P)); }
float fb(vec2 uv,vec2 P,int o){ float s=0.,a=.5; for(int i=0;i<o;i++){ s+=a*n(uv*P+float(i)*17.,P); P*=2.; a*=.5; } return s; }
// cells: x = distance to the nearest point, y = distance to the border, z = cell number
vec3 w(vec2 uv,vec2 P,float j){ vec2 p=uv*P,i=floor(p),f=fract(p); float d=9.; vec2 mr,mg; float id=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y),c=mod(i+g,P),r=g+.5+(h22(c)-.5)*j-f; float e=dot(r,r); if(e<d){ d=e; mr=r; mg=g; id=h2(c+31.); } } float b=9.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){ vec2 g=mg+vec2(x,y),c=mod(i+g,P),r=g+.5+(h22(c)-.5)*j-f; if(dot(mr-r,mr-r)>1e-5) b=min(b,dot(.5*(mr+r),normalize(r-mr))); } return vec3(sqrt(d),b,id); }
float rg(float x){ return 1.-abs(2.*x-1.); }
#define V2 vec2
`;
// one paint function: colour c, height h (0..1), cut value a (cloth border), roughness r
const PAINT = `
void paint(vec2 u,out vec3 c,out float h,out float a,out float r){ a=0.; r=.8; h=.5; c=vec3(.5);

#if L==0
  { vec2 q=u+vec2(.035,.0)*(n(u*V2(5.,3.),V2(5.,3.))-.5)*2.; float f=fb(q,V2(9.,2.),5); float r1=rg(fb(q,V2(10.,1.),3)),r2=rg(fb(q+.3,V2(22.,2.),3)); float rd=smoothstep(.05,.75,1.-.75*r1*r1*r1-.45*r2*r2*r2); float fi=fb(u,V2(70.,9.),4); h=rd*.62+f*.25+fi*.22; h=h*(.75+.5*fb(u,V2(4.),3)); c=mix(vec3(.035,.026,.022),mix(vec3(.17,.125,.095),vec3(.27,.215,.17),fi),smoothstep(.12,.75,h)); c=mix(c,vec3(.11,.13,.06),smoothstep(.55,.78,fb(u+.3,V2(5.),4))*.5*rd); r=.86; }

#elif L==1
  { float f=fb(u+V2(.015*n(u*V2(6.,3.),V2(6.,3.)),0.),V2(26.,2.),5); float k=smoothstep(.52,.72,rg(fb(u,V2(12.,1.),4))); float s=fb(u,V2(5.,5.),4); h=.45+.5*f-.45*k; c=mix(vec3(.27,.215,.165),vec3(.56,.485,.395),f*.7+s*.5); c*=1.-.62*k; c=mix(c,vec3(.17,.11,.08),smoothstep(.5,.8,s)*.55); r=.66; }

#elif L==2||L==10
  { float P=L==2?150.:180.; vec2 q=u*P; float bump_=fb(u,V2(7.),5); vec2 fr=fract(q)-.5,id=floor(q); float ov=mod(id.x+id.y,2.); float yx=(1.-pow(abs(fr.y*2.),2.))*(.72+.5*n(u*V2(16.,P),V2(16.,P))),yy=(1.-pow(abs(fr.x*2.),2.))*(.72+.5*n(u*V2(P,16.),V2(P,16.))); float t=ov>.5?max(yx,yy*.62):max(yy,yx*.62); h=.30*t+.55*bump_+.2*fb(u,V2(30.),3); float st=fb(u+.4,V2(4.),5),thin=smoothstep(.60,.70,fb(u+.17,V2(9.),4));

#if L==2
    { c=mix(vec3(.050,.038,.032),vec3(.205,.150,.112),.25+.8*st*st*1.6)*(.42+.75*t); c=mix(c,vec3(.33,.26,.19)*t,smoothstep(.62,.78,fb(u+.7,V2(6.,3.),5))*.5); }
#else
    { c=mix(vec3(.12,.014,.016),vec3(.36,.040,.036),st*1.5)*(.55+.6*t); c=mix(c,vec3(.05,.02,.02),smoothstep(.58,.8,fb(u+.2,V2(3.),5))*.75); }

#endif
    float thread=n(u*V2(P*.8,14.),V2(floor(P*.8),14.)); a=clamp(.18+.62*thread*fb(u,V2(12.,6.),3)*1.7+.25*thin,0.,1.)*.96; a=max(a,smoothstep(.835,.86,n(u*V2(23.),23.)*.75+.3*bump_+.12*(1.-t))); r=.93; }

#elif L==3
  { vec2 q=u+.03*V2(n(u*6.,6.)-.5,n(u*6.+9.,6.)-.5); vec3 k=w(q,V2(9.,5.),.95),k2=w(q+.3,V2(30.,14.),.95); float f=fb(u,V2(8.,36.),4),cr=smoothstep(.0,.10,k.y),c2=smoothstep(0.,.13,k2.y); h=.42*cr+.22*c2+.42*f; c=mix(vec3(.20,.145,.11),vec3(.56,.465,.36),.18+.9*f); c*=mix(.25,1.,cr)*mix(.55,1.,c2); c=mix(c,vec3(.25,.13,.09),smoothstep(.55,.75,fb(u+.5,V2(4.),4))*.55); r=.72; }

#elif L==4
  { float f=fb(u,V2(6.),6); vec3 k=w(u+.02*n(u*20.,20.),V2(34.),.95),l=w(u+.37,V2(15.),.95); float cl=smoothstep(.0,.35,k.y)*(.4+k.z); float tw=smoothstep(.90,.97,rg(fb(u,V2(9.,26.),3)))+smoothstep(.92,.98,rg(fb(u+.4,V2(27.,8.),3))); float le=step(.55,l.z)*smoothstep(.42,.36,l.x); h=.5*f+.22*cl+.16*tw+.16*le; c=mix(vec3(.040,.028,.021),vec3(.150,.105,.072),f*1.15)*(.65+.5*cl); c=mix(c,vec3(.22,.15,.095),clamp(tw,0.,1.)*.75); c=mix(c,mix(vec3(.19,.045,.022),vec3(.20,.11,.05),fract(l.z*7.)),le*.75); r=.82-.25*smoothstep(.55,.35,f); }

#elif L==5
  { float f=fb(u,V2(7.),5),g=fb(u,V2(60.),4),s=rg(fb(u,V2(80.,30.),3)); h=.45*f+.45*g+.2*s; c=mix(vec3(.030,.023,.016),vec3(.150,.108,.066),g*.75+f*.45); c=mix(c,vec3(.22,.095,.050),smoothstep(.48,.72,fb(u+.6,V2(5.),4))*.65)*(.55+.8*s*.7); r=.95; }

#elif L==6
  { float f=fb(u,V2(5.),6),g=fb(u,V2(46.),4); vec3 k=w(u+.04*V2(n(u*7.,7.),n(u*7.+3.,7.)),V2(4.),.9); float cr=smoothstep(.0,.028+.03*g,k.y); h=.5*f+.25*g+.32*cr; c=mix(vec3(.105,.10,.10),vec3(.30,.285,.265),f*.95+g*.25)*mix(.32,1.,cr); c=mix(c,vec3(.135,.15,.065),smoothstep(.52,.70,fb(u+.8,V2(7.),5))*.75); r=.84; }

#elif L==7
  { float f=fb(u,V2(6.),6),g=fb(u,V2(50.),3),s=fb(u,V2(4.,90.),3); float ru=smoothstep(.42,.62,f); h=.35+.35*f+.22*g*ru-.12*smoothstep(.6,.75,s); c=mix(vec3(.105,.10,.10)*(.7+.6*s),mix(vec3(.13,.055,.028),vec3(.27,.12,.055),g),ru); r=mix(.40,.85,ru); }

#elif L==8
  { vec2 q=u*V2(1.,12.); q.y+=u.x*1.; float s=fract(q.y),e=smoothstep(0.,.13,s)*smoothstep(1.,.80,s),id=mod(floor(q.y),12.); float f=fb(u,V2(5.,60.),4),g=n(u*V2(140.,140.),140.); h=e*(.62+.22*h2(V2(id,3.)))+.18*f+.10*g; c=mix(vec3(.075,.045,.030),vec3(.255,.165,.105),f*.8+.45*h2(V2(id,9.)))*mix(.22,1.,e)*(.8+.3*g); r=.80; }

#elif L==9
  { float f=fb(u,V2(5.,2.),4); h=f; c=mix(vec3(.62,.50,.33),vec3(.80,.70,.52),f); r=.45; }

#elif L==11
  { // a branch end with maple leaves
    c=vec3(0.); a=1.; h=.2; float best=-1.; for(int i=0;i<26;i++){ vec2 q=h22(V2(float(i),5.)); vec2 ce=V2(.5)+(q-.5)*.80; float an=h2(V2(float(i),8.))*6.283,sz=mix(.105,.185,h2(V2(float(i),11.))); vec2 d=u-ce; d=mat2(cos(an),-sin(an),sin(an),cos(an))*d/sz; d.y*=1.+.5*h2(V2(float(i),14.)); float t=atan(d.x,d.y),l=length(d); float lo=.50+.42*pow(abs(cos(t*2.5)),1.4)*(1.-.28*abs(t)/3.14)+.07*cos(t*22.); if(abs(t)>2.6) lo*=.45; if(l<lo&&float(i)>best){ best=float(i); a=0.; float ve=smoothstep(.05,.0,abs(fract(t*2.5/3.1416+.5)-.5)*l); float z=h2(V2(float(i),21.)); c=mix(vec3(.17,.010,.014),vec3(.45,.030,.030),z)*(.65+.5*l)*(1.-.25*ve); h=.4+.5*z-.2*ve; } } r=.62; }

#else
  { float f=fb(u,V2(6.),5),s=fb(u,V2(90.,5.),3),s2=fb(u+.3,V2(7.,80.),3); h=.5+.25*f-.22*smoothstep(.62,.72,s)-.22*smoothstep(.62,.72,s2); c=mix(vec3(.20,.20,.215),vec3(.47,.47,.49),f*.7+s*.35); c=mix(c,vec3(.10,.085,.075),smoothstep(.55,.75,fb(u+.6,V2(5.),5))*.7); r=.34+.30*f; }

#endif
  a=clamp(a,0.,1.); }`;
// the mask. u = 0..1 over the front of the face; x,y in half widths. Same feature positions as maskH() in actors.js
const MASK = `
float seg(vec2 p,vec2 a,vec2 b){ vec2 d=b-a; return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.)); }
void paint(vec2 u,out vec3 c,out float h,out float a,out float r){ a=0.; vec2 p=(u-.5)*V2(2.2,2.9); vec2 wv=.05*V2(n(u*9.,9.)-.5,n(u*9.+4.,9.)-.5);
  float f=fb(u,V2(6.),6),g=fb(u,V2(70.),4); vec3 k=w(u+wv*1.4,V2(19.,24.),1.),k2=w(u+wv*.8+.2,V2(44.,56.),1.); float zone=smoothstep(.30,.62,fb(u+.33,V2(4.),4)); float c1=mix(1.,smoothstep(.002,.038+.03*g,k.y),smoothstep(.34,.56,fb(u+.77,V2(5.),4)));float c2=mix(1.,smoothstep(.004,.075,k2.y),.35+.65*zone);
  // the long break from the forehead through the left eye
  float jx=.055*(n(V2(p.y*9.,3.),64.)-.5)*2.+.022*(n(V2(p.y*31.,7.),256.)-.5)*2.; vec2 q=V2(p.x+jx,p.y); float d=min(min(seg(q,V2(.02,1.32),V2(.20,.72)),seg(q,V2(.20,.72),V2(.16,.20))),min(seg(q,V2(.16,.20),V2(.44,-.34)),seg(q,V2(.44,-.34),V2(.40,-.78)))); d=min(d,min(seg(q,V2(.17,.60),V2(-.16,.86))+.006,seg(q,V2(.30,-.05),V2(.62,-.40))+.008)); float wd=.017*(.55+.9*n(V2(p.y*14.,1.),64.)); float big=smoothstep(wd*.55,wd*1.5,d);
  float e1=length((p-V2(.42,.16))/V2(.235,.205)),e2=length((p-V2(-.42,.16))/V2(.235,.205)); float wob=.07*(n(u*42.,42.)-.5)*2.; float eye=smoothstep(.93,1.03,min(e1,e2)+wob);
  h=.42+.16*f+.05*g; h-=.20*(1.-c1)+.10*(1.-c2)*zone; h-=.42*(1.-big); 
  c=mix(vec3(.46,.445,.42),vec3(.74,.725,.69),clamp(f*1.05+.12*g,0.,1.)); c*=mix(.34,1.,c1)*mix(.62,1.,c2); c=mix(c,vec3(.27,.235,.195),smoothstep(.48,.74,fb(u+.61,V2(5.),5))*.55); c*=mix(.03,1.,big);
  // dirt in the hollows
  float so=exp(-pow(min(e1,e2)-1.,2.)*9.)*.55+.55*smoothstep(.75,1.25,length(p*V2(1.02,.78))); c*=1.-so*.62; c*=1.-.55*exp(-pow((p.y+.685+.60*p.x*p.x)/.034,2.))*smoothstep(.36,.27,abs(p.x));
  // dark tears: streaks that run down from each eye
  float te=0.; for(int s=0;s<2;s++) for(int i=0;i<5;i++){ float sx=s==0?.42:-.42,fi=float(i),x0=sx+(h2(V2(fi,float(s)+40.))-.5)*.34; float len=mix(.30,1.05,h2(V2(fi,float(s)+50.))); float y0=.0; float t=(y0-p.y)/len; float x=x0+.03*(n(V2(p.y*7.+fi*9.,2.),64.)-.5)*2.+.04*(p.x>0.?-1.:1.)*max(t,0.); float wi=mix(.030,.008,clamp(t,0.,1.))*(.7+.7*n(V2(p.y*22.,fi),128.)); te=max(te,smoothstep(wi,wi*.35,abs(p.x-x))*smoothstep(-.12,.02,t)*smoothstep(1.,.75,t)); } c=mix(c,vec3(.022,.014,.012),te*.93);
  c*=eye; r=mix(.62,.78,f); r=mix(r,.30,te); r=mix(1.,r,eye); h=mix(.0,h,eye); }`;
const MAIN = `uniform float K; void main(){ vec2 u=gl_FragCoord.xy*px; vec3 c,c2; float h,a,r,hx,hy,a2,r2; paint(u,c,h,a,r); paint(u+vec2(px,0.),c2,hx,a2,r2); paint(u+vec2(0.,px),c2,hy,a2,r2); vec3 nn=normalize(vec3((h-hx)/px*K,(h-hy)/px*K,1.)); o0=vec4(sqrt(clamp(c,0.,1.)),a); o1=vec4(nn.xy*.5+.5,r,h); }`;
// normal strength = height range divided by the size of one tile
const KS = [.10, .045, .030, .055, .05, .06, .055, .030, .055, .02, .020, .05, .012];
export function bake(R) { const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const sc = new T.Scene(), cam = new T.Camera(), me = new T.Mesh(tri); me.frustumCulled = false; sc.add(me); const mat = (p, S, l) => new T.ShaderMaterial({ glslVersion: T.GLSL3, defines: { L: l }, uniforms: { px: { value: 1 / S }, K: { value: 1 } }, depthTest: false, depthWrite: false, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: N + p + MAIN });
  const arr = (S, n) => { const mk = () => { const t = new T.DataArrayTexture(new Uint8Array(S * S * n * 4), S, S, n); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; }; return [mk(), mk()]; };
  const gl = R.getContext(), tmp = S => new T.WebGLRenderTarget(S, S, { count: 2, type: T.UnsignedByteType, depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); const run = (S, n, p) => { const out = arr(S, n), rt = tmp(S); out.forEach(t => { R.initTexture(t); t.image.data = null; }); for (let l = 0; l < n; l++) { const m = mat(p, S, l); me.material = m; m.uniforms.K.value = n === 1 ? .022 : KS[l]; R.setRenderTarget(rt); R.render(sc, cam); const fb = R.properties.get(rt).__webglFramebuffer; for (let q = 0; q < 2; q++) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, Array.isArray(fb) ? fb[0] : fb); gl.readBuffer(gl.COLOR_ATTACHMENT0 + q); const id = R.properties.get(out[q]).__webglTexture; R.state.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, id); gl.copyTexSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, l, 0, 0, S, S); } gl.readBuffer(gl.COLOR_ATTACHMENT0); m.dispose(); } for (const t of out) { gl.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(t).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); } R.resetState(); rt.dispose(); return out; };
  const a = run(TS, NLAY, PAINT), b = run(MS, 1, MASK); return { arr: a, mask: b, list: [...a, ...b] }; }
