// Open-sea set (spec.set.kind = "sea"): displaced ocean, three-masted whaler, sperm whale, whaleboats.
// Every pose is a pure function of story time through SPEC.set.tracks (name -> [time s, value][]).
import * as THREE from "three";
import { lam, V } from "./build";
import { ctex, planksHD } from "./paint";
import { SPEC } from "./spec";
import { LFB, untone } from "./shade";
import { NOINK } from "./ink";

type K = [number, number][];
const TR: Record<string, K> = (SPEC.set as any).tracks ?? {};
/** track value; keys are linear, "~name" tracks are smoothstepped between keys */
export const trk = (n: string, t: number, d = 0) => {
  const p = TR[n]; if (!p?.length) return d;
  if (t <= p[0][0]) return p[0][1];
  for (let i = 1; i < p.length; i++) if (t <= p[i][0]) {
    const [a, x] = p[i - 1], [b, y] = p[i]; const u = (t - a) / (b - a || 1);
    return x + (y - x) * (n[0] === "~" ? u * u * (3 - 2 * u) : u);
  }
  return p[p.length - 1][1];
};
const R2 = Math.PI / 180;

// ---------------- waves (same sum on the CPU for the mesh, the hulls and the fragment normal) ----------------
const WV: [number, number, number, number][] = [[0.105, 0.05, 0.95, 0.62], [-0.07, 0.17, 1.2, 0.36], [0.29, -0.21, 1.75, 0.16], [0.42, 0.37, 2.3, 0.09]];
export const seaH = (x: number, z: number, t: number) => {
  const A = trk("amp", t, 1); let h = 0;
  for (const [kx, kz, w, a] of WV) h += a * Math.sin(kx * x + kz * z + w * t);
  return h * A;
};

/** world matrix of a floating thing */
export const frameOf = (on: string, t: number) => {
  const g = (k: string, d = 0) => trk(`${on}.${k}`, t, trk(`~${on}.${k}`, t, d));
  if (on === "isl" || on === "ice") return new THREE.Matrix4().makeTranslation(g("x"), 0, g("z"));
  const x = g("x"), z = g("z"), yaw = g("yaw") * R2, L = on === "ship" ? 9 : on === "whale" ? 6 : 2.6;
  const c = Math.cos(yaw), s = Math.sin(yaw), fl = g("float", on === "whale" ? 0.25 : on === "ship" ? 0.55 : 1);
  const hf = seaH(x + c * L, z - s * L, t), hb = seaH(x - c * L, z + s * L, t), hl = seaH(x + s * 2, z + c * 2, t), hr = seaH(x - s * 2, z - c * 2, t);
  const e = new THREE.Euler(g("roll") * R2 + Math.atan2(hr - hl, 4) * fl * 0.6, yaw, g("pitch") * R2 + Math.atan2(hf - hb, 2 * L) * fl, "YZX");
  return new THREE.Matrix4().compose(V(x, g("y") + ((hf + hb) / 2) * fl, z), new THREE.Quaternion().setFromEuler(e), V(1, 1, 1));
};

// ---------------- helpers ----------------
/** 1-D Catmull-Rom through (s, v) pairs */
const spl = (P: [number, number][]) => (s: number) => {
  let i = 0; while (i < P.length - 2 && s > P[i + 1][0]) i++;
  const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], h = c[0] - b[0];
  const u = Math.max(0, Math.min(1, (s - b[0]) / h)), m1 = ((c[1] - a[1]) / (c[0] - a[0] || 1)) * h, m2 = ((d[1] - b[1]) / (d[0] - b[0] || 1)) * h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * b[1] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * c[1] + (u3 - u2) * m2;
};
const grid = (n: number, m: number, f: (i: number, j: number) => [number, number, number, number, number]) => {
  const p: number[] = [], uv: number[] = [], ix: number[] = [];
  for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const v = f(i / n, j / m); p.push(v[0], v[1], v[2]); uv.push(v[3], v[4]); }
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j, b = a + m + 1; ix.push(a, b, b + 1, a, b + 1, a + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  return g;
};
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, p?: THREE.Object3D) => { const x = new THREE.Mesh(g, m); x.castShadow = x.receiveShadow = true; x.frustumCulled = false; p?.add(x); return x; };
const rod = (a: THREE.Vector3, b: THREE.Vector3, r: number, m: THREE.Material, p: THREE.Object3D, r2 = r, ink = true) => {
  const d = b.clone().sub(a), x = mesh(new THREE.CylinderGeometry(r2, r, d.length(), r > 0.08 ? 10 : 5), m, p);
  x.position.copy(a).addScaledVector(d, 0.5); x.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
  if (!ink) { x.layers.set(NOINK); x.castShadow = false; }
  return x;
};
const col = (k: string, c: string, side: THREE.Side = THREE.FrontSide) => lam("sea_" + k, () => ({ color: c, side }));

// ---------------- hulls ----------------
type Hull = { L: number; b: (x: number) => number; keel: (x: number) => number; rail: (x: number) => number; sharp: (x: number) => number };
const hullPt = (H: Hull, x: number, v: number, side: number): [number, number, number] => {
  const k = H.keel(x), y = k + v * (H.rail(x) - k), f = Math.sin(Math.min(1, v / 0.6) * Math.PI / 2) ** H.sharp(x) * (1 - 0.07 * Math.max(0, (v - 0.6) / 0.4));
  return [x + (x > 0 ? (v - 1) * 2.0 * (x / (H.L / 2)) ** 6 : 0), y, side * H.b(x) * f];
};
const hullGeo = (H: Hull) => grid(56, 40, (a, c) => {
  const x = -H.L / 2 + a * H.L, side = c < 0.5 ? -1 : 1, v = Math.abs(c - 0.5) * 2, p = hullPt(H, x, v, side);
  return [...p, a, v] as [number, number, number, number, number];
});
const SHIP: Hull = {
  L: 28, b: (x) => 3.9 * (x > 2 ? Math.sqrt(Math.max(0.0004, 1 - ((x - 2) / 12) ** 2.6)) : x < -6 ? 1 - 0.26 * ((-6 - x) / 8) ** 2 : 1),
  keel: (x) => -2.7 + (x > 9 ? 1.4 * ((x - 9) / 5) ** 2 : 0) + (x < -9 ? 1.6 * ((-9 - x) / 5) ** 2 : 0),
  rail: (x) => 4.1 + (x > 0 ? 1.5 : 1.1) * (x / 14) ** 2, sharp: (x) => 0.55 + 1.3 * Math.max(0, (x - 4) / 10) ** 1.5 + 0.9 * Math.max(0, (-7 - x) / 7),
};
const LK = { side: "#2f3440", band: "#f3e9d2", ports: true, name: "ESSEX", flag: "us", ...((SPEC.set as any).ship ?? {}) } as { side: string; band: string; ports: boolean; name: string; flag: string };
export const deckAt = (x: number) => SHIP.rail(x) - 1.05;
const shipTex = () => ctex("seaHull", 2048, 1024, (g) => {
  const Y = (v: number) => 1024 * (1 - v);
  g.fillStyle = "#b06a43"; g.fillRect(0, 0, 2048, 1024);                               // copper
  g.strokeStyle = "rgba(60,30,24,.35)"; g.lineWidth = 3;
  for (let r = 0; r < 12; r++) for (let i = 0; i < 40; i++) g.strokeRect(i * 52 + (r % 2) * 26, Y(0.42) + r * 38, 52, 38);
  g.fillStyle = LK.side; g.fillRect(0, Y(1), 2048, Y(0.42) - Y(1));                  // black sides
  g.fillStyle = LK.band; g.fillRect(0, Y(0.83), 2048, Y(0.68) - Y(0.83));            // white band with painted ports
  g.fillStyle = "#c9493f"; g.fillRect(0, Y(0.45), 2048, 14);
  g.fillStyle = "#d9a53a"; g.fillRect(0, Y(0.93), 2048, 12);
  g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = 3;
  for (let v = 0.45; v < 1; v += 0.043) { g.beginPath(); g.moveTo(0, Y(v)); g.lineTo(2048, Y(v)); g.stroke(); }
  g.fillStyle = "#2a2632"; if (LK.ports) for (let x = 190; x < 1830; x += 128) g.fillRect(x, Y(0.805), 62, Y(0.7) - Y(0.805));
});
const sailTex = () => ctex("seaSail", 512, 512, (g) => {
  g.fillStyle = "#f6ecd6"; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(150,120,80,.45)"; g.lineWidth = 3; for (let x = 64; x < 512; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  g.fillStyle = "rgba(190,160,110,.35)"; g.fillRect(0, 96, 512, 20); g.fillRect(0, 0, 512, 12); g.fillRect(0, 498, 512, 14);
  g.strokeStyle = "#8a6a44"; g.lineWidth = 5; for (let x = 32; x < 512; x += 64) { g.beginPath(); g.moveTo(x, 92); g.lineTo(x + 4, 138); g.stroke(); }
});
const flagT = () => ctex("seaFlag" + LK.flag, 380, 200, (g) => {
  const X = (w: number, c: string) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(0, 0); g.lineTo(380, 200); g.moveTo(380, 0); g.lineTo(0, 200); g.stroke(); };
  const P = (w: number, c: string) => { g.fillStyle = c; g.fillRect(190 - w / 2, 0, w, 200); g.fillRect(0, 100 - w / 2, 380, w); };
  if (LK.flag === "uk") { g.fillStyle = "#2b3f77"; g.fillRect(0, 0, 380, 200); X(36, "#f4efe2"); P(64, "#f4efe2"); P(36, "#c4343b"); }
  else if (LK.flag === "es") { g.fillStyle = "#f4efe2"; g.fillRect(0, 0, 380, 200); X(26, "#c4343b"); g.fillStyle = "#c4343b"; for (let i = 1; i < 6; i++) for (const s of [-1, 1]) { g.fillRect(i * 63 - 6, 100 + s * (i * 33 - 100) - 24, 12, 48); } }
  else if (LK.flag === "pirate") { g.fillStyle = "#1d1822"; g.fillRect(0, 0, 380, 200); g.strokeStyle = "#f4efe2"; g.lineWidth = 16; g.lineCap = "round"; g.beginPath(); g.moveTo(125, 180); g.lineTo(255, 128); g.moveTo(255, 180); g.lineTo(125, 128); g.stroke(); g.fillStyle = "#f4efe2"; g.beginPath(); g.arc(190, 74, 48, 0, 7); g.fill(); g.fillRect(165, 100, 50, 38); g.fillStyle = "#1d1822"; g.beginPath(); g.arc(171, 74, 13, 0, 7); g.arc(209, 74, 13, 0, 7); g.fill(); g.fillRect(178, 118, 5, 20); g.fillRect(197, 118, 5, 20); }
  else { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4efe2" : "#c4343b"; g.fillRect(0, (i * 200) / 13, 380, 16); }
    g.fillStyle = "#2b3f77"; g.fillRect(0, 0, 160, 108); g.fillStyle = "#fff"; for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) { g.beginPath(); g.arc(20 + c * 30, 16 + r * 25, 6, 0, 7); g.fill(); } }
});
const sternTex = () => ctex("seaStern", 512, 512, (g) => {
  g.fillStyle = LK.side; g.fillRect(0, 0, 512, 512); g.fillStyle = LK.band; g.fillRect(0, 120, 512, 120);
  g.fillStyle = "#d9a53a"; g.fillRect(0, 100, 512, 14); g.fillRect(0, 246, 512, 14);
  for (let i = 0; i < 4; i++) { g.fillStyle = "#ffcf66"; g.fillRect(96 + i * 86, 136, 58, 84); g.strokeStyle = "#241726"; g.lineWidth = 8; g.strokeRect(96 + i * 86, 136, 58, 84); g.beginPath(); g.moveTo(125 + i * 86, 136); g.lineTo(125 + i * 86, 220); g.stroke(); }
  g.fillStyle = "#f3e9d2"; g.font = "bold 62px Georgia"; g.textAlign = "center"; g.fillText(LK.name, 256, 322, 400);
});

class Ship {
  root = new THREE.Group(); private sails: { m: THREE.Mesh; top: number }[] = []; private hole = new THREE.Group(); private flag!: THREE.Mesh;
  constructor() {
    const R = this.root, wood = col("mast", "#a9713f"), dark = col("dark", "#4a3426"), cream = col("cream", "#efe0bf"), rope = col("rope", "#3a2c2a");
    mesh(hullGeo(SHIP), lam("seaHullM", () => ({ map: shipTex(), side: THREE.DoubleSide })), R);
    // transom
    const sh = new THREE.Shape(), N = 20; for (let i = 0; i <= 2 * N; i++) { const s = i < N ? -1 : 1, v = Math.abs(i / N - 1), p = hullPt(SHIP, -14, v, s); if (i) sh.lineTo(p[2], p[1]); else sh.moveTo(p[2], p[1]); }
    const tg = new THREE.ShapeGeometry(sh), tp = tg.attributes.position, tu = tg.attributes.uv; for (let i = 0; i < tp.count; i++) tu.setXY(i, 0.5 - tp.getX(i) / 6.2, (tp.getY(i) + 1.6) / 7);
    tg.rotateY(-Math.PI / 2); tg.scale(-1, 1, 1); tg.translate(-28.03 + 14, 0, 0);
    mesh(tg, lam("seaStern", () => ({ map: sternTex(), side: THREE.DoubleSide })), R);
    const dm = lam("seaDeck", () => { const m = planksHD().clone(); m.wrapS = m.wrapT = THREE.RepeatWrapping; m.needsUpdate = true; return { map: m, side: THREE.DoubleSide }; });
    mesh(grid(40, 4, (a, c) => { const x = -13.9 + a * 27.2; return [x, deckAt(x) + 0.05 * (1 - (2 * c - 1) ** 2), (2 * c - 1) * Math.max(0, SHIP.b(x) - 0.12), c * 3, a * 9]; }), dm, R).castShadow = false;
    for (const s of [-1, 1]) { // rail cap + wale
      for (const [v, r, m] of [[1, 0.13, cream], [0.52, 0.09, dark]] as const) {
        const c = new THREE.CatmullRomCurve3(Array.from({ length: 30 }, (_, i) => { const p = hullPt(SHIP, -14 + (i / 29) * 27.95, v, s); return V(p[0], p[1], p[2] * 1.01); }));
        mesh(new THREE.TubeGeometry(c, 60, r, 6), m, R);
      }
      for (let x = -12; x <= 11; x += 1.6) mesh(new THREE.BoxGeometry(0.14, 1.0, 0.12), cream, R).position.set(x, deckAt(x) + 0.5, s * (SHIP.b(x) - 0.16));
    }
    mesh(new THREE.BoxGeometry(0.4, 4.6, 0.3), dark, R).position.set(-14.1, 0.2, 0);                       // rudder
    rod(V(12.4, 5.2, 0), V(20.5, 8.2, 0), 0.24, wood, R, 0.1);                                               // bowsprit
    // deck furniture: try-works (brick oven), hatch, cabin, barrels
    const brick = lam("seaBrick", () => ({ map: ctex("seaBrick", 256, 256, (g) => { g.fillStyle = "#b9573f"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "#e0c3a6"; g.lineWidth = 5; for (let r = 0; r < 8; r++) for (let i = -1; i < 5; i++) g.strokeRect(i * 64 + (r % 2) * 32, r * 32, 64, 32); }) }));
    mesh(new THREE.BoxGeometry(2.0, 1.5, 2.4), brick, R).position.set(-4.3, deckAt(-4.3) + 0.75, 1.4);
    mesh(new THREE.BoxGeometry(3.4, 1.7, 3.6), cream, R).position.set(-11, deckAt(-11) + 0.85, 0);
    mesh(new THREE.BoxGeometry(3.8, 0.2, 4.0), dark, R).position.set(-11, deckAt(-11) + 1.75, 0);
    mesh(new THREE.BoxGeometry(2, 0.5, 2), dark, R).position.set(-1, deckAt(-1) + 0.25, 0);
    for (const [x, z] of [[1.6, 2.6], [2.5, 2.7], [10, 1.0]]) { const b = mesh(new THREE.CylinderGeometry(0.42, 0.42, 1, 12), col("barrel", "#9c6436"), R); b.position.set(x, deckAt(x) + 0.5, z); }
    // masts, yards, curved square sails, shrouds
    const cloth = lam("seaCloth", () => ({ map: sailTex(), side: THREE.DoubleSide }));
    ([[-8, 19, 0.8], [-0.6, 24, 1], [7.6, 21.5, 0.94]] as const).forEach(([x, h, k], mi) => {
      const y0 = deckAt(x); rod(V(x, y0 - 1, 0), V(x - 0.5, y0 + h, 0), 0.32, wood, R, 0.1);
      mesh(new THREE.CylinderGeometry(0.85, 0.65, 0.3, 12), dark, R).position.set(x - 0.2, y0 + h * 0.47, 0);
      ([[0.13, 0.42, 10.6, 9.4], [0.45, 0.70, 9.2, 7.6], [0.72, 0.9, 7.2, 5.4]] as const).forEach(([a, b, wb, wt], si) => {
        if (mi === 0 && si === 0) return;
        const H = (b - a) * h, g = new THREE.Group(); g.position.set(x + 0.25, y0 + a * h, 0); g.rotation.y = -0.32; R.add(g);
        const s = mesh(grid(12, 10, (u, v) => { const w = (wb + (wt - wb) * v) * k; return [1.7 * k * Math.sin(Math.PI * (0.08 + 0.84 * u)) * Math.sin(Math.PI * (0.12 + 0.76 * v)) - 0.3, v * H + 0.25 * Math.sin(Math.PI * u) * (1 - v), (u - 0.5) * w, u, v]; }), cloth, g);
        this.sails.push({ m: s, top: H });
        rod(V(-0.1, H, -wt * k / 2 - 0.5), V(-0.1, H, wt * k / 2 + 0.5), 0.13, wood, g);
      });
      for (const s of [-1, 1]) for (let q = -2; q <= 2; q++) rod(V(x + q * 0.75 - 0.4, SHIP.rail(x), s * (SHIP.b(x) + 0.05)), V(x - 0.3, y0 + h * 0.5, s * 0.35), 0.035, rope, R, 0.035, false);
      for (const s of [-1, 1]) for (let r = 1; r < 9; r++) { const u = r / 10, z = s * (SHIP.b(x) * (1 - u) + 0.35 * u), y = SHIP.rail(x) + (y0 + h * 0.5 - SHIP.rail(x)) * u, w = 1.5 * (1 - u) + 0.05; rod(V(x - 0.4 - w, y, z), V(x - 0.4 + w, y, z), 0.022, rope, R, 0.022, false); }
    });
    for (const [a, b] of [[V(7.2, 22, 0), V(20, 8, 0)], [V(7.3, 15, 0), V(16.5, 6.7, 0)], [V(-1, 24, 0), V(7.4, 14, 0)], [V(-8.4, 20, 0), V(-0.8, 12, 0)], [V(-8.4, 20, 0), V(-14, 5.2, 0)]]) rod(a, b, 0.035, rope, R, 0.035, false);
    for (const [a, b, c] of [[V(8.6, 19.5, 0), V(18.9, 8.1, 0), V(9.4, 9, 1.2)], [V(8.4, 13, 0), V(15.6, 6.8, 0), V(9, 6.8, 1.1)]])  // jibs
      mesh(grid(8, 8, (u, v) => { const p = a.clone().lerp(b, u).lerp(c, v); return [p.x, p.y, p.z + 1.1 * Math.sin(Math.PI * v) * Math.sin(Math.PI * u), v, 1 - u]; }), cloth, R);
    this.flag = mesh(grid(14, 2, (u, v) => [-u * 3.4, v * 1.9, 0, u, v]), lam("seaFlagM", () => ({ map: flagT(), side: THREE.DoubleSide })), R); this.flag.position.set(-14.2, 8.2, 0);
    rod(V(-13.7, 4.6, 0), V(-14.4, 10.4, 0), 0.08, wood, R);
    // the stove-in bow: black star-shaped hole with splintered planks (starboard side, facing -z)
    for (const s of [-1, 1]) {
      const st = new THREE.Shape(); for (let i = 0; i <= 18; i++) { const a = (i / 18) * Math.PI * 2, r = i % 2 ? 0.95 : 1.75 + 0.35 * Math.sin(i * 2.3); st[i ? "lineTo" : "moveTo"](r * 1.25 * Math.cos(a), r * Math.sin(a)); }
      const h = mesh(new THREE.ShapeGeometry(st), new THREE.MeshBasicMaterial({ color: "#120d16", side: THREE.DoubleSide }), this.hole); const p = hullPt(SHIP, 10.4, 0.62, s);
      h.position.set(p[0], p[1], p[2] + s * 0.22); h.rotation.y = s * 0.62;
      for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.28, b = mesh(new THREE.BoxGeometry(1.1, 0.24, 0.1), i % 2 ? col("spl", "#c98d52") : col("spl2", "#8c5b36"), this.hole); b.position.set(p[0] + 1.7 * Math.cos(a), p[1] + 1.35 * Math.sin(a), p[2] + s * (0.35 - 0.6 * Math.cos(a))); b.rotation.set(0.4 * Math.sin(i * 3), s * 0.62, a + 0.3); }
    }
    R.add(this.hole);
  }
  update(t: number) {
    this.root.matrixAutoUpdate = false; this.root.matrix.copy(frameOf("ship", t)); this.root.visible = trk("ship.on", t, 1) > 0.5;
    this.hole.visible = trk("hole", t) > 0.5;
    const k = trk("sails", t, 1); for (const s of this.sails) { s.m.scale.y = k; s.m.position.y = s.top * (1 - k); }
    const p = this.flag.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const u = -p.getX(i) / 3.4; p.setZ(i, 0.35 * u * Math.sin(t * 6 - u * 6)); } p.needsUpdate = true;
  }
}

// ---------------- sperm whale (26 m, head toward +x) ----------------
const WL = 26, S2X = (s: number) => WL / 2 - s * WL;
const wTop = spl([[0, 0.52], [0.006, 1.15], [0.022, 1.75], [0.08, 2.35], [0.3, 2.6], [0.45, 2.55], [0.6, 2.25], [0.68, 2.2], [0.74, 1.65], [0.9, 0.85], [1, 0.5]]);
const wBot = spl([[0, 0.48], [0.006, -0.2], [0.022, -0.8], [0.08, -1.1], [0.27, -1.25], [0.36, -2.1], [0.5, -2.6], [0.64, -2.1], [0.8, -1.15], [0.92, -0.6], [1, -0.35]]);
const wWid = spl([[0, 0.05], [0.006, 0.7], [0.022, 1.2], [0.08, 1.65], [0.3, 1.95], [0.45, 2.35], [0.6, 2.0], [0.78, 1.1], [0.92, 0.42], [1, 0.22]]);
const wExp = (s: number) => 2 / (s < 0.3 ? 3.4 : 3.4 - 1.2 * Math.min(1, (s - 0.3) / 0.15));
const wPt = (s: number, a: number): [number, number, number] => {
  const T = wTop(s), B = wBot(s), c = Math.cos(a), n = Math.sin(a), e = wExp(s), pw = (v: number) => Math.sign(v) * Math.abs(v) ** e;
  return [S2X(s), (T + B) / 2 - ((T - B) / 2) * pw(c), wWid(s) * pw(n)]; // a = 0 belly, pi = back
};
const whaleTex = (white: boolean) => ctex("whaleT" + white, 2048, 1024, (g) => { // x = along (0 snout), y = around
  const C = white ? ["#f4efe6", "#dcd8d6", "#c3c3cc", "#aeb0bd"] : ["#5d6f86", "#51627a", "#7f91a6", "#33415a"];
  g.fillStyle = C[0]; g.fillRect(0, 0, 2048, 1024);
  const gr = g.createLinearGradient(0, 0, 0, 1024); [[0, 1], [0.2, 0.75], [0.3, 0], [0.7, 0], [0.8, 0.75], [1, 1]].forEach(([p, a]) => gr.addColorStop(p, C[2] + Math.round(a * 255).toString(16).padStart(2, "0"))); g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  g.fillStyle = C[1]; for (let i = 0; i < 60; i++) { const x = (i * 331) % 2048, y = 300 + ((i * 197) % 424); g.beginPath(); g.ellipse(x, y, 22 + (i % 5) * 12, 9 + (i % 3) * 5, 0, 0, 7); g.fill(); }
  g.strokeStyle = C[3]; g.lineCap = "round"; g.lineWidth = 6; // prune wrinkles behind the head
  for (let i = 0; i < 70; i++) { const x = 800 + ((i * 173) % 1050), y = 170 + ((i * 263) % 690); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 40, y + 12 * Math.sin(i), x + 70 + (i % 4) * 22, y + 4); g.stroke(); }
  g.strokeStyle = white ? "#a08f8c" : "#b9c6d4"; g.lineWidth = 7; // scars on the head
  for (const [x, y, l, a] of [[90, 330, 170, 0.3], [160, 400, 120, -0.4], [240, 650, 190, 0.2], [120, 700, 110, -0.5], [360, 300, 130, 0.5], [330, 720, 120, 0.1]]) for (const d of [0, 20]) { g.beginPath(); g.moveTo(x + d, y + d); g.lineTo(x + d + l * Math.cos(a), y + d + l * Math.sin(a)); g.stroke(); }
});
class Whale {
  root = new THREE.Group(); private body: THREE.Mesh; private base: Float32Array; private fl: THREE.Group; private jaw = new THREE.Group(); private brow: THREE.Mesh[] = []; private lids: THREE.Mesh[] = [];
  private pec: THREE.Group[] = []; private skin: THREE.MeshLambertMaterial[]; private flat: THREE.MeshLambertMaterial[]; private parts: THREE.Mesh[] = [];
  constructor() {
    const R = this.root; this.skin = [false, true].map((w) => lam("whaleM" + w, () => ({ map: whaleTex(w), side: THREE.DoubleSide })));
    this.flat = [col("wf", "#5d6f86", THREE.DoubleSide), col("wfW", "#f4efe6", THREE.DoubleSide)]; const sk = this.skin[0], S = (m: THREE.Mesh) => { this.parts.push(m); return m; };
    const g = grid(72, 48, (a, c) => { const s = a ** 1.6; return [...wPt(s, c * Math.PI * 2), s, c] as [number, number, number, number, number]; });
    // weld the belly seam's normals
    const nn = g.attributes.normal; for (let i = 0; i <= 72; i++) { const a = i * 49, b = a + 48, v = V(nn.getX(a) + nn.getX(b), nn.getY(a) + nn.getY(b), nn.getZ(a) + nn.getZ(b)).normalize(); nn.setXYZ(a, v.x, v.y, v.z); nn.setXYZ(b, v.x, v.y, v.z); }
    this.body = S(mesh(g, sk, R)); this.base = (g.attributes.position.array as Float32Array).slice();
    const nose = S(mesh(new THREE.SphereGeometry(1, 16, 12), sk, R)); nose.scale.setScalar(0.11); nose.position.set(S2X(0) - 0.04, 0.5, 0);
    // flukes
    this.fl = new THREE.Group(); const f = new THREE.Shape(); f.moveTo(1.0, 0); f.bezierCurveTo(0.6, 1.4, -0.4, 3.0, -2.2, 4.3); f.bezierCurveTo(-2.6, 3.0, -2.5, 1.2, -1.7, 0); f.bezierCurveTo(-2.5, -1.2, -2.6, -3.0, -2.2, -4.3); f.bezierCurveTo(-0.4, -3.0, 0.6, -1.4, 1.0, 0);
    const fg = new THREE.ExtrudeGeometry(f, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.14, bevelSize: 0.12, bevelSegments: 2, curveSegments: 16 }); fg.rotateX(-Math.PI / 2);
    const fu = fg.attributes.uv; for (let i = 0; i < fu.count; i++) fu.setXY(i, 0.9, 0.5 + 0.02 * (i % 3)); S(mesh(fg, sk, this.fl)); R.add(this.fl);
    // pectoral fins, low hump ridge
    for (const s of [-1, 1]) { const p = new THREE.Group(), m = S(mesh(new THREE.SphereGeometry(1, 16, 10), sk, p)); m.scale.set(0.95, 0.18, 2.1); m.position.z = s * 1.7; p.position.set(S2X(0.42), -1.6, s * 1.9); this.pec.push(p); R.add(p); }
    for (const [s, r] of [[0.67, 0.75], [0.74, 0.42], [0.79, 0.32], [0.84, 0.25]]) { const m = S(mesh(new THREE.SphereGeometry(1, 12, 8), sk, R)); m.scale.set(r * 1.5, r * 0.8, r * 0.5); m.position.set(S2X(s), wTop(s) + 0.02, 0); m.userData.s = s; }
    // jaw + teeth + mouth lining
    const jw = spl([[0, 0.18], [0.1, 0.38], [0.6, 0.45], [1, 0.95]]);
    S(mesh(grid(20, 14, (a, c) => { const an = c * Math.PI * 2; return [6.6 - a * 6.6, -0.34 * Math.cos(an) - 0.1 - 0.35 * a, jw(a) * Math.sin(an), 0.25, c < 0.5 ? 0.06 : 0.94]; }), sk, this.jaw));
    const pink = col("mouth", "#d98a94"), tooth = col("tooth", "#fff6df"); const pl = mesh(new THREE.BoxGeometry(5.8, 0.06, 0.5), pink, this.jaw); pl.position.set(3.4, 0.14, 0); pl.rotation.z = 0.05;
    for (let i = 0; i < 11; i++) for (const s of [-1, 1]) { const m = mesh(new THREE.ConeGeometry(0.1, 0.42, 7), tooth, this.jaw); m.position.set(1.0 + i * 0.52, 0.32 - 0.028 * (10 - i), s * (0.2 + 0.014 * (10 - i))); }
    this.jaw.position.set(S2X(0.3), -1.25, 0); R.add(this.jaw);
    const roof = mesh(new THREE.BoxGeometry(6.4, 0.1, 1.0), pink, R); roof.position.set(S2X(0.17), -1.16, 0);
    // eyes: small, low, just behind the jaw hinge; heavy brow
    for (const s of [-1, 1]) {
      const p = wPt(0.335, s > 0 ? 1.12 : -1.12), w = mesh(new THREE.SphereGeometry(0.36, 16, 12), col("eyeW", "#fdf6e6"), R), k = mesh(new THREE.SphereGeometry(0.2, 12, 10), new THREE.MeshBasicMaterial({ color: "#17101c" }), R);
      const gl = mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffffff" }), R);
      w.position.set(p[0], p[1], p[2] - s * 0.08); k.position.set(p[0] + 0.1, p[1] - 0.02, p[2] + s * 0.13); gl.position.set(p[0] + 0.17, p[1] + 0.08, p[2] + s * 0.32);
      const b = S(mesh(new THREE.CapsuleGeometry(0.22, 0.6, 8, 14), sk, R)); b.position.set(p[0] + 0.02, p[1] + 0.3, p[2] - s * 0.0); b.rotation.z = Math.PI / 2 - 0.36; this.brow.push(b);
      const l = S(mesh(new THREE.SphereGeometry(0.4, 14, 10), sk, R)); l.position.copy(w.position); this.lids.push(l);
    }
  }
  /** undulation: vertical bend growing toward the tail */
  private bend(x: number, t: number) { const u = Math.max(0, (6 - x) / 19), A = trk("whale.beat", t, 0.8), w = trk("whale.phase", t, t * 3.2); return A * u * u * Math.sin(w - u * 1.9) + trk("whale.arch", t) * u * u; }
  update(t: number) {
    const R = this.root; R.visible = trk("whale.on", t, 1) > 0.5; R.matrixAutoUpdate = false; R.matrix.copy(frameOf("whale", t));
    const sk = this.skin[trk("whale.white", t) > 0.5 ? 1 : 0]; const wh = trk("whale.white", t) > 0.5 ? 1 : 0; this.parts.forEach((p, i) => { p.material = i === 0 ? sk : this.flat[wh]; });
    const p = this.body.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, this.base[i * 3 + 1] + this.bend(this.base[i * 3], t)); p.needsUpdate = true;
    for (const m of this.parts) if (m.userData.s) m.position.y = wTop(m.userData.s) + 0.02 + this.bend(m.position.x, t);
    const x = S2X(1), sl = (this.bend(x + 1, t) - this.bend(x, t)); this.fl.position.set(x - 0.3, 0.05 + this.bend(x, t), 0);
    this.fl.rotation.z = Math.atan(sl) + trk("whale.beat", t, 0.8) * 0.38 * Math.cos(trk("whale.phase", t, t * 3.2) - 2.1) ;
    this.jaw.rotation.z = -trk("whale.jaw", t, 4) * R2;
    this.pec.forEach((g, i) => { g.rotation.set((i ? 1 : -1) * (0.5 + 0.12 * Math.sin(t * 2)), 0, 0); });
    const bl = trk("whale.blink", t); this.lids.forEach((l) => { l.visible = bl > 0.02; l.scale.set(1, 1, 1); });
  }
}

// ---------------- whaleboats ----------------
const BOAT: Hull = { L: 8.6, b: (x) => 1.12 * Math.sqrt(Math.max(0.0009, 1 - (Math.abs(x) / 4.3) ** 2.4)), keel: (x) => -0.35 + 0.35 * (x / 4.3) ** 4, rail: (x) => 0.78 + 0.55 * (Math.abs(x) / 4.3) ** 2.2, sharp: (x) => 0.6 + 0.9 * (Math.abs(x) / 4.3) ** 2 };
const boatTex = () => ctex("seaBoat", 512, 256, (g) => { g.fillStyle = "#f1e4c6"; g.fillRect(0, 0, 512, 256); g.fillStyle = "#3f7f9a"; g.fillRect(0, 0, 512, 52); g.strokeStyle = "rgba(90,60,40,.5)"; g.lineWidth = 4; for (let y = 52; y < 256; y += 34) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); } });
class Boat {
  root = new THREE.Group(); private rig = new THREE.Group(); private oars: THREE.Group[] = [];
  constructor(private n: string) {
    const R = this.root, w = col("oar", "#c08a50"), dk = col("dark", "#4a3426");
    mesh(hullGeo(BOAT), lam("seaBoatM", () => ({ map: boatTex(), side: THREE.DoubleSide })), R);
    mesh(grid(20, 2, (a, c) => { const x = -3.9 + a * 7.8; return [x, 0.12, (2 * c - 1) * BOAT.b(x) * 0.9, a, c]; }), col("boatIn", "#a97a4c", THREE.DoubleSide), R);
    for (const s of [-1, 1]) mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 21 }, (_, i) => { const p = hullPt(BOAT, -4.3 + i * 0.43, 1, s); return V(...p); })), 40, 0.06, 6), dk, R);
    for (const x of [-2.6, -1.1, 0.5, 2.0]) mesh(new THREE.BoxGeometry(0.3, 0.08, BOAT.b(x) * 1.9), w, R).position.set(x, 0.5, 0);
    for (let i = 0; i < 4; i++) { const g = new THREE.Group(), s = i % 2 ? 1 : -1; rod(V(0, 0, 0), V(0, -0.9, s * 3.2), 0.045, w, g); const b = mesh(new THREE.BoxGeometry(0.28, 0.9, 0.05), w, g); b.position.set(0, -0.95, s * 3.35); b.rotation.x = s * 1.28; g.position.set(-2 + i * 1.3, 0.95, s * 0.95); this.oars.push(g); R.add(g); }
    rod(V(0.9, 0, 0), V(0.75, 6, 0), 0.08, w, this.rig, 0.05); rod(V(0.7, 1.35, 0), V(-2.9, 1.6, 0.5), 0.05, w, this.rig);
    mesh(grid(8, 8, (u, v) => { const y = 1.45 + v * 4.1, L = 3.5 * (1 - 0.62 * v) * u; return [0.72 - L, y + 0.25 * u * (1 - v), 0.5 * u + 0.75 * Math.sin(Math.PI * u) * Math.sin(Math.PI * Math.min(1, v * 0.9 + 0.08)), u, v]; }), lam("seaCloth", () => ({})), this.rig);
    R.add(this.rig);
  }
  update(t: number) {
    const R = this.root; R.visible = trk(this.n + ".on", t) > 0.5; R.matrixAutoUpdate = false; R.matrix.copy(frameOf(this.n, t));
    const s = trk(this.n + ".sail", t) > 0.5; this.rig.visible = s; this.oars.forEach((o, i) => { o.visible = !s; o.rotation.set(0.1 * Math.sin(t * 2.6) * (i % 2 ? 1 : -1), 0.45 * Math.cos(t * 2.6) * (i % 2 ? 1 : -1), 0); });
  }
}

// ---------------- debris thrown by the impacts ----------------
class Debris {
  root = new THREE.Group(); private ps: THREE.Mesh[] = []; private D: [number, number, number, number, number, number?][] = (SPEC.set as any).debris ?? []; // [t, x, y, z, n]
  constructor() { let k = 0; for (const [, , , , n] of this.D) for (let i = 0; i < n; i++, k++) this.ps.push(mesh(new THREE.BoxGeometry(0.5 + (k % 4) * 0.42, 0.12, 0.28), col("spl" + (k % 2 ? "" : "2"), k % 2 ? "#c98d52" : "#8c5b36"), this.root)); }
  update(t: number) {
    let k = 0; const h = (i: number, s: number) => { const v = Math.sin(i * 91.7 + s * 47.3) * 43758.5; return v - Math.floor(v); };
    for (const [t0, x, y, z, n, end] of this.D) for (let i = 0; i < n; i++, k++) {
      const u = t - t0, m = this.ps[k]; m.visible = u > 0 && t < (end ?? t0 + 9); if (!m.visible) continue;
      const vx = (h(i, 1) - 0.35) * 9, vz = -(h(i, 2) * 11 - 3), vy = 5 + 9 * h(i, 3), px = x + vx * Math.min(u, 2), pz = z + vz * Math.min(u, 2), py = y + vy * u - 6.5 * u * u, sea = seaH(px, pz, t) + 0.05;
      m.position.set(px, Math.max(py, sea), pz); const w = Math.min(u, 1.6); if (py > sea) m.rotation.set(w * 7 * h(i, 4), w * 5, w * 6 * h(i, 5)); else m.rotation.set(0.06 * Math.sin(t * 2 + i), i, 0.05);
    }
  }
}

// ---------------- raft, shark, island, pack ice, moon, stars, rain ----------------
const rnd = (i: number, s = 0) => { const v = Math.sin(i * 91.7 + s * 47.3 + 3.1) * 43758.5; return v - Math.floor(v); };
export const islH = (r: number) => 2.7 * (1 - (r / 24) ** 2) - 0.25;
class Raft {
  root = new THREE.Group();
  constructor() {
    const R = this.root, w = col("raftW", "#b98a55"), d = col("raftD", "#8c6238"), cl = lam("seaCloth", () => ({ map: sailTex(), side: THREE.DoubleSide }));
    for (let i = 0; i < 8; i++) mesh(new THREE.BoxGeometry(3.4, 0.16, 0.4), i % 2 ? w : d, R).position.set(0, 0.22, -1.6 + i * 0.455);
    for (const x of [-1.3, 0, 1.3]) mesh(new THREE.BoxGeometry(0.22, 0.24, 3.7), d, R).position.set(x, 0.04, 0);
    for (const x of [-1.25, 1.25]) for (const z of [-1.7, 1.7]) { const b = mesh(new THREE.CylinderGeometry(0.34, 0.34, 1.1, 12), col("drum", "#5f7f8a"), R); b.rotation.z = Math.PI / 2; b.position.set(x, -0.1, z); }
    for (const [x, z] of [[-1.5, -0.1], [1.5, -0.1], [-1.5, 1.6], [1.5, 1.6]]) rod(V(x, 0.2, z), V(x, 2.75, z), 0.05, w, R);
    mesh(grid(8, 6, (u, v) => [-1.6 + 3.2 * u, 2.75 - 0.35 * Math.sin(Math.PI * u) * Math.sin(Math.PI * v), -0.15 + 1.8 * v, u, v]), cl, R);
    const b = mesh(new THREE.BoxGeometry(0.7, 0.45, 0.5), col("crate", "#a5503f"), R); b.position.set(1.0, 0.5, 1.1);
  }
  update(t: number) { this.root.visible = trk("raft.on", t) > 0.5; this.root.matrixAutoUpdate = false; this.root.matrix.copy(frameOf("raft", t)); }
}
class Shark {
  root = new THREE.Group();
  constructor(private n: string) {
    const R = this.root, m = col("shark", "#6d7f8f", THREE.DoubleSide), L = 4.6, tp = spl([[0, 0.02], [0.12, 0.3], [0.35, 0.55], [0.6, 0.42], [0.85, 0.16], [1, 0.08]]), bt = spl([[0, -0.02], [0.12, -0.28], [0.35, -0.5], [0.6, -0.36], [0.85, -0.12], [1, -0.06]]), wd = spl([[0, 0.02], [0.12, 0.34], [0.35, 0.52], [0.6, 0.36], [0.85, 0.12], [1, 0.05]]);
    mesh(grid(24, 18, (a, c) => { const n = c * Math.PI * 2; return [L / 2 - a * L, (tp(a) + bt(a)) / 2 - ((tp(a) - bt(a)) / 2) * Math.cos(n), wd(a) * Math.sin(n), a, c]; }), m, R);
    const fin = (p: [number, number][], x: number, y: number, rx = 0, z = 0) => { const s = new THREE.Shape(); p.forEach(([a, b], i) => (i ? s.lineTo(a, b) : s.moveTo(a, b))); const g = new THREE.ExtrudeGeometry(s, { depth: 0.07, bevelEnabled: false }); const f = mesh(g, m, R); f.position.set(x, y, z - 0.035); f.rotation.x = rx; };
    fin([[0.55, 0], [-0.25, 1.15], [-0.42, 1.1], [-0.4, 0]], 0.35, 0.45); fin([[0.3, 0], [-0.55, 1.05], [-0.35, 0.1], [-0.6, -0.6], [0, -0.1]], -2.2, 0);
    for (const s of [-1, 1]) fin([[0.4, 0], [-0.35, 1.2], [-0.3, 0]], 0.7, -0.2, s * 1.9, s * 0.3);
  }
  update(t: number) { this.root.visible = trk(this.n + ".on", t) > 0.5; this.root.matrixAutoUpdate = false; this.root.matrix.copy(frameOf(this.n, t)); }
}
class Island {
  root = new THREE.Group();
  constructor() {
    const R = this.root, sand = col("sand", "#f0d79a"), grass = col("isG", "#6fae52"), dk = col("isD", "#4c8a45", THREE.DoubleSide), tr = col("palmT", "#a87848"), rk = col("rock", "#8d8791");
    mesh(grid(30, 64, (a, c) => { const r = 27 * a, n = c * Math.PI * 2, w = 1 + 0.07 * Math.sin(n * 3 + 1) + 0.05 * Math.sin(n * 5); return [r * w * Math.sin(n), islH(r), r * w * Math.cos(n), a, c]; }), sand, R);
    for (const [x, z, r, h] of [[2, 9, 11, 7.5], [-9, 11, 8, 4.5], [11, 12, 7, 5]]) { const m = mesh(new THREE.SphereGeometry(1, 28, 16), grass, R); m.scale.set(r, h, r * 0.8); m.position.set(x, 0.6, z); }
    [[-7, -5, 7.5, 1.6], [-9.5, -2, 6, -1.4], [8.5, -5.5, 8, -1.8], [11, -1, 6.4, 1.5], [3, 2, 9.5, 1.2], [-2.5, 1, 8, -1]].forEach(([x, z, h, l], i) => {
      const y = islH(Math.hypot(x, z)), c = new THREE.QuadraticBezierCurve3(V(x, y - 0.3, z), V(x + l * 0.2, y + h * 0.6, z), V(x + l, y + h, z)); mesh(new THREE.TubeGeometry(c, 14, 0.2, 7), tr, R);
      for (let k = 0; k < 9; k++) { const a = (k / 9) * 6.283 + i, g = mesh(grid(8, 2, (u, v) => { const L = 3.3 * u, w = 0.62 * Math.sin(Math.PI * Math.min(1, u * 0.93 + 0.07)) * (v - 0.5) * 2, dy = 0.75 * Math.sin(u * 2.2) - 1.9 * u * u - 0.16 * Math.abs(v - 0.5) * 2; return [L * Math.cos(a) - w * Math.sin(a), dy, L * Math.sin(a) + w * Math.cos(a), u, v]; }), k % 2 ? grass : dk, R); g.position.set(x + l, y + h, z); }
      for (let k = 0; k < 3; k++) mesh(new THREE.SphereGeometry(0.24, 10, 8), tr, R).position.set(x + l + 0.3 * Math.cos(k * 2.1), y + h - 0.25, z + 0.3 * Math.sin(k * 2.1));
    });
    for (const [x, z, r] of [[-14, -9, 1.6], [-12.4, -10.6, 0.9], [15, -8, 1.9], [13, -10.5, 0.8]]) { const m = mesh(new THREE.DodecahedronGeometry(r, 0), rk, R); m.position.set(x, islH(Math.hypot(x, z)) + r * 0.3, z); m.rotation.set(x, z, r); }
  }
  update(t: number) { this.root.visible = trk("isl.on", t) > 0.5; this.root.position.set(trk("isl.x", t), 0, trk("isl.z", t)); }
}
class Ice {
  root = new THREE.Group(); private fl: THREE.Mesh[] = [];
  constructor() {
    if (!(SPEC.set as any).ice) return;
    const top = col("iceT", "#f4fbff"), berg = col("berg", "#dff2fb"), P: [number, number, number][] = [[4, -15.5, 8.6]];
    for (let i = 0; i < 5200 && P.length < 330; i++) { const a = rnd(i, 1) * 6.283, d = 4 + 135 * rnd(i, 2) ** 0.8, x = d * Math.cos(a), z = d * Math.sin(a), r = 1.2 + 4.8 * rnd(i, 3) ** 1.6 + d * 0.025; if ((x / (15 + r)) ** 2 + (z / (4.4 + r)) ** 2 < 1) continue; if (P.some(([px, pz, pr]) => Math.hypot(px - x, pz - z) < (pr + r) * 0.93)) continue; P.push([x, z, r]); }
    P.forEach(([x, z, r], i) => { const n = 9, s = new THREE.Shape(); for (let k = 0; k <= n; k++) { const a = ((k % n) / n) * 6.283, q = r * (0.86 + 0.2 * rnd(i * 13 + (k % n), 5)); s[k ? "lineTo" : "moveTo"](q * Math.cos(a), q * Math.sin(a)); }
      const g = new THREE.ExtrudeGeometry(s, { depth: 0.9, bevelEnabled: true, bevelThickness: 0.1, bevelSize: 0.12, bevelSegments: 1 }); g.rotateX(-Math.PI / 2); const m = mesh(g, top, this.root); m.position.set(x, -0.5, z); this.fl.push(m); });
    for (let i = 0; i < 46; i++) { const a = (i / 46) * 6.283, m = mesh(new THREE.BoxGeometry(1.4 + 1.6 * rnd(i, 7), 0.55, 1.2 + rnd(i, 8)), i % 3 ? top : berg, this.root); m.position.set(15.6 * Math.cos(a), 0.35 + 0.5 * rnd(i, 9), 5.1 * Math.sin(a)); m.rotation.set((rnd(i, 1) - 0.5) * 1.5, a, (rnd(i, 2) - 0.5) * 1.6); } // pressure ridge round the hull
    for (const [x, z, r] of [[-52, 88, 17], [44, 105, 22], [110, 60, 18], [-110, 40, 20], [85, -80, 19], [-75, -95, 21]]) { const g = new THREE.IcosahedronGeometry(1, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = Math.round(p.getX(i) * 50 + p.getY(i) * 130 + p.getZ(i) * 310), q = 0.8 + 0.45 * rnd(k, 4); p.setXYZ(i, p.getX(i) * q, p.getY(i) * q * (p.getY(i) > 0 ? 1.25 : 0.4), p.getZ(i) * q); } g.computeVertexNormals(); const m = mesh(g, berg, this.root); m.scale.set(r, r * 0.8, r * 0.8); m.position.set(x, 0, z); }
  }
  update(t: number) { this.root.visible = trk("ice.on", t, 1) > 0.5; }
}
class Air { // moon, stars and rain live around the camera
  root = new THREE.Group(); private moon: THREE.Mesh; private stars: THREE.Points; private rain: THREE.InstancedMesh; private mm: THREE.MeshBasicMaterial;
  constructor() {
    this.mm = new THREE.MeshBasicMaterial({ map: ctex("moonT", 512, 512, (g) => { g.fillStyle = "#fffbe8"; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.fillStyle = "#e3dcc4"; for (const [x, y, r] of [[170, 180, 60], [320, 150, 38], [340, 300, 70], [200, 350, 44], [110, 290, 26], [270, 240, 22]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } }), transparent: true, fog: false, depthWrite: false });
    this.moon = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), this.mm); const sp: number[] = []; for (let i = 0; i < 420; i++) { const a = rnd(i, 1) * 6.283, e = 0.06 + 1.2 * rnd(i, 2); sp.push(950 * Math.cos(a) * Math.cos(e), 950 * Math.sin(e), 950 * Math.sin(a) * Math.cos(e)); }
    const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(sp, 3)); this.stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: "#eaf2ff", size: 4.2, sizeAttenuation: true, fog: false, depthWrite: false }));
    this.rain = new THREE.InstancedMesh(new THREE.BoxGeometry(0.018, 0.95, 0.018), new THREE.MeshBasicMaterial({ color: "#dcebf2", transparent: true, opacity: 0.55, depthWrite: false, fog: false }), 700);
    for (const o of [this.moon, this.stars, this.rain]) { o.layers.set(NOINK); o.frustumCulled = false; this.root.add(o); }
  }
  update(t: number, cam: THREE.Camera, light: string, under: boolean) {
    const n = light === "night" && !under; this.moon.visible = this.stars.visible = n; this.rain.visible = light === "storm" && !under;
    const f = V(0, 0, 0); cam.getWorldDirection(f); const h = Math.hypot(f.x, f.z) || 1;
    if (n) { const e = 0.33, d = 880; this.moon.position.set(cam.position.x + (f.x / h) * d * Math.cos(e) + (f.z / h) * 60, cam.position.y + d * Math.sin(e), cam.position.z + (f.z / h) * d * Math.cos(e) - (f.x / h) * 60); this.moon.scale.setScalar(118); this.moon.lookAt(cam.position); this.stars.position.copy(cam.position); this.mm.color.set("#ffffff").lerp(new THREE.Color("#b5402c"), trk("moon.red", t)); }
    if (this.rain.visible) { const m = new THREE.Matrix4(), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.1, 0, 0.28)), s = V(1, 1, 1), W = 26; for (let i = 0; i < 700; i++) { const w = (v: number) => ((v % W) + W) % W - W / 2, y = w(rnd(i, 2) * W - t * 30 - cam.position.y), x = w(rnd(i, 1) * W + t * 8.5 - cam.position.x), z = w(rnd(i, 3) * W - cam.position.z); this.rain.setMatrixAt(i, m.compose(V(cam.position.x + x, cam.position.y + y, cam.position.z + z), q, s)); } this.rain.instanceMatrix.needsUpdate = true; }
  }
}

// ---------------- the ocean surface ----------------
const FN = 6;
export class SeaSet {
  root = new THREE.Group(); private ship = new Ship(); private whale = new Whale(); private boats = ["boat0", "boat1", "boat2"].map((n) => new Boat(n)); private deb = new Debris(); private more = [new Raft(), new Shark("fish0"), new Shark("fish1"), new Island(), new Ice()]; private air = new Air();
  private sea: THREE.Mesh; private polar: Float32Array; private shafts = new THREE.Group();
  private U = { sT: { value: 0 }, sA: { value: 1 }, sObj: { value: Array.from({ length: FN }, () => new THREE.Vector4()) }, sDim: { value: Array.from({ length: FN }, () => new THREE.Vector4()) }, sUnder: { value: 0 }, sLite: { value: new THREE.Color() }, sDeep: { value: new THREE.Color() } };
  constructor(WU: Record<string, THREE.IUniform>) {
    this.root.add(this.ship.root, this.whale.root, this.deb.root, ...this.boats.map((b) => b.root), ...this.more.map((b) => b.root), this.air.root);
    const NR = 190, NA = 300, pol: number[] = [], ix: number[] = [];
    for (let i = 0; i <= NR; i++) { const r = 0.4 + 1.25 * i * (1 + i * 0.002) * 0.5 + 900 * (i / NR) ** 7; for (let j = 0; j < NA; j++) { const a = (j / NA) * Math.PI * 2; pol.push(r * Math.cos(a), r, r * Math.sin(a)); } }
    for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = i * NA + j, b = i * NA + ((j + 1) % NA), c = a + NA, d = b + NA; ix.push(a, b, d, a, d, c); }
    this.polar = new Float32Array(pol); const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(pol.length), 3)); const n = new Float32Array(pol.length); for (let i = 1; i < n.length; i += 3) n[i] = 1; g.setAttribute("normal", new THREE.BufferAttribute(n, 3)); g.setIndex(ix);
    const m = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, WU, this.U);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWP;").replace("#include <project_vertex>", "#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", DECL).replace("#include <map_fragment>", COL).replace("#include <lights_fragment_begin>", "float sunVis = 1.0;\n" + LFB)
        .replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\n reflectedLight.directDiffuse = sUnder > 0.5 ? diffuseColor.rgb : diffuseColor.rgb * mix(mix(wShade, vec3(1.0), 0.25), vec3(1.0), sunVis);\n reflectedLight.indirectDiffuse = vec3(0.0);");
    };
    m.customProgramCacheKey = () => "sea3";
    this.sea = mesh(g, m, this.root); this.sea.castShadow = false;
    // underwater light shafts
    const st = ctex("shaft", 64, 256, (c) => { const h = c.createImageData(64, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 64; x++) { const i = (y * 64 + x) * 4, a = Math.sin((x / 63) * Math.PI) ** 1.5 * (1 - y / 255) ** 1.4; h.data[i] = h.data[i + 1] = h.data[i + 2] = 255; h.data[i + 3] = a * 255; } c.putImageData(h, 0, 0); });
    for (let i = 0; i < 12; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(2.5 + (i % 4) * 1.6, 46), new THREE.MeshBasicMaterial({ map: st, color: "#bff6ff", transparent: true, opacity: 0.2, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false })); s.layers.set(NOINK); s.frustumCulled = false; this.shafts.add(s); }
    this.root.add(this.shafts);
  }
  update(t: number, cam?: THREE.Camera, under = false, light = "day") {
    for (const m of this.more) m.update(t); if (cam) this.air.update(t, cam, light, under);
    this.ship.update(t); this.whale.update(t); this.deb.update(t); for (const b of this.boats) b.update(t);
    const p = this.sea.geometry.attributes.position as THREE.BufferAttribute, a = p.array as Float32Array, cx = cam?.position.x ?? 0, cz = cam?.position.z ?? 0;
    for (let i = 0; i < a.length; i += 3) { const x = cx + this.polar[i], z = cz + this.polar[i + 2], r = this.polar[i + 1]; a[i] = x; a[i + 2] = z; a[i + 1] = seaH(x, z, t) * Math.max(0, 1 - r / 420); }
    p.needsUpdate = true;
    const U = this.U; U.sT.value = t; U.sA.value = trk("amp", t, 1); U.sUnder.value = under ? 1 : 0; untone("#a6ecf0", U.sLite.value); untone("#3aa3b8", U.sDeep.value);
    const v = V(0, 0, 0), q = new THREE.Quaternion(), s = V(1, 1, 1);
    [["ship", 14.2, 3.9, 1], ["whale", 12.6, 2.3, trk("whale.foam", t, 1)], ["boat0", 4.3, 1.1, 0.6], ["boat1", 4.3, 1.1, 0.6], ["boat2", 4.3, 1.1, 0.6], trk("isl.on", t) > 0.5 ? ["isl", 23, 23, 1] : ["raft", 2.0, 2.0, 0.5]].forEach(([n, l, w, f], i) => {
      const nm = n as string, on = trk(nm + ".on", t, i < 2 ? 1 : 0); frameOf(nm, t).decompose(v, q, s);
      const d = V(1, 0, 0).applyQuaternion(q), y = Math.atan2(-d.z, d.x), sub = i === 1 ? Math.max(0, 1 - Math.max(0, -v.y - 1.6) / 2.2) * Math.max(0, 1 - Math.max(0, v.y - 3) / 3) : i === 0 ? Math.max(0, 1 - Math.max(0, -v.y - 6) / 4) : 1;
      U.sObj.value[i].set(v.x, v.z, Math.cos(y), Math.sin(y)); U.sDim.value[i].set(l as number, w as number, on > 0.5 ? (f as number) * sub : 0, trk(nm + ".wake", t, 0));
    });
    this.shafts.visible = under;
    if (under && cam) { const f = V(0, 0, 0); cam.getWorldDirection(f); this.shafts.children.forEach((c, i) => { const d = 16 + (i * 7) % 34, o = ((i * 37) % 60) - 30; c.position.set(cam.position.x + f.x * d - f.z * o * 0.6, -21, cam.position.z + f.z * d + f.x * o * 0.6); c.rotation.set(0, Math.atan2(-f.x, -f.z), 0.22 + 0.03 * Math.sin(t * 0.7 + i)); ((c as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = 0.12 + 0.08 * Math.sin(t * 1.1 + i * 2); }); }
  }
}
const DECL = `#include <common>
varying vec3 vWP; uniform vec3 wNearC, wMidC, wFarC, wCrest, wTrough, wGlint, wShade; uniform sampler2D wNearTex, wFarTex;
uniform float wTime, sT, sA, sUnder; uniform vec4 sObj[${FN}]; uniform vec4 sDim[${FN}]; uniform vec3 sLite, sDeep;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ return 0.55*vn(p) + 0.3*vn(p*2.1+7.3) + 0.15*vn(p*4.3+3.1); }`;
const wl = (f: string) => WV.map(([kx, kz, w, a]) => f.replace(/KX/g, kx.toFixed(4)).replace(/KZ/g, kz.toFixed(4)).replace(/WW/g, w.toFixed(4)).replace(/AA/g, a.toFixed(4))).join("\n");
const COL = `
  vec3 wV = vWP - cameraPosition; float wd = length(wV), hh = 0.0; vec2 gr = vec2(0.0);
  ${wl("{ float ph = KX*vWP.x + KZ*vWP.z + WW*sT; hh += AA*sin(ph); gr += AA*cos(ph)*vec2(KX, KZ); }")}
  hh *= sA; gr *= sA; vec2 wp = vWP.xz;
  float far = smoothstep(40.0, 260.0, wd);
  if (sUnder > 0.5) {
    float c1 = fb(wp*0.32 + vec2(sT*0.5, 0.0)), c2 = fb(wp*0.32 - vec2(0.0, sT*0.45) + 9.0);
    float ca = pow(1.0 - abs(c1 - c2)*3.0 < 0.0 ? 0.0 : 1.0 - abs(c1 - c2)*3.0, 4.0);
    diffuseColor.rgb = mix(mix(sDeep, sLite, 0.25 + 0.75*ca), sDeep, smoothstep(8.0, 75.0, wd));
  } else {
    float dep = asin(clamp(-wV.y / wd, 0.0, 1.0)), wf = 1.0 - smoothstep(0.0, 0.5, dep);
    vec3 wc = mix(mix(wNearC, wMidC, smoothstep(0.0, 0.6, wf)), wFarC, smoothstep(0.6, 1.0, wf));
    // painted swell: lit faces lean to the crest colour, backs to the trough colour, in soft-edged flat bands
    float sl = dot(gr, normalize(vec2(0.8, 0.6))) * 7.0 + hh * 0.35 + (fb(wp*0.35 + sT*0.15) - 0.5) * 0.9;
    wc = mix(wc, wTrough, smoothstep(0.12, 0.2, -sl) * 0.42 * (1.0 - 0.6*far)); wc = mix(wc, wTrough, smoothstep(0.42, 0.5, -sl) * 0.3 * (1.0 - far));
    wc = mix(wc, wCrest, smoothstep(0.2, 0.27, sl) * 0.24 * (1.0 - 0.7*far)); wc = mix(wc, wCrest, smoothstep(0.52, 0.58, sl) * 0.3 * (1.0 - far));
    // thin caustic net + glints
    float n1 = vn(wp*0.9 + vec2(sT*0.6, sT*0.2)), n2 = vn(wp*0.9 - vec2(sT*0.5, -sT*0.3) + 5.0), net = smoothstep(0.045, 0.02, abs(n1 - n2));
    wc = mix(wc, wCrest, net * 0.5 * (1.0 - smoothstep(18.0, 60.0, wd)));
    vec4 mk = texture2D(wFarTex, wp / 46.0 + vec2(sT*0.012, 0.0)); wc = mix(wc, wGlint, mk.b * 0.6 * smoothstep(20.0, 80.0, wd));
    // whitecaps on the highest crests
    float fn = fb(wp*0.8 + vec2(sT*0.35, 0.0)), cap = smoothstep(0.72, 0.8, hh / max(0.3, sA) * 0.75 + (fn - 0.5) * 1.3);
    float foam = cap * (1.0 - far);
    for (int i = 0; i < ${FN}; i++) if (sDim[i].z > 0.01) {
      vec2 d = wp - sObj[i].xy; vec2 l = vec2(d.x*sObj[i].z - d.y*sObj[i].w, d.x*sObj[i].w + d.y*sObj[i].z); // local: x forward
      vec2 e = l / sDim[i].xy; float r = (length(e) - 1.0) * min(sDim[i].y, 3.0), nz = (fb(wp*1.1 + sT*0.7) - 0.5) * 2.2, st = sDim[i].z;
      float w1 = 0.55 * st + sDim[i].w * 1.6 * smoothstep(-0.2, 1.0, e.x);
      foam = max(foam, 1.0 - smoothstep(w1, w1 + 0.16, r + nz*0.6));
      float rr = r + nz*0.45 - 1.5 - 0.5*sin(sT*1.6); foam = max(foam, (1.0 - smoothstep(0.08, 0.17, abs(rr))) * step(0.35, vn(wp*0.7)) * min(1.0, st) * 0.85);
      if (sDim[i].w > 0.0) { float b = max(0.0, sDim[i].x*0.75 - l.x), v = abs(abs(l.y) - (sDim[i].y*0.7 + b*0.30)); // V wake + churned trail
        float fade = 1.0 - smoothstep(20.0, 58.0*sDim[i].w, b); foam = max(foam, step(0.01, b) * (1.0 - smoothstep(0.35, 0.6, v + nz*0.55 - 0.2)) * fade);
        float tr = step(sDim[i].x*0.9, -l.x) * (1.0 - smoothstep(0.9, 1.3, abs(l.y)/ (sDim[i].y*0.9) + nz*0.4)); foam = max(foam, tr * step(0.42, fb(wp*0.9 - sT*0.2)) * fade); }
    }
    vec3 fc = mix(wGlint, wCrest, 0.18); diffuseColor.rgb = mix(wc, fc, clamp(foam, 0.0, 1.0) * 0.95);
  }`;
