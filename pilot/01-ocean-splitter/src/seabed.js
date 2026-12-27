import * as T from 'three';
import { COMMON } from './glsl.js';
export function makeSky(U, scene) {
  const m = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: U, depthWrite: false, depthTest: false,
    vertexShader: `uniform mat4 uInvVP; varying vec3 vD; void main(){ vec4 a=uInvVP*vec4(position.xy,1.0,1.0),b=uInvVP*vec4(position.xy,-1.0,1.0); vD=a.xyz/a.w-b.xyz/b.w; gl_Position=vec4(position.xy,1.0,1.0); }`,
    fragmentShader: COMMON + `varying vec3 vD; void main(){ vec3 d=normalize(vD); gl_FragColor=vec4(sky(d,0.0),1.0); }` }));
  m.frustumCulled = false; m.renderOrder = -10; scene.add(m);
}
export function makeSeabed(U, scene) {
  const R = 130, A = 160, p = [0, 0, 0], idx = [];
  for (let r = 1; r <= R; r++) for (let a = 0; a < A; a++) { const q = r / R, d = 420 * (0.05 * q + 0.95 * q * q * q), h = a / A * Math.PI * 2; p.push(Math.cos(h) * d, 0, Math.sin(h) * d); }
  for (let a = 0; a < A; a++) idx.push(0, 1 + (a + 1) % A, 1 + a);
  for (let r = 0; r < R - 1; r++) for (let a = 0; a < A; a++) { const i = 1 + r * A + a, j = 1 + r * A + (a + 1) % A; idx.push(i, j, i + A, j, j + A, i + A); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(idx);
  const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U,
    vertexShader: COMMON + `varying vec3 vP; void main(){ vec2 p=uCam.xz+position.xz; vP=vec3(p.x,bedH(p.x,p.y),p.y); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.0); }`,
    fragmentShader: COMMON + `varying vec3 vP;
void main(){
  vec3 V=uCam-vP; float dist=length(V); V/=dist; vec2 p=vP.xz;
  vec3 N=normalize(vec3(bedH(p.x-0.3,p.y)-bedH(p.x+0.3,p.y),0.6,bedH(p.x,p.y-0.3)-bedH(p.x,p.y+0.3)));
  vec4 n1=texture(uNoise,p*0.021),n2=texture(uNoise,p*0.13+0.3),n3=texture(uNoise,p*0.9);
  // sand ripples: a warped wave with sharp crests
  vec2 w=p+(n1.rg-0.5)*4.0+(n2.rg-0.5)*0.35; float ph=dot(w,vec2(5.5,22.0)); float ra=smoothstep(0.35,0.6,n1.g)*0.75+0.25;
  float rs=sin(ph),rh=1.0-abs(sin(ph*0.5)); float fd=exp(-dist*0.035);
  vec2 rd=vec2(0.228,0.973)*cos(ph*0.5)*sign(sin(ph*0.5))*ra*0.50*fd;
  // water film
  float flow=n1.r+0.25*(n2.r-0.5)-bedH(p.x,p.y)*0.16;
  float wet=smoothstep(0.42,0.60,flow);
  vec2 mv=uTime*vec2(0.035,0.05);
  vec2 wn=texture(uWN,p*0.16+mv).rg*0.5+texture(uWN,p*0.33-mv*1.4).rg*0.4;
  vec3 Ns=normalize(N+vec3(rd.x,0.0,rd.y)*(1.0-wet*0.35)+vec3(n3.r-n3.g,0.0,n3.g-n3.b)*0.22*fd);
  vec3 alb=mix(vec3(0.17,0.175,0.125),vec3(0.31,0.31,0.22),n2.r*0.7+rh*0.35); alb*=0.75+0.5*n3.a; alb*=mix(1.0,0.72,wet); alb=mix(alb,vec3(0.17,0.22,0.12),smoothstep(0.55,0.75,n1.b+0.2*(n2.b-0.5))*0.55);
  // shells and grit
  float gr=texture(uNoise,p*2.3).a; alb=mix(alb,vec3(0.62,0.58,0.50),smoothstep(0.80,0.9,gr)*0.5*fd); alb*=1.0-0.5*smoothstep(0.22,0.12,gr)*fd;
  vec3 c=shade(vP,Ns,V,alb,0.7,0.25,0.75+0.25*rh);
  vec2 ts=toTS(p); float sm=ts.y-waterMid(ts.x),edge=min(waterHalf(ts.x,0.4,1.0)-sm,waterHalf(ts.x,0.4,-1.0)+sm);
  if(uUnder<0.5&&edge>0.0){
    vec3 Nw=normalize(vec3(wn.x*0.16,1.0,wn.y*0.16)); float F=0.03+0.97*pow(1.0-max(dot(Nw,V),0.0),4.0);
    vec3 r=min(envCol(vP,reflect(-V,Nw),2.0),vec3(0.95)); 
    float film=max(wet,smoothstep(7.0,0.5,edge));
    c=mix(c,c*vec3(0.62,0.86,0.86)+vec3(0.0,0.030,0.036),film*0.8);
    c=mix(c,r,film*clamp(F,0.0,0.85)); vec3 Hv=normalize(V+uSun); c+=SUNC*pow(max(dot(Nw,Hv),0.0),260.0)*1.2*film;
    // foam lace that the film carries, thick near the wall
    vec4 f=texture(uFoam,p*0.085+mv*0.7+(n2.rg-0.5)*0.12),f2=texture(uFoam,p*0.31-mv); float en=smoothstep(8.0,0.0,edge+3.0*(n2.r-0.5));
    float fm=smoothstep(0.62-en*0.55,1.0-en*0.35,f.r*0.75+f2.r*0.25+0.15*f.a)*(film*0.62+en*0.30);
    c=mix(c,mix(vec3(0.48,0.78,0.80),vec3(1.02),0.45+0.35*en)*(0.75+0.3*f2.b),clamp(fm,0.0,1.0)*0.85);
  }
  c=airFog(c,vP); gl_FragColor=vec4(c,1.0);
}` }));
  m.frustumCulled = false; scene.add(m); return m;
}
