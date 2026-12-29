"""Turn the OpenFOAM wind-test results into pictures and numbers.

Run:  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python tools/wind/plot.py -- <work_dir> <out_dir>
For each case folder in <work_dir> it reads
  postProcessing/cuttingPlane/<last>/U_yNormal.raw   side slice through the middle
  postProcessing/cuttingPlane/<last>/U_zNormal.raw   top slice 1 m (39 in) off the road
  postProcessing/forceCoeffs1/0/coefficient.dat     drag history
and writes <out_dir>/wind-<case>-side.png, wind-<case>-top.png and results.json.
Colors: air speed. Dark blue = slow, dead air (drag); yellow = full 65 mph.
Uses Blender's own Python (it has numpy).
"""
import bpy, json, sys
import numpy as np
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = Path(args[0]), Path(args[1]); OUT.mkdir(parents=True, exist_ok=True)
U = 29.06
RES = 0.02                                    # meters per pixel
STOPS = np.array([[0.05, 0.03, 0.25], [0.10, 0.25, 0.60], [0.10, 0.60, 0.65], [0.55, 0.80, 0.35], [0.99, 0.90, 0.25]])

def cmap(v):
    v = np.clip(v, 0, 1) * (len(STOPS) - 1); i = np.minimum(v.astype(int), len(STOPS) - 2); f = (v - i)[:, None]
    return STOPS[i] * (1 - f) + STOPS[i + 1] * f

def last_dir(p):
    ds = sorted([d for d in p.iterdir() if d.is_dir()], key=lambda d: float(d.name)); return ds[-1]

def slice_image(raw, ax_h, ax_v, box, name):
    d = np.loadtxt(raw, comments="#")
    xyz, uvw = d[:, :3], d[:, 3:6]
    speed = np.linalg.norm(uvw, axis=1) / U
    h, v = xyz[:, ax_h], xyz[:, ax_v]
    (h0, h1), (v0, v1) = box
    nx, ny = int((h1 - h0) / RES), int((v1 - v0) / RES)
    ix = ((h - h0) / RES).astype(int); iy = ((v - v0) / RES).astype(int)
    ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    acc = np.zeros((ny, nx)); cnt = np.zeros((ny, nx))
    np.add.at(acc, (iy[ok], ix[ok]), speed[ok]); np.add.at(cnt, (iy[ok], ix[ok]), 1)
    have = cnt > 0
    for _ in range(12):                         # fill small gaps between sample points
        a2, c2 = acc.copy(), cnt.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a2 += np.roll(np.roll(acc, dy, 0), dx, 1) * (~have); c2 += np.roll(np.roll(cnt, dy, 0), dx, 1) * (~have)
        newly = (~have) & (c2 > 0)
        acc[newly], cnt[newly] = a2[newly], c2[newly]; have = cnt > 0
    val = np.where(have, acc / np.maximum(cnt, 1), 0)
    rgb = cmap(val.ravel()).reshape(ny, nx, 3)
    rgb[~have] = (0.15, 0.15, 0.16)            # the vehicle itself (no air there)
    img = bpy.data.images.new(name, nx, ny, alpha=False)
    px = np.concatenate([rgb, np.ones((ny, nx, 1))], axis=2).astype(np.float32)
    img.pixels = px.ravel()
    img.filepath_raw = str(OUT / f"{name}.png"); img.file_format = "PNG"; img.save()
    return float(np.mean(val[have] < 0.5))     # share of the picture that is slow air (wake)

results = {}
for case in sorted(d.name for d in WORK.iterdir() if (d / "postProcessing").exists()):
    c = WORK / case
    if not (c / "postProcessing" / "cuttingPlane").exists(): continue        # still running
    cp = last_dir(c / "postProcessing" / "cuttingPlane")
    side = slice_image(cp / "U_yNormal.raw", 0, 2, ((-1.5, 21.5), (0, 4.6)), f"wind-{case}-side")
    top = slice_image(cp / "U_zNormal.raw", 0, 1, ((-1.5, 21.5), (-2.0, 2.0)), f"wind-{case}-top")
    coef = list((c / "postProcessing" / "forceCoeffs1").rglob("coefficient.dat"))[0]
    rows = [l.split() for l in coef.read_text().splitlines() if l and not l.startswith("#")]
    cd = np.array([float(r[1]) for r in rows])          # column 1 = Cd
    tail = cd[-300:]
    cda = float(np.mean(tail))                         # Aref = 1 m2, so Cd = drag area in m2
    force_n = 0.5 * 1.2 * U * U * cda                  # air density 1.2 kg/m3
    results[case] = dict(drag_area_m2=round(cda, 3), wobble=round(float(np.std(tail)), 3),
                         drag_lb=round(force_n * 0.2248, 0), horsepower=round(force_n * U / 745.7, 1),
                         iterations=len(cd), side_slow_share=round(side, 3), top_slow_share=round(top, 3))
(OUT / "results.json").write_text(json.dumps(results, indent=2))
print(json.dumps(results, indent=2))
