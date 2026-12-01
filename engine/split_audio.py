#!/usr/bin/env python3
"""Split one TTS recording of several script lines into one file per line.

usage: split_audio.py in.mp3 out_dir lines.json
  lines.json = [["00.mp3", "First line text."], ["01.mp3", "Second line."], ...]  (in spoken order)

Why: Higgsfield's TTS queue handles roughly one job at a time, so a whole part's lines for one
voice go in one job (lines separated by blank lines), and this script cuts it apart.
It transcribes the recording with Whisper (base.en) for word timings, then ALIGNS the script's
words to the transcript's words (difflib), so hyphenated words, numbers like "9:42" or a
misheard word can't shift the cuts. Each cut goes in the quietest spot of the gap between
the last word of one line and the first word of the next. Pauses inside a line are never cut.
Setup: pip install faster-whisper --break-system-packages
"""
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, out, spec = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
dur = len(audio) / 16000
segs, _ = WhisperModel("base.en", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True)
words = [w for s in segs for w in s.words]


def norm(t):  # "Right-handed." -> ["right", "handed"]; "9:42" -> ["942"]
    return [x for x in re.sub(r"[^a-z0-9' ]", " ", t.lower().replace("-", " ").replace(":", "")).split() if x]


# transcript tokens, each remembering which Whisper word it came from
tt, tw = [], []
for j, w in enumerate(words):
    for x in norm(w.word):
        tt.append(x); tw.append(j)
# script tokens, each remembering its line
st, sl = [], []
for i, (_, text) in enumerate(spec):
    for x in norm(text):
        st.append(x); sl.append(i)

m = {}  # script token index -> transcript token index
for a, b, n in difflib.SequenceMatcher(None, st, tt, autojunk=False).get_matching_blocks():
    for k in range(n): m[a + k] = b + k

first, last = [None] * len(spec), [None] * len(spec)  # matched Whisper word range per line
for si, li in enumerate(sl):
    if si in m:
        j = tw[m[si]]
        if first[li] is None: first[li] = j
        last[li] = j
missing = [spec[i][0] for i in range(len(spec)) if first[i] is None]
if missing:
    sys.exit(f"ERROR: couldn't find these lines in the recording: {missing}")
cover = len(m) / max(1, len(st))
if cover < 0.85:
    print(f"WARNING: only {cover:.0%} of script words matched the transcript; check the cuts", file=sys.stderr)


def quiet_point(a, b):  # quietest 20 ms window between times a and b
    if b - a < 0.06: return (a + b) / 2
    x = audio[int(a * 16000):int(b * 16000)]; win = 320
    e = [np.abs(x[k:k + win]).mean() for k in range(0, max(1, len(x) - win), 80)]
    return a + (int(np.argmin(e)) * 80 + win / 2) / 16000


cuts = [0.0]
for i in range(len(spec) - 1):
    end_i, start_n = words[last[i]].end, words[first[i + 1]].start
    if start_n < end_i: start_n = end_i
    cuts.append(quiet_point(end_i, start_n))
cuts.append(dur)
for i, (name, text) in enumerate(spec):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ss", f"{cuts[i]:.3f}", "-to", f"{cuts[i + 1]:.3f}",
                    "-c:a", "libmp3lame", "-q:a", "2", f"{out}/{name}"], check=True)
    print(f"{name} {cuts[i]:6.2f}-{cuts[i + 1]:6.2f}  {text}")
