"""Put a side graphic on a finished photo without painting it again (the designer, 2026-12-30: keep the same photos).
The camper is rendered twice from the same camera, plain and with the graphic. The difference between the two is laid onto the photo, so people, ground, light and grain stay.
python tools/add_graphic.py [name ...]    reads media/final/plain/<name>.png, writes media/final/<name>.png"""
import sys, os, shutil, subprocess; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, photos as X; from PIL import Image, ImageFilter
PUT = {"U-lakepines": "pines", "R-lake": "sunset", "L-liveoak": "topo", "S-parkway": "compass"}
G, F = X.B/"graphic", X.R/"media/final"; (F/"plain").mkdir(exist_ok=True); G.mkdir(exist_ok=True)
def render(n, g, tag):
    s, a, *_ = X.J[n]; env = {k: v for k, v in os.environ.items() if k != "KAM_GRAPHIC"} | {"KAM_GPU": os.environ.get("KAM_GPU", "3060"), "KAM_GLOSS": "1"} | ({"KAM_GRAPHIC": g} if g else {})
    r = subprocess.run([X.BL, "-b", "--factory-startup", "--python", s, "--", *a.split(), f"out=base/graphic/{n}-{tag}", "mask"], cwd=X.R/"blender", capture_output=True, text=True, errors="replace", env=env)
    if "DONE" not in r.stdout: sys.exit((r.stdout+r.stderr)[-1500:])
def fit(p, W, H):      # same crop as the painter: fill the frame, cut evenly top and bottom
    im = Image.open(p); k = W/im.width; im = im.resize((W, round(im.height*k)), Image.LANCZOS); t = (im.height-H)//2; return im.crop((0, t, W, t+H))
def go(n):
    g = PUT[n]
    if not (F/f"plain/{n}.png").exists(): shutil.copy2(F/f"{n}.png", F/f"plain/{n}.png")
    for tag, q in (("plain", None), (g, g)):
        if not (G/f"{n}-{tag}.png").exists(): render(n, q, tag)
    a = np.asarray(Image.open(F/f"plain/{n}.png").convert("RGB")).astype(np.float32)/255; H, W = a.shape[:2]
    rd = lambda t: np.asarray(fit(G/f"{n}-{t}.png", W, H).convert("RGB").filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255
    p, q = rd("plain"), rd(g); d = np.abs(p-q).max(2); w = np.clip((d-.02)/.04, 0, 1); w = np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))).astype(np.float32)[..., None]/255
    r = np.clip((q+.01)/(p+.01), 0, 1.3); o = a*(1-w)+a*r*w; o += np.random.default_rng(5).normal(0, .008, (H, W, 1))*w      # a little grain, dark vinyl has it too
    Image.fromarray((o.clip(0, 1)*255+.5).astype(np.uint8)).save(F/f"{n}.png"); print("ok", n, g, flush=True)
if __name__ == "__main__":
    for n in sys.argv[1:] or PUT: go(n)
