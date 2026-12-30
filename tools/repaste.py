"""Hero: after a design change, put the camper (rendered again in each light, media/day/*.png) back into every finished hero picture. Keeps the place, people and animals.
python tools/repaste.py      The old pictures are in media/day/old-door/."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import daylapse as D
from PIL import Image
OLD = D.D/"old-door/out"
for f in sorted(OLD.glob("*.png")):
    n = f.stem; t = "noon" if n.startswith("master") else n.split("-")[0]
    if n.startswith(("big-", "_")) or n.endswith("-raw") or t not in ("noon", "sunrise", "morning", "golden", "sunset", "night"): continue
    D.camper(t, Image.open(f).convert("RGB").resize((D.W, D.H))).save(D.O/f.name); print("ok", n, flush=True)
