// Story engine: one JSON spec drives the whole short (shots, cameras, lens, cast, set state).
// The pipeline (LLM writer or a hand-written file) writes src/videos/engine/spec.json before rendering.
// Times in the spec are SECONDS of voice time (from words.json); positions are metres relative to the set origin.
import RAW from "./spec.json";

export type Key = [number, number]; // [time s, value]
export type ExprName = "neutral" | "stern" | "grin" | "laugh" | "whistle" | "nervous" | "shock" | "relief" | "relief_open" | "dazed"
  | "pained" | "smile" | "smile_closed";
/** camera presets (presets in story.ts); anchor = ground point [dx, dz] for ground shots, or a tower height for "top" shots */
export type CamPreset = "wide" | "aerial" | "tele_top" | "top_close" | "top_tight" | "ground_group" | "ground_low" | "low_hero"
  | "crowd_wide" | "base_close" | "finale_crane" | "raw";
export type CamSpec = { t: number; preset: CamPreset; at?: [number, number]; h?: number; push?: number; punch?: number;
  roll?: number; cut?: boolean; dur?: number; side?: number;
  p?: [number, number, number][]; l?: [number, number, number][]; f?: [number, number]; end?: number; ease?: "lin" | "out" | "in" };
export type Who = "builder" | "old" | "official" | "warrior" | "engineer" | "tourist";
export type CastSpec =
  | { who: Who; n?: number; at: [number, number]; spacing?: number; onTower?: number; expr: ExprName; react?: [number, ExprName][];
      look?: number; prop?: "hammer"; wave?: boolean; mode?: "stand" | "sit" }
  | { march: { t0: number; at: [number, number]; dir: 1 | -1; n: number; expr: ExprName; react?: [number, ExprName][] } };
export type ShotSpec = { t: number; light?: "day" | "golden" | "night" | "storm"; xfade?: number; dof?: number; under?: boolean; sunAz?: number; sunEl?: number; cams: CamSpec[]; cast?: CastSpec[] };
export type SetKind = "tower" | "balloon" | "ship" | "bridge" | "sea";
/** one set per video. tower: lean/levels/sink/concrete/soil/cables. balloon: alt (m), drift (m), inflate (0..1), fire [from,to][].
 *  ship: roll (deg), sink (m, 0 = afloat, ~8 = gone), sails (0..1). bridge: bounce (m, wobble amplitude), drop (0..1 collapse). */
export type SetSpec = { kind: SetKind; lean?: Key[]; levels?: Key[]; sink?: Key[]; concrete?: number; soil?: number; cables?: [number, number];
  levelH?: number[]; curve?: number; alt?: Key[]; drift?: Key[]; inflate?: Key[]; fire?: [number, number][]; roll?: Key[]; sails?: Key[];
  bounce?: Key[]; drop?: Key[]; hull?: string; stripes?: string[] };
export type Spec = { id: string; duration: number; flash?: number; kicks?: [number, number][]; set: SetSpec; shots: ShotSpec[] };

export const SPEC = RAW as unknown as Spec;
export const lin = (pts: Key[] | undefined, x: number, def = 0) => {
  if (!pts || !pts.length) return def;
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0 || 1);
  }
  return pts[pts.length - 1][1];
};
