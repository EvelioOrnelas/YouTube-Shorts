#!/usr/bin/env python3
"""Burn a doorbell/security-cam overlay onto a still: camera label, date, timestamp, REC dot.
usage: cam_overlay.py in.jpg out.jpg "9:42:07 PM" ["FRONT DOOR"] ["11/30/2026"]"""
import sys
from PIL import Image, ImageDraw, ImageFont
src, dst, ts = sys.argv[1], sys.argv[2], sys.argv[3]
label = sys.argv[4] if len(sys.argv) > 4 else "FRONT DOOR"
date = sys.argv[5] if len(sys.argv) > 5 else "11/30/2026"
im = Image.open(src).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", int(W * 0.045))
fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", int(W * 0.034))
m = int(W * 0.05)
def txt(xy, s, font, anchor="la"):
    x, y = xy
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        d.text((x + dx, y + dy), s, font=font, fill=(0, 0, 0), anchor=anchor)
    d.text((x, y), s, font=font, fill=(235, 235, 235), anchor=anchor)
top = int(H * 0.24)  # below the series title and PART label
txt((m, top), label, fs)
r = int(W * 0.014); d.ellipse((W - m - 2 * r, top + 4, W - m, top + 4 + 2 * r), fill=(230, 40, 40))
txt((W - m - 3 * r, top), "REC", fs, "ra")
txt((m, top + int(W * 0.06)), f"{date}  {ts}", f)
im.save(dst, quality=92)
