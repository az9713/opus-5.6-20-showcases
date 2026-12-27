export const HEAD = `precision highp float; precision highp int; precision highp sampler3D; precision highp sampler2DArray; precision highp samplerCube;
#define PI 3.14159265
`;
export const FSQ = `in vec3 position; out vec2 vUv; void main(){ vUv=position.xy*0.5+0.5; gl_Position=vec4(position.xy,0.0,1.0); }`;
// Integer hash noise. planet.js has the same formula in JavaScript, so that the ship collides with the ground that you see.
// uI is always 1. It stops the Windows shader compiler from unrolling the loops (compile time 55 s -> a few s).
export const NOISE = `
uniform int uI;
uint hs(ivec3 p){ uint h=uint(p.x)*0x8da6b343u^uint(p.y)*0xd8163841u^uint(p.z)*0xcb1ab31fu; h^=h>>13; h*=0x5bd1e995u; h^=h>>15; return h; }
float gr(ivec3 c,vec3 f){ uint h=hs(c)&15u; float u=h<8u?f.x:f.y, v=h<4u?f.y:(h==12u||h==14u?f.x:f.z); return ((h&1u)==0u?u:-u)+((h&2u)==0u?v:-v); }
float n3(vec3 p){ vec3 b=floor(p),f=p-b; ivec3 i=ivec3(b); vec3 u=f*f*f*(f*(f*6.0-15.0)+10.0); const ivec2 e=ivec2(0,1); const vec2 g=vec2(0,1);
 return mix(mix(mix(gr(i,f),gr(i+e.yxx,f-g.yxx),u.x),mix(gr(i+e.xyx,f-g.xyx),gr(i+e.yyx,f-g.yyx),u.x),u.y),mix(mix(gr(i+e.xxy,f-g.xxy),gr(i+e.yxy,f-g.yxy),u.x),mix(gr(i+e.xyy,f-g.xyy),gr(i+e.yyy,f-g.yyy),u.x),u.y),u.z); }
vec3 h3(ivec3 c){ uint h=hs(c); return vec3(uvec3(h,h*0x9E3779B1u,h*0x85EBCA6Bu)>>12u)/1048575.0; }
float fbm(vec3 p,int o){ float s=0.0,a=0.5; for(int i=0;i<o*uI;i++){ s+=a*n3(p); p=p*2.03+vec3(7.1,3.7,1.3); a*=0.5; } return s; }
`;
export const DITHER = `float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }
`;
