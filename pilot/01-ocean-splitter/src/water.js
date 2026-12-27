// ONE source for the shape of the water and the seabed. The text below is GLSL that uses only floats.
// It goes into the shaders unchanged, and toJS() turns the same text into JavaScript for the collisions.
export const WATER_UNIFORMS = ['uTime','uW','uLf','uLb','uLean','uBend','uPin','uPinT','uPinR','uPinY','uPinL','uSurfT','uSurfY','uSurfA','uSurfS'];
export const WATER_SRC = `
float capf(float x){ float c=1.0-clamp(x,0.0,1.0); return sqrt(max(1.0-c*c,0.0)); }
float waterEnv(float t){ return capf((t+uLb)/26.0)*capf((uLf-t)/70.0); }
float waterMid(float t){ return uBend*smoothstep(14.0,120.0,abs(t))*(15.0*sin(t*0.021+0.4)+6.0*sin(t*0.047)); }
float waterCrest(float t,float s){
  return 40.0+2.4*sin(t*0.071+s*1.7)+1.5*sin(t*0.19+s*4.1+uTime*0.25)+0.8*sin(t*0.43-s*2.0-uTime*0.4)+0.35*sin(t*1.1+s+uTime*0.7);
}
float waterHalf(float t,float y,float s){
  float e=waterEnv(t);
  float h=clamp(y/40.0,0.0,1.1);
  float k=clamp(uW/10.0,0.0,1.0);
  float w=uW*e;
  w+=k*e*(2.3*sin(t*0.052+s*1.3)+1.3*sin(t*0.121+s*2.6)+0.55*sin(t*0.29+y*0.10+s*0.7+uTime*0.35)+0.22*sin(t*0.73-y*0.17+uTime*0.8));
  w+=k*e*(9.0*h*(1.0-h)+2.5*h);
  w-=(0.10+uLean)*w*h*h*1.0;
  w-=k*e*2.6*exp(-max(y,0.0)*0.42)*(1.0+0.45*sin(t*0.37+s+0.3*sin(t*0.9)));
  float g=uPin*exp(-pow(abs((t-uPinT)/uPinL),2.4));
  float q=(y-uPinY)/uPinR;
  float ring=uPinR*sqrt(max(1.0-q*q,0.10))*(1.0+0.05*sin(y*0.8+s*2.0+uTime*0.6));
  w=mix(w,ring,clamp(g,0.0,1.0));
  float a=uSurfA*max(s*uSurfS,0.0)*exp(-pow(abs((t-uSurfT-6.0)/26.0),2.0));
  float d=y-uSurfY-1.1*sin(t*0.33)-0.5*sin(t*0.81+uTime);
  w-=a*(1.0-smoothstep(-2.6,1.4,d))*(0.45+0.55*smoothstep(-16.0,-1.0,d));
  return max(w,0.0);
}
float bedH(float x,float z){
  return 0.42*sin(x*0.071+1.0)*cos(z*0.063)+0.22*sin(x*0.17+z*0.13)+0.10*sin(x*0.41-z*0.33+0.5*sin(z*0.2))+0.06*sin(z*0.7+0.6*sin(x*0.31));
}
`;
const H = {
  sin: Math.sin, cos: Math.cos, exp: Math.exp, sqrt: Math.sqrt, abs: Math.abs, min: Math.min, max: Math.max, pow: Math.pow, floor: Math.floor,
  clamp: (x, a, b) => Math.min(Math.max(x, a), b), mix: (a, b, t) => a + (b - a) * t,
  smoothstep: (a, b, x) => { x = Math.min(Math.max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x); },
};
export function makeWaterJS(U) {
  let js = WATER_SRC.replace(/float (\w+)\(([^)]*)\)\{/g, (m, n, a) => `function ${n}(${a.replace(/float /g, '')}){`).replace(/\bfloat /g, 'let ');
  js = js.replace(/\bu[A-Z]\w*/g, n => `U.${n}.value`);
  return new Function('U', 'H', `const {${Object.keys(H)}}=H;${js};return {waterEnv,waterMid,waterCrest,waterHalf,bedH}`)(U, H);
}
