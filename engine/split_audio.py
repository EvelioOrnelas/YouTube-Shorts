#!/usr/bin/env python3
"""Split one TTS recording of several script lines into one file per line.

usage: split_audio.py in.mp3 out_dir lines.json
  lines.json = [["00.mp3", "First line text."], ["01.mp3", "Second line."], ...]  (in spoken order)

Why: Higgsfield's TTS queue handles roughly one job at a time, so a whole part's lines for one
voice go in one job (lines separated by blank lines), and this script cuts it apart.
It transcribes the recording with Whisper (tiny.en) for word timings, walks the words in
order using each line's word count, and cuts halfway through the gap between lines.
Pauses inside a line ("Nora... that's") are never cut.
Setup: pip install faster-whisper --break-system-packages
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, out, spec = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
segs, _ = WhisperModel("tiny.en", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True)
words = [w for s in segs for w in s.words]
dur = len(audio) / 16000

bounds, k = [], 0
for i, (_, text) in enumerate(spec):
    n = len(text.split())
    first, last = words[min(k, len(words) - 1)], words[min(k + n, len(words)) - 1]
    bounds.append((first.start, last.end))
    k += n
cuts = [0.0] + [(bounds[i][1] + bounds[i + 1][0]) / 2 for i in range(len(bounds) - 1)] + [dur]
if k != len(words):
    print(f"WARNING: script has {k} words, transcript has {len(words)}; check the cuts", file=sys.stderr)
for i, (name, text) in enumerate(spec):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ss", f"{cuts[i]:.3f}", "-to", f"{cuts[i + 1]:.3f}",
                    "-c:a", "libmp3lame", "-q:a", "2", f"{out}/{name}"], check=True)
    print(f"{name} {cuts[i]:6.2f}-{cuts[i + 1]:6.2f}  {text}")
