"""Shared builder: puts a camper into the open Blender scene.  import kam; kam.outside("U"); kam.inside("U","empty",cut=60)"""
import bpy,json
from pathlib import Path
H=Path(__file__).resolve().parent; PLANS={p["id"]:p for p in json.loads((H.parent/"plans/plans.json").read_text())["plans"]}; IN=.0254
def _run(f,**g):
    sc=bpy.context.scene; old=set(sc.objects); g.update(__name__="kam_"+f,__file__=str(H/f)); exec(compile((H/f).read_text(encoding="utf8"),f,"exec"),g); g["new"]=[o for o in sc.objects if o not in old]; return g
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def outside(i,*a): return _run("exterior.py",P=PLANS[i],PID="R" if i=="R" else "T",A=list(a))
def inside(i,mode="empty",cut=60): return _run("interior.py",P=PLANS[i],PID="R" if i=="R" else "T",MODE=mode,ELL=i in "LS",ELL2=i=="S",CUT=cut)
def gpu(samples=160,w=1920,h=1080):
    sc=bpy.context.scene; sc.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
    G_=__import__("os").environ.get("KAM_GPU","4070")      # which card
    for d in pr.devices: d.use=d.type=="OPTIX" and G_ in d.name
    if not any(d.use for d in pr.devices):
        for d in pr.devices: d.use=True
    c=sc.cycles; c.device="GPU"; c.samples=samples; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.use_persistent_data=True
    sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; return sc

