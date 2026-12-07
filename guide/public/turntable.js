// The 3D crests' turntable (unit U24, decision 92): reads a GLB from dist/3d/ and spins it on a light ground.
// No library: WebGL2, one textured mesh per primitive, a navy-tinted ground shadow. Every pixel it draws keeps navy
// #001970 as the darkest value (decision 68): the fragment shader lifts any tone under OKLab lightness 0.30 toward
// navy's hue, the same toe as tools/navy_point.py (decision 82). The clear color is white, never the WebGL default.
// It pauses off screen, starts paused when the reader prefers reduced motion, and drags to turn.
"use strict";
(() => {
  const VS = `#version 300 es
in vec3 p; in vec3 n; in vec2 uv;
uniform mat4 mvp; uniform mat4 model;
out vec3 vn; out vec2 vuv;
void main() { vn = mat3(model) * n; vuv = uv; gl_Position = mvp * vec4(p, 1.0); }`;
  const FS = `#version 300 es
precision highp float;
in vec3 vn; in vec2 vuv;
uniform sampler2D tex; uniform vec4 base; uniform bool hasTex;
out vec4 o;
vec3 srgb(vec3 c) { c = clamp(c, 0.0, 1.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
vec3 oklab(vec3 c) {
  vec3 l = pow(mat3(0.4122214708, 0.2119034982, 0.0883024619, 0.5363325363, 0.6806995451, 0.2817188376,
                    0.0514459929, 0.1073969566, 0.6299787005) * c, vec3(1.0 / 3.0));
  return mat3(0.2104542553, 1.9779984951, 0.0259040371, 0.7936177850, -2.4285922050, 0.7827717662,
              -0.0040720468, 0.4505937099, -0.8086757660) * l;
}
vec3 fromLab(vec3 c) {
  vec3 l = mat3(1.0, 1.0, 1.0, 0.3963377774, -0.1055613458, -0.0894841775, 0.2158037573, -0.0638541728, -1.2914855480) * c;
  return mat3(4.0767416621, -1.2684380046, -0.0041960863, -3.3077115913, 2.6097574011, -0.7034186147,
              0.2309699292, -0.3413193965, 1.7076147010) * (l * l * l);
}
const float NAVY_L = 0.2772;  // OKLab lightness of #001970; its a and b come in as navyAB
uniform vec2 navyAB;
void main() {
  vec4 c = base * (hasTex ? texture(tex, vuv) : vec4(1.0));
  vec3 nn = normalize(vn);
  float key = max(dot(nn, normalize(vec3(-0.5, 0.8, 0.6))), 0.0), fill = max(dot(nn, normalize(vec3(0.7, 0.2, 0.5))), 0.0);
  // Linear already: the texture is SRGB8_ALPHA8, so the sampler decodes it, and glTF's baseColorFactor is linear.
  vec3 lit = c.rgb * (0.58 + 0.42 * key + 0.12 * fill);
  vec3 lab = oklab(lit);
  if (lab.x < 0.30) {  // the toe: lift to 0.30, a and b toward navy's by depth (tools/navy_point.py)
    float t = 1.0 - max(lab.x, 0.0) / 0.30;
    lab = vec3(0.30, mix(lab.y, navyAB.x * 0.30 / NAVY_L, t), mix(lab.z, navyAB.y * 0.30 / NAVY_L, t));
  }
  o = vec4(srgb(fromLab(lab)), 1.0);
}`;
  const SVS = `#version 300 es
in vec2 q; uniform mat4 mvp; uniform float r, y; out vec2 vq;
void main() { vq = q; gl_Position = mvp * vec4(q.x * r, y, q.y * r, 1.0); }`;
  const SFS = `#version 300 es
precision highp float; in vec2 vq; out vec4 o;
void main() { float d = length(vq); o = vec4(0.0, 0.098, 0.439, 0.20 * (1.0 - smoothstep(0.25, 1.0, d))); }`;  // navy #001970

  const NAVY_AB = [-0.0167, -0.1493];  // OKLab a and b of #001970, the same color tools/check_ink.py reads
  const COMP = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const ARR = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };

  // ---- GLB: header, JSON chunk, BIN chunk (glTF 2.0, section 4.4) ----
  function parse(buf) {
    const dv = new DataView(buf);
    if (dv.getUint32(0, true) !== 0x46546c67 || dv.getUint32(4, true) !== 2) throw new Error("not a glTF 2.0 binary");
    let at = 12, json = null, bin = null;
    while (at < dv.byteLength) {
      const len = dv.getUint32(at, true), type = dv.getUint32(at + 4, true);
      if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, at + 8, len)));
      else if (type === 0x004e4942) bin = new Uint8Array(buf, at + 8, len);
      at += 8 + len;
    }
    if (!json) throw new Error("no JSON chunk");
    const view = (i) => { const v = json.bufferViews[i]; return { bytes: new Uint8Array(bin.buffer, bin.byteOffset + (v.byteOffset || 0), v.byteLength), stride: v.byteStride || 0 }; };
    const read = (i) => {  // an accessor as a tight typed array (normalized integers scaled to 0..1)
      const a = json.accessors[i], k = COMP[a.type], T = ARR[a.componentType], v = view(a.bufferView);
      const size = T.BYTES_PER_ELEMENT, stride = v.stride || k * size, off = a.byteOffset || 0;
      const out = new (a.normalized || T !== Float32Array && k > 1 ? Float32Array : T)(a.count * k);
      const src = new DataView(v.bytes.buffer, v.bytes.byteOffset);
      const get = { 5120: "getInt8", 5121: "getUint8", 5122: "getInt16", 5123: "getUint16", 5125: "getUint32", 5126: "getFloat32" }[a.componentType];
      const max = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 }[a.componentType];
      for (let e = 0; e < a.count; e++) for (let c = 0; c < k; c++) {
        let x = src[get](off + e * stride + c * size, true);
        if (a.normalized && max) x = Math.max(x / max, -1);
        out[e * k + c] = x;
      }
      return out;
    };
    return { json, view, read };
  }

  // ---- 4x4 matrices, column-major ----
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
  const ident = () => { const o = new Float32Array(16); o[0] = o[5] = o[10] = o[15] = 1; return o; };
  function trs(n) {
    if (n.matrix) return Float32Array.from(n.matrix);
    const [x, y, z, w] = n.rotation || [0, 0, 0, 1], [sx, sy, sz] = n.scale || [1, 1, 1], t = n.translation || [0, 0, 0];
    return Float32Array.from([(1 - 2 * (y * y + z * z)) * sx, 2 * (x * y + z * w) * sx, 2 * (x * z - y * w) * sx, 0,
      2 * (x * y - z * w) * sy, (1 - 2 * (x * x + z * z)) * sy, 2 * (y * z + x * w) * sy, 0,
      2 * (x * z + y * w) * sz, 2 * (y * z - x * w) * sz, (1 - 2 * (x * x + y * y)) * sz, 0, t[0], t[1], t[2], 1]);
  }
  const rotY = (a) => { const o = ident(), c = Math.cos(a), s = Math.sin(a); o[0] = c; o[2] = -s; o[8] = s; o[10] = c; return o; };
  const rotX = (a) => { const o = ident(), c = Math.cos(a), s = Math.sin(a); o[5] = c; o[6] = s; o[9] = -s; o[10] = c; return o; };
  const persp = (fov, asp, n, f) => { const t = 1 / Math.tan(fov / 2), o = new Float32Array(16); o[0] = t / asp; o[5] = t; o[10] = (f + n) / (n - f); o[11] = -1; o[14] = 2 * f * n / (n - f); return o; };
  const move = (x, y, z) => { const o = ident(); o[12] = x; o[13] = y; o[14] = z; return o; };
  const scale = (s) => { const o = ident(); o[0] = o[5] = o[10] = s; return o; };
  const apply = (m, x, y, z) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];

  function program(gl, vs, fs) {
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }

  async function texture(gl, g, ti) {
    const t = g.json.textures[ti], img = g.json.images[t.source], v = g.view(img.bufferView);
    const bmp = await createImageBitmap(new Blob([v.bytes.slice()], { type: img.mimeType || "image/png" }), { colorSpaceConversion: "none" });
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, bmp);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    return tex;
  }

  // Draws the GLB at url into canvas. Returns {pause(on), stop()}, or null with no WebGL2; status(text) reports what
  // happened. It rejects when the model cannot load (a failed fetch, a bad GLB, a shader error): the caller says so.
  async function turntable(canvas, url, status = () => {}) {
    const gl = canvas.getContext("webgl2", { antialias: true, alpha: false });
    if (!gl) { status("This browser has no WebGL2, so the model cannot turn here. Download the GLB instead."); return null; }
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
    const g = parse(await r.arrayBuffer());
    const prog = program(gl, VS, FS), shadow = program(gl, SVS, SFS);
    const loc = (p, n) => gl.getUniformLocation(p, n);
    const meshes = [], lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    const walk = async (ni, parent) => {
      const node = g.json.nodes[ni], m = mul(parent, trs(node));
      if (node.mesh !== undefined) for (const pr of g.json.meshes[node.mesh].primitives) {
        if ((pr.mode ?? 4) !== 4) continue;  // triangles only
        const pos = g.read(pr.attributes.POSITION), count = pos.length / 3;
        const nrm = pr.attributes.NORMAL !== undefined ? g.read(pr.attributes.NORMAL) : null;
        const uv = pr.attributes.TEXCOORD_0 !== undefined ? g.read(pr.attributes.TEXCOORD_0) : new Float32Array(count * 2);
        let idx = pr.indices !== undefined ? g.read(pr.indices) : Uint32Array.from({ length: count }, (_, i) => i);
        if (!(idx instanceof Uint32Array)) idx = Uint32Array.from(idx);
        const world = new Float32Array(pos.length), wn = new Float32Array(pos.length);
        for (let i = 0; i < count; i++) {
          const w = apply(m, pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
          world.set(w, i * 3);
          for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], w[k]); hi[k] = Math.max(hi[k], w[k]); }
        }
        if (nrm) for (let i = 0; i < count; i++) { const a = apply(m, nrm[i * 3], nrm[i * 3 + 1], nrm[i * 3 + 2]), b = apply(m, 0, 0, 0); wn.set([a[0] - b[0], a[1] - b[1], a[2] - b[2]], i * 3); }
        else for (let i = 0; i < idx.length; i += 3) {  // no normals: area-weighted face normals
          const [a, b, c] = [idx[i] * 3, idx[i + 1] * 3, idx[i + 2] * 3];
          const u = [0, 1, 2].map((k) => world[b + k] - world[a + k]), v = [0, 1, 2].map((k) => world[c + k] - world[a + k]);
          const f = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
          for (const x of [a, b, c]) for (let k = 0; k < 3; k++) wn[x + k] += f[k];
        }
        const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
        for (const [name, data, k] of [["p", world, 3], ["n", wn, 3], ["uv", uv, 2]]) {
          const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
          const at = gl.getAttribLocation(prog, name); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, k, gl.FLOAT, false, 0, 0);
        }
        const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
        const mat = g.json.materials?.[pr.material]?.pbrMetallicRoughness || {};
        const ti = mat.baseColorTexture?.index;
        meshes.push({ vao, n: idx.length, base: mat.baseColorFactor || [1, 1, 1, 1], tex: ti !== undefined ? await texture(gl, g, ti) : null });
      }
      for (const c of node.children || []) await walk(c, m);
    };
    const scene = g.json.scenes?.[g.json.scene ?? 0] || { nodes: g.json.nodes.map((_, i) => i) };
    for (const ni of scene.nodes) await walk(ni, ident());
    if (!meshes.length) throw new Error("no triangle mesh");

    // The ground disc for the shadow, a unit quad scaled under the model's feet.
    const quad = gl.createVertexArray(); gl.bindVertexArray(quad);
    const qb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, qb);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const qa = gl.getAttribLocation(shadow, "q"); gl.enableVertexAttribArray(qa); gl.vertexAttribPointer(qa, 2, gl.FLOAT, false, 0, 0);

    const mid = [0, 1, 2].map((k) => (lo[k] + hi[k]) / 2), span = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
    const fit = mul(scale(2 / span), move(-mid[0], -mid[1], -mid[2]));
    const foot = (lo[1] - mid[1]) * 2 / span, reach = Math.max(hi[0] - lo[0], hi[2] - lo[2]) / span;
    let angle = -0.6, last = 0, paused = matchMedia("(prefers-reduced-motion: reduce)").matches, seen = true, drag = null, raf = 0;

    const frame = (t) => {
      raf = requestAnimationFrame(frame);
      const dt = last ? Math.min(t - last, 50) : 0; last = t;
      if (!seen) return;
      if (!paused && !drag) angle += dt * 0.0004;
      const dpr = Math.min(devicePixelRatio || 1, 2), w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      gl.viewport(0, 0, w, h);
      gl.clearColor(1, 1, 1, 1);  // white, never the default black
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const view = mul(persp(0.62, w / h, 0.1, 20), mul(move(0, -0.05, -3.9), rotX(0.18)));
      const model = mul(rotY(angle), fit);
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(shadow); gl.bindVertexArray(quad);
      gl.uniformMatrix4fv(loc(shadow, "mvp"), false, view); gl.uniform1f(loc(shadow, "r"), 0.55 * reach + 0.2); gl.uniform1f(loc(shadow, "y"), foot);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST);
      gl.useProgram(prog);
      gl.uniformMatrix4fv(loc(prog, "mvp"), false, mul(view, model));
      gl.uniformMatrix4fv(loc(prog, "model"), false, model);
      gl.uniform2fv(loc(prog, "navyAB"), NAVY_AB);
      for (const m of meshes) {
        gl.bindVertexArray(m.vao);
        gl.uniform4fv(loc(prog, "base"), m.base); gl.uniform1i(loc(prog, "hasTex"), m.tex ? 1 : 0);
        if (m.tex) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, m.tex); gl.uniform1i(loc(prog, "tex"), 0); }
        gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_INT, 0);
      }
    };
    raf = requestAnimationFrame(frame);
    new IntersectionObserver((es) => { seen = es[0].isIntersecting; }).observe(canvas);
    canvas.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, a: angle }; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", (e) => { if (drag) angle = drag.a + (e.clientX - drag.x) * 0.01; });
    // A touch drag the browser takes over for scrolling ends in pointercancel, never pointerup.
    for (const ev of ["pointerup", "pointercancel", "lostpointercapture"]) canvas.addEventListener(ev, () => { drag = null; });
    status("");
    return { pause: (on) => { paused = on; }, paused: () => paused, stop: () => cancelAnimationFrame(raf) };
  }
  window.csTurntable = turntable;
})();
