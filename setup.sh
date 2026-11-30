#!/usr/bin/env bash
# Install the narrator voice engine and model. Safe to re-run.
set -euo pipefail
pip install piper-tts numpy pillow --break-system-packages -q
mkdir -p /home/claude/voices
cd /home/claude/voices
for f in en_US-ryan-high.onnx en_US-ryan-high.onnx.json; do
  [ -s "$f" ] || curl -sSL -o "$f" "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ryan/high/$f"
done
command -v ffmpeg >/dev/null || { echo "ffmpeg missing"; exit 1; }
echo "setup ok"
