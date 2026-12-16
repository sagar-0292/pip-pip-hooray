#!/bin/bash
# One-time setup for a fresh cloud session: Python libraries, speech model, font.
set -e
pip install --quiet --break-system-packages cairocffi librosa soundfile sherpa-onnx opencv-python-headless pillow numpy 2>&1 | tail -2
which ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
M=~/models/sherpa-onnx-zipformer-en-2023-06-26
if [ ! -f "$M/tokens.txt" ]; then
  mkdir -p ~/models && cd ~/models
  curl -sSL -o zf.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-en-2023-06-26.tar.bz2
  tar xjf zf.tar.bz2 && rm zf.tar.bz2 && cd - >/dev/null
fi
mkdir -p ~/.fonts && cp "$(dirname "$0")/fonts/"*.ttf ~/.fonts/ && fc-cache -f >/dev/null 2>&1 || true
echo "setup ok"
