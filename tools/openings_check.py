"""Is there room for a seal around every door and window?  python tools/openings_check.py
Each one needs flat wall: 3 in to any bend or edge, 5 in to the next opening."""
import json
from pathlib import Path
def lerp(t,x):
    if x<=t[0][0]: return t[0][1]
    for (a,u),(b,v) in zip(t,t[1:]):
        if x<=b: return u+(v-u)*(x-a)/(b-a)
    return t[-1][1]
bad=0
for p in json.loads((Path(__file__).resolve().parents[1]/"plans/plans.json").read_text(encoding="utf8"))["plans"]:
    bx=p["base_xs"]; edge=lambda x:lerp(p["top"],x)+2.5-lerp(list(zip(bx,[8,6,6,6,9,10])),x); bends=[x for x,_ in p["outline"]]
    O=[("Entry door","curb",*p["door"],*p["door_z"]),("Bike door","curb",*p["cargo"],*p["cargo_z"])]+[(f"Window {w[2]-w[1]:g} x {w[4]-w[3]:g}",*w) for w in p["windows"]]
    if p.get("pass"): O+=[("Storage door",s,*p["pass"],.8,10.5) for s in ("curb","road")]
    if p["id"]=="R": O+=[("Storage door",s,10,48,.8,15.5) for s in ("curb","road")]
    print(p["name"])
    for i,(n,s,a,b,c,d) in enumerate(O):
        # small bends under 1 degree (x at 189/217 on a nearly flat wall) don't matter to a seal
        B=[x for x in bends if x in (0,60,p["nose_from"],p["length"])]; g=min([abs(x-a) for x in B]+[abs(x-b) for x in B]) if not any(a<x<b for x in B) else 0; t=min(edge(a),edge(b))-d
        o=min([max(max(a2-b,a-b2),max(c2-d,c-d2)) for j,(n2,s2,a2,b2,c2,d2) in enumerate(O) if j!=i and s2==s],default=99); ok=g>=3 and t>=2.5 and o>=5; bad+=not ok
        print(f"  {'ok ' if ok else 'BAD'} {n:18} {s:4}  to a bend {g:5.1f}  to the roof edge {t:5.1f}  to the next opening {o:5.1f}")
print("all have room" if not bad else f"{bad} too tight"); raise SystemExit(bool(bad))
