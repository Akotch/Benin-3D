// Collects textured triangles by material and writes them as .glb files. Meters: x east, y up, z south.
import { sub, cross, unit, plus } from "./shapes.mjs";
const line = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
export const rgb = (h) => [1, 3, 5].map((k) => Math.round(line(parseInt(h.slice(k, k + 2), 16) / 255) * 65535));
const tints = new Map(), tint = (h) => tints.get(h) ?? (tints.set(h, rgb(h)), tints.get(h));

export class Mesh {
  parts = new Map();
  part(m) { if (!this.parts.has(m)) this.parts.set(m, { p: [], n: [], u: [], c: [], i: [] }); return this.parts.get(m); }
  /** Points in counterclockwise order seen from the front. uv: one pair for each point. */
  quad(m, pts, uv, color = "#ffffff", normals) {
    const t = this.part(m), at = t.p.length / 3, n = normals ?? unit(cross(sub(pts[1], pts[0]), sub(pts.at(-1), pts[0])));
    const u0 = Math.floor(Math.min(...uv.map((v) => v[0]))), v0 = Math.floor(Math.min(...uv.map((v) => v[1]))); // Small numbers keep pictures sharp far from the center
    pts.forEach((p, k) => { t.p.push(...p); t.n.push(...(normals ? normals[k] : n)); t.u.push(uv[k][0] - u0, uv[k][1] - v0); t.c.push(...tint(color), 65535); });
    for (let k = 1; k + 1 < pts.length; k++) t.i.push(at, at + k, at + k + 1);
  }
  /** A flat shape from triangle indexes, facing up. */
  flat(m, xy, idx, y, size, color = "#ffffff") {
    const t = this.part(m), at = t.p.length / 3;
    const u0 = Math.floor(Math.min(...xy.map((p) => p[0])) / size), v0 = Math.floor(Math.min(...xy.map((p) => -p[1])) / size);
    for (const [x, n] of xy) { t.p.push(x, y, -n); t.n.push(0, 1, 0); t.u.push(x / size - u0, -n / size - v0); t.c.push(...tint(color), 65535); }
    for (let k = 0; k < idx.length; k += 3) { const [a, b, c] = [idx[k], idx[k + 1], idx[k + 2]], A = xy[a], B = xy[b], C = xy[c], up = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) > 0; t.i.push(at + a, at + (up ? b : c), at + (up ? c : b)); }
  }
  /** Adds triangles from shapes.mjs, whose materials are "surface #color". */
  shape(s, name = "paint", at = [0, 0, 0]) { for (const [m, p] of s.sets) { const color = m.split(" ")[1]; for (let i = 0; i < p.length; i += 9) this.quad(name, [0, 3, 6].map((k) => plus([p[i + k], p[i + k + 1], p[i + k + 2]], at)), [[0, 0], [0, 0], [0, 0]], color); } return this; }
  get triangles() { let n = 0; for (const t of this.parts.values()) n += t.i.length / 3; return n; }
}

/** surfaces: { name: { image, rough, metal, cut } }. nodes: [{ name, mesh, at, turn, scale, extras }], sharing meshes by name. */
export function glb(meshes, nodes, surfaces, { read, extras } = {}) {
  const chunks = [], g = { asset: { version: "2.0", generator: "Benin3D", copyright: "Benin3D. Map data (c) OpenStreetMap contributors, ODbL 1.0", ...(extras ? { extras } : {}) }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], materials: [], textures: [], images: [], samplers: [{ magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497 }], accessors: [], bufferViews: [], buffers: [] };
  let at = 0;
  const view = (b, target) => { const pad = (4 - (b.length % 4)) % 4; chunks.push(b, Buffer.alloc(pad)); g.bufferViews.push({ buffer: 0, byteOffset: at, byteLength: b.length, ...(target ? { target } : {}) }); at += b.length + pad; return g.bufferViews.length - 1; };
  const add = (arr, type, componentType, target, more = {}) => g.accessors.push({ bufferView: view(Buffer.from(arr.buffer), target), componentType, type, count: arr.length / { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[type], ...more }) - 1;
  const mats = new Map(), material = (m) => {
    if (mats.has(m)) return mats.get(m);
    const s = surfaces[m] ?? {}, out = { name: m, pbrMetallicRoughness: { metallicFactor: s.metal ?? 0, roughnessFactor: s.rough ?? 0.9 } };
    if (s.image) { const im = read ? { bufferView: view(read(s.image)), mimeType: s.image.endsWith("png") ? "image/png" : "image/jpeg" } : { uri: `textures/${s.image}` }; g.images.push(im); g.textures.push({ source: g.images.length - 1, sampler: 0 }); out.pbrMetallicRoughness.baseColorTexture = { index: g.textures.length - 1 }; }
    if (s.cut) Object.assign(out, { alphaMode: "MASK", alphaCutoff: 0.4, doubleSided: true });
    if (s.both) out.doubleSided = true;
    g.materials.push(out); mats.set(m, g.materials.length - 1); return g.materials.length - 1;
  };
  const index = new Map();
  for (const [name, mesh] of Object.entries(meshes)) {
    const primitives = [];
    for (const [m, t] of mesh.parts) {
      if (!t.i.length) continue;
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < t.p.length; i++) { const v = Math.fround(t.p[i]); if (v < lo[i % 3]) lo[i % 3] = v; if (v > hi[i % 3]) hi[i % 3] = v; }
      const n = t.p.length / 3;
      primitives.push({ attributes: { POSITION: add(new Float32Array(t.p), "VEC3", 5126, 34962, { min: lo, max: hi }), NORMAL: add(new Float32Array(t.n), "VEC3", 5126, 34962), TEXCOORD_0: add(new Float32Array(t.u), "VEC2", 5126, 34962), COLOR_0: add(new Uint16Array(t.c), "VEC4", 5123, 34962, { normalized: true }) }, indices: add(n > 65535 ? new Uint32Array(t.i) : new Uint16Array(t.i), "SCALAR", n > 65535 ? 5125 : 5123, 34963), material: material(m) });
    }
    if (primitives.length) { g.meshes.push({ name, primitives }); index.set(name, g.meshes.length - 1); }
  }
  for (const n of nodes) { if (!index.has(n.mesh)) continue; const a = ((n.turn ?? 0) * Math.PI) / 360; g.nodes.push({ name: n.name, mesh: index.get(n.mesh), ...(n.at ? { translation: n.at.map((v) => +v.toFixed(2)) } : {}), ...(n.turn ? { rotation: [0, +Math.sin(a).toFixed(5), 0, +Math.cos(a).toFixed(5)] } : {}), ...(n.scale ? { scale: [n.scale, n.scale, n.scale].map((v) => +v.toFixed(2)) } : {}), ...(n.extras ? { extras: n.extras } : {}) }); g.scenes[0].nodes.push(g.nodes.length - 1); }
  for (const k of ["textures", "images", "materials"]) if (!g[k].length) delete g[k];
  g.buffers.push({ byteLength: at });
  let head = Buffer.from(JSON.stringify(g)); head = Buffer.concat([head, Buffer.alloc((4 - (head.length % 4)) % 4, 32)]);
  const u = (...v) => Buffer.from(new Uint32Array(v).buffer);
  return Buffer.concat([u(0x46546c67, 2, 28 + head.length + at, head.length, 0x4e4f534a), head, u(at, 0x004e4942), ...chunks]);
}
/** Reads a landmark .glb that only has positions and plain colors. */
export function readShape(buf) {
  const n = buf.readUInt32LE(12), g = JSON.parse(buf.subarray(20, 20 + n)), bin = buf.subarray(28 + n), out = new Map(), hex = (v) => "#" + v.slice(0, 3).map((c) => Math.round(255 * (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055)).toString(16).padStart(2, "0")).join("");
  for (const p of g.meshes[0].primitives) { const a = g.accessors[p.attributes.POSITION], v = g.bufferViews[a.bufferView], m = g.materials[p.material], b = bin.subarray(v.byteOffset, v.byteOffset + v.byteLength); out.set(`${m.name} ${hex(m.pbrMetallicRoughness.baseColorFactor)}`, Array.from(new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)))); }
  return { sets: out };
}

/** A small copy for the web page: a header, then positions (2 cm, 1 cm up), directions, picture positions and colors. */
export function pack(mesh, extra = {}) {
  const parts = [], bufs = []; let at = 0; const put = (a) => { const b = Buffer.from(a.buffer), pad = (4 - (b.length % 4)) % 4; bufs.push(b, Buffer.alloc(pad)); const o = at; at += b.length + pad; return o; }, srgb = (c) => { c /= 65535; return Math.round(255 * (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055)); };
  for (const [m, t] of mesh.parts) { if (!t.i.length) continue; const n = t.p.length / 3; parts.push({ m, n, i: t.i.length, p: put(Int16Array.from(t.p, (v, k) => Math.round(v * (k % 3 === 1 ? 100 : 50)))), d: put(Int8Array.from({ length: n * 4 }, (_, k) => (k % 4 === 3 ? 0 : Math.round(t.n[Math.floor(k / 4) * 3 + (k % 4)] * 127)))), u: put(Int16Array.from(t.u, (v) => Math.max(-32767, Math.min(32767, Math.round(v * 256))))), c: put(Uint8Array.from(t.c, (v, k) => (k % 4 === 3 ? 255 : srgb(v)))), x: put(n > 65535 ? new Uint32Array(t.i) : new Uint16Array(t.i)) }); }
  let head = Buffer.from(JSON.stringify({ parts, ...extra })); head = Buffer.concat([head, Buffer.alloc((4 - (head.length % 4)) % 4, 32)]); return Buffer.concat([Buffer.from(new Uint32Array([head.length]).buffer), head, ...bufs]);
}
