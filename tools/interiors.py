"""Render the indoor pictures and the 360 views. Skips pictures newer than the scripts that make them.  python tools/interiors.py"""
import photos as X
R=X.R; M=R/"media"
new=max((R/"blender"/f).stat().st_mtime for f in ("interior.py","indoors.py"))
def out(a):
    p,s,*o=a.split(); return M/(f"{p}-{s}.jpg" if s.startswith("pano") else f"{p}-in-{s}{'-'+'-'.join(o) if o else ''}.png")
if __name__=="__main__":
    for a in X.IN+[f"{p} pano{k}" for p in "URLS" for k in "12"]:
        o=out(a)
        if o.exists() and o.stat().st_mtime>new: print("have",o.name,flush=True); continue
        X.blend(["indoors.py",*a.split()])
    print("ALL DONE",flush=True)
