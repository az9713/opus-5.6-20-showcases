import * as T from 'three'; import { COMMON, VCOMMON } from './glsl.js'; import { rng } from './util.js'; import { REG } from './mats.js';
const BL = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneMinusSrcAlphaFactor, side: T.DoubleSide };
const quad = () => { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 2, 1, 3]); return g; };
const inst = (rows, names) => { const g = quad(); names.forEach((n, k) => g.setAttribute(n, new T.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r[k])), 4))); g.instanceCount = rows.length; return g; };
const mesh = (g, m, order = 60) => { const o = new T.Mesh(g, m); o.frustumCulled = false; o.layers.set(1); o.renderOrder = order; return o; };
// smoke: rows [ [x,y,z,seed], [vx,vy,vz,life], [size0,size1,alpha,t0] ]
export function smoke(C, rows, { col = [.3, .3, .32], reg = [-1e4, 1e4], lightCol = [0, 0, 0], once = false } = {}) {
  return mesh(inst(rows, ['a0', 'a1', 'a2']), new T.ShaderMaterial({ ...BL, uniforms: { ...C, uReg: { value: new T.Vector4(...reg, 0, 0) }, uGrow: { value: 0 }, uC0: { value: new T.Vector3(...col) }, uLC: { value: new T.Vector3(...lightCol) }, uFd: { value: 1 } }, defines: once ? { ONCE: 1 } : {},
    vertexShader: VCOMMON + REG + `uniform float uFd; attribute vec4 a0,a1,a2; varying vec2 vU; varying vec3 vP; varying float vA,vS,vG; void main(){ float k;
    #ifdef ONCE
      k=(uT-a2.w)/a1.w; if(k<0.||k>1.){ gl_Position=vec4(2.,2.,2.,1.); return; }
    #else
      k=fract((uT+a2.w)/a1.w);
    #endif
      float e=1.-pow(1.-k,1.8); vec3 p=a0.xyz+a1.xyz*vec3(e,k,e)*a1.w; p.x+=sin(a0.w*40.+k*5.)*.12*a2.y; float s=mix(a2.x,a2.y,pow(k,.6)); float r=a0.w*6.28+k*(a0.w-.5)*2.; mat2 R=mat2(cos(r),-sin(r),sin(r),cos(r)); vU=position.xy; p.xy+=R*position.xy*s; vP=p; vS=a0.w; vG=k; vA=uFd*a2.z*smoothstep(0.,.10,k)*(1.-smoothstep(.45,1.,k)); vA*=vis(qx(vec3(a0.x,0.,a0.z)),.5,a0.z); if(vA<.003){ gl_Position=vec4(2.,2.,2.,1.); return; } gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: COMMON + `uniform vec3 uC0,uLC; varying vec2 vU; varying vec3 vP; varying float vA,vS,vG; void main(){ float r=length(vU); if(r>1.) discard; vec3 q=vec3(vU*1.7+vS*30.,vS*9.+uT*.25); float n=fbm3(q*1.4)*1.0; float a=smoothstep(1.,.15,r+(n-.5)*1.1)*vA; vec3 N=normalize(vec3(vU,sqrt(max(1.-r*r,.02)))+(n-.5)*.9); vec3 V=normalize(vP-uEye); float w=.5+.5*dot(N,uL); vec3 c=uC0*(mix(uAmbB,uAmbT,N.y*.5+.5)+uSunC*(.10+.50*w*w)+uSunC*pow(max(dot(V,uSun),0.),30.)*.8*(1.-a)); c+=uC0*uLC*(.5+.5*max(-N.y,0.))*exp(-vG*2.); for(int i=0;i<5;i++) if(uPL[i].w>0.){ vec3 l=uPL[i].xyz-vP; float d=dot(l,l); c+=uC0*uPC[i]*pow(1./(1.+d/(uPL[i].w*uPL[i].w)),2.)*.26; } c=fogged(c,vP); gl_FragColor=vec4(c*a,a); }` }), 61);
}
// flames: rows [ [x,y,z,seed], [w,h,on,region] ] updated by set(i, ...)
export function flames(C, n) { const rows = Array.from({ length: n }, (_, i) => [[0, -99, 0, i * .37 + .1], [.1, .3, 0, 0]]); const g = inst(rows, ['a0', 'a1']); const m = mesh(g, new T.ShaderMaterial({ ...BL, uniforms: { ...C }, vertexShader: VCOMMON + `attribute vec4 a0,a1; varying vec2 vU; varying vec3 vP; varying float vS,vI; void main(){ vU=position.xy; vS=a0.w; vI=a1.z; if(a1.z<.01){ gl_Position=vec4(2.,2.,2.,1.); return; } vec3 p=a0.xyz+vec3(position.x*a1.x,(position.y*.5+.42)*a1.y,.05); float y=position.y*.5+.5; p.x-=y*y*a1.y*a1.w; vP=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: COMMON + `varying vec2 vU; varying vec3 vP; varying float vS,vI; void main(){ if(uPass>1.5&&vP.y<0.) discard; float y=vU.y*.5+.5; vec3 q=vec3(vU.x*1.6+vS*20.,y*2.2-uT*3.4,uT*.9+vS*11.); float n=fbm3(q),n2=fbm3(q*2.3+4.); float x=vU.x+(n-.5)*1.5*y; float w=mix(.62,.05,pow(y,1.15))*smoothstep(-.02,.16,y); float d=1.-abs(x)/max(w,.01); float a=smoothstep(0.,.55,d+(n2-.5)*.7)*smoothstep(1.,.55,y+(n-.5)*.5); vec3 c=mix(vec3(1.6,.22,.02),vec3(5.5,2.3,.42),smoothstep(.1,.8,a)); c=mix(c,vec3(9.,6.2,2.6),smoothstep(.55,1.,a*(1.2-y))); c+=vec3(.10,.2,.8)*smoothstep(.16,.0,y)*a; gl_FragColor=vec4(c*a*vI,a*.35*vI); }` }), 70);
  m.set = (i, p, w, h, on, lean = .15) => { g.attributes.a0.setXYZ(i, p[0], p[1], p[2]); g.attributes.a1.setXYZW(i, w, h, on, lean); g.attributes.a0.needsUpdate = g.attributes.a1.needsUpdate = true; }; return m; }
// soft glows and light cones: rows [ [x,y,z,size], [r,g,b,kind], [drift,tc,reg0,reg1] ]  kind 0 round, 1 cone down, 2 beam up (tilt in fraction)
export const glows = (C, rows) => mesh(inst(rows, ['a0', 'a1', 'a2']), new T.ShaderMaterial({ ...BL, uniforms: { ...C, uGrow: { value: 0 }, uReg: { value: new T.Vector4() }, uFd: { value: 1 } }, vertexShader: VCOMMON + REG + `uniform float uFd; attribute vec4 a0,a1,a2; varying vec2 vU; varying vec3 vC,vP; varying float vK; void main(){ vU=position.xy; vK=a1.w; vec3 p=a0.xyz; p.x+=a2.x*(uT-a2.y); float q=qx(p); float v=smoothstep(a2.z-.3,a2.z+.3,q)*(1.-smoothstep(a2.w-.3,a2.w+.3,q)); vC=a1.rgb*v*uFd; if(v<.004){ gl_Position=vec4(2.,2.,2.,1.); return; } if(a1.w<.5) p.xy+=position.xy*a0.w; else if(a1.w<1.5) p.xy+=vec2(position.x*a0.w*.55*(1.-position.y)*.5,(position.y-1.)*.5*a0.w); else { float t=fract(a1.w)*2.-1.; float y=position.y*.5+.5; vec2 d=normalize(vec2(t,1.)); p.xy+=d*y*a0.w+vec2(d.y,-d.x)*position.x*(.15+y*a0.w*.09); } vP=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: COMMON + `varying vec2 vU; varying vec3 vC,vP; varying float vK; void main(){ if(uPass>1.5&&vP.y<0.) discard; float a; if(vK<.5){ float r=length(vU); a=exp(-r*r*7.)*.35+exp(-r*r*90.)*2.5; a*=smoothstep(1.,.7,r); } else if(vK<1.5){ float y=1.-(vU.y*.5+.5); a=smoothstep(1.,.2,abs(vU.x))*exp(-y*2.4)*.25*(.7+.6*n3(vP*vec3(2.,1.,2.)+uT*.3)); } else { float y=vU.y*.5+.5; a=smoothstep(1.,.0,abs(vU.x))*exp(-y*2.2)*.35*(.6+.8*fbm3(vP*.5+uT*.1)); } gl_FragColor=vec4(vC*a*exp(-max(-vP.z,0.)*uFogD*.6),0.); }` }), 65);
// weather and dust in a box around the camera; mode 0 motes, 1 snow, 2 rain, 3 embers, 4 star dust
export function weather(C, mode, n, box, reg, col, size) { const r = rng(mode * 7 + 11), rows = []; for (let i = 0; i < n; i++) rows.push([[r(), r(), r(), r()], [r(), r(), r(), r()]]);
  return mesh(inst(rows, ['a0', 'a1']), new T.ShaderMaterial({ ...BL, uniforms: { ...C, uGrow: { value: 0 }, uReg: { value: new T.Vector4(...reg, 0, 0) }, uBox: { value: new T.Vector3(...box) }, uCc: { value: new T.Vector3(...col) }, uSz: { value: size } }, defines: { MODE: mode },
    vertexShader: VCOMMON + REG + `attribute vec4 a0,a1; uniform vec3 uBox; uniform float uSz; varying vec2 vU; varying float vA; varying vec3 vP; void main(){ vU=position.xy; float z=mix(3.2,-uBox.z,pow(a0.z,1.3)); float sc=(uD-z)/uD; float bx=uBox.x*sc; vec3 v;
    #if MODE==0
      v=vec3(-.10-.12*a1.x,.02,0.); 
    #elif MODE==1
      v=vec3(-3.6-2.2*a1.x,-1.0-.7*a1.y,0.);
    #elif MODE==2
      v=vec3(-.9,-8.6-1.6*a1.y,0.);
    #else
      v=vec3(-.05-.1*a1.x,.05*(a1.y-.3),0.);
    #endif
      vec3 p; p.z=z; p.x=a0.x*bx*2.+v.x*uT; p.y=a0.y*uBox.y*sc+v.y*uT; p.x+=.35*sin(uT*(.6+a1.z)+a1.w*30.)*a1.x; p.y+=.12*sin(uT*(.9+a1.y)+a1.x*30.); float cx=uCamX; p.x=cx+mod(p.x-cx+bx,2.*bx)-bx; p.y=mod(p.y,uBox.y*sc)-.05;
      vA=vis(uCamX+(p.x-uCamX)/sc,a0.w,z*.3)*(.35+.65*a1.w); if(vA<.004||abs(z)<.0){ gl_Position=vec4(2.,2.,2.,1.); return; } vec2 d=normalize(v.xy+1e-5); float s=uSz*(.5+a1.z)*(z>1.2?1.6:1.);
    #if MODE==1
      p.xy+=d*position.y*s*3.2+vec2(-d.y,d.x)*position.x*s;
    #elif MODE==2
      p.xy+=d*position.y*.17+vec2(-d.y,d.x)*position.x*s*sc;
    #else
      p.xy+=position.xy*s;
    #endif
      vP=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: COMMON + `uniform vec3 uCc; varying vec2 vU; varying float vA; varying vec3 vP; void main(){ if(uPass>1.5) discard; float r=length(vU); vec3 V=normalize(vP-uEye); float b=pow(max(dot(V,uSun),0.),24.);
    #if MODE==0
      float a=smoothstep(1.,.2,r)*vA; vec3 c=uCc*(uAmbT+uSunC*(.10+1.2*b));
    #elif MODE==1
      float a=smoothstep(1.,.1,r)*vA*.85; vec3 c=uCc*(uAmbT*1.3+uSunC*(.22+.5*b));
    #elif MODE==2
      float a=(1.-abs(vU.x))*smoothstep(1.,.2,abs(vU.y))*vA; vec3 c=uCc*(uAmbT*1.5+uHor*.6); for(int i=0;i<5;i++) if(uPL[i].w>0.){ vec3 l=uPL[i].xyz-vP; float d2=dot(l,l); c+=uPC[i]*.16*pow(1./(1.+d2/(uPL[i].w*uPL[i].w)),2.); } a*=.42;
    #else
      float a=exp(-r*r*5.)*vA; vec3 c=uCc*(.6+.4*sin(uT*4.+vP.x*9.));
    #endif
      gl_FragColor=vec4(c*a,a*
    #if MODE==1
      .8
    #else
      .0
    #endif
      ); }` }), 72); }
// sparks: rows [ [x,y,z,t0], [vx,vy,vz,life], [gravity,size,r,_] ] ballistic streaks
export const sparks = (C, rows) => mesh(inst(rows, ['a0', 'a1', 'a2']), new T.ShaderMaterial({ ...BL, uniforms: { ...C }, vertexShader: VCOMMON + `attribute vec4 a0,a1,a2; varying vec2 vU; varying float vK; void main(){ float t=uT-a0.w; float k=t/a1.w; if(k<0.||k>1.){ gl_Position=vec4(2.,2.,2.,1.); return; } vec3 p=a0.xyz+a1.xyz*t+vec3(.10*sin(t*7.+a2.z*40.)*a2.w,-.5*a2.x*t*t,0.); if(a2.x>1.) p.y=max(p.y,.01); vec2 v=a1.xy+vec2(0.,-a2.x*t); float L=length(v); v/=max(L,.01); p.xy+=v*position.y*(a2.y+L*.010)+vec2(-v.y,v.x)*position.x*a2.y; vU=position.xy; vK=k; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
  fragmentShader: COMMON + `varying vec2 vU; varying float vK; void main(){ float a=exp(-dot(vU,vU)*3.)*(1.-vK*vK); vec3 c=mix(vec3(9.,5.6,2.2),vec3(5.,1.1,.12),smoothstep(0.,.7,vK)); gl_FragColor=vec4(c*a,0.); }` }), 73);
// light rings below the feet in space: rows [ [x,z,t0,side] ]
export const rings = (C, rows) => mesh(inst(rows.map(r => [r]), ['a0']), new T.ShaderMaterial({ ...BL, uniforms: { ...C }, vertexShader: VCOMMON + `attribute vec4 a0; varying vec2 vU; varying float vK; void main(){ float t=uT-a0.z; vK=t; if(t<0.||t>2.6||uU<10.95){ gl_Position=vec4(2.,2.,2.,1.); return; } float s=.95; vU=position.xy; vec3 p=vec3(a0.x+position.x*s,.004,a0.y-position.y*s*1.6); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
  fragmentShader: COMMON + `varying vec2 vU; varying float vK; void main(){ float r=length(vU); float R=.12+vK*.42; float a=exp(-pow((r-R)*(16.-vK*4.),2.))*exp(-vK*1.5)*.9+exp(-r*r*40.)*exp(-vK*1.1)*1.6+exp(-pow((r-R*.55)*22.,2.))*exp(-vK*2.2)*.5; a*=smoothstep(1.,.8,r)*smoothstep(0.,.05,vK); gl_FragColor=vec4(vec3(.35,.72,1.5)*a*1.3,0.); }` }), 62);
export const birds = (C, rows) => mesh((() => { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, -.18, 0, 0, -.30, 0, 0, .34, 1, 0, -.18, -.5, .0, .22, .5, 0, .22], 3)); g.setIndex([0, 1, 4, 1, 2, 4, 1, 3, 5, 1, 5, 2]); g.setAttribute('a0', new T.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r[0])), 4)); g.setAttribute('a1', new T.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r[1])), 4)); g.instanceCount = rows.length; return g; })(), new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...C }, vertexShader: VCOMMON + `attribute vec4 a0,a1; varying vec3 vP; void main(){ vec3 a9=a0.xyz; a9.x+=a1.y*uT; float q0=qx(a9); if(q0<a1.z-1.||q0>a1.w+1.){ gl_Position=vec4(2.,2.,2.,1.); return; } float f=sin(uT*7.5+a0.w*20.); vec3 p=position; float w=abs(p.x); p.y=w*f*.55-w*w*.12+.08*f; p.x*=1.-.12*abs(f); vec3 b=vec3(p.z*.45+p.x*.20,p.y+p.x*.10,p.x*.9)*a1.x*2.; vec3 c=a0.xyz; c.x+=a1.y*(uT); c.y+=.12*sin(uT*.8+a0.w*9.); vP=c+b; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`, fragmentShader: COMMON + `varying vec3 vP; void main(){ gl_FragColor=vec4(fogged(vec3(.02,.018,.02)+uAmbB*.15,vP),1.); }` }), 40);
export function blades(C, rows, { reg, colA, colB, type = 0, width = .012, fg = false }) { const g = new T.InstancedBufferGeometry(), S = type === 1 ? 9 : 6, p = [], ix = []; for (let i = 0; i <= S; i++) { p.push(-1, i / S, 0, 1, i / S, 0); if (i < S) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.setAttribute('a0', new T.InstancedBufferAttribute(new Float32Array(rows.flat()), 4)); g.instanceCount = rows.length;
  const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...C, uReg: { value: new T.Vector4(...reg, 0, 0) }, uGrow: { value: 1 }, uA: { value: new T.Vector3(...colA) }, uB: { value: new T.Vector3(...colB) }, uWd: { value: width } }, defines: { TYPE: type },
    vertexShader: VCOMMON + REG + `attribute vec4 a0; uniform float uWd; varying vec3 vP,vN; varying float vY,vR; void main(){ float v=vis(qx(vec3(a0.x,0.,a0.y)),h11(a0.w*77.),a0.y); if(v<.01){ gl_Position=vec4(2.,2.,2.,1.); return; } float y=position.y,h=a0.z*v*v*(3.-2.*v),r=a0.w; float an=r*43.; vec2 bd=vec2(cos(an),sin(an))*(.12+.38*h11(r*31.));
    #if TYPE==1
      bd*=.35; float w=y<.74?.16:.16+1.25*pow(max(0.,sin((y-.74)/.26*3.05)),.7); bd.x+=.10; float bend=y*y*(1.+.8*y*y);
    #elif TYPE==2
      float w=.6*(1.-.5*y); float bend=y*y;
    #else
      float w=(1.-y*y*y)*smoothstep(-.4,.35,y); float bend=y*y;
    #endif
      float gw=sin(a0.x*.75+a0.y*.5-uT*2.1)*.5+.5; float wd=uWind*(.10+.22*gw*gw)*(.8+.4*sin(uT*4.+r*50.)); vec3 p=vec3(a0.x,gh(a0.xy)-.02,a0.y); p.x+=(bd.x-wd)*h*bend; p.z+=bd.y*h*bend*.6; p.y+=h*y*(1.-.35*dot(bd,bd)*y-.25*wd*wd*y); float tw=cos(an*1.7)*.35+.75; p.x+=position.x*uWd*w*tw*(.7+.6*r); vP=p; vY=y; vR=r; vN=normalize(vec3(sin(an)*.5+position.x*.4,.55,.75)); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: COMMON + `uniform vec3 uA,uB; varying vec3 vP,vN; varying float vY,vR; void main(){ if(uPass>.5&&uPass<1.5){ gl_FragColor=vec4(1.); return; } if(uPass>1.5) discard; vec3 a=mix(uA,uB,clamp(vY*1.1+(vR-.5)*.5,0.,1.)); float ao=mix(.28,1.,smoothstep(0.,.55,vY)); vec3 c=lit(vP,normalize(vN),a,.12,1.*vY+.12,${fg ? '1.' : 'mix(shadow(vP,vec3(0,1,0)),1.,.15)'})*ao; gl_FragColor=vec4(fogged(c,vP),1.); }` })); m.frustumCulled = false; if (fg) m.layers.set(2); return m; }
