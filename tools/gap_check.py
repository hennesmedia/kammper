"""Room between doors: lists every door, hatch and window frame on the outside, and any two closer than 3 in (1 1/2 in each for seal and lip; the designer, 2026-12-29).
blender -b --factory-startup --python tools/gap_check.py -- R|U|L|S"""
import sys,re
from pathlib import Path
R=Path("C:/RenderJobs/3D_design/camper/kammper"); pid=sys.argv[sys.argv.index("--")+1]
sys.argv=["blender","--",pid,"none"]
src=(R/"blender/exterior.py").read_text(encoding="utf8"); D=[]
def rec(side,x0,x1,z0,z1,m):
    ln=sys._getframe(2).f_lineno; D.append((side,x0,x1,z0,z1,m,ln))
src=src.replace('    q_=off; off=off*.2','    REC(side,x0,x1,z0,z1,m); q_=off; off=off*.2',1).replace('    if 0<off<=.6: off*=.2','    REC(side,x0,x1,z0,z1,m)\n    if 0<off<=.6: off*=.2',1)
sys.path.insert(0,str(R/"blender")); import kam
kam.clear(); G={"bpy":__import__("bpy"),"__file__":str(R/"blender/exterior.py"),"__name__":"x","REC":rec,"P":kam.PLANS[pid],"PID":"R" if pid=="R" else "T","A":[]}
try: exec(compile(src,"ext","exec"),G)
except SystemExit: pass
except Exception as e: print("STOP",repr(e))
fr=sorted({(s,round(a,1),round(b,1),round(c,1),round(d,1)) for s,a,b,c,d,m,l in D if m=="blk" and b-a>3 and d-c>2.5})
fr=[p for p in fr if not any(q!=p and q[0]==p[0] and q[1]<=p[1]+.01 and q[2]>=p[2]-.01 and q[3]<=p[3]+.01 and q[4]>=p[4]-.01 for q in fr)]
for p in fr: print("DOOR",pid,p)
for i,p in enumerate(fr):
    for q in fr[i+1:]:
        if p[0]==q[0]:
            dx=max(q[1]-p[2],p[1]-q[2]); dz=max(q[3]-p[4],p[3]-q[4]); g=max(dx,dz)
            if g<2.99: print("CLOSE",pid,round(g,2),p,q)

print("GAPS",pid,"done",len(fr),"frames")
