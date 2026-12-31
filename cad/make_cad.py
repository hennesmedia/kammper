"""STEP models from plans.json and systems.json.  python make_cad.py   (needs build123d)
Writes step/kammper-<model>.step (inches, x from the back, y from the door side, z from the floor). Every panel, tank, pipe and cabinet is its own named part."""
import json,math,sys
from pathlib import Path
from build123d import *
H=Path(__file__).resolve().parent; PL=json.loads((H.parent/"plans/plans.json").read_text())["plans"]; SY=json.loads((H.parent/"plans/systems.json").read_text())
COL=dict(shell=(.85,.86,.86),skirt=(.12,.13,.14),frame=(.55,.57,.6),fresh=(.1,.35,.9),hot=(.9,.15,.1),gray=(.5,.52,.55),black=(.1,.1,.1),gas=(.95,.75,.1),elec=(.95,.45,.05),ac=(.4,.75,.85),drain=(.4,.75,.85),heat=(.85,.35,.2),wood=(.78,.6,.4),soft=(.3,.34,.36),glass=(.2,.3,.35),tire=(.05,.05,.05),steel=(.65,.66,.68))
lerp=lambda t,x:t[0][1] if x<=t[0][0] else next((u+(v-u)*(x-a)/(b-a) for (a,u),(b,v) in zip(t,t[1:]) if x<=b),t[-1][1])
def poly(pts,faces):
    f=[]
    for q in faces:
        for k in range(1,len(q)-1):
            a,b,c=(Vector(*pts[i]) for i in (q[0],q[k],q[k+1]))
            if (b-a).cross(c-a).length>1e-6: f.append(Face(Wire(Polyline(a,b,c,close=True).edges())))
    s=Solid(Shell(f)); 
    return s if s.volume>0 else Solid(Shell(f)).fix()
def box(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(abs(x1-x0),abs(y1-y0),abs(z1-z0))
def make(p):
    out=[]; L=p["length"]; xs=[a for a,_ in p["outline"]]; half=lambda x:lerp(p["outline"],x); top=lambda x:lerp(p["top"],x)+2.5; bx=p["base_xs"]; bot=lambda x:lerp(list(zip(bx,[-10,-18,-18,-18,-7,3])),x); ch=lambda x:lerp(list(zip(bx,[8,6,6,6,9,10])),x)
    def add(n,s,c):
        s.label=n; s.color=Color(*COL[c]); out.append(s)
    def ring(x,t):       # outside skin, or the inside face when t is the panel thickness
        h,b,z,c=half(x)-t,bot(x),top(x)-t,ch(x); s=[(h,4.4),(h,z-c+t*.4),(h-c*1.3+t*.4,z)]; return [(x,48-y,q) for y,q in s]+[(x,48+y,q) for y,q in s[::-1]]
    names=["wall","corner panel","roof panel","corner panel","wall"]; side=["door side","door side","","road side","road side"]; T=p["panel"]["walls"]; cuts=[]
    fx=p["id"]=="R"; W=p["windows"]
    D=[("Entry door",*p["door"],*p["door_z"]),("Bike door",*p["cargo"],*p["cargo_z"])]
    for s_,a,b,c,d in W: cuts.append((box(a,b,*((-2,8) if s_=="curb" else (88,98)),c,d),s_))
    for n,a,b,c,d in D: cuts.append((box(a,b,-2,8,c,d),"curb"))
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        o0,o1,i0,i1=ring(a,0),ring(b,0),ring(a,T),ring(b,T)
        for j in range(5):
            v=[o0[j],o0[j+1],o1[j+1],o1[j],i0[j],i0[j+1],i1[j+1],i1[j]]
            s=poly(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
            if j in (0,4):
                for c,sd in cuts:
                    if (sd=="curb")==(j==0):
                        r=s-c
                        if isinstance(r,(list,ShapeList)): r=Compound(children=list(r))
                        s=r
            add(f"{names[j]} {i+1} {side[j]}".strip().capitalize(),s,"shell")
        for sd in (-1,1):
            if bot(b)+2>=4.4 or bot(a)+2>=4.4: continue
            y=lambda x,t:48+sd*(half(x)-t); v=[(a,y(a,0),bot(a)+2),(b,y(b,0),bot(b)+2),(b,y(b,0),4.4),(a,y(a,0),4.4)]; v+=[(q[0],q[1]-sd*T,q[2]) for q in v]
            if a>=min(p["axles"])-20 and b<=max(p["axles"])+20: pass
            s=poly(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]); s=s-box(min(p["axles"])-14.7,max(p["axles"])+14.7,-2,98,-30,p["tire_panel_z"][1]); add(f"Skirt {i+1} {'door' if sd<0 else 'road'} side",s if not isinstance(s,(list,ShapeList)) else Compound(children=list(s)),"skirt")
    fl=Face(Wire(Polyline(*[(x,48-half(x)+T,0) for x in xs],*[(x,48+half(x)-T,0) for x in xs[::-1]],close=True).edges())); add("Floor panel, 2 in honeycomb",extrude(fl,-p["panel"]["floor"]),"shell")
    rw=p["rear_window"]; r0=ring(0,T); rear=extrude(Face(Wire(Polyline(*[(0,q[1],q[2]) for q in r0],(0,r0[-1][1],bot(0)+2),(0,r0[0][1],bot(0)+2),close=True).edges())),amount=T,dir=(1,0,0))
    if not fx:
        q=p["slide"]; rear=rear-box(-2,4,q["y"][0]-.6,q["y"][1]+.6,12,q["top"]+.6); X0,X1=q["x"]; Y0,Y1=q["y"]; u=q["under"]; t=q["wall"]
        for n,b in (("Slide floor",(X0,X1,Y0,Y1,u-1.5,u)),("Slide roof",(X0,X1,Y0,Y1,q["top"]-t,q["top"])),("Slide side, door side",(X0,X1,Y0,Y0+t,u,q["top"]-t)),("Slide side, road side",(X0,X1,Y1-t,Y1,u,q["top"]-t)),("Slide back",(X0,X0+t,Y0+t,Y1-t,u,q["top"]-t))): add(n,box(*b)-box(X0-2,X0+t+2,*rw) if n=="Slide back" else box(*b),"shell")
        o=p["over_slide"]; a0,a1=o["x"]; w_=half(a1)-T-.3; add("Cabinets over the slide-out",poly([(a0,48-w_,o["z"]),(a1,48-w_,o["z"]),(a1,48+w_,o["z"]),(a0,48+w_,o["z"]),(a0,48-w_,top(a0)-3),(a1,48-w_,top(a1)-3),(a1,48+w_,top(a1)-3),(a0,48+w_,top(a0)-3)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),"wood")
        add("Queen mattress, 60 x 80",box(X0+t+.3,min(X0+t+80.3,X1),Y0+t+.5,Y1-t-.5,u,u+8),"soft")
    if fx: rear=rear-box(-2,4,*rw)
    x_=0 if fx else p["slide"]["x"][0]; add(f"Rear window, tempered, {rw[1]-rw[0]:g} x {rw[3]-rw[2]:g}",box(x_+.3,x_+.6,*rw),"glass")
    add("Rear wall",rear,"shell")
    for n,a,b,c,d in D: add(n,box(a+.25,b-.25,48-half(a),48-half(a)+T,c+.25,d-.25),"shell")
    for k,(s_,a,b,c,d) in enumerate(W): y=(48-half((a+b)/2)+.3) if s_=="curb" else (48+half((a+b)/2)-.6); add(f"Window {k+1}, tempered, {b-a:g} x {d-c:g}",box(a,b,y,y+.3,c,d),"glass")
    # furniture, simple solids
    for i in p["items"]:
        x0,x1=i["x"]; y0,y1=i["y"]; k=i["k"]; hw=dict(galley=(3,36),tall=(0,74),table=(28,29.2),sofa=(0,17),bench=(0,18),ubench=(0,17),bed=(0,24)).get(k)
        if k=="bed": add("Queen bed base with storage",box(x0,x1,y0+5,y1-5,0,16),"wood"); add("Queen mattress, 60 x 80",box(x0,x1,8,88,16,24),"soft")
        elif k=="bunks":
            add("Top bunk board",box(x0,x1,y0,y1,35,37),"wood"); add("Top bunk mattress",box(x0+1,x1-1,y0,y1,37,44),"soft"); add("Guard rail",box(x0-.2,x0+.8,y0,p["ladder_y"]-1,37,p["rail_top"]),"wood"); add("Guard rail 2",box(x0-.2,x0+.8,p["ladder_y"]+15,y1,37,p["rail_top"]),"wood"); add("Bottom bunk board, flips up",box(x0,x1,y0,y1,6.5,8),"wood")
        elif k in ("wc","shower"):
            for n,b in (("back wall",(x0,x0+1,y0,y1,0,74)),("front wall",(x1-1,x1,y0,y1,0,74))): add(f"{'Toilet room' if k=='wc' else 'Shower'} {n}",box(*b),"wood")
            if k=="shower": add("Shower pan",box(x0+1,x1-1,y0,y1,0,3.6),"steel")
        elif k=="galley":
            add("Kitchen cabinet",box(x0,x1,y0+1,y1,3,34.5)-box(x0+.7,x1-.7,y0-1,y1-.5,3.7,33.8),"wood"); add("Kitchen counter",box(x0,x1,y0,y1,34.5,36),"steel"); add("Overhead cabinet",box(x0,x1,78,90,58.5,75)-box(x0+.6,x1-.6,77,89.5,59.1,74.4),"wood")
        elif k in ("fridge","pass"): pass
        elif hw: add(f"{i.get('label',k)}".capitalize(),box(x0,x1,y0,y1,*hw),"soft" if k in ("sofa","bench","ubench") else "wood")
    # every tank, box and pipe from the systems check
    CM=dict(cover="wood",hose="black",cord="elec",vent="gray",chain="steel",hitch="steel",handle="steel",axle="frame",jack="frame",guard="steel",rail="frame",appl="steel",bath="steel",well="shell",tire="tire",steel="steel")
    for n,q in SY[p["id"]]["boxes"].items():
        if q["g"] in ("slide","sofa"): continue
        x0,x1,y0,y1,z0,z1=q["q"]
        if q["g"]=="tire" and "Spare" not in n: s=Pos((x0+x1)/2,(y0+y1)/2,-14)*Rot(90,0,0)*Cylinder(14,abs(y1-y0))-Pos((x0+x1)/2,(y0+y1)/2,-14)*Rot(90,0,0)*Cylinder(7.5,abs(y1-y0)+1)
        elif q["g"]=="tire": s=Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Cylinder(14,z1-z0)
        elif "Propane" in n: s=Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Cylinder((x1-x0)/2,z1-z0)
        elif n.startswith("Frame rail"): s=box(x0,x1,y0,y1,z0,z1)-box(x0-1,x1+1,y0+.25,y1-.25,z0+.25,z1-.25)
        elif "sloped front" in n: s=box(x0,x1,y0,y1,z0,z1)-Pos(x0,(y0+y1)/2,z0)*Rot(0,-math.degrees(math.atan2(z1-z0,x1-x0)),0)*box(-20,40,-20,20,0,20)-Pos(x0,(y0+y1)/2,z0-.65)*Rot(0,-math.degrees(math.atan2(z1-z0,x1-x0)),0)*box(-20,40,-(y1-y0)/2+.5,(y1-y0)/2-.5,-20,0)
        elif q["g"]=="well": s=box(x0,x1,y0,y1,z0,z1)-box(x0+.5,x1-.5,y0+(.5 if y0<48 else -1),y1-(.5 if y0>48 else -1),z0-1,z1-.5)
        else: s=box(*q["q"])
        add(n,s,CM.get(q["g"],q["g"]))
    for n,q in SY[p["id"]]["pipes"].items():
        pts=[Vector(*v) for v in q["p"]]; r=q["r"]; pcs=[]
        for a,b in zip(pts,pts[1:]):
            d=b-a
            if d.length>.05: pcs.append(Plane(origin=(a+b)/2,z_dir=d)*Cylinder(r,d.length))
        pcs+=[Pos(*v)*Sphere(r) for v in pts[1:-1]]; add("Pipe: "+n if q["g"]!="elec" else "Wire: "+n,Compound(children=pcs),q["g"] if q["g"] in COL else "frame")
    # A-frame tongue
    hx=L+p["tongue"]
    for sd in (-1,1): add(f"Tongue rail {'door' if sd<0 else 'road'} side",extrude(Face(Wire(Polyline((L-10,48+sd*28,-10),(L-10,48+sd*24,-10),(hx-4,48+sd*-1,-10),(hx-4,48+sd*3,-10),close=True).edges())),4,dir=(0,0,1)),"frame")
    f0=ring(L,T); add("Front wall",extrude(Face(Wire(Polyline(*[(L,q[1],q[2]) for q in f0],(L,f0[-1][1],0),(L,f0[0][1],0),close=True).edges())),amount=T,dir=(-1,0,0))-Pos(L,0,0)*Pos(0,57,14)*Box(6,28,14),"shell")
    cv=[(L+.1,48-34.4),(L+22,48-31.6),(L+27,33.3),(L+27,62.7),(L+22,48+31.6),(L+.1,48+34.4)]; o=[(x,y,-11) for x,y in cv]+[(x-(x-L)*.25,48+(y-48)*.92,20.5-(x-L)*.12) for x,y in cv]
    sk=lambda k:[(L+.1+(x-L)*k,48+(y-48)*k,z*k) for x,y,z in o]; F6=[tuple(range(6))[::-1],tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]
    add("Front cover, gas bay and AC bay",poly(o,F6)-poly(sk(.965),F6)-box(L-1,L+.6,17,79,-10,18),"shell")
    add("Coupler",box(hx-7,hx+4,45,51,-12,-5),"steel")
    return Compound(label="Kammper "+p["name"],children=out)
if __name__=="__main__":
    (H/"step").mkdir(exist_ok=True); s=[]
    for p in PL:
        a=make(p); n=H/f"step/kammper-{p['key']}.step"; export_step(a,str(n),unit=Unit.IN); bad=[c.label for c in a.children if not c.is_valid]; print(p["name"],len(a.children),"parts, not valid:",bad,round(n.stat().st_size/1e6,1),"MB")
