// Low-resolution renderer: rigs -> small cells (3x samples, vote, 24 colours, outline) -> one 640x360 picture -> whole-number scale.
import * as T from 'three';
export const CW = 160, FX = 80, FY = 44, COLS = 12, ROWS = 6, CP = .94, SP = .342, GY = .72; // cell size, foot point in the cell, rig camera, ground tilt
const BAY = `float bay(ivec2 p){int x=p.x&3,y=p.y&3;int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);return (float(m[y*4+x])+.5)/16.;}
float h1(float n){return fract(sin(n*12.9898)*43758.5453);} float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}`;
const HEAD = 'precision highp float;precision highp int;\n';
const mat = (vs, fs, u, o = {}) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: HEAD + vs, fragmentShader: HEAD + BAY + fs, uniforms: u, depthTest: false, depthWrite: false, ...o });
const FSV = 'in vec3 position;void main(){gl_Position=vec4(position.xy,0,1);}';

// Sprite and effect batch. One quad per item; the picture of each kind is computed per pixel with hard steps.
const QV = `uniform vec2 R;in vec3 position;in vec4 a0,a1,a2,a3;out vec2 L;flat out vec4 A1,A2,A3;flat out vec2 S;
void main(){vec2 q=position.xy*.5+.5;L=q*a0.zw;A1=a1;A2=a2;A3=a3;S=a0.zw;vec2 p=a0.xy+L;gl_Position=vec4(p.x/R.x*2.-1.,1.-p.y/R.y*2.,0,1);}`;
const QF = `uniform sampler2D tA,tP;uniform float time;in vec2 L;flat in vec4 A1,A2,A3;flat in vec2 S;out vec4 o;
const vec3 INK=vec3(.105,.07,.13);
float ed(vec2 q,float sq,float r){vec2 e=vec2(q.x,q.y/sq);float l=max(length(e),1e-3);vec2 g=vec2(e.x,e.y/sq)/l;return (l-r)/max(length(g),.2);}
vec4 band(float d,float th,vec3 c){ // ring: dark, colour, light core, colour, dark
 float a=abs(d);if(a>th+1.)discard;if(a>th)return vec4(c*.33+vec3(.02,0,.05),1);if(a<th*.42)return vec4(mix(c,vec3(1,.98,.9),.8),1);return vec4(c,1);}
void main(){int k=int(A3.x+.5);vec2 l=floor(L);ivec2 sp=ivec2(gl_FragCoord.xy);float b=bay(sp),p=A3.z,sd=A3.w;vec2 c=l+.5-S*.5;vec3 col=A2.rgb;
 float cs=cos(A3.y),sn=sin(A3.y);vec2 r=vec2(c.x*cs+c.y*sn,-c.x*sn+c.y*cs);
 if(A2.a<.999&&b>A2.a)discard;
 if(k==0){vec4 t=texelFetch(tA,ivec2(int(A1.x)+int(l.x),int(A1.y)+${CW - 1}-int(l.y)),0);if(t.a<.5)discard;col=t.rgb;
   if(A1.z>0.)col=mix(col,A2.rgb,A1.z);if(A1.w>0.){float g=dot(t.rgb,vec3(.3,.6,.1));col=mix(A2.rgb*.35,A2.rgb*1.25,step(.3,g)*.45+step(.55,g)*.55);}o=vec4(col,1);return;}
 if(k==1){float w=floor(sin(time*1.3+sd*6.+l.y*.045)*p*(1.-l.y/S.y)+.5);vec4 t=texelFetch(tP,ivec2(A1.xy+vec2(clamp(l.x+w,0.,S.x-1.),l.y)),0);if(t.a<.5)discard;o=vec4(t.rgb*A2.rgb,1);return;}
 if(k==12){vec4 t=texelFetch(tP,ivec2(A1.xy+l),0);if(t.a<.5)discard;o=vec4(t.r>.5?col:INK,1);return;}
 if(k==10){ // shadow of a sprite cell on the ground: right and up
   float up=S.y-1.-l.y-A1.w,h=up/.30;vec2 q=vec2(l.x-A1.z-h*.62+${FX}.,float(${FY})+h*.94);if(q.x<0.||q.y<0.||q.x>=${CW}.||q.y>=${CW}.)discard;
   vec4 t=texelFetch(tA,ivec2(A1.xy)+ivec2(q),0);if(t.a<.5)discard;o=vec4(1);return;}
 if(k==15){float d=ed(c,.42,S.x*.5-2.);if(d>0.)discard;if(d>-3.&&b>.5)discard;o=vec4(1);return;}
 if(k==11){o=vec4(col,1);return;}
 if(k==2){o=band(ed(c,A1.y,A1.x),A1.z,col);if(p>0.&&vn(vec2(atan(c.y/A1.y,c.x)*5.+sd*9.,3.))<p)discard;return;}
 if(k==3||k==13){ // magic wheel. A1: radius, squash, line width, points
   vec4 Q1=A1;if(Q1.y<0.){c=c.yx;Q1.y=-Q1.y;}float R0=Q1.x;vec2 e=vec2(c.x,c.y/Q1.y);float d=ed(c,Q1.y,R0-2.);vec2 q=vec2(e.x*cs+e.y*sn,-e.x*sn+e.y*cs);float a=atan(q.y,q.x),rr=length(q)/R0,n=Q1.w;
   vec3 hi=mix(col,vec3(1,.98,1),.75),lo=col*.36+vec3(.03,0,.07);float w=Q1.z;
   float ad=abs(d);if(ad<w){o=vec4(d<-.2*w?hi:col,1);return;}if(ad<w+1.){o=vec4(lo,1);return;}if(d>0.)discard;
   float s=k==3?.30+.36*pow(abs(cos(a*n*.5)),1.7):max(.60*pow(abs(cos(a*n*.5)),7.)+.20,.42*pow(abs(sin(a*n*.5)),9.)+.17);if(k==3){float sk=abs(sin(a*2.))*length(q)*.5;if(rr>s){if(sk<w*.5+.2){o=vec4(hi,1);return;}if(sk<w*.5+1.2){o=vec4(lo,1);return;}if(rr<s+1.2/R0){o=vec4(lo,1);return;}if(p>0.){float d3=ed(c,Q1.y,R0*.70);if(abs(d3)<1.){o=vec4(hi,1);return;}if(b<p+.2){o=vec4(d3>0.?col*vec3(1.,.86,.7):col,1);return;}discard;}if(b<.10){o=vec4(col,1);return;}discard;}o=vec4(rr<s*.5?vec3(1,.99,.97):rr<s*.84?mix(col,vec3(1),.66):p>0.?mix(col,vec3(1,.98,.9),.9):mix(col,vec3(1),.25),1);return;}
   if(rr<s*.62){o=vec4(rr<.15?vec3(1):hi,1);return;}if(rr<s*.88){o=vec4(col,1);return;}
   if(abs(sin(a*n*.5+1.5708))*length(q)<1.1/max(n*.25,1.)){o=vec4(hi,1);return;}if(abs(sin(a*n*.5+1.5708))*length(q)<2.2/max(n*.25,1.)){o=vec4(lo,1);return;}
   if(k==13){float d2=ed(c,Q1.y,R0*.72);if(abs(d2)<1.){o=vec4(hi,1);return;}if(abs(d2)<2.){o=vec4(lo,1);return;}if(d2>0.&&fract(a/6.2832*24.)<.35){o=vec4(col,1);return;}if(b<.3){o=vec4(col*.8,1);return;}}
   else if(b<.14){o=vec4(col,1);return;}discard;}
 if(k==4){float a=atan(r.y,r.x),n=A1.y,R0=A1.x;float s=R0*(.22+.78*pow(abs(cos(a*n*.5)),A1.z));float d=length(r)-s;if(d>1.2)discard;o=vec4(d>0.?INK:d>-s*.3?col:mix(col,vec3(1,1,.95),.85),1);if(A1.w>0.&&d>0.)discard;return;}
 if(k==5){ // lens: ray, bullet, spark. A1: half length, half width, position of the thick part, outline
   float u=(r.x/A1.x+1.)*.5;if(u<0.||u>1.)discard;float w=A1.y*(u<A1.z?sin(u/A1.z*1.5708):cos((u-A1.z)/(1.-A1.z)*1.5708));float d=abs(r.y)-w;if(d>(A1.w>0.?1.:.35))discard;
   if(d>.35){o=vec4(INK,1);return;}o=vec4(d>-w*.45&&w>1.2?(r.y>0.?col*vec3(.86,.62,.55):col):mix(col,vec3(1,.99,.93),.8),1);return;}
 if(k==6){float d=length(c/(S*.5));if(d>1.||b>(1.-d)*(1.-d)*p*1.6)discard;o=vec4(col,1);return;}
 if(k==7){float a=atan(c.y,c.x);float R0=A1.x*(.72+.28*vn(vec2(a*1.6+sd*17.,sd*9.)))*(.92+.08*sin(a*5.+sd*20.));float d=length(c)-R0;if(d>1.)discard;float n=vn(c*.22+sd*50.);if(n<p*1.15-.12)discard;
   if(d>0.){o=vec4(col*.3,1);return;}float s=dot(c/R0,vec2(-.5,-.8))+n*.5-.1;o=vec4(s>.45?mix(col,vec3(1),.55):s>.02?col:col*vec3(.66,.64,.76),1);return;}
 if(k==8){float s=step(1.,l.y);o=vec4(col*(l.x+l.y>S.x*.9?.78:1.),1);if(A3.y>.5&&(l.x<1.&&l.y<1.||l.x>=S.x-1.&&l.y>=S.y-1.))discard;return;}
 if(k==14){float a=atan(c.y/A1.y,c.x)+A3.y,rr=length(vec2(c.x,c.y/A1.y));float n=A1.z,R0=A1.x*(.42+.58*pow(abs(cos(a*n*.5)),.7));float d=rr-R0;if(d>1.3)discard;if(vn(c*.3+sd*30.)<p)discard;if(d>0.){o=vec4(INK,1);return;}
   float v=rr/R0;o=vec4(v<.22?vec3(1,.93,.55):v<.34?vec3(.85,.55,.2):abs(sin(a*n*.5+1.5708))<.10?col*.6:v>.82?mix(col,vec3(1),.55):v>.55?col:col*.75,1);return;}
 if(k==16){float a=atan(r.y,r.x);float R0=A1.x*(.45+.55*vn(vec2(a*3.2+sd*40.,sd*7.)));R0+=A1.x*.35*pow(vn(vec2(a*7.+sd*11.,2.)),4.);float d=length(vec2(r.x,r.y/A1.y))-R0;if(d>1.)discard;float n=vn(r*.25+sd*20.);if(n<p)discard;o=vec4(d>0.?INK:n>.72?col:n>.55?col*.6:col*.32,1);return;}
 discard;}`;
export class Batch { // instance data for one layer
  constructor(m, n) { this.n = 0; this.max = n; const g = this.g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.d = new Float32Array(n * 16); this.b = new T.InstancedInterleavedBuffer(this.d, 16); this.b.setUsage(T.DynamicDrawUsage); for (let i = 0; i < 4; i++) g.setAttribute('a' + i, new T.InterleavedBufferAttribute(this.b, 4, i * 4)); this.s = new T.Scene(); const q = new T.Mesh(g, m); q.frustumCulled = false; this.s.add(q); }
  add(k, x, y, w, h, c, o = {}) { if (this.n >= this.max) return; const d = this.d, i = this.n++ * 16; d[i] = x; d[i + 1] = y; d[i + 2] = w; d[i + 3] = h; const A = o.a || Z4; d[i + 4] = A[0]; d[i + 5] = A[1]; d[i + 6] = A[2]; d[i + 7] = A[3]; d[i + 8] = c[0]; d[i + 9] = c[1]; d[i + 10] = c[2]; d[i + 11] = o.al ?? 1; d[i + 12] = k; d[i + 13] = o.rot || 0; d[i + 14] = o.p || 0; d[i + 15] = o.sd || 0; }
  mid(k, x, y, hw, hh, c, o) { hw = Math.ceil(hw); hh = Math.ceil(hh); this.add(k, Math.round(x) - hw, Math.round(y) - hh, hw * 2, hh * 2, c, o); }
}
const Z4 = [0, 0, 0, 0];
export class Gfx {
  constructor(cv) {
    this.r = new T.WebGLRenderer({ canvas: cv, antialias: false, alpha: false, powerPreference: 'high-performance' }); this.r.autoClear = false; this.r.outputColorSpace = T.LinearSRGBColorSpace; const gl = this.r.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info'); this.gpu = e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : '?';
    const rt = (w, h, z) => new T.WebGLRenderTarget(w, h, { minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: !!z, generateMipmaps: false }); this.rt = rt; this.ss = 3; this.raw = rt(CW * 3, CW * 3, 1); this.atlas = rt(CW * COLS, CW * ROWS); this.cam = new T.Camera();
    this.uB = { value: new Float32Array(16 * 32) };
    this.rigM = mat(`uniform mat4 B[32];in vec3 position,normal;in vec4 aM;in vec3 aB;out vec3 N,P;flat out vec4 M;
void main(){vec4 p=vec4(position,1);mat4 m=B[int(aB.x)]*(1.-aB.z)+B[int(aB.y)]*aB.z;vec3 w=(m*p).xyz;N=mat3(m)*normal;P=position;M=aM;
gl_Position=vec4(w.x/${CW / 2}.,(w.y*${CP}-w.z*${SP}+${FY}.-${CW / 2}.)/${CW / 2}.,-(w.z*${CP}+w.y*${SP}-12.)/140.,1);}`,
      `in vec3 N,P;flat in vec4 M;out vec4 o;void main(){vec3 n=normalize(N);if(dot(n,vec3(0.,.342,.94))<0.)n=-n;float s=dot(n,normalize(vec3(-.45,.78,.5)))*.5+.5;int t=int(M.w+.5);float m=M.x;
 s=mix(s,s*s*(3.-2.*s),.35)*1.04-.20;
 if(t==1){s+=.20*(vn(vec2(atan(P.z,P.x+2.)*9.,P.y*.10))-.5)+.13*(vn(vec2(atan(P.z,P.x)*17.,1.))-.5);s+=.24*smoothstep(.10,.0,abs(n.y-.55))*step(.2,n.z+.4);}
 if(t==2){vec2 g=P.xy+vec2(P.z*.8,0);g=vec2(g.x+step(1.,mod(g.y/6.,2.))*3.,g.y);vec2 f=mod(g,6.)-3.;if(length(f)<1.25){m=3.;s=.8;}}
 if(t==3){s+=.25*(vn(P.xy*.35+P.z*.3)-.5);}
 if(t==4){float a=atan(P.y-20.,P.x);float d=length(vec2(P.x,P.y-20.));if(d>12.6)m=4.,s=.75;else if(d<4.)m=5.,s=.4;else{vec2 f=vec2(fract(a*2.1)-.5,(d-8.7)*.3);if(length(f)<.27)m=3.,s=.85;else s=abs(fract(a*4.2)-.5)<.09?.28:.55;}}
 if(t==5){float v=(P.x-4.)/17.;s=P.y-20.-v*v*2.2>.2?.95:.42;}
 if(t==6){float v=(P.y-36.)/50.;s=P.x-v*v*5.>.3?.92:.50;}
 if(M.y<9.)s=M.y;else s+=M.y-10.;
 float d=clamp(.5-gl_FragCoord.z*.5+.5,0.,1.);o=vec4((m+(M.y<9.?8.:0.))/255.,clamp(s,0.,1.),M.z/255.,.02+.98*(1.-gl_FragCoord.z));}`, { B: this.uB }, { depthTest: true, depthWrite: true, side: T.DoubleSide });
    this.rigS = new T.Scene(); this.rigMesh = new T.Mesh(new T.BufferGeometry(), this.rigM); this.rigMesh.frustumCulled = false; this.rigS.add(this.rigMesh);
    this.uR = { t: { value: this.raw.texture }, P: { value: [] }, O: { value: new T.Vector3() }, org: { value: new T.Vector2() }, SS: { value: 3 } };
    const Q = (m) => { const s = new T.Scene(), g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const q = new T.Mesh(g, m); q.frustumCulled = false; s.add(q); s.m = m; return s; };
    this.resS = Q(mat(FSV, `uniform sampler2D t;uniform vec3 P[24],O;uniform vec2 org;uniform int SS;out vec4 o;
int cov(ivec2 c){if(c.x<0||c.y<0||c.x>=${CW}||c.y>=${CW})return 0;int n=0;for(int i=0;i<SS*SS;i++)n+=texelFetch(t,c*SS+ivec2(i%SS,i/SS),0).a>0.?1:0;return n;}
void main(){ivec2 c=ivec2(gl_FragCoord.xy-org);float w[8],sh[8];vec4 bs[8];for(int i=0;i<8;i++){w[i]=0.;sh[i]=0.;bs[i]=vec4(0);}int n=0,nd=SS==3?4:2;
 for(int i=0;i<SS*SS;i++){vec4 s=texelFetch(t,c*SS+ivec2(i%SS,i/SS),0);if(s.a>0.){n++;int id=int(s.r*255.+.5),m=id&7;float q=id>7?1.9:1.;w[m]+=q;sh[m]+=s.g*q;if(s.a>bs[m].a)bs[m]=s;}}
 if(n<nd){bool e=cov(c+ivec2(1,0))>=nd||cov(c-ivec2(1,0))>=nd||cov(c+ivec2(0,1))>=nd||cov(c-ivec2(0,1))>=nd;o=e?vec4(O,1):vec4(0);return;}
 int m=0;for(int i=1;i<8;i++)if(w[i]>w[m])m=i;float s=sh[m]/w[m],d=bs[m].a,pt=bs[m].b;bool ln=false;
 for(int i=0;i<4;i++){ivec2 q=c+ivec2(i==0?1:i==1?-1:0,i==2?1:i==3?-1:0);vec4 z=texelFetch(t,q*SS+ivec2(SS/2),0);if(z.a>0.&&abs(z.b-pt)>.002&&z.a>d+.012)ln=true;}
 float f=s*4.+(bay(c)-.5)*.34;int i=int(clamp(f,0.,3.));if(ln&&bs[m].r*255.<7.5)i=max(i-2,0);o=vec4(P[m*4+i],1);}`, this.uR));
    this.uQ = { tA: { value: this.atlas.texture }, tP: { value: null }, time: { value: 0 }, R: { value: new T.Vector2(640, 360) } }; this.qm = mat(QV, QF, this.uQ, { side: T.DoubleSide });
    this.L = { decal: new Batch(this.qm, 700), shad: new Batch(this.qm, 200), main: new Batch(this.qm, 4000), hud: new Batch(this.qm, 2500) };
    this.uG = { map: { value: null }, sh: { value: null }, cam: { value: new T.Vector2() }, time: { value: 0 }, sun: { value: new T.Vector3(1, 1, 1) }, R: this.uQ.R };
    this.gS = Q(mat(FSV, `uniform sampler2D map,sh;uniform vec2 cam,R;uniform float time;uniform vec3 sun;out vec4 o;
void main(){ivec2 s=ivec2(gl_FragCoord.x,R.y-gl_FragCoord.y);ivec2 c=s+ivec2(cam);ivec2 sz=textureSize(map,0);c=clamp(c,ivec2(0),sz-1);vec4 m=texelFetch(map,c,0);vec3 k=m.rgb;
 if(m.a<.995){float w=vn(vec2(c)*vec2(.012,.02)-vec2(time*.45,time*.1));w=smoothstep(.62,.86,w);if(m.a<.98&&w>bay(c))k=min(k*vec3(1.10,1.09,1.02)+.012,1.);} // wind light on the grass
 ivec2 g=ivec2(gl_FragCoord.xy);float a=texelFetch(sh,g,0).r,n=0.;for(int i=0;i<4;i++)n+=texelFetch(sh,g+ivec2(i==0?1:i==1?-1:0,i==2?1:i==3?-1:0),0).r;bool ck=((c.x+c.y)&1)==0;
 if(a>.5&&(n>3.5||ck)||a<.5&&n>.5&&ck)k*=vec3(.66,.67,.80);
 o=vec4(k,1);}`, this.uG));
    // ribbon trails (slashes) go to their own small picture; the join pass gives them one dark outline
    const tg = this.tg = new T.BufferGeometry(); this.tp = new Float32Array(6000 * 3); this.tu = new Float32Array(6000 * 4); this.tc = new Float32Array(6000 * 3); tg.setAttribute('position', new T.BufferAttribute(this.tp, 3).setUsage(T.DynamicDrawUsage)); tg.setAttribute('u', new T.BufferAttribute(this.tu, 4).setUsage(T.DynamicDrawUsage)); tg.setAttribute('c', new T.BufferAttribute(this.tc, 3).setUsage(T.DynamicDrawUsage)); this.tn = 0;
    this.tS = new T.Scene(); const tm = new T.Mesh(tg, mat(`uniform vec2 R;in vec3 position,c;in vec4 u;out vec4 U;out vec3 C;void main(){U=u;C=c;gl_Position=vec4(position.x/R.x*2.-1.,1.-position.y/R.y*2.,0,1);}`, `in vec4 U;in vec3 C;out vec4 o;
void main(){float a=U.x,v=U.y;if(v<a*.92+.02)discard;float n=vn(vec2(v*9.+U.z*30.,a*3.));if(a>.35&&n<(a-.35)*1.5)discard;float e=(v-a*.92)/(1.-a*.92);
 vec3 h=mix(C,vec3(1,.99,.95),.88);o=vec4(e>.72-.45*(1.-a)?h:e>.34?C:C*vec3(.72,.55,.70),1);}`, { R: this.uQ.R }, { side: T.DoubleSide })); tm.frustumCulled = false; this.tS.add(tm);
    this.uJ = { t: { value: null } }; this.jS = Q(mat(FSV, `uniform sampler2D t;out vec4 o;void main(){ivec2 g=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(t,g,0);if(a.a>.5){o=a;return;}for(int i=0;i<4;i++){if(texelFetch(t,g+ivec2(i==0?1:i==1?-1:0,i==2?1:i==3?-1:0),0).a>.5){o=vec4(.16,.09,.17,1);return;}}discard;}`, this.uJ));
    this.uF = { t: { value: null }, sc: { value: 2 }, off: { value: new T.Vector2() }, H: { value: 720 }, R: this.uQ.R, tint: { value: new T.Vector4(0, 0, 0, 0) }, g: { value: new T.Vector3(1, 1, 1) }, hud: { value: null } };
    this.fS = Q(mat(FSV, `uniform sampler2D t,hud;uniform float sc,H;uniform vec2 off,R;uniform vec4 tint;uniform vec3 g;out vec4 o;
void main(){vec2 s=vec2(gl_FragCoord.x,H-gl_FragCoord.y);ivec2 q=ivec2(floor((s+off)/sc));q=clamp(q,ivec2(0),ivec2(R)-1);vec3 c=texelFetch(t,ivec2(q.x,int(R.y)-1-q.y),0).rgb;
 vec2 u=vec2(q)/R;float w=1.-.55*(u.x+u.y);float lv=floor((w+(bay(q)-.5)*.16)*6.)/6.;c=c*g+vec3(.055,.04,.0)*max(lv,0.); // stepped sun light from the upper left
 if(tint.a>0.)c=mix(c,tint.rgb,tint.a);ivec2 hq=ivec2(s/HS());vec4 h=texelFetch(hud,ivec2(hq.x,int(R.y)-1-hq.y),0);o=vec4(mix(c,h.rgb,h.a),1);}`.replace('HS()', 'hs').replace('uniform vec4 tint', 'uniform float hs;uniform vec4 tint'), this.uF)); this.uF.hs = { value: 2 };
  }
  size(w, h, base) { // internal picture = window / whole number
    this.r.setSize(w, h, false); this.sc = base; const W = this.W = Math.ceil(w / base), H = this.H = Math.ceil(h / base); this.uQ.R.value.set(W, H); for (const k of ['scene', 'fx', 'sh', 'hudT']) { this[k]?.dispose(); this[k] = this.rt(W, H); } this.w = w; this.h = h; this.uF.t.value = this.scene.texture; this.uJ.t.value = this.fx.texture; this.uG.sh.value = this.sh.texture; this.uF.hud.value = this.hudT.texture; this.uF.H.value = h; this.uF.hs.value = base; }
  setSS(n) { if (n === this.ss) return; this.ss = n; this.raw.dispose(); this.raw = this.rt(CW * n, CW * n, 1); this.uR.t.value = this.raw.texture; this.uR.SS.value = n; }
  cell(i, rig) { const r = this.r, x = i % COLS * CW, y = (i / COLS | 0) * CW; this.uB.value.set(rig.M); this.rigMesh.geometry = rig.def.geo; this.rigM.uniformsNeedUpdate = true; r.setRenderTarget(this.raw); r.setClearColor(0, 0); r.clear(true, true, false); r.render(this.rigS, this.cam);
    this.uR.P.value = rig.def.pal; this.uR.O.value = rig.def.ink; this.uR.org.value.set(x, y); this.resS.m.uniformsNeedUpdate = true; this.atlas.viewport.set(x, y, CW, CW); this.atlas.scissor.set(x, y, CW, CW); this.atlas.scissorTest = true; r.setRenderTarget(this.atlas); r.render(this.resS, this.cam); }
  tri(a, b, c, col, sd) { for (const q of [a, b, c]) { const i = this.tn++; if (i >= 5990) return; this.tp.set([q[0], q[1], 0], i * 3); this.tu.set([q[2], q[3], sd, 0], i * 4); this.tc.set(col, i * 3); } }
  begin() { for (const k in this.L) this.L[k].n = 0; this.tn = 0; }
  pass(s, t, clear) { const r = this.r; r.setRenderTarget(t); if (clear) { r.setClearColor(0, 0); r.clear(true, false, false); } if (s) r.render(s, this.cam); }
  layer(b, t, clear) { b.g.instanceCount = b.n; b.b.clearUpdateRanges(); b.b.addUpdateRange(0, b.n * 16); b.b.needsUpdate = true; this.pass(b.n ? b.s : null, t, clear); }
  frame(o) { const L = this.L; this.uQ.time.value = this.uG.time.value = o.time; this.uG.cam.value.set(o.cx, o.cy); this.layer(L.shad, this.sh, 1); this.pass(this.gS, this.scene); this.layer(L.decal, this.scene); this.layer(L.main, this.scene);
    if (this.tn) { this.tg.setDrawRange(0, this.tn); for (const k of ['position', 'u', 'c']) this.tg.attributes[k].needsUpdate = true; this.pass(this.tS, this.fx, 1); this.pass(this.jS, this.scene); }
    if (o.top) { L.main.n = 0; o.top(L.main); this.layer(L.main, this.scene); }
    this.layer(L.hud, this.hudT, 1); const f = this.uF, z = this.sc + (o.zoom || 0); f.sc.value = z; f.off.value.set(o.zoom ? Math.round(o.fx * z - this.w / 2) : 0, o.zoom ? Math.round(o.fy * z - this.h / 2) : 0); f.tint.value.set(...(o.tint || [0, 0, 0, 0])); f.g.value.set(...(o.grade || [1, 1, 1])); this.pass(this.fS, null); }
  tex(data, w, h) { const t = new T.DataTexture(data, w, h, T.RGBAFormat, T.UnsignedByteType); t.minFilter = t.magFilter = T.NearestFilter; t.needsUpdate = true; return t; }
}
