// Shared shader code: noise, sky, fog, front of each period, light.
export const COMMON = `
precision highp float; precision highp int; precision highp sampler3D;
#define PI 3.14159265
uniform float uT,uU,uCamX,uD,uSeed,uPass,uFogD,uFogH,uHalo,uDisc,uDiscI,uStar,uCloud,uWind,uGap;
uniform vec3 uEye,uSun,uL,uSunC,uZen,uHor,uGlow,uAmbT,uAmbB,uCloudC; uniform float uXb[14];
uniform vec4 uPL[5]; uniform vec2 uEarth; uniform vec3 uPC[5]; uniform sampler3D uN3; uniform sampler2D uSh; uniform mat4 uShM; uniform vec2 uRes;
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float n3(vec3 p){ return textureLod(uN3,p/32.,0.).r; }                      // 0..1, one feature per unit
float fbm(vec3 p){ return n3(p)*.5+n3(p*2.03+7.1)*.25+n3(p*4.1+3.7)*.125+n3(p*8.3+1.9)*.0625+.03; }
float fbm3(vec3 p){ return n3(p)*.57+n3(p*2.03+7.1)*.29+n3(p*4.1+3.7)*.14; }
float ign(){ return fract(fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))+uSeed); }
float qx(vec3 p){ return uCamX+(p.x-uCamX)*uD/max(uD-p.z,.5); }                  // x on the plane of the figure, same screen position
float per(float q){ float u=0.; for(int i=0;i<13;i++) if(q>=uXb[i]) u=float(i)+(q-uXb[i])/(uXb[i+1]-uXb[i]); return q<uXb[0]?(q-uXb[0])/(uXb[1]-uXb[0]):u; }
float hgt(vec2 p,float flatK){ float a=smoothstep(.55,3.,abs(p.y)); float far=smoothstep(6.,45.,-p.y);
  return flatK*(a*(.10*sin(p.x*.83+p.y*.9)+.08*sin(p.x*.37-p.y*.61+1.7)+.03*sin(p.x*2.1+p.y*1.7+.6))+far*(.5*sin(p.x*.11+p.y*.07+2.)+.35*sin(p.x*.23-p.y*.05))); }
uniform float uFK[14],uMirY;
float fk(float u){ float i=clamp(floor(u),0.,12.); int k=int(i); return mix(uFK[k],uFK[min(k+1,13)],smoothstep(.75,1.,u-i)); }
float river(float u,float z){ return smoothstep(6.05,6.4,u)*(1.-smoothstep(8.75,9.05,u))*smoothstep(-8.,-9.6,z)*(1.-smoothstep(-24.,-30.,z)); }
float gh(vec2 p){ return hgt(p,fk(per(qx(vec3(p.x,0.,p.y))))); }
vec3 skyBase(vec3 d,float lo){ float y=max(d.y,lo); float h=1.-exp(-max(y,0.)*uGap); vec3 c=mix(uHor,uZen,h); float s=max(dot(normalize(vec3(d.x,y,d.z)),uSun),0.); float an=acos(min(s,1.));
  c+=uGlow*(exp(-an*an*22.)*.55+exp(-an*8.)*.75)*uHalo; return c; }
vec3 sky(vec3 d){ vec3 c=skyBase(d,-.02); float y=d.y;
  if(uCloud>.01){ vec2 k=d.xz/max(y+.09,.03); vec3 cp=vec3(k.x*2.6+uCamX*.05,k.y*1.1,uT*.05); float f=fbm(cp+fbm3(cp*.7)*1.5); f=smoothstep(.62-.25*uCloud,.92-.2*uCloud,f)*smoothstep(-.01,.07,y); float s=max(dot(d,uSun),0.); vec3 cc=uCloudC*(.55+.45*n3(cp*3.))+uGlow*pow(s,40.)*.8*uHalo; c=mix(c,cc,f*min(1.,uCloud*1.2)); }
  if(uStar>.01){ vec2 g=vec2(atan(d.x,-d.z),d.y)*190.; vec2 id=floor(g),f=fract(g)-.5; vec2 r=h22(id); float m=h21(id+17.); vec2 o=(r-.5)*.7; float b=pow(m,22.)*3.2+step(.86,m)*.10; float tw=.8+.2*sin(uT*3.+m*90.); c+=uStar*b*tw*exp(-dot(f-o,f-o)*60.)*mix(vec3(.7,.8,1.),vec3(1.,.85,.7),r.x)*smoothstep(-.02,.12,y); }
  float an=acos(clamp(dot(d,uSun),-1.,1.));
  if(uEarth.x>.001){ vec2 a=d.xy/-d.z; vec2 cc=vec2(.05,uEarth.y-1.6); vec2 e=a-cc; float r=length(e),k=(r-1.6)*uD; float sunk=pow(max(dot(normalize(e),normalize(uSun.xy/-uSun.z-cc)),0.),60.); vec3 at=vec3(.10,.36,1.)*exp(-max(k,0.)*3.2)*(.55+1.6*sunk)+vec3(.55,.80,1.)*exp(-max(k,0.)*14.)*(.6+2.2*sunk)+uGlow*exp(-max(k,0.)*7.)*pow(sunk,14.)*.9;
    if(k<0.){ float dp=-k; vec2 g=vec2(e.x*uD*1.0+uCamX*.10,dp*dp*.10+dp*2.6); vec3 q=vec3(g.x*.9,g.y*1.5,2.); float cl=smoothstep(.46,.78,fbm(q*1.3+fbm3(q*2.)*1.4)); float ld=smoothstep(.52,.58,fbm3(vec3(g*.45,8.))); vec3 sf=mix(vec3(.012,.05,.16),vec3(.05,.075,.05),ld); sf=mix(sf,vec3(.50,.60,.75),cl*.75); float day=.20+1.2*sunk*exp(-dp*.9)+.35*exp(-dp*1.5); sf*=day; float ct=ld*(1.-cl)*pow(n3(vec3(g*34.,1.)),9.)*smoothstep(.45,.7,n3(vec3(g*3.,4.)))*(1.-smoothstep(.0,.5,sunk*exp(-dp)))*2.2; sf+=vec3(1.,.62,.25)*ct; at=sf+vec3(.16,.42,1.)*exp(-dp*2.6)*(.45+1.6*sunk)+vec3(.6,.85,1.)*exp(-dp*18.)*(.4+1.5*sunk); c=mix(c,at,uEarth.x); an=9.; }
    else c+=at*uEarth.x; }
  c+=uDiscI*uGlow*smoothstep(uDisc,uDisc*.93,an); return c; }
vec3 fogged(vec3 c,vec3 P){ vec3 v=P-uEye; float z=max(-P.z-.3,0.); vec3 d=normalize(v); float hy=mix(1.,exp(-max(P.y,0.)/uFogH),.75); float f=1.-exp(-z*uFogD*hy); f=1.-(1.-f)*(1.-min(uFogD*.35,.05)); return mix(c,skyBase(d,.012),f); }
float shadow(vec3 P,vec3 N){ vec4 c=uShM*vec4(P+N*.03+uL*.03,1.); vec3 s=c.xyz*.5+.5; if(any(lessThan(s,vec3(0.)))||any(greaterThan(s,vec3(1.)))) return 1.; float a=ign()*6.283; vec2 o=vec2(cos(a),sin(a))*1.1/2048.; return step(s.z-.0012,textureLod(uSh,s.xy+o,0.).r); }
vec3 lit(vec3 P,vec3 N,vec3 alb,float gloss,float trans,float sh){ vec3 V=normalize(uEye-P); float nl=dot(N,uL); vec3 am=mix(uAmbB,uAmbT,N.y*.5+.5); vec3 c=alb*(am+uSunC*max(nl,0.)*sh);
  float th=pow(max(dot(-V,uSun),0.),6.); c+=alb*uSunC*trans*sh*(.25+.9*th)*(.4+.6*max(-nl,0.)+.3);
  vec3 H=normalize(uL+V); float nh=max(dot(N,H),0.),nv=max(dot(N,V),0.); float e=mix(12.,220.,gloss*gloss); float F=.04+.96*pow(1.-max(dot(V,H),0.),5.); c+=uSunC*sh*step(0.,nl)*pow(nh,e)*(e+8.)*.04*F*(.25+gloss)*smoothstep(0.,.25,nl+.05);
  c+=uSunC*sh*pow(1.-nv,4.)*max(nl+.25,0.)*.35*(.3+alb);
  c+=mix(uAmbB,uAmbT,reflect(-V,N).y*.5+.5)*pow(1.-nv,5.)*gloss*.8;
  for(int i=0;i<5;i++){ if(uPL[i].w<=0.) continue; vec3 l=uPL[i].xyz-P; float d2=dot(l,l); l/=sqrt(d2+1e-4); float a=1./(1.+d2/(uPL[i].w*uPL[i].w)); a*=a; float n=max((dot(N,l)+.15)/1.15,0.); c+=alb*uPC[i]*a*n; vec3 h=normalize(l+V); c+=uPC[i]*a*pow(max(dot(N,h),0.),e)*gloss*.6*step(0.,dot(N,l)); }
  return c; }
`;
export const FSQ = `void main(){ gl_Position=vec4(position.xy,1.,1.); }`;
export const VCOMMON = COMMON.replace(/gl_FragCoord/g, 'vec4(0.)');
