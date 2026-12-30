"""Render every photo scene (camper as it is now) with its masks: python tools/rigs.py   Skips the ones with a stamp in media/base/<STAMP>; for a new design, use a new stamp name (here and in batch.sh)."""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); os.environ.setdefault("KAM_GPU", "3060"); import photos as X, snapshots as Z
STAMP = "done-final2"
st = X.B / STAMP; st.mkdir(exist_ok=True)
first = ["U-top-wide", "home-wide", "tow-pickup", "R-longleaf", "S-joshua", "tow-trail", "U-charge", "home-tall", "U-top-tall", "R-top-wide", "R-top-tall", "L-top-wide", "L-top-tall", "S-top-wide", "S-top-tall"]
for n in first + [n for n in Z.D if n not in first]:
    if (st / n).exists() or n not in X.J: continue
    s, a, *_ = X.J[n]; X.blend([s, *a.split(), f"out=base/{n}", "mask"])
    if n.startswith("tow-") or n == "U-charge": X.blend([s, *a.split(), f"out=base/{n}", "mask", "rig"])
    (st / n).touch()
print("ALL SCENES", len(list(st.iterdir())))
