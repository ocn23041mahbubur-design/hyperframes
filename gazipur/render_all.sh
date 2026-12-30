#!/bin/bash
# usage: render_all.sh <python-with-bpy> <frames-dir>   (resumable: finished frames are skipped)
cd "$(dirname "$0")"; mkdir -p "$2"; for i in ${SHOTS:-1 2 3 4 5 6 7}; do "$1" blender/scenes.py $i "$2" all ${SPP:-2} 2>&1 | grep --line-buffered -E "^$i [0-9]|rror:|Traceback" >> "$2.log"; done; echo ALLDONE >> "$2.log"
