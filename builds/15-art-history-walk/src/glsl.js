// GLSL that all styles share. Styles write colours as #rrggbb; hex() changes them to vec3 (sRGB, no tone curve).
import { NAMES } from './ids.js'; import { L, HW, SEA, GATE } from './layout.js';
export const hex = s => s.replace(/#([0-9a-fA-F]{6})\b/g, (_, h) => `vec3(${[0, 2, 4].map(i => (parseInt(h.slice(i, i + 2), 16) / 255).toFixed(4)).join(',')})`);
const f = x => Number.isInteger(x) ? x + '.' : '' + x;
export const HEAD = `precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DShadow;
${NAMES.map((n, i) => `const int ${n}=${i};`).join(' ')}
const float WL=${f(L)}, HW=${f(HW)}, SEAY=${f(SEA)}, GW=${f(GATE.w)}, GH=${f(GATE.h)}, PI=3.14159265;
uniform mat4 uVP,uSM,uDM; uniform vec3 uCam,uF,uR,uUp,uKey,uDog,uSun; uniform vec2 uRes; uniform vec3 uClip; uniform float uTime,uPx; uniform sampler2D uPath,uTex; uniform sampler2DShadow uShS,uShD;
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); } float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } vec2 h22(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); } float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float vn(vec2 p){ vec2 i=floor(p),a=p-i,u=a*a*(3.-2.*a); return mix(mix(h21(i),h21(i+vec2(1,0)),u.x),mix(h21(i+vec2(0,1)),h21(i+1.),u.x),u.y); }
float vn3(vec3 p){ vec3 i=floor(p),a=p-i,u=a*a*(3.-2.*a); vec2 e=vec2(0,1); return mix(mix(mix(h31(i),h31(i+e.yxx),u.x),mix(h31(i+e.xyx),h31(i+e.yyx),u.x),u.y),mix(mix(h31(i+e.xxy),h31(i+e.yxy),u.x),mix(h31(i+e.xyy),h31(i+1.),u.x),u.y),u.z); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*vn(p); p=p*2.03+vec2(7.3,-3.1); a*=.5; } return s; } float fbm3(vec3 p){ return .55*vn3(p)+.28*vn3(p*2.1+5.)+.17*vn3(p*4.3+11.); }
vec2 octE(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); vec2 p=n.xz; if(n.y<0.) p=(1.-abs(p.yx))*vec2(p.x<0.?-1.:1.,p.y<0.?-1.:1.); return p; } vec3 octD(vec2 e){ vec3 n=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y); if(n.y<0.) n.xz=(1.-abs(n.zx))*vec2(n.x<0.?-1.:1.,n.z<0.?-1.:1.); return normalize(n); }
// path map: x = signed distance from the centre line, y = position along it (metres)
vec2 pathAt(vec2 p){ if(p.y>-WL) return vec2(p.x-(p.y>0.?0.:-.75*(1.-cos(p.y/WL*PI*2.))),-p.y); return texture(uPath,(p-vec2(-30.,-70.))/vec2(60.,84.)).xy; }
float shBox(vec3 q){ return step(0.,min(min(q.x,q.y),min(1.-q.x,1.-q.y))); }
float shadow(vec3 P,vec3 N){ vec4 a=uSM*vec4(P+N*.06,1.); vec3 q=a.xyz*.5+.5; float s=1.; if(shBox(q)>.5){ s=0.; for(int i=0;i<4;i++) s+=.25*texture(uShS,vec3(q.xy+(vec2(i&1,i>>1)-.5)/2048.,q.z-.0006)); } a=uDM*vec4(P+N*.02,1.); q=a.xyz*.5+.5; if(shBox(q)>.5) s=min(s,texture(uShD,vec3(q.xy,q.z-.004))); return s; }
// 0 = shade, 1 = full light of the key lamp
float light(vec3 P,vec3 N){ float k=dot(N,uKey); return k<=0.?0.:smoothstep(0.,.25,k)*shadow(P,N)*(.55+.45*k); }
float ss(float a,float b,float x){ return smoothstep(a,b,x); } float sat(float x){ return clamp(x,0.,1.); } float lum(vec3 c){ return dot(c,vec3(.3,.59,.11)); } mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,s,-s,c); }
// anti-aliased line around 0 with half width w
#define AA(x) clamp((x)/max(fwidth(x),1e-5)+.5,0.,1.)
vec3 sway(vec3 P,int id){ if(id==GRASS||id==FLOWER||id==LEAF||id==PINE||id==CYP){ float a=id==GRASS||id==FLOWER?.030:.018; P.x+=a*sin(uTime*1.3+P.x*.7+P.z*.5)*(.6+.4*sin(uTime*.37+P.z*.2)); } return P; }
`;
