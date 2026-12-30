"""Take out what the painter invents under the camper (second jack, wires, extra steps). python tools/cleanup.py <name> <seed> [cleanup seed]
Only the ground right under the camper is painted again; the camper, the people and the rest stay. Reads media/snap/tries/<name>-<seed>.png, writes <name>-<seed>-clean.png and the big one."""
import sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent)); import photo as P, photos as X, snapshots as Z
T, B = Z.T, Z.B


def band(n, W, H):
    """White = ground under the camper that may be painted again."""
    a = Image.open(B / f"{n}-mask.png").split()[-1].resize((W, H), Image.LANCZOS)
    keep = np.asarray(Image.open(Z.masks(n)[1]).split()[-1].resize((W, H), Image.LANCZOS).filter(ImageFilter.MaxFilter(3))) > 60
    m = np.asarray(a) > 128; thick = np.asarray(a.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15))) > 128
    low = np.where(m.any(1))[0].max(); z = np.zeros((H, W), bool)
    for x in np.where(thick.any(0))[0]:
        y = np.where(thick[:, x])[0].max(); z[max(0, y - 2):min(H, low + int(.012 * H)), x] = True
    z = np.asarray(Image.fromarray((z * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
    return z & ~keep


def clean(n, seed, cs=11):
    t = time.time(); src = T / f"{n}-{seed}.png"; im = Image.open(src).convert("RGB"); W, H = im.size
    z = band(n, W, H); hold = Image.new("RGBA", (W, H)); hold.putalpha(Image.fromarray(((~z) * 255).astype(np.uint8))); mp = T / f"{n}-hold.png"; hold.save(mp)
    k0, e0 = P.KEEP, P.ERODE; P.KEEP, P.ERODE = "", 1
    out = P.paint(src, "Remove the extra black jack, the posts, the loose wires, the cables and the extra step from the ground under the white trailer. Under the trailer and its hitch there is only plain flat ground, the same as the ground around it, in soft shadow. "
                  "Keep the trailer's own wheels, its thin folding jacks and the one tongue jack. Change nothing else.", cs, True, W, H, mp, 0).resize((W, H)); P.KEEP, P.ERODE = k0, e0
    s = np.asarray(Image.fromarray((z * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)[..., None] / 255
    a, b = (np.asarray(q).astype(np.float32) for q in (im, out)); c = Image.fromarray((a + (b - a) * s + .5).clip(0, 255).astype(np.uint8)); c.save(T / f"{n}-{seed}-clean.png")
    o = T / f"{n}-{seed}-clean-big.png"; X.big(T / f"{n}-{seed}-clean.png", o, 1440 if H > W else 2560); Z.phone(Image.open(o).convert("RGB"), *Z.CFG[n]["phone"]).save(o); print("clean", n, seed, round(time.time() - t), "s", o, flush=True)


if __name__ == "__main__":
    clean(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 11)
