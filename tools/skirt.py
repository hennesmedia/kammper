"""Keeps the skirt charcoal in warm or cold light: pulls the color out of the dark painted parts of the camper only.
  python tools/skirt.py name ...     media/final/<name>.png, using media/base/<name>-mask.png. The untouched photo is kept in media/photo/raw."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
M = Path(__file__).resolve().parents[1]/"media"
def fix(n):
    f = M/f"final/{n}.png"; raw = M/f"photo/raw/{n}.png"; raw.parent.mkdir(exist_ok=True)
    if not raw.exists() or raw.stat().st_mtime < f.stat().st_mtime-1 and not (M/f"photo/raw/{n}.done").exists(): raw.write_bytes(f.read_bytes())
    im = Image.open(raw).convert("RGB"); a = np.asarray(im).astype(np.float32)/255
    k = Image.open(M/f"base/{n}-mask.png").split()[-1].resize(im.size, Image.LANCZOS).filter(ImageFilter.MinFilter(3)); k = np.asarray(k).astype(np.float32)/255
    v, lo = a.max(2), a.min(2); s = (v-lo)/np.maximum(v, 1e-3)
    st = lambda x, e0, e1: (lambda t: t*t*(3-2*t))(np.clip((x-e0)/(e1-e0), 0, 1))
    w = k*(1-st(v, .52, .66))*(1-st(s, .68, .8))
    w = np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
    y = (a*[.2126, .7152, .0722]).sum(2, keepdims=True); g = y*np.array([.97, 1.0, 1.06], np.float32)
    o = a+(g-a)*(w*.86)[..., None]; Image.fromarray((np.clip(o, 0, 1)*255+.5).astype(np.uint8)).save(f); (M/f"photo/raw/{n}.done").touch(); print("skirt", n)
if __name__ == "__main__":
    for n in sys.argv[1:]: fix(n)
