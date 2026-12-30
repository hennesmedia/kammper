"""Cutaway of the entry steps from the end, to scale, from blender/steps_geo.py: python tools/steps_cutaway.py OUT.html"""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"blender")); import steps_geo as G
S=16.5; W=640; H=760; X=lambda o:275+o*S; Y=lambda z:120-z*S
def R(o0,o1,z0,z1,f,s="#333",e=""): return f'<rect x="{X(o0):.1f}" y="{Y(z1):.1f}" width="{(o1-o0)*S:.1f}" height="{(z1-z0)*S:.1f}" fill="{f}" stroke="{s}" stroke-width="1.5" {e}/>'
def T(o,z,t,to=None,a="start",fr=None):
    l="" if not to else   f'<line x1="{X(fr[0] if fr else o)-7:.1f}" y1="{Y(fr[1] if fr else z)-5:.1f}" x2="{X(to[0]):.1f}" y2="{Y(to[1]):.1f}" stroke="#c2410c" stroke-width="1.5"/><circle cx="{X(to[0]):.1f}" cy="{Y(to[1]):.1f}" r="3" fill="#c2410c"/>'
    return l+"".join(f'<text x="{X(o):.1f}" y="{Y(z)+i*19:.1f}" text-anchor="{a}">{q}</text>' for i,q in enumerate(t.split("|")))
def L(p,q): return f'<line x1="{X(p[0]):.1f}" y1="{Y(p[1]):.1f}" x2="{X(q[0]):.1f}" y2="{Y(q[1]):.1f}" stroke="#444" stroke-width="13" stroke-linecap="round"/><circle cx="{X(p[0]):.1f}" cy="{Y(p[1]):.1f}" r="3.5" fill="#fff"/><circle cx="{X(q[0]):.1f}" cy="{Y(q[1]):.1f}" r="3.5" fill="#fff"/>'
def panel(title,door,sl,sw,notes):
    d1,d2,l1,l2=G.pose(sl,sw); s=f'<rect x="0" y="{Y(-28)}" width="{W}" height="60" fill="#d6d0c4"/>'
    s+=R(-17,-.05,-4,0,"#e7d9bd")+R(-.05,.35,-.35,5.5,"#eee")+R(-.35,.05,G.STT,-.4,"#6b7075")+R(-.35,.05,-15,G.STB,"#6b7075")      # floor, entry door, skirt above and below the opening
    s+=f'<path d="M{X(.05)} {Y(-15)} L{X(-1.5)} {Y(-18)} L{X(-17)} {Y(-18)} L{X(-17)} {Y(-17.6)} L{X(-1.3)} {Y(-17.6)} L{X(-.35)} {Y(-15)} Z" fill="#6b7075"/>'
    s+=R(-17,-16,-10,-4,"#9aa3ab")+R(-16,-.6,*G.TUBE,"#9aa3ab")+R(-11,-.5,*G.PLATE,"#444")+"".join(R(o-.22,o+.22,-6.2,-3.9,"#c2410c","none")+R(o-.5,o+.5,-6.25,-5.8,"#c2410c","none") for o in (-9.8,-6.6,-1.6))
    s+=(R(-.35,.05,G.STB+.1,G.STT,"#6b7075") if not door else R(*G.HANG,2*G.STB-G.STT-.1,G.STB-.1,"#6b7075"))
    pg=lambda rl,d,f: '<polygon points="'+" ".join(f"{X(o+d[0]):.1f},{Y(z+d[1]):.1f}" for o,z in rl)+f'" fill="{f}" stroke="#333" stroke-width="1.5"/>'
    s+=pg(G.RAIL2,d2,"#b4babf")+pg(G.RAIL1,d1,"#c6ccd1")
    s+="".join(L(p,q) for p,q in l1+l2)
    for (a,b),z,d in ((G.TOP,G.Z1,d1),(G.LOW,G.Z2,d2)): s+=R(b+d[0]-.25,b+d[0],z-1+d[1],z+d[1],"#ea7a2f","none")
    return f'<figure><h2>{title}</h2><svg viewBox="0 0 {W} 655">{s}{notes}</svg></figure>'
h=panel("1. Folded, door shut",0,0,0,T(2,-3,"Room for both|seals and lips",(.1,-3.2))+T(2,-9.4,"Flush door,|seal all around",(.1,-10))+T(-15,-20.7,"The low step sits under the top step,|flat, in the space behind the skirt",(-6,-9.2),fr=(-7,-19.2))+T(-15.8,1,"Floor"))
h+=panel("2. Door hangs, pull the steps out",1,.62,0,T(4,-19,"Door hangs|straight down",(.4,-20))+T(9,-6,"Pull",(6.5,-9)))
h+=panel("3. The low step drops down",1,1,.45,T(10.5,-7,"It swings down and|out from under the top",(7,-13)))
h+=panel("4. Ready",1,1,1,T(7,-3.6,"Side arms hold the|top step",(1.8,-8.6))+T(-15.8,2,"Bolts go up into steel cross tubes,|and the tubes are welded to the frame",(-7.2,-4.6),fr=(-6,.9))+T(-14.8,-12.4,"Trailer|frame rail",(-16.3,-8))+T(6,-23.8,"9 1/4 in up from the ground,|then 9 1/4, then 9 1/2",(14.5,-20.3),fr=(13,-22.6))+T(-15.8,-24.3,"Nothing touches|the ground"))
Path(sys.argv[1]).write_text(f'<!doctype html><meta charset="utf8"><title>How the steps fold</title><style>body{{margin:0;padding:28px;background:#faf8f4;font-family:Segoe UI,sans-serif;color:#222;width:1400px}}main{{display:grid;grid-template-columns:1fr 1fr;gap:26px}}figure{{margin:0;background:#fff;border:1px solid #ddd}}h2{{font-size:24px;margin:14px 18px 0}}svg{{display:block;width:100%}}text{{font-size:16px;fill:#222}}</style><main>{h}</main>',encoding="utf8")
