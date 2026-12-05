// Extra sets for the story engine (spec.set.kind): a hot-air balloon over the piazza and a sailing ship on the river.
// Both are pure functions of story time t (state curves in story.ts), drawn with the same two-tone lam() materials,
// so the ink pass, grade and lighting treat them like the rest of the world.
import * as THREE from "three";
import { lam } from "./build";
import { ctex, rep } from "./paint";
import { SPEC } from "./spec";
import { TB, SHIP_O, SHIP_DECK, balloonAlt, balloonDrift, balloonInflate, fireOn, shipRoll, shipSink, shipSails } from "./story";

const STRIPES = SPEC.set.stripes ?? ["#e2453c", "#f4c21c", "#3f7fd8", "#f4efe2"];
const envTex = () => ctex("balloonEnv" + STRIPES.join(""), 512, 512, (g) => {
  const n = 12, w = 512 / n;
  for (let i = 0; i < n; i++) { g.fillStyle = STRIPES[i % STRIPES.length]; g.fillRect(i * w, 0, w + 1, 512); }
  g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, 420, 512, 92);        // darker skirt
  g.fillStyle = "#f4efe2"; g.fillRect(0, 150, 512, 22);                   // band
  g.strokeStyle = "#2a2430"; g.lineWidth = 4; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * w, 0); g.lineTo(i * w, 512); g.stroke(); }
});
const wickerTex = () => ctex("wicker", 256, 128, (g) => {
  g.fillStyle = "#b07a42"; g.fillRect(0, 0, 256, 128);
  g.strokeStyle = "#7a5030"; g.lineWidth = 3;
  for (let y = 8; y < 128; y += 12) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  for (let x = 0; x < 256; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 128); g.stroke(); }
  g.fillStyle = "#5a3b22"; g.fillRect(0, 0, 256, 10);
});

export class BalloonSet {
  root = new THREE.Group();
  private env: THREE.Mesh; private flame: THREE.Mesh; private rig = new THREE.Group();
  constructor() {
    // envelope: teardrop lathe, 16 m tall, 7.5 m radius, mouth 2.2 m above the basket
    const pts: THREE.Vector2[] = [];
    for (let i = 0; i <= 24; i++) {
      const u = i / 24, a = u * Math.PI;
      const r = u < 0.62 ? 1.1 + 6.4 * Math.sin((u / 0.62) * Math.PI / 2) ** 0.8 : 7.5 * Math.sin(a * 0.5 + Math.PI * 0.19) ** 0.5 * (1 - (u - 0.62) / 0.38) ** 0.6;
      pts.push(new THREE.Vector2(Math.max(0.02, r), u * 16));
    }
    this.env = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), lam("balloonEnv", () => ({ map: envTex(), side: THREE.DoubleSide })));
    this.env.position.y = 3.4; this.env.castShadow = true;
    const basket = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.15, 1.8), lam("wicker", () => ({ map: rep(wickerTex(), 1, 1) })));
    basket.position.y = 0.575; basket.castShadow = true; basket.receiveShadow = true;
    const ropeM = lam("rope", () => ({ color: "#5a4632" }));
    for (const [x, z] of [[-1.1, -0.8], [1.1, -0.8], [-1.1, 0.8], [1.1, 0.8]]) {
      const a = new THREE.Vector3(x, 1.15, z), b = new THREE.Vector3(x * 0.9, 4.6, z * 1.2), d = b.clone().sub(a);
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, d.length(), 5), ropeM);
      m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
      this.rig.add(m);
    }
    const burner = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.3, 0.4, 12), lam("burner", () => ({ color: "#4b4f5a" })));
    burner.position.y = 3.2;
    this.flame = new THREE.Mesh(new THREE.ConeGeometry(0.4, 1.6, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 2.2, 0.6), toneMapped: false }));
    this.flame.position.y = 4.2;
    this.rig.add(this.env, basket, burner, this.flame);
    this.root.add(this.rig);
  }
  update(t: number) {
    this.rig.position.set(TB[0] + balloonDrift(t), balloonAlt(t), TB[2]);
    const k = Math.max(0.05, balloonInflate(t));
    this.env.scale.set(0.35 + 0.65 * k, k, 0.35 + 0.65 * k);
    this.env.rotation.z = (1 - k) * 1.1;                               // a flat envelope lies on its side
    this.env.position.set((1 - k) * 4, 3.4 * k + 0.6 * (1 - k), 0);
    const on = fireOn(t);
    this.flame.visible = on; if (on) this.flame.scale.setScalar(0.85 + 0.3 * Math.abs(Math.sin(t * 23)));
    this.rig.rotation.z = Math.sin(t * 0.9) * 0.02;
  }
}

const HULL = SPEC.set.hull ?? "#6b4a32";
const hullTex = () => ctex("hull" + HULL, 1024, 256, (g) => {
  g.fillStyle = HULL; g.fillRect(0, 0, 1024, 256);
  g.strokeStyle = "rgba(0,0,0,0.25)"; g.lineWidth = 3; for (let y = 16; y < 256; y += 22) { g.beginPath(); g.moveTo(0, y); g.lineTo(1024, y); g.stroke(); }
  g.fillStyle = "#c9a227"; g.fillRect(0, 36, 1024, 12);               // gilt band
  for (let x = 60; x < 980; x += 70) { g.fillStyle = "#c8323c"; g.fillRect(x, 70, 34, 30); g.strokeStyle = "#2a2430"; g.lineWidth = 4; g.strokeRect(x, 70, 34, 30); } // gun ports
  g.fillStyle = "#3a2a20"; g.fillRect(0, 200, 1024, 56);               // waterline dark
});

export class ShipSet {
  root = new THREE.Group();
  private ship = new THREE.Group(); private sails: THREE.Mesh[] = [];
  constructor() {
    // hull plan: pointed bow at +x, square stern at -x; extruded 6 m deep (keel 2.6 m below water when afloat)
    const L = 34, B = 9.5, sh = new THREE.Shape();
    sh.moveTo(-L / 2, -B / 2 + 0.6); sh.lineTo(L / 4, -B / 2); sh.quadraticCurveTo(L / 2 - 2, -B / 3, L / 2 + 2, 0);
    sh.quadraticCurveTo(L / 2 - 2, B / 3, L / 4, B / 2); sh.lineTo(-L / 2, B / 2 - 0.6); sh.closePath();
    const hg = new THREE.ExtrudeGeometry(sh, { depth: 8.5, bevelEnabled: true, bevelThickness: 0.6, bevelSize: 0.5, bevelSegments: 2, steps: 1 });
    hg.rotateX(Math.PI / 2); hg.translate(0, SHIP_DECK, 0);           // top face = deck
    const pos = hg.attributes.position as THREE.BufferAttribute, uv = hg.attributes.uv as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {                               // hull narrows toward the keel; side uv = (x, y)
      const y = pos.getY(i), d = (SHIP_DECK - y) / 8.5;
      pos.setZ(i, pos.getZ(i) * (1 - 0.45 * d * d)); uv.setXY(i, (pos.getX(i) + L / 2) / L, 1 - Math.min(1, Math.max(0, d)));
    }
    hg.computeVertexNormals();
    const hull = new THREE.Mesh(hg, lam("hull" + HULL, () => ({ map: hullTex() })));
    hull.castShadow = true; hull.receiveShadow = true;
    const deck = new THREE.Mesh(new THREE.PlaneGeometry(L - 2, B - 1.4).rotateX(-Math.PI / 2), lam("deckWood", () => ({ color: "#c9a271" })));
    deck.position.set(0, SHIP_DECK + 0.62, 0); deck.receiveShadow = true;
    const castle = new THREE.Mesh(new THREE.BoxGeometry(7, 3.2, B - 1.2), lam("hull" + HULL, () => ({ map: hullTex() })));
    castle.position.set(-L / 2 + 3.8, SHIP_DECK + 2.2, 0); castle.castShadow = true;
    this.ship.add(hull, deck, castle);
    const wood = lam("mast", () => ({ color: "#7a5636" })), cloth = lam("sail", () => ({ color: "#f1e8d2", side: THREE.DoubleSide }));
    [[-6, 18], [2, 23], [10, 16]].forEach(([x, h]) => {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.32, h, 8), wood); m.position.set(x, SHIP_DECK + h / 2, 0); m.castShadow = true;
      this.ship.add(m);
      for (const [y, w, hh] of [[h * 0.45, 8, 5.5], [h * 0.78, 6, 4]]) {
        const yard = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, w + 1, 6).rotateX(Math.PI / 2), wood);
        yard.position.set(x, SHIP_DECK + y + hh / 2, 0); yard.rotation.y = -0.75; this.ship.add(yard);
        const sg = new THREE.PlaneGeometry(w, hh, 6, 4).rotateY(Math.PI / 2);
        const p = sg.attributes.position as THREE.BufferAttribute;
        for (let i = 0; i < p.count; i++) p.setX(i, 0.6 * Math.cos((p.getZ(i) / w) * Math.PI)); // belly
        sg.computeVertexNormals();
        const s = new THREE.Mesh(sg, cloth); s.position.set(x + 0.3, SHIP_DECK + y, 0); s.rotation.y = -0.75; s.castShadow = true;
        s.userData.base = SHIP_DECK + y; s.userData.h = hh; this.sails.push(s); this.ship.add(s);
      }
    });
    const flag = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.4).rotateY(Math.PI / 2), lam("shipFlag", () => ({ color: "#3f7fd8", side: THREE.DoubleSide })));
    flag.position.set(2, SHIP_DECK + 23.8, 1.2); this.ship.add(flag);
    this.root.add(this.ship);
  }
  update(t: number) {
    const sink = shipSink(t);
    this.ship.position.set(SHIP_O[0], -sink + Math.sin(t * 1.3) * 0.08, SHIP_O[2]);
    this.ship.rotation.x = (shipRoll(t) * Math.PI) / 180 + Math.sin(t * 0.8) * 0.01;   // roll toward -z (camera side) for +deg
    this.ship.rotation.z = Math.sin(t * 0.6) * 0.008 - Math.min(0.12, sink * 0.012);   // bow dips as she sinks
    const k = Math.max(0.05, shipSails(t));
    for (const s of this.sails) { s.scale.set(1, k, 1); s.position.y = s.userData.base + (1 - k) * s.userData.h * 0.5; s.visible = k > 0.06; }
  }
}
