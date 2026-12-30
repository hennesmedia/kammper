"""Hero: after a design change, put the camper (rendered again in each light, media/day/*.png) back into every finished hero picture. Keeps the place, people and animals.
python tools/repaste.py      The old pictures are in media/day/old-door/."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, daylapse as D
from PIL import Image, ImageFilter
def bare_roof(im, blend=False):
    """The painter put an air conditioner on the roof (the designer spotted it, 2026-12-30; ours is in the front cover). Cover it with the sky just left of it, camper pixels untouched."""
    a = np.asarray(im.convert("RGB")).astype(np.float32); x0, x1, y0, y1, s = 912, 1076, 456, 506, 150
    f = np.zeros(a.shape[:2], np.uint8); f[y0+5:y1, x0+5:x1-5] = 255; f = np.asarray(Image.fromarray(f).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
    m = np.clip(D.mask()[..., 0]*1.0, 0, 1); f = (f*(1-m))[..., None]; b = np.roll(a, s, 1); d = a[y0-10:y0].mean(0)-b[y0-10:y0].mean(0); d = np.stack([np.convolve(np.pad(d[:, i], 20, "edge"), np.ones(41)/41, "valid") for i in range(3)], -1); b = b+d[None]*blend      # same brightness as the sky right above
    return Image.fromarray((a*(1-f)+b*f+.5).clip(0, 255).astype(np.uint8))
OLD = D.D/"old-door/out"
for f in sorted(OLD.glob("*.png")):
    n = f.stem; t = "noon" if n.startswith("master") else n.split("-")[0]
    if n.startswith(("big-", "_")) or n.endswith("-raw") or t not in ("noon", "sunrise", "morning", "golden", "sunset", "night"): continue
    bare_roof(D.camper(t, Image.open(f).convert("RGB").resize((D.W, D.H))), t == "morning").save(D.O/f.name); print("ok", n, flush=True)
