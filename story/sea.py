"""Open-sea director: turns a sea tale (bank/sea_tales.py) + word timings into the engine's spec.json and the audio plan.
A line = N("text", scene, (word, scene), ..., mood=, emo=, sfx=). A scene = X("name", **options); a (word, scene) pair cuts on that word.
Every scene sets the full state of the props it shows at its own start, so scenes can be mixed in any order."""
import json, re

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def X(name, **o): return (name, o)
def N(text, *scenes, mood="bright", emo=None, sfx=()): return dict(text=text, scenes=scenes, mood=mood, emo=emo, sfx=list(sfx))
BAY = {1: [[3.5, -2.5]], 2: [[2.7, -2.6], [4.3, -2.3]], 3: [[4.65, -2.6], [3.5, -2.8], [2.35, -2.5]], 4: [[4.85, -2.6], [4.0, -1.7], [3.0, -2.7], [2.15, -1.8]]}
BOATP = {1: [[0, 0]], 2: [[-1.2, 0], [1.2, 0]], 3: [[-2.0, -.1], [-.2, .2], [1.9, -.1]], 4: [[-2.3, -.2], [-.8, .25], [.8, -.25], [2.3, .15]]}
OBJ = ("ship", "whale", "boat0", "boat1", "boat2", "raft", "fish0", "fish1", "isl")


class D:
    def __init__(s, set_, end):
        s.TR, s.shots, s.sfx, s.cuts, s.kicks, s.fx, s.debris, s.set, s.END, s.n = {}, [], [], [], [], [], [], set_, end, 0
        for o in OBJ: s.pose(o, 0, on=0, x=0, y=0, z=0, yaw=0, pitch=0, roll=0)
        s.pose("whale", 0, white=0, arch=0, foam=1, wake=0, beat=.6, jaw=4); s.pose("ship", 0, wake=0)
        for i in range(3): s.pose(f"boat{i}", 0, sail=0)
        s.tr("hole", (0, 0)); s.tr("sails", (0, 1)); s.tr("moon.red", (0, 0)); s.tr("ice.on", (0, 1))
    def tr(s, name, *kv):
        k = s.TR.setdefault(name, [])
        while k and k[-1][0] >= kv[0][0]: k.pop()                        # a cut wins over an animation that ran past it
        if k: k.append([round(kv[0][0] - .001, 3), k[-1][1]])
        k += [[round(t, 3), v] for t, v in kv]
    def pose(s, obj, t, **v): [s.tr(f"{obj}.{k}", (t, x)) for k, x in v.items()]
    def reset(s, t, a):
        for o in OBJ: s.pose(o, t, on=0, x=0, y=0, z=0, yaw=0, pitch=0, roll=0)
        s.pose("whale", t, white=int(bool(a.get("white"))), arch=0, foam=1, wake=0, beat=.6, jaw=4); s.pose("ship", t, wake=0); s.tr("sails", (t, a.get("sails", 1)))
        for i in range(3): s.pose(f"boat{i}", t, sail=0)
        s.tr("hole", (t, int(bool(a.get("hole"))))); s.tr("moon.red", (t, a.get("red", 0)))
        s.tr("amp", (t, a.get("amp", 1.7 if a["light"] == "storm" else .12 if s.set.get("ice") else .45 if a["light"] == "golden" else .8)))
    def shot(s, t, end, p, l, f=(42, 42), cast=(), a={}, dof=0, under=False, ease=None):
        m = a.get("m", 1); L = a["light"]; fl = lambda q: [[m * v[0], v[1], v[2]] for v in q]
        s.shots.append(dict(t=t, light=L, dof=dof, under=under, cast=[c for c in cast if c], **({} if L == "golden" else {"sunAz": 148 * m, "sunEl": 40}),
            cams=[dict(t=t, end=end, preset="raw", p=fl(p), l=fl(l), f=list(f), **({"ease": ease} if ease else {}))]))
        if t: s.cuts.append(t)
    def who(s, spec, pos, on, t0=0, rx=(), **k):
        """'sailor:3:nervous mate:1:stern' -> cast groups on hull `on`; `pos` = list of spots"""
        out, i = [], 0
        for g in spec.split():
            w, n, e = g.split(":"); n = int(n); s.n += 1
            out.append(dict(who=w, on=on, pts=pos[i:i + n], expr=e.split("|") if "|" in e else e, pal=1 if spec == g and n == 1 else (s.n * 2) % 6 if w == "sailor" else 0, react=[[round(a, 2), b] for a, b in rx], **k)); i += n
        return [o for o in out if o["pts"]]
    def hit(s, t, x, y, z, size=9, g=5, n=0):
        s.kicks.append([t, g]); s.fx += [["splash", t, 1.3, x, z, size], ["burst", t, .3, x, z - 1, size * .55, y]]; s.sfx += [[t, "crash"], [t + .05, "rumble"], [t + .15, "splash"]]
        if n: s.debris.append([t, x - 1.5, y + .5, z - 1, n])


SC = {}
def scene(f): SC[f.__name__] = f; return f
DECKN = lambda s, e, **k: s.who(f"sailor:4:{e}", [[8.6, -1.5], [6.4, -2.6], [10, 1.2], [3.2, -2.8]], "ship", **k)
C = lambda s, a, d, n, on, t0, **k: s.who(a.get("cast", d), n, on, t0, a.get("rx", ()), **k)

# ---- the ship
@scene
def sail(s, t, e, a):
    s.pose("ship", t, on=1, roll=a.get("roll", 3), wake=a.get("wake", 1)); s.shot(t, e, [[31, 2.6, -31], [25, 3.6, -33]], [[1, 9.5, 0], [0, 9, 0]], (50, 48), DECKN(s, a.get("e", "smile")), a); s.sfx.append([t + .1, "birds" if a["light"] != "storm" else "rumble"])
@scene
def far(s, t, e, a):
    s.pose("ship", t, on=1, wake=a.get("wake", .8), roll=a.get("roll", 0)); s.shot(t, e, [[52, 5, -84], [46, 6, -76]], [[0, 9, 0], [0, 8.5, 0]], (44, 40), (), a)
@scene
def aerial(s, t, e, a):
    s.pose("ship", t, on=1, wake=a.get("wake", 1)); s.shot(t, e, [[24, 26, -36], [40, 62, -74], [62, 120, -118]], [[0, 5, 0], [0, 0, 0]], (44, 44), (), a, ease="out")
@scene
def deck(s, t, e, a):
    s.pose("ship", t, on=1, roll=a.get("roll", 0)); n = sum(int(g.split(":")[1]) for g in a.get("cast", "sailor:3:neutral").split())
    P = BAY.get(n, BAY[4]); P = P[::-1] if a.get("m", 1) < 0 else P
    s.shot(t, e, [[5.0, 6.3, -11.6], [4.4, 6.0, -9.6]], [[3.5, 4.75, -2], [3.5, 4.8, -2]], (42, 40), C(s, a, "sailor:3:neutral", P, "ship", t, **{k: a[k] for k in ("wave", "jump", "fall") if k in a}), dict(a, m=1), dof=a.get("dof", 8))
@scene
def face(s, t, e, a):
    s.pose("ship", t, on=1); s.shot(t, e, [[4.4, 5.6, -7.6], [4.1, 5.4, -6.5]], [[3.6, 4.75, -2.3], [3.6, 4.8, -2.3]], (40, 38), C(s, a, "mate:1:neutral", [[3.6, -2.3]], "ship", t), a, dof=11)
@scene
def bow(s, t, e, a):
    s.pose("ship", t, on=1, wake=.9, pitch=a.get("pitch", 0)); s.shot(t, e, [[47, 2.4, -13], [39, 2.2, -11]], [[8, 8, 0], [7, 8.5, 0]], (46, 46), DECKN(s, a.get("e", "neutral")), a)
@scene
def sink(s, t, e, a):
    s.pose("ship", t, on=1, roll=12); s.tr("ship.pitch", (t, -6), (e, -15)); s.tr("ship.y", (t, -1.6), (e, a.get("y", -7))); s.shot(t, e, [[39, 5, -36], [35, 4.5, -33]], [[2, 6.5, 0], [2, 5.5, 0]], (50, 48), (), a); s.sfx += [[t + .1, "creak"], [t + .8, "splash"]]
@scene
def reef(s, t, e, a):                                                    # she strikes and stops dead
    h = t + .55; s.pose("ship", t, on=1); s.tr("ship.x", (t, -4), (h, 0), (e, .3)); s.tr("ship.roll", (t, 2), (h, 2), (h + .4, 13), (h + 1.2, 9)); s.tr("ship.pitch", (h, 0), (h + .25, 5), (h + 1, 3)); s.hit(h, 13, 1.5, -2, 9, 8, 8)
    s.shot(t, e, [[36, 4, -30], [32, 3.4, -27]], [[11, 6, 0], [10, 6, 0]], (52, 50), DECKN(s, "nervous", rx=[[h, "shock"]], fall=[h]), a)
@scene
def heave(s, t, e, a):                                                   # things go over the side
    s.pose("ship", t, on=1, roll=a.get("roll", 9)); s.shot(t, e, [[13, 5.2, -21], [10, 4.6, -18]], [[3.5, 3.6, -3], [3.5, 3.4, -3]], (44, 42), C(s, a, "sailor:4:stern", BAY[4], "ship", t, jump=[t + .3 + i * .8 for i in range(4)]), a, dof=4)
    k = t + .5
    while k < e - .3: s.fx.append(["splash", k, 1.0, 2 + (k * 7) % 4, -6.5, 5.5]); s.sfx.append([k, "splash"]); s.debris.append([k - .75, 3.5, 4.4, -4, 2]); k += .85
@scene
def hole(s, t, e, a):
    s.pose("ship", t, on=1, pitch=-3); s.tr("hole", (t, 1)); s.shot(t, e, [[18, 4.2, -15], [15, 3.4, -11.5]], [[8, 2.6, -2.4], [8, 2.4, -2.4]], (44, 40), (), a); s.sfx.append([t, "creak"])
# ---- small boats
@scene
def boats(s, t, e, a):
    for i, (x, z, y) in enumerate(((0, 0, 20), (8.5, 8, 5), (-7.5, 9, 35))): s.pose(f"boat{i}", t, on=1, x=x, z=z, yaw=y)
    s.shot(t, e, [[4.5, 3.4, -10.5], [6, 4.4, -12.5]], [[0, 1.3, 1], [.4, 1.2, 3]], (46, 48), [c for i in range(3) for c in s.who(f"{a.get('w', 'sailor')}:4:{a.get('e', 'nervous|pained|neutral|nervous')}", BOATP[4], f"boat{i}", mode="sit", scale=.95)], a)
@scene
def boat(s, t, e, a):                                                    # one boat, close
    if s.set.get("ice"): s.tr("ice.on", (t, 0)); s.tr("amp", (t, 1.7 if a["light"] == "storm" else .8))
    n = sum(int(g.split(":")[1]) for g in a.get("cast", "sailor:3:pained").split()); s.pose("boat0", t, on=1, yaw=24, sail=a.get("sail", 1)); hi = a["light"] == "storm"
    s.shot(t, e, [[2.6, 2.9 + hi * .8, -11.5], [2, 2.7 + hi * .8, -10]], [[-.2, 1.8, 0], [-.2, 1.7, 0]], (46, 44), C(s, a, "sailor:3:pained", BOATP[min(n, 4)], "boat0", t, mode="sit", scale=.95), a)
    if hi: s.fx.append(["splash", t + .5, 1.2, 2.5, -1.8, 5]); s.sfx.append([t + .5, "splash"])
@scene
def boatfar(s, t, e, a):
    if s.set.get("ice"): s.tr("ice.on", (t, 0)); s.tr("amp", (t, 1.7 if a["light"] == "storm" else .8))
    s.pose("boat0", t, on=1, yaw=24, sail=a.get("sail", 1)); s.shot(t, e, [[9, 3.4, -30], [12, 4.2, -38]], [[0, 4.4, 0], [0, 5.4, 0]], (46, 46), C(s, a, "sailor:3:pained", BOATP[3], "boat0", t, mode="sit", scale=.95), a)
@scene
def boatup(s, t, e, a):                                                  # crane out: nothing but water
    if s.set.get("ice"): s.tr("ice.on", (t, 0)); s.tr("amp", (t, 1.7 if a["light"] == "storm" else .8))
    s.pose("boat0", t, on=1, yaw=24, sail=a.get("sail", 1)); s.shot(t, e, [[8, 9, -16], [20, 40, -44], [38, 95, -84]], [[0, 0, 0], [0, 0, 0]], (46, 46), C(s, a, "sailor:3:nervous", BOATP[3], "boat0", t, mode="sit", scale=.95), a, ease="out")
@scene
def adrift(s, t, e, a):                                                  # the boat in front, the ship sails off behind it
    s.pose("ship", t, on=1, yaw=205, z=26, wake=1); s.tr("ship.x", (t, 6), (e, -6)); s.tr("ship.z", (t, 26), (e, 34)); s.pose("boat0", t, on=1, z=-18, yaw=12)
    s.shot(t, e, [[4, 3.6, -31], [3.4, 3.3, -29.5]], [[0, 3.6, -14], [0, 3.8, -14]], (48, 46), C(s, a, "mate:1:shock sailor:3:pained", BOATP[4], "boat0", t, mode="sit", scale=.95), a)
# ---- raft and sharks
def sharks(s, t, e, n, R=0):                                             # fins cut across in front of and behind the raft
    for i in range(n):
        d = -1 if i else 1; v = 1.5; m = (t + e) / 2; s.pose(f"fish{i}", t, on=1, y=-.35, z=3.6 if i else -3.6 - R * .4, yaw=0 if d > 0 else 180); s.tr(f"fish{i}.x", (t, .3 - d * v * (m - t)), (e, .3 + d * v * (e - m)))
@scene
def raft(s, t, e, a):
    s.pose("raft", t, on=1, yaw=14); sharks(s, t, e, a.get("sharks", 0)); s.shot(t, e, [[2.6, 3.0, -9.6], [2.0, 2.7, -8.3]], [[0, 1.5, 0], [0, 1.5, 0]], (44, 42), C(s, a, "sailor:1:pained", [[-.25, -.75]], "raft", t, mode=a.get("mode", "sit"), scale=.95, **({"wave": True} if a.get("wave") else {})), a)
@scene
def raftfar(s, t, e, a):
    s.pose("raft", t, on=1, yaw=14); sharks(s, t, e, a.get("sharks", 0), 6); s.shot(t, e, [[6, 7, -20], [8, 9, -26]], [[0, .8, 0], [0, 1.2, 0]], (44, 44), C(s, a, "sailor:1:pained", [[-.25, -.75]], "raft", t, mode="sit", scale=.95), a)
@scene
def raftup(s, t, e, a):
    s.pose("raft", t, on=1, yaw=14); s.shot(t, e, [[5, 8, -11], [15, 36, -34], [32, 90, -70]], [[0, 0, 0], [0, 0, 0]], (46, 46), C(s, a, "sailor:1:pained", [[-.25, -.75]], "raft", t, mode="sit", scale=.95), a, ease="out")
# ---- whale
@scene
def whale(s, t, e, a):                                                   # resting at the surface, blowing
    s.pose("whale", t, on=1, x=44, y=-.35, yaw=180, beat=.25, jaw=3); s.shot(t, e, [[25, 5.4, -33], [23, 4.2, -26]], [[35.5, 1.6, 0], [35, 1.6, 0]], (48, 46), (), a); k = t + .4
    while k < e - .5: s.fx.append(["spout", k, 1.7, 33.5, 0, 7, 1.7]); k += 2.1
@scene
def whaleface(s, t, e, a):
    s.pose("whale", t, on=1, x=44, y=-.35, yaw=180, beat=.25, jaw=3); s.shot(t, e, [[16.5, 5.2, -2.6], [19.5, 3.6, -2]], [[38, .8, 0], [36, .7, 0]], (34, 26), (), a); s.sfx.append([t, "rumble"])
@scene
def eye(s, t, e, a):
    s.pose("whale", t, on=1, x=60, y=1.35, yaw=180, roll=-6, beat=.3); s.shot(t, e, [[52.6, 2.5, -10.6], [54, 1.7, -7.4]], [[55.8, 1.0, -1.6], [56, .8, -1.8]], (42, 34), (), a); s.sfx.append([t + .1, "creak"])
@scene
def chase(s, t, e, a):                                                   # over the whale's back, closing on the ship
    s.pose("ship", t, on=1); s.pose("whale", t, on=1, y=-.7, yaw=180, wake=1, beat=1.1, jaw=6); s.tr("whale.x", (t, 52), (e, 30)); s.fx.append(["spout", t + .25, 1.3, 47, 0, 6, 1.6]); s.sfx.append([t + .1, "rumble"])
    s.shot(t, e, [[82, 14, -3.5], [61, 11, -2.5]], [[20, 4, -.5], [12, 4, -.3]], (46, 44), DECKN(s, "shock"), a)
@scene
def dive(s, t, e, a):
    s.pose("whale", t, on=1, x=50, yaw=180, beat=.5); s.tr("whale.y", (t, -.8), (e, -4.6)); s.tr("whale.pitch", (t, -8), (e, -30)); s.tr("whale.arch", (t, .5), (e, 2.5))
    s.shot(t, e, [[64, 4.2, -17], [62, 3.8, -16]], [[50, 1.8, 0], [51, 2.6, 0]], (46, 44), (), a); s.sfx.append([t + .4, "splash"]); s.fx.append(["splash", t + .45, 1.2, 54, -1, 7])
@scene
def under(s, t, e, a):
    s.pose("ship", t, on=int(a.get("ship", 1))); s.pose("whale", t, on=1, yaw=180, pitch=9, beat=1.5, jaw=5, foam=0); s.tr("whale.x", (t, 50), (e, 25)); s.tr("whale.y", (t, -13), (e, -6.5))
    s.shot(t, e, [[75, -18, -9], [50, -14, -8]], [[34, -9, 0], [10, -4, 0]], (54, 52), (), a, under=True); s.sfx.append([t, "rumble"])
@scene
def ram(s, t, e, a):                                                     # side blow, no hole
    h = t + .62; s.pose("ship", t, on=1); s.pose("whale", t, on=1, y=-.3, yaw=208, wake=.8, jaw=12, beat=1.2); s.tr("whale.x", (t, 33.5), (h, 23.6), (h + .5, 24.4)); s.tr("whale.z", (t, -13), (h, -7.6), (h + .5, -8))
    s.tr("ship.roll", (h, 0), (h + .35, -13), (h + 1.1, 7), (h + 1.9, -4), (h + 2.8, 0)); s.hit(h, 13, 2.5, -4); s.shot(t, e, [[33, 8.5, -33], [30, 7, -29]], [[13, 5, -3], [11.5, 5, -3]], (50, 46), DECKN(s, "nervous", rx=[[h, "shock"]], fall=[h]), a)
@scene
def charge(s, t, e, a):                                                  # straight at the lens
    s.pose("whale", t, on=1, y=.95, yaw=180, wake=1, beat=1.5, jaw=20, pitch=5); s.tr("whale.x", (t, 86), (e, 38)); s.shot(t, e, [[21, 5.6, -7], [17, 2.4, -5]], [[60, 1.5, 0], [34, 1.6, 0]], (32, 44), (), a); s.sfx += [[t, "rumble"], [t + .4, "splash"]]
    for i in range(int((e - t) / .5)): s.fx.append(["splash", t + .25 + i * .5, .9, 74 - 12 * i, -2.5 if i % 2 else 2.5, 6])
@scene
def smash(s, t, e, a):                                                   # head-on, the bow breaks
    h = t + .45; s.pose("ship", t, on=1); s.pose("whale", t, on=1, y=.1, pitch=3, yaw=180, wake=1, jaw=14, beat=1.2); s.tr("whale.x", (t, 38), (h, 26.4), (h + .8, 23.6)); s.tr("ship.x", (t, 0), (h, 0), (h + .9, -2.6)); s.tr("ship.pitch", (h, 0), (h + .3, 6), (h + 1.2, -3)); s.tr("hole", (h, 1))
    s.hit(h, 14, 3, -1, 13, 9, 26); s.sfx.append([h + .2, "crack"]); s.shot(t, e, [[35, 4, -31], [31, 3.4, -27]], [[14, 5.5, 0], [12.5, 5.2, 0]], (52, 50), DECKN(s, "shock", fall=[h], jump=[h]), a)
@scene
def boatsmash(s, t, e, a):                                               # the whale comes up under a whaleboat
    h = t + .7; s.pose("boat0", t, on=1, x=0, yaw=20); s.tr("boat0.y", (t, 0), (h, 0), (h + .4, 2.6), (h + .95, -1), (h + 1.3, -4)); s.tr("boat0.roll", (h, 0), (h + 1, 95)); s.pose("whale", t, on=1, yaw=180, jaw=26, foam=1); s.tr("whale.x", (t, 13)); s.tr("whale.y", (t, -13), (h, -5.5), (h + .5, .5), (h + 1.4, -2), (e + 1, -7)); s.tr("whale.pitch", (t, 40), (h + .5, 34), (h + 1.6, -4))
    s.hit(h, 0, 1.4, -1.5, 9, 6, 20); s.shot(t, e, [[9, 5, -25], [8, 4.2, -22]], [[1, 2.4, 0], [2, 2.4, 0]], (48, 46), s.who("sailor:4:shock", BOATP[4], "boat0", mode="sit", jump=[h], fall=[h]), a)
@scene
def fluke(s, t, e, a):                                                   # tail up, gone
    s.pose("ship", t, on=int(a.get("ship", 0)), pitch=-7 if a.get("hole") else 0, y=-2 if a.get("hole") else 0); s.pose("whale", t, on=1, z=-9, yaw=150, jaw=3, beat=.4, foam=.8, x=26); s.tr("whale.y", (t, -2.2), (e, -6.6)); s.tr("whale.pitch", (t, -14), (e, -44)); s.tr("whale.arch", (t, .8), (e, 2.2))
    s.shot(t, e, [[55, 5, -40], [53, 4.6, -37]] if a.get("ship") else [[47, 4.6, -31], [45, 4.2, -29]], [[21, 6, -5], [20, 6, -5]] if a.get("ship") else [[30, 3, -5], [30, 3, -5]], (50, 48), (), a); s.sfx.append([t + .5, "splash"])
@scene
def breach(s, t, e, a):
    q = t + .15; s.pose("whale", t, on=1, yaw=165, jaw=20, beat=.5, arch=-.6); s.tr("whale.y", (t, -15), (q, -13), (q + .55, 1.5), (q + 1.0, 6.5), (q + 1.45, 7.6), (q + 1.9, 6), (q + 2.4, 1), (q + 2.8, -3)); s.tr("whale.pitch", (t, 74), (q + .6, 68), (q + 1.4, 48), (q + 2.4, 14), (q + 2.8, 2)); s.tr("whale.roll", (t, 0), (q + 2.4, 34)); s.tr("whale.x", (t, 5), (q + 2.6, -5))
    s.fx += [["splash", q + .2, 1.4, 5, -3, 15], ["splash", q + .35, 1.3, 9, -2, 10], ["splash", q + .3, 1.3, 0, -3, 11], ["splash", q + 2.35, 1.2, -6, -5, 18], ["splash", q + 2.45, 1.2, 1, -5, 14]]; s.sfx += [[q + .15, "splash"], [q + .2, "rumble"]] + ([[q + 2.35, "splash"]] if q + 2.4 < e else [])
    s.shot(t, e, [[11, 2.4, -43], [5, 3.2, -42]], [[1, 6, 0], [-6, 5.5, 0]], (50, 49), (), a)
# ---- island
@scene
def island(s, t, e, a):                                                  # ship at anchor off a palm island
    s.pose("ship", t, on=int(a.get("ship", 1))); s.pose("isl", t, on=1, x=-2, z=46); s.shot(t, e, [[33, 7, -44], [28, 7.6, -40]], [[0, 7, 10], [0, 7, 10]], (48, 46), (), a); s.sfx.append([t + .1, "birds"])
@scene
def beach(s, t, e, a):
    n = sum(int(g.split(":")[1]) for g in a.get("cast", "sailor:3:neutral").split()); s.pose("isl", t, on=1, z=60); P = {1: [[0, -13]], 2: [[.9, -13], [-.9, -12.8]], 3: [[1.6, -13], [0, -12.6], [-1.6, -13.1]], 4: [[2.0, -13], [.8, -12.2], [-.6, -13.2], [-1.9, -12.4]]}[min(n, 4)]
    N_ = a["light"] == "night"; s.shot(t, e, [[1.6, 3.4, 36.8], [1.1, 3.2, 38.2]], [[0, 3.6 if N_ else 2.6, 48], [0, 3.7 if N_ else 2.6, 48]], (46, 44), C(s, a, "sailor:3:neutral", P, "isl", t, **{k: a[k] for k in ("wave", "jump") if k in a}), a, dof=3)
@scene
def moon(s, t, e, a):                                                    # the moon over the water, turning red
    s.tr("moon.red", (t, a.get("r0", 0)), (t + .3, a.get("r0", 0)), (t + (e - t) * .7, a.get("r1", 0))); s.pose("ship", t, on=int(a.get("ship", 1)), z=60, x=-6); s.shot(t, e, [[0, 3, -20], [0, 3.2, -16]], [[0, 9, 20], [0, 9.6, 20]], (46, 40), (), a)
# ---- pack ice (only for tales with set ice=True)
@scene
def ice(s, t, e, a):
    s.pose("ship", t, on=1, roll=a.get("roll", 0), pitch=a.get("pitch", 0), y=a.get("y", 0)); s.shot(t, e, [[36, 6, -46], [31, 6.6, -43]], [[1, 8.5, 0], [1, 8.2, 0]], (50, 48), (), a)
@scene
def iceup(s, t, e, a):
    s.pose("ship", t, on=1, roll=a.get("roll", 0)); s.shot(t, e, [[24, 26, -36], [38, 56, -66], [56, 100, -100]], [[0, 5, 0], [0, 0, 0]], (46, 46), (), a, ease="out")
@scene
def icecrush(s, t, e, a):
    s.pose("ship", t, on=1); s.tr("ship.roll", (t, 2), (t + .6, 4), (t + .8, 15), (e, 19)); s.tr("ship.pitch", (t, 0), (e, -5)); s.kicks += [[t + .7, 6], [t + 1.5, 4]]; s.sfx += [[t + .3, "creak"], [t + .7, "crack"], [t + .8, "rumble"]]; s.debris.append([t + .7, 11, 4, -3, 16])
    s.shot(t, e, [[31, 3.6, -31], [28, 3.4, -28]], [[7, 6, 0], [6, 6, 0]], (50, 48), DECKN(s, "shock", fall=[t + .7]), a)
@scene
def icesink(s, t, e, a):
    s.pose("ship", t, on=1, roll=16); s.tr("ship.pitch", (t, -6), (e, -17)); s.tr("ship.y", (t, -2), (e, -8.5)); s.shot(t, e, [[38, 7, -42], [34, 7, -39]], [[2, 6, 0], [2, 5, 0]], (50, 48), (), a); s.sfx += [[t + .1, "creak"], [t + .8, "rumble"]]
@scene
def floe(s, t, e, a):                                                    # people standing on the ice, the ship behind them
    n = sum(int(g.split(":")[1]) for g in a.get("cast", "fur:4:nervous").split()); s.pose("ship", t, on=int(a.get("ship", 1)), roll=a.get("roll", 8), y=a.get("y", 0)); P = {1: [[4, -17]], 2: [[5, -17], [3, -16.7]], 3: [[5.8, -17], [4.1, -16.4], [2.4, -17.1]], 4: [[6.5, -16.6], [4.9, -17.3], [3.3, -16.3], [1.8, -17.1]]}[min(n, 4)]
    s.shot(t, e, [[5.2, 2.7, -28.6], [4.7, 2.5, -26.6]], [[4, 2.6, -16], [4, 2.6, -16]], (48, 46), C(s, a, "fur:4:nervous", P, "ice", t, **{k: a[k] for k in ("wave", "jump") if k in a}), a, dof=3)


def direct(tale, words, align):
    """tale + word timings -> (spec, plan)"""
    L = tale["lines"]; rng = align([l["text"] for l in L], words); S = [words[a]["s"] for a, _ in rng]; dur = round(words[rng[-1][1]]["e"] + 1.9, 2)
    T0 = [0] + [round(x - .1, 2) for x in S[1:]] + [dur]
    def at(i, w, after=-1):
        a, b = rng[i]; w = norm(w)
        for x in words[a:b + 1]:
            if x["s"] - .1 > after + .6 and norm(x["w"]).startswith(w): return round(x["s"] - .1, 2)
        raise SystemExit(f"{tale['key']}: satır {i + 1} içinde kelime yok: {w}")
    d = D(tale.get("set", {}), dur); d.TR.clear(); D.__init__(d, tale.get("set", {}), dur); cuts = []
    for i, l in enumerate(L):
        for sc in l["scenes"]:
            t = T0[i]
            if isinstance(sc[0], str) and isinstance(sc[1], tuple): t, sc = at(i, sc[0], cuts[-1][0] if cuts else -1), sc[1]
            cuts.append((t, i, sc))
    for k, (t, i, (name, o)) in enumerate(cuts):
        e = cuts[k + 1][0] if k + 1 < len(cuts) else dur
        if e - t < .7: raise SystemExit(f"{tale['key']}: sahne çok kısa ({e - t:.2f} sn) satır {i + 1} {name}")
        a = dict(o); a["light"] = a.get("light", tale.get("light", "day")); a["rx"] = [(at(i, w), x) for w, x in a.get("rx", [])]; d.reset(t, a); nf, nd = len(d.fx), len(d.debris); SC[name](d, t, e, a)
        for x in d.fx[nf:]: x += [None] * (7 - len(x)) + [e]            # effects never run past their own shot
        for x in d.debris[nd:]: x.append(e)
    sfx = d.sfx + [[at(i, w), k] for i, l in enumerate(L) for w, k in l["sfx"]]
    secs = [dict(t0=T0[i], t1=T0[i + 1], mood=l["mood"], hit=i > 0 and l["mood"] == "tense" and L[i - 1]["mood"] != "tense") for i, l in enumerate(L)]
    r = lambda v: round(v, 3) if isinstance(v, float) else v
    spec = dict(id=tale["key"], duration=dur, kicks=[[r(a), b] for a, b in d.kicks], set=dict(kind="sea", ship=tale.get("ship", {}), ice=bool(tale.get("set", {}).get("ice")), tracks=d.TR, fx=[[r(v) for v in e] for e in d.fx], debris=[[r(v) for v in e] for e in d.debris]), shots=d.shots)
    return spec, dict(id=tale["key"], duration=dur, sections=secs, sfx=[dict(t=round(max(0, t), 2), kind=k) for t, k in sorted(sfx)], cuts=d.cuts)
