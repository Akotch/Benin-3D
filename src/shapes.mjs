// Simple tools for drawing shapes in code. From OpenCities (https://opencities.dev), MIT License. See LICENSE.
const { PI, cos, sin, hypot, max, abs } = Math;
export const sub = (a, b) => a.map((v, i) => v - b[i]), plus = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], unit = (a) => { const l = hypot(...a) || 1; return a.map((v) => v / l); }, mix = (a, b, t) => a + (b - a) * t;
/** Reads a value from [at, value] pairs, in straight lines. */
export const along = (list, t) => { for (let i = 1; i < list.length; i++) if (t <= list[i][0]) return mix(list[i - 1][1], list[i][1], max(0, (t - list[i - 1][0]) / (list[i][0] - list[i - 1][0]))); return list.at(-1)[1]; };

/** Triangles by material. Meters: east, up, south. */
export function shape() {
  const sets = new Map();
  const s = {
    sets,
    tri(m, a, b, c) { if (!sets.has(m)) sets.set(m, []); sets.get(m).push(...a, ...b, ...c); },
    quad(m, a, b, c, d) { s.tri(m, a, b, c); s.tri(m, a, c, d); },
    /** A straight bar with a square section. */
    bar(m, a, b, w, h = w) {
      const d = unit(sub(b, a)), side = unit(cross(d, abs(d[1]) > 0.95 ? [1, 0, 0] : [0, 1, 0])), up = cross(side, d), at = (p, i, j) => plus(plus(p, side, (i * w) / 2), up, (j * h) / 2), k = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
      k.forEach(([i, j], n) => { const [x, y] = k[(n + 1) % 4]; s.quad(m, at(a, i, j), at(a, x, y), at(b, x, y), at(b, i, j)); });
      s.quad(m, ...k.map(([i, j]) => at(b, i, j))); s.quad(m, ...[...k].reverse().map(([i, j]) => at(a, i, j)));
    },
    /** Rings of points joined into a skin, from the bottom up. Points run counterclockwise seen from above. */
    skin(m, rings, { cap = true, base = false } = {}) {
      for (let i = 0; i + 1 < rings.length; i++) { const a = rings[i], b = rings[i + 1]; a.forEach((p, k) => { const n = (k + 1) % a.length; s.quad(m, p, a[n], b[n], b[k]); }); }
      const mid = (r) => r.reduce((t, p) => plus(t, p, 1 / r.length), [0, 0, 0]);
      if (cap) { const r = rings.at(-1), c = mid(r); r.forEach((p, k) => s.tri(m, c, p, r[(k + 1) % r.length])); }
      if (base) { const r = rings[0], c = mid(r); r.forEach((p, k) => s.tri(m, c, r[(k + 1) % r.length], p)); }
    },
    box(m, x, z, w, d, y0, y1) { s.skin(m, [y0, y1].map((y) => rect(x, z, w, d, y)), { base: true }); },
    turn(degrees) { const a = (degrees * PI) / 180, c = cos(a), d = sin(a); for (const p of sets.values()) for (let i = 0; i < p.length; i += 3) [p[i], p[i + 2]] = [p[i] * c + p[i + 2] * d, p[i + 2] * c - p[i] * d]; return s; },
  };
  return s;
}
export const rect = (x, z, w, d, y) => [[x - w / 2, y, z + d / 2], [x + w / 2, y, z + d / 2], [x + w / 2, y, z - d / 2], [x - w / 2, y, z - d / 2]];
export const round = (r, y, n = 32, x = 0, z = 0) => Array.from({ length: n }, (_, i) => [x + r * cos((i / n) * 2 * PI), y, z - r * sin((i / n) * 2 * PI)]);

