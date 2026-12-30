"""Entry steps, seen from the end: one set of numbers for the 3D model and the cutaway drawing (the designer, 2026-12-29).
A normal RV double step: a steel frame bolts up under the floor and both steps hang from it on side links. Nothing touches the ground.
out = inches out from the wall (minus is inside the skirt), z = inches from the floor (the road is at -28).
Moves: the flush door drops and hangs down; pull and both steps swing out, the low one tucked UNDER the top one; then the low one drops down and out into place."""
import math
STB,STT=-14.4,-5.5                       # step door, bottom (hinge) and top: well clear of the entry door for both seals and lips
HANG=(.2,.6)                             # the door, hanging
Z1,Z2,TK=-9.5,-18.75,1                   # tops of the two steps: climbs of 9 1/4, 9 1/4 and 9 1/2 in
TOP=(1.2,10.2); LOW=(10.5,19.5)          # each step 9 in deep, ready to use
TUBE=(-5.5,-4); PLATE=(-5.8,-5.5)        # cross tubes welded to the frame rail; the step frame bolts up into them
VS,VD=(-6.23,-2.76),(4.57,-5.06)         # frame links: folded, ready
A=[(3.6,-11.1),(1.3,-11.1)]              # link pins on the top step, ready
P=[(a-VD[0],z-VD[1]) for a,z in A]       # their fixed pins on the bolted frame
WS,WD=(-7.055,1.163),(2.245,-6.787)      # links between the two steps: folded, ready
B=[(9.7,-11.7),(7.7,-10.3)]              # their pins on the top step, ready
RAIL1=[(10.25,-9.35),(10.25,-11.2),(9.9,-12.1),(9.3,-12.15),(.8,-11.7),(.6,-11.2),(.6,-10.2),(1.2,-9.35)]      # silver side rails, ready (like the Naturalpowev step the designer found: 440 lb, folds to 16 x 19 x 8 1/2 in)
RAIL2=[(19.55,-18.5),(19.55,-20.15),(12.2,-20.15),(11.2,-19.6),(9.3,-17.6),(9.3,-16.7),(10,-16.4),(10.8,-16.7),(12.7,-18.5)]
def _turn(a,b,t):      # always swings through the bottom, like a pendulum
    r=math.hypot(*a); u,v=math.atan2(a[1],a[0]),math.atan2(b[1],b[0])
    if u<0: u+=2*math.pi
    if v<u: v+=2*math.pi
    w=u+(v-u)*t; r=r+(math.hypot(*b)-r)*t; return r*math.cos(w),r*math.sin(w)
def pose(slide=1,swing=1):
    """how far each step has moved from its ready place, and where the link pins are"""
    v=_turn(VS,VD,slide); d1=(v[0]-VD[0],v[1]-VD[1]); w=_turn(WS,WD,swing); d2=(d1[0]+w[0]-WD[0],d1[1]+w[1]-WD[1])
    l1=[(p,(a[0]+d1[0],a[1]+d1[1])) for p,a in zip(P,A)]; l2=[((b[0]+d1[0],b[1]+d1[1]),(b[0]+WD[0]+d2[0],b[1]+WD[1]+d2[1])) for b in B]; return d1,d2,l1,l2
if __name__=="__main__":
    bad=0; low=9
    for sl,sw in [(t/200,0) for t in range(201)]+[(1,t/200) for t in range(201)]:
        d1,d2,l1,l2=pose(sl,sw); pts=[]
        for (a,b),z,d in ((TOP,Z1,d1),(LOW,Z2,d2)): pts+=[(a+(b-a)*k/40+d[0],z-TK+d[1]) for k in range(41)]
        for p,q in l1+l2: pts+=[(p[0]+(q[0]-p[0])*k/40,p[1]+(q[1]-p[1])*k/40-.42) for k in range(41)]
        for rl,d in ((RAIL1,d1),(RAIL2,d2)):
            for p,q in zip(rl,rl[1:]+rl[:1]): pts+=[(p[0]+(q[0]-p[0])*k/20+d[0],p[1]+(q[1]-p[1])*k/20+d[1]) for k in range(21)]
        for o,z in pts:
            if -.4<o<.1 and STT-.35>z: low=min(low,z)
            if (-.4<o<.1 and not STB+.35<z<STT+.3) or (HANG[0]-.05<o<HANG[1]+.15 and 2*STB-STT-.1<z<STB-.1): bad+=1; print("TOUCHES",sl,sw,round(o,2),round(z,2)) if bad<8 else 0
    d1,d2,_,_=pose(0,0); print("touches" if bad else "clear all the way; lowest through the opening",round(low,2),"lip",STB+.35)
    print("folded: top",[round(q+d1[0],2) for q in TOP],round(Z1+d1[1],2),"low",[round(q+d2[0],2) for q in LOW],round(Z2+d2[1],2),"deepest pin",round(min(q[0] for l in pose(0,0)[2:] for s in l for q in s),2))
