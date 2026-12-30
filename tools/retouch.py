"""Pick a finished photo and fix small spots by copying nearby ground, sky or trees over them (like a clone stamp). The camper itself is never touched.
python tools/retouch.py <name>      PICK: name -> (seed, [(x0,y0,x1,y1, copy from x, copy from y), ...]) in pixels of the 1664-wide picture. Writes media/final/<name>.png
After running this on a photo in tools/add_graphic.py, delete its copy in media/final/plain and run add_graphic.py again."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from scipy.ndimage import median_filter
from PIL import Image, ImageFilter
H_ = Path(__file__).resolve().parents[1]; T, B, F = H_/"media/snap/tries", H_/"media/base", H_/"media/final"
PICK = {      # the final design of 2026-12-30: back window, raised windows, shades. The roof is right in all of them (snapshots.held keeps the photo pass off it)
 "U-boulders": (12, []),
 "U-maple": (12, [(1478, 516, 1522, 594, 1535, 516)]),
 "tow-parkway": (12, []),
 "home-wide": (12, []),
 "home-tall": (12, []),
 "R-top-wide": (14, [(1584, 784, 1642, 828, 1600, 742, 1)]),
 "R-top-tall": (12, []),
 "L-top-wide": (12, []),
 "L-top-tall": (12, []),
 "S-top-wide": (12, []),
 "S-top-tall": (12, []),
 "U-top-wide": (12, []),
 "U-top-tall": (12, []),
 "U-redwoods": (12, []),
 "U-lakepines": (12, [(1393, 474, 1466, 518, 1462, 474)]),
 "R-lake": (12, []),
 "R-mesa": (12, [(1288, 652, 1334, 688, 1340, 690, 1), (1332, 662, 1400, 688, 1340, 692, 1), (1512, 656, 1586, 700, 1500, 705, 1), (1440, 620, 1505, 640, 1372, 618, 1)]),
 "R-longleaf": (12, []),
 "L-oregon": (12, []),
 "L-liveoak": (12, []),
 "S-parkway": (12, [(1393, 470, 1450, 512, 1393, 428), (1470, 532, 1512, 590, 1514, 532)]),
 "S-joshua": (12, []),
 "tow-desert": (12, []),
 "tow-coast": (12, []),
 "tow-pickup": (12, []),
 "U-charge": (12, []),
 "tow-trail": (12, []),
 "tow-night": (12, []),
}
def go(n):
    seed, spots, *specks = PICK[n]; im = Image.open(T/f"{n}-{seed}-big.png").convert("RGB"); W, H = im.size; w = Image.open(T/f"{n}-{seed}.png").width; k = W/w
    a = np.asarray(im).astype(np.float32); al = Image.open(B/f"{n}-mask.png").split()[-1]; al = al.resize((W, round(W*al.height/al.width)), Image.LANCZOS).crop((0, 0, W, H)); m = np.asarray(al.filter(ImageFilter.MaxFilter(5))).astype(np.float32)/255
    for x0, y0, x1, y1, sx, sy, *match in spots:      # a 7th number: match the brightness of the ground around the spot
        x0, y0, x1, y1, sx, sy = (round(v*k) for v in (x0, y0, x1, y1, sx, sy)); x1, y1 = min(x1, W), min(y1, H); dx, dy = sx-x0, sy-y0
        yy, xx = np.mgrid[y0:y1, x0:x1]; src = a[np.clip(yy+dy, 0, H-1), np.clip(np.where(xx+dx > W-1, 2*(W-1)-(xx+dx), xx+dx), 0, W-1)]
        if match: edge = np.concatenate([a[y0:y1, x0:x0+6].reshape(-1, 3), a[y0:y1, x1-6:x1].reshape(-1, 3), a[y0:y0+6, x0:x1].reshape(-1, 3), a[y1-6:y1, x0:x1].reshape(-1, 3)]); src = src+np.median(edge, 0)-np.median(src.reshape(-1, 3), 0)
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
