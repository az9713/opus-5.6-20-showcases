import * as T from 'three';
import { FSQ_VS } from './glsl.js';
// Tiled noise, rock, water normals and the sky, all drawn once on the GPU.
const PN = `
precision highp float; varying vec2 vUv;
vec2 h2(vec2 p){ p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))); return fract(sin(p)*43758.5453); }
float gn(vec2 p,vec2 per){ vec2 i=floor(p),f=p-i; vec2 u=f*f*f*(f*(f*6.0-15.0)+10.0);
 #define G(o) dot(normalize(h2(mod(i+o,per))-0.5+1e-4),f-o)
 return mix(mix(G(vec2(0,0)),G(vec2(1,0)),u.x),mix(G(vec2(0,1)),G(vec2(1,1)),u.x),u.y)*1.41; }
float fb(vec2 p,vec2 per,int o){ float s=0.0,a=0.5; for(int i=0;i<o;i++){ s+=a*gn(p+float(i)*3.0,per); p*=2.0; per*=2.0; a*=0.5; } return s; }
vec3 wo(vec2 p,vec2 per){ vec2 i=floor(p),f=p-i; float a=9.0,b=9.0,id=0.0; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 o=vec2(x,y),h=h2(mod(i+o,per)); vec2 r=o+0.12+0.76*h-f; float d=dot(r,r); if(d<a){ b=a; a=d; id=h.x; } else if(d<b) b=d; } return vec3(sqrt(a),sqrt(b),id); }
`;
export function bake(r, U) {
  const scene = new T.Scene(), cam = new T.Camera(), q = new T.Mesh(new T.PlaneGeometry(2, 2)); q.frustumCulled = false; scene.add(q);
  const draw = (fs, w, h, uniforms = {}, type = T.HalfFloatType, mips = true) => { const t = new T.WebGLRenderTarget(w, h, { type, generateMipmaps: mips, minFilter: mips ? T.LinearMipmapLinearFilter : T.LinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, depthBuffer: false, anisotropy: mips ? 8 : 1 }); q.material = new T.ShaderMaterial({ vertexShader: FSQ_VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false }); r.setRenderTarget(t); r.render(scene, cam); r.setRenderTarget(null); return t.texture; };
  U.uNoise.value = draw(PN + `void main(){ vec2 p=vUv*8.0; float a=fb(p,vec2(8),6),b=fb(p+31.0,vec2(8),5); vec3 w=wo(vUv*10.0+vec2(a,b)*0.5,vec2(10)); float rd=1.0-abs(fb(p*1.0+13.0,vec2(8),5))*2.6; gl_FragColor=vec4(a*0.75+0.5,b*0.75+0.5,w.x,clamp(rd,0.0,1.0)); }`, 1024, 1024);
  const rh = draw(PN + `void main(){ vec2 w=vec2(fb(vUv*4.0,vec2(4),4),fb(vUv*4.0+9.0,vec2(4),4));
    vec2 p=vUv*vec2(9.0,4.0)+w*vec2(0.55,0.9); vec3 c=wo(p,vec2(9,4)); float e=smoothstep(0.0,0.20,c.y-c.x);
    vec3 c2=wo(vUv*vec2(22.0,11.0)+w*1.6,vec2(22,11)); float e2=smoothstep(0.0,0.24,c2.y-c2.x);
    float h=c.z*0.42+e*0.34+(c2.z*0.16+e2*0.12)+fb(vUv*16.0,vec2(16),5)*0.20; gl_FragColor=vec4(h,e*0.6+e2*0.4,c.z,1.0); }`, 1024, 1024);
  U.uRock.value = draw(`precision highp float; varying vec2 vUv; uniform sampler2D t; void main(){ float e=1.0/1024.0; float a=texture2D(t,vUv-vec2(e,0)).r,b=texture2D(t,vUv+vec2(e,0)).r,c=texture2D(t,vUv-vec2(0,e)).r,d=texture2D(t,vUv+vec2(0,e)).r; vec4 h=texture2D(t,vUv); gl_FragColor=vec4((a-b)*14.0,(c-d)*14.0,h.r,h.g); }`, 1024, 1024, { t: { value: rh } });
  const wh = draw(PN + `void main(){ vec2 w=vec2(gn(vUv*5.0,vec2(5)),gn(vUv*5.0+7.0,vec2(5)))*0.35; float a=0.0; a+=gn(vUv*vec2(9,14)+w,vec2(9,14))*0.5; a+=(1.0-abs(gn(vUv*vec2(17,26)+w*2.0+3.0,vec2(17,26))))*0.24; a+=gn(vUv*vec2(41,58)+w*3.0,vec2(41,58))*0.12; a+=gn(vUv*vec2(90,120)+w*4.0,vec2(90,120))*0.05; gl_FragColor=vec4(a,0,0,1); }`, 1024, 1024);
  U.uWN.value = draw(`precision highp float; varying vec2 vUv; uniform sampler2D t; void main(){ float e=1.0/1024.0; float a=texture2D(t,vUv-vec2(e,0)).r,b=texture2D(t,vUv+vec2(e,0)).r,c=texture2D(t,vUv-vec2(0,e)).r,d=texture2D(t,vUv+vec2(0,e)).r; gl_FragColor=vec4((a-b)*24.0,(c-d)*24.0,texture2D(t,vUv).r,1.0); }`, 1024, 1024, { t: { value: wh } });
  U.uSky.value = draw(PN + `uniform vec3 uSun; uniform sampler2D uNoise;
    void main(){ float th=(vUv.x-0.5)*6.2831853,ph=(1.0-vUv.y)*3.14159265; vec3 d=vec3(cos(th)*sin(ph),cos(ph),sin(th)*sin(ph)); float s=max(dot(d,uSun),0.0),y=max(d.y,0.0);
      vec3 c=mix(vec3(0.86,0.66,0.74),vec3(0.42,0.44,0.80),pow(smoothstep(0.0,0.55,y),0.8)); c=mix(c,vec3(0.24,0.30,0.66),smoothstep(0.4,1.0,y));
      vec3 warm=vec3(1.5,0.86,0.42); c+=warm*(pow(s,6.0)*0.55+pow(s,40.0)*0.9);
      vec2 u=d.xz/(y+0.16); float cv=0.0;
      vec2 wp=(texture2D(uNoise,u*0.05).rg-0.5)*0.5; float n=texture2D(uNoise,u*0.075+wp*0.35).r*0.62+texture2D(uNoise,u*0.21+wp*0.6+0.3).g*0.28+texture2D(uNoise,u*0.63+0.7).r*0.10;
      vec2 su=normalize(uSun.xz)*0.045; float n2=texture2D(uNoise,(u+su*7.0)*0.075+wp*0.35).r*0.62+texture2D(uNoise,(u+su*7.0)*0.21+wp*0.6+0.3).g*0.28+0.05;
      cv=smoothstep(0.47,0.62,n)*smoothstep(-0.01,0.10,d.y); float lit=clamp(0.62+(n-n2)*3.2,0.0,1.0);
      vec3 cc=mix(vec3(0.52,0.44,0.62),vec3(1.22,1.02,0.98),lit); cc+=warm*pow(s,5.0)*0.75; c=mix(c,cc,cv*0.86);
      c+=vec3(1.0,0.85,0.6)*28.0*smoothstep(0.99955,0.9998,dot(d,uSun))*(1.0-cv*0.6);
      if(d.y<0.0) c=mix(c,vec3(0.10,0.42,0.44),smoothstep(0.0,-0.12,d.y));
      c*=0.80; gl_FragColor=vec4(c,1.0); }`, 2048, 1024, { uSun: U.uSun, uNoise: U.uNoise });
}
