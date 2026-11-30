#!/usr/bin/env python3
"""Build a vertical scary-story Short from a story JSON.

usage: python3 build.py stories/001_x.json out_dir
Free tools only: Piper TTS voice, procedural PIL visuals, numpy audio, ffmpeg.
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.environ.get("SCARY_VOICE", "/home/claude/voices/en_US-ryan-high.onnx")
W, H, FPS, SR = 1080, 1920, 30, 44100
BW, BH = int(W * 1.15), int(H * 1.15)
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GAP, SFX_GAP, TAIL = 0.35, 1.5, 1.8


def sh(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def read_wav(p):
    with wave.open(p) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return a.reshape(-1, ch).mean(axis=1) if ch > 1 else a, sr


def write_wav(p, a, sr=SR):
    a = np.clip(a, -1, 1)
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


# ---------------- voice ----------------
def tts_line(text, raw, out):
    subprocess.run(["piper", "-m", VOICE, "--length-scale", "1.18", "--noise-scale", "0.6",
                    "-f", raw], input=text.encode(), check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # deeper, slightly roomy narrator: pitch down ~9%, keep tempo, add faint reverb
    sh(["ffmpeg", "-y", "-i", raw, "-af",
        "asetrate=22050*0.91,aresample=44100,atempo=1.0989,"
        "aecho=0.8:0.5:60|120:0.25|0.12,highpass=f=70,loudnorm=I=-16:TP=-1.5",
        "-ac", "1", "-ar", str(SR), out])


# ---------------- sfx / ambience ----------------
def knock(rng):
    n = int(0.28 * SR); t = np.arange(n) / SR
    env = np.exp(-t * 28)
    body = np.sin(2 * np.pi * 95 * t) * env + 0.5 * np.sin(2 * np.pi * 160 * t) * np.exp(-t * 40)
    noise = rng.standard_normal(n) * np.exp(-t * 90)
    k = np.convolve(noise, np.ones(18) / 18, mode="same")
    return (body * 0.9 + k * 1.4) * 0.9


def drone(seconds, rng):
    n = int(seconds * SR); t = np.arange(n) / SR
    brown = np.cumsum(rng.standard_normal(n)); brown -= np.convolve(brown, np.ones(4000) / 4000, mode="same")
    brown /= (np.abs(brown).max() + 1e-9)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 11.0)
    tone = (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 58.3 * t) + 0.4 * np.sin(2 * np.pi * 110.5 * t)) / 2.4
    hiss = np.sin(2 * np.pi * 1975 * t + 3 * np.sin(2 * np.pi * 0.07 * t)) * 0.015
    fade = np.minimum(1, t / 2.0) * np.minimum(1, (seconds - t) / 1.5)
    return (brown * 0.10 + tone * 0.07 * swell + hiss) * fade


# ---------------- visuals ----------------
def sky(rng, top=(6, 9, 20), bottom=(18, 22, 38), stars=True, moon=True):
    y = np.linspace(0, 1, BH)[:, None, None]
    img = (np.array(top) * (1 - y) + np.array(bottom) * y) * np.ones((1, BW, 1))
    im = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(im)
    if stars:
        for _ in range(140):
            x, yy = rng.integers(0, BW), rng.integers(0, int(BH * 0.55))
            b = int(rng.integers(60, 160)); d.point((x, yy), fill=(b, b, b + 10))
    if moon:
        mx, my, r = int(BW * 0.70), int(BH * 0.27), 95
        glow = Image.new("L", (BW, BH), 0)
        ImageDraw.Draw(glow).ellipse((mx - r * 3, my - r * 3, mx + r * 3, my + r * 3), fill=60)
        glow = glow.filter(ImageFilter.GaussianBlur(90))
        im = Image.composite(Image.new("RGB", (BW, BH), (70, 80, 105)), im, glow)
        d = ImageDraw.Draw(im)
        d.ellipse((mx - r, my - r, mx + r, my + r), fill=(205, 208, 196))
        d.ellipse((mx - r + 40, my - r - 10, mx + r + 30, my + r - 20), fill=tuple(int(c) for c in img[my, mx]))
    return im


def fog(rng, strength=70, y0=0.55):
    small = rng.random((BH // 40, BW // 40))
    f = Image.fromarray((small * 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
    a = np.array(f).astype(np.float32) / 255
    grad = np.clip((np.linspace(0, 1, BH) - y0) / (1 - y0), 0, 1)[:, None]
    return a * grad * strength


def scene_house(rng):
    im = sky(rng); d = ImageDraw.Draw(im); g = int(BH * 0.74); sil = (4, 5, 9)
    d.rectangle((0, g, BW, BH), fill=sil)
    hx, hw, hh = int(BW * 0.18), int(BW * 0.56), int(BH * 0.17)
    d.rectangle((hx, g - hh, hx + hw, g), fill=sil)
    d.polygon([(hx - 40, g - hh), (hx + hw // 2, g - hh - 260), (hx + hw + 40, g - hh)], fill=sil)
    d.rectangle((hx + hw - 150, g - hh - 230, hx + hw - 95, g - hh - 60), fill=sil)
    d.rectangle((hx + 70, g - hh + 90, hx + 175, g - hh + 210), fill=(120, 88, 38))
    d.line((hx + 122, g - hh + 90, hx + 122, g - hh + 210), fill=sil, width=8)
    d.line((hx + 70, g - hh + 150, hx + 175, g - hh + 150), fill=sil, width=8)
    d.rectangle((hx + hw // 2 - 50, g - 190, hx + hw // 2 + 50, g), fill=(2, 2, 4))
    tx = int(BW * 0.88)
    d.polygon([(tx - 25, BH), (tx - 12, g - 420), (tx + 12, g - 420), (tx + 25, BH)], fill=sil)
    for ang, ln in [(-50, 260), (-120, 220), (-80, 300), (-150, 160), (-30, 180)]:
        a = math.radians(ang); sx, sy = tx, g - 300 - rng.integers(0, 120)
        d.line((sx, sy, sx + ln * math.cos(a), sy + ln * math.sin(a)), fill=sil, width=10)
    return im, 70


def scene_door(rng):
    im = Image.new("RGB", (BW, BH), (10, 8, 7)); d = ImageDraw.Draw(im)
    for x in range(0, BW, 90):
        d.rectangle((x, 0, x + 86, BH), fill=(14 + rng.integers(0, 5), 11, 10))
    dx0, dx1, dy0, dy1 = int(BW * 0.2), int(BW * 0.8), int(BH * 0.12), int(BH * 0.9)
    d.rectangle((dx0 - 40, dy0 - 40, dx1 + 40, dy1), fill=(22, 16, 12))
    d.rectangle((dx0, dy0, dx1, dy1), fill=(34, 22, 15))
    for (a, b, c, e) in [(0.08, 0.06, 0.46, 0.42), (0.54, 0.06, 0.92, 0.42), (0.08, 0.5, 0.46, 0.94), (0.54, 0.5, 0.92, 0.94)]:
        x0 = dx0 + (dx1 - dx0) * a; x1 = dx0 + (dx1 - dx0) * c
        y0 = dy0 + (dy1 - dy0) * b; y1 = dy0 + (dy1 - dy0) * e
        d.rectangle((x0, y0, x1, y1), outline=(18, 12, 8), width=14)
    kx, ky = dx1 - 90, int((dy0 + dy1) / 2)
    d.ellipse((kx - 26, ky - 26, kx + 26, ky + 26), fill=(85, 70, 40))
    glow = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(glow).rectangle((dx0, dy1 - 6, dx1, dy1 + 10), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    im = Image.composite(Image.new("RGB", (BW, BH), (150, 120, 70)), im, glow.point(lambda v: v * 0.8))
    ImageDraw.Draw(im).rectangle((dx0, dy1, dx1, dy1 + 6), fill=(200, 170, 110))
    d = ImageDraw.Draw(im); d.rectangle((0, dy1 + 8, BW, BH), fill=(12, 9, 8))
    for sx in (dx0 + 140, dx0 + 330):  # shadows of feet under the door
        d.rectangle((sx, dy1 - 4, sx + 110, dy1 + 8), fill=(8, 6, 5))
    return im, 25


def scene_hallway(rng):
    im = Image.new("RGB", (BW, BH), (6, 6, 8)); d = ImageDraw.Draw(im)
    cx, cy = BW // 2, int(BH * 0.47); fw, fh = 210, 380
    far = (cx - fw // 2, cy - fh // 2, cx + fw // 2, cy + fh // 2)
    d.polygon([(0, 0), (far[0], far[1]), (far[0], far[3]), (0, BH)], fill=(24, 22, 26))
    d.polygon([(BW, 0), (far[2], far[1]), (far[2], far[3]), (BW, BH)], fill=(20, 18, 22))
    d.polygon([(0, BH), (far[0], far[3]), (far[2], far[3]), (BW, BH)], fill=(20, 16, 13))
    d.polygon([(0, 0), (far[0], far[1]), (far[2], far[1]), (BW, 0)], fill=(9, 9, 11))
    for i in range(1, 9):  # floorboards
        t = i / 9; x = int(t * BW)
        d.line((x, BH, far[0] + t * fw, far[3]), fill=(14, 11, 9), width=4)
    d.rectangle(far, fill=(26, 20, 15))
    glow = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(glow).rectangle((far[0], far[3] - 4, far[2], far[3] + 4), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    im = Image.composite(Image.new("RGB", (BW, BH), (170, 140, 90)), im, glow)
    d = ImageDraw.Draw(im)
    for side, x in (("l", int(BW * 0.12)), ("r", int(BW * 0.83))):  # side doors in perspective
        d.polygon([(x, int(BH * 0.22)), (x + (60 if side == "l" else -60), int(BH * 0.3)),
                   (x + (60 if side == "l" else -60), int(BH * 0.66)), (x, int(BH * 0.76))], fill=(8, 7, 8))
    return im, 30


def scene_phone(rng):
    im = Image.new("RGB", (BW, BH), (4, 4, 6)); d = ImageDraw.Draw(im)
    pw, ph = 520, 1040; px, py = (BW - pw) // 2, int(BH * 0.28)
    glow = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(glow).rounded_rectangle((px - 60, py - 60, px + pw + 60, py + ph + 60), 80, fill=150)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(Image.new("RGB", (BW, BH), (60, 80, 110)), im, glow)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((px, py, px + pw, py + ph), 60, fill=(12, 12, 14))
    d.rounded_rectangle((px + 18, py + 18, px + pw - 18, py + ph - 18), 46, fill=(28, 36, 52))
    f1 = ImageFont.truetype(FONT_BOLD, 120); f2 = ImageFont.truetype(FONT_BOLD, 30); f3 = ImageFont.truetype(FONT_BOLD, 26)
    d.text((BW // 2, py + 190), "12:41", font=f1, fill=(225, 230, 240), anchor="mm")
    bx0, by0 = px + 40, py + 330
    d.rounded_rectangle((bx0, by0, px + pw - 40, by0 + 170), 28, fill=(58, 66, 84))
    d.text((bx0 + 28, by0 + 40), "HOSPITAL", font=f2, fill=(235, 235, 240), anchor="lm")
    d.text((bx0 + 28, by0 + 92), "We're very sorry. Please", font=f3, fill=(200, 205, 215), anchor="lm")
    d.text((bx0 + 28, by0 + 130), "call us as soon as you can.", font=f3, fill=(200, 205, 215), anchor="lm")
    return im, 15


def scene_black(rng):
    return Image.new("RGB", (BW, BH), (3, 3, 4)), 35


SCENES = {"house": scene_house, "door": scene_door, "hallway": scene_hallway,
          "phone": scene_phone, "black": scene_black}


def prepare_scene(name, rng):
    im, fstr = SCENES.get(name, scene_black)(rng)
    a = np.array(im).astype(np.float32)
    if fstr:
        a += fog(rng, fstr)[:, :, None] * np.array([0.8, 0.85, 1.0])
    yy, xx = np.mgrid[0:BH, 0:BW]
    v = ((xx - BW / 2) / (BW / 1.5)) ** 2 + ((yy - BH / 2) / (BH / 1.6)) ** 2
    a *= np.clip(1.05 - v * 0.85, 0.15, 1)[:, :, None]
    a *= np.array([0.92, 0.97, 1.08])  # cold grade
    return np.clip(a, 0, 255).astype(np.uint8)


# ---------------- captions ----------------
def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunks(text, maxw=3):
    words = text.split(); out, cur = [], []
    for w_ in words:
        cur.append(w_)
        if len(cur) >= maxw or w_[-1] in ".,!?":
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out


def write_ass(path, timeline, title):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: Title,DejaVu Serif,70,&H00C8D2E6,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,2,0,1,5,0,8,60,60,190,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 1,{ass_time(0)},{ass_time(2.6)},Title,,0,0,0,,{{\\fad(300,400)}}{title.upper()}"]
    for start, dur, text in timeline:
        cs = chunks(text); total = sum(len(c) for c in cs); t = start
        for c in cs:
            d = dur * len(c) / total
            ev.append(f"Dialogue: 0,{ass_time(t)},{ass_time(t + d)},Cap,,0,0,0,,{{\\pos({W // 2},{int(H * 0.66)})\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{c}")
            t += d
    open(path, "w").write(head + "\n".join(ev) + "\n")


# ---------------- main ----------------
def main(story_path, out_dir):
    story = json.load(open(story_path)); os.makedirs(out_dir, exist_ok=True)
    tmp = os.path.join(out_dir, "tmp"); os.makedirs(tmp, exist_ok=True)
    rng = np.random.default_rng(int(story.get("id", "1")) * 7919)

    # 1. voice per line → timeline
    t, timeline, segs, knocks, scene_spans = 0.6, [], [], [], []
    for i, ln in enumerate(story["lines"]):
        raw, wavp = f"{tmp}/r{i}.wav", f"{tmp}/v{i}.wav"
        tts_line(ln["text"], raw, wavp); a, _ = read_wav(wavp)
        dur = len(a) / SR; timeline.append((t, dur, ln["text"])); segs.append((t, a))
        end = t + dur; sfx = ln.get("sfx")
        if sfx:
            n = int(sfx[-1]); kt = end + 0.35
            for k in range(n): knocks.append(kt + k * 0.62)
            end = kt + n * 0.62 + 0.4
        else:
            end += GAP
        scene_spans.append((t, end, ln["scene"], [k for k in knocks if t <= k < end]))
        t = end
    total = t + TAIL
    scene_spans[-1] = (scene_spans[-1][0], total, scene_spans[-1][2], scene_spans[-1][3])
    scene_spans[0] = (0.0,) + scene_spans[0][1:]
    if total > 59.0:
        print(f"WARNING: {total:.1f}s is over the Shorts limit — shorten the story")

    # 2. audio mix
    mix = drone(total, rng)
    for st, a in segs:
        i0 = int(st * SR); mix[i0:i0 + len(a)] += a * 0.95
    for kt in knocks:
        k = knock(rng); i0 = int(kt * SR); mix[i0:i0 + len(k)] += k * (1.25 if kt == knocks[-1] else 0.9)
    mix /= max(1.0, np.abs(mix).max() / 0.98)
    write_wav(f"{tmp}/mix.wav", mix)

    # 3. frames → ffmpeg
    cache = {}
    grains = [(rng.standard_normal((H, W, 1)) * 6).astype(np.float32) for _ in range(8)]
    nframes = int(total * FPS); flick = 1.0; xfade = 10
    raw_video = f"{tmp}/video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", raw_video],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def frame_for(idx, tt):
        s0, s1, name, _ = scene_spans[idx]
        key = (name, idx % 2)
        if key not in cache: cache[key] = prepare_scene(name, rng)
        base = cache[key]; prog = (tt - s0) / max(0.01, s1 - s0)
        z = 1.03 + 0.10 * prog if idx % 2 == 0 else 1.13 - 0.08 * prog
        cw, ch = int(BW / z), int(BH / z)
        drift = math.sin(tt * 0.3) * 12
        x0 = int(np.clip((BW - cw) / 2 + drift, 0, BW - cw)); y0 = (BH - ch) // 2
        return np.asarray(Image.fromarray(base[y0:y0 + ch, x0:x0 + cw]).resize((W, H), Image.BILINEAR)).astype(np.float32)

    for f in range(nframes):
        tt = f / FPS
        idx = next(i for i, s in enumerate(scene_spans) if s[0] <= tt < s[1]) if tt < scene_spans[-1][1] else len(scene_spans) - 1
        fr = frame_for(idx, tt)
        s1 = scene_spans[idx][1]
        if idx + 1 < len(scene_spans) and s1 - tt < xfade / FPS:
            a = 1 - (s1 - tt) / (xfade / FPS); fr = fr * (1 - a) + frame_for(idx + 1, tt) * a
        flick = 0.9 * flick + 0.1 * (1.0 - abs(random.gauss(0, 0.06)))
        shake = 0
        for kt in knocks:
            if 0 <= tt - kt < 0.18:
                shake = int(14 * (1 - (tt - kt) / 0.18)); flick *= 0.82
        if shake:
            fr = np.roll(fr, random.choice([-shake, shake]), axis=random.choice([0, 1]))
        if tt > total - 0.9:
            flick *= max(0, (total - tt) / 0.9)
        fr = fr * flick + grains[f % len(grains)]
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

    # 4. captions + mux
    write_ass(f"{tmp}/caps.ass", timeline, story["title"])
    out = os.path.join(out_dir, f"{story['id']}_{story['title'].lower().replace(' ', '_')}.mp4")
    sh(["ffmpeg", "-y", "-i", raw_video, "-i", f"{tmp}/mix.wav", "-vf", f"ass={tmp}/caps.ass",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    print(json.dumps({"video": out, "seconds": round(total, 2)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out"))
