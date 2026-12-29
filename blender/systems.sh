#!/bin/bash
# Close-ups of pipes, power, solar, tanks and jacks. The L sofa plan has the same parts as the U sofa plan.
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; cd "$(dirname "$0")"
for p in U R S; do for s in water power bath under jacks front solar; do [ -e ../media/$p-sys-$s.png ] || "$B" -b --factory-startup --python systems.py -- $p $s 2>&1 | grep -E "Error|DONE" | grep -v HIP; done; done; echo SYS DONE
