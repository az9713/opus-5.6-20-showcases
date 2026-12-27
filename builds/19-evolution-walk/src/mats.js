import * as T from 'three'; import { VCOMMON, COMMON } from './glsl.js';
// Region front: an object is visible while q (its x on the figure plane) is between uReg.x and uReg.y. It grows (uGrow=1) or dissolves (0).
export const REG = `uniform vec4 uReg; uniform float uGrow;
float vis(float q,float r,float z){ float w=.25+min(-min(z,0.)*.05,1.6); float s=(r-.5)*(.6+w); float a=smoothstep(uReg.x-w,uReg.x+w,q+s),b=1.-smoothstep(uReg.y-w,uReg.y+w,q+s); return min(a,b); }`;
const KIND = `
void surf(vec3 P,vec3 O,inout vec3 N,inout vec3 a,inout float gl,inout float tr,inout vec3 em,float kind,float emi){ float f=n3(P*7.); vec3 g3=vec3(n3(P*7.+vec3(.3,0,0))-f,n3(P*7.+vec3(0,.3,0))-f,n3(P*7.+vec3(0,0,.3))-f);
  if(kind<.5){ a*=.82+.36*f; N=normalize(N-g3*.15); }
  else if(kind<1.5){ vec3 q=P*vec3(9.,1.6,9.); float b=fbm3(q); float r=abs(b*2.-1.); a*=.45+1.1*r; vec3 g=vec3(fbm3(q+vec3(.35,0,0))-b,fbm3(q+vec3(0,.35,0))-b,fbm3(q+vec3(0,0,.35))-b); N=normalize(N-g*2.2); a=mix(a,vec3(.10,.15,.04),uMoss*smoothstep(.45,.75,n3(P*1.7+3.)+N.y*.25)); }
  else if(kind<2.5){ tr=1.; a*=.75+.5*n3(P*3.+O); gl=.3; }
  else if(kind<4.5){ float b=fbm(P*2.6); vec3 g=vec3(fbm3(P*5.+vec3(.3,0,0)),fbm3(P*5.+vec3(0,.3,0)),fbm3(P*5.+vec3(0,0,.3)))-fbm3(P*5.); N=normalize(N-g*1.7); a*=.5+b; if(kind>3.5){ float s=smoothstep(.30,.52,N.y+(n3(P*4.)-.5)*.35); a=mix(a,vec3(.86,.90,.97),s); gl=mix(gl,.35,s); } }
  else if(kind<5.5){ vec2 q=(abs(N.x)>.6?P.zy:P.xy)*vec2(4.2,12.5); q.x+=.5*mod(floor(q.y),2.); vec2 k=fract(q); float m=smoothstep(.0,.06,min(k.x,1.-k.x))*smoothstep(.0,.13,min(k.y,1.-k.y)); a*=mix(.55,.75+.5*h21(floor(q)),m)*(.7+.6*n3(P*1.3)); }
  else if(kind<6.5){ a*=.7+.6*fbm(P*3.); gl=max(gl,.5); N=normalize(N-g3*.12); }
  else if(kind<7.5){ bool sd=abs(N.x)>.5; vec2 q=(sd?P.zy:P.xy)*emi; vec2 id=floor(q),k=fract(q); float r=h21(id+floor(O.xz*7.)+(sd?31.:0.)); float w=smoothstep(.16,.20,k.x)*smoothstep(.84,.80,k.x)*smoothstep(.20,.25,k.y)*smoothstep(.80,.75,k.y)*step(abs(N.y),.5); float on=step(.56,r); vec3 c=mix(vec3(1.,.62,.26),vec3(.62,.76,1.),step(.80,fract(r*17.3))); c*=(.35+1.5*fract(r*7.7)*fract(r*7.7)); float cur=.75+.25*step(k.y,.35+.6*fract(r*41.)); em+=w*on*c*uWin*cur; a*=mix(1.,.35,w); gl=mix(gl,.8,w); }
  else if(kind<8.5){ vec2 q=(abs(N.x)>.6?P.zy:P.xy)*vec2(.9,1.9); q.x+=.5*mod(floor(q.y),2.); vec2 k=fract(q); float m=smoothstep(.0,.035,min(k.x,1.-k.x))*smoothstep(.0,.06,min(k.y,1.-k.y)); float b=fbm(P*3.); a*=mix(.6,.85+.25*h21(floor(q)),m)*(.65+.7*b); N=normalize(N-g3*.5); }
  else if(kind<9.5){ em+=a*emi; }
  else if(kind>10.5){ float b=fbm3(P*1.4); vec3 g=vec3(fbm3(P*2.6+vec3(.3,0,0)),fbm3(P*2.6+vec3(0,.3,0)),fbm3(P*2.6+vec3(0,0,.3)))-fbm3(P*2.6); N=normalize(N-g*.75-g3*.10); a*=.72+.5*b; float s=smoothstep(.45,.7,N.y+(n3(P*4.)-.5)*.35)*smoothstep(2.75,3.25,P.y+(n3(P*3.)-.5)*.8); a=mix(a,vec3(.55,.60,.68),s); }
  else if(kind<10.5){ gl=.08; a*=.8+.4*n3(P*vec3(30.,2.,30.)); N=normalize(N-g3*.2); }
}`;
export function propMat(common, { reg = [-1e4, 1e4, 0, 0], grow = 1, cloth = false, moss = 0, win = 0, fg = false, stick = 1, drift = 0, tc = 0, paint = null, rect = [0, 0, 1, 1] } = {}) {
  return new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...common, uReg: { value: new T.Vector4(...reg) }, uGrow: { value: grow }, uCol: { value: new T.Vector3(1, 1, 1) }, uMoss: { value: moss }, uWin: { value: win }, uFade: { value: 1 }, uStick: { value: stick }, uDrift: { value: new T.Vector2(drift, tc) }, uPaint: { value: paint }, uRect: { value: new T.Vector4(...rect) } }, defines: { ...(cloth ? { CLOTH: 1 } : {}), ...(fg ? { FG: 1 } : {}), ...(paint ? { PAINT: 1 } : {}) },
    vertexShader: VCOMMON + REG + `attribute vec3 aCol; attribute vec4 aAnc,aMat; varying vec3 vP,vO,vN,vC; varying vec4 vM; varying float vF; uniform vec3 uCol; uniform float uFade,uStick; uniform vec2 uDrift;
    void main(){ vec3 p=position,n=normal; vF=1.; vC=uCol; vM=vec4(0.,.1,0.,0.); vO=vec3(0.); vP=p;
    #ifndef CLOTH
      vC=aCol; vM=aMat; vO=aAnc.xyz; vP=p; vec4 w=modelMatrix*vec4(p,1.); n=mat3(modelMatrix)*n; p=w.xyz; vec4 an=aAnc; float dr=uDrift.x*(uT-uDrift.y); p.x+=dr; an.x+=dr;
      if(aMat.w>9.5&&aMat.w<10.5&&aMat.z>.5){ float k=clamp(1.-p.y/aMat.y,0.,1.); p.x+=sin(uT*2.6+aMat.z*6.2832)*.20*k*aMat.y*.5; p.y+=max(0.,cos(uT*2.6+aMat.z*6.2832))*.07*k; }
      if(uReg.y<9e3){ p.y+=uStick*gh(an.xz); float ay=an.y+uStick*gh(an.xz); float q=qx(vec3(an.x,0.,an.z)); float v=vis(q,an.w,an.z); if(uGrow>.5){ float g=v*v*(3.-2.*v); g=g<1.?g*(1.+.10*sin(g*3.14159)):1.; p.y=ay+(p.y-ay)*g; p.xz=an.xz+(p.xz-an.xz)*mix(.35,1.,g); if(v<.004) { gl_Position=vec4(2.,2.,2.,1.); return; } } else { vF=v; if(v<.004){ gl_Position=vec4(2.,2.,2.,1.); return; } } }
      if(aMat.x>0.){ float h=aMat.x*uWind; p.x+=h*(.6*sin(uT*1.9+p.x*.8+p.z)+.35*sin(uT*3.7+p.y*3.+p.x*2.)-.25); p.y+=h*.35*sin(uT*2.7+p.x*2.3+p.y); }
    #endif
      vN=n; vec3 W=p; 
    #ifndef CLOTH
      vP=uReg.y<9e3?p:vP; 
    #endif
      vO+=0.; vPw=W; gl_Position=projectionMatrix*viewMatrix*vec4(W,1.); }`.replace('varying float vF;', 'varying float vF; varying vec3 vPw;'),
    fragmentShader: COMMON + `uniform float uMoss,uWin,uFade; uniform sampler2D uPaint; uniform vec4 uRect; varying vec3 vP,vO,vN,vC,vPw; varying vec4 vM; varying float vF;` + KIND + `
    void main(){ if(vF*uFade<.999&&ign()>vF*uFade) discard; if(uPass>.5&&uPass<1.5){ gl_FragColor=vec4(1.); return; } if(uPass>1.5&&vPw.y<0.) discard;
      vec3 N=normalize(vN); vec3 V=normalize(uEye-vPw); if(dot(N,V)<0.) N=-N; vec3 a=vC,em=vec3(0.); float gl=vM.y,tr=0.;
    #ifdef CLOTH
      a*=.90+.2*n3(vec3((vPw.x-uCamX)*70.,vPw.y*24.,vPw.z*70.)); tr=.35;
    #else
      surf(vP,vO,N,a,gl,tr,em,vM.w,vM.z);
    #ifdef PAINT
      vec2 pu=(vPw.xy-uRect.xy)/uRect.zw; if(pu.x>0.&&pu.x<1.&&pu.y>0.&&pu.y<1.){ vec4 pc=texture2D(uPaint,pu); float wr=smoothstep(.22,.5,fbm3(vPw*9.)+.18); a=mix(a,pc.rgb/max(pc.a,.01)*(.75+.5*n3(vPw*14.)),pc.a*(.45+.5*wr)); }
    #endif
    #endif
      float sh=
    #ifdef FG
      1.;
    #else
      shadow(vPw,N);
    #endif
      vec3 c=lit(vPw,N,a,gl,tr,sh)+em; 
    #ifdef FG
      c+=skyBase(normalize(vPw-uEye),.05)*.045;
    #endif
      gl_FragColor=vec4(fogged(c,vPw),1.); }` });
}
