import * as T from 'three'; import { VCOMMON, COMMON } from './glsl.js';
export function makeGround(common, refl) {
  const NX = 260, NZ = 170, g = new T.PlaneGeometry(2, 1, NX, NZ); const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...common, uRef: { value: refl } },
    vertexShader: VCOMMON + `varying vec3 vP; varying float vR; void main(){ float k=position.y+.5; float z=k<.28?mix(9.,0.,k/.28):-pow((k-.28)/.72,2.6)*150.; float w=9.*(uD-z)/uD+2.; vec3 p=vec3(uCamX+position.x*w,0.,z); float u=per(qx(p)); vR=river(u+sin(p.x*.35)*.0,z+sin(p.x*.45)*.7); p.y=gh(p.xz)-vR*.9; vP=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: COMMON + `uniform sampler2D uRef; varying vec3 vP; varying float vR;
    vec4 G(int i,vec3 P,out float bump){ vec2 p=P.xz; float n=fbm(vec3(p*1.7,1.)),m=n3(vec3(p*14.,4.)),k=n3(vec3(p*.6,9.)); bump=1.; // rgb, gloss
      if(i<=0){ vec3 c=mix(vec3(.060,.042,.022),vec3(.13,.085,.035),smoothstep(.4,.7,m)); c=mix(c,vec3(.055,.085,.02),smoothstep(.45,.62,k*.6+n*.4)); bump=1.6; return vec4(c*(.6+.8*n),.15); }
      if(i==1){ vec3 c=mix(vec3(.15,.10,.045),vec3(.16,.16,.05),smoothstep(.35,.6,k)); bump=1.2; return vec4(c*(.6+.8*n),.1); }
      if(i==2){ vec3 c=mix(vec3(.30,.17,.075),vec3(.24,.17,.07),k); bump=1.; return vec4(c*(.65+.7*n)*(.85+.3*m),.08); }
      if(i==3){ vec3 c=mix(vec3(.17,.12,.09),vec3(.24,.19,.15),m); bump=2.; return vec4(c*(.5+n),.15); }
      if(i==4){ vec3 c=mix(vec3(.20,.15,.11),vec3(.28,.22,.17),m); bump=1.6; return vec4(c*(.5+n),.15); }
      if(i==5){ bump=.45; return vec4(vec3(.80,.86,.96)*(.88+.2*n),.35); }
      if(i==6){ vec3 c=mix(vec3(.21,.13,.065),vec3(.30,.20,.09),n); bump=1.6; return vec4(c*(.75+.5*m),.08); }
      if(i==7){ vec2 q=p*vec2(1.15,1.9); q.x+=.5*mod(floor(q.y),2.)+.2*h11(floor(q.y)); vec2 f=fract(q); float e=smoothstep(.0,.03,min(f.x,1.-f.x))*smoothstep(.0,.045,min(f.y,1.-f.y)); vec3 c=vec3(.42,.32,.20)*(.75+.4*h21(floor(q)))*(.6+.75*n); c=mix(vec3(.30,.20,.10),c,e); bump=.7; return vec4(c,.22); }
      if(i==8){ vec2 q=p*vec2(5.5,7.5); q.x+=.5*mod(floor(q.y),2.); vec2 f=fract(q)-.5; float e=1.-smoothstep(.30,.50,max(abs(f.x),abs(f.y))); vec3 c=vec3(.13,.115,.105)*(.6+.8*h21(floor(q)))*(.35+.8*e); bump=.9; return vec4(c,.55); }
      if(i==9){ vec3 c; if(P.z>-1.35){ vec2 q=p*vec2(1.2,1.2); vec2 f=fract(q); float e=smoothstep(.0,.018,min(f.x,1.-f.x))*smoothstep(.0,.018,min(f.y,1.-f.y)); c=vec3(.085,.085,.095)*(.55+.45*e)*(.8+.4*h21(floor(q))); } else { c=vec3(.030,.031,.037)*(.6+.8*m); float ln=step(abs(P.z+4.6),.07)*step(.5,fract(P.x*.22)); c+=ln*.30; if(P.z>-1.5) c=vec3(.10,.10,.11); } bump=.35; return vec4(c,.9); }
      vec2 q=p*vec2(.45,.6); vec2 f=fract(q); float e=smoothstep(.0,.012,min(f.x,1.-f.x))*smoothstep(.0,.012,min(f.y,1.-f.y)); bump=.4; return vec4(vec3(.20,.205,.215)*(.5+.5*e)*(.6+.7*n),.45); }
    void main(){ vec3 P=vP; float q=qx(P); float wob=(fbm3(vec3(P.xz*1.3,2.))-.5)*1.2; float u=per(q+wob*(1.+max(-P.z,0.)*.12)); { float dz=smoothstep(10.95,11.42,uU+(fbm3(vec3(P.xz*1.4,1.))-.5)*.35+max(-P.z,0.)*.004); if(dz>0.&&ign()<dz) discard; }
      float i=clamp(floor(u+.09),0.,11.),k=smoothstep(-.09,.09,u-floor(u+.5)); k=(u-floor(u)>.5)?k:k; int a=int(clamp(floor(u+.5)-1.,0.,11.)),b=int(clamp(floor(u+.5),0.,11.)); float ba,bb; vec4 A=G(a,P,ba),B=G(b,P,bb); vec4 c=mix(A,B,k); float bp=mix(ba,bb,k); if(a==5||b==5){ float s=a==5?1.-k:k; }
      vec2 e=vec2(.05+max(-P.z,0.)*.01,0.); float h0=gh(P.xz); vec3 N=normalize(vec3(h0-gh(P.xz+e.xy),e.x,h0-gh(P.xz+e.yx))); vec3 s=vec3(P.x*2.3,P.z*2.3,3.); float f0=fbm(s); float fd=1./(1.+max(-P.z,0.)*.12); N=normalize(N+vec3(f0-fbm(s+vec3(.12,0,0)),0.,f0-fbm(s+vec3(0,.12,0)))*bp*1.6*fd);
      float wet=smoothstep(8.93,9.2,u)*(1.-smoothstep(9.85,10.1,u)); float wat=smoothstep(.10,.16,vR); if(wat>.5&&vR>.12){ P.y=-.12; }
      float sh=shadow(P+vec3(0,.012,0),vec3(0,1,0)); vec3 V=normalize(uEye-P); vec3 col=lit(P,N,c.rgb,c.a,0.,sh);
      if(wet>.01||wat>.01){ vec2 uv=gl_FragCoord.xy/uRes; vec2 r; float rough;
        if(wat>.5){ float t=uT; vec2 w=vec2(n3(vec3(P.x*1.6+t*.5,P.z*3.,t*.9)),n3(vec3(P.x*2.1,P.z*4.-t*.4,t*.8+5.)))-.5; r=w*vec2(.012,.050); vec3 R=textureLod(uRef,uv+r,0.).rgb; float F=.12+.88*pow(1.-max(V.y,0.),4.); vec3 wc=vec3(.02,.05,.055)*(uAmbT*3.+uSunC*.12); vec3 wn=normalize(vec3(w.x*.5,1.,w.y*.6)); col=mix(wc,R,F)+uSunC*pow(max(dot(reflect(-V,wn),uSun),0.),160.)*1.3; }
        else { float pud=smoothstep(.40,.58,fbm3(vec3(P.xz*vec2(.8,1.6),6.))); if(P.z>-1.35) pud*=.85; float t=uT; vec2 w=vec2(0.); for(int j=0;j<2;j++){ vec2 g=P.xz*vec2(5.,5.)+float(j)*3.7; vec2 id=floor(g); vec2 o=h22(id+float(j)*9.); float ph=fract(t*1.4+h21(id)*7.); vec2 d=fract(g)-.5-(o-.5)*.5; float l=length(d); float rg=sin((l-ph*.45)*60.)*exp(-abs(l-ph*.45)*26.)*(1.-ph); w+=d/max(l,.01)*rg; }
          rough=mix(.030,.004,pud); vec2 ns=vec2(ign()-.5,fract(ign()*7.3)-.5)*vec2(.25,1.7); vec2 nn=vec2(n3(vec3(P.xz*22.,1.)),n3(vec3(P.xz*vec2(22.,30.),8.)))-.5; r=(ns+nn*1.2)*rough+w*.006*pud; vec3 R=textureLod(uRef,clamp(uv+r,0.,1.),0.).rgb; float F=(.05+.95*pow(1.-max(V.y,0.),5.)); F=mix(F*.55,F*.9+.06,pud); col=mix(col,col*.35+R*F*1.25,wet); } }
      col*=mix(1.,.38,smoothstep(1.2,5.,P.z)); col=fogged(col,P); if(uU>10.8){ }
      gl_FragColor=vec4(col,1.); }` })); m.frustumCulled = false; m.layers.set(0); return m;
}
