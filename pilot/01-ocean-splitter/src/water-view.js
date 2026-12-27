import * as T from 'three';
import { COMMON } from './glsl.js';

// Colour of a ray that goes into the water at P with direction R (unit). uv: screen position of the refracted sample.
const WATER_FS = `
uniform sampler2D uScene,uDepth; uniform vec2 uNF; uniform mat4 uVPM; uniform vec3 uFwd; uniform float uLow;
float sceneDist(vec2 uv,vec3 dir){ float z=lin(texture(uDepth,uv).r,uNF.x,uNF.y); return z/max(dot(dir,uFwd),0.05); }
vec3 waterBody(vec3 P,vec3 R,vec2 uv,float L,vec3 behind,float top,float lump){
  // L: length of the ray in the water, top: true surface height above P
  float d0=max(top-P.y+lump,0.0);
  vec3 kd=vec3(0.110,0.040,0.034);
  vec3 a=SIGMA-kd*R.y; a=mix(a,sign(a+1e-5)*0.002,step(abs(a),vec3(0.002)));
  vec3 inS=exp(-kd*d0)*(1.0-exp(-a*L))/a;
  float g=max(dot(R,uSun),0.0);
  vec3 col=vec3(0.0034,0.0088,0.0074)*(0.85+0.9*pow(g,3.0))*uGlow;
  return behind*exp(-SIGMA*L)+inS*col;
}
`;
const WALL_VS = `
attribute float side; varying vec3 vP,vN,vTn; varying vec4 vQ; varying float vC;
vec3 wp(float t,float y){ float m=waterMid(t); vec2 p=toXZ(t,m+side*waterHalf(t,y,side)); return vec3(p.x,y,p.y); }
void main(){
  float a=position.x,v=position.y;
  float t=uCamT+330.0*(0.045*a+0.955*a*a*a); t=clamp(t,-uLb+0.02,uLf-0.02);
  float cr=waterCrest(t,side); float y=mix(-1.6,cr,v);
  vec3 p=wp(t,y);
  float e=0.35+abs(a)*0.8;
  vec3 dt=wp(t+e,y)-wp(t-e,y),dy=wp(t,y+0.35)-wp(t,y-0.35);
  vN=normalize(cross(dy,dt))*side; vTn=normalize(dt);
  // the crest rolls outward and goes flat into the sea surface
  vP=p; vQ=vec4(t,y,side,waterHalf(t,y,side)); vC=cr;
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.0);
}`;
const WALL_FS = COMMON + WATER_FS + `
varying vec3 vP,vN,vTn; varying vec4 vQ; varying float vC;
void main(){
  if(vQ.w<0.04) discard;
  float t=vQ.x+vQ.z*37.0,y=vQ.y;
  vec3 I=vP-uCam; float dist=length(I); I/=dist;
  float crestN=texture(uNoise,vec2(t*0.021,uTime*0.02)).r,crestF=texture(uNoise,vec2(t*0.11,uTime*0.05+0.3)).g;
  float dc=vC-y; // metres below the crest
  float rag=2.6*crestF+4.0*max(crestN-0.45,0.0);
  if(dc<rag*0.8) discard;
  dc-=rag*0.8;
  float bed=bedH(vP.x,vP.z); float df=y-bed;
  // flow map: two phases of falling water that bends sideways
  vec2 q=vec2(t,y);
  vec2 fl=(texture(uNoise,q*vec2(0.017,0.009)+vec2(0.0,uTime*0.006)).rg-0.5)*vec2(1.6,0.8);
  float p0=fract(uTime*0.22),p1=fract(uTime*0.22+0.5),pw=abs(p0*2.0-1.0);
  vec2 u0=q+fl*(p0-0.5)*5.0,u1=q+fl*(p1-0.5)*5.0+vec2(13.7,5.1); float fall=uTime*2.6;
  vec2 sA=vec2(0.052,0.016),sB=vec2(0.021,0.0085);
  vec4 st=mix(texture(uStreak,(u0+vec2(0.0,fall))*sA),texture(uStreak,(u1+vec2(0.0,fall))*sA),pw);
  vec4 sb=mix(texture(uStreak,(u0+vec2(0.0,fall*1.6))*sB),texture(uStreak,(u1+vec2(0.0,fall*1.6))*sB),pw);
  vec2 wn=mix(texture(uWN,(u0+vec2(0.0,fall*0.7))*vec2(0.085,0.030)).rg,texture(uWN,(u1+vec2(0.0,fall*0.7))*vec2(0.085,0.030)).rg,pw);
  vec2 wb=texture(uWN,q*vec2(0.021,0.010)+vec2(0.0,uTime*0.012)).rg;
  vec2 wf=texture(uWN,(u0+vec2(0.0,fall))*vec2(0.31,0.075)).rg;
  // strands: sheets of water that hang from the crest
  float e=0.004; float stx=texture(uStreak,(u0+vec2(0.12,fall))*sA).b-texture(uStreak,(u0-vec2(0.12,-fall))*sA).b;
  float near=exp(-dist*0.02);
  float topw=smoothstep(26.0,0.0,dc);
  vec3 N=normalize(vN),Tn=normalize(vTn),B=normalize(cross(N,Tn)); if(B.y<0.0)B=-B;
  float nn=exp(-dist*0.05); vec2 g=(wn*0.22+wf*0.16)*(0.22+0.78*nn)+wb*0.42; g.x+=stx*(0.15+0.85*topw*smoothstep(0.42,0.6,sb.g))*(0.3+0.7*nn);
  N=normalize(N-Tn*g.x*1.0-B*g.y*0.5);
  float nv=dot(N,-I); bool back=dot(vN,-I)<0.0; if(back){N=-N;nv=-nv;}
  nv=clamp(nv,0.02,1.0);
  float F=0.02+0.98*pow(1.0-nv,5.0); F=min(F,0.42)*(0.35+0.65*exp(-dist*0.04));
  vec2 uv=gl_FragCoord.xy/uRes;
  vec3 Nv=(viewMatrix*vec4(N,0.0)).xyz,Ng=(viewMatrix*vec4(normalize(vN)*(back?-1.0:1.0),0.0)).xyz;
  vec2 off=(Nv.xy-Ng.xy*0.55)*vec2(uRes.y/uRes.x,1.0)*0.16*clamp(8.0/dist,0.15,1.0);
  vec2 uv2=clamp(uv-off,0.002,0.998);
  float sd=sceneDist(uv2,I); if(sd<dist){ uv2=uv; sd=max(sceneDist(uv,I),dist); }
  vec3 col;
  if(!back){
    vec3 R=refract(I,N,0.752); vec3 Rl=normalize(mix(I,R,0.85));
    float L=max(sd-dist,0.0);
    float lump=(texture(uNoise,vP.zx*0.006+vP.y*0.004+Rl.xz*0.12).r-0.5)*46.0+(texture(uNoise,q*0.021+Rl.xy*0.2).g-0.5)*17.0;
    float top=vC+3.0;
    float cl=texture(uNoise,vec2(t*0.0125+y*0.004,y*0.0165-uTime*0.004)+Rl.xy*0.10).r+0.35*(texture(uNoise,vec2(t*0.05,y*0.05)+Rl.xy*0.2).g-0.5);
    cl=smoothstep(0.49,0.575,cl+0.20*smoothstep(30.0,2.0,dc)-0.045)*smoothstep(7.0,18.0,y);
    float d0=max((top-y+min(lump,14.0))*mix(1.0,0.22,cl),0.6);
    float Lt=Rl.y>0.02?d0/Rl.y:1e4;
    vec3 beh; float LL;
    if(Lt<L){ LL=Lt; vec3 O=refract(Rl,vec3(0.0,-1.0,0.0),1.33); vec3 sd2=dot(O,O)<0.01?reflect(Rl,vec3(0.0,-1.0,0.0)):normalize(O+vec3(g.x,0.0,g.y)*0.3);
      beh=dot(O,O)<0.01?vec3(0.03,0.30,0.36):sky(vec3(sd2.x,abs(sd2.y),sd2.z),1.0)*0.95; }
    else { LL=min(L+4.0*clamp(uPin*exp(-pow(abs((vQ.x-uPinT+0.6)/(uPinL*1.5)),4.0)),0.0,1.0),240.0); beh=texture(uScene,uv2).rgb; if(L>400.0) beh=vec3(0.0); }
    col=waterBody(vP,Rl,uv2,LL,beh,top,min(lump,14.0)*0.6-cl*(top-y)*0.45);
    // sunlight that goes through the thin crest
    float thin=exp(-dc*0.11); float sg=pow(max(dot(I,uSun),0.0),3.0);
    col+=vec3(0.05,0.40,0.37)*thin*(0.15+0.85*sg)*(0.6+0.8*sb.g);
    float clr0=clamp(uPin*exp(-pow(abs((vQ.x-uPinT+0.6)/(uPinL*1.5)),4.0)),0.0,1.0); col*=mix(1.0,mix(0.52+0.25*max(uGlow-1.0,0.0),1.0,smoothstep(-2.0,32.0,y)),1.0-clr0); col=mix(col,col*vec3(1.2,1.12,0.90)+vec3(0.012,0.060,0.040),clr0);
    col+=vec3(0.020,0.150,0.145)*max(uGlow-1.0,0.0)*(1.0-clr0)*(0.6+0.6*sb.g);
    // vertical shafts
    col*=0.84+0.30*sb.g+0.22*(st.r-0.5);
  } else {
    vec3 beh=texture(uScene,uv2).rgb; col=waterBody(uCam,I,uv2,dist,beh,SEA,0.0);
  }
  vec3 Rf=reflect(I,N); vec3 refl=envCol(vP,Rf,2.0); refl=mix(refl,dot(refl,vec3(0.33))*vec3(0.55,1.05,1.12),0.75);
  col=mix(col,refl,F);
  // sun and sky glints, long in the fall direction
  float big=texture(uNoise,vec2(t*0.0135,y*0.012+uTime*0.01)).g;
  vec3 Hv=normalize(uSun-I); float gl=pow(max(dot(N,Hv),0.0),1200.0)*6.0*smoothstep(0.60,0.80,st.b)*smoothstep(0.45,0.6,big)+pow(max(dot(N,Hv),0.0),70.0)*0.03;

  col+=SUNC*gl*(back?0.2:1.0);
  float strand=smoothstep(0.62,0.92,st.b)*smoothstep(0.42,0.66,sb.g+0.25*topw);
  col+=vec3(0.80,0.95,0.98)*strand*(0.03+0.36*topw*topw)*exp(-dist*0.03);
  // foam
  vec2 fu=(mix(u0,u1,step(0.5,pw))+vec2(0.0,fall*0.8));
  vec4 fA=mix(texture(uFoam,(u0+vec2(0.0,fall*0.8))*vec2(0.060,0.026)),texture(uFoam,(u1+vec2(0.0,fall*0.8))*vec2(0.060,0.026)),pw);
  vec4 fB=texture(uFoam,(u0+vec2(0.0,fall*0.6))*vec2(0.17,0.10));
  float mC=smoothstep(12.0,0.0,dc),mF=smoothstep(2.0+4.5*texture(uNoise,vec2(t*0.05,uTime*0.03)).r,0.0,df),mS=smoothstep(0.50-0.13*uFoamy,0.72-0.10*uFoamy,big+0.10*topw)*uFoamy;
  float m=max(max(mC*(0.62+0.43*uFoamy),mF*1.15),mS*0.70);
  float tex=mix(fA.r*0.55+st.b*0.30+fB.r*0.25+fA.a*0.18,st.b*0.95+st.g*0.18+fA.r*0.22+fB.r*0.12-0.10,0.75*mS);
  float foam=smoothstep(1.00-m,1.55-m*0.90,tex+0.18*st.g);
  foam=max(foam,smoothstep(0.75,1.0,mC)*(0.35+0.4*uFoamy)*smoothstep(0.35,0.6,fA.a+0.3*fB.g-0.05));
  foam=max(foam,smoothstep(0.35,1.0,mF)*smoothstep(0.30,0.75,fA.a*0.6+fB.b*0.5+st.r*0.3-0.05)*0.95);
  foam*=mix(0.75,1.0,fB.g); float clr=clamp(uPin*exp(-pow(abs((vQ.x-uPinT+0.6)/(uPinL*1.5)),4.0)),0.0,1.0); foam*=1.0-0.90*clr;
  float sf=uSurfA/6.0*step(0.0,vQ.z*uSurfS)*exp(-pow(abs((vQ.x-uSurfT-6.0)/26.0),2.0))*smoothstep(-9.0,-1.0,y-uSurfY)*smoothstep(4.5,0.5,y-uSurfY); float sk=texture(uStreak,vec2(vQ.x*0.035+(y-uSurfY)*0.03,(y-uSurfY)*0.02+uTime*0.05)).g*0.6+texture(uFoam,vec2(vQ.x*0.05,y*0.09)+uTime*0.02).a*0.5; foam=max(foam*(1.0-sf*0.5),sf*(0.05+0.34*smoothstep(0.42,0.68,sk)));
  foam=max(foam,smoothstep(0.75,0.15,df)*0.92*(1.0-0.8*clr)); foam*=mix(1.0,0.45+0.55*exp(-dist*0.03),(1.0-mF)*(1.0-0.6*uFoamy));
  vec3 sunHere=envCol(vP,uSun,3.0); float so=clamp(dot(sunHere,vec3(0.33))*0.6,0.0,1.0);
  vec3 fc=mix(vec3(0.34,0.74,0.80),vec3(1.12,1.10,1.06),clamp(0.18+0.8*so*smoothstep(0.0,34.0,y)+0.65*mC,0.0,1.0))*(0.58+0.38*fB.b+0.2*max(N.y,0.0)); fc*=mix(vec3(0.62,0.80,0.84),vec3(1.0),smoothstep(0.6,1.05,uGlow)+(1.0-smoothstep(0.6,1.05,uGlow))*smoothstep(6.0,24.0,y));
  col=mix(col,vec3(0.012,0.33,0.36)*(0.65+0.7*sk),sf*0.72); col+=vec3(0.55,0.85,0.82)*sf*smoothstep(0.60,0.74,texture(uNoise,vec2(vQ.x*0.045,(y-uSurfY)*0.10)+uTime*0.015).r)*0.55;
  col=mix(col,fc,clamp(foam,0.0,1.0)*0.94);
  col=airFog(col,vP);
  gl_FragColor=vec4(col,1.0);
}`.replace('void main()', 'uniform float uFoamy; void main()');

const SEA_VS = `
varying vec3 vP; 
float wv(vec2 p){ return 0.55*sin(p.x*0.11+p.y*0.05+uTime*0.8)+0.42*sin(p.y*0.17-p.x*0.08-uTime*1.0)+0.24*sin(p.x*0.31+p.y*0.27+uTime*1.4); }
void main(){ vec2 p=uCam.xz+position.xz; vec2 ts=toTS(p); float sd=ts.y<0.0?-1.0:1.0; float w=waterHalf(ts.x,39.0,sd); float d=abs(ts.y-waterMid(ts.x))-w;
  float y=SEA+wv(p); if(uW>0.5) y=mix(y,waterCrest(ts.x,sd)-1.5,exp(-max(d,0.0)*0.14)*step(0.01,waterEnv(ts.x)));
  vP=vec3(p.x,y,p.y); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.0); }`;
const SEA_FS = COMMON + WATER_FS + `
varying vec3 vP;
void main(){
  vec2 ts=toTS(vP.xz); float sd=ts.y<0.0?-1.0:1.0; float hw=waterHalf(ts.x,39.0,sd);
  if(uW>0.5&&hw>0.04&&abs(ts.y-waterMid(ts.x))<hw+0.4) discard;
  vec3 I=vP-uCam; float dist=length(I); I/=dist;
  vec2 g=texture(uWN,vP.xz*0.0040+uTime*0.003).rg*0.66+texture(uWN,vP.zx*0.016-uTime*0.006).rg*0.24+texture(uWN,vP.xz*0.12+uTime*vec2(0.02,-0.015)).rg*0.09*exp(-dist*0.02);
  float fade=exp(-dist*0.004);
  vec3 N=normalize(vec3(-g.x*0.85*fade,1.0,-g.y*0.85*fade)); vec3 col;
  if(uCam.y<vP.y){
    vec3 Nd=-N; vec3 R=refract(I,Nd,1.33); float c=dot(I,N);
    vec3 tir=waterGlow(reflect(I,Nd),8.0)*0.9;
    if(dot(R,R)>0.01){ float F=pow(1.0-clamp(c*1.0,0.0,1.0),4.0); F=clamp(F*0.8,0.0,0.7); col=mix(sky(normalize(vec3(R.x,max(R.y,0.05),R.z)),0.5)*vec3(0.62,0.98,1.05)*(1.15+2.2*pow(max(dot(normalize(R),uSun),0.0),24.0)),tir,F); } else col=tir;
    float dd=dist; vec3 fogc=waterGlow(I,SEA-uCam.y);
    vec3 k=SIGMA*vec3(1.0,0.85,0.9); col=col*exp(-k*dd*0.62)+fogc*(1.0-exp(-k*dd*1.15));
  } else {
    float F=0.02+0.98*pow(1.0-max(dot(N,-I),0.02),5.0);
    vec3 R=reflect(I,N); R.y=abs(R.y);
    col=mix(vec3(0.012,0.30,0.36)*(0.8+0.6*texture(uNoise,vP.xz*0.01).r),sky(R,1.5),min(F,0.8));
    vec4 f=texture(uFoam,vP.xz*0.03+uTime*0.004); float ed=smoothstep(22.0,0.0,abs(ts.y-waterMid(ts.x))-hw);
    col=mix(col,vec3(1.05),smoothstep(0.75-ed*0.45,1.1-ed*0.4,f.r*0.6+f.a*0.5)*0.9);
    col=airFog(col,vP);
  }
  gl_FragColor=vec4(col,1.0);
}`;
export function makeWaterView(U, scene) {
  const NT = 460, NV = 84, pos = [], side = [], idx = [];
  for (const s of [-1, 1]) {
    const b = pos.length / 3;
    for (let i = 0; i <= NT; i++) for (let j = 0; j <= NV; j++) { pos.push(i / NT * 2 - 1, j / NV, 0); side.push(s); }
    for (let i = 0; i < NT; i++) for (let j = 0; j < NV; j++) { const a = b + i * (NV + 1) + j, c = a + NV + 1; idx.push(a, c, a + 1, c, c + 1, a + 1); }
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('side', new T.Float32BufferAttribute(side, 1)); g.setIndex(idx);
  const walls = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U, vertexShader: COMMON + WALL_VS, fragmentShader: WALL_FS, side: T.DoubleSide }));
  walls.frustumCulled = false; scene.add(walls);
  // sea surface: polar grid around the camera
  const sp = [0, 0, 0], si = [], R = 70, A = 128;
  for (let r = 1; r <= R; r++) for (let a = 0; a < A; a++) { const q = r / R, d = 700 * (0.12 * q + 0.88 * q * q * q), h = a / A * Math.PI * 2; sp.push(Math.cos(h) * d, 0, Math.sin(h) * d); }
  for (let a = 0; a < A; a++) si.push(0, 1 + (a + 1) % A, 1 + a);
  for (let r = 0; r < R - 1; r++) for (let a = 0; a < A; a++) { const i = 1 + r * A + a, j = 1 + r * A + (a + 1) % A; si.push(i, j, i + A, j, j + A, i + A); }
  const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.Float32BufferAttribute(sp, 3)); sg.setIndex(si);
  const sea = new T.Mesh(sg, new T.ShaderMaterial({ uniforms: U, vertexShader: COMMON + SEA_VS, fragmentShader: SEA_FS, side: T.DoubleSide }));
  sea.frustumCulled = false; scene.add(sea);
  return { walls, sea };
}
