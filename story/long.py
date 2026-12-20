"""Weekly long video for Tiny Tales of History: the week's daily tales → one 16:9 video with intro card,
side panels (chapter number + title) and YouTube chapters in the description.

  python story/long.py <dir-with-run-subdirs> <out.mp4> <out.json>
Each subdir holds a story-final artifact: final.mp4 + story.json (+ captions.srt). Oldest first by subdir name (run id).
"""
import json, subprocess, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
VW = round(1080 * H / 1920 / 2) * 2          # vertical clip scaled to full height → 608 px wide
X0 = (W - VW) // 2
ROOT = Path(__file__).resolve().parent
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]


def font(size):
    for f in FONTS:
        if Path(f).exists(): return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def sh(*a):
    subprocess.run(a, check=True)


def dur(mp4):
    out = subprocess.run(["ffmpeg", "-i", str(mp4)], capture_output=True, text=True).stderr
    h, m, s = out.split("Duration: ")[1].split(",")[0].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def text_block(d, x, y, w, lines, size, fill=(255, 255, 255)):
    f = font(size)
    for ln in lines:
        ln = "".join(ch for ch in ln if ord(ch) < 0x2190).strip()   # emoji DejaVu'da kutu çıkar
        for row in textwrap.wrap(ln, width=max(8, int(w / (size * 0.62)))):
            d.text((x, y), row, font=f, fill=fill, stroke_width=max(2, size // 14), stroke_fill=(20, 20, 30))
            y += int(size * 1.25)
        y += size // 2
    return y


def panel_png(path, n, total, title):
    """Transparent overlay: left = chapter + title, right = channel + subscribe."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pad = 60; pw = X0 - 2 * pad
    d.rounded_rectangle((pad - 24, 300, X0 - pad + 24, 780), 36, fill=(10, 14, 30, 150))
    y = text_block(d, pad, 330, pw, [f"STORY {n} OF {total}"], 40, (255, 214, 90))
    text_block(d, pad, y + 10, pw, [title], 52)
    rx = X0 + VW + pad
    d.rounded_rectangle((rx - 24, 380, W - pad + 24, 730), 36, fill=(10, 14, 30, 150))
    y = text_block(d, rx, 410, pw, ["TINY TALES", "OF HISTORY"], 50, (255, 214, 90))
    text_block(d, rx, y + 10, pw, ["True stories,", "told small."], 38)
    im.save(path)


def intro_png(path, titles):
    bg = ROOT / "brand" / "banner_base.jpg"
    im = (Image.open(bg).convert("RGB").resize((W, H)) if bg.exists() else Image.new("RGB", (W, H), (30, 40, 80)))
    im = im.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, W, H), fill=(8, 10, 25, 140))
    y = text_block(d, 140, 170, W - 280, ["TINY TALES OF HISTORY"], 92, (255, 214, 90))
    y = text_block(d, 140, y + 10, W - 280, [f"{len(titles)} true stories you probably never heard of"], 56)
    for i, t in enumerate(titles[:8], 1):
        y = text_block(d, 170, y + (10 if i == 1 else -14), W - 340, [f"{i}. {t}"], 38, (225, 230, 245))
    im.save(path)


def main(src, out, meta_out):
    runs = sorted([p for p in Path(src).iterdir() if (p / "final.mp4").exists() and (p / "story.json").exists()],
                  key=lambda p: int(p.name) if p.name.isdigit() else p.name)
    tales, seen = [], set()
    for r in runs:
        s = json.loads((r / "story.json").read_text())
        if s["title"] in seen: continue
        seen.add(s["title"]); tales.append((r, s))
    if len(tales) < 3: raise SystemExit(f"en az 3 hikâye gerek, var: {len(tales)}")
    work = Path(out).parent / "long_work"; work.mkdir(parents=True, exist_ok=True)
    titles = [s["title"] for _, s in tales]
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
    intro_png(work / "intro.png", titles)
    sh("ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "4", "-i", str(work / "intro.png"),
       "-f", "lavfi", "-t", "4", "-i", "anullsrc=r=48000:cl=stereo", "-vf", "fade=in:0:15,fade=out:105:15", *enc,
       "-shortest", str(work / "c00.mp4"))
    clips, chapters, t = [work / "c00.mp4"], ["0:00 Intro"], 4.0
    for i, (r, s) in enumerate(tales, 1):
        panel_png(work / f"p{i}.png", i, len(tales), s["title"])
        fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg];"
              f"[0:v]scale={VW}:{H}[fg];[bg][fg]overlay={X0}:0[v1];[v1][1:v]overlay=0:0[v]")
        c = work / f"c{i:02d}.mp4"
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", str(r / "final.mp4"), "-i", str(work / f"p{i}.png"),
           "-filter_complex", fc, "-map", "[v]", "-map", "0:a", *enc, str(c))
        chapters.append(f"{int(t // 60)}:{int(t % 60):02d} {s['title']}")
        t += dur(c); clips.append(c)
    (work / "list.txt").write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-c", "copy", out)
    n = len(tales)
    tags = []
    for _, s in tales:
        for g in s.get("tags", []):
            if g not in tags: tags.append(g)
    sources = [x for _, s in tales for x in s.get("sources", [])]
    desc = (f"{n} true stories from history, told small: " + ", ".join(titles) + ".\n\n"
            "Chapters:\n" + "\n".join(chapters) +
            "\n\nEvery story is a real event. Sources:\n" + "\n".join(dict.fromkeys(sources)) +
            "\n\nNew tiny tale every day — subscribe so you don't miss tomorrow's.\n#history #truestory #historyfacts")
    meta = {"title": f"{n} True Stories From History You Probably Never Heard Of | Tiny Tales of History",
            "description": desc, "tags": (["history", "true stories", "history facts", "animated history"] + tags)[:30],
            "duration": round(t), "count": n}
    Path(meta_out).write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in meta.items() if k != "description"}), "\n" + "\n".join(chapters))


if __name__ == "__main__":
    main(*sys.argv[1:4])
