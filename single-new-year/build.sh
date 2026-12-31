#!/usr/bin/env bash
# voice speed-up -> sound mix -> render shots in parallel -> single-new-year-v2.mp4
set -euo pipefail; cd "$(dirname "$0")"
ffmpeg -v error -y -i audio/vo_raw.mp3 -af "atempo=1.2" -ac 1 -ar 44100 audio/vo.wav
python3 audio.py
if [ "${AUDIO_ONLY:-0}" != 1 ]; then
  rm -rf seg; mkdir seg; N=$(grep -cE '^(S|GAG)\(' web/shots.js); pids=()
  for w in 0 1 2 3; do node render.js segments "$(seq -s, $w 4 $((N-1)))" > seg/log$w.txt 2>&1 & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p"; done
  for f in seg/shot_??.mp4; do echo "file '$PWD/$f'"; done > seg/list.txt
  ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy silent.mp4
fi
ffmpeg -v error -y -i silent.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=9" -c:a aac -b:a 192k -ar 48000 -movflags +faststart single-new-year-v2.mp4
