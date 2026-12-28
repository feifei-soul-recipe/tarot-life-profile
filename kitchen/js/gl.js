/* 小型 WebGL2 工具：數學、著色器、貼圖、畫布。不依賴任何外部程式庫。 */
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const v3 = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  mul: (a, s) => [a[0] * s, a[1] * s, a[2] * s],
  mad: (a, b, s) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: (a) => Math.hypot(a[0], a[1], a[2]),
  norm: (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  mix: (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)],
};
const D = Math.PI / 180;
export const quat = {
  id: () => [0, 0, 0, 1],
  axis: (a, deg) => { const h = deg * D / 2, s = Math.sin(h), n = v3.norm(a); return [n[0] * s, n[1] * s, n[2] * s, Math.cos(h)]; },
  mul: (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]],
  // 順序與建模程式相同：先 Z、再 X、最後 Y（角度）
  euler: (x, y, z) => quat.mul(quat.axis([0, 1, 0], y), quat.mul(quat.axis([1, 0, 0], x), quat.axis([0, 0, 1], z))),
  // 由三個互相垂直的方向組成：物體自己的 x、y、z 軸各指向哪裡
  basis: (x, y, z) => { const t = x[0] + y[1] + z[2]; let q; if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4]; } else if (x[0] > y[1] && x[0] > z[2]) { const s = Math.sqrt(1 + x[0] - y[1] - z[2]) * 2; q = [s / 4, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; } else if (y[1] > z[2]) { const s = Math.sqrt(1 + y[1] - x[0] - z[2]) * 2; q = [(y[0] + x[1]) / s, s / 4, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; } else { const s = Math.sqrt(1 + z[2] - x[0] - y[1]) * 2; q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4, (x[1] - y[0]) / s]; } return q; },
  slerp: (a, b, t) => { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3], s = 1; if (d < 0) { d = -d; s = -1; } let k0 = 1 - t, k1 = t * s; if (d < 0.9995) { const o = Math.acos(d), i = 1 / Math.sin(o); k0 = Math.sin((1 - t) * o) * i; k1 = Math.sin(t * o) * i * s; } const q = [0, 1, 2, 3].map((i) => a[i] * k0 + b[i] * k1), l = Math.hypot(...q); return q.map((x) => x / l); },
  rot: (q, v) => { const u = [q[0], q[1], q[2]], t = v3.mul(v3.cross(u, v), 2); return v3.add(v3.mad(v, t, q[3]), v3.cross(u, t)); },
};
export const m4 = {
  mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; },
  persp(fovy, asp, n, f) { const t = 1 / Math.tan(fovy * D / 2); return new Float32Array([t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); },
  look(e, t, up = [0, 1, 0]) { const z = v3.norm(v3.sub(e, t)), x = v3.norm(v3.cross(up, z)), y = v3.cross(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -v3.dot(x, e), -v3.dot(y, e), -v3.dot(z, e), 1]); },
  trs(p, q, s) { const [x, y, z, w] = q, S = Array.isArray(s) ? s : [s, s, s]; return new Float32Array([(1 - 2 * (y * y + z * z)) * S[0], 2 * (x * y + z * w) * S[0], 2 * (x * z - y * w) * S[0], 0, 2 * (x * y - z * w) * S[1], (1 - 2 * (x * x + z * z)) * S[1], 2 * (y * z + x * w) * S[1], 0, 2 * (x * z + y * w) * S[2], 2 * (y * z - x * w) * S[2], (1 - 2 * (x * x + y * y)) * S[2], 0, p[0], p[1], p[2], 1]); },
  pt: (m, p) => { const w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; return [(m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w, (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w, (m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]) / w, w]; },
};
export class Node {
  constructor(o = {}) { this.pos = [0, 0, 0]; this.q = quat.id(); this.s = 1; this.on = true; this.parent = null; this.parts = []; Object.assign(this, o); }
  world() { const m = m4.trs(this.pos, this.q, this.s); return this.parent ? m4.mul(this.parent.world(), m) : m; }
  shown() { return this.on && (!this.parent || this.parent.shown()); }
}

export function createGL(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false });
  if (!gl) return null;
  gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear');
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  const G = { gl, canvas };

  G.program = (vs, fs, defs = {}) => {
    const head = '#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DShadow;\n' + Object.entries(defs).map(([k, v]) => `#define ${k} ${v}\n`).join('');
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const sh = gl.createShader(t); gl.shaderSource(sh, head + s); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS) && !gl.isContextLost()) { const log = gl.getShaderInfoLog(sh); throw new Error('著色器錯誤 ' + log + '\n' + (head + s).split('\n').map((l, i) => (i + 1) + ' ' + l).filter((_, i) => (log.match(/0:(\d+)/g) || []).some((m) => Math.abs(+m.slice(2) - i - 1) < 2)).join('\n')); }
      gl.attachShader(p, sh);
    }
    ['aP', 'aN', 'aU', 'aC', 'aS', 'aL', 'iP', 'iQ', 'iT'].forEach((n, i) => gl.bindAttribLocation(p, i, n));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error('連結錯誤 ' + gl.getProgramInfoLog(p));
    const u = {}; let unit = 0;
    for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) {
      const a = gl.getActiveUniform(p, i), name = a.name.replace(/\[0\]$/, ''), loc = gl.getUniformLocation(p, a.name);
      const T = a.type;
      if (T === gl.SAMPLER_2D || T === gl.SAMPLER_2D_SHADOW) { const k = unit++; gl.useProgram(p); gl.uniform1i(loc, k); u[name] = (t) => { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, t); gl.bindSampler(k, T === gl.SAMPLER_2D_SHADOW ? G.cmp : null); }; } else {
        u[name] = T === gl.FLOAT ? (a.size > 1 ? (v) => gl.uniform1fv(loc, v) : (v) => gl.uniform1f(loc, v)) : T === gl.FLOAT_VEC2 ? (v) => gl.uniform2fv(loc, v) : T === gl.FLOAT_VEC3 ? (v) => gl.uniform3fv(loc, v) : T === gl.FLOAT_VEC4 ? (v) => gl.uniform4fv(loc, v) : T === gl.INT ? (v) => gl.uniform1i(loc, v) : T === gl.FLOAT_MAT4 ? (v) => gl.uniformMatrix4fv(loc, false, v) : () => {};
      }
    }
    return { p, u, set(o) { for (const k in o) if (u[k] && o[k] != null) u[k](o[k]); return this; }, use() { gl.useProgram(p); return this; } };
  };
  G.cmp = gl.createSampler();
  for (const [k, v] of [[gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.samplerParameteri(G.cmp, k, v);

  const par = (min, mag, wrap) => { for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, min], [gl.TEXTURE_MAG_FILTER, mag], [gl.TEXTURE_WRAP_S, wrap], [gl.TEXTURE_WRAP_T, wrap]]) gl.texParameteri(gl.TEXTURE_2D, k, v); };
  G.texImage = (img, { srgb = false, wrap = true, mips = true } = {}) => {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img);
    par(mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR, gl.LINEAR, wrap ? gl.REPEAT : gl.CLAMP_TO_EDGE); if (mips) { gl.generateMipmap(gl.TEXTURE_2D); if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 6); }
    return t;
  };
  // 半精度浮點貼圖，可自備每一層（環境反射用）
  G.texHalf = (levels) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); levels.forEach((l, i) => gl.texImage2D(gl.TEXTURE_2D, i, gl.RGBA16F, l.w, l.h, 0, gl.RGBA, gl.FLOAT, l.d)); par(levels.length > 1 ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAX_LEVEL, levels.length - 1); return t; };
  G.loadImage = (url) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('載入失敗 ' + url)); i.src = url; });

  // 畫布：half 浮點；samples>0 時多重取樣後再合併
  G.target = (w, h, { samples = 0, depth = false, half = true, filter = gl.LINEAR } = {}) => {
    const fmt = half ? gl.RGBA16F : gl.RGBA8, tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, 1, fmt, w, h); par(filter, filter, gl.CLAMP_TO_EDGE);
    const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    let ms = null, rc = null, rd = null;
    if (depth) {
      const max = samples ? Math.max(0, ...gl.getInternalformatParameter(gl.RENDERBUFFER, fmt, gl.SAMPLES)) : 0, n = Math.min(samples, max);
      if (n) { ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, ms); rc = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rc); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, fmt, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, rc); }
      rd = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rd); n ? gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24, w, h) : gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rd);
    }
    const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
    return { w, h, tex, fb: ms || fb, ok, resolve() { if (!ms) return; gl.bindFramebuffer(gl.READ_FRAMEBUFFER, ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); }, free() { gl.deleteTexture(tex); gl.deleteFramebuffer(fb); if (ms) gl.deleteFramebuffer(ms); if (rc) gl.deleteRenderbuffer(rc); if (rd) gl.deleteRenderbuffer(rd); } };
  };
  G.shadowTarget = (n) => {
    const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, n, n); par(gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE);
    const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, tex, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
    return { tex, fb, w: n, h: n };
  };

  const emptyVAO = gl.createVertexArray();
  G.quad = () => { gl.bindVertexArray(emptyVAO); gl.drawArrays(gl.TRIANGLES, 0, 3); };       // 全螢幕三角形
  G.strip = (n) => { gl.bindVertexArray(emptyVAO); gl.drawArrays(gl.TRIANGLE_STRIP, 0, n); };
  G.points = (n) => { gl.bindVertexArray(emptyVAO); gl.drawArrays(gl.POINTS, 0, n); };
  const buf = (target, data, loc, n, type, norm) => { const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, data, gl.STATIC_DRAW); if (loc != null) { gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, type, !!norm, 0, 0); } return b; };
  G.mesh = ({ P, N, U, C, S, L, I }) => {
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    const bufs = [buf(gl.ARRAY_BUFFER, P, 0, 3, gl.FLOAT), N && buf(gl.ARRAY_BUFFER, N, 1, 3, gl.FLOAT), U && buf(gl.ARRAY_BUFFER, U, 2, 2, gl.FLOAT), C && buf(gl.ARRAY_BUFFER, C, 3, 4, gl.UNSIGNED_BYTE, true), S && buf(gl.ARRAY_BUFFER, S, 4, 1, gl.UNSIGNED_BYTE, true), L && buf(gl.ARRAY_BUFFER, L, 5, 2, gl.UNSIGNED_SHORT, true)];
    bufs.push(buf(gl.ELEMENT_ARRAY_BUFFER, I)); gl.bindVertexArray(null);
    const type = I instanceof Uint32Array ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, bpe = I.BYTES_PER_ELEMENT;
    return { vao, type, bpe, count: I.length, draw(start = 0, count = I.length) { gl.bindVertexArray(vao); gl.drawElements(gl.TRIANGLES, count, type, start * bpe); }, free() { gl.deleteVertexArray(vao); bufs.forEach((b) => b && gl.deleteBuffer(b)); } };
  };
  return G;
}

/* 頭髮：檔案裡是一根一根的線，這裡把每根變成一條細帶子，寬的那一面朝向看的人。法線的位置放的是髮絲的走向；比畫面一個點還細的，寬度補到一個點、亮度照比例減淡。顏色四格：深淺、減淡多少、被燈照到多少（事先算好的）、裡外 */
export function strands(h, eye) {
  const s = atob(h.b), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  const { n, k } = h, m = n * k, q = new Uint16Array(a.buffer, 0, m * 3), P = new Float32Array(m * 6), N = new Float32Array(m * 6), U = new Float32Array(m * 4), C = new Uint8Array(m * 8), I = new Uint32Array(n * (k - 1) * 6), at = (i) => [0, 1, 2].map((c) => q[i * 3 + c] / 65535 * h.sz[c] + h.lo[c]); let o = 0;
  for (let s = 0; s < n; s++) for (let j = 0; j < k; j++) {
    const i = s * k + j, p = at(i), t = v3.norm(v3.sub(at(Math.min(i + 1, s * k + k - 1)), at(Math.max(i - 1, s * k)))), b = v3.norm(v3.cross(t, v3.sub(eye, p))), u = j / (k - 1), w0 = a[m * 8 + s] * 1e-5 * (u < 0.1 ? 0.7 + u * 3 : u > 0.6 ? mix(1, 0.25, (u - 0.6) / 0.4) : 1), w = Math.max(w0, 0.00042);
    for (const e of [0, 1]) { const d = i * 2 + e; P.set(v3.mad(p, b, e ? w : -w), d * 3); N.set(t, d * 3); U[d * 2] = e * 2 - 1; U[d * 2 + 1] = u; C[d * 4] = a[m * 8 + n + s]; C[d * 4 + 1] = Math.round(255 * w0 / w); C[d * 4 + 2] = a[m * 7 + i]; C[d * 4 + 3] = a[m * 6 + i]; }
    if (j < k - 1) { const d = i * 2; I.set([d, d + 1, d + 2, d + 1, d + 3, d + 2], o); o += 6; }
  }
  return { P, N, U, C, I };
}

/* 讀取 assets/m/*.json：16 位元量化的幾何 */
export function decodeModel(j) {
  const s = atob(j.b), n = s.length, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = s.charCodeAt(i);
  return j.g.map((g) => {
    const u16 = (r) => new Uint16Array(a.buffer, r[0], r[1]), P = new Float32Array(g.n * 3), N = new Float32Array(g.n * 3), U = new Float32Array(g.n * 2), p = u16(g.P), o = new Int16Array(a.buffer, g.N[0], g.N[1]), u = u16(g.U);
    for (let i = 0; i < g.n; i++) {
      for (let k = 0; k < 3; k++) P[i * 3 + k] = p[i * 3 + k] / 65535 * g.sz[k] + g.lo[k];
      let x = o[i * 2] / 32767, y = o[i * 2 + 1] / 32767, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (t >= 0 ? 1 : -1); y = (1 - Math.abs(t)) * (y >= 0 ? 1 : -1); } const l = Math.hypot(x, y, z) || 1; N[i * 3] = x / l; N[i * 3 + 1] = y / l; N[i * 3 + 2] = z / l;
      U[i * 2] = u[i * 2] / 65535 * g.us[0] + g.ulo[0]; U[i * 2 + 1] = u[i * 2 + 1] / 65535 * g.us[1] + g.ulo[1];
    }
    const I = g.w === 2 ? u16(g.I) : new Uint32Array(a.buffer, g.I[0], g.I[1]);
    // 每一塊的半徑長寬高：最薄的方向朝上，掉進湯裡就會躺平浮著
    for (const c of g.pcs) { const lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = c.start; i < c.start + c.count; i++) for (let k = 0; k < 3; k++) { const v = P[I[i] * 3 + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } const h = lo.map((v, k) => (hi[k] - v) / 2); c.up = h[1] <= Math.min(h[0], h[2]) * 1.15 ? 1 : h[0] < h[2] ? 0 : 2; c.h = h[c.up]; c.w = (h[0] + h[1] + h[2] - c.h) / 2; }
    return { g, P, N, U, C: new Uint8Array(a.buffer, g.C[0], g.C[1]), S: new Uint8Array(a.buffer, g.S[0], g.S[1]), L: g.L ? u16(g.L) : null, I };
  });
}
