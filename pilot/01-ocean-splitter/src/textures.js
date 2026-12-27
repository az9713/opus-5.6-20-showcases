import * as T from 'three';
import { FSQ_VS } from './glsl.js';
// Every texture is computed once on the GPU at start.
const TILE = `
precision highp float; varying vec2 vUv;
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*0.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ return vec2(h2(p),h2(p+71.7)); }
float vn(vec2 p,vec2 per){ vec2 i=floor(p),f=fract(p); f=f*f*f*(f*(f*6.0-15.0)+10.0);
 return mix(mix(h2(mod(i,per)),h2(mod(i+vec2(1,0),per)),f.x),mix(h2(mod(i+vec2(0,1),per)),h2(mod(i+vec2(1,1),per)),f.x),f.y); }
float gn(vec2 p,vec2 per){ vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.0-15.0)+10.0); float r[4];
 for(int k=0;k<4;k++){ vec2 o=vec2(k&1,k>>1); float a=h2(mod(i+o,per))*6.2831; r[k]=dot(vec2(cos(a),sin(a)),f-o); }
 return mix(mix(r[0],r[1],u.x),mix(r[2],r[3],u.x),u.y)*0.7+0.5; }
float fbm(vec2 p,vec2 per,int n){ float a=0.5,s=0.0,w=0.0; for(int i=0;i<n;i++){ s+=a*gn(p,per); w+=a; a*=0.5; p=p*2.0+per*0.0; per*=2.0; p+=vec2(3.0,7.0); } return s/w; }
float ridge(vec2 p,vec2 per,int n){ float a=0.5,s=0.0,w=0.0; for(int i=0;i<n;i++){ s+=a*(1.0-abs(gn(p,per)*2.0-1.0)*1.6); w+=a; a*=0.5; p=p*2.0+vec2(3.0,7.0); per*=2.0; } return s/w; }
vec2 wor(vec2 p,vec2 per){ vec2 i=floor(p),f=fract(p); float a=9.0,b=9.0; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 o=vec2(x,y); vec2 c=o+h22(mod(i+o,per))-f; float d=dot(c,c); if(d<a){b=a;a=d;}else if(d<b)b=d; } return sqrt(vec2(a,b)); }
`;
const BAKES = {
  uNoise: [512, `gl_FragColor=vec4(fbm(vUv*4.0,vec2(4),7),fbm(vUv*4.0+0.0,vec2(4),6)*0.0+fbm(vUv*8.0+vec2(2.0),vec2(8),6),ridge(vUv*5.0,vec2(5),6),vn(vUv*128.0,vec2(128))*0.6+vn(vUv*256.0,vec2(256))*0.4);`],
  uFoam: [1024, `
    vec2 w=vec2(fbm(vUv*6.0,vec2(6),5),fbm(vUv*6.0+vec2(3.0),vec2(6),5))-0.5; vec2 u=vUv+w*0.09;
    vec2 a=wor(u*9.0,vec2(9)),b=wor(u*21.0,vec2(21)),c=wor(u*48.0,vec2(48));
    float lace=max(max(1.0-smoothstep(0.02,0.30,a.y-a.x),0.85*(1.0-smoothstep(0.02,0.34,b.y-b.x))),0.6*(1.0-smoothstep(0.03,0.4,c.y-c.x)));
    float den=fbm(vUv*5.0+vec2(1.0),vec2(5),6);
    lace*=smoothstep(0.30,0.62,den);
    float bub=1.0-smoothstep(0.1,0.55,c.x); bub=max(bub,0.8*(1.0-smoothstep(0.1,0.5,wor(u*90.0,vec2(90)).x)));
    float bil=1.0-abs(fbm(vUv*8.0,vec2(8),7)*2.0-1.0)*2.4;
    gl_FragColor=vec4(lace,bub,clamp(bil,0.0,1.0),den);`],
  uStreak: [1024, `
    float wx=(fbm(vec2(vUv.x*8.0,vUv.y*3.0),vec2(8,3),4)-0.5);
    vec2 u=vec2(vUv.x+wx*0.035,vUv.y);
    float fine=fbm(vec2(u.x*70.0,u.y*3.0),vec2(70,3),4);
    float broad=fbm(vec2(u.x*16.0,u.y*2.0),vec2(16,2),5);
    float str=ridge(vec2(u.x*26.0,u.y*3.0),vec2(26,3),4);
    float drops=1.0-smoothstep(0.04,0.42,wor(vec2(u.x*44.0,u.y*7.0),vec2(44,7)).x);
    gl_FragColor=vec4(fine,broad,str,drops);`],
  uWNh: [512, `
    float a=ridge(vUv*4.0+(fbm(vUv*4.0,vec2(4),4)-0.5)*0.9,vec2(4),5); float b=fbm(vUv*7.0,vec2(7),6);
    gl_FragColor=vec4(a*0.6+b*0.6,b,0.0,1.0);`],
};
const SKY = `
varying vec2 vUv; uniform vec3 uSun; precision highp float;
float h3(vec3 p){ p=fract(p*0.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fb(vec3 p){ float a=0.5,s=0.0; for(int i=0;i<7;i++){ s+=a*n3(p); a*=0.5; p=p*2.03+vec3(1.7,9.2,3.1); } return s; }
void main(){
  float th=vUv.y*3.14159265,ph=(vUv.x-0.5)*6.2831853; vec3 d=vec3(sin(ph)*sin(th),cos(th),-cos(ph)*sin(th));
  float c=max(dot(d,uSun),0.0);
  vec3 q=d*vec3(1.0,1.9,1.0)/(0.55+0.45*max(d.y,0.0));
  float w=fb(q*1.7+4.0); float n=fb(q*2.5+w*1.7+vec3(2.0,0.0,5.0)); float n2=fb((q+uSun*0.10)*2.5+w*1.7+vec3(2.0,0.0,5.0));
  float cov=smoothstep(0.40,0.56,n); float lit=clamp((n-n2)*6.0+0.5,0.0,1.0);
  float wisps=smoothstep(0.35,0.75,fb(q*vec3(3.0,8.0,3.0)+w*2.0+9.0));
  vec3 blue=mix(vec3(0.30,0.34,0.68),vec3(0.10,0.17,0.52),clamp(d.y*1.3,0.0,1.0));
  blue=mix(blue,vec3(0.85,0.78,0.74),pow(c,8.0)*0.6+wisps*0.25);
  vec3 cl=mix(vec3(0.33,0.31,0.52),vec3(0.98,0.88,0.77),lit);
  vec3 col=mix(blue,cl,cov);
  col=mix(col,vec3(0.86,0.80,0.80),exp(-max(d.y,0.0)*8.0)*0.6);
  col+=vec3(1.0,0.88,0.66)*(pow(c,12.0)*0.20+pow(c,120.0)*0.9+smoothstep(0.99915,0.9996,c)*30.0);
  if(d.y<0.0) col=mix(col,vec3(0.10,0.40,0.45),smoothstep(0.0,-0.08,d.y));
  gl_FragColor=vec4(col,1.0);
}`;
export function bakeTextures(r, U) {
  const scene = new T.Scene(), cam = new T.Camera(), quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quad.frustumCulled = false; scene.add(quad);
  const run = (frag, w, h, type, uniforms = {}, wrapT = T.RepeatWrapping) => {
    const rt = new T.WebGLRenderTarget(w, h, { type, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT, depthBuffer: false, anisotropy: 8 });
    quad.material = new T.ShaderMaterial({ vertexShader: FSQ_VS, fragmentShader: frag, uniforms, depthTest: false });
    r.setRenderTarget(rt); r.render(scene, cam); quad.material.dispose(); return rt.texture;
  };
  const out = {};
  for (const [k, [s, code]] of Object.entries(BAKES)) out[k] = run(TILE + `void main(){${code}}`, s, s, k === 'uWNh' ? T.HalfFloatType : T.UnsignedByteType);
  U.uNoise.value = out.uNoise; U.uFoam.value = out.uFoam; U.uStreak.value = out.uStreak;
  U.uWN.value = run(`varying vec2 vUv; uniform sampler2D h; void main(){ float e=1.0/512.0; float a=texture2D(h,vUv).r;
    gl_FragColor=vec4((texture2D(h,vUv+vec2(e,0)).r-texture2D(h,vUv-vec2(e,0)).r)*16.0,(texture2D(h,vUv+vec2(0,e)).r-texture2D(h,vUv-vec2(0,e)).r)*16.0,a,texture2D(h,vUv).g); }`, 512, 512, T.HalfFloatType, { h: { value: out.uWNh } });
  U.uSky.value = run(SKY, 2048, 1024, T.HalfFloatType, { uSun: U.uSun }, T.ClampToEdgeWrapping);
  r.setRenderTarget(null);
}
