"""Math/general tricks explainer renderer: clean neon motion graphics on a deep-blue background.

Usage: python3 trick_anim.py <out_dir> <spec.json>

spec.json:
{
  "lang": "en" | "hi",                 # voice language (en = Piper joe CC0, hi = SYSPIN Hindi via hindi_tts.py)
  "brand": "MATH TRICKS",              # small label at the top
  "theme": "ember" | "blue",            # colour theme (default ember: teal/black with lime, orange, violet)
  "scenes": [
    {"vo": "spoken line", "sil": 0, "tag": "EXAMPLE 1 - SLOW",
     "els": [ ...elements, shown top to bottom in order, each pops in after the previous... ]}
  ]
}
Elements (all text Latin script; colours: white, yellow, cyan, pink, green, grey):
  {"t": "big", "text": "53", "sup": "", "op": "x 11", "size": 230}          big number with optional superscript / operator
  {"t": "line", "parts": [["53 = ", "white"], ["5", "yellow"], [" _ ", "grey"], ["3", "cyan"]], "size": 90}
  {"t": "chip", "text": "SPLIT THE DIGITS", "color": "cyan"}               small rounded label
  {"t": "boxes", "boxes": [{"label": "LEFT", "value": "5", "color": "yellow"}, ...], "dim": [1]}  2-3 glowing boxes; "dim" = indexes drawn faded
  {"t": "result", "parts": [["5", "yellow"], ["8", "pink"], ["3", "cyan"]], "size": 200}   coloured answer
  {"t": "rule", "text": "MIDDLE BOX = ONLY 1 DIGIT"}                        red warning pill
  {"t": "cross", "text": "Calculator"}                                      calculator icon crossed out
  {"t": "gap", "h": 40}                                                     vertical spacer
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT, SPEC = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
HERE = os.path.dirname(os.path.abspath(__file__))
# Themes. Element colour names stay the same (yellow/cyan/pink = 1st/2nd/3rd accent) so specs work with any theme.
THEMES = {
    # default: our own look: dark teal-to-black, lime / orange / violet accents
    "ember": dict(bg0=(18, 70, 66), bg1=(3, 10, 12), white=(250, 250, 245), yellow=(190, 245, 90), cyan=(255, 160, 70),
                  pink=(176, 140, 255), green=(90, 230, 160), grey=(120, 150, 150), red=(240, 70, 70),
                  panel=(8, 26, 26), chipbg=(14, 44, 42), chipline=(50, 100, 95)),
    "blue": dict(bg0=(28, 58, 150), bg1=(4, 8, 28), white=(255, 255, 255), yellow=(255, 206, 60), cyan=(64, 214, 255),
                 pink=(255, 70, 130), green=(80, 230, 140), grey=(120, 135, 170), red=(240, 60, 80),
                 panel=(10, 20, 50), chipbg=(20, 34, 80), chipline=(60, 80, 140)),
}
TH = THEMES[SPEC.get("theme", "ember")]
COL = {k: TH[k] for k in ("white", "yellow", "cyan", "pink", "green", "grey", "red")}
LANG = SPEC.get("lang", "en")


def F(s, m=False):
    return ImageFont.truetype(FM if m else FB, int(s))


def tts(text, path):
    if LANG == "en":
        subprocess.run(["python3", "-m", "piper", "-m", "/home/claude/work/voices/en_US-joe-medium.onnx", "-f", path,
                        "--length-scale", "0.92"], input=text.encode(), check=True, capture_output=True)
    else:
        subprocess.run(["python3", os.path.join(HERE, "hindi_tts.py"), "male", text, path, "1.05"], check=True, capture_output=True)
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.42) / H) ** 2 * 0.9)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    c0, c1 = np.array(TH["bg0"], np.float32), np.array(TH["bg1"], np.float32)
    img = c0 * (1 - k) ** 1.4 + c1 * (1 - (1 - k) ** 1.4)
    rng = np.random.default_rng(3)
    img += rng.normal(0, 2.0, img.shape)  # fine grain, avoids banding
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


BG = make_bg()
SCRATCH = Image.new("RGBA", (W, H))


def ease_back(p):
    p = max(0.0, min(1.0, p)); c = 1.70158
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def ease(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3


def text_w(d, s, f):
    return d.textlength(s, font=f)


def _local_glow(img, box, draw_fn, radius):
    """Blur only a padded crop around box (x0, y0, x1, y1): much faster than full-frame blur."""
    pad = int(radius * 3)
    x0, y0 = max(0, int(box[0]) - pad), max(0, int(box[1]) - pad)
    x1, y1 = min(W, int(box[2]) + pad), min(H, int(box[3]) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), -x0, -y0)
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    img.alpha_composite(layer, (x0, y0))


def glow_text(img, xy, s, f, color, glow=10, alpha=255):
    d = ImageDraw.Draw(img)
    bb = d.textbbox(xy, s, font=f)
    _local_glow(img, bb, lambda ld, ox, oy: ld.text((xy[0] + ox, xy[1] + oy), s, font=f, fill=color + (int(alpha * 0.7),)), glow)
    ImageDraw.Draw(img).text(xy, s, font=f, fill=color + (alpha,))


def pill(img, cx, y, s, f, fg, bg, outline=None, alpha=255):
    d = ImageDraw.Draw(img)
    w = text_w(d, s, f) + 44
    h = f.size + 22
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + h], radius=h / 2, fill=bg + (alpha,),
                        outline=(outline + (alpha,)) if outline else None, width=3)
    d.text((cx - text_w(d, s, f) / 2, y + 8), s, font=f, fill=fg + (alpha,))
    return h


def glow_box(img, x0, y0, x1, y1, color, alpha=255, dim=False):
    c = tuple(int(v * (0.45 if dim else 1)) for v in color)
    _local_glow(img, (x0, y0, x1, y1), lambda ld, ox, oy: ld.rounded_rectangle(
        [x0 + ox, y0 + oy, x1 + ox, y1 + oy], radius=26, outline=c + (int(alpha * 0.9),), width=10), 14)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=TH["panel"] + (int(alpha * 0.85),), outline=c + (alpha,), width=5)


def draw_el(img, el, y, a, t):
    """Draw one element at top y with appear-progress a in [0,1]. Returns its height."""
    d = ImageDraw.Draw(img)
    alpha = int(255 * min(1, a * 1.6))
    sc = 0.6 + 0.4 * ease_back(a)
    ty = el["t"]
    if ty == "gap":
        return el.get("h", 40)
    if ty == "chip":
        f = F(30, True)
        return pill(img, W / 2, y, el["text"], f, COL[el.get("color", "cyan")], TH["chipbg"], COL[el.get("color", "cyan")], alpha) + 16
    if ty == "rule":
        f = F(30)
        return pill(img, W / 2, y, el["text"], f, (255, 255, 255), COL["red"], None, alpha) + 16
    if ty == "big":
        size = el.get("size", 230) * sc
        f, fs = F(size), F(size * 0.42)
        s, sup, op = el["text"], el.get("sup", ""), el.get("op", "")
        w = text_w(d, s, f) + (text_w(d, sup, fs) + 6 if sup else 0) + (text_w(d, " " + op, F(size * 0.55)) if op else 0)
        x = W / 2 - w / 2
        glow_text(img, (x, y), s, f, COL["white"], 12, alpha)
        x += text_w(d, s, f)
        if sup:
            glow_text(img, (x + 6, y + size * 0.05), sup, fs, COL["yellow"], 8, alpha)
            x += text_w(d, sup, fs) + 6
        if op:
            fo = F(size * 0.55)
            glow_text(img, (x, y + size * 0.32), " " + op, fo, COL["yellow"], 8, alpha)
        return el.get("size", 230) * 1.12
    if ty in ("line", "result"):
        size = el.get("size", 90 if ty == "line" else 200) * (sc if ty == "result" else 1)
        f = F(size)
        parts = el["parts"]
        w = sum(text_w(d, p[0], f) for p in parts)
        x = W / 2 - w / 2
        for txt, c in parts:
            glow_text(img, (x, y), txt, f, COL[c], 9 if ty == "result" else 5, alpha)
            x += text_w(d, txt, f)
        return el.get("size", 90 if ty == "line" else 200) * 1.25
    if ty == "boxes":
        bx = el["boxes"]; n = len(bx); dim = set(el.get("dim", []))
        bw, gap, bh = (420, 44, 260) if n == 2 else (305, 26, 250)
        total = n * bw + (n - 1) * gap
        x0 = W / 2 - total / 2
        lf = F(26, True)
        for i, b in enumerate(bx):
            xa = x0 + i * (bw + gap)
            col = COL[b.get("color", "yellow")]
            d.text((xa + bw / 2 - text_w(d, b.get("label", ""), lf) / 2, y), b.get("label", ""), font=lf, fill=COL["grey"] + (alpha,))
            glow_box(img, xa, y + 44, xa + bw, y + 44 + bh, col, alpha, i in dim)
            v = str(b.get("value", ""))
            if v:
                vf = F(170 if len(v) <= 2 else 130)
                vc = COL["grey"] if i in dim else col
                glow_text(img, (xa + bw / 2 - text_w(d, v, vf) / 2, y + 44 + bh / 2 - vf.size * 0.62), v, vf, vc, 10, alpha)
            if i < n - 1:
                d.line([xa + bw + gap / 2, y + 70, xa + bw + gap / 2, y + 44 + bh - 26], fill=COL["grey"] + (alpha // 2,), width=3)
        return bh + 80
    if ty == "cross":
        cx, r = W / 2, 120
        d.rounded_rectangle([cx - r * .7, y, cx + r * .7, y + r * 2], radius=22, outline=COL["grey"] + (alpha,), width=6)
        for k in range(3):
            for j in range(3):
                d.rounded_rectangle([cx - r * .5 + j * r * .36, y + r * .8 + k * r * .36, cx - r * .5 + j * r * .36 + r * .26,
                                     y + r * .8 + k * r * .36 + r * .26], radius=6, fill=COL["grey"] + (alpha // 2,))
        p = ease(a * 1.5)
        d.line([cx - r, y - 10, cx - r + 2 * r * p, y - 10 + (2 * r + 20) * p], fill=COL["red"] + (alpha,), width=14)
        if el.get("text"):
            ff = F(30, True)
            d.text((cx - text_w(d, el["text"], ff) / 2, y + r * 2 + 14), el["text"], font=ff, fill=COL["grey"] + (alpha,))
        return r * 2 + 70
    return 0


def render():
    parts, tl, t0 = [], [], 0.0
    for i, sc in enumerate(SPEC["scenes"]):
        p = f"{OUT}/vo_{i}.wav"
        dur = tts(sc["vo"], p) if sc.get("vo") else 0.0
        sil = sc.get("sil", 0) + 0.3
        g = f"{OUT}/gap_{i}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", str(sil), g], check=True)
        if sc.get("vo"):
            parts.append(p)
        parts.append(g)
        tl.append((t0, dur + sil, sc)); t0 += dur + sil
    total = t0
    with open(f"{OUT}/concat.txt", "w") as fh:
        for p in parts:
            fh.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/concat.txt",
                    "-af", "aresample=44100,loudnorm=I=-14:TP=-1.5", "-ar", "44100", f"{OUT}/voice.wav"], check=True)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", f"{OUT}/voice.wav", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                             "-movflags", "+faststart", f"{OUT}/clip.mp4"], stdin=subprocess.PIPE)
    brand = SPEC.get("brand", "MATH TRICKS")
    for n in range(int(total * FPS)):
        t = n / FPS
        s0, dur, sc = [x for x in tl if x[0] <= t][-1]
        lt = t - s0
        img = BG.copy().convert("RGBA")
        d = ImageDraw.Draw(img)
        bf = F(30, True)
        d.ellipse([W / 2 - text_w(d, brand, bf) / 2 - 40, 168, W / 2 - text_w(d, brand, bf) / 2 - 14, 194], fill=COL["yellow"] + (255,))
        d.text((W / 2 - text_w(d, brand, bf) / 2, 160), brand, font=bf, fill=COL["white"] + (255,))
        if sc.get("tag"):
            pill(img, W / 2, 222, sc["tag"], F(24, True), (215, 225, 220), TH["chipbg"], TH["chipline"])
        y = 470
        els = sc.get("els", [])
        step = max(0.35, min(0.9, (dur - 0.4) / max(1, len(els))))
        for j, el in enumerate(els):
            a = (lt - j * step) / 0.35 if not el.get("keep") else 1.0
            if a <= 0:
                y += draw_el(SCRATCH, el, y, 1.0, t)  # reserve layout space (drawn on a throwaway canvas)
                continue
            y += draw_el(img, el, y, min(1.0, a), t)
        d = ImageDraw.Draw(img)
        d.rectangle([0, H - 10, int(W * t / total), H], fill=COL["yellow"] + (255,))
        frame = img.convert("RGB")
        proc.stdin.write(frame.tobytes())
        if n == int(min(total - 0.1, 2.0) * FPS):
            frame.save(f"{OUT}/thumb.png")
    proc.stdin.close(); proc.wait()
    print("seconds", round(total, 1))


if __name__ == "__main__":
    render()
