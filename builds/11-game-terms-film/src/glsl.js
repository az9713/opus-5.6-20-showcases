// shared shader code. The picture is made in steps: surface data -> occlusion -> light -> fog -> flames and particles -> lens and time samples -> grade
export const NL = 28, AOS = 12, FOGS = 14;
export const COMMON = `
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler3D;
uniform sampler2D uN,uBones,uSkA,uCpA; uniform sampler2DArray uTA,uTB,uMA,uMB; uniform float uTau,uSeed,uTexOn,uFog,uNear; uniform vec3 uEye; uniform vec2 uRes; uniform int uPass; uniform mat4 uVP; uniform vec3 uCut;
#define PI 3.14159265
float sat(float x){ return clamp(x,0.,1.); }
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec4 h14(float p){ vec4 q=fract(vec4(p)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
vec4 n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return textureLod(uN,(i+f+.5)/256.,0.); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec2 r=textureLod(uN,(i.xy+vec2(37.,239.)*i.z+f.xy+.5)/256.,0.).yx; return mix(r.x,r.y,f.z); }
float fbm(vec2 p,int o){ float s=0.,a=.5; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<o;i++){ s+=a*n2(p).b; p=m*p+7.3; a*=.5; } return s; }
float fbm3(vec3 p,int o){ float s=0.,a=.5; for(int i=0;i<o;i++){ s+=a*n3(p); p=p*2.03+vec3(7.3,3.1,5.7); a*=.5; } return s; }
`;
// ---------------- vertex programs. VAR: 0 static, 1 skinned, 2 strips, 3 robe, 4 cape, 5 leaf cards, 6 grass, 7 stones, 8 fallen leaves, 9 water
export const VERT = COMMON + `
in vec4 aM,aC,aB,aW,aX,a0,a1; out vec3 vP,vR,vN,vRN,vT0,vT1; out vec2 vU; out vec4 vM,vC;
mat4 bone(float b){ int i=int(b+.5); vec4 a=texelFetch(uBones,ivec2(0,i),0),c=texelFetch(uBones,ivec2(1,i),0),d=texelFetch(uBones,ivec2(2,i),0); return mat4(a.x,c.x,d.x,0.,a.y,c.y,d.y,0.,a.z,c.z,d.z,0.,a.w,c.w,d.w,1.); }
vec4 cw(float f){ float a=f*f,b=a*f; return vec4(-.5*b+a-.5*f,1.5*b-2.5*a+1.,-1.5*b+2.*a+.5*f,.5*b-.5*a); }
// smooth surface through the points of the cloth simulation
vec3 clothP(sampler2D t,vec2 uv,bool wrap){ ivec2 S=textureSize(t,0); vec2 q=vec2(uv.x*float(wrap?S.x:S.x-1),uv.y*float(S.y-1)); vec2 i=floor(q),f=q-i; if(!wrap&&i.x>=float(S.x-1)){ i.x-=1.; f.x=1.; } if(i.y>=float(S.y-1)){ i.y-=1.; f.y=1.; } vec4 a=cw(f.x),b=cw(f.y); vec3 r=vec3(0.); for(int y=0;y<4;y++) for(int x=0;x<4;x++){ ivec2 k=ivec2(i)+ivec2(x-1,y-1); k.y=clamp(k.y,0,S.y-1); k.x=wrap?((k.x%S.x)+S.x)%S.x:clamp(k.x,0,S.x-1); r+=texelFetch(t,k,0).xyz*a[x]*b[y]; } return r; }
void main(){ vec3 p=position,n=vec3(0.,1.,0.); vR=position; vRN=n; vU=vec2(-999.,0.); vT0=vec3(1.,0.,0.); vT1=vec3(0.,1.,0.); vM=vec4(0.,1.,1.,0.); vC=vec4(1.);
#if VAR==0
  n=normal; vRN=normal; vU=uv; vM=aM; vC=aC;
#elif VAR==1||VAR==2
  mat4 M=bone(aB.x)*aW.x; if(aW.y>0.) M+=bone(aB.y)*aW.y; if(aW.z>0.) M+=bone(aB.z)*aW.z; if(aW.w>0.) M+=bone(aB.w)*aW.w; p=(M*vec4(position,1.)).xyz; n=normalize(mat3(M)*normal); vRN=normal; vU=uv; vM=aM; vC=aC; vT0=M[0].xyz; vT1=M[1].xyz;
  #if VAR==2
    // strip: starts along the surface, then gravity and wind bend it. aX = position along, position across, length, seed
    vec3 G=vec3(0.,-1.,0.); vec3 g=G-n*min(dot(G,n),0.)*.96; g=normalize(g+n*.16+1e-4); vec4 r=h14(aX.w*1.37+.7); vec3 sd=normalize(cross(n,g)+vec3(1e-4,0.,0.)); float s=aX.x,L=aX.z; float sw=sin(uTau*1.7+r.x*30.+s*2.2)*.10+sin(uTau*3.3+r.y*30.+s*4.)*.05; vec3 wd=vec3(-.16-.05*sin(uTau*1.3),0.,.05); vec3 dir=normalize(g+sd*((r.z-.5)*.55+sw)+wd*s*.8); vec3 q=n*(.02+.05*r.w)+dir*s*L+G*s*s*L*.22*(1.-abs(dir.y)); q+=n*sin(s*6.+r.x*20.)*.035*L*s; vec3 ac=normalize(cross(dir,n)); float tw=(r.w-.5)*2.4*s; vec3 nn=normalize(cross(ac,dir)); vec3 a2=ac*cos(tw)+nn*sin(tw); float cu=aX.y; p+=q+a2*cu*(1.+.25*sin(s*9.+r.z*20.)); n=normalize(nn*cos(tw)-ac*sin(tw)+a2*cu*3./max(abs(cu)*3.+.15,.2)); if(dot(n,vec3(0.,0.,1.))<-2.) n=-n; vR=p; vRN=n; vT0=a2; vT1=dir; 
  #endif
#elif VAR==3||VAR==4
  // position.xy = place on the cloth
  #if VAR==3
    #define CT uSkA
    const bool wr=true; const vec2 e=vec2(.0032,.0085);
  #else
    #define CT uCpA
    const bool wr=false; const vec2 e=vec2(.012,.010);
  #endif
  vec2 q=position.xy; p=clothP(CT,q,wr); vec2 hx=wr?vec2(fract(q.x-e.x+1.),fract(q.x+e.x)):vec2(max(q.x-e.x,0.),min(q.x+e.x,1.)); vec3 dx=clothP(CT,vec2(hx.y,q.y),wr)-clothP(CT,vec2(hx.x,q.y),wr),dy=clothP(CT,vec2(q.x,min(q.y+e.y,1.)),wr)-clothP(CT,vec2(q.x,max(q.y-e.y,0.)),wr); n=normalize(cross(dy,dx)+1e-9);
  #if VAR==3
    float lay=position.z; float f=n2(vec2(q.x*46.+lay*7.,q.y*5.)).b-.5,f2=n2(vec2(q.x*120.,q.y*9.+lay*3.)).b-.5; const float K=21.; float s0=smoothstep(.02,.45,q.y),am=(.06+.13*q.y)*s0; vec3 tx=dx/max(length(dx),1e-5); float w0=(hx.y>hx.x?hx.y-hx.x:hx.y-hx.x+1.); vec3 D,D0; for(int i=0;i<3;i++){ float x=q.x+float(i-1)*e.x,ph=x*6.2831853*K+2.6*sin(x*6.2831853*3.+q.y*2.2)+1.7*sin(x*6.2831853*5.+1.); float c=.5+.5*sin(ph); D[i]=am*(pow(c,.65)-.6)+(n2(vec2(x*46.+lay*7.,q.y*5.)).b-.5)*.09*s0; } p+=n*(D.y+f2*.03*s0-lay*.10); n=normalize(n-tx*(D.z-D.x)/max(length(dx),1e-5)); vU=vec2(q.x*9.6+lay*3.3,q.y*3.4+lay*1.7); float hem=.965+.035*n2(vec2(q.x*30.+lay*9.,1.)).b-.16*lay*0.; vC=vec4(mix(vec3(.80,.72,.68),vec3(1.7,1.5,1.35),lay)*mix(1.,.45+1.0*(D.y/max(am,1e-4)+.6),s0),sat((hem-q.y)*7.+.02)); vM=vec4(2.,.62,1.,.10); vR=vec3(q,lay);
  #else
    p+=n*(n2(q*vec2(9.,14.)).b-.5)*.012; vU=vec2(q.x*.95,q.y*1.35); vC=vec4(vec3(.50,.52,.55),sat(min((1.-q.y)*6.,min(q.x,1.-q.x)*14.+.12)+.02)); vM=vec4(10.,.55,1.,.42); vR=vec3(q,2.);
  #endif
  vRN=n; vT0=normalize(dx+1e-9); vT1=normalize(dy+1e-9);
#elif VAR==5
  // leaf cards: a0 = centre, size; a1 = direction, seed
  vec4 r=h14(a1.w*917.); float an=r.x*6.283; n=normalize(a1.xyz+(r.yzw-.5)*1.3); vec3 t=normalize(cross(n,vec3(.31,.9,.2))),b=cross(n,t); vec2 c=vec2(cos(an),sin(an)); vec3 ax=t*c.x+b*c.y,ay=b*c.x-t*c.y; float w=sin(uTau*1.6+a0.x*1.3+a0.z)*.05+sin(uTau*4.1+r.y*30.)*.03; p=a0.xyz+(ax*position.x+ay*position.y)*a0.w+n*(position.z-.25*dot(position.xy,position.xy)*.5)*a0.w*.6; p+=vec3(w,w*.5,w*.7); vU=position.xy*.5+.5; vM=vec4(11.,1.,1.,.85); vC=vec4(mix(vec3(.75,.7,.7),vec3(1.25,1.1,1.),r.z),.5); vRN=n; vT0=ax; vT1=ay; n=normalize(n+(ax*position.x+ay*position.y)*.35);
#elif VAR==6
  // grass tuft: position = side, height, blade number
  float k=position.z,rr=a0.w*97.+k*7.31; vec4 r=h14(rr); float an=a1.y+k*2.4,h=a1.x*(.5+.8*r.x); vec2 d=vec2(cos(an),sin(an)); float y=position.y; float wv=sin(uTau*1.8+a0.x*.8+a0.z*.6+r.y*2.)*.10+sin(uTau*3.7+r.z*20.)*.04; float bd=(.35+1.1*r.y)*y*y; p=a0.xyz+vec3(d.x,0.,d.y)*(.05*r.z+bd*h)+vec3(0.,h*y*(1.-.38*bd),0.); p.x-=wv*h*y*y*2.; vec2 sd=vec2(-d.y,d.x); p.xz+=sd*position.x*.0052*(1.-y*y*.85)*(.7+r.w); n=normalize(vec3(d.x*.3+sd.x*position.x*.6,.8,d.y*.3+sd.y*position.x*.6)); vRN=n; vM=vec4(5.,.3,1.,.35); vec3 ca=mix(vec3(1.35,.95,.72),vec3(1.45,.62,.50),smoothstep(.45,.75,a1.w*.6+r.w*.4)); vC=vec4(ca*mix(.35,1.5,y),1.); vR=p; 
#elif VAR==7
  vec4 r=h14(a1.w*511.); float c=cos(a1.y),s=sin(a1.y); vec3 q=position*(.75+.5*n3(position*1.3+a0.w*40.))*vec3(1.,.55+.4*r.x,.7+.5*r.y)*a1.x; p=a0.xyz+vec3(q.x*c+q.z*s,q.y,q.z*c-q.x*s); n=normalize(vec3(position.x*c+position.z*s,position.y*1.4,position.z*c-position.x*s)); vRN=n; vR=p; vM=vec4(6.,.8,1.,0.); vC=vec4(vec3(.55+.6*r.z),1.);
#elif VAR==8
  vec4 r=h14(a1.w*311.); float c=cos(a1.y),s=sin(a1.y); vec3 q=position*a1.x; q.y+=q.x*a1.z+q.z*(r.x-.5)*.5; p=a0.xyz+vec3(q.x*c+q.z*s,q.y,q.z*c-q.x*s); n=normalize(vec3(-a1.z*c,1.,a1.z*s)); vRN=n; vR=p; vM=vec4(13.,1.,.7,.5); vC=vec4(mix(vec3(.13,.012,.010),vec3(.36,.05,.02),r.y)*(.45+.8*length(position.xz)),1.);
#endif
  vP=p; vN=n; gl_Position=uVP*vec4(p,1.);
#if VAR==1
  if(uNear>.5&&aB.x>=BW0&&aB.x<BW1) gl_Position=vec4(2.,2.,2.,1.); // bowls do not block their own light
#endif
}`;
// ---------------- surface program: colour, normal, roughness, own light
export const SURF = COMMON + `
in vec3 vP,vR,vN,vRN,vT0,vT1; in vec2 vU; in vec4 vM,vC; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
vec3 gradP(vec3 rp,vec3 rn,float L,float sc,out vec4 A,out vec2 rh){ vec3 w=pow(abs(rn),vec3(4.)); w/=w.x+w.y+w.z; vec3 q=rp/sc; A=vec4(0.); rh=vec2(0.); vec3 g=vec3(0.); vec4 t,m; vec2 dx,dy;
  t=texture(uTA,vec3(q.zy,L),-.7); m=texture(uTB,vec3(q.zy,L),-.7); A+=t*w.x; rh+=m.zw*w.x; g+=w.x*vec3(0.,m.y*2.-1.,m.x*2.-1.);
  t=texture(uTA,vec3(q.xz,L),-.7); m=texture(uTB,vec3(q.xz,L),-.7); A+=t*w.y; rh+=m.zw*w.y; g+=w.y*vec3(m.x*2.-1.,0.,m.y*2.-1.);
  t=texture(uTA,vec3(q.xy,L),-.7); m=texture(uTB,vec3(q.xy,L),-.7); A+=t*w.z; rh+=m.zw*w.z; g+=w.z*vec3(m.x*2.-1.,m.y*2.-1.,0.); return g; }
void main(){
  if(uPass==2&&vP.y<-.01) discard;
#if VAR==9
  if(uPass==1) return; vec2 q=vP.xz; float t=uTau; vec2 g=vec2(0.); for(int i=0;i<4;i++){ float f=2.2*pow(1.9,float(i)); vec2 o=vec2(t*.35*(1.+float(i)*.3),-t*.22); g+=(n2(q*f+o).ba-.5)*.030/(1.+float(i)*.35); } o0=vec4(sqrt(vec3(.010,.011,.012)),1.); o1=vec4(normalize(vec3(g.x,1.,g.y)),.06); o2=vec4(0.,0.,0.,-1.); return;
#endif
  float L=vM.x,ro=.75,he=.5; vec3 a=vec3(.42),N=normalize(vN),em=vec3(0.),V=normalize(uEye-vP); float cut=0.; bool sheet=L>1.5&&L<2.5||L>9.5&&L<11.5||L>4.5&&VAR==6;
#if VAR==2||VAR==3||VAR==4||VAR==5||VAR==8
  sheet=true;
#endif
  if(sheet&&dot(N,V)<0.) N=-N;
  if(L>20.5){ if(uPass==1) return; o0=vec4(0.,0.,0.,1.); o1=vec4(N,1.); o2=vec4(vC.rgb,0.); return; }
  if(uTexOn>.5){ vec3 g=vec3(0.); vec2 rh=vec2(.75,.5); vec4 A;
    if(L>19.5){ A=texture(uMA,vec3(vU,0.),-.8); vec4 m=texture(uMB,vec3(vU,0.),-.8); rh=m.zw; vec2 s=m.xy*2.-1.; g=normalize(vT0)*s.x+normalize(vT1)*s.y; }
    else if(L>12.5){ A=vec4(sqrt(vec3(1.)),0.); }
    else if(vU.x<-900.){ vec3 G=gradP(vR,normalize(vRN),L,vM.y,A,rh); vec3 T0=normalize(vT0),T1=normalize(vT1),T2=cross(T0,T1); g=T0*G.x+T1*G.y+T2*G.z; }
    else { vec2 u=vU/vM.y;
#if VAR==5
      u=vU;
#endif
      A=texture(uTA,vec3(u,L),-.7); vec4 m=texture(uTB,vec3(u,L),-.7); rh=m.zw; vec2 s=m.xy*2.-1.; vec3 dx=dFdx(vP),dy=dFdy(vP); vec2 ux=dFdx(vU),uy=dFdy(vU); vec3 p1=cross(dy,N),p2=cross(N,dx); vec3 T=p1*ux.x+p2*uy.x,B=p1*ux.y+p2*uy.y; float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); g=(T*s.x+B*s.y)*k; }
    cut=A.a; a=A.rgb*A.rgb; he=rh.y; ro=rh.x;
#if VAR==0
    #ifdef GROUND
      // mud and dead moss, mixed by height; wet near the water
      vec4 A2; vec2 r2; vec3 G2=gradP(vR,normalize(vRN),5.,.9,A2,r2); float mk=smoothstep(.40,.62,n2(vP.xz*.55).b*.65+n2(vP.xz*2.6).b*.35+(vP.y-.10)*.9+(r2.y-he)*.35); a=mix(a,A2.rgb*A2.rgb,mk); g=mix(g,G2,mk); ro=mix(ro,.95,mk); he=mix(he,r2.y,mk); a*=1.15+.8*n2(vP.xz*.23+3.).b;
    #else
      if(L<.5||abs(L-6.)<.5){ float mk=smoothstep(.40,.80,N.y+(n2(vP.xz*3.+vP.y).b-.5)*.9+(he-.5)*.4-.10)*(L<.5?.55:.85); if(mk>.01){ vec4 A2=texture(uTA,vec3(vP.xz/.7,5.),-.5); a=mix(a,A2.rgb*A2.rgb*1.1,mk); ro=mix(ro,.95,mk); } }
    #endif
    float wt=smoothstep(.13,.015,vP.y+(he-.5)*.10); a*=mix(1.,.42,wt); ro=mix(ro,.16,wt*.9);
#endif
    N=normalize(N+g); a*=vC.rgb; ro=clamp(ro*vM.z,.05,1.);
  }
  float ed=vC.a; if(uTexOn>.5&&ed+(h21(gl_FragCoord.xy+uSeed*57.)-.5)*.12<cut) discard;
  if(uPass==1) return;
#if VAR==3
  // the cut of the sword glows in the robe
  if(uCut.z<900.){ float t=uTau-uCut.z; if(t>0.){ vec2 q=(vR.xy-uCut.xy)*vec2(11.,3.4); q.x-=floor(q.x/11.+.5)*11.; float an=.5; q=mat2(cos(an),-sin(an),sin(an),cos(an))*q; float ln=.75*smoothstep(0.,.28,t); float w=.045*n2(vec2(q.x*7.,3.)).b+.016; float d=abs(q.y+.10*(n2(vec2(q.x*5.,9.)).b-.5))/w; float m=smoothstep(ln,ln*.8,abs(q.x+.2)); float g=exp(-d*d*1.6)*m; float g2=exp(-d*.8)*m*n2(vP.xy*31.).b; em+=(vec3(7.,1.5,.22)*g+vec3(2.2,.35,.04)*g2)*(.35+.65*exp(-t*.7)); a*=1.-.8*sat(g+g2); } }
#endif
  if(abs(L-9.)<.5) em+=a*vec3(1.0,.42,.12)*.55*smoothstep(-.06,.0,-.05+.05*vC.a)*0.;
  o0=vec4(sqrt(clamp(a,0.,1.)),mix(.55,1.,smoothstep(.1,.6,he))); o1=vec4(N,ro); o2=vec4(em,vM.w); }`;
export const FSV = `void main(){ gl_Position=vec4(position.xy,0.,1.); }`;
export const VIEW = `uniform sampler2D uD; uniform mat4 uIVP; vec3 wpos(vec2 uv,float d){ vec4 q=uIVP*vec4(vec3(uv,d)*2.-1.,1.); return q.xyz/q.w; }`;
export const LIGHT = `
uniform vec4 uLP[${NL}]; uniform vec3 uLC[${NL}]; uniform int uNL; uniform vec3 uMoon,uMoonC,uAmbT,uAmbB; uniform sampler2D uSh,uF0,uF1; uniform mat4 uShM,uFM0,uFM1; uniform vec3 uFogA;
float shM(vec3 p,vec3 n,float soft){ vec4 s=uShM*vec4(p+n*.035+uMoon*.02,1.); vec3 c=s.xyz*.5+.5; if(any(lessThan(c.xy,vec2(.003)))||any(greaterThan(c.xy,vec2(.997)))) return 1.; float a=(ign(gl_FragCoord.xy)+uSeed)*6.2832,r=0.; for(int i=0;i<3;i++){ float t=a+float(i)*2.094,q=soft*sqrt((float(i)+fract(uSeed*7.+ign(gl_FragCoord.yx)))/3.); r+=step(c.z-.0007,textureLod(uSh,c.xy+vec2(cos(t),sin(t))*q,0.).r); } return r/3.; }
float shF(sampler2D T,mat4 M,vec3 p,vec3 n,vec3 l,float soft){ vec4 s=M*vec4(p+n*.05+l*.05,1.); if(s.w<.1) return 1.; vec3 c=s.xyz/s.w*.5+.5; if(any(lessThan(c.xy,vec2(.003)))||any(greaterThan(c.xy,vec2(.997)))) return 1.; float a=(ign(gl_FragCoord.xy+17.)+uSeed)*6.2832,r=0.; float z=s.w-.06; for(int i=0;i<3;i++){ float t=a+float(i)*2.094,q=soft*sqrt((float(i)+fract(uSeed*5.+ign(gl_FragCoord.yx+9.)))/3.); float d=textureLod(T,c.xy+vec2(cos(t),sin(t))*q,0.).r*2.-1.; float w=2.*.5*60./(60.5-d*59.5); r+=step(z,w); } return r/3.; }
float fall(float d2,float R){ float q=d2/(R*R); q=sat(1.-q*q); return q*q/(1.+d2); }`;
export const SKY = `
uniform float uCl; float cloudD(vec2 p,int o){ vec2 w=n2(p*.7+uCl*.3).ba-.5; return fbm(p+w*.9+vec2(uCl,uCl*.22),o); }
vec3 sky(vec3 d){ float y=max(d.y,0.); float m=max(dot(d,uMoon),0.); vec3 c=mix(vec3(.046,.043,.050),vec3(.0095,.0110,.0165),1.-exp(-y*3.4)); c+=vec3(.13,.145,.18)*(pow(m,6.)*.10+pow(m,60.)*.35+pow(m,600.)*.9);
  float ang=acos(clamp(dot(d,uMoon),-1.,1.)),R=.0215; float disc=smoothstep(R,R*.93,ang); vec3 mx=normalize(cross(vec3(0.,1.,0.),uMoon)),my=cross(uMoon,mx); vec2 q=vec2(dot(d,mx),dot(d,my))/R; float cr=.62+.55*fbm(q*1.7+5.,5)-.25*smoothstep(.45,.65,n2(q*1.3+2.).b); vec3 mo=vec3(1.45,1.58,1.75)*cr*1.0;
  float k=1./(y+.16); vec2 p=d.xz*k*1.25+3.; float n=cloudD(p,6); vec2 sd=normalize(uMoon.xz)*.16; float nb=cloudD(p+sd,4); float a=smoothstep(.36,.60,n); float lit=sat(.30+(n-nb)*5.2); float near=pow(m,5.)*.8+pow(m,40.)*2.4; vec3 cc=mix(vec3(.0050,.0052,.0072),vec3(.060,.063,.074),lit*(1.-a*.35))*(.55+near*1.7); cc+=vec3(.030,.014,.020)*exp(-y*5.);
  c=mix(c,cc,a*.95); c+=mo*disc*(1.-a*.93); return c; }`;
