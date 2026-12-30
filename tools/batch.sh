#!/bin/bash
# Makes the photos one after another. Skips the ones already made. Waits for each scene to be rendered first.   tools/batch.sh SEED name name ...
S=$1; shift
for n in "$@"; do
  [ -f media/snap/tries/$n-$S-big.png ] && continue
  for i in $(seq 240); do [ -f media/base/done-final2/$n ] && break; sleep 15; done
  python -X utf8 tools/snapshots.py $n $S 2>&1 | tail -1
done
echo BATCH DONE
