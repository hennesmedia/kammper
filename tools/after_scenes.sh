#!/bin/bash
# After a design change: every other picture that shows the camper, on the second card. Run after tools/rigs.py. Old ones are in media/old-before-steps and media/day/old-door.
cd "$(dirname "$0")/.."; export KAM_GPU=3060; B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=S:/kammper-work/cad/Scripts/python.exe
b(){ echo "$(date +%H:%M) $*"; "$B" -b --factory-startup --python "$@" 2>&1 | grep -E "Error:|Traceback" | grep -v HIP; }
until grep -q "ALL SCENES" "$TEMP/rigs.log"; do sleep 20; done
c="blender/campsite.py -- U alps front wide noprops"
b $c out=day/noon mask; b $c out=day/sunset sky=qwantani_dusk_2 rot=150 ev=.7 lit; b $c out=day/sunrise sky=lakeside_sunrise rot=120 ev=.8 lit; b $c out=day/night sky=qwantani_dusk_2 rot=150 ev=.05 lit
python -X utf8 tools/repaste.py; echo "HERO PASTED"
for a in "T final" "R final"; do b blender/windview.py -- $a wind/views; done; echo "WIND VIEWS"
for g in pines sunset topo compass sierra wolves; do KAM_GRAPHIC=$g b blender/outside_views.py -- U door "$(cygpath -m "$PWD")/media/graphics/$g.jpg" lens=64; done; echo "GRAPHICS"
cd blender; for p in U R S; do for s in water power bath under jacks front solar; do b systems.py -- $p $s; done; done; for p in U R; do for m in highway camp trail; do [ -f ../media/$p-ride-$m.png ] && b offroad.py -- $p $m; done; done; cd ..; echo "SYSTEMS"
python -X utf8 tools/interiors.py; echo "AFTER DONE"
