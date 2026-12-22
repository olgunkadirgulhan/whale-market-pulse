"""Story engine: true event → 3 Short parts (work/p0..p2) + long (all 3). 12-13.

  python story/make_story.py write   [--story file.json]   # Gemini picks + writes a NEW story (bank = no repeats) → work/story.json
  python story/make_story.py voice                         # edge-tts + word timings → work/voice.mp3, voice.wav, words.json
  python story/make_story.py spec                          # story + words → src/videos/engine/spec.json + work/plan.json + work/captions.srt
  python story/make_story.py all     [--story file.json]   # the three above
  python story/make_story.py tale    [--key k]             # 2026-12-17 DAILY FORMAT: next hand-written story (bank/tales.py), ONE Short → work/p0

The LLM never writes coordinates: it picks camera PRESETS, cast groups and set keys tied to line numbers / words;
this script turns them into seconds from the real voice timings and validates every enum.
"""
import json, os, re, sys, subprocess, asyncio, argparse, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent
WORK0 = ROOT / "work"
WORK = WORK0 / f"p{os.environ['STORY_PART']}" if os.environ.get("STORY_PART") else WORK0
TRUE_BANK = ROOT / "bank" / "true_stories.txt"
BANK = REPO / "state" / "story_bank.json"
SPEC = ROOT / "src" / "videos" / "engine" / "spec.json"
VOICE = os.environ.get("STORY_VOICE", "en-US-AndrewNeural")

PRESETS = ["wide", "aerial", "tele_top", "top_close", "top_tight", "ground_group", "ground_low", "low_hero", "crowd_wide", "base_close"]
WHO = ["builder", "old", "official", "warrior", "engineer", "tourist"]
EXPR = ["neutral", "stern", "grin", "laugh", "whistle", "nervous", "shock", "relief", "relief_open", "dazed", "pained", "smile", "smile_closed"]
MOODS = ["bright", "tense", "march", "calm", "triumph", "sad"]
SFX = ["hammer", "creak", "crack", "whoa", "rumble", "crash", "splash", "march", "cheer", "crowd", "birds", "clink", "oof"]
DOF = {"top_close": 12, "top_tight": 13, "ground_group": 12, "ground_low": 5, "base_close": 7}
# second framing auto-added inside long shots (cut on the middle word)
PAIR = {"wide": "top_close", "aerial": "tele_top", "tele_top": "top_tight", "top_close": "top_tight", "top_tight": "top_close",
        "ground_group": "ground_low", "ground_low": "ground_group", "low_hero": "wide", "crowd_wide": "ground_group", "base_close": "low_hero"}
SETS = {
 "tower": "a single tall stone TOWER (bell tower, leaning tower, clock tower, church spire) on a grassy town square. "
          "Keys: lean [[line, degrees]], levels [[line, floors 3..8]] (it can be built floor by floor), sink [[line, metres 0-1]], "
          "concrete_line, soil_line (soil dug out), cables [from_line, to_line] (steel cables holding it). on_tower = people on its top gallery.",
 "balloon": "a striped HOT-AIR BALLOON (or early gas balloon) on a grassy town square, can inflate, take off, fly, drift, land. "
            "Keys: alt [[line, metres 0-300]], drift [[line, metres sideways 0-200]], inflate [[line, 0..1]] (0 = flat on the grass), "
            "fire [[from_line, to_line]] (burner flame on). on_tower = people (or animals shown as people) in the basket.",
 "ship": "a wooden three-masted SAILING SHIP on a calm river/harbour beside a stone town quay. It can heel over, sink, raise or "
         "drop sails. Keys: roll [[line, degrees 0-40]] (heeling over), sink [[line, metres 0-12]] (12 = gone), sails [[line, 0..1]]. "
         "on_tower = sailors on the deck. Crowds watch from the quay.",
 "bridge": "a wooden-decked CHAIN SUSPENSION BRIDGE over a river between two town banks. It can wobble/bounce and collapse into the river. "
           "Keys: bounce [[line, metres 0-0.6 wobble amplitude]], drop [[line, 0..1]] (1 = deck collapsed). on_tower = people on the deck. "
           "No marching crowds on this set (use groups instead).",
}
SPOTS = {  # local [dx, dz] metres per set for cast places (see FRAME in story.ts)
 "tower": {"near": [0, -10], "far": [1.6, -30], "left": [-12, -9], "right": [5, -9.5]},
 "balloon": {"near": [6, -14], "far": [2, -30], "left": [-10, -12], "right": [12, -12]},
 "ship": {"near": [-4, -21], "far": [10, -23], "left": [-16, -21], "right": [14, -21]},
 "bridge": {"near": [32, -9], "far": [34, 8], "left": [32, -16], "right": [32, 5]},
}
SET_KEYS = {"tower": ["lean", "levels", "sink"], "balloon": ["alt", "drift", "inflate"], "ship": ["roll", "sink", "sails"], "bridge": ["bounce", "drop"]}


DEFAULTS = {"lean": 0, "sink": 0, "alt": 0, "drift": 0, "inflate": 1, "roll": 0, "sails": 1, "bounce": 0, "drop": 0}


def write_tale(key=None):
    """Next unused hand-written story → work/story.json + work/p0/story.json. Exit code 3 = no story left."""
    sys.path.insert(0, str(ROOT / "bank")); import tales
    used = {u["key"] for u in load_bank()["used"]}
    t = next((x for x in tales.TALES if (x["key"] == key if key else x["key"] not in used)), None)
    if not t: print("hikâye kalmadı: story/bank/tales.py'ye yeni hikâye ekle"); raise SystemExit(3)
    if t["kind"] == "sea": return write_sea(t)
    story = tales.build(t); pt = story["parts"][0]
    (WORK0 / "p0").mkdir(parents=True, exist_ok=True)
    (WORK0 / "story.json").write_text(json.dumps(story, indent=1, ensure_ascii=False))
    (WORK0 / "p0" / "story.json").write_text(json.dumps({"key": t["key"], "title": t["title"], "q": t["q"], "emo": story["emo"], "lines": pt["lines"],
        "set": dict(pt["set"], kind=t["kind"], hold=True), "shots": pt["shots"]}, indent=1, ensure_ascii=False))
    print("tale:", t["key"], "-", t["title"])


def write_sea(t):
    """open-sea tale (bank/sea_tales.py): the director (sea.py) plans the shots after the voice exists"""
    (WORK0 / "p0").mkdir(parents=True, exist_ok=True); lines = [l["text"] for l in t["lines"]]; emo = [l["emo"] for l in t["lines"]]
    (WORK0 / "story.json").write_text(json.dumps(dict(key=t["key"], kind="sea", q=t["q"], title=t["title"], description=t["desc"], tags=t["tags"] + ["true story", "history shorts"],
        sources=t["src"], bank=None, emo=emo, parts=[dict(lines=lines)]), indent=1, ensure_ascii=False))
    (WORK0 / "p0" / "story.json").write_text(json.dumps({"key": t["key"], "title": t["title"], "q": t["q"], "emo": emo, "lines": lines, "set": {"kind": "sea"}, "shots": []}, indent=1, ensure_ascii=False))
    print("tale:", t["key"], "-", t["title"])


def sea_spec(story, words):
    import sea, sea_tales
    t = next(x for x in sea_tales.SEA if x["key"] == story["key"]); sp, plan = sea.direct(t, words, align)
    for p in (SPEC, WORK / "spec.json"): p.write_text(json.dumps(sp))
    (WORK / "plan.json").write_text(json.dumps(plan, indent=1)); rng = align(story["lines"], words)
    ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"
    (WORK / "captions.srt").write_text("\n".join(f"{i + 1}\n{ts(words[a]['s'])} --> {ts(words[b]['e'])}\n{l}\n" for i, (l, (a, b)) in enumerate(zip(story["lines"], rng))))
    print("spec (sea):", len(sp["shots"]), "shots,", sp["duration"], "s,", int(sp["duration"] * 30), "frames")


def load_bank():
    return json.loads(BANK.read_text()) if BANK.exists() else {"used": []}


def bank_candidates(bank, n=40):
    used = {u.get("bank") for u in bank["used"]}
    rows = [l.strip() for l in TRUE_BANK.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return [r for r in rows if r not in used][:n]


def write_story(src=None):
    """Picks ONE real event from story/bank/true_stories.txt and writes it as 3 Short parts (+ the long = all 3)."""
    WORK0.mkdir(exist_ok=True)
    if src:
        story = json.loads(pathlib.Path(src).read_text())
    else:
        sys.path.insert(0, str(REPO)); import shortkit as K  # noqa: E401
        bank = load_bank()
        cands = bank_candidates(bank)
        if not cands: raise SystemExit("banka bitti: story/bank/true_stories.txt'e yeni olay ekle")
        sets_txt = "\n".join(f"- {k}: {v}" for k, v in SETS.items())
        cand_txt = "\n".join(f"{i}. {c}" for i, c in enumerate(cands))
        prompt = f"""You write ONE true, well-documented survival / disaster / mystery / history event as a 3-PART YouTube Shorts series
(each part 60-75 seconds), narrated over a cartoon animation. Audience: US/UK adults. Tone: gripping, human, respectful to victims, never gory.
CANDIDATE EVENTS (pick the FIRST one whose main stage fits one of the sets below; skip ones that cannot be shown):
{cand_txt}
THE ANIMATION CAN SHOW EXACTLY ONE OF THESE SETS for the whole series:
{sets_txt}
People are simple cartoon townsfolk, builders, soldiers, officials, engineers or tourists (no real faces). It must be REAL and verifiable
on Wikipedia or museum/news pages; no myths told as fact (if a detail is disputed, say so).

Narration rules, PER PART:
- 12 to 15 lines, each ONE short sentence (4-16 words). 165-195 words per part. Plain English, no emoji, no quotes inside lines.
- Part 1 line 0 = a hook (the strangest true fact, no 'Did you know'). Parts 2 and 3 line 0 = a 1-sentence recap that still hooks.
- Part 1 and Part 2 END on a real cliffhanger (the most tense true moment, unresolved). Never write 'subscribe' or 'part 2'.
- Part 3 resolves it and ends with a satisfying true twist or aftermath. Concrete numbers, dates, names of places.
- The three parts read back-to-back must form one smooth full story (that is the long video).

Return JSON exactly:
{{"bank": "the candidate line EXACTLY as written above", "key": "kebab-case-unique-topic-key",
 "title": "YouTube title, max 60 chars, honest (no clickbait lies)",
 "description": "3-4 sentence YouTube description with the key facts", "tags": ["6-8 tags"],
 "sources": ["1-3 URLs of real reference pages"],
 "kind": "tower"|"balloon"|"ship"|"bridge",
 "parts": [ {{"lines": ["..."],
             "set": {{"levels_start": 3-8 (tower only), ...only the keys of the chosen set; line numbers are THIS part's lines...}},
             "shots": [{{"line": n, "light": "day"|"golden", "mood": one of {MOODS},
                        "cam": one of {PRESETS}, "side": 1|-1,
                        "cast": [{{"who": one of {WHO}, "n": 1-5, "place": "on_tower"|"near"|"far"|"left"|"right",
                                   "expr": one of {EXPR}, "react": [["exact word from that line", expr]], "prop": null|"hammer", "wave": false}}
                                 | {{"march": {{"n": 6-14, "dir": 1|-1, "expr": expr}}}}],
                        "sfx": [["exact word from that line", one of {SFX}]]}}] }} , ...3 parts ]
}}
In every part: one shot per line (every line index exactly once, in order). Vary cameras: never the same preset twice in a row.
Set keys continue the story: a part starts in the state the previous part ended in (repeat that state at line 0).
Use 'tense'/'sad' moods for danger, 'triumph'/'calm' for rescue. Use 'march' cast only for crowds walking."""
        story = K.gemini_json(prompt, temp=0.9)
        story["bank"] = re.sub(r"^\s*\d+\.\s*", "", str(story.get("bank", ""))).strip()
        if story["bank"] not in cands: raise SystemExit(f"Gemini bankada olmayan olay seçti: {story.get('bank')}")
        if len(story.get("parts", [])) != 3: raise SystemExit("3 part gelmedi")
        allines = [l for pt in story["parts"] for l in pt["lines"]]
        fix = K.gemini_json("You are a strict fact-checker for a true-story YouTube series. Check EVERY line below against "
                            "well-established sources (Wikipedia-level consensus). Fix any wrong date, number, name or claim by "
                            "rewriting only that line (keep it short, same meaning if true). If the core story is a myth or "
                            "cannot be verified, set ok=false. Return JSON {\"ok\": true|false, \"lines\": [...same count...], "
                            "\"changes\": [\"line i: what was wrong\"]}\n\n" + json.dumps(allines), temp=0.2)
        if not fix.get("ok", True): raise SystemExit("doğruluk kontrolü reddetti: " + json.dumps(fix.get("changes")))
        if len(fix.get("lines", [])) == len(allines):
            k = 0
            for pt in story["parts"]:
                pt["lines"] = fix["lines"][k:k + len(pt["lines"])]; k += len(pt["lines"])
        print("fact-check:", fix.get("changes") or "no changes")
        if story["key"] in {u["key"] for u in bank["used"]}: raise SystemExit(f"Gemini tekrar etti: {story['key']}")
    (WORK0 / "story.json").write_text(json.dumps(story, indent=1, ensure_ascii=False))
    for i, pt in enumerate(story["parts"]):
        d = WORK0 / f"p{i}"; d.mkdir(exist_ok=True)
        part = {"key": f"{story['key']}-p{i + 1}", "title": story["title"], "lines": pt["lines"],
                "set": dict(pt.get("set") or {}, kind=story.get("kind", "ship")), "shots": pt.get("shots", [])}
        (d / "story.json").write_text(json.dumps(part, indent=1, ensure_ascii=False))
    print("story:", story["key"], "-", story["title"], [sum(len(l.split()) for l in pt["lines"]) for pt in story["parts"]], "words")


async def _tts(text, mp3):
    import edge_tts
    words = []
    c = edge_tts.Communicate(text, VOICE, rate="+4%", boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7; words.append({"w": ch["text"], "s": round(s, 3), "e": round(s + ch["duration"] / 1e7, 3)})
    return words


def voice():
    story = json.loads((WORK / "story.json").read_text())
    text = "\n".join(story["lines"])
    import time
    for k in range(5):  # edge-tts bazen bağlantıyı kesiyor (12-13): bekle + tekrar
        try: words = asyncio.run(_tts(text, str(WORK / "voice.mp3"))); break
        except Exception as e:
            if k == 4: raise
            print("tts tekrar:", e.__class__.__name__); time.sleep(20 * (k + 1))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(WORK / "voice.mp3"), "-ar", "48000", "-ac", "2", str(WORK / "voice.wav")], check=True)
    (WORK / "words.json").write_text(json.dumps(words))
    print("voice:", len(words), "words,", words[-1]["e"], "s")


norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def align(lines, words):
    """first/last word index of every line (greedy, punctuation-insensitive)"""
    out, i = [], 0
    for ln in lines:
        target, acc, j = norm(ln), "", i
        while j < len(words) and len(acc) < len(target):
            acc += norm(words[j]["w"]); j += 1
        out.append((i, max(i, j - 1))); i = j
    return out


def spec():
    story = json.loads((WORK / "story.json").read_text()); words = json.loads((WORK / "words.json").read_text())
    if (story.get("set") or {}).get("kind") == "sea":
        for d in (ROOT, ROOT / "bank"): sys.path.insert(0, str(d))
        return sea_spec(story, words)
    rng = align(story["lines"], words)
    ls = [words[a]["s"] for a, _ in rng] ; le = [words[b]["e"] for _, b in rng]
    dur = round(le[-1] + 1.6, 2)
    T = lambda line: ls[max(0, min(len(ls) - 1, int(line)))]

    def word_t(line, w, default=None):
        a, b = rng[line]
        for k in range(a, b + 1):
            if norm(words[k]["w"]).startswith(norm(w)[:6]) and norm(w): return words[k]["s"]
        return default

    st = story["set"]; kind = st.get("kind") if st.get("kind") in SETS else "tower"
    keys = lambda arr: [[round(T(l), 2), float(v)] for l, v in (arr or [])]
    if st.get("hold"):  # tales: a value belongs to its line; it stays until the next one, the change is played at the start of the line
        def keys(arr, first=None):
            out, prev = [], first
            for l, v in arr or []:
                t, v = T(l), float(v)
                if prev is None or l <= 1: out += ([[round(t - 0.12, 2), prev]] if prev is not None and l else []) + [[round(t - 0.1, 2) if l else 0, v]]
                else: out += [[round(t + 0.2, 2), prev], [round(min(t + 2.4, (le[int(l)])), 2), v]]
                prev = v
            return out
        set_ = {"kind": kind}
        for k in SET_KEYS[kind]:
            if st.get(k): set_[k] = keys(st[k], None if st[k][0][0] == 0 else DEFAULTS.get(k, st.get("levels_start", 8)))
    else: set_ = {"kind": kind, **{k: keys(st[k]) for k in SET_KEYS[kind] if st.get(k)}}
    if kind == "tower":
        set_["lean"] = set_.get("lean") or [[0, 0]]; set_["curve"] = 0
        set_["levels"] = [[0, float(st.get("levels_start", 8))]] + set_.get("levels", [])
        if st.get("concrete_line") is not None: set_["concrete"] = round(T(st["concrete_line"]), 2)
        if st.get("soil_line") is not None: set_["soil"] = round(T(st["soil_line"]), 2)
        if st.get("cables"): set_["cables"] = [round(T(st["cables"][0]), 2), round(T(st["cables"][1]) + 2, 2)]
    if kind == "balloon":
        set_.setdefault("alt", [[0, 0]])
        if st.get("fire"): set_["fire"] = [[round(T(a), 2), round(T(b) + 2, 2)] for a, b in st["fire"]]
    spots = SPOTS[kind]

    shots_by_line = {int(s["line"]): s for s in story["shots"]}
    shots, sections, sfx, cuts, prev_preset, prev_light = [], [], [], [], None, "day"
    for li in range(len(story["lines"])):
        s = shots_by_line.get(li, {"cam": "wide"})
        t0 = 0.0 if li == 0 else round(ls[li] - 0.1, 2)
        t1 = round(ls[li + 1] - 0.1, 2) if li + 1 < len(ls) else dur
        preset = s.get("cam") if s.get("cam") in PRESETS else "wide"
        if st.get("hold"):  # framings checked by eye on every set (2026-12-17)
            if preset == "crowd_wide": preset = "ground_low"
            if preset == "top_tight" and (kind == "ship" or not any(c.get("n") == 1 for c in s.get("cast", []))): preset = "top_close"
        if preset == "ground_low" and st.get("hold") and kind in ("bridge", "ship"): preset = "ground_group"  # that angle shows only the quay wall there
        if preset == prev_preset and not st.get("hold"): preset = PAIR[preset]
        light = "golden" if s.get("light") == "golden" else "day"
        side = -1 if s.get("side") == -1 else 1
        cams = [{"t": t0, "preset": preset, "side": side}]
        if t1 - t0 > 4.6:  # long line: second framing on the middle word
            a, b = rng[li]; mid = words[(a + b) // 2]["s"]
            alt = PAIR[preset] if not (st.get("hold") and preset == "ground_group" and kind in ("bridge", "ship")) else "wide"; who = [c for c in s.get("cast", []) if "who" in c]
            up, down = any(c.get("place") == "on_tower" for c in who), any(c.get("place") != "on_tower" for c in who)
            if st.get("hold") and alt == "top_tight" and (kind == "ship" or not any(c.get("n") == 1 for c in who)): alt = "wide"
            if alt in ("top_close", "top_tight", "tele_top") and not up: alt = "ground_group" if down and preset != "ground_group" else "low_hero"  # no empty frames
            if alt in ("ground_group", "ground_low", "base_close", "crowd_wide") and not down and alt != "wide": alt = "top_close" if up and preset != "top_close" else "wide"
            cams.append({"t": round(mid, 2), "preset": alt, "side": side, "cut": True}); cuts.append(mid)
        if li == len(story["lines"]) - 1 and t1 - t0 > 3 and (not st.get("hold") or preset in ("low_hero", "wide")): cams = [{"t": t0, "preset": "finale_crane", "side": side}]
        cast = []
        for c in s.get("cast", [])[:3]:
            if "march" in c and kind == "bridge":
                c = {"who": "warrior", "n": 5, "place": "near", "expr": c["march"].get("expr", "stern")}
            if "march" in c:
                m = c["march"]; d = 1 if m.get("dir", 1) == 1 else -1
                cast.append({"march": {"t0": t0, "at": [-6 * d, spots["near"][1] - 6], "dir": d, "n": max(4, min(14, int(m.get("n", 10)))),
                                       "expr": m.get("expr") if m.get("expr") in EXPR else "stern"}})
                continue
            who = c.get("who") if c.get("who") in WHO else "tourist"
            place = c.get("place", "near"); n = max(1, min(5, int(c.get("n", 2))))
            g = {"who": who, "n": n, "expr": c.get("expr") if c.get("expr") in EXPR else "neutral",
                 "at": spots.get(place, spots["near"])}
            if place == "on_tower": g["onTower"] = 21; g["spacing"] = 1.5 if st.get("hold") and kind == "ship" else 2.4; n = g["n"] = min(n, 3)
            if place == "on_tower" and st.get("hold") and kind == "tower":  # stand on the roof, not behind the gallery columns
                lv = int(max([v for l, v in st.get("levels", []) if l <= li][-1:] or [st.get("levels_start", 8)]))
                g["onTower"] = sum([9, 6, 6, 6, 6, 6, 6, 5.5][:lv])
                for cm in cams: cm["h"] = g["onTower"] + 1.4
            rx = [[round(wt, 2), e] for w, e in (c.get("react") or []) if e in EXPR and (wt := word_t(li, w)) is not None]
            if rx: g["react"] = rx
            if c.get("prop") == "hammer": g["prop"] = "hammer"
            if c.get("wave"): g["wave"] = True
            cast.append(g)
        # cameras that frame people go where the people are
        ground = next((c for c in cast if "who" in c and "onTower" not in c), None) or \
            next(({"at": [c["march"]["at"][0] * 0.3, c["march"]["at"][1]]} for c in cast if "march" in c), None)
        for cm in cams:
            if cm["preset"] in ("ground_group", "ground_low", "crowd_wide", "base_close"): cm["at"] = ground["at"] if ground else spots["near"]
        if any("onTower" in c for c in cast) and cams[0]["preset"] not in ("top_close", "top_tight", "tele_top", "wide"):
            cams[0]["preset"] = "top_close"
        shot = {"t": t0, "light": light, "cams": cams, "dof": DOF.get(cams[0]["preset"], 0), "cast": cast}
        if li and (light != prev_light): shot["xfade"] = 8
        elif li: cuts.append(t0)
        shots.append(shot)
        sections.append({"t0": t0, "t1": t1, "mood": s.get("mood") if s.get("mood") in MOODS else "bright",
                         "hit": bool(li) and s.get("mood") == "tense" and sections and sections[-1]["mood"] != "tense"})
        for w, fx in s.get("sfx", []) or []:
            if fx in SFX: sfx.append({"t": round(word_t(li, w, ls[li]), 2), "kind": fx})
        prev_preset, prev_light = cams[-1]["preset"], light

    spec_ = {"id": story["key"], "duration": dur, "flash": round(ls[1] - 0.1, 2) if len(ls) > 1 else None, "set": set_, "shots": shots}
    SPEC.write_text(json.dumps(spec_, indent=1)); (WORK / "spec.json").write_text(json.dumps(spec_, indent=1))
    (WORK / "plan.json").write_text(json.dumps({"id": story["key"], "duration": dur, "sections": sections, "sfx": sfx,
                                                "cuts": sorted(set(round(c, 2) for c in cuts))}, indent=1))
    srt = []
    ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"
    for i, (ln, a, b) in enumerate(zip(story["lines"], ls, le)): srt.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{ln}\n")
    (WORK / "captions.srt").write_text("\n".join(srt))
    print("spec:", len(shots), "shots,", dur, "s,", int(dur * 30), "frames")


def record(video_id):
    bank = load_bank(); story = json.loads((WORK0 / "story.json").read_text())
    bank["used"].append({"key": story["key"], "title": story["title"], "kind": story.get("kind", "ship"), "bank": story.get("bank"),
                         "date": datetime.date.today().isoformat(), "video": video_id})
    BANK.write_text(json.dumps(bank, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--story"); ap.add_argument("--video"); ap.add_argument("--key")
    a = ap.parse_args()
    if a.cmd in ("write", "all"): write_story(a.story)
    if a.cmd == "tale":
        write_tale(a.key); os.environ["STORY_PART"] = "0"; WORK = WORK0 / "p0"; voice(); spec()
    if a.cmd in ("voice", "spec", "all"):
        for i in range(3):
            os.environ["STORY_PART"] = str(i); WORK = WORK0 / f"p{i}"
            if a.cmd in ("voice", "all"): voice()
            if a.cmd in ("spec", "all"): spec()
    if a.cmd == "record": record(a.video)
