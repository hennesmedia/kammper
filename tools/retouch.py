"""Pick a finished photo and fix small spots by copying nearby ground, sky or trees over them (like a clone stamp). The camper itself is never touched.
python tools/retouch.py <name>      PICK: name -> (seed, [(x0,y0,x1,y1, copy from x, copy from y), ...]) in pixels of the 1664-wide picture. Writes media/final/<name>.png"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from scipy.ndimage import median_filter
from PIL import Image, ImageFilter
H_ = Path(__file__).resolve().parents[1]; T, B, F = H_/"media/snap/tries", H_/"media/base", H_/"media/final"
PICK = {
 "U-top-wide": (11, [(972, 450, 1090, 490, 866, 450), (340, 884, 378, 906, 420, 884), (1590, 826, 1664, 928, 1524, 826), (1604, 786, 1664, 842, 1290, 806), (1534, 716, 1580, 786, 1584, 716)]),
 "tow-trail": (11, [(655, 220, 760, 246, 655, 194)]),
 "S-joshua": (11, [(786, 168, 816, 188, 750, 168)]),
 "U-charge": (11, []),
 "tow-pickup": (11, []),
 "R-longleaf": (11, [(1456, 474, 1508, 550, 1512, 474), (1384, 462, 1413, 510, 1350, 462), (572, 664, 604, 684, 660, 690)], (300, 640, 1664, 720)),
 "home-wide": (11, [(976, 444, 1150, 488, 976, 404), (1536, 710, 1574, 786, 1580, 710)]),
}
def go(n):
    seed, spots, *specks = PICK[n]; im = Image.open(T/f"{n}-{seed}-big.png").convert("RGB"); W, H = im.size; w = Image.open(T/f"{n}-{seed}.png").width; k = W/w
    a = np.asarray(im).astype(np.float32); al = Image.open(B/f"{n}-mask.png").split()[-1]; al = al.resize((W, round(W*al.height/al.width)), Image.LANCZOS).crop((0, 0, W, H)); m = np.asarray(al.filter(ImageFilter.MaxFilter(5))).astype(np.float32)/255
    for x0, y0, x1, y1, sx, sy in spots:
        x0, y0, x1, y1, sx, sy = (round(v*k) for v in (x0, y0, x1, y1, sx, sy)); x1, y1 = min(x1, W), min(y1, H); dx, dy = sx-x0, sy-y0
        yy, xx = np.mgrid[y0:y1, x0:x1]; src = a[np.clip(yy+dy, 0, H-1), np.clip(np.where(xx+dx > W-1, 2*(W-1)-(xx+dx), xx+dx), 0, W-1)]
        f = np.zeros((H, W), np.uint8); r = max(3, min(x1-x0, y1-y0)//9); f[y0+(r if y0 > 0 else 0):(y1-r if y1 < H else H), x0+(r if x0 > 0 else 0):(x1-r if x1 < W else W)] = 255
        f = np.asarray(Image.fromarray(np.pad(f, 40, "edge")).filter(ImageFilter.GaussianBlur(r/2.2)))[40:-40, 40:-40].astype(np.float32)/255*(1-m); f = f[y0:y1, x0:x1, None]
        a[y0:y1, x0:x1] = a[y0:y1, x0:x1]*(1-f)+src*f
    for x0, y0, x1, y1 in specks:      # pale scraps on the ground: swap them for the ground around them
        x0, y0, x1, y1 = (round(v*k) for v in (x0, y0, x1, y1)); y1 = min(y1, H); x1 = min(x1, W); c = a[y0:y1, x0:x1]
        med = np.stack([median_filter(c[..., i], size=round(31*k)) for i in range(3)], -1); hi = (c-med); s = ((hi[..., 2] > 22) & (c[..., 2] > c[..., 0]-4)).astype(np.uint8)*255
        s = np.asarray(Image.fromarray(s).filter(ImageFilter.MaxFilter(2*round(2.5*k)+1)).filter(ImageFilter.GaussianBlur(k))).astype(np.float32)/255*(1-m[y0:y1, x0:x1]); s = s[..., None]
        c[:] = c*(1-s)+(med+np.random.default_rng(1).normal(0, 4, c.shape[:2])[..., None])*s
    F.mkdir(exist_ok=True); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(F/f"{n}.png"); print("final", n, W, H)
if __name__ == "__main__":
    for n in sys.argv[1:] or PICK: go(n)
