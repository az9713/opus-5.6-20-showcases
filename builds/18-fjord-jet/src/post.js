import * as T from 'three';
import { COMMON, FSQ_VS } from './glsl.js';
export class Post {
  constructor(r, U) {
    this.r = r; this.U = U; this.scene = new T.Scene(); this.cam = new T.Camera(); this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const mk = (fs, uniforms, o = {}) => new T.ShaderMaterial({ vertexShader: FSQ_VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...o });
    this.tx = { value: null }; this.px = { value: new T.Vector2() }; this.bl = { value: null };
    const REC = `uniform mat4 uInvVP,uPrevVP,uJetInv,uJetM,uJetPrev; vec3 wpos(vec2 uv,float z){ vec4 a=uInvVP*vec4(vec3(uv,z)*2.0-1.0,1.0); return a.xyz/a.w; } float jetMask(vec3 P){ vec3 q=(uJetInv*vec4(P,1.0)).xyz; return step(abs(q.x),6.5)*step(-1.6,q.y)*step(q.y,4.2)*step(-9.4,q.z)*step(q.z,8.2); }`;
    // solid scene copy with depth. Alpha keeps a mask of the jet.
    this.copy = mk(COMMON + REC + `varying vec2 vUv; uniform sampler2D uScene,uDepth; void main(){ vec3 c=texture(uScene,vUv).rgb; float z=texture(uDepth,vUv).r; gl_FragDepth=z; c=clamp(c,0.0,60.0); if(any(isnan(c))) c=vec3(0.0); vec3 P=wpos(vUv,z); gl_FragColor=vec4(c,z<0.99999&&P.y>0.02?jetMask(P):0.0); }`, U, { depthTest: true, depthWrite: true, depthFunc: T.AlwaysDepth });
    this.blit = mk(`varying vec2 vUv; uniform sampler2D tx; void main(){ gl_FragColor=texture2D(tx,vUv); }`, { tx: this.tx });
    // camera motion blur. The jet stays sharp.
    this.blur = mk(COMMON + REC + `varying vec2 vUv; uniform sampler2D tx,uDepth; uniform vec4 uHz0,uHz1; uniform float uBlur,uThr;
      void main(){ vec2 uv=vUv; float asp=uRes.x/uRes.y; { vec2 a=uHz0.xy,b=uHz0.zw,p=uv; a.x*=asp; b.x*=asp; p.x*=asp; vec2 d=b-a; float l=dot(d,d); if(uHz1.x>0.0&&l>1e-6){ float h=clamp(dot(p-a,d)/l,0.0,1.0); float w=exp(-pow(length(p-a-d*h)/(uHz1.x*(0.8+h)),2.0)*1.6)*(1.0-h)*smoothstep(0.0,0.08,h); vec2 n=texture(uWN,p*2.2/max(uHz1.x*14.0,0.2)+vec2(0.0,uTime*1.7)).rg; if(texture(tx,uv+n*0.006*w).a<0.5) uv+=n*0.006*w*uThr; } }
        vec4 c=textureLod(tx,uv,0.0); if(c.a>0.5||uBlur<=0.0){ gl_FragColor=vec4(c.rgb,1.0); return; }
        float wk=1.0; float z=texture(uDepth,uv).r; vec3 P=wpos(uv,z),d=normalize(P-uCam); if(z>0.99999) P=uCam+d*5000.0; if(d.y<0.0){ float t=-uCam.y/d.y; if(t<length(P-uCam)) { P=uCam+d*t; wk=mix(0.10,0.34,smoothstep(4.0,24.0,uCam.y)); } }
        vec4 q=uPrevVP*vec4(P,1.0); vec2 v=(uv-(q.xy/q.w*0.5+0.5))*uBlur*wk; if(q.w<=0.0) v=vec2(0.0); float l=length(v*vec2(asp,1.0)); if(l>0.05) v*=0.05/l; if(l*uRes.y<0.7){ gl_FragColor=vec4(c.rgb,1.0); return; }
        float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715)))); vec3 s=c.rgb*0.6; float w=0.6; for(int i=0;i<11;i++){ vec4 k=textureLod(tx,uv+v*((float(i)+j)/11.0-0.5),0.0); float g=1.0-step(0.5,k.a); s+=min(k.rgb,vec3(6.0))*g; w+=g; } gl_FragColor=vec4(s/w,1.0); }`, { ...U, tx: this.tx, uBlur: this.kBlur = { value: 1 } });
    this.down = mk(`varying vec2 vUv; uniform sampler2D tx; uniform vec2 px; uniform float first;
      vec3 s(vec2 o){ vec3 c=min(texture2D(tx,vUv+o*px).rgb,vec3(20.0)); if(first>0.5){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(0.95,2.6,l); c/=1.0+l*0.05; } return c; }
      void main(){ vec3 c=s(vec2(0))*0.25+(s(vec2(1,1))+s(vec2(-1,1))+s(vec2(1,-1))+s(vec2(-1,-1)))*0.125+(s(vec2(2,0))+s(vec2(-2,0))+s(vec2(0,2))+s(vec2(0,-2)))*0.0625; gl_FragColor=vec4(c,1.0); }`, { tx: this.tx, px: this.px, first: this.first = { value: 0 } });
    this.up = mk(`varying vec2 vUv; uniform sampler2D tx; uniform vec2 px; void main(){ vec3 c=texture2D(tx,vUv).rgb*0.25; c+=(texture2D(tx,vUv+px*vec2(1,0)).rgb+texture2D(tx,vUv-px*vec2(1,0)).rgb+texture2D(tx,vUv+px*vec2(0,1)).rgb+texture2D(tx,vUv-px*vec2(0,1)).rgb)*0.125; c+=(texture2D(tx,vUv+px).rgb+texture2D(tx,vUv-px).rgb+texture2D(tx,vUv+px*vec2(1,-1)).rgb+texture2D(tx,vUv+px*vec2(-1,1)).rgb)*0.0625; gl_FragColor=vec4(c*0.85,1.0); }`, { tx: this.tx, px: this.px }, { blending: T.AdditiveBlending, transparent: true });
    this.final = mk(COMMON + `varying vec2 vUv; uniform sampler2D tx,bl; uniform vec2 px; uniform float uFlash,uFade,uSunG; uniform vec2 uSunS;
      vec3 tone(vec3 x){ float l=dot(x,vec3(0.2126,0.7152,0.0722)); x=max(mix(vec3(l),x,1.12),0.0); x*=1.0; vec3 y=(x*(2.40*x+0.03))/(x*(2.22*x+0.70)+0.17); y=pow(clamp(y,0.0,1.0),vec3(1.0/2.2)); return y; }
      vec3 at(vec2 u){ return tone(texture(tx,u).rgb+texture(bl,u).rgb*0.22); }
      float lu(vec3 c){ return dot(c,vec3(0.299,0.587,0.114)); }
      void main(){ vec2 u=vUv; vec3 M=at(u); vec3 a=at(u+px*vec2(-1,-1)),b=at(u+px*vec2(1,-1)),c=at(u+px*vec2(-1,1)),d=at(u+px*vec2(1,1));
        float la=lu(a),lb=lu(b),lc=lu(c),ld=lu(d),lm=lu(M); float mn=min(lm,min(min(la,lb),min(lc,ld))),mx=max(lm,max(max(la,lb),max(lc,ld)));
        if(mx-mn>max(0.04,mx*0.11)){ vec2 dr=vec2(-((la+lb)-(lc+ld)),(la+lc)-(lb+ld)); float rd=max((la+lb+lc+ld)*0.03125,0.0078); float rm=1.0/(min(abs(dr.x),abs(dr.y))+rd); dr=clamp(dr*rm,-8.0,8.0)*px; vec3 A=0.5*(at(u+dr*(1.0/3.0-0.5))+at(u+dr*(2.0/3.0-0.5))); vec3 B=A*0.5+0.25*(at(u-dr*0.5)+at(u+dr*0.5)); float lB=lu(B); M=(lB<mn||lB>mx)?A:B; } else M+=(M-(a+b+c+d)*0.25)*0.25;
        vec2 e=(vUv-uSunS)*vec2(uRes.x/uRes.y,1.0); M+=vec3(1.0,0.56,0.26)*uSunG*0.6*exp(-dot(e,e)*2.2)*(1.0-M*0.75);
        vec2 v=vUv-0.5; M*=1.0-dot(v,v)*0.42; M=mix(M,vec3(1.0,0.98,0.94),uFlash)*uFade; M+=(hash1(gl_FragCoord.x*0.31+gl_FragCoord.y*17.3)-0.5)/255.0; gl_FragColor=vec4(M,1.0); }`, { ...U, tx: this.tx, bl: this.bl, px: this.px, uFlash: this.flash = { value: 0 }, uFade: this.fade = { value: 1 }, uSunS: this.sunS = { value: new T.Vector2() }, uSunG: this.sunG = { value: 0 } });
    this.mips = [];
  }
  size(w, h, msaa) {
    const hf = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
    for (const t of [this.scn, this.main, this.grab, this.mir, this.bb, ...this.mips]) t?.dispose();
    this.scn = new T.WebGLRenderTarget(w, h, { ...hf, samples: msaa, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) });
    this.main = new T.WebGLRenderTarget(w, h, { ...hf, depthBuffer: true }); this.bb = new T.WebGLRenderTarget(w, h, { ...hf, depthBuffer: false }); this.grab = new T.WebGLRenderTarget(w, h, { ...hf, depthBuffer: false }); this.mir = new T.WebGLRenderTarget(Math.round(w * .6), Math.round(h * .6), { ...hf, depthBuffer: true });
    this.mips = []; let a = w >> 1, b = h >> 1; for (let i = 0; i < 6; i++) { this.mips.push(new T.WebGLRenderTarget(Math.max(a, 2), Math.max(b, 2), { ...hf, depthBuffer: false })); a >>= 1; b >>= 1; }
    this.w = w; this.h = h; const U = this.U; U.uRes.value.set(w, h); U.uScene.value = this.scn.texture; U.uDepth.value = this.scn.depthTexture; U.uGrab.value = this.grab.texture; U.uMirror.value = this.mir.texture;
  }
  draw(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.scene, this.cam); }
  copyScene() { this.draw(this.copy, this.main); this.tx.value = this.scn.texture; this.draw(this.blit, this.grab); }
  finish(out) {
    this.tx.value = this.main.texture; this.draw(this.blur, this.bb); let src = this.bb; this.first.value = 1;
    for (const m of this.mips) { this.tx.value = src.texture; this.px.value.set(1 / src.width, 1 / src.height); this.draw(this.down, m); this.first.value = 0; src = m; }
    for (let i = this.mips.length - 1; i > 0; i--) { const s = this.mips[i]; this.tx.value = s.texture; this.px.value.set(1 / s.width, 1 / s.height); this.draw(this.up, this.mips[i - 1]); }
    this.tx.value = this.bb.texture; this.bl.value = this.mips[0].texture; this.px.value.set(1 / this.w, 1 / this.h); this.draw(this.final, out);
  }
}
