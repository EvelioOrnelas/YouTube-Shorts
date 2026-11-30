#!/usr/bin/env python3
"""Build a vertical scary-story Short (one part of a series) from a story JSON.

usage: python3 engine/build.py stories/<NNNN-slug>/part-<N>/script.json [out_dir]
Free tools only: Piper TTS voices, procedural PIL visuals, numpy audio, ffmpeg.
See README.md for the story format.
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
VOICE_DIR = os.environ.get("SCARY_VOICE_DIR", "/home/claude/voices")
DEFAULT_NARRATOR = {"voice": "en_US-lessac-high", "pitch": 0.97, "speed": 1.10, "reverb": 0.25}
W, H, FPS, SR = 1080, 1920, 30, 44100
BW, BH = int(W * 1.15), int(H * 1.15)
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GAP, TAIL_HOLD, ENDCARD = 0.35, 0.9, 2.8
SFX_LEN = {"scratch": 1.7, "knock": 0.62, "ring": 1.6, "creak": 1.4, "thud": 0.8, "whisper": 1.2, "sting": 1.2}


def sh(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def read_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return a.reshape(-1, ch).mean(axis=1) if ch > 1 else a


def write_wav(p, a, sr=SR):
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------- voices ----------------
def tts_line(text, v, raw, out):
    model = os.path.join(VOICE_DIR, v["voice"] + ".onnx")
    subprocess.run(["piper", "-m", model, "--length-scale", str(v.get("speed", 1.1)), "--noise-scale", "0.6",
                    "-f", raw], input=text.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p = float(v.get("pitch", 1.0)); r = float(v.get("reverb", 0.25))
    chain = f"asetrate=22050*{p},aresample=44100,atempo={1 / p:.4f}"
    if r > 0:
        chain += f",aecho=0.8:0.5:60|130:{r:.2f}|{r / 2:.2f}"
    if v.get("whisper"):  # thin, airy, close: band-limit and add breath
        chain += ",highpass=f=300,lowpass=f=6500,volume=1.4"
    if v.get("phone"):  # telephone line
        chain += ",highpass=f=400,lowpass=f=3200,acrusher=bits=10:mix=0.3"
    chain += ",highpass=f=70,loudnorm=I=-16:TP=-1.5"
    sh(["ffmpeg", "-y", "-i", raw, "-af", chain, "-ac", "1", "-ar", str(SR), out])


# ---------------- sfx / ambience ----------------
def env_t(sec):
    return np.arange(int(sec * SR)) / SR


def sfx_knock(rng):
    t = env_t(0.28); env = np.exp(-t * 28)
    body = np.sin(2 * np.pi * 95 * t) * env + 0.5 * np.sin(2 * np.pi * 160 * t) * np.exp(-t * 40)
    k = np.convolve(rng.standard_normal(len(t)) * np.exp(-t * 90), np.ones(18) / 18, mode="same")
    return (body * 0.9 + k * 1.4) * 0.9


def sfx_ring(rng):  # old desk phone: two bursts of 440+480 Hz with a bell tremolo
    t = env_t(1.5); a = np.zeros_like(t)
    for s in (0.0, 0.75):
        m = (t >= s) & (t < s + 0.5)
        tt = t[m] - s
        a[m] = (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * 0.18 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 20 * tt)))
    return a


def sfx_creak(rng):  # door hinge: slowly swept, gritty tone
    t = env_t(1.3); f = 180 + 140 * np.sin(np.pi * t / 1.3) + 25 * rng.standard_normal(len(t)).cumsum() / 400
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2.01) * 0.3
    a *= (0.4 + 0.6 * (rng.random(len(t)) > 0.35)) * np.minimum(1, t * 4) * np.minimum(1, (1.3 - t) * 4)
    return np.convolve(a, np.ones(6) / 6, mode="same") * 0.18


def sfx_thud(rng):
    t = env_t(0.6)
    return (np.sin(2 * np.pi * 60 * t) * np.exp(-t * 9) + rng.standard_normal(len(t)) * np.exp(-t * 60) * 0.5) * 0.9


def sfx_whisper(rng):
    t = env_t(1.1); n = rng.standard_normal(len(t))
    n = np.convolve(n, np.ones(3) / 3, mode="same") - np.convolve(n, np.ones(40) / 40, mode="same")
    return n * np.sin(np.pi * t / 1.1) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 3.3 * t)) * 0.12


def sfx_sting(rng):  # low boom + rising shriek for the cliffhanger cut
    t = env_t(1.4)
    boom = np.sin(2 * np.pi * 42 * t) * np.exp(-t * 2.2) + rng.standard_normal(len(t)) * np.exp(-t * 18) * 0.35
    f = 600 + 900 * t
    shriek = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 2) * np.exp(-t * 1.5) * 0.08
    return (boom * 0.9 + shriek)


def sfx_scratch(rng):  # nails dragged down wood: gritty filtered noise bursts
    t = env_t(1.6); n = rng.standard_normal(len(t))
    n = n - np.convolve(n, np.ones(12) / 12, mode="same")
    strokes = np.zeros_like(t)
    for st in (0.0, 0.45, 0.95):
        m = (t >= st) & (t < st + 0.38); tt = t[m] - st
        strokes[m] = np.sin(np.pi * tt / 0.38) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * tt)))
    return n * strokes * 0.22


SFX = {"scratch": sfx_scratch, "knock": sfx_knock, "ring": sfx_ring, "creak": sfx_creak, "thud": sfx_thud, "whisper": sfx_whisper, "sting": sfx_sting}


def parse_sfx(s):
    """'knock2' -> ('knock', 2); 'ring' -> ('ring', 1)"""
    name = s.rstrip("0123456789"); n = int(s[len(name):] or 1)
    return name, n


def drone(seconds, rng):
    t = env_t(seconds)
    brown = np.cumsum(rng.standard_normal(len(t))); brown -= np.convolve(brown, np.ones(4000) / 4000, mode="same")
    brown /= (np.abs(brown).max() + 1e-9)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 11.0)
    tone = (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 58.3 * t) + 0.4 * np.sin(2 * np.pi * 110.5 * t)) / 2.4
    hiss = np.sin(2 * np.pi * 1975 * t + 3 * np.sin(2 * np.pi * 0.07 * t)) * 0.012
    fade = np.minimum(1, t / 2.0) * np.minimum(1, (seconds - t) / 1.5)
    return (brown * 0.10 + tone * 0.07 * swell + hiss) * fade


# ---------------- characters (silhouettes) ----------------
def _limb(d, p0, p1, w0, w1, fill):
    (x0, y0), (x1, y1) = p0, p1
    ang = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    c, s_ = math.cos(ang), math.sin(ang)
    d.polygon([(x0 + c * w0 / 2, y0 + s_ * w0 / 2), (x1 + c * w1 / 2, y1 + s_ * w1 / 2),
               (x1 - c * w1 / 2, y1 - s_ * w1 / 2), (x0 - c * w0 / 2, y0 - s_ * w0 / 2)], fill=fill)
    d.ellipse((x1 - w1 / 2, y1 - w1 / 2, x1 + w1 / 2, y1 + w1 / 2), fill=fill)


def figure(kind, h, rim=(150, 165, 200), eyes=False):
    """Return an RGBA silhouette h px tall: woman, man, old_man, child, figure."""
    S = 2; H2 = h * S; W2 = int(H2 * 0.62)
    m = Image.new("L", (W2, H2), 0); d = ImageDraw.Draw(m); F = 255; cx = W2 / 2
    if kind == "figure":
        u = H2 / 9.5; top = 0
    elif kind == "child":
        u = H2 * 0.64 / 5.5; top = H2 - u * 5.5
    else:
        u = H2 / 8.0; top = 0
    y = lambda k: top + k * u
    hx, hy = cx, y(0.55); lean = 0
    if kind == "old_man":
        lean = 0.35 * u; hx = cx + lean; hy = y(0.85)
    if kind == "figure":  # too tall, too thin, arms past the knees
        d.ellipse((cx - 0.32 * u, y(0.05), cx + 0.32 * u, y(1.15)), fill=F)
        _limb(d, (cx, y(1.0)), (cx, y(1.5)), 0.18 * u, 0.18 * u, F)
        d.polygon([(cx - 0.62 * u, y(1.5)), (cx + 0.62 * u, y(1.5)), (cx + 0.38 * u, y(4.6)), (cx - 0.38 * u, y(4.6))], fill=F)
        for sgn in (-1, 1):
            _limb(d, (cx + sgn * 0.55 * u, y(1.6)), (cx + sgn * 0.8 * u, y(4.0)), 0.2 * u, 0.15 * u, F)
            _limb(d, (cx + sgn * 0.8 * u, y(4.0)), (cx + sgn * 0.7 * u, y(6.6)), 0.15 * u, 0.1 * u, F)
            for k in range(3):  # long fingers
                _limb(d, (cx + sgn * 0.7 * u, y(6.6)), (cx + sgn * (0.6 + 0.12 * k) * u, y(7.2)), 0.05 * u, 0.03 * u, F)
            _limb(d, (cx + sgn * 0.22 * u, y(4.5)), (cx + sgn * 0.26 * u, y(9.4)), 0.24 * u, 0.13 * u, F)
        eyes = True; ey = y(0.55); er = 0.08 * u; ex_c = cx
    else:
        woman = kind == "woman"; child = kind == "child"
        sh_w = 0.85 * u if not woman else 0.72 * u
        hip_w = 0.6 * u if not woman else 0.7 * u
        d.ellipse((hx - 0.4 * u, hy - 0.52 * u, hx + 0.4 * u, hy + 0.52 * u), fill=F)
        neck_top = hy + 0.4 * u
        _limb(d, (hx, neck_top), (cx + lean * 0.6, y(1.4)), 0.32 * u, 0.36 * u, F)
        sy = y(1.45)
        if kind == "old_man":  # rounded hunch on the upper back
            d.ellipse((cx - 0.9 * u, y(1.1), cx + 0.5 * u, y(2.3)), fill=F)
        waist_y = y(3.1) if not child else y(2.5); hip_y = y(3.9) if not child else y(3.0)
        d.polygon([(cx - sh_w, sy), (cx + sh_w, sy), (cx + 0.5 * u, waist_y), (cx + hip_w, hip_y),
                   (cx - hip_w, hip_y), (cx - 0.5 * u, waist_y)], fill=F)
        for sgn in (-1, 1):
            d.ellipse((cx + sgn * sh_w - 0.22 * u, sy - 0.1 * u, cx + sgn * sh_w + 0.22 * u, sy + 0.34 * u), fill=F)
            el = (cx + sgn * (sh_w + 0.12 * u), y(2.75) if not child else y(2.2))
            hand = (cx + sgn * (sh_w + 0.02 * u), y(3.95) if not child else y(3.1))
            if kind == "old_man" and sgn == 1:
                hand = (cx + sh_w + 0.55 * u, y(3.7))
            _limb(d, (cx + sgn * sh_w, sy + 0.12 * u), el, 0.3 * u, 0.24 * u, F)
            _limb(d, el, hand, 0.24 * u, 0.17 * u, F)
            foot_y = H2 - 0.1 * u
            knee = (cx + sgn * 0.3 * u, (hip_y + foot_y) / 2 + (0.15 * u if kind == "old_man" else 0))
            _limb(d, (cx + sgn * 0.3 * u, hip_y - 0.1 * u), knee, 0.46 * u, 0.32 * u, F)
            _limb(d, knee, (cx + sgn * 0.32 * u, foot_y), 0.32 * u, 0.22 * u, F)
            d.ellipse((cx + sgn * 0.32 * u - 0.1 * u + sgn * 0.12 * u, foot_y - 0.12 * u, cx + sgn * 0.32 * u + 0.22 * u + sgn * 0.12 * u, foot_y + 0.08 * u), fill=F)
        if woman:  # long hair down to the shoulder blades, and a dress
            d.ellipse((hx - 0.5 * u, hy - 0.62 * u, hx + 0.5 * u, hy + 0.5 * u), fill=F)
            d.polygon([(hx - 0.5 * u, hy), (hx + 0.5 * u, hy), (hx + 0.62 * u, y(2.3)), (hx - 0.62 * u, y(2.3))], fill=F)
            d.polygon([(cx - 0.5 * u, waist_y), (cx + 0.5 * u, waist_y), (cx + 1.05 * u, y(5.6)), (cx - 1.05 * u, y(5.6))], fill=F)
        if kind == "old_man":  # cane
            _limb(d, (cx + sh_w + 0.55 * u, y(3.6)), (cx + sh_w + 0.95 * u, H2 - 0.05 * u), 0.1 * u, 0.1 * u, F)
        ey, er, ex_c = hy - 0.05 * u, 0.07 * u, hx
    # smooth the joins: blur + threshold, then downsample
    m = m.filter(ImageFilter.GaussianBlur(max(2, int(u * 0.06)))).point(lambda v: 255 if v > 110 else 0)
    m = m.resize((W2 // S, H2 // S), Image.LANCZOS)
    im = Image.new("RGBA", m.size, (3, 3, 6, 255)); im.putalpha(m)
    edge = m.filter(ImageFilter.MaxFilter(5)); inner = m.filter(ImageFilter.MinFilter(5))
    rim_mask = Image.fromarray(np.clip(np.array(edge, np.int16) - np.array(inner, np.int16), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    rim_l = Image.new("RGBA", im.size, rim + (0,)); rim_l.putalpha(rim_mask.point(lambda v: int(v * 0.5)))
    im = Image.alpha_composite(im, rim_l)
    if eyes:
        dd = ImageDraw.Draw(im)
        for sgn in (-1, 1):
            ex = (ex_c + sgn * er * 2.4) / S; eyy = ey / S; r_ = er / S
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).ellipse((ex - r_ * 3, eyy - r_ * 3, ex + r_ * 3, eyy + r_ * 3), fill=(255, 230, 190, 90))
            im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r_ * 1.5)))
            ImageDraw.Draw(im).ellipse((ex - r_, eyy - r_ * 0.6, ex + r_, eyy + r_ * 0.6), fill=(245, 235, 210, 255))
    return im


def place_figures(im, chars, ground, fig_h):
    """chars: list of {"who": kind, "x": 0..1, "eyes": bool} (already resolved)."""
    im = im.convert("RGBA")
    for ch in chars:
        f = figure(ch["kind"], int(fig_h * ch.get("scale", 1.0)), eyes=ch.get("eyes", False))
        x = int(BW * ch.get("x", 0.5) - f.width / 2); y = int(ground - f.height)
        sh_ = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh_).ellipse((x + f.width * 0.15, ground - 18, x + f.width * 0.85, ground + 18), fill=(0, 0, 0, 160))
        im = Image.alpha_composite(im, sh_.filter(ImageFilter.GaussianBlur(10)))
        im.alpha_composite(f, (x, y))
    return im.convert("RGB")


# ---------------- scenes ----------------
def sky(rng, top=(6, 9, 20), bottom=(18, 22, 38), stars=True, moon=True):
    y = np.linspace(0, 1, BH)[:, None, None]
    img = (np.array(top) * (1 - y) + np.array(bottom) * y) * np.ones((1, BW, 1))
    im = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(im)
    if stars:
        for _ in range(140):
            x, yy = rng.integers(0, BW), rng.integers(0, int(BH * 0.5))
            b = int(rng.integers(60, 160)); d.point((x, yy), fill=(b, b, b + 10))
    if moon:
        mx, my, r = int(BW * 0.70), int(BH * 0.27), 95
        glow = Image.new("L", (BW, BH), 0)
        ImageDraw.Draw(glow).ellipse((mx - r * 3, my - r * 3, mx + r * 3, my + r * 3), fill=60)
        im = Image.composite(Image.new("RGB", (BW, BH), (70, 80, 105)), im, glow.filter(ImageFilter.GaussianBlur(90)))
        d = ImageDraw.Draw(im)
        d.ellipse((mx - r, my - r, mx + r, my + r), fill=(205, 208, 196))
        d.ellipse((mx - r + 40, my - r - 10, mx + r + 30, my + r - 20), fill=tuple(int(c) for c in img[my, mx]))
    return im


def fog(rng, strength=70, y0=0.55):
    small = rng.random((BH // 40, BW // 40))
    f = Image.fromarray((small * 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
    grad = np.clip((np.linspace(0, 1, BH) - y0) / (1 - y0), 0, 1)[:, None]
    return np.array(f).astype(np.float32) / 255 * grad * strength


def glow_rect(im, box, color, blur, strength=1.0):
    g = Image.new("L", im.size, 0); ImageDraw.Draw(g).rectangle(box, fill=int(255 * strength))
    return Image.composite(Image.new("RGB", im.size, color), im, g.filter(ImageFilter.GaussianBlur(blur)))


def font(path, size):
    return ImageFont.truetype(path, size)


def scene_house(rng, ln):
    im = sky(rng); d = ImageDraw.Draw(im); g = int(BH * 0.74); sil = (4, 5, 9)
    d.rectangle((0, g, BW, BH), fill=sil)
    hx, hw, hh = int(BW * 0.18), int(BW * 0.56), int(BH * 0.17)
    d.rectangle((hx, g - hh, hx + hw, g), fill=sil)
    d.polygon([(hx - 40, g - hh), (hx + hw // 2, g - hh - 260), (hx + hw + 40, g - hh)], fill=sil)
    d.rectangle((hx + hw - 150, g - hh - 230, hx + hw - 95, g - hh - 60), fill=sil)
    d.rectangle((hx + 70, g - hh + 90, hx + 175, g - hh + 210), fill=(120, 88, 38))
    d.line((hx + 122, g - hh + 90, hx + 122, g - hh + 210), fill=sil, width=8)
    d.line((hx + 70, g - hh + 150, hx + 175, g - hh + 150), fill=sil, width=8)
    tx = int(BW * 0.88)
    d.polygon([(tx - 25, BH), (tx - 12, g - 420), (tx + 12, g - 420), (tx + 25, BH)], fill=sil)
    for ang, l in [(-50, 260), (-120, 220), (-80, 300), (-150, 160), (-30, 180)]:
        a = math.radians(ang); sx, sy = tx, g - 300 - rng.integers(0, 120)
        d.line((sx, sy, sx + l * math.cos(a), sy + l * math.sin(a)), fill=sil, width=10)
    return im, 70, g + 40, 380


def scene_motel(rng, ln):
    """Roadside motel at night: long low building, flickering VACANCY sign, numbered doors."""
    im = sky(rng, moon=False); d = ImageDraw.Draw(im); g = int(BH * 0.72); sil = (6, 6, 10)
    d.rectangle((0, g, BW, BH), fill=(9, 9, 12))
    by0 = g - 330
    d.rectangle((0, by0, BW, g), fill=(16, 15, 20))
    d.polygon([(0, by0), (BW, by0), (BW, by0 - 50), (0, by0 - 50)], fill=sil)
    for i in range(6):
        x = 60 + i * 220
        d.rectangle((x, g - 230, x + 110, g), fill=(30, 22, 18))
        d.text((x + 55, g - 260), str(i + 1), font=font(FONT_BOLD, 34), fill=(110, 100, 80), anchor="mm")
        if i != 5:
            d.rectangle((x + 130, g - 200, x + 200, g - 120), fill=(12, 12, 16))
    im = glow_rect(im, (0, by0 - 50, BW, by0 - 40), (160, 140, 90), 30, 0.5)
    d = ImageDraw.Draw(im)
    px = int(BW * 0.66)
    d.rectangle((px, by0 - 620, px + 20, g), fill=sil)
    sx0, sy0 = px - 230, by0 - 640
    d.rectangle((sx0, sy0, sx0 + 480, sy0 + 220), fill=(14, 12, 16), outline=(40, 30, 30), width=6)
    im = glow_rect(im, (sx0 + 30, sy0 + 120, sx0 + 450, sy0 + 190), (230, 40, 50), 40, 0.8)
    d = ImageDraw.Draw(im)
    d.text((sx0 + 240, sy0 + 62), ln.get("label", "PINEWOOD MOTEL"), font=font(FONT_SERIF, 46), fill=(200, 190, 160), anchor="mm")
    d.text((sx0 + 240, sy0 + 155), "VACANCY", font=font(FONT_BOLD, 58), fill=(255, 80, 85), anchor="mm")
    for i, x in enumerate((60 + 5 * 220,)):
        im = glow_rect(im, (x - 10, g - 245, x + 120, g + 5), (60, 70, 110), 60, 0.25)
    return im, 55, g + 10, 420


def scene_desk(rng, ln):
    """Motel front desk: key board with hooks, desk lamp pool, rotary phone, bell."""
    im = Image.new("RGB", (BW, BH), (12, 10, 9)); d = ImageDraw.Draw(im)
    for x in range(0, BW, 70):
        d.rectangle((x, 0, x + 66, BH), fill=(16 + int(rng.integers(0, 4)), 13, 11))
    kx0, ky0 = int(BW * 0.18), int(BH * 0.18)
    d.rectangle((kx0, ky0, kx0 + 760, ky0 + 520), fill=(34, 24, 16), outline=(22, 15, 10), width=12)
    missing = int(ln.get("missing_key", 0))
    for i in range(12):
        r, c = divmod(i, 4); x = kx0 + 110 + c * 180; y = ky0 + 110 + r * 160
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(120, 100, 60))
        d.text((x, y - 40), str(i + 1), font=font(FONT_BOLD, 30), fill=(150, 130, 90), anchor="mm")
        if i + 1 != missing:
            d.line((x, y, x, y + 70), fill=(160, 140, 80), width=5)
            d.rounded_rectangle((x - 22, y + 70, x + 22, y + 110), 8, fill=(120, 40, 30))
    dy = int(BH * 0.66)
    d.rectangle((0, dy, BW, BH), fill=(26, 17, 11))
    d.rectangle((0, dy, BW, dy + 22), fill=(48, 32, 20))
    im = glow_rect(im, (int(BW * 0.55), dy - 200, int(BW * 0.98), dy + 260), (190, 150, 80), 120, 0.55)
    d = ImageDraw.Draw(im)
    lx = int(BW * 0.82)
    d.polygon([(lx - 90, dy - 230), (lx + 90, dy - 230), (lx + 50, dy - 330), (lx - 50, dy - 330)], fill=(40, 60, 40))
    d.line((lx, dy - 230, lx, dy), fill=(30, 30, 30), width=10)
    px = int(BW * 0.25)
    d.rounded_rectangle((px - 120, dy - 70, px + 120, dy), 20, fill=(10, 10, 12))
    d.ellipse((px - 55, dy - 60, px + 55, dy + 5), fill=(26, 26, 30))
    d.rounded_rectangle((px - 140, dy - 120, px + 140, dy - 80), 20, fill=(10, 10, 12))
    if ln.get("phone_light"):
        im = glow_rect(im, (px + 90, dy - 50, px + 110, dy - 30), (255, 60, 60), 14, 1.0)
        d = ImageDraw.Draw(im); d.ellipse((px + 92, dy - 48, px + 108, dy - 32), fill=(255, 90, 90))
    bx = int(BW * 0.55)
    d.ellipse((bx - 45, dy - 50, bx + 45, dy), fill=(140, 120, 70)); d.rectangle((bx - 55, dy - 8, bx + 55, dy), fill=(30, 25, 20))
    return im, 15, dy, 900


def scene_walkway(rng, ln):
    """Exterior motel walkway in perspective; one door number lit."""
    im = Image.new("RGB", (BW, BH), (7, 7, 10)); d = ImageDraw.Draw(im)
    vx, vy = int(BW * 0.62), int(BH * 0.46)
    d.polygon([(0, 0), (vx, vy - 160), (vx, vy + 140), (0, BH)], fill=(30, 27, 33))
    d.polygon([(0, BH), (vx, vy + 140), (BW, vy + 160), (BW, BH)], fill=(24, 21, 19))
    d.polygon([(0, 0), (vx, vy - 160), (BW, vy - 200), (BW, 0)], fill=(9, 9, 12))
    target = str(ln.get("label", "6"))
    for i, t in enumerate([0.12, 0.38, 0.6, 0.76]):
        x0 = int(vx * t); x1 = int(vx * (t + 0.13 * (1 - t)))
        top0 = int(vy - 160 + (0 - (vy - 160)) * (1 - t)) + int(BH * 0.08 * (1 - t))
        bot0 = int(vy + 140 + (BH - (vy + 140)) * (1 - t)) - int(BH * 0.04 * (1 - t))
        top1 = int(top0 + (vy - 160 - top0) * 0.13); bot1 = int(bot0 + (vy + 140 - bot0) * 0.13)
        d.polygon([(x0, top0), (x1, top1), (x1, bot1), (x0, bot0)], fill=(48, 34, 26))
        num = str(3 + i)
        fs = int(110 * (1 - t) + 34)
        col = (240, 210, 140) if num == target else (130, 115, 90)
        d.text(((x0 + x1) // 2, top0 - fs), num, font=font(FONT_BOLD, fs), fill=col, anchor="mm")
        if num == target:
            im = glow_rect(im, (x0, bot0 - 10, x1, bot0 + 8), (200, 170, 110), 20, 0.9)
            d = ImageDraw.Draw(im)
    for t in (0.2, 0.55):
        x = int(vx * t); im = glow_rect(im, (x - 40, 0, x + 40, 30), (200, 180, 120), 90, 0.5); d = ImageDraw.Draw(im)
    return im, 30, int(BH * 0.86), 820


def scene_door(rng, ln):
    im = Image.new("RGB", (BW, BH), (10, 8, 7)); d = ImageDraw.Draw(im)
    for x in range(0, BW, 90):
        d.rectangle((x, 0, x + 86, BH), fill=(14 + int(rng.integers(0, 5)), 11, 10))
    dx0, dx1, dy0, dy1 = int(BW * 0.2), int(BW * 0.8), int(BH * 0.12), int(BH * 0.9)
    open_ = ln.get("open", False)
    d.rectangle((dx0 - 40, dy0 - 40, dx1 + 40, dy1), fill=(22, 16, 12))
    if open_:
        d.rectangle((dx0, dy0, dx1, dy1), fill=(1, 1, 2))
        d.polygon([(dx0, dy0), (dx0 + 140, dy0 + 60), (dx0 + 140, dy1 - 30), (dx0, dy1)], fill=(30, 20, 14))
    else:
        d.rectangle((dx0, dy0, dx1, dy1), fill=(34, 22, 15))
        for (a, b, c, e) in [(0.08, 0.06, 0.46, 0.42), (0.54, 0.06, 0.92, 0.42), (0.08, 0.5, 0.46, 0.94), (0.54, 0.5, 0.92, 0.94)]:
            d.rectangle((dx0 + (dx1 - dx0) * a, dy0 + (dy1 - dy0) * b, dx0 + (dx1 - dx0) * c, dy0 + (dy1 - dy0) * e), outline=(18, 12, 8), width=14)
        kx, ky = dx1 - 90, int((dy0 + dy1) / 2)
        d.ellipse((kx - 26, ky - 26, kx + 26, ky + 26), fill=(85, 70, 40))
        if ln.get("label"):
            d.rounded_rectangle(((dx0 + dx1) // 2 - 70, dy0 + 90, (dx0 + dx1) // 2 + 70, dy0 + 230), 12, fill=(60, 50, 30))
            d.text(((dx0 + dx1) // 2, dy0 + 160), str(ln["label"]), font=font(FONT_SERIF, 110), fill=(190, 170, 110), anchor="mm")
        im = glow_rect(im, (dx0, dy1 - 6, dx1, dy1 + 10), (150, 120, 70), 28, 0.8)
        d = ImageDraw.Draw(im); d.rectangle((dx0, dy1, dx1, dy1 + 6), fill=(200, 170, 110))
    d.rectangle((0, dy1 + 8, BW, BH), fill=(12, 9, 8))
    return im, 25, dy1, int((dy1 - dy0) * 0.95)


def scene_hallway(rng, ln):
    im = Image.new("RGB", (BW, BH), (6, 6, 8)); d = ImageDraw.Draw(im)
    cx, cy = BW // 2, int(BH * 0.47); fw, fh = 210, 380
    far = (cx - fw // 2, cy - fh // 2, cx + fw // 2, cy + fh // 2)
    d.polygon([(0, 0), (far[0], far[1]), (far[0], far[3]), (0, BH)], fill=(24, 22, 26))
    d.polygon([(BW, 0), (far[2], far[1]), (far[2], far[3]), (BW, BH)], fill=(20, 18, 22))
    d.polygon([(0, BH), (far[0], far[3]), (far[2], far[3]), (BW, BH)], fill=(20, 16, 13))
    d.polygon([(0, 0), (far[0], far[1]), (far[2], far[1]), (BW, 0)], fill=(9, 9, 11))
    for i in range(1, 9):
        t = i / 9; d.line((int(t * BW), BH, far[0] + t * fw, far[3]), fill=(14, 11, 9), width=4)
    d.rectangle(far, fill=(26, 20, 15))
    im = glow_rect(im, (far[0], far[3] - 4, far[2], far[3] + 4), (170, 140, 90), 14)
    return im, 30, int(BH * 0.9), 900


def scene_phone(rng, ln):
    im = Image.new("RGB", (BW, BH), (4, 4, 6))
    pw, ph = 520, 1040; px, py = (BW - pw) // 2, int(BH * 0.28)
    g = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(g).rounded_rectangle((px - 60, py - 60, px + pw + 60, py + ph + 60), 80, fill=150)
    im = Image.composite(Image.new("RGB", (BW, BH), (60, 80, 110)), im, g.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((px, py, px + pw, py + ph), 60, fill=(12, 12, 14))
    d.rounded_rectangle((px + 18, py + 18, px + pw - 18, py + ph - 18), 46, fill=(28, 36, 52))
    d.text((BW // 2, py + 190), ln.get("time", "2:13"), font=font(FONT_BOLD, 120), fill=(225, 230, 240), anchor="mm")
    bx0, by0 = px + 40, py + 330
    d.rounded_rectangle((bx0, by0, px + pw - 40, by0 + 170), 28, fill=(58, 66, 84))
    d.text((bx0 + 28, by0 + 40), ln.get("label", "UNKNOWN"), font=font(FONT_BOLD, 30), fill=(235, 235, 240), anchor="lm")
    for k, row in enumerate(ln.get("body", ["1 new message"])[:2]):
        d.text((bx0 + 28, by0 + 92 + k * 38), row, font=font(FONT_BOLD, 26), fill=(200, 205, 215), anchor="lm")
    return im, 15, int(BH * 0.97), 700


def scene_black(rng, ln):
    return Image.new("RGB", (BW, BH), (3, 3, 4)), 35, int(BH * 0.85), 900


SCENES = {"house": scene_house, "motel": scene_motel, "desk": scene_desk, "walkway": scene_walkway,
          "door": scene_door, "hallway": scene_hallway, "phone": scene_phone, "black": scene_black}


def cover(im, w, h):
    sw, sh_ = im.size; k = max(w / sw, h / sh_)
    im = im.resize((int(sw * k + 0.5), int(sh_ * k + 0.5)), Image.LANCZOS)
    x0 = (im.width - w) // 2; y0 = (im.height - h) // 2
    return im.crop((x0, y0, x0 + w, y0 + h))


ASSET_ROOT = [HERE]  # set to the part folder in main()


def asset(path):
    return path if os.path.isabs(path) else os.path.join(ASSET_ROOT[0], path)


def prepare_scene(ln, cast, rng, recap=False):
    if ln.get("image"):  # route B: AI 3D still replaces the drawn set
        a = np.array(cover(Image.open(asset(ln["image"])).convert("RGB"), BW, BH)).astype(np.float32)
        yy, xx = np.mgrid[0:BH, 0:BW]
        v = ((xx - BW / 2) / (BW / 1.3)) ** 2 + ((yy - BH / 2) / (BH / 1.4)) ** 2
        a *= np.clip(1.08 - v * 0.6, 0.35, 1)[:, :, None]
        if recap:
            g = a.mean(axis=2, keepdims=True); a = g * np.array([1.05, 0.95, 0.78]) * 0.8 + 12
        return np.clip(a, 0, 255).astype(np.uint8)
    im, fstr, ground, fig_h = SCENES.get(ln.get("scene"), scene_black)(rng, ln)
    chars = []
    for ch in ln.get("chars", []):
        ch = {"who": ch} if isinstance(ch, str) else dict(ch)
        c = cast.get(ch["who"], {})
        chars.append({**ch, "kind": ch.get("kind", c.get("figure", "man")), "eyes": ch.get("eyes", c.get("eyes", False))})
    if chars:
        im = place_figures(im, chars, ground, fig_h)
    a = np.array(im).astype(np.float32)
    if fstr:
        a += fog(rng, fstr)[:, :, None] * np.array([0.8, 0.85, 1.0])
    yy, xx = np.mgrid[0:BH, 0:BW]
    v = ((xx - BW / 2) / (BW / 1.5)) ** 2 + ((yy - BH / 2) / (BH / 1.6)) ** 2
    a *= np.clip(1.05 - v * 0.85, 0.15, 1)[:, :, None]
    if recap:  # faded, sepia flashback grade
        gray = a.mean(axis=2, keepdims=True)
        a = gray * np.array([1.05, 0.95, 0.78]) * 0.8 + 12
    else:
        a *= np.array([0.92, 0.97, 1.08])
    return np.clip(a, 0, 255).astype(np.uint8)


def endcard_image(story):
    s = story.get("series", {})
    im = Image.new("RGB", (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-200, 500, W + 200, 1500), fill=90)
    im = Image.composite(Image.new("RGB", (W, H), (70, 18, 22)), im, g.filter(ImageFilter.GaussianBlur(160)))
    d = ImageDraw.Draw(im)
    final = s.get("part") == s.get("total_parts")
    big = story.get("end_card") if isinstance(story.get("end_card"), str) else ("THE END" if final else "TO BE CONTINUED")
    d.text((W // 2, 760), big, font=font(FONT_SERIF, 84 if len(big) < 16 else 70), fill=(235, 225, 215), anchor="mm")
    if not final:
        d.text((W // 2, 900), f"PART {s.get('part', 1) + 1} TOMORROW", font=font(FONT_BOLD, 64), fill=(255, 90, 90), anchor="mm")
        d.text((W // 2, 1010), "Follow so you don't miss it", font=font(FONT_BOLD, 44), fill=(200, 200, 210), anchor="mm")
    elif story.get("next_tease"):
        d.text((W // 2, 900), story["next_tease"], font=font(FONT_BOLD, 52), fill=(255, 90, 90), anchor="mm")
    d.text((W // 2, 1180), s.get("name", "").upper(), font=font(FONT_SERIF, 40), fill=(150, 150, 165), anchor="mm")
    return np.array(im).astype(np.float32)


# ---------------- captions ----------------
def ass_time(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def ass_color(rgb):
    r, g, b = rgb; return f"&H00{b:02X}{g:02X}{r:02X}"


def chunks(text, maxw=3):
    out, cur = [], []
    for w_ in text.split():
        cur.append(w_)
        if len(cur) >= maxw or w_[-1] in ".,!?":
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out


def write_ass(path, timeline, story, cast):
    s = story.get("series", {})
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: Name,DejaVu Sans,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,3,0,1,4,0,5,60,60,0,1
Style: Title,DejaVu Serif,64,&H00C8D2E6,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,2,0,1,5,0,8,60,60,170,1
Style: Part,DejaVu Sans,46,&H005A5AFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,4,0,1,4,0,8,60,60,260,1
Style: Tag,DejaVu Sans,46,&H0080C8E6,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,4,0,8,60,60,340,1
"""
    ev = []
    if s:
        ev.append(f"Dialogue: 1,{ass_time(0)},{ass_time(3.0)},Title,,0,0,0,,{{\\fad(250,400)}}{s.get('name', '').upper()}")
        ev.append(f"Dialogue: 1,{ass_time(0)},{ass_time(3.0)},Part,,0,0,0,,{{\\fad(250,400)}}PART {s.get('part', 1)}")
    else:
        ev.append(f"Dialogue: 1,{ass_time(0)},{ass_time(2.6)},Title,,0,0,0,,{{\\fad(300,400)}}{story['title'].upper()}")
    recap_spans = [(st, st + du) for st, du, ln in timeline if ln.get("recap")]
    if recap_spans:
        ev.append(f"Dialogue: 2,{ass_time(recap_spans[0][0])},{ass_time(recap_spans[-1][1])},Tag,,0,0,0,,PREVIOUSLY")
    cy = int(H * 0.66)
    for start, dur, ln in timeline:
        who = ln.get("speaker", "narrator"); c = cast.get(who, {})
        col = ass_color(tuple(c.get("color", (255, 255, 255)))) if who != "narrator" else "&H00FFFFFF"
        if who != "narrator" and c.get("name"):
            ev.append(f"Dialogue: 1,{ass_time(start)},{ass_time(start + dur)},Name,,0,0,0,,{{\\pos({W // 2},{cy - 95})\\c{col}}}{c['name'].upper()}")
        cs = chunks(ln["text"]); total = sum(len(x) for x in cs); t = start
        for x in cs:
            d = dur * len(x) / total
            ital = "\\i1" if who != "narrator" else ""
            ev.append(f"Dialogue: 0,{ass_time(t)},{ass_time(t + d)},Cap,,0,0,0,,{{\\pos({W // 2},{cy})\\c{col}{ital}\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{x}")
            t += d
    open(path, "w").write(head + "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")


# ---------------- main ----------------
def load_story_bible(story_path):
    """story.json lives two levels up: stories/<NNNN-slug>/story.json next to part-N/script.json"""
    sp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(story_path))), "story.json")
    return json.load(open(sp)) if os.path.exists(sp) else {}


def load_cast(story, story_path):
    bible = load_story_bible(story_path)
    cast = dict(bible.get("cast", {}))
    cast.update(story.get("cast", {}))
    return cast


def main(story_path, out_dir):
    story = json.load(open(story_path)); os.makedirs(out_dir, exist_ok=True)
    ASSET_ROOT[0] = os.path.dirname(os.path.abspath(story_path))
    tmp = os.path.join(out_dir, "tmp"); os.makedirs(tmp, exist_ok=True)
    bible = load_story_bible(story_path)
    cast = load_cast(story, story_path)
    narrator_key = story.get("narrator", bible.get("narrator", "narrator"))
    narrator = cast.get(narrator_key) if narrator_key in cast else {**DEFAULT_NARRATOR, **bible.get("narrator_voice", {})}
    seed = abs(hash(story_path)) % (2 ** 31)
    rng = np.random.default_rng(seed); random.seed(seed)

    # 1. voices -> timeline
    t, timeline, segs, sfx_events, spans = 0.5, [], [], [], []
    for i, ln in enumerate(story["lines"]):
        who = ln.get("speaker", "narrator")
        v = narrator if who in ("narrator", narrator_key) else {**DEFAULT_NARRATOR, **cast.get(who, {})}
        v = {**v, **ln.get("voice_fx", {})}
        raw, wavp = f"{tmp}/r{i}.wav", f"{tmp}/v{i}.wav"
        if ln.get("audio"):  # pre-generated voice (e.g. ElevenLabs): light room tone + loudness match
            fx = ln.get("voice_fx", {}); chain = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                                                 "silenceremove=start_periods=1:start_threshold=-50dB,areverse,aresample=44100")
            if fx.get("pitch"):
                pv = float(fx["pitch"]); chain += f",asetrate=44100*{pv},aresample=44100,atempo={min(2.0, max(0.5, 1 / pv)):.4f}"
            if fx.get("phone"):
                chain += ",highpass=f=400,lowpass=f=3200,acrusher=bits=10:mix=0.25"
            if fx.get("whisper"):
                chain += ",highpass=f=300,lowpass=f=6500"
            chain += f",aecho=0.8:0.4:50|110:{0.3 if fx.get('wet') else 0.12}|0.06,highpass=f=70,loudnorm=I=-16:TP=-1.5"
            sh(["ffmpeg", "-y", "-i", asset(ln["audio"]), "-af", chain, "-ac", "1", "-ar", str(SR), wavp])
        else:
            tts_line(ln["text"], v, raw, wavp)
        a = read_wav(wavp)
        if ln.get("recap"):
            a = a * 0.85
        dur = len(a) / SR; start = t + ln.get("pre", 0)
        timeline.append((start, dur, ln)); segs.append((start, a))
        end = start + dur
        if ln.get("sfx"):
            name, n = parse_sfx(ln["sfx"]); st = end + 0.3
            for k in range(n): sfx_events.append((st + k * SFX_LEN[name], name))
            end = st + n * SFX_LEN[name] + 0.25
        else:
            end += GAP + (0.5 if ln.get("recap") and not story["lines"][min(i + 1, len(story["lines"]) - 1)].get("recap") else 0)
        spans.append([t, end, ln])
        t = end
    content_end = t + TAIL_HOLD
    spans[-1][1] = content_end; spans[0][0] = 0.0
    use_card = bool(story.get("end_card"))  # off by default: the cliffhanger line is the ending
    total = content_end + (ENDCARD if use_card else 0.7)
    sfx_events.append((content_end - 0.05, "sting"))
    if total > 59.0:
        print(f"WARNING: {total:.1f}s is over the Shorts limit; shorten the story", file=sys.stderr)

    # 2. audio mix
    mix = drone(total, rng)
    for st, a in segs:
        i0 = int(st * SR); mix[i0:i0 + len(a)] += a * 0.95
    for st, name in sfx_events:
        s_ = SFX[name](rng); i0 = int(st * SR); n = min(len(s_), len(mix) - i0)
        mix[i0:i0 + n] += s_[:n] * (1.2 if name == "sting" else 0.9)
    i_end = int(content_end * SR)
    mix[i_end:] *= np.linspace(1, 0.5, len(mix) - i_end)
    mix /= max(1.0, np.abs(mix).max() / 0.98)
    write_wav(f"{tmp}/mix.wav", mix)

    # 3. frames
    cache = {}
    grains = [(rng.standard_normal((H, W, 1)) * 6).astype(np.float32) for _ in range(8)]
    endcard = endcard_image(story) if use_card else np.zeros((H, W, 3), np.float32)
    nframes = int(total * FPS); flick = 1.0; xfade = 10
    shocks = [st for st, name in sfx_events if name in ("knock", "thud", "sting")]
    raw_video = f"{tmp}/video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", raw_video],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    clip_cache = {}

    def clip_frames(path):
        if path not in clip_cache:
            cw2, ch2 = W // 2, H // 2
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", asset(path), "-vf",
                                  f"fps={FPS},scale={cw2}:{ch2}:force_original_aspect_ratio=increase,crop={cw2}:{ch2}",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            clip_cache[path] = np.frombuffer(raw, np.uint8).reshape(-1, ch2, cw2, 3)
        return clip_cache[path]

    def frame_for(idx, tt):
        s0, s1, ln = spans[idx]
        if ln.get("clip"):
            fr_ = clip_frames(ln["clip"]); k = min(len(fr_) - 1, int((tt - s0 + ln.get("clip_offset", 0)) * FPS))
            img = Image.fromarray(fr_[max(0, k)]).resize((W, H), Image.BICUBIC)
            a = np.asarray(img).astype(np.float32)
            return a * (np.array([0.8, 0.85, 0.75]) if ln.get("recap") else 1.0)
        if idx not in cache:
            cache[idx] = prepare_scene(ln, cast, rng, recap=ln.get("recap", False))
        base = cache[idx]; prog = (tt - s0) / max(0.01, s1 - s0)
        z = 1.03 + 0.10 * prog if idx % 2 == 0 else 1.13 - 0.08 * prog
        cw, ch = int(BW / z), int(BH / z)
        x0 = int(np.clip((BW - cw) / 2 + math.sin(tt * 0.3) * 12, 0, BW - cw)); y0 = (BH - ch) // 2
        return np.asarray(Image.fromarray(base[y0:y0 + ch, x0:x0 + cw]).resize((W, H), Image.BILINEAR)).astype(np.float32)

    for f in range(nframes):
        tt = f / FPS
        if tt >= content_end:
            k = min(1, (tt - content_end) / 0.25)
            fr = endcard * k
            for kt in shocks:
                if 0 <= tt - kt < 0.25: fr = np.roll(fr, random.choice([-10, 10]), axis=0)
        else:
            idx = next((i for i, s in enumerate(spans) if s[0] <= tt < s[1]), len(spans) - 1)
            fr = frame_for(idx, tt); s1 = spans[idx][1]
            if idx + 1 < len(spans) and s1 - tt < xfade / FPS:
                a = 1 - (s1 - tt) / (xfade / FPS); fr = fr * (1 - a) + frame_for(idx + 1, tt) * a
            flick = 0.9 * flick + 0.1 * (1.0 - abs(random.gauss(0, 0.06)))
            shake = 0
            for kt in shocks:
                if 0 <= tt - kt < 0.18:
                    shake = int(14 * (1 - (tt - kt) / 0.18)); flick *= 0.82
            if shake:
                fr = np.roll(fr, random.choice([-shake, shake]), axis=random.choice([0, 1]))
            if tt > content_end - 0.35:  # snap to black before the card
                flick *= max(0, (content_end - tt) / 0.35)
            fr = fr * flick
        fr = fr + grains[f % len(grains)]
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

    # 4. captions + mux
    write_ass(f"{tmp}/caps.ass", timeline, story, cast)
    story_dir = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(story_path))))
    part_dir = os.path.basename(os.path.dirname(os.path.abspath(story_path)))
    os.makedirs(os.path.join(out_dir, story_dir), exist_ok=True)
    out = os.path.join(out_dir, story_dir, f"{part_dir}.mp4")
    sh(["ffmpeg", "-y", "-i", raw_video, "-i", f"{tmp}/mix.wav", "-vf", f"ass={tmp}/caps.ass",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    print(json.dumps({"video": out, "seconds": round(total, 2), "bytes": os.path.getsize(out)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out"))
