"""Smoke-line film from the wind test: python -X utf8 tools/wind/flow.py <case folder> <out.mp4> <still.png> <camper.png> [top]
camper.png comes from blender/windview.py: the real camper and the tested SUV, drawn flat. Add top for the slice seen from above.
Lets thousands of dots ride the tested air speeds in the slice (needs numpy, scipy, pillow, ffmpeg). Same colors as the pictures."""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw
C, OUT, STILL, SPRITE = Path(sys.argv[1]), *sys.argv[2:5]; TOP = "top" in sys.argv[5:]; V = 1 if TOP else 2
d = sorted((C / "postProcessing/cuttingPlane").iterdir(), key=lambda p: float(p.name))[-1]; a = np.loadtxt(d / ("U_zNormal.raw" if TOP else "U_yNormal.raw"), comments="#")
X0, X1, Z1 = -1.5, 19.0, 4.4 if TOP else 4.9
if TOP: a[:, 1] = Z1 / 2 - a[:, 1]; a[:, 4] *= -1      # up in the picture is the door side
W, HH = 1920, round(1920 * Z1 / (X1 - X0) / 2) * 2; S = W / (X1 - X0); g = 4; nx, nz = W // g, HH // g
q = a[(a[:, 0] > X0 - .5) & (a[:, 0] < X1 + .5) & (a[:, V] < Z1 + .5) & (a[:, V] > -.5)]; gx, gz = np.meshgrid(X0 + (np.arange(nx) + .5) * g / S, (np.arange(nz) + .5) * g / S)
ux, uz = (griddata(q[:, [0, V]], q[:, 3 + k], (gx, gz), "linear", 0) for k in (0, V)); sp = np.hypot(ux, uz) / 29.06
# the vehicles, straight from the tested shape
raw = (C / "constant/triSurface/vehicle.stl").read_bytes(); t = np.frombuffer(raw[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3, 3)
big = Image.new("L", (W * 2, HH * 2)); dr = ImageDraw.Draw(big)
if TOP: t = t[t[:, :, 2].max(1) > .7]      # the tongue is below this slice
for v in t: dr.polygon([((p[0] - X0) * S * 2, (Z1 / 2 - p[1] if TOP else p[2]) * S * 2) for p in v], fill=255)
solid = np.asarray(big.resize((nx, nz), Image.BOX)) > 140
ST = np.array([[.16, .30, .62], [.10, .52, .78], [.20, .72, .72], [.72, .86, .62], [1, .95, .72]])
def col(v):
    v = np.clip(v, 0, 1) * 4; i = np.minimum(v.astype(int), 3); f = (v - i)[..., None]; return ST[i] * (1 - f) + ST[i + 1] * f
up = lambda m, k=Image.BICUBIC: np.asarray(Image.fromarray(m.astype(np.float32)).resize((W, HH), k))
sprite = np.asarray(Image.open(SPRITE).convert("RGBa").resize((W, HH), Image.LANCZOS))[::-1] / 255; mask = sprite[..., 3:]; bg = np.array([.106, .165, .192])
base = bg + col(gaussian_filter(up(sp), 5)) * (.10 + .16 * (1 - np.clip(up(sp), 0, 1)))[..., None]
rng = np.random.default_rng(3); N = 2400; DT = 1 / 330; F = 168; SUB = 3
def seed(n, edge): x = np.full(n, X0) - rng.random(n) * .6 if edge else X0 + rng.random(n) * (X1 - X0); return x, rng.random(n) ** (1 if TOP else 1.05) * Z1
x, z = seed(N, False); age = rng.integers(0, 400, N)
def vel(x, z):
    i = np.clip(((x - X0) * S / g).astype(int), 0, nx - 1); j = np.clip((z * S / g).astype(int), 0, nz - 1); return ux[j, i], uz[j, i], sp[j, i], solid[j, i]
trail = np.zeros((HH, W, 3), np.float32); P = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in range(-60, F):
    trail *= .925
    for _ in range(SUB * 4):
        u, w, s, b = vel(x, z); x = x + u * DT / 4; z = z + w * DT / 4 + rng.normal(0, .0016, N) * (1 - np.clip(s, 0, 1)) * 2; z = z if TOP else np.maximum(z, .01); age += 1
        dead = b | (x > X1) | (z > Z1) | (z < 0) | (age > 2600) | ((s < .02) & (x > X0)); k = dead.sum()
        if k:
            e = rng.random(k) < .75; a1, b1 = seed(k, True); a2, b2 = seed(k, False); x[dead] = np.where(e, a1, a2); z[dead] = np.where(e, b1, b2); age[dead] = 0
        i = ((x - X0) * S).astype(int); j = (z * S).astype(int); v = (i >= 0) & (i < W - 1) & (j >= 0) & (j < HH - 1); c = col(s[v]) * .30
        for di, dj, m in ((0, 0, 1), (1, 0, .6), (0, 1, .6)): np.maximum.at(trail, (j[v] + dj, i[v] + di), c * m * 3)
    if f < 0: continue
    im = base + trail * (1 - base * .5); im = im * (1 - mask) + sprite[..., :3]; im = (np.clip(im[::-1], 0, 1) * 255).astype(np.uint8); P.stdin.write(im.tobytes())
    if STILL and f == F // 2: Image.fromarray(im).save(STILL)
P.stdin.close(); P.wait(); print("DONE", OUT)
