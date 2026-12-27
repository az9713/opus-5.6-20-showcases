// The black hole: light paths, gas disk, star field. Lengths in rs, disk normal = +z.
import * as T from 'three'; import { NOISE, DITHER } from './glsl.js'; import { table, TW, TH, PMAX } from './physics.js';
// ---- light path start: d (camera frame) -> V (backward path), E, eps
export const START = `
uniform vec3 uX,uBeta; uniform float uT; uniform mat3 uBasis; uniform vec2 uTan;
vec3 viewDir(vec2 uv){ vec2 q=(uv*2.0-1.0)*uTan; return normalize(uBasis*vec3(q,-1.0)); }
void rayStart(vec3 d,out vec3 V,out float E,out float ep){ float r=length(uX); vec3 n=uX/r; float v=sqrt(1.0/r), b2=dot(uBeta,uBeta); vec3 p=-d; ep=1.0; if(b2>1e-8){ float g=1.0/sqrt(1.0-b2),b=sqrt(b2); vec3 h=uBeta/b; ep=g*(1.0+dot(uBeta,p)); p+=h*((g-1.0)*dot(p,h)+g*b); } vec3 q=-p/ep; float dr=dot(q,n); E=1.0+v*dr; V=q+n*v; }
`;
export const GAS = `
uniform sampler3D uN3; uniform float uFine,uGx,uHx;
vec3 heat(float x){ vec3 c=mix(vec3(0.60,0.085,0.016),vec3(0.96,0.31,0.085),smoothstep(0.0,0.32,x)); c=mix(c,vec3(1.0,0.54,0.23),smoothstep(0.22,0.58,x)); c=mix(c,vec3(1.0,0.75,0.47),smoothstep(0.45,0.95,x)); return mix(c,vec3(1.0,0.92,0.80),smoothstep(0.85,1.6,x)); }
const float HR=0.026;
// density and light of the gas. p in rs. foot = size of a pixel at p. Returns rgb light, a = density
vec4 gas(vec3 p,vec3 qp,float r,float foot,float E,float Lz){
  float hr=HR*r*(1.0+0.035*r)*smoothstep(0.6,3.4,r), zz=p.z/hr; if(abs(zz)>2.4||r<1.25||r>13.6) return vec4(0.0);
  float e0=smoothstep(1.9,3.2,r)*(1.0-smoothstep(11.5,13.6,r))+0.30*smoothstep(1.3,2.7,r); if(e0*exp(-zz*zz*0.35)*4.0<0.0015) return vec4(0.0);
  float rq=length(qp.xy), a0=atan(qp.y,qp.x)/(2.0*PI), Om=sqrt(0.5/(r*r*r))/(2.0*PI); float n1=0.0,n2=0.0,n3=0.0,n4=0.0,nl=0.0;
  float lb=log2(max(foot,1e-5));
  for(int k=0;k<2;k++){ float c=uT/46.0+0.5*float(k), f=fract(c), w=clamp((0.80-abs(2.0*f-1.0))/0.60,0.0,1.0); if(w<0.01) continue; float a=a0+Om*(f-0.5)*46.0+0.37*float(k)+0.13*floor(c);
    vec4 b=textureLod(uN3,vec3(a*2.0,rq*0.17+a*1.0,zz*0.06+0.2),max(lb+4.4,0.0)); float rw=rq+(b.r-0.5)*0.75+(b.a-0.5)*0.10*rq+(textureLod(uN3,vec3(a*14.0,rq*0.9,0.7),max(lb+7.0,0.0)).r-0.5)*0.30+(textureLod(uN3,vec3(a*41.0,rq*2.1,0.2),max(lb+8.2,0.0)).a-0.5)*0.11;
    float sl=textureLod(uN3,vec3(a*1.0+0.6,rw*0.21,0.37+zz*0.02),max(lb+4.7,0.0)).a; float s2=textureLod(uN3,vec3(a*8.0,rw*0.55+a*1.0,zz*0.05),max(lb+6.0,0.0)).g; float s3=textureLod(uN3,vec3(a*19.0+0.3,rw*1.75+a*2.0,zz*0.08+0.5),max(lb+7.6,0.0)).g;
    float s4=textureLod(uN3,vec3(a*46.0,rw*5.2+a*3.0,zz*0.2),max(lb+9.2,0.0)).r;
    if(foot<0.011){ float k5=1.0-smoothstep(0.003,0.011,foot); float s5=textureLod(uN3,vec3(a*60.0+0.2,rw*7.5+a*8.0,p.z*7.5+zz*0.3),max(lb+10.0,0.0)).b; s4=mix(s4,s4*0.45+s5*0.62,k5); s3+=(s5-0.5)*0.55*k5; s2+=(s5-0.45)*0.35*k5; }
    n1+=w*b.r; n2+=w*s2; n3+=w*s3; n4+=w*s4; nl+=w*sl; }
  float ro=smoothstep(6.0,13.0,r), edge=smoothstep(1.9,3.2,r)*(1.0-smoothstep(11.5,13.6,r)); edge=max(edge,0.30*smoothstep(1.3,2.7,r)*(1.0-ro));
  float puff=n1*0.50+n2*0.62+(n3-0.4)*0.60+(n4-0.5)*0.45*uFine; float thr=mix(0.20,0.66,ro*ro)+0.05*zz*zz;
  float d=smoothstep(thr,thr+0.40,puff)*edge*exp(-zz*zz*0.35);
  float nr=1.0-smoothstep(0.002,0.012,foot); if(nr>0.0){ float top=0.10+1.7*smoothstep(0.30,0.85,n2*0.45+n3*0.35+n1*0.25); d=mix(d,smoothstep(0.0,0.22,top-abs(zz))*edge*4.0,nr); }
  if(d<0.0015) return vec4(0.0);
  float rs=max(r,3.15), ut=1.0/sqrt(1.0-1.5/rs), W=-sqrt(0.5/(rs*rs*rs)); float g=1.0/max(ut*(E-W*Lz),0.05); g=clamp(g,0.0,3.2);
  float lane=smoothstep(0.24,0.62,nl)*0.88+0.12; float fl=clamp(n2*0.36+n3*0.68+(n4-0.5)*1.25*uFine,0.0,1.3); float fil=smoothstep(0.26,0.92,fl); fil*=fil*(0.4+0.6*fil); if(nr>0.0){ float q=clamp(n4*0.95+n3*0.55-0.10,0.0,1.4); q=1.12*smoothstep(0.52,1.02,q); fil=mix(fil,q*q*(0.35+0.9*n2),nr); lane=mix(lane,smoothstep(0.30,0.62,0.5*nl+0.5*n1)*0.92+0.08,nr); }
  float te=pow(3.3/max(r,2.6),0.55); float x=te*g*(0.10+1.45*fil*(0.45+0.55*lane)+0.14*lane);
  float pw=pow(g,2.4)*(0.008+4.6*fil*(0.55+0.9*fil))*lane*lane*(0.06+0.95*te*te+0.95*te*te*te*te)*(1.0-0.72*smoothstep(5.5,11.5,r));
  float ember=smoothstep(0.62,0.85,n2)*smoothstep(0.5,0.75,n4+0.2*n3)*ro; vec3 c=heat(x*uHx)*pw; c+=vec3(1.0,0.20,0.035)*ember*g*g*1.0;
  return vec4(c*uGx,d); }
`;
const TRACE = (tab) => `
in vec2 vUv; layout(location=0) out vec4 oE; layout(location=1) out vec4 oD;
uniform vec2 uFull,uOff; uniform float uJit,uPix; uniform vec4 uPl; uniform sampler2D uTab,uTabF; uniform float uPsiC,uKap;
${DITHER}${START}${GAS}
void main(){
  vec2 px=floor(gl_FragCoord.xy)*2.0+uOff+0.5; vec3 d=viewDir(px/uFull); oE=vec4(0,0,0,1); oD=vec4(0,0,0,1);
  if(uPl.w>0.0){ float b=dot(d,uPl.xyz),c=dot(uPl.xyz,uPl.xyz)-uPl.w*uPl.w; if(b>0.0&&b*b>c){ oD.w=-1.0; return; } }
  vec3 V; float E,ep; rayStart(d,V,E,ep); float jit=fract(ign(floor(gl_FragCoord.xy))+uJit); vec3 X=uX; float r=length(X);
  vec3 cr=cross(X,V); float h2=dot(cr,cr), Lz=-cr.z*ep, Ei=E*ep; vec3 col=vec3(0.0); float tr=1.0, dist=0.0, dw=0.0; 
  bool cap=false; vec3 fin=V;
  float bi=sqrt(h2)/max(E,1e-4); if(E<=0.0||(r<1.5&&(bi>2.598||dot(V,X)<0.0))){ cap=true; } else {
${tab ? `
  vec3 e1=X/r; float vr=dot(V,e1); vec3 q=V-e1*vr; float vt=length(q); vec3 e2=q/max(vt,1e-6); float ps=atan(vt,-vr);
  float y=ps<uPsiC?-pow((uPsiC-ps)/uPsiC,1.0/3.0):pow((ps-uPsiC)/(PI-uPsiC),1.0/3.0); float tx=y*0.5+0.5; float hw=0.5/${TW}.0; tx=y<0.0?min(tx,0.5-hw):max(tx,0.5+hw);
  float pinf=texture(uTabF,vec2(tx,0.5)).r; cap=y<0.0; if(!cap) fin=cos(pinf)*e1+sin(pinf)*e2;
  float A=length(vec2(e1.z,e2.z)), p0=atan(-e1.z,e2.z); if(p0<=0.0) p0+=PI; float w=asin(min(HR*3.4/A,0.98)); float pe=cap?${(PMAX * .985).toFixed(4)}:min(pinf,${(PMAX * .985).toFixed(4)});
  for(int n=0;n<2;n++){ float pa=max(p0+float(n)*PI-w,0.02), pb=min(p0+float(n)*PI+w,pe); if(pb<=pa) break; int M=n==0?24:14; float dp=(pb-pa)/float(M); 
    float pm=p0+float(n)*PI, um=textureLod(uTab,vec2(tx,(min(pm,pe)/${PMAX.toFixed(6)}*${TH - 1}.0+0.5)/${TH}.0),0.0).r; vec3 pc=(cos(pm)*e1+sin(pm)*e2)/clamp(um,0.03,1.0);
    for(int i=0;i<M;i++){ float ph=pa+(float(i)+jit)*dp; float u=textureLod(uTab,vec2(tx,(ph/${PMAX.toFixed(6)}*${TH - 1}.0+0.5)/${TH}.0),0.0).r; if(u<0.0735||u>0.82) continue; float rr=1.0/u; vec3 p=(cos(ph)*e1+sin(ph)*e2)*rr;
      float hz=HR*rr*(1.0+0.035*rr)*2.4; if(abs(p.z)>hz) continue; float u2=textureLod(uTab,vec2(tx,((ph+0.01)/${PMAX.toFixed(6)}*${TH - 1}.0+0.5)/${TH}.0),0.0).r; float drp=(1.0/max(u2,0.03)-rr)/0.01; float ds=min(sqrt(drp*drp+rr*rr)*dp,3.0);
      float t=length(p-X), sl=clamp(rr*A/sqrt(drp*drp+rr*rr)*1.6,0.08,1.0); vec4 g=gas(p,um>0.05&&um<0.9?p+(pc-p)*0.87*min(1.0,3.4/max(length(pc-p),1e-3)):p,rr,t*uPix*pow(sl,-0.5)*(n==0?1.0:2.2),Ei,Lz); if(g.a>0.0){ float a=1.0-exp(-g.a*ds*uKap); col+=tr*a*g.rgb; dist+=tr*a*t; dw+=tr*a; tr*=1.0-a; } }
    if(tr<0.02) break; }
` : `
  float t=0.0; bool out1=r>1.0; cap=true; vec3 P=X,Q=V; float vz=abs(V.z);
  for(int i=0;i<190;i++){
    float dl=min(0.11*r,0.05+0.22*abs(r-1.0)+0.03*r); float hz=HR*r*(1.0+0.035*r)*2.4, az=abs(P.z); bool in1=false; float q=length(Q);
    if(r<16.0&&r>1.1){ if(az<hz){ in1=true; dl=min(dl,max(max(0.014,0.075*t),min(hz*0.25,0.30))/q); } else { float s=(az-hz)/max(abs(Q.z)+0.06*q,1e-4); dl=min(dl,max(s*0.9,0.02*r)); } }
    if(r>24.0) dl=0.3*r/q; if(i==0) dl*=max(jit,0.05);
    float r2=r*r; vec3 a1=P*(-1.5*h2/(r2*r2*r)); vec3 p2=P+Q*(dl*0.5),v2=Q+a1*(dl*0.5); float s2=dot(p2,p2); vec3 a2=p2*(-1.5*h2/(s2*s2*sqrt(s2))); vec3 p3=P+v2*(dl*0.5),v3=Q+a2*(dl*0.5); s2=dot(p3,p3); vec3 a3=p3*(-1.5*h2/(s2*s2*sqrt(s2))); vec3 p4=P+v3*dl,v4=Q+a3*dl; s2=dot(p4,p4); vec3 a4=p4*(-1.5*h2/(s2*s2*sqrt(s2)));
    vec3 N=P+(Q+2.0*(v2+v3)+v4)*(dl/6.0); Q+=(a1+2.0*(a2+a3)+a4)*(dl/6.0); float ds=length(N-P); 
    if(in1){ vec3 m=mix(P,N,fract(jit+float(i)*0.618)); float rm=length(m); float zq=m.z/(abs(Q.z)<1e-3?1e-3:Q.z); vec4 g=gas(m,m-Q*clamp(zq,-0.9*t,1.2)*0.85,rm,max(t*uPix,2e-5)*pow(clamp(abs(Q.z)/length(Q)*1.6,0.10,1.0),-0.5),Ei,Lz); if(g.a>0.0){ float a=1.0-exp(-g.a*ds*uKap); col+=tr*a*g.rgb; dist+=tr*a*t; dw+=tr*a; tr*=1.0-a; if(tr<0.015){ cap=false; break; } } }
    P=N; t+=ds; r=length(P); if(r>1.03) out1=true; if(out1&&r<1.002){ cap=true; break; } if(r>90.0&&dot(P,Q)>0.0){ cap=false; break; } }
  fin=Q;
`}
  }
  if(!(dot(col,col)<1e12)) col=vec3(0.0);
  oD.xyz=cap?vec3(9.0):normalize(fin)-d;
  float dd=dw>0.02?dist/dw:400.0; oE=vec4(min(col,vec3(60.0)),tr); oD.w=min(dd,400.0); }`;
// Full-size picture from 4 small pictures. New pixels come from the trace, the others from the last frame.
const RESOLVE = `
in vec2 vUv; out vec4 o; uniform sampler2D uE,uD,uH; uniform vec2 uFull,uOff; uniform mat3 uPrevB; uniform vec2 uPrevT; uniform vec3 uMove; uniform float uReset; ${START}
void main(){ ivec2 p=ivec2(gl_FragCoord.xy), b=p>>1; ivec2 sz=textureSize(uE,0); vec4 c=texelFetch(uE,b,0); float dw=texelFetch(uD,b,0).w; if(dw<0.0){ o=vec4(0,0,0,1); return; }
  if((p&1)==ivec2(uOff)){ o=c; }
  vec4 mn=c,mx=c; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec4 q=texelFetch(uE,clamp(b+ivec2(x,y),ivec2(0),sz-1),0); mn=min(mn,q); mx=max(mx,q); }
  vec4 up=texture(uE,(vec2(p)-uOff+0.5)*0.5/vec2(sz)); 
  float dist=dw; vec3 d=viewDir(vUv); vec3 w=dist>390.0?d:normalize(d*max(dist,0.01)+uMove); vec3 q=w*uPrevB; vec2 pu=vec2(-2.0); if(q.z<0.0) pu=q.xy/-q.z/uPrevT*0.5+0.5;
  bool ok=uReset<0.5&&all(greaterThan(pu,vec2(0.0)))&&all(lessThan(pu,vec2(1.0))); vec4 h=ok?texture(uH,pu):up; vec4 e=(mx-mn)*0.6+0.006; h=clamp(h,mn-e,mx+e);
  bool mine=(p&1)==ivec2(uOff); o=mine?mix(c,h,ok?0.82:0.0):h; }`;
export const STARS = `
uniform sampler2D uNeb; uniform float uStar;
vec3 starLayer(vec3 d,float N,float keep,float sz,float amp,int sd){ vec3 a=abs(d); int f; vec2 u; float m; if(a.x>a.y&&a.x>a.z){ f=d.x>0.0?0:1; m=a.x; u=d.yz/m; } else if(a.y>a.z){ f=d.y>0.0?2:3; m=a.y; u=d.xz/m; } else { f=d.z>0.0?4:5; m=a.z; u=d.xy/m; }
  vec2 g=(u*0.5+0.5)*N, c=floor(g); vec3 h=h3(ivec3(c,f*7+sd)); vec3 k=h3(ivec3(c,f*7+sd+91)); if(k.x>keep) return vec3(0.0); vec2 e=(g-c-0.2-0.6*h.xy)*2.0/N*m; float q=dot(e,e)/(sz*sz)*(0.35+1.3*k.y); float b=pow(h.z,7.0)*14.0+0.35; vec3 t=mix(vec3(1.0,0.72,0.45),vec3(0.70,0.82,1.0),k.z); return mix(t,vec3(1.0),0.35)*b*amp*exp(-q*1.4); }
vec3 sky(vec3 d,float px){ float fw=clamp(length(fwidth(d))*0.5,0.0,0.05); vec2 uv=vec2(atan(d.y,d.x)/(2.0*PI)+0.5,acos(clamp(d.z,-1.0,1.0))/PI); vec4 n=textureLod(uNeb,uv,0.0); float s0=max(0.00072,px*0.58),s=max(s0,fw*0.9),am=min(1.0,s0*s0/(s*s)*1.0); vec3 c=n.rgb*uStar;
  c+=(starLayer(d,46.0,0.20,min(s*1.25,0.006),1.6,1)+starLayer(d,110.0,0.13+n.a*0.4,min(s,0.0025),1.0,2)+starLayer(d,230.0,0.09+n.a*0.6,min(s*0.85,0.0012),0.55,3))*am; return c; }
`;
export const NEBULA = `in vec2 vUv; out vec4 o; ${NOISE} void main(){ float a=(vUv.x-0.5)*2.0*PI,t=vUv.y*PI; vec3 d=vec3(cos(a)*sin(t),sin(a)*sin(t),cos(t)); vec3 ax=normalize(vec3(0.55,0.42,0.72)); vec3 w=d+0.35*vec3(fbm(d*1.7,4),fbm(d*1.7+9.0,4),fbm(d*1.7+21.0,4)); float b=exp(-pow(dot(w,ax)*2.7,2.0)); float f=fbm(d*3.1+w*1.3,7)*1.6+0.5; float dust=smoothstep(-0.05,0.40,fbm(w*4.3+4.0,7)+0.25*b-0.12); float s=b*smoothstep(0.25,1.0,f);
  vec3 c=mix(vec3(0.05,0.075,0.20),vec3(0.20,0.24,0.42),smoothstep(0.3,0.9,f*b))*s*0.62; c+=vec3(0.22,0.12,0.10)*pow(s,3.0)*0.45; c*=1.0-0.86*dust*b; c+=vec3(0.0022,0.0026,0.0048)+vec3(0.018,0.007,0.004)*smoothstep(0.1,0.6,fbm(d*2.0+30.0,5)); o=vec4(max(c,0.0),clamp(b*f*(1.0-dust*0.8),0.0,1.0)); }`;
export const NOISE3D = `in vec2 vUv; out vec4 o; uniform float uZ; ${NOISE.replace('uint hs(ivec3 p){', 'int PER=4; uint hs(ivec3 p){ p=((p%PER)+PER)%PER;')}
void main(){ vec3 p=vec3(vUv,uZ); float s=0.0,r=0.0,a=0.5,w=0.0,k=1.0; int P=4; for(int i=0;i<4*uI;i++){ PER=P; float n=n3(p*float(P)); float m=n3(p*float(P)+vec3(0.31,0.67,0.13)+float(i)); s+=a*n; float q=1.0-abs(m)*1.75; q*=q; r+=a*q*k; k=clamp(q*1.5,0.2,1.0); w+=a; a*=0.52; P*=2; } float b=0.0; a=0.5; P=3; for(int i=0;i<3*uI;i++){ PER=P; float f=1.0; vec3 c=p*float(P); ivec3 ic=ivec3(floor(c)); for(int z=-1;z<=1;z++) for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ ivec3 g=ic+ivec3(x,y,z); vec3 e=vec3(g)+h3(g)-c; f=min(f,dot(e,e)); } b+=a*(1.0-sqrt(f)); a*=0.5; P*=2; } PER=4; float l=n3(p*4.0+0.5);
  o=vec4(clamp(s/w*0.95+0.5,0.0,1.0),clamp(r/w,0.0,1.0),clamp(b*1.15,0.0,1.0),clamp(l*0.9+0.5,0.0,1.0)); }`;
export class Hole {
  constructor(G) { // G = shared tools from main: mat(fs,uniforms), draw(mat,target), r
    this.G = G; const V3 = () => ({ value: new T.Vector3() }); const U = this.U = { uX: V3(), uBeta: V3(), uT: { value: 0 }, uBasis: { value: new T.Matrix3() }, uTan: { value: new T.Vector2() }, uFull: { value: new T.Vector2() }, uOff: { value: new T.Vector2() }, uJit: { value: 0 }, uPix: { value: 1e-3 }, uPl: { value: new T.Vector4() }, uKap: { value: 24 }, uFine: { value: 1 }, uGx: { value: 1.5 }, uHx: { value: 1 }, uPsiC: { value: 0 }, uTab: { value: null }, uTabF: { value: null }, uN3: { value: null }, uNeb: { value: null }, uE: { value: null }, uD: { value: null }, uH: { value: null }, uPrevB: { value: new T.Matrix3() }, uPrevT: { value: new T.Vector2() }, uMove: V3(), uReset: { value: 1 } };
    const n3 = new T.WebGL3DRenderTarget(128, 128, 128, { format: T.RGBAFormat, type: T.UnsignedByteType, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, depthBuffer: false, generateMipmaps: true }); n3.texture.wrapR = T.RepeatWrapping; const m = G.mat(NOISE3D, { uZ: { value: 0 } }); for (let z = 0; z < 128; z++) { n3.texture.generateMipmaps = z === 127; m.uniforms.uZ.value = (z + .5) / 128; G.draw(m, n3, z); } U.uN3.value = n3.texture; this.n3 = n3;
    const nb = new T.WebGLRenderTarget(2048, 1024, { type: T.HalfFloatType, wrapS: T.RepeatWrapping, depthBuffer: false }); G.draw(G.mat(NEBULA, {}), nb); U.uNeb.value = nb.texture;
    this.tr = [G.mat(TRACE(false), U), G.mat(TRACE(true), U)]; this.rs = G.mat(RESOLVE, U); this.k = 0; this.r0 = 0; this.mode = -1; }
  size(w, h) { for (const t of [this.e, ...(this.h || [])]) t?.dispose(); const o = { type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; this.e = new T.WebGLRenderTarget(w >> 1, h >> 1, { ...o, count: 2 }); this.e.textures[1].minFilter = this.e.textures[1].magFilter = T.NearestFilter; this.h = [0, 1].map(() => new T.WebGLRenderTarget(w, h, o)); this.U.uFull.value.set(w, h); this.U.uReset.value = 1; }
  far(r0) { if (Math.abs(this.r0 - r0) > r0 * 2e-4) { this.r0 = r0; const t = table(r0), U = this.U; U.uTab.value?.dispose(); U.uTabF.value?.dispose(); const mk = (a, w, h) => { const x = new T.DataTexture(a, w, h, T.RedFormat, T.FloatType); x.minFilter = x.magFilter = T.LinearFilter; x.needsUpdate = true; return x; }; U.uTab.value = mk(t.U, TW, TH); U.uTabF.value = mk(t.F, TW, 1); U.uPsiC.value = t.pc; } }
  // useTable: camera is far away and its distance to the hole does not change
  render(useTable) { const U = this.U, G = this.G, o = [[0, 0], [1, 1], [1, 0], [0, 1]][this.k & 3]; if (useTable) this.far(U.uX.value.length()); U.uOff.value.set(o[0], o[1]); U.uJit.value = (this.k * .618034) % 1; U.uPix.value = 2 * U.uTan.value.y / 850; // fixed detail size: the look does not change with the resolution
    G.draw(this.tr[useTable ? 1 : 0], this.e); U.uE.value = this.e.textures[0]; U.uD.value = this.e.textures[1]; const a = this.h[this.k & 1], b = this.h[1 - (this.k & 1)]; U.uH.value = b.texture; G.draw(this.rs, a); this.out = a.texture; this.k++; }
  end() { const U = this.U; U.uReset.value = 0; U.uPrevB.value.copy(U.uBasis.value); U.uPrevT.value.copy(U.uTan.value); }
}
