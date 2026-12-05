// The Pisa set: lawn piazza, the leaning tower (nested levels: lean at the root, the builders' correction from the
// fourth level up), cathedral, a ring of town houses and trees, plus the story props (scaffold, concrete, cables, soil
// mound, the mattress). Built 700 m from the old bridge town, beyond its fog, so nothing of the bridge is ever seen.
import * as THREE from "three";
import { Batch, lam, house, addVeg, V } from "./build";
import { ctex, grassHD, rep, roofHD } from "./paint";
import { KIND, TB, LEVEL_H, CURVE, tiltDeg, levelsAt, sinkAt, concreteAt, soilAt, cablesOn, towerPoint, MATTRESS, clamp01, easeOut } from "./story";

const MARBLE = "#efe9dc", MARBLE_D = "#ddd3bf", HOLE = "#4b4658";

/** arcade band: n arches across the texture width; blind = shallow (base level) */
const arcadeTex = (key: string, n: number, blind: boolean) => ctex("arcade" + key, 1024, 256, (g) => {
  g.fillStyle = MARBLE; g.fillRect(0, 0, 1024, 256);
  for (let y = 18; y < 256; y += 34) { g.fillStyle = "rgba(160,140,110,0.10)"; g.fillRect(0, y, 1024, 3); } // marble courses
  const w = 1024 / n;
  for (let i = 0; i < n; i++) {
    const x0 = i * w + w * 0.16, x1 = (i + 1) * w - w * 0.16, top = 56, bot = 238, r = (x1 - x0) / 2;
    g.beginPath(); g.moveTo(x0, bot); g.lineTo(x0, top + r); g.arc(x0 + r, top + r, r, Math.PI, 0); g.lineTo(x1, bot); g.closePath();
    g.fillStyle = blind ? "#cfc4ae" : HOLE; g.fill();
    g.lineWidth = 5; g.strokeStyle = "#2a2430"; g.stroke();
    if (!blind) { g.fillStyle = "#6b647a"; g.fillRect(x0 + 6, top + r + 6, (x1 - x0) * 0.35, bot - top - r - 6); } // inner wall light
  }
  g.fillStyle = MARBLE_D; g.fillRect(0, 0, 1024, 14); g.fillRect(0, 244, 1024, 12);
});

const facadeTex = () => ctex("duomoFacade", 1024, 1024, (g) => {
  g.fillStyle = MARBLE; g.fillRect(0, 0, 1024, 1024);
  for (let y = 0; y < 1024; y += 40) { g.fillStyle = y % 80 ? "rgba(90,100,120,0.10)" : "rgba(160,140,110,0.08)"; g.fillRect(0, y, 1024, 18); } // stripes
  for (const [row, n, h] of [[120, 9, 140], [330, 11, 120], [520, 13, 110]] as const) {
    const w = 1024 / n;
    for (let i = 0; i < n; i++) {
      const x0 = i * w + w * 0.2, x1 = (i + 1) * w - w * 0.2, r = (x1 - x0) / 2;
      g.beginPath(); g.moveTo(x0, row + h); g.lineTo(x0, row + r); g.arc(x0 + r, row + r, r, Math.PI, 0); g.lineTo(x1, row + h); g.closePath();
      g.fillStyle = HOLE; g.fill(); g.lineWidth = 4; g.strokeStyle = "#2a2430"; g.stroke();
    }
  }
  for (const x of [200, 452, 704]) { g.fillStyle = "#5a3d2e"; g.fillRect(x, 760, 120, 264); g.lineWidth = 6; g.strokeStyle = "#2a2430"; g.strokeRect(x, 760, 120, 264); }
});

const stripes = () => ctex("ticking", 256, 256, (g) => {
  g.fillStyle = "#eef1f6"; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#7d9ccc"; for (let x = 0; x < 256; x += 32) g.fillRect(x, 0, 9, 256);
});

type Lvl = { g: THREE.Group; pop: THREE.Group };

export class PisaSet {
  root = new THREE.Group();
  private levels: Lvl[] = [];
  private tower = new THREE.Group();
  private scaffold = new THREE.Group();
  private concrete: THREE.Mesh;
  private soil: THREE.Mesh;
  private cables: THREE.Mesh[] = [];
  private mat: THREE.Mesh; private matBase: Float32Array;

  constructor() {
    const R = this.root;
    // ---- ground: lawn, marble apron, mud under the tower ----
    const lawn = new THREE.Mesh(new THREE.PlaneGeometry(520, 520), lam("pisaLawn", () => ({ map: rep(grassHD(), 60, 60) })));
    lawn.rotation.x = -Math.PI / 2; lawn.position.set(TB[0], 0, TB[2]); lawn.receiveShadow = true; R.add(lawn);
    const apron = new THREE.Mesh(new THREE.RingGeometry(7.2, 12.5, 64), lam("apron", () => ({ color: "#e4dccb" })));
    apron.rotation.x = -Math.PI / 2; apron.position.set(TB[0], 0.02, TB[2]); apron.receiveShadow = true; R.add(apron);
    const path = new THREE.Mesh(new THREE.PlaneGeometry(5, 120), lam("apron", () => ({ color: "#e4dccb" })));
    path.rotation.x = -Math.PI / 2; path.position.set(TB[0] - 3, 0.015, TB[2] - 70); path.receiveShadow = true; R.add(path);
    const mud = new THREE.Mesh(new THREE.CircleGeometry(7.3, 48), lam("mud", () => ({ color: "#7d5f43" })));
    mud.rotation.x = -Math.PI / 2; mud.position.set(TB[0], 0.025, TB[2]); R.add(mud);

    // ---- the tower: nested levels ----
    this.tower.position.set(TB[0], 0, TB[2]); R.add(this.tower);
    let parent: THREE.Object3D = this.tower;
    const col = new THREE.CylinderGeometry(0.22, 0.22, 1, 10);
    for (let i = 0; i < LEVEL_H.length; i++) {
      const h = LEVEL_H[i], g = new THREE.Group(), pop = new THREE.Group();
      g.position.y = i === 0 ? 0 : LEVEL_H[i - 1];
      parent.add(g); g.add(pop);
      const base = i === 0, bell = i === LEVEL_H.length - 1, rCore = base ? 6.4 : bell ? 4.3 : 5.3, rOut = bell ? 4.7 : 6.1;
      const n = base ? 14 : bell ? 10 : 18;
      const tex = arcadeTex(`${base ? "b" : bell ? "t" : "g"}`, n, base);
      const core = new THREE.Mesh(new THREE.CylinderGeometry(rCore, rCore, h, 56, 1, true), lam("tw" + i, () => ({ map: tex })));
      core.position.y = h / 2 - (base ? 3 : 0); // the base runs 3 m into the ground (sinking shows)
      if (base) core.scale.y = (h + 3) / h;
      pop.add(core);
      if (!base) { // gallery: ring of columns + floor slab
        const cols = new THREE.InstancedMesh(col, lam("twCol", () => ({ color: MARBLE })), n);
        const m = new THREE.Matrix4();
        for (let k = 0; k < n; k++) {
          const a = ((k + 0.5) / n) * Math.PI * 2;
          m.compose(V(Math.cos(a) * rOut, h * 0.46, Math.sin(a) * rOut), new THREE.Quaternion(), V(1, h * 0.84, 1));
          cols.setMatrixAt(k, m);
        }
        cols.castShadow = true; pop.add(cols);
      }
      const slab = new THREE.Mesh(new THREE.CylinderGeometry(rOut + 0.45, rOut + 0.3, 0.55, 56), lam("twSlab", () => ({ color: MARBLE_D })));
      slab.position.y = h - 0.27; slab.castShadow = true; pop.add(slab);
      if (bell) {
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(rOut + 0.2, rOut + 0.6, 0.9, 40), lam("twSlab", () => ({ color: MARBLE_D })));
        cap.position.y = h + 0.2; pop.add(cap);
      }
      core.castShadow = true; core.receiveShadow = true;
      this.levels.push({ g, pop });
      parent = g;
    }
    // scaffold: poles + two rails round the newest level (moved each frame)
    const wood = lam("scafWood", () => ({ color: "#a8784c" }));
    for (let k = 0; k < 12; k++) {
      const a = (k / 12) * Math.PI * 2, p = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 7.5, 6), wood);
      p.position.set(Math.cos(a) * 7.1, 3.4, Math.sin(a) * 7.1); this.scaffold.add(p);
    }
    for (const y of [1.2, 3.6, 6.4]) {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(7.1, 0.08, 4, 48), wood);
      ring.rotation.x = Math.PI / 2; ring.position.y = y; this.scaffold.add(ring);
    }
    // ---- story props ----
    this.concrete = new THREE.Mesh(new THREE.CylinderGeometry(9.5, 10.5, 0.5, 48), lam("concrete", () => ({ color: "#9b9a98" })));
    this.concrete.position.set(TB[0], 0.05, TB[2]); this.concrete.receiveShadow = true; R.add(this.concrete);
    this.soil = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.5, 24), lam("soil", () => ({ color: "#80603f" })));
    this.soil.position.set(TB[0] - 13, 0, TB[2] - 7); this.soil.castShadow = true; R.add(this.soil);
    const steel = lam("steel", () => ({ color: "#3c4048" }));
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 1, 6), steel); this.cables.push(c); R.add(c); }
    for (const dz of [-7, 0, 7]) {
      const anchor = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.8, 1.2), lam("concrete", () => ({ color: "#9b9a98" })));
      anchor.position.set(TB[0] - 27, 0.4, TB[2] + dz); anchor.userData.cable = true; R.add(anchor);
    }

    // ---- cathedral (behind-left from the south cameras) ----
    const b = new Batch();
    const marble = lam("duomoWall", () => ({ map: rep(arcadeTex("d", 6, true), 6, 1) }));
    const nave = new THREE.BoxGeometry(60, 20, 18);
    b.add(nave, marble, new THREE.Matrix4().makeTranslation(TB[0] - 55, 10, TB[2] + 38));
    const tri = new THREE.Shape([new THREE.Vector2(-9.6, 0), new THREE.Vector2(9.6, 0), new THREE.Vector2(0, 6.5)]);
    const roofG = new THREE.ExtrudeGeometry(tri, { depth: 61, bevelEnabled: false }); roofG.translate(0, 0, -30.5); roofG.rotateY(Math.PI / 2);
    b.add(roofG, lam("roofRedD", () => ({ map: roofHD("#b5563a") })), new THREE.Matrix4().makeTranslation(TB[0] - 55, 20, TB[2] + 38));
    const drum = new THREE.CylinderGeometry(6, 6, 7, 32);
    b.add(drum, lam("duomoDrum", () => ({ map: arcadeTex("dr", 10, false) })), new THREE.Matrix4().makeTranslation(TB[0] - 48, 23, TB[2] + 38));
    const dome = new THREE.SphereGeometry(6.2, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2);
    b.add(dome, lam("roofRedD", () => ({ map: roofHD("#b5563a") })), new THREE.Matrix4().makeTranslation(TB[0] - 48, 26.5, TB[2] + 38));
    // baptistery drum, far left
    b.add(new THREE.CylinderGeometry(14, 14, 16, 48), lam("bapt", () => ({ map: rep(arcadeTex("bp", 12, true), 3, 1) })), new THREE.Matrix4().makeTranslation(TB[0] - 120, 8, TB[2] + 30));
    b.add(new THREE.ConeGeometry(15, 12, 48), lam("roofRedD", () => ({ map: roofHD("#b5563a") })), new THREE.Matrix4().makeTranslation(TB[0] - 120, 22, TB[2] + 30));
    // ---- town ring (houses face the piazza) ----
    let seed = 3;
    const R0 = (a: number) => ((Math.sin(a * 91.7) * 43758.5) % 1 + 1) % 1;
    for (let x = -150; x < 150; x += 8.5) house(b, TB[0] + x, TB[2] + 100, Math.PI, 8, 8, [7, 8.4, 9.8][Math.floor(R0(seed++) * 3)], seed % 8, 0);
    for (const sx of [-1, 1]) for (let z = -120; z < 96; z += 8.5) house(b, TB[0] + sx * 130, TB[2] + z, sx > 0 ? -Math.PI / 2 : Math.PI / 2, 8, 8, [7, 8.4, 9.8][Math.floor(R0(seed++) * 3)], seed % 8, 0);
    for (let x = -150; x < 150; x += 8.5) house(b, TB[0] + x, TB[2] - 150, 0, 8, 8, [7, 8.4][Math.floor(R0(seed++) * 2)], seed % 8, 0);
    // trees: cypresses and round trees along the lawn edges
    for (let i = 0; i < 26; i++) {
      const side = i % 2 ? 1 : -1, x = TB[0] + side * (60 + R0(i + 50) * 40), z = TB[2] - 100 + i * 7.5;
      addVeg(b, i % 3 ? "cone" : "round", x, 0, z, i % 3 ? 11 : 8, 1000 + i);
    }
    for (let i = 0; i < 14; i++) addVeg(b, "round", TB[0] - 90 + i * 13, 0, TB[2] + 82, 7 + R0(i) * 2, 2000 + i);
    b.build(R);

    // ---- mattress (the analogy, on the lawn) ----
    const M = MATTRESS;
    const frame = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.32, 1.7), lam("bedFrame", () => ({ color: "#8a5a3c" })));
    frame.position.set(M[0], 0.16, M[2]); frame.castShadow = true; frame.userData.bed = 1; R.add(frame);
    const mg = new THREE.BoxGeometry(2.1, 0.34, 1.55, 28, 2, 14);
    this.mat = new THREE.Mesh(mg, lam("mattress", () => ({ map: rep(stripes(), 3, 2) })));
    this.mat.position.set(M[0], 0.32 + 0.17, M[2]); this.mat.castShadow = true; this.mat.receiveShadow = true; R.add(this.mat);
    this.matBase = Float32Array.from(mg.attributes.position.array as ArrayLike<number>);
    const pillow = new THREE.Mesh(new THREE.SphereGeometry(0.4, 16, 10), lam("pillow", () => ({ color: "#ffffff" })));
    pillow.scale.set(0.6, 0.35, 1.3); pillow.position.set(M[0] - 0.75, 0.72, M[2]); pillow.userData.bed = 1; R.add(pillow);
  }

  /** mattress dip under the sitter (the near-right edge), 0..1 */
  static dip = (t: number) => clamp01((t - 41.4) / 1.4) * 0.55 + clamp01((t - 43.6) / 1.6) * 0.45;

  update(t: number) {
    // tower lean, sink, curve and growth (the tower only exists in the 'tower' set; the piazza stays for the balloon)
    this.tower.visible = KIND === "tower"; this.mat.visible = false; this.mat.parent?.children.forEach((o) => { if (o.userData.bed) o.visible = false; });
    this.tower.rotation.z = -(tiltDeg(t) * Math.PI) / 180;
    this.tower.position.y = -sinkAt(t);
    const n = levelsAt(t);
    this.levels.forEach((L, i) => {
      const k = clamp01(n - i);
      L.g.visible = k > 0;
      L.pop.scale.set(1, Math.max(0.02, easeOut(k)), 1);
      L.g.rotation.z = i >= 3 ? -(CURVE * Math.PI) / 180 * k : 0;
    });
    // scaffold round the top of the newest finished level while building
    const building = KIND === "tower" && (levelsAt(t) % 1 > 0.001 || levelsAt(t + 2) > levelsAt(t) + 0.001);
    this.scaffold.visible = building;
    if (building) {
      const top = Math.min(LEVEL_H.length - 1, Math.max(2, Math.floor(n - 1e-3)));
      const L = this.levels[top];
      if (this.scaffold.parent !== L.g) L.g.add(this.scaffold);
      this.scaffold.position.y = Math.max(0, LEVEL_H[top] - 6.6);
    }
    const c = concreteAt(t);
    this.concrete.visible = c > 0.01; this.concrete.scale.set(Math.max(0.01, c), 1, Math.max(0.01, c));
    const s = soilAt(t);
    this.soil.visible = s > 0.01; this.soil.scale.set(0.4 + 0.6 * s, Math.max(0.01, s), 0.4 + 0.6 * s); this.soil.position.y = 0.75 * s;
    const on = cablesOn(t);
    this.root.children.forEach((o) => { if (o.userData.cable) o.visible = on; });
    [-7, 0, 7].forEach((dz, k) => {
      const m = this.cables[k]; m.visible = on;
      if (!on) return;
      const a = V(...towerPoint(15, t, -5.6, dz * 0.5)), b = V(TB[0] - 27, 0.7, TB[2] + dz), d = b.clone().sub(a);
      m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, d.length(), 1);
      m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
    });
    // mattress dip near the sitter (x = +0.75 of the mattress)
    const pos = this.mat.geometry.attributes.position as THREE.BufferAttribute, B = this.matBase, dp = PisaSet.dip(t) * 0.24;
    for (let i = 0; i < pos.count; i++) {
      const x = B[i * 3], y = B[i * 3 + 1], z = B[i * 3 + 2];
      const w = Math.exp(-((x - 0.75) ** 2) / 0.35 - (z + 0.35) ** 2 / 0.5) * (y > 0 ? 1 : 0.4);
      pos.setY(i, y - dp * w);
    }
    pos.needsUpdate = true; this.mat.geometry.computeVertexNormals();
  }
}
