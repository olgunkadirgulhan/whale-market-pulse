// Timeline of the bridge short: shots timed to the the voice words (~/bridge-short/voice/words.json),
// story physics (column position, march phase, deck bounce, collapse) and the camera grammar measured in the
// reference study: continuous slow push-ins; symmetric ease-in-out moves ~23 f (10 in / 10 out), peak ~15 px/f at 720p;
// big reframes are cuts; impacts are 7-frame kicks that flip sign every frame; no hand-held float.
import { SPEC, lin as linK, CamSpec, CamPreset } from "./spec";
export const FPS = 30;
export const TOTAL = Math.round(SPEC.duration * FPS);
export const D0 = 6.0; // bank top + deck height (m)
export const HALF = 27; // towers at z = +-27, span 54 m
export const FILES = [-1.65, -0.55, 0.55, 1.65];
export const ROW_GAP = 1.3;
export const COUNT = 74;
export const PARK: V3 = [70, D0, -75]; // swing pivot base (x, ground y, z)
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
const lin = (pts: [number, number][], x: number) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
  }
  return pts[pts.length - 1][1];
};

// ---------------- story physics (tau = story time in seconds) ----------------
export const front = (tau: number) => 26 - 1.6 * (tau - 4.4); // z of the front row, marching toward -z
export const marchPhase = (tau: number) => ((tau % 1) + 1) % 1; // 1 Hz cycle = 2 steps/s, footfalls at 0 and 0.5
export const SNAP = 34.62, DROP0 = 36.35, DROP1 = 36.95;
export const amp = (tau: number) =>
  lin([[14.85, 0], [17.8, 0.07], [21.4, 0.13], [27.4, 0.26], [33.0, 0.46], [SNAP, 0.55], [SNAP + 0.35, 0.0]], tau);
export const stomp = (tau: number) => lin([[21.4, 1.0], [27.4, 1.35], [33, 1.5]], tau); // "a little harder every step"
export const shapeZ = (z: number) => (Math.abs(z) < HALF ? Math.cos((Math.PI * z) / (2 * HALF)) : 0);
export const dropW = (z: number) => smooth((20 - z) / 26); // 1 on the near half, 0 at the far tower
export const dropU = (tau: number) => (tau < DROP0 ? 0 : Math.min(1, ((tau - DROP0) / (DROP1 - DROP0)) ** 2));
export const DROP_H = 6.6;

export type BridgeState = { bounce: number; drop: number; snap: number; collapsed: boolean };
export const deckY = (z: number, b: BridgeState) => D0 + b.bounce * shapeZ(z) - b.drop * DROP_H * dropW(z);

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night" | "storm";
export type Crowd = "march" | "fall" | "water" | "bank" | "tourists" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean };
// shots come from the spec (spec.json): shot i runs from its start time to the next one's
const FR = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = SPEC.shots.map((s, i) => ({ id: i + 1, a: FR(s.t), b: i + 1 < SPEC.shots.length ? FR(SPEC.shots[i + 1].t) : TOTAL,
  light: s.light ?? "day", crowd: "none", ...(s.sunAz != null ? { sunAz: s.sunAz, sunEl: s.sunEl } : {}), tau: (t: number) => t }));
export const XFADE: Record<number, number> = Object.fromEntries(SPEC.shots.map((s, i) => [i + 1, s.xfade ?? 0]).filter(([, x]) => x));
export const FLASH_AT = SPEC.flash != null ? FR(SPEC.flash) : -99;

// ---------------- the tower (Pisa) ----------------
export const TB: V3 = [0, 0, 700];               // set origin (tower base centre); the lean tips toward +x
export const LEVEL_H = SPEC.set.levelH ?? [9, 6, 6, 6, 6, 6, 6, 5.5]; // base, galleries, belfry
export const levelBase = (i: number) => LEVEL_H.slice(0, i).reduce((a, b) => a + b, 0);
/** lean in degrees */
export const tiltDeg = (t: number) => linK(SPEC.set.lean, t);
/** extra lean per level above the third: grows in with each new floor */
export const CURVE = SPEC.set.curve ?? 0;
/** levels standing (fractional = the newest one still popping up) */
export const levelsAt = (t: number) => Math.min(LEVEL_H.length, linK(SPEC.set.levels, t, LEVEL_H.length));
export const sinkAt = (t: number) => linK(SPEC.set.sink, t);
export const concreteAt = (t: number) => (SPEC.set.concrete == null ? 0 : smooth((t - SPEC.set.concrete) / 2.2));
export const soilAt = (t: number) => (SPEC.set.soil == null ? 0 : smooth((t - SPEC.set.soil) / 2.8));
export const cablesOn = (t: number) => !!SPEC.set.cables && t > SPEC.set.cables[0] && t < SPEC.set.cables[1];
/** world point on the tower axis at height h (lean only; the curve starts above the third level) */
export const towerPoint = (h: number, t: number, dx = 0, dz = 0): V3 => {
  let x = 0, y = -sinkAt(t), a = tiltDeg(t);
  for (let i = 0; i < LEVEL_H.length; i++) {
    if (i >= 3) a += CURVE * clamp01(levelsAt(t) - i);
    const r = (a * Math.PI) / 180, hi = LEVEL_H[i];
    if (h <= hi || i === LEVEL_H.length - 1) return [TB[0] + x + h * Math.sin(r) + dx * Math.cos(r), y + h * Math.cos(r) - dx * Math.sin(r), TB[2] + dz];
    x += hi * Math.sin(r); y += hi * Math.cos(r); h -= hi;
  }
  return [TB[0] + x, y, TB[2] + dz];
};
export const MATTRESS: V3 = [70, 0, 640];
// ---------------- other sets: state from the spec ----------------
export const KIND = SPEC.set.kind ?? "tower";
const ST = SPEC.set;
export const balloonAlt = (t: number) => linK(ST.alt, t);
export const balloonDrift = (t: number) => linK(ST.drift, t);
export const balloonInflate = (t: number) => linK(ST.inflate, t, 1);
export const fireOn = (t: number) => (ST.fire ?? []).some(([a, b]) => t >= a && t < b);
export const SHIP_O: V3 = [-260, 0, -12];             // ship on the river (water at y = 0, banks at y = D0)
export const shipRoll = (t: number) => linK(ST.roll, t);
export const shipSink = (t: number) => linK(ST.sink, t);
export const shipSails = (t: number) => linK(ST.sails, t, 1);
export const SHIP_DECK = 5.6;                        // deck height above the water when afloat
/** a point on the ship deck: dx along the hull, dz across (local), rolled + sunk */
export const shipPoint = (t: number, dx: number, dz: number, up = 0): V3 => {
  const r = (shipRoll(t) * Math.PI) / 180, y = SHIP_DECK + up;
  return [SHIP_O[0] + dx, y * Math.cos(r) - dz * Math.sin(r) - shipSink(t), SHIP_O[2] + y * Math.sin(r) + dz * Math.cos(r)];
};
export const bridgeBounce = (t: number) => linK(ST.bounce, t) * Math.sin(2 * Math.PI * 1.0 * t);
export const bridgeDrop = (t: number) => linK(ST.drop, t);

/** per-set frame: origin, yaw (local -z = camera side), scale of subject-framing presets, ground height,
 *  and the 'top' point where the hero group stands (tower gallery / balloon basket / ship deck / bridge deck) */
export type Frame = { O: V3; yaw: number; k: number; gy: number; top: (h: number, t: number, dx: number, dz: number) => V3 };
export const FRAME: Frame = KIND === "balloon"
  ? { O: TB, yaw: 0, k: 0.75, gy: 0, top: (_h, t, dx, dz) => [TB[0] + balloonDrift(t) + dx * 0.32, balloonAlt(t) + 0.55, TB[2] + Math.max(-0.75, dz * 0.14)] }
  : KIND === "ship"
  ? { O: [SHIP_O[0], 0, SHIP_O[2]], yaw: 0, k: 0.75, gy: D0, top: (_h, t, dx, dz) => shipPoint(t, dx * 1.4, Math.max(-3.4, dz * 0.55)) }
  : KIND === "bridge"
  ? { O: [0, 0, 0], yaw: Math.PI / 2, k: 0.6, gy: D0, top: (_h, t, dx, dz) => [Math.max(-1.6, dz * 0.25), D0 + bridgeBounce(t) * 0.4 - bridgeDrop(t) * 6.6 * 0.5, dx * 1.6] }
  : KIND === "sea" ? { O: [0, 0, 0], yaw: 0, k: 1, gy: 0, top: (_h, _t, dx, dz) => [dx, 4, dz] }
  : { O: TB, yaw: 0, k: 1, gy: 0, top: (h, t, dx, dz) => towerPoint(h, t, dx, dz) };
/** local (x, y, z) around the frame origin -> world; s = scale (1 for human-scale offsets) */
export const W = (x: number, y: number, z: number, s = FRAME.k): V3 => {
  const c = Math.cos(FRAME.yaw), n = Math.sin(FRAME.yaw);
  return [FRAME.O[0] + s * (x * c + z * n), FRAME.O[1] + s * y, FRAME.O[2] + s * (-x * n + z * c)];
};
/** ground point at local (dx, dz) metres (not scaled) */
export const ground = (dx: number, dz: number): V3 => { const p = W(dx, 0, dz, 1); return [p[0], FRAME.gy, p[2]]; };


export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
/** layers to draw at frame f: base shot, plus the next shot fading in during a crossfade */
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

export const bridgeState = (_id: number, t: number): BridgeState => KIND !== "bridge" ? { bounce: 0, drop: 0, snap: 0, collapsed: false }
  : { bounce: bridgeBounce(t), drop: Math.min(1, bridgeDrop(t)), snap: 0, collapsed: bridgeDrop(t) >= 1 };

// ---------------- camera ----------------
// Grammar (motion.md): every move is a symmetric smootherstep glide of 18-40 f (peak speed = 1.875 x distance / dur,
// so dur >= 0.075 x the move in 720p px keeps the peak near the reference 14-25 px/f); a reframe bigger than about
// half a frame width or 40 % zoom is a hard cut on its key frame. Glides are centred on the old key frame (the
// whoosh in the sound mix peaks there), so a glide key starts dur/2 earlier. Holds push in (dolly toward the look
// point or a fov zoom near walls/towers): 0.15-0.35 %/f, ~0.6 %/f for ~35 f on the punch words. Rolls of 4-8 deg
// over >= 18 f on emphasis beats, held tilt <= 0.07 rad.
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
/** reference camera ease: symmetric smootherstep (attack = release, ~10 f each on a 23 f move) */
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mix(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
const T = (f: number) => f / FPS;
const Fz = (id: number, f: number) => front(SHOTS[id - 1].tau(T(f)));
/** push-in factor since f0: the subject grows ~rate per frame; `punch` raises it (with 8 f soft edges) for the first n frames */
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
/** dolly push: camera slides toward the look point by factor k */
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
/** zoom push (camera stays put, for lenses next to towers / houses): tan(fov/2) shrinks by k */
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });
/** a roll-only move on top of an existing framing */
const rolled = (s: (f: number) => Shot, roll: number) => (f: number): Shot => ({ ...s(f), roll });

// near-left anchorage where the bolt lives, and the free end of the snapped backstay
export const ANCHOR: V3 = [-2.7, D0 + 0.62, -37];
export const snapEnd = (snap: number): V3 => {
  const u = easeOut(snap);
  return [ANCHOR[0] - 0.6 * u, ANCHOR[1] + 5.5 * u - 2.0 * u * u, ANCHOR[2] + 4.5 * u];
};

// ---- Pisa framings (f -> camera); every hold creeps in ----
// ---- camera presets (f -> camera); every hold creeps in. s = side (+1 / -1 mirrors the move) ----
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const tp = (h: number, f: number, dz = 0): V3 => FRAME.top(h, T(f), 0, dz);
/** human-scale offset rotated into the set frame */
const R = (x: number, y: number, z: number): V3 => { const p = W(x, y, z, 1); return [p[0] - FRAME.O[0], p[1] - FRAME.O[1], p[2] - FRAME.O[2]]; };
type Pre = (c: CamSpec, f: number, k: number) => Shot;
const G = (c: CamSpec, d: [number, number]): V3 => ground(...(c.at ?? d));
/** camera position: local x/z scaled with the set, height in metres above the set's ground */
const Wg = (x: number, y: number, z: number): V3 => { const p = W(x, 0, z); return [p[0], FRAME.gy + y, p[2]]; };
/** what the subject-framing presets look at (tower: its middle; balloon: the envelope; ship: amidships; bridge: the deck) */
const SUBJ = (f: number, tower: V3): V3 => {
  const t = T(f);
  if (KIND === "balloon") { const b = FRAME.top(0, t, 0, 0); return [b[0], b[1] + 5, b[2]]; }
  if (KIND === "ship") return shipPoint(t, 0, 0, 3);
  if (KIND === "bridge") return [0, D0 + 1.5, 0];
  return tower;
};
const PRESETS: Record<CamPreset, Pre> = {
  raw: (c, f) => { // free camera: quadratic path p[0..2], look l[0..1], fov f[0..1] from c.t to c.end
    const x = clamp01((f / FPS - c.t) / ((c.end ?? c.t + 3) - c.t)), u = c.ease === "lin" ? x : c.ease === "out" ? 1 - (1 - x) ** 3 : c.ease === "in" ? x * x : 0.35 * x + 0.65 * smooth(x);
    const p = c.p!, l = c.l!, q = (a: V3[], i: number) => a.length > 2 ? (1 - u) ** 2 * a[0][i] + 2 * u * (1 - u) * a[1][i] + u * u * a[2][i] : a[0][i] + ((a[1] ?? a[0])[i] - a[0][i]) * u;
    return { pos: [0, 1, 2].map((i) => q(p, i)) as V3, look: [0, 1, 2].map((i) => q(l, i)) as V3, fov: (c.f?.[0] ?? 42) + ((c.f?.[1] ?? c.f?.[0] ?? 42) - (c.f?.[0] ?? 42)) * u };
  },
  wide: (c, f, k) => { const s = c.side ?? 1; return dolly(Wg(16 * s, KIND === "ship" ? 9 : 2.6, KIND === "ship" ? -58 : -46), SUBJ(f, W(0, 13, 0)), k, { fov: 44 }); },
  aerial: (c, f, k) => { const s = c.side ?? 1; return zoom(Wg(44 * s, 16, -92), SUBJ(f, W(-6 * s, 14, 18)), 46, k); },
  tele_top: (c, f, k) => { const s = c.side ?? 1, L = tp(c.h ?? 25, f), p = W(8 * s, 0, -96); return zoom([p[0], Math.max(L[1], FRAME.gy + 1.6), p[2]], L, 46, k); },
  top_close: (c, f, k) => { const s = c.side ?? 1, L = tp(c.h ?? 22.4, f, -5.4); return dolly(add(L, R(4.7 * s, 2.8, -13.6)), L, k, { fov: 40 }); },
  top_tight: (c, f, k) => { const s = c.side ?? 1, L = tp(c.h ?? 22.4, f, -5.6); return dolly(add(L, R(1.8 * s, 1.6, -7.6)), L, k, { fov: 38 }); },
  ground_group: (c, f, k) => { const s = c.side ?? 1, g = G(c, [0, -10]); return dolly(add(g, R(0.6 * s, 1.75, -7.4)), add(g, [0, 1.45, 0]), k, { fov: 38 }); },
  ground_low: (c, f, k) => { const s = c.side ?? 1, g = G(c, [0, -3]); return dolly(add(g, R(10 * s, 1.3, -12)), add(g, [0, 0.6, 0]), k, { fov: 40 }); },
  low_hero: (c, f, k) => { const s = c.side ?? 1; return dolly(Wg(-1.5 * s, KIND === "ship" ? 4 : 1.6, -46), SUBJ(f, W(0.5 * s, 9, 0)), k, { fov: 42 }); },
  crowd_wide: (c, f, k) => { const s = c.side ?? 1, g = G(c, [-9, 0]); return dolly(add(g, R(-21 * s, 4.5, -26)), add(g, [0, 5, 0]), k, { fov: 44 }); },
  base_close: (c, f, k) => { const s = c.side ?? 1, g = G(c, [-1.5, 0]); return zoom(add(g, R(-3.5 * s, 1.6, -27)), add(g, [0, 4.2, 0]), 44, k); },
  finale_crane: (c, f) => {
    const f0 = FR(c.t), a = PRESETS.low_hero(c, f0, 1), u = glide((f - f0) / 90), r = 1 - u, s = c.side ?? 1;
    const C = Wg(-30 * s, 18, -70), B = Wg(30 * s, 32, -95), top = KIND === "tower" ? tp(24, f) : SUBJ(f, [0, 0, 0]);
    return { pos: [0, 1, 2].map((i) => r * r * a.pos[i] + 2 * u * r * C[i] + u * u * B[i]) as V3,
      look: [0, 1, 2].map((i) => a.look[i] + (top[i] - a.look[i]) * u) as V3, fov: 42 + 4 * u, roll: 0 };
  },
};
const camKey = (c: CamSpec, first: boolean, a: number): Key => {
  const dur = c.dur ?? 24, f0 = first ? a - 8 : FR(c.t) - (c.cut ? 0 : Math.round(dur / 2));
  const start = first ? a : FR(c.t);
  const s = (f: number): Shot => ({ ...PRESETS[c.preset](c, f, pushK(f, start, c.push ?? 0.002, c.punch ?? 0, 30)), ...(c.roll ? { roll: c.roll } : {}) });
  return { f: f0, dur, cut: !first && !!c.cut, s };
};
const CAMS: Record<number, Key[]> = Object.fromEntries(SPEC.shots.map((s, i) => [i + 1, s.cams.map((c, j) => camKey(c, j === 0, SHOTS[i].a))]));

const KICKS: [number, number][] = SPEC.kicks ?? [];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 14) a += g * (n % 2 ? -1 : 1) * (1 - n / 14) ** 1.5;
  }
  return a;
};
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f), a = kickAt(T(f));
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a; // metres at the look distance for 3 px x a
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};
/** frame at which the current key's move has finished (for picking billboard views per key, not per frame) */
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

// ---------------- lens: depth of field + foreground framing ----------------
/** Lens blur per shot (thin lens). cInf = blur-disc radius in px at 1080x1920 for things at infinity; 0 = all sharp.
 *  Reference: DOF on in ~1/3 of shots; when on, background sigma720 CU 4.2, MS 4.0, FS 2.7, WS 1.9,
 *  foreground objects 4-8 (disc radius at 1080p = 3 x sigma720). Establishing/wide/most full shots stay sharp.
 *  Entries switch on cuts (no dur) or ramp with the camera glide they share f/dur with. focus = world point (else the
 *  camera look point). */
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = SPEC.shots.map((s, i) => ({ f: SHOTS[i].a, cInf: s.dof ?? 0 }));
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
/** what the lens focuses on (DOF): the DOF table's focus point, else the camera look point */
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};

/** near framing objects: visible while a <= f < b; kit = a GLB name accepted by build.ts prop() */
// pos = base point (prop()'s x, y, z: the model's base sits on y), s = height in metres (prop()'s h), yaw in radians.
// They sit at 0.3-0.5 x the focus distance and cover 10-25 % of one frame edge, never a face; they are meant to be
// in front of the lens, so build them outside prop()'s sight-line test.
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [
];
