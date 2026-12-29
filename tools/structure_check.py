"""Rough strength check of the frame, tongue and slide rails.  python structure_check.py
Simple beam math with stated loads, to find weak spots early. It is NOT engineering approval: welds, fatigue, twisting and crash loads
need a licensed engineer before anyone builds or tows this."""
import json
from pathlib import Path
H=Path(__file__).resolve().parents[1]; P=json.loads((H/"plans/plans.json").read_text())["plans"]; W=json.loads((H/"plans/weights.json").read_text())
tube=lambda b,h,t:(b*h**3-(b-2*t)*(h-2*t)**3)/12/(h/2)       # section modulus, in^3
WELD=11000; BASE=35000; DYN=3.0      # 6061-T6: usual design range near welds about 11,000 psi, yield 35,000 to 40,000 away from them; 3x for potholes
R=[]
for p in P:
    w=W[p["id"]]; L=p["length"]; a0,a1=p["axles"]; load=w["loaded"]; per=load/L; fx=p["id"]=="R"
    S6=tube(4,6,.1875); S6h=tube(4,6,.25); back=a0-9; M=per*back**2/2/2         # each rail carries half, over the back axle hanger
    if not fx: M+=430*(back+20)/2*.5                                              # slide box parked near the back
    front=(L-a1-9); hitch=w["hitch"]; Mt=hitch*(p["tongue"]+10)/2                 # tongue, each side, at the front wall
    rows=[("Frame rail behind the axles, 6 x 4 x 3/16",M/S6),("Same rail, 6 x 4 x 1/4",M/S6h),("Tongue at the front wall, 4 x 4 x 1/4",Mt/tube(4,4,.25))]
    out=[(n,round(s),round(s*DYN),"OK" if s*DYN<WELD else "Needs an engineer: keep welds out of this spot, or go thicker" if s*DYN<BASE*.6 else "TOO WEAK") for n,s in rows]
    if not fx:
        X=54; Ms=(300+400)*X/2+220*X/2                                            # 2 people and bedding on the bed that hangs out, legs not set
        s=Ms/2/tube(2,3,.125); out.append(("Slide rail, 2 x 3 x 1/8, legs folded, two people in bed",round(s),round(s*1.5),"OK" if s*1.5<WELD else "Needs the legs down")); out.append(("Slide rail, legs down",round(s*.18),round(s*.27),"OK"))
    R.append(dict(id=p["id"],name=p["name"],checks=out)); print("==",p["name"]); [print(f"  {a}: {b:,} psi parked, {c:,} psi on rough road. {d}") for a,b,c,d in out]
(H/"plans/structure.json").write_text(json.dumps(R,indent=1))
