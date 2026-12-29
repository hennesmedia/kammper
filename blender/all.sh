#!/bin/bash
# Every picture and clip on the site. About 3 to 4 hours on an RTX 4070.
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; cd "$(dirname "$0")"; LOG=../media/render.log
r(){ local o="$1"; shift; [ -e "../media/$o" ] && return; echo "$(date +%H:%M) $*" >>$LOG; "$B" -b --factory-startup --python $1.py -- "${@:2}" 2>&1 | grep -E "Error|DONE" | grep -v HIP >>$LOG; }
v(){ local o="$1"; shift; [ -e "../media/$o.mp4" ] && return; echo "$(date +%H:%M) $*" >>$LOG; "$B" -b --factory-startup --python $1.py -- "${@:2}" 2>&1 | grep -E "Error|DONE" | grep -v HIP >>$LOG; ffmpeg -v error -y -framerate 24 -i "${KAM_ASSETS:-S:/kammper-work}/frames/$o/f%04d.jpg" -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -movflags +faststart ../media/$o.mp4; }
r U-dusk-front.png campsite U dusk front
r U-alps-rear.png campsite U alps rear rot=200
r R-lake-front.png campsite R lake front
r L-forest-hero.png campsite L forest hero
r S-hills-rear.png campsite S hills rear
r U-desert-tow-rear.png towing U desert rear
r R-alps-tow-side.png towing R alps side
r U-hills-tow-front.png towing U hills front
for p in R U L S; do r $p-in-roofoff.png indoors $p roofoff; r $p-in-back.png indoors $p back; r $p-in-roofoff-family-top.png indoors $p roofoff-family top; r $p-in-roofoff-night.png indoors $p roofoff-night; done
v U-desert-tow-front towing U desert front film 8
v U-alps-slide campsite U alps rear rot=200 film slide 6
for p in R U L S; do r $p-in-front.png indoors $p front; r $p-in-table.png indoors $p table; r $p-in-kitchen.png indoors $p kitchen; done
r U-in-bunks.png indoors U bunks; r R-in-bunks.png indoors R bunks; r R-in-bikes.png indoors R bikes; r U-in-bikes.png indoors U bikes; r U-in-under.png indoors U under; r U-in-bath.png indoors U bath
r S-dusk-rear.png campsite S dusk rear; r R-desert-side.png campsite R desert side; r L-lake-front.png campsite L lake front; r U-alps-high.png campsite U alps high; r R-alps-front.png campsite R alps front; r L-hills-front.png campsite L hills front; r S-forest-front.png campsite S forest front; r R-dusk-front.png campsite R dusk front
v U-dusk-orbit campsite U dusk front film orbit 9
v R-hills-tow-side towing R hills side film 6
echo "$(date +%H:%M) STILLS DONE" >>$LOG
bash panos.sh
cd "$(dirname "$0")" 2>/dev/null || cd C:/RenderJobs/3D_design/camper/kammper/blender
r U-desert-tow-rear.png towing U desert rear; r R-alps-tow-side.png towing R alps side; r U-hills-tow-front.png towing U hills front; r S-dusk-tow-side.png towing S dusk side
echo "$(date +%H:%M) ALL DONE" >>$LOG
