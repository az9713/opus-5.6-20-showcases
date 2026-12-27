import * as T from 'three';
import { COMMON, FSQ_VS } from './glsl.js';
export class Post {
  constructor(r, U) {
    this.r = r; this.U = U; this.scene = new T.Scene(); this.cam = new T.Camera(); this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const mk = (fs, uniforms, o = {}) => new T.ShaderMaterial({ vertexShader: FSQ_VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...o });
    this.tx = { value: null }; this.px = { value: new T.Vector2() }; this.bl = { value: null };
    // scene copy with depth. If the camera is in the water, the water colour goes on here.
    this.copy = mk(COMMON + `varying vec2 vUv; uniform sampler2D uScene,uDepth; uniform vec2 uNF; uniform vec3 uFwd; uniform mat4 uInvVP;
      void main(){ vec3 c=texture(uScene,vUv).rgb; float z=texture(uDepth,vUv).r; gl_FragDepth=z;
        if(uUnder>0.5){ vec4 a=uInvVP*vec4(vUv*2.0-1.0,1.0,1.0),b=uInvVP*vec4(vUv*2.0-1.0,-1.0,1.0); vec3 d=normalize(a.xyz/a.w-b.xyz/b.w);
          float L=lin(z,uNF.x,uNF.y)/max(dot(d,uFwd),0.05); if(z>0.99999) L=600.0;
          vec3 g=waterGlow(d,SEA-uCam.y); vec3 k=SIGMA*vec3(0.75,0.95,1.0)*1.05;
          c=c*exp(-k*L)+g*(1.0-exp(-k*max(L-3.5,0.0)*1.3)); }
        gl_FragColor=vec4(c,1.0); }`, U, { depthTest: true, depthWrite: true, depthFunc: T.AlwaysDepth });
    this.blit = mk(`varying vec2 vUv; uniform sampler2D tx; void main(){ gl_FragColor=texture2D(tx,vUv); }`, { tx: this.tx });
    this.down = mk(`varying vec2 vUv; uniform sampler2D tx; uniform vec2 px; uniform float first;
      vec3 s(vec2 o){ vec3 c=min(texture2D(tx,vUv+o*px).rgb,vec3(24.0)); if(first>0.5){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(0.80,2.2,l); c/=1.0+l*0.05; } return c; }
      void main(){ vec3 c=s(vec2(0))*0.25+(s(vec2(1,1))+s(vec2(-1,1))+s(vec2(1,-1))+s(vec2(-1,-1)))*0.125+(s(vec2(2,0))+s(vec2(-2,0))+s(vec2(0,2))+s(vec2(0,-2)))*0.0625; gl_FragColor=vec4(c,1.0); }`, { tx: this.tx, px: this.px, first: this.first = { value: 0 } });
    this.up = mk(`varying vec2 vUv; uniform sampler2D tx; uniform vec2 px;
      void main(){ vec3 c=texture2D(tx,vUv).rgb*0.25; c+=(texture2D(tx,vUv+px*vec2(1,0)).rgb+texture2D(tx,vUv-px*vec2(1,0)).rgb+texture2D(tx,vUv+px*vec2(0,1)).rgb+texture2D(tx,vUv-px*vec2(0,1)).rgb)*0.125;
      c+=(texture2D(tx,vUv+px).rgb+texture2D(tx,vUv-px).rgb+texture2D(tx,vUv+px*vec2(1,-1)).rgb+texture2D(tx,vUv+px*vec2(-1,1)).rgb)*0.0625; gl_FragColor=vec4(c*0.85,1.0); }`, { tx: this.tx, px: this.px }, { blending: T.AdditiveBlending, transparent: true });
    this.final = mk(COMMON + `varying vec2 vUv; uniform sampler2D tx,bl; uniform vec2 px; uniform float uFlash,uDrip;
      vec3 tone(vec3 x){ x*=1.02; float l=dot(x,vec3(0.2126,0.7152,0.0722)); x=mix(vec3(l),x,1.10); x=max(x,0.0); vec3 y=(x*(2.35*x+0.10))/(x*(2.20*x+0.72)+0.16); return pow(clamp(y,0.0,1.0),vec3(1.0/2.2)); }
      vec3 at(vec2 u){ return tone(texture(tx,u).rgb+texture(bl,u).rgb*0.30); }
      float lu(vec3 c){ return dot(c,vec3(0.299,0.587,0.114)); }
      void main(){ vec2 u=vUv;
        if(uUnder>0.5) u+=vec2(sin(u.y*9.0+uTime*1.1),cos(u.x*8.0+uTime*0.9))*0.0012;
        // water that runs over the eye after the camera touches water
        if(uDrip>0.01){ vec2 q=texture(uWN,vec2(vUv.x*0.55,vUv.y*0.22+uTime*0.06)).rg; u=clamp(u+q*0.013*uDrip,0.001,0.999); }
        vec3 M=at(u); vec3 a=at(u+px*vec2(-1,-1)),b=at(u+px*vec2(1,-1)),c=at(u+px*vec2(-1,1)),d=at(u+px*vec2(1,1));
        float la=lu(a),lb=lu(b),lc=lu(c),ld=lu(d),lm=lu(M); float mn=min(lm,min(min(la,lb),min(lc,ld))),mx=max(lm,max(max(la,lb),max(lc,ld)));
        if(mx-mn>max(0.04,mx*0.11)){ vec2 dr=vec2(-((la+lb)-(lc+ld)),(la+lc)-(lb+ld)); float rd=max((la+lb+lc+ld)*0.03125,0.0078); float rm=1.0/(min(abs(dr.x),abs(dr.y))+rd); dr=clamp(dr*rm,-8.0,8.0)*px;
          vec3 A=0.5*(at(u+dr*(1.0/3.0-0.5))+at(u+dr*(2.0/3.0-0.5))); vec3 B=A*0.5+0.25*(at(u-dr*0.5)+at(u+dr*0.5)); float lB=lu(B); M=(lB<mn||lB>mx)?A:B; }
        else M+=(M-(a+b+c+d)*0.25)*0.30;
        vec2 v=vUv-0.5; M*=1.0-dot(v,v)*0.34; M=mix(M,vec3(0.93,0.99,1.0),uFlash);
        M+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-0.5)/255.0;
        gl_FragColor=vec4(M,1.0); }`, { ...U, tx: this.tx, bl: this.bl, px: this.px, uFlash: this.flash = { value: 0 }, uDrip: this.drip = { value: 0 } });
    this.mips = [];
  }
  size(w, h) {
    const hf = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
    for (const t of [this.scn, this.main, this.grab, ...this.mips]) t?.dispose();
    this.scn = new T.WebGLRenderTarget(w, h, { ...hf, samples: this.msaa ?? 4, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) });
    this.main = new T.WebGLRenderTarget(w, h, { ...hf, depthBuffer: true });
    this.grab = new T.WebGLRenderTarget(w, h, { ...hf, depthBuffer: false });
    this.mips = []; let a = w >> 1, b = h >> 1; for (let i = 0; i < 6; i++) { this.mips.push(new T.WebGLRenderTarget(Math.max(a, 2), Math.max(b, 2), { ...hf, depthBuffer: false })); a >>= 1; b >>= 1; }
    this.w = w; this.h = h; this.U.uRes.value.set(w, h); this.U.uScene.value = this.scn.texture; this.U.uDepth.value = this.scn.depthTexture; this.U.uGrab.value = this.grab.texture;
  }
  draw(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.scene, this.cam); }
  copyScene() { this.draw(this.copy, this.main); }
  grabMain() { this.tx.value = this.main.texture; this.draw(this.blit, this.grab); }
  finish() {
    let src = this.main; this.first.value = 1;
    for (const m of this.mips) { this.tx.value = src.texture; this.px.value.set(1 / src.width, 1 / src.height); this.draw(this.down, m); this.first.value = 0; src = m; }
    for (let i = this.mips.length - 1; i > 0; i--) { const s = this.mips[i]; this.tx.value = s.texture; this.px.value.set(1 / s.width, 1 / s.height); this.draw(this.up, this.mips[i - 1]); }
    this.tx.value = this.main.texture; this.bl.value = this.mips[0].texture; this.px.value.set(1 / this.w, 1 / this.h); this.draw(this.final, null);
  }
}
