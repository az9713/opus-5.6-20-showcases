// small WebGL2 helper. One context for each thread picture.
export const COL = { coral: [.937, .325, .255], amber: [.965, .70, .16], leaf: [.21, .66, .33], blue: [.23, .44, .93], pink: [.95, .47, .73], lime: [.70, .87, .33], deep: [.02, .27, .17], forest: [.03, .15, .105], cream: [.96, .93, .72], green: [.05, .47, .28] };
export const GLSL = `#version 300 es
precision highp float; precision highp int;
#define PI 3.14159265
float h1(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
float h2(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float sq(float x){ return x*x; }
`;
export function ctx(canvas, o = {}) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, depth: true, powerPreference: 'high-performance', preserveDrawingBuffer: false, ...o });
  if (!gl) return null;
  const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, GLSL + s); gl.compileShader(x); return x; };
  const api = {
    gl, canvas,
    prog(vs, fs) {
      const p = gl.createProgram(), a = sh(gl.VERTEX_SHADER, vs), b = sh(gl.FRAGMENT_SHADER, fs);
      gl.attachShader(p, a); gl.attachShader(p, b); gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error([gl.getShaderInfoLog(a), gl.getShaderInfoLog(b), gl.getProgramInfoLog(p)].join('\n'));
      const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const q = gl.getActiveUniform(p, i), n = q.name.replace('[0]', ''); u[n] = [gl.getUniformLocation(p, q.name), q.type, q.size]; }
      return { p, attr: n => gl.getAttribLocation(p, n), use(v) { gl.useProgram(p); for (const n in v) { const q = u[n]; if (!q) continue; const [l, t] = q, x = v[n]; t === gl.FLOAT ? (x.length ? gl.uniform1fv(l, x) : gl.uniform1f(l, x)) : t === gl.FLOAT_VEC2 ? gl.uniform2fv(l, x) : t === gl.FLOAT_VEC3 ? gl.uniform3fv(l, x) : t === gl.FLOAT_VEC4 ? gl.uniform4fv(l, x) : gl.uniform1i(l, x); } } };
    },
    // interleaved float buffer: layout [[location, size], ...]
    vao(data, layout, index, div = 0, base) {
      const v = base || gl.createVertexArray(); gl.bindVertexArray(v); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      const st = layout.reduce((a, l) => a + l[1], 0) * 4; let o = 0; for (const [l, n] of layout) { if (l >= 0) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, st, o); gl.vertexAttribDivisor(l, div); } o += n * 4; }
      if (index) { gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW); }
      gl.bindVertexArray(null); return v;
    },
    quad: null,
    full(P, u) { api.quad ||= api.vao(new Float32Array([-1, -1, 3, -1, -1, 3]), [[0, 2]]); P.use(u); gl.bindVertexArray(api.quad); gl.drawArrays(gl.TRIANGLES, 0, 3); },
    begin(c) { gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(...c); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); },
  };
  return api;
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
