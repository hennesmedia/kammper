#!/bin/bash
# 360 pictures of the inside
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; cd "$(dirname "$0")"
for p in U R L S; do for n in 1 2; do [ -e ../media/$p-pano$n.jpg ] || "$B" -b --factory-startup --python indoors.py -- $p pano$n 2>&1 | grep -E "Error|DONE" | grep -v HIP >>../media/render.log; done; done
