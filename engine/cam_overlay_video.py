#!/usr/bin/env python3
"""Burn a doorbell/security-cam overlay onto a video clip, with a timestamp that ticks in real time.
usage: cam_overlay_video.py in.mp4 out.mp4 "9:42:07 PM" ["FRONT DOOR"] ["11/30/2026"] [speed]
speed: clip seconds per real second shown (default 1)."""
import subprocess, sys, json, datetime
from PIL import Image, ImageDraw, ImageFont

src, dst, ts = sys.argv[1], sys.argv[2], sys.argv[3]
label = sys.argv[4] if len(sys.argv) > 4 else "FRONT DOOR"
date = sys.argv[5] if len(sys.argv) > 5 else "11/30/2026"
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                  "stream=width,height,r_frame_rate", "-of", "json", src],
                                 capture_output=True, text=True).stdout)["streams"][0]
W, H = info["width"], info["height"]; n, d = info["r_frame_rate"].split("/"); fps = float(n) / float(d)
t0 = datetime.datetime.strptime(ts, "%I:%M:%S %p")
F = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
f = ImageFont.truetype(F, int(W * 0.045)); fs = ImageFont.truetype(F, int(W * 0.034))
m = int(W * 0.05); top = int(H * 0.24)  # below the series title and PART label

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                        "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
k = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    im = Image.frombytes("RGB", (W, H), buf); dr = ImageDraw.Draw(im)
    def txt(xy, s, font, anchor="la"):
        x, y = xy
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            dr.text((x + dx, y + dy), s, font=font, fill=(0, 0, 0), anchor=anchor)
        dr.text((x, y), s, font=font, fill=(235, 235, 235), anchor=anchor)
    now = (t0 + datetime.timedelta(seconds=k / fps)).strftime("%I:%M:%S %p").lstrip("0")
    txt((m, top), label, fs)
    r = int(W * 0.014)
    if int(k / fps * 2) % 2 == 0:  # blinking REC dot
        dr.ellipse((W - m - 2 * r, top + 4, W - m, top + 4 + 2 * r), fill=(230, 40, 40))
    txt((W - m - 3 * r, top), "REC", fs, "ra")
    txt((m, top + int(W * 0.06)), f"{date}  {now}", f)
    enc.stdin.write(im.tobytes()); k += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(dst, k, "frames")
