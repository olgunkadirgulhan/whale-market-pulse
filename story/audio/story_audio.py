# Generic sound for an engine short: synthesized score that changes mood per shot + SFX from the story's events
# + a whoosh on every hard cut, ducked under the voice. Mix rule (user): music +3 dB, SFX -6 dB, voice unchanged.
# usage: python story_audio.py plan.json voice.wav out.wav      (plan.json = make_story.py's resolved plan)
import sys, os, json, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dsp import SR, ns, rng, pan, place, dbg, make_ir, convolve_st, integrated, lp, hp, read_wav, write_wav, colored, norm_to
import instruments as I
import sfx_gen as G

plan = json.load(open(sys.argv[1]))
DUR = plan["duration"]; N = ns(DUR)
R = np.random.default_rng(zlib.crc32(plan["id"].encode()))
def r(): return rng(int(R.integers(1 << 30)))
F = I.m2f
music = np.zeros((2, N)); fx = np.zeros((2, N))
def M(x, t, p=0.0, g=1.0):
    if t < DUR: place(music, pan(x, p) if x.ndim == 1 else x, t, g)
def S(x, t, p=0.0, g=1.0):
    if isinstance(x, tuple): x, pre = x; t -= pre if pre < 5 else pre / SR
    if 0 <= t < DUR: place(fx, pan(x, p) if x.ndim == 1 else x, t, g)

# ---------------- score: one key per video, mood per section ----------------
KEYS = [0, 2, 3, 5, 7, -2, -4]
TR = KEYS[int(R.integers(len(KEYS)))]
CH = {"I": [41, 48, [57, 60, 65]], "V7": [36, 43, [58, 60, 64]], "IV": [34, 41, [58, 62, 65]], "vi": [38, 45, [57, 62, 65]]}
PROG = ["I", "I", "V7", "I", "IV", "I", "V7", "I"]
TUNES = [[(0, 72), (0.5, 74), (1, 76), (1.5, 77), (2, 79), (3, 77), (3.5, 76), (4, 74), (5, 72), (6, 69), (7, 72)],
         [(0, 69), (1, 72), (1.5, 74), (2, 76), (3, 74), (4, 72), (4.5, 74), (5, 72), (6, 67), (7, 69)],
         [(0, 76), (0.5, 77), (1, 79), (2, 81), (3, 79), (4, 77), (5, 76), (5.5, 74), (6, 72)]]
TUNE = TUNES[int(R.integers(len(TUNES)))]

def bars(t0, t1, q, vel=0.55, tune_vel=0.5, fn="pluck", tune=True, tuba=True, minor=False):
    t, k = t0, 0
    while t < t1 - 0.05:
        c = CH["vi" if minor and k % 2 == 0 else PROG[k % 8]]
        for beat in range(4):
            tb = t + beat * q
            if tb >= t1: break
            if tuba: M(I.brass(F(c[beat % 2] + TR), 0.28, vel, r(), "tuba"), tb, -0.15, 0.9)
            if beat % 2 == 1:
                for j, m in enumerate(c[2]): M(I.pluck(F(m + TR), vel * 0.5, r(), 0.35), tb + 0.004 * j, 0.25)
        if tune and k % 2 == 0:
            for b, m in TUNE:
                tb = t + b * q
                if tb < t1: M(I.fife(F(m + TR - 5), 0.28, tune_vel, r()) if fn == "fife" else getattr(I, fn)(F(m + TR), tune_vel, r()), tb, 0.1)
        t += 4 * q; k += 1
def snare_march(t0, t1, q, vel=0.45):
    t = t0
    while t < t1 - 0.05:
        for i, v in enumerate([1, 0, 0.5, 0.5, 0.8, 0, 0.5, 0]):
            if v and t + i * q / 2 < t1: M(I.snare(vel * v, r()), t + i * q / 2, 0.05)
        t += 4 * q
def pad(t0, t1, notes, vel=0.3): M(I.pad([F(m + TR) for m in notes], t1 - t0, vel, r()), t0, 0.0)
def tense(t0, t1):
    pad(t0, t1, [50, 53, 56], 0.28)
    for tt in np.arange(t0, t1 - 0.3, 0.6): M(I.brass(F(36 + TR), 0.25, 0.45, r(), "tuba"), tt, -0.1)
    M(I.timpani(F(38 + TR), 0.6, r()), t0, 0)
def calm(t0, t1):
    pad(t0, t1, [53, 57, 60, 65], 0.28)
    for i, m in enumerate([72, 77, 81, 84, 81, 77]):
        if t0 + 0.2 + i * 0.5 < t1 - 0.3: M(I.musicbox(F(m + TR), 0.42, r()), t0 + 0.2 + i * 0.5, 0.2)

q = 0.6
for s in plan["sections"]:
    t0, t1, mood = s["t0"], s["t1"], s.get("mood", "bright")
    if mood == "tense": tense(t0, t1)
    elif mood == "calm": calm(t0, t1)
    elif mood == "march": bars(t0, t1, q, 0.7, 0.55, "fife"); snare_march(t0, t1, q, 0.5)
    elif mood == "triumph": bars(t0, t1, q * 0.92, 0.65, 0.6, "glock"); M(I.cymbal(0.35, r(), 3.0), t0, 0.2)
    elif mood == "sad": pad(t0, t1, [50, 53, 57], 0.3); bars(t0, t1, q * 1.2, 0.35, 0.35, "vibes", tuba=False, minor=True)
    else: bars(t0, t1, q, 0.5, 0.45)
    if s.get("hit"): M(I.timpani(F(41 + TR), 0.9, r()), t0, 0); M(I.cymbal(0.45, r()), t0, 0.3)
for m in [41, 53, 57, 60, 65]: M(I.brass(F(m + TR), 1.4, 0.7, r(), "tuba" if m < 50 else "horn"), max(0, DUR - 1.6), 0)  # button

# ---------------- SFX ----------------
def rumble(d=1.6, g=0.6): return lp(colored(ns(d), r(), -1.0), 300) * g
SFX = {
    "hammer": lambda t: [S(G.hammer_hit(r(), 0.5), t + k * 0.7, 0.3 - 0.2 * k) for k in range(4)],
    "creak": lambda t: S(G.creak(1.0, r(), 90, 60), t, 0),
    "crack": lambda t: (S(G.wood_crack(r()), t, 0), S(G.oof(r(), "oof"), t + 0.12, 0.2)),
    "whoa": lambda t: S(G.whoa(r()), t, 0.1),
    "rumble": lambda t: S(rumble(), t, 0),
    "crash": lambda t: (S(G.timber_tear(r()), t, 0), S(rumble(2.0, 0.9), t + 0.1, 0)),
    "splash": lambda t: S(G.splash_big(r()), t, 0),
    "march": lambda t: [S(G.column_stomp(r(), 0.7, k % 2, boots=12), t + k * 0.5, 0) for k in range(8)],
    "cheer": lambda t: (S(G.hurrah(r(), 180, 1.0), t, 0), S(G.applause(2.5, r(), 12), t + 0.2, 0)),
    "crowd": lambda t: S(G.babble(3.5, r(), 200, 1.0), t, 0.1),
    "birds": lambda t: (S(G.breeze(2.5, r(), 0.8), t, 0), S(G.bird_chirps(2.4, r(), 0.4), t + 0.1, 0.3)),
    "clink": lambda t: [S(G.clink(r(), 900 + 150 * k, 0.4), t + k * 0.2, -0.3) for k in range(3)],
    "oof": lambda t: S(G.oof(r(), "oof"), t, 0.2),
}
for e in plan.get("sfx", []):
    f = SFX.get(e["kind"])
    if f: f(e["t"])
for t in plan.get("cuts", []): S(G.whoosh(0.5, r()), t - 0.15, 0)

# ---------------- mix ----------------
voice = read_wav(sys.argv[2])
if isinstance(voice, tuple): voice = voice[0] if hasattr(voice[0], "ndim") else voice[1]
if voice.ndim == 1: voice = np.stack([voice, voice])
v = np.zeros((2, N)); v[:, :min(N, voice.shape[1])] = voice[:, :N]
music = music + 0.5 * convolve_st(music.mean(0), make_ir(1.2, 7, pre=0.015, hf=1.4))[:, :N]
music = hp(music, 30, 2)
Lv = integrated(v)
music *= dbg(Lv - 14 - integrated(music)) * dbg(3)
if np.abs(fx).max() > 0: fx *= dbg(Lv - 8 - integrated(fx)) * dbg(-6)
env = np.abs(v.mean(0)); k = ns(0.25)
env = np.convolve(env, np.ones(k) / k, mode="same"); env = env / (env.max() + 1e-9)
out = v + music * (1 - 0.45 * np.clip(env * 3, 0, 1)) + fx
out = norm_to(out, -14.0, "integrated")
pk = np.max(np.abs(out))
if pk > 0.97: out *= 0.97 / pk
write_wav(sys.argv[3], out)
print("mix", round(integrated(out), 1), "LUFS, dur", round(out.shape[1] / SR, 2))
