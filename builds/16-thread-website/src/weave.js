// section 4: twill weave, pitch from the slider. Section 6: knitted cloth.
import { ctx, COL } from './gl.js';
export const TILT = .10; // warp threads move this far right for each pixel down
const VS = `layout(location=0) in vec2 a; void main(){ gl_Position=vec4(a,0,1); }`;
const YARN = `
uniform vec2 uR; uniform float uD,uT; out vec4 o;
// one yarn: d across -1..1, l along in units of half widths. returns shade; three plies with fine fibre
vec2 yarn(float d,float l,float seed,float px){
  float h=sqrt(max(0.,1.-d*d)); float k=l*.30-asin(clamp(d,-1.,1.))*.36+seed*3.; float ply=abs(fract(k)-.5)*2.; 
  float a=1.-smoothstep(.25,.8,px*.5), b=1.-smoothstep(.1,.45,px);
  float s=mix(.68,mix(.60,1.,smoothstep(0.,.42,ply)),a); s*=mix(1.,.86+.28*vn(vec2(k*9.,d*3.+l*.4+seed*9.)),b);
  float hi=pow(h,5.)*smoothstep(.35,1.,ply)*a; return vec2(s*(.30+.78*h)*(1.-.22*d),hi);
}`;
const WEAVE = `
uniform float uP,uL,uE; uniform vec2 uA,uPtr; uniform vec3 uC[6]; uniform float uTilt; uniform float uDk;
vec2 warp(vec2 p){ float k=sin(PI*clamp(p.y/uR.y,0.,1.)); float s=max(uR.y,620.);
  float dx=(.095*sin(p.y/s*5.2+.5)-.0455+.05*sin(p.x/s*3.1+p.y/s*2.+uT*.12))*s*k;
  float dy=(.085*sin(p.x/s*3.3+.8+uT*.10)+.055*sin(p.x/s*6.1-p.y/s*2.2))*s;
  vec2 d=p-uPtr; float g=exp(-dot(d,d)/16000.)*uE; return vec2(p.x-uA.x+uTilt*(p.y)*-1.+dx,p.y+dy-.26*(p.x-uA.x))-d*g*.30; }
void main(){
  vec2 p=vec2(gl_FragCoord.x,uR.y*uD-gl_FragCoord.y)/uD; vec2 q=warp(p); float P=uP, Q=uP*.60;
  vec2 g=vec2(q.x/P,q.y/Q); float px=1./(uD*P*.3);
  float bestT=-9.,shade=0.,hi=0.,occ=1.; vec3 col=vec3(0);
  vec2 cw=vec2(-9.),cf=vec2(-9.); float dw=9.,df=9.,iw=0.,jf=0.; 
  float ww=mix(.27,.36,1.-uL), wf=mix(.37,.49,1.-uL);
  for(int k=-1;k<=1;k++){ float i=floor(g.x+.5)+float(k); float c=i+uL*.34*(vn(vec2(g.y*.33,i*3.7))-.5)*2.*(abs(i)<.5?.3:1.); float d=(g.x-c)/(ww*(abs(i)<.5?1.08:1.)); if(abs(d)<abs(dw)){dw=d;iw=i;} }
  for(int k=-1;k<=1;k++){ float j=floor(g.y+.5)+float(k); float c=j+uL*.36*(vn(vec2(g.x*.30,j*5.1+40.))-.5)*2.; float d=(g.y-c)/wf; if(abs(d)<abs(df)){df=d;jf=j;} }
  // 2/2 twill: height of the weft at a position along it
  #define UP(i,j) (mod((i)+(j),4.)<1.5?1.:-1.)
  float gx=g.x,i0=floor(gx),fx=fract(gx); float zf=mix(UP(i0,jf),UP(i0+1.,jf),smoothstep(.22,.78,fx));
  float j0=floor(g.y),fy=fract(g.y); float zw=-mix(UP(iw,j0),UP(iw,j0+1.),smoothstep(.22,.78,fy));
  bool hw=abs(dw)<1., hf=abs(df)<1.; 
  float r;vec2 y; vec3 bg=uC[5]*.35;
  if(hf&&(!hw||zf>zw)){ r=h2(vec2(jf,3.)); y=yarn(df,g.x*P/(wf*Q),r,px); col=r>.72?uC[2]:r>.30?uC[1]:uC[0]; col*=.80+.35*h2(vec2(jf,9.)); shade=y.x*mix(.55,1.10,smoothstep(-1.,.7,zf)); hi=y.y*smoothstep(-.2,1.,zf);
    float od=max(0.,abs(dw)-1.)*ww; if(zw>zf) shade*=mix(.45,1.,smoothstep(0.,.30,od)); }
  else if(hw){ r=h2(vec2(iw,17.)); y=yarn(dw,g.y*Q/(ww*P),r,px); bool acc=mod(iw,14.)<.5; col=acc?uC[4]:r>.45?uC[3]:uC[5]; col*=.82+.36*h2(vec2(iw,5.)); if(acc) col=uC[4]*1.1; shade=y.x*mix(.50,1.05,smoothstep(-1.,.7,zw)); hi=y.y*smoothstep(-.2,1.,zw);
    float od=max(0.,abs(df)-1.)*wf; if(zf>zw) shade*=mix(.45,1.,smoothstep(0.,.30,od)); }
  else { col=bg; shade=.5*smoothstep(0.,.5,min((abs(dw)-1.)*ww,(abs(df)-1.)*wf)); hi=0.; }
  vec3 c=col*shade*1.30+hi*(col*.55+.10);
  // broad light, upper right; dark side for the headline
  vec2 v=p/uR; c*=.70+.55*vn(p/uR.y*2.3+3.)+.12*sin(q.x/uR.y*5.+q.y/uR.y*3.);
  float m=uR.x<700.?smoothstep(.62,.46,v.y):smoothstep(.90,.60,v.x)*smoothstep(.98,.55,v.y); c=mix(c,min(c*vec3(.24,.31,.27),vec3(.20,.33,.25)),m*uDk);
  o=vec4(pow(max(c,0.),vec3(.92)),1);
}`;
const KNIT = `
uniform vec2 uCell; uniform float uN; uniform vec3 uC[6]; uniform vec2 uPtr; uniform float uE; uniform vec3 uBg;
vec3 yc(vec2 id,vec2 nn){ // chart: many lines come together to one
  float y=id.y, x=abs(id.x+.5-uN*.0); float r=mod(y,24.); 
  float k=floor(mod(y,12.)); float m=mod(id.x+ (k<6.?k:11.-k),10.);
  vec3 a=uC[0]; if(y<uN) return a; if(mod(floor(y/12.),2.)<.5){ if(m<3.) a=uC[1]; else if(mod(m+5.,10.)<2.) a=uC[2]; } else { float mm=mod(id.x-(k<6.?k:11.-k),10.); if(mm<3.) a=uC[3]; else if(mod(mm+5.,10.)<2.) a=uC[4]; }
  if(k>10.5||k<.5) a=mix(a,uC[5],.85); return a; }
void main(){
  vec2 p=vec2(gl_FragCoord.x,uR.y*uD-gl_FragCoord.y)/uD; vec2 d0=p-uPtr; p-=d0*exp(-dot(d0,d0)/14000.)*uE*.28;
  p+=vec2(sin(p.y*.006+1.)*7.+sin(p.y*.017)*2.,sin(p.x*.005)*9.+sin(p.x*.013+2.)*3.);
  float best=-9.; vec3 c=uC[5]*vec3(.80,.52,.62)*.80; float px=1./(uD*uCell.x*.27);
  // each stitch is a V of two slanted yarns; rows overlap, so test three rows
  for(int r=-1;r<=1;r++){ vec2 g=p/uCell; float row=floor(g.y)+float(r), cl=floor(g.x); vec2 f=vec2(fract(g.x),g.y-row);
    float s=f.x<.5?-1.:1.; float ax=abs(f.x-.5); // 0 centre .. .5 edge
    vec2 a=vec2(ax,f.y); // leg runs from the outer top to the centre bottom
    vec2 A=vec2(.385,.02)*uCell,B=vec2(.075,1.12)*uCell,P=a*uCell,ba=B-A,pa=P-A; float L=length(ba),l=dot(pa,ba)/(L*L),lc=clamp(l,0.,1.); vec2 e0=pa-ba*lc; float perp=(pa.x*ba.y-pa.y*ba.x)/L;
    float w=uCell.x*.232*mix(1.,.80,lc), rd=length(e0)/w, dd=clamp(perp/w,-1.,1.); if(rd<1.){ dd=sign(dd)*max(abs(dd),rd); float z=float(r)+sqrt(1.-dd*dd)*.3; 
      if(z>best){ best=z; float seed=h2(vec2(cl,row)); vec2 y=yarn(dd*s,l*4.6*s,seed,px); vec3 k=yc(vec2(cl,row),g); float e=mix(.60,1.,smoothstep(1.05,.50,l)); c=k*(.95+.10*seed)*mix(vec3(.66,.46,.55),vec3(1.03),clamp((.28+y.x*1.05)*e,0.,1.))+y.y*(k*.12+.02)*e; } } }
  c*=.86+.26*vn(p/uR.y*2.6);
  o=vec4(pow(max(c,0.),vec3(.88)),1);
}`;
const cols = a => { const f = new Float32Array(18); a.forEach((c, i) => f.set(COL[c] || c, i * 3)); return f; };
export function weave(canvas) {
  const G = ctx(canvas, { antialias: false, depth: false }); if (!G) return null; const P = G.prog(VS, YARN + WEAVE), C = cols([[.42, .72, .25], [.62, .84, .30], [.86, .92, .58], [.05, .50, .27], [.97, .33, .25], [.03, .33, .20]]); let e = 0;
  return { G, draw({ w, h, t, tight, ax, ptr, dt, still }) {
    e += ((ptr.on && !still ? 1 : 0) - e) * (1 - Math.exp(-dt * 5)); const s = w < 700 ? .72 : Math.max(.8, Math.min(h / 800, w / 1200, 1.7)); G.begin([0, 0, 0, 1]);
    G.full(P, { uR: [w, h], uD: G.canvas.width / w, uT: t, uP: s * (66 * Math.pow(17 / 66, tight)), uL: 1 - tight, uA: [ax, 0], uTilt: TILT, uPtr: [ptr.x, ptr.y], uE: e, uC: C, uDk: 1 });
  } };
}

export function knit(canvas) {
  const G = ctx(canvas, { antialias: false, depth: false }); if (!G) return null; const P = G.prog(VS, YARN + KNIT), C = cols([[.985, .72, .84], 'coral', [.99, .95, .90], 'amber', [.20, .55, .36], [.99, .95, .90]]); let e = 0;
  return { G, draw({ w, h, t, ptr, dt, still }) { e += ((ptr.on && !still ? 1 : 0) - e) * (1 - Math.exp(-dt * 5)); const c = w < 700 ? 22 : Math.max(36, Math.min(h / 19, 62)); G.begin([0, 0, 0, 1]); G.full(P, { uR: [w, h], uD: G.canvas.width / w, uT: t, uCell: [c, c * .78], uN: w < 700 ? 1e3 : Math.ceil(h * .50 / (c * .78)), uPtr: [ptr.x, ptr.y], uE: e, uC: C }); } };
}
