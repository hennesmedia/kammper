#!/bin/bash
# The pictures at the top of each page: one wide, one tall for phones
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; cd "$(dirname "$0")"
for x in "U dusk front" "R lake front" "L alps front" "S hills hero"; do for t in wide tall; do o="../media/${x// /-}-$t.png"; [ -e "$o" ] || "$B" -b --factory-startup --python campsite.py -- $x $t 2>&1 | grep -E "Error|DONE" | grep -v HIP >>../media/render.log; done; done
