#!/usr/bin/env bash
# Install the voice engine and every voice the cast uses. Safe to re-run.
set -euo pipefail
pip install piper-tts numpy pillow --break-system-packages -q
mkdir -p /home/claude/voices && cd /home/claude/voices
B=https://huggingface.co/rhasspy/piper-voices/resolve/main
for v in en/en_US/lessac/high/en_US-lessac-high en/en_GB/alan/medium/en_GB-alan-medium \
         en/en_US/hfc_female/medium/en_US-hfc_female-medium en/en_US/joe/medium/en_US-joe-medium \
         en/en_US/amy/medium/en_US-amy-medium en/en_US/kristin/medium/en_US-kristin-medium \
         en/en_GB/cori/high/en_GB-cori-high en/en_US/ryan/high/en_US-ryan-high; do
  n=$(basename "$v")
  for e in .onnx .onnx.json; do [ -s "$n$e" ] || curl -sSL -o "$n$e" "$B/$v$e"; done
done
command -v ffmpeg >/dev/null || { echo "ffmpeg missing"; exit 1; }
echo "setup ok"
