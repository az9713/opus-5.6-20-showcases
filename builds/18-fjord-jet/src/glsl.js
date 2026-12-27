// Shared shader code: uniforms, sky lookup, sun shadow, haze.
export const COMMON = `
precision highp float; precision highp int;
#define PI 3.14159265
uniform float uTime,uClip,uJetSun; uniform vec3 uCam,uSun; uniform vec2 uRes;
uniform sampler2D uNoise,uRock,uWN,uSky,uSh0,uSh1; uniform mat4 uShM0,uShM1;
const vec3 SUNC=vec3(1.0,0.76,0.52)*2.5;
float hash1(float n){ return fract(sin(n*127.1)*43758.5453); }
vec3 sky(vec3 d,float lod){ vec2 uv=vec2(atan(d.z,d.x)/(2.0*PI)+0.5,acos(clamp(d.y,-1.0,1.0))/PI); return textureLod(uSky,vec2(uv.x,1.0-uv.y),lod).rgb; }
float cmp(sampler2D s,vec2 uv,float z){ return step(z,textureLod(s,uv,0.0).r); }
float pcf(sampler2D s,vec3 c,float n){ vec2 q=c.xy*n-0.5,f=fract(q),b=(floor(q)+0.5)/n; float o=1.0/n,r=0.0;
  float a00=cmp(s,b+vec2(-o,-o),c.z),a10=cmp(s,b+vec2(0,-o),c.z),a20=cmp(s,b+vec2(o,-o),c.z),a30=cmp(s,b+vec2(2.0*o,-o),c.z);
  float a01=cmp(s,b+vec2(-o,0),c.z),a11=cmp(s,b,c.z),a21=cmp(s,b+vec2(o,0),c.z),a31=cmp(s,b+vec2(2.0*o,0),c.z);
  float a02=cmp(s,b+vec2(-o,o),c.z),a12=cmp(s,b+vec2(0,o),c.z),a22=cmp(s,b+vec2(o,o),c.z),a32=cmp(s,b+vec2(2.0*o,o),c.z);
  float a03=cmp(s,b+vec2(-o,2.0*o),c.z),a13=cmp(s,b+vec2(0,2.0*o),c.z),a23=cmp(s,b+vec2(o,2.0*o),c.z),a33=cmp(s,b+vec2(2.0*o,2.0*o),c.z);
  vec4 r0=vec4(a00,a01,a02,a03),r1=vec4(a10,a11,a12,a13),r2=vec4(a20,a21,a22,a23),r3=vec4(a30,a31,a32,a33);
  vec4 k=r0*(1.0-f.x)+r1+r2+r3*f.x; return (k.x*(1.0-f.y)+k.y+k.z+k.w*f.y)/9.0; }
float shadow0(vec3 P,vec3 N,float baked){ vec3 c=(uShM0*vec4(P+N*0.45+uSun*0.25,1.0)).xyz*0.5+0.5; vec2 e=abs(c.xy-0.5); float k=smoothstep(0.42,0.49,max(e.x,e.y)); if(k>=1.0) return baked; return mix(pcf(uSh0,vec3(c.xy,c.z-0.0004),2048.0),baked,k); }
vec3 hazeCol(vec3 d){ float s=max(dot(d,uSun),0.0); float h=clamp(d.y*2.0,0.0,1.0); return mix(vec3(0.62,0.50,0.70),vec3(0.50,0.50,0.80),h)*0.62+vec3(1.10,0.52,0.22)*(pow(s,5.0)*0.42+pow(s,24.0)*0.45); }
vec3 haze(vec3 c,vec3 P){ vec3 v=P-uCam; float L=length(v); vec3 d=v/max(L,0.01); float s=max(dot(d,uSun),0.0); float hy=exp(-max(min(P.y,uCam.y),0.0)/420.0);
  float f=1.0-exp(-L/4200.0*hy*(1.0+2.0*pow(s,5.0))); return mix(c,hazeCol(d),clamp(f,0.0,0.94)); }
vec3 ambient(vec3 N,vec3 P){ float u=N.y*0.5+0.5; vec3 g=mix(vec3(0.24,0.20,0.20),vec3(0.05,0.42,0.42),exp(-max(P.y,0.0)/22.0)*0.6); return mix(g*0.55,vec3(0.50,0.52,0.86),u)*0.52; }
`;
export const CLIP = `if(uClip>0.5&&vP.y<-0.05) discard;`;
export const FSQ_VS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0); }`;
