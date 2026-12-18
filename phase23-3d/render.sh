#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lift="${1:?bench, squat or deadlift}"
case "$lift" in bench|squat|deadlift);; *) exit 2;; esac
out="prototypes/$lift"
blender -b -t "${BLENDER_THREADS:-4}" -P engine.py -- "$lift"
ffmpeg -hide_banner -loglevel error -y -framerate 20 -i "$out/frames/f_%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 24 -preset medium -movflags +faststart -an "$out/$lift-v0.1.mp4"
ffmpeg -hide_banner -loglevel error -y -i "$out/frames/f_0001.png" -q:v 3 "$out/$lift-v0.1.jpg"
