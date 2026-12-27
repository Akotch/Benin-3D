// A small loader for Benin3D in three.js. It loads the zones around the player and leaves out the rest.
//
//   import { Benin3D } from "./benin3d.js";
//   const city = await Benin3D.create(scene, { base: "../models/", radius: 700 });
//   city.update(player.position.x, player.position.z);      // call this often, it is cheap
//   const erevan = city.find("Erevan");                     // { name, kind, x, z, top, lat, lon }
//
// Meters: x is east, y is up, z is south. 0, 0 is the Amazon statue.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const plain = (s) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const inside = (x, z, r) => { let c = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > z !== r[j + 1] > z && x < ((r[j] - r[i]) * (z - r[i + 1])) / (r[j + 1] - r[i + 1]) + r[i]) c = !c; return c; };

export class Benin3D {
  static async create(scene, { base = "../models/", radius = 700, shadows = true } = {}) {
    const get = (f) => fetch(`${base}${f}.json`).then((r) => { if (!r.ok) throw new Error(`Benin3D: ${base}${f}.json did not load (${r.status})`); return r.json(); });
    const [zones, places, traffic, solid] = await Promise.all(["zones", "places", "traffic", "solid"].map(get));
    return Object.assign(new Benin3D(), { scene, base, radius, shadows, info: zones, zones: zones.zones, places, traffic, live: new Map(), loader: new GLTFLoader(), grid: Benin3D.#cells(solid) });
  }
  static #cells(solid) { const g = new Map(); for (const r of solid) { const xs = r.filter((_, i) => i % 2 === 0), zs = r.filter((_, i) => i % 2); for (let i = Math.floor(Math.min(...xs) / 40); i <= Math.floor(Math.max(...xs) / 40); i++) for (let j = Math.floor(Math.min(...zs) / 40); j <= Math.floor(Math.max(...zs) / 40); j++) { const k = `${i},${j}`; g.has(k) ? g.get(k).push(r) : g.set(k, [r]); } } return g; }

  /** Latitude and longitude to a spot in the city. */
  toXZ(lat, lon) { const [y, x] = this.info.metersPerDegree, [la, lo] = this.info.origin; return { x: (lon - lo) * x, z: -(lat - la) * y }; }
  /** The first place whose name contains the words. Accents don't matter. */
  find(words) { const w = plain(words); return this.places.find((p) => plain(`${p.name} ${p.local ?? ""}`).includes(w)); }
  /** Places of one kind, nearest first: hotel, embassy, government, sight, food, bank, shop, health, school, office, transport. */
  near(x, z, kind) { return this.places.filter((p) => !kind || p.kind === kind).map((p) => ({ ...p, distance: Math.hypot(p.x - x, p.z - z) })).sort((a, b) => a.distance - b.distance); }
  /** True inside a building. */
  blocked(x, z) { return (this.grid.get(`${Math.floor(x / 40)},${Math.floor(z / 40)}`) ?? []).some((r) => inside(x, z, r)); }

  update(x, z) {
    const half = this.info.size / 2;
    for (const zone of this.zones) {
      const d = Math.hypot(Math.max(0, Math.abs(zone.x - x) - half), Math.max(0, Math.abs(zone.z - z) - half)), on = this.live.has(zone.id);
      if (!on && d < this.radius) this.#open(zone); else if (on && d > this.radius + 250) this.#close(zone.id);
    }
  }
  /** Resolves when everything around the player has loaded. */
  async ready() { await Promise.all([...this.live.values()].map((l) => l.done)); }

  #open(zone) {
    const entry = { group: null, gone: false }; this.live.set(zone.id, entry);
    entry.done = this.loader.loadAsync(`${this.base}${zone.id}.glb`).then(({ scene: s }) => {
      if (entry.gone) return; s.updateMatrixWorld(true); const group = new THREE.Group(), many = new Map();
      // Trees, lamps and cars share their shapes, so each kind is drawn in one go
      s.traverse((o) => { if (!o.isMesh) return; const thing = o.name.split(".")[0].split("_")[0]; if (!many.has(o.geometry)) many.set(o.geometry, { o, thing, at: [] }); many.get(o.geometry).at.push(o.matrixWorld.clone()); });
      for (const { o, at } of many.values()) { const m = new THREE.InstancedMesh(o.geometry, o.material, at.length); at.forEach((v, i) => m.setMatrixAt(i, v)); m.name = o.name; m.castShadow = this.shadows; m.receiveShadow = this.shadows; m.computeBoundingSphere(); group.add(m); }
      group.position.set(zone.x, 0, zone.z); entry.group = group; this.scene.add(group);
    }).catch((e) => { console.warn(e); this.live.delete(zone.id); });
  }
  #close(id) { const l = this.live.get(id); l.gone = true; this.live.delete(id); if (l.group) { this.scene.remove(l.group); l.group.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.dispose?.(); } }); } }
}
