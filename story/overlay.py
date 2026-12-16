"""Burn the hook question, word captions and emoji stickers into a rendered tale (Pillow PNGs + one ffmpeg overlay pass).
  python story/overlay.py in.mp4 work/p0 mix.wav out.mp4"""
import json, pathlib, subprocess, sys, re, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent / "fonts" / "kit"
W, H = 1080, 1920
font = lambda s: ImageFont.truetype(str(KIT / "LuckiestGuy-Regular.ttf"), s)
EMO = ImageFont.truetype(str(KIT / "NotoColorEmoji.ttf"), 109)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def wrap(txt, f, mw):
    out = [""]
    for w in txt.split():
        t = (out[-1] + " " + w).strip()
        if f.getlength(t) <= mw or not out[-1]: out[-1] = t
        else: out.append(w)
    return out


def text_png(txt, size, mw, fill, max_lines=3, stroke=9, plate=None):
    while size > 44 and (len(wrap(txt, font(size), mw)) > max_lines or max(font(size).getlength(l) for l in wrap(txt, font(size), mw)) > mw): size -= 4
    f = font(size); ls = wrap(txt, f, mw); lh = int(size * 1.08)
    im = Image.new("RGBA", (W, lh * len(ls) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if plate:
        w = max(f.getlength(l) for l in ls)
        d.rounded_rectangle([(W - w) / 2 - 34, 4, (W + w) / 2 + 34, im.height - 6], 34, fill=plate)
    for i, l in enumerate(ls): d.text((W / 2, 30 + lh * i + lh / 2 + size * .06), l, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(28, 20, 34))
    return im


def emoji_png(s, size=230):
    parts = []
    for ch in re.findall(r"[\U0001F1E6-\U0001F1FF]{2}|\d️?⃣|.️?", s):
        im = Image.new("RGBA", (220, 180), (0, 0, 0, 0)); ImageDraw.Draw(im).text((110, 90), ch, font=EMO, embedded_color=True, anchor="mm")
        if im.getbbox(): parts.append(im.crop(im.getbbox()))
    if not parts: raise SystemExit(f"emoji çizilemedi: {s!r}")
    k = size / max(p.height for p in parts); parts = [p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS) for p in parts]
    o = Image.new("RGBA", (sum(p.width for p in parts) + 16 * (len(parts) - 1), size), (0, 0, 0, 0)); x = 0
    for p in parts: o.alpha_composite(p, (x, size - p.height)); x += p.width + 16
    return o


def events(work):
    st = json.loads((work / "story.json").read_text()); words = json.loads((work / "words.json").read_text()); dur = json.loads((work / "spec.json").read_text())["duration"]
    # the voice service sometimes returns two words as one ("November 7"): time every word by its character position
    cs = [x["s"] for x in words for _ in norm(x["w"])]; want = sum(len(norm(l)) for l in st["lines"])
    if abs(len(cs) - want) > 3: raise SystemExit(f"kelime zamanları metne uymuyor: {len(cs)} / {want}")
    at = lambda n: cs[min(n, len(cs) - 1)]
    ev, n, starts = [], 0, []
    for line in st["lines"]:
        starts.append(at(n)); cur, t0 = [], None
        for tok in line.split():
            if t0 is None: t0 = at(n)
            n += len(norm(tok)); cur.append(tok)
            if len(cur) >= 3 or tok[-1] in ".?!:,;": ev.append([t0, None, "cap", " ".join(cur)]); cur, t0 = [], None
        if cur: ev.append([t0, None, "cap", " ".join(cur)])
    caps = ev[:]
    for a, b in zip(caps, caps[1:]): a[1] = b[0]
    caps[-1][1] = dur
    caps[0][0] = 0
    ev.append([0, starts[1] - .1, "q", st["q"]])
    for li, e in enumerate(st.get("emo") or []):
        if e: ev.append([max(0, starts[li] + (-9 if li == 0 else .35)), min((starts + [dur])[li + 1] - .1, starts[li] + 4.2), "emo", e])
    return ev, dur


def main(src, work, wav, out):
    ev, dur = events(pathlib.Path(work)); tmp = pathlib.Path(tempfile.mkdtemp()); inp, flt, last = [], [], "0:v"
    for n, (a, b, kind, txt) in enumerate(ev):
        im = {"cap": lambda: text_png(txt.strip(",;:").upper(), 92, 940, (255, 255, 255), 2), "q": lambda: text_png(txt, 96, 900, (255, 226, 70), 3, 8, (36, 24, 52, 225)),
              "emo": lambda: emoji_png(txt)}[kind]()
        p = tmp / f"{n}.png"; im.save(p); inp += ["-loop", "1", "-t", f"{b - a + .05:.3f}", "-itsoffset", f"{a:.3f}", "-i", str(p)]
        y = {"cap": 1330 - im.height // 2, "q": 170, "emo": 530 if a < 1 else 260}[kind]
        yy = f"{y}-18*max(0\\,1-(t-{a:.3f})/0.12)" if kind == "cap" else (f"{y}+14*sin((t-{a:.3f})*4)" if kind == "emo" else str(y))
        flt.append(f"[{last}][{n + 1}:v]overlay=x=(W-w)/2:y='{yy}':enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[v{n}]"); last = f"v{n}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, *inp, "-i", wav, "-filter_complex_threads", "2", "-filter_complex", ";".join(flt), "-map", f"[{last}]",
                    "-map", f"{len(ev) + 1}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-t", f"{dur:.2f}", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__": main(*sys.argv[1:5])
