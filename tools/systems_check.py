"""Pipes, tanks, wires, gas, AC, frame and slide rails for the final layouts (v12), checked for clashes.
python -X utf8 tools/systems_check.py -> plans/systems.json.  Inches: x from the back, y 4 (door side) to 92, z from the floor.
Boxes (x0,x1,y0,y1,z0,z1); runs are points with a radius. Concept level: fittings, clamps, valves and vents need a real plumber, gas tech and electrician."""
import json,math
from pathlib import Path
R=Path(__file__).resolve().parents[1]; PL=json.loads((R/"plans/plans.json").read_text())["plans"]
I=lambda t,x:next((u+(v-u)*(x-a)/(b-a) for (a,u),(b,v) in zip(t,t[1:]) if x<=b),t[-1][1]); OUT={}
def build(p):
    B={}; N={}; L=p["length"]; ax=p["axles"]; f=p["id"]=="R"; s=p["id"]=="S"; it=lambda k:next((i for i in p["items"] if i["k"]==k),None)
    def b(n,g,*q): B[n]=(g,[round(v,2) for v in q])
    def run(n,g,r,pts,ends=""): N[n]=(g,r,pts,set(ends.split("|")))
    g=it("galley")["x"]; G0,G1=g; wc=it("wc")["x"]; tx=wc[1]-12; a0,a1=ax
    belly=lambda x:I(list(zip(p["base_xs"],[-10,-18,-18,-18,-7,3])),x)
    # frame
    for n,y in (("door side",20),("road side",72)): b(f"Frame rail, {n}","frame",4,L-4,y,y+4,-10,-4)
    for x in [4,30,57,a0-19,a1+(11 if f else 7.4),L-54 if f else L-50,L-27]: b(f"Crossmember {round(x)}","frame",x,x+2,24,72,-10,-4)
    for i,x in enumerate(ax):
        b(f"Axle {i+1}","axle",x+4.5,x+7.5,12,84,-13,-10)
        for sd,y,q in (("door",7.3,(15.6,19.9)),("road",80.7,(76.1,80.4))): b(f"Tire {i+1} {sd} side","tire",x-14,x+14,y,y+8,-28,0); b(f"Axle arm {i+1} {sd} side","axle",x-9,x+9,*q,-16,-10.2)
    for sd,y in (("door",(5.6,16.8)),("road",(79.2,90.4))): b(f"Tire cover {sd} side","well",a0-17,a1+17,*y,0,6)
    for sd,y in (("door",19.5),("road",71.5)):
        # scissor jacks, 4 1/4 in tall when folded, all above the flat belly. Back pair bolts to the inside of the frame rails, front pair under the rails
        for w,x0,x1,yy,zt in (("back",32.4,56.9,24.15 if sd=="door" else 66.85,-9),("front",*((144,169.9) if f else (a1+40,a1+65.9)),y,-10.1)):
            b(f"Jack {w} {sd} side","jack",x0,x1,yy,yy+5,zt-4.25,zt)
            for k,gx in (("back",(x0-3.1,x0-.3)),("front",(x1+.3,x1+2.8))): zb=max(belly(gx[0]),belly(gx[1])); b(f"Jack guard, {w} {sd} side, {k}","guard",*gx,yy-.6,yy+5.6,zb-.75,zb+1)
    # tanks: gray and black side by side right under the bathroom, fresh between the axles
    bx=tx-2; b("Black tank","black",bx,bx+17,24.6,71.4,-15,-4.1); b("Gray tank","gray",bx-15.5,bx-.5,24.6,71.4,-15,-4.1); fx=a0+10; b("Fresh tank","fresh",fx,fx+22,32,64,-15,-4.1)
    sx=[62,90] if f else [L-44,L-16]; sz=(-16,-9.5) if f else (-14.6,-8.1)
    if not f: B.pop(f"Crossmember {round(L-27)}"); b("Crossmember, spare","frame",L-14,L-12,24,72,-8,-4); 
    if not f: B.pop(f"Crossmember {round(L-50)}"); b("Crossmember, tanks front","frame",bx+18,bx+20,24,72,-10,-4)
    if f: B.pop(f"Crossmember {round(a0-19)}"); b("Crossmember, spare","frame",92,94,24,72,-10,-4); B.pop(f"Crossmember {round(L-54)}"); b("Crossmember, tanks front","frame",bx+18,bx+20,24,72,-10,-4)
    if f: B.pop("Crossmember 57"); b("Crossmember 59","frame",58,60,24,72,-10,-4)
    if f: sz=(-16.6,-10.1)
    b("Spare tire","tire",*sx,34,62,*sz)
    # kitchen
    b("Sink","steel",G0+3.5,G0+20.2,74.3,89,30.1,36); b("Cooktop","steel",G0+27.5,G0+45.7,73.9,87.4,33,36.9); b("Water heater","hot",G1-14,G1-1.5,75.5,90,7,19.5); hx=G1-14
    b("Water pump","fresh",hx-12.6,hx-2.8,73.6,79,.3,6.3) if not s or 1 else 0
    if f: b("Battery","elec",12,33,74,84,.5,9.5); b("Inverter-charger","elec",36,59,52,67,.5,7)
    else: b("Battery","elec",G0+9,G0+30,79.6,89.6,6.4,15.4); b("Inverter-charger","elec",G0+.4,G0+7,75,90,8,29.8)
    b("Breaker panel","elec",G1-9,G1-1,88,90.4,60,74)
    # car charger (32 amp, 240 volt) and the 50 amp plug, flush in the road-side wall by the power gear, far from the propane
    b("Car charger","elec",G0+9.5,G0+19.5,86.6,90.2,17,28.5)
    # furnace 20.1 x 17.7 x 7.8: under the queen (fixed) or under the sofa, ahead of the tire cover
    fy=(72.5,90.2) if f else (6.8 if p["id"]=="U" else 6.8,24.5); fx0=38 if f else 37.5
    b("Furnace","heat",fx0,fx0+20.1,*((71.8,89.5) if f else (6.8,24.5)),1.2,9)
    b("Toilet","bath",tx-7.5,tx+7.5,5.9,24.7,0,19.5)
    # drains fall all the way
    run("Toilet drop","black",1.75,[(tx,17,0),(tx,17,-2.2),(tx,26.5,-3.2),(tx,26.5,-5)],"Toilet|Black tank|Frame rail, door side"); vx=bx-(9 if f else 6.5); hw=vx-(5.5 if f else 4.0); cw=vx-(4 if f else 2.6)
    run("Bathroom sink drain","gray",.75,[(vx,10,28),(vx,10,-1),(vx,26.5,-2.4),(vx,26.5,-5)],"Gray tank|Frame rail, door side|Tire cover door side|Tire 2 door side")
    if s: run("Shower drain","gray",.95,[(bx-3,33.5,.3),(bx-3,33.5,-5)],"Gray tank")
    else:
        q=it("shower"); dx=q["x"][0]+8; run("Shower drain","gray",.95,[(dx,79,3),(dx,79,-1.5),(dx,70,-2.4),(bx-4,69,-3),(bx-4,69,-5)],"Gray tank|Frame rail, road side|Black tank|Kitchen sink drain")
    kx=G0+12; ky=77 if f else 77
    run("Kitchen sink drain","gray",.95,[(kx,78,30.2),(kx,78,20.8),(G1-15.8,78,19.6 if not f else 18),(G1-15.8,78,8.2),(G1-15.8,73.4,7.4),(G1-15.8,71.9,-1.8),(bx-10,69,-3.1),(bx-10,69,-5)],"Sink|Gray tank|Frame rail, road side|Battery")
    run("Black outlet","black",1.6,[(bx+4,66,-14.6),(bx+4,74,-15.9),(bx+4,91.5,-16.3)],"Black tank"); run("Gray outlet","gray",1.2,[(bx-4,66,-14.4),(bx-4,75,-15.7),(bx+4,83,-16)],"Gray tank|Black outlet|Black tank")
    # water: blue cold, red hot
    P=(hx-6,76); run("Tank to pump","fresh",.45,[(fx+20,62,-14),(fx+20,70,-14),(P[0]-2,70.6,-10.6),(P[0]-2,70.6,-2),(P[0]-2,74.5,1)],"Fresh tank|Water pump|Frame rail, road side")
    run("Cold to water heater","fresh",.4,[(P[0]+3,78,5.5),(hx+3,78.5,6.6),(hx+3,80,8)],"Water pump|Water heater|Tire cover road side"); run("Cold to kitchen sink","fresh",.4,[(P[0],77,5),(P[0],74.4,7),(P[0],74.4,26),(G0+14,74.8,28.5),(G0+14,79,31)],"Water pump|Sink|Cooktop|Kitchen sink drain")
    run("Hot to kitchen sink","hot",.4,[(hx+2,76.5,17),(hx-1.2,75.6,17),(hx-1.2,75.6,27.6),(G0+18,75.8,29.4),(G0+18,79,31)],"Water heater|Sink|Cooktop|Cold to kitchen sink|Kitchen sink drain")
    wy=22 if not s else 22
    run("Cold to bathroom","fresh",.4,[(P[0]+1,74.2,3),(P[0]+1,72.6,-1),(cw,60,-1.4),(cw,28,-1.4),(cw,12,-1.4),(cw,7,10),(cw,7,26)],"Water pump|Tank to pump|Tire cover door side|Kitchen sink drain"); run("Cold to toilet","fresh",.35,[(cw,30,-1.4),(tx-4,30,-1.2),(tx-4,20,-1.2),(tx-4,14,2)],"Cold to bathroom|Toilet|Bathroom sink drain|Toilet drop|Shower drain|Hot to bathroom")
    run("Hot to bathroom","hot",.4,[(hx+1,75.6,12),(hx-.8,73.9,10),(hx-.8,72.4,-1),(hw,58,-1.4),(hw,12,-1.4),(hw,7,10),(hw,7,26)],"Water heater|Water pump|Cold to bathroom|Tire cover door side|Hot to kitchen sink|Kitchen sink drain|Cold to kitchen sink")
    if not s:
        q=it("shower"); x=q["x"][0]+3; run("Cold to shower","fresh",.4,[(cw,58,-1.4),(x,62,-1),(x,89.2,-.9),(x,89.2,42)],"Cold to bathroom|Hot to bathroom|Shower drain|Kitchen sink drain|Tire cover road side"); run("Hot to shower","hot",.4,[(hw,56,-1.4),(x+2,60.4,-1),(x+2,89.2,-.9),(x+2,89.2,42)],"Hot to bathroom|Cold to bathroom|Shower drain|Cold to shower|Kitchen sink drain|Tire cover road side")
    run("City water inlet","fresh",.4,[(G1-15,92,24),(G1-15,87.5,24),(G1-15,87.5,7),(G1-15,79,7),(P[0]+2,78.7,6.8),(P[0]+2,78.5,5)],"Water pump|Tire cover road side|Cold to water heater|Kitchen sink drain|Water heater")
    # gas, in its own sealed bay up front, runs under the floor
    b("AC outside unit","ac",L+4,L+16,46,76.1,-8,13.9); b("Propane tank 1","gas",L+3.9,L+16.1,18.6,30.8,-8,8); b("Propane tank 2","gas",L+3.9,L+16.1,30.9,43.1,-8,8); b("Sealed gas wall","frame",L+1,L+22.2,43.2,44.2,-8.5,5.7)
    gy=18.6; run("Gas main","gas",.4,[(L+6,20,-8.5),(L-6,gy,-10.6),(a1+62,gy,-13.8),(a1+30,16.5,-14.6)]+([(a1+18,17.3,-16.6),(a1+9.8,17.3,-16.6),(a1+9.8,77.8,-16.6),(a1+12,77.8,-15)] if f else [(a1+20,22,-16.6),(a1+12,22,-16.6),(a1+12,77.8,-16.6)])+[(a1+12,77.8,-3)],"Propane tank 1|Black outlet|Gray outlet|Gray tank|Black tank")
    run("Gas to water heater","gas",.4,[(a1+12,77.8,-3),(a1+12,77.8,-1),(G1-1,77,-.8),(G1-1,77,10),(G1-3,78,10)],"Gas main|Water heater|Tire cover road side|Shower drain|Hot to shower|Cold to shower|Fridge")
    run("Gas to cooktop","gas",.4,[(G1-1,77,10),(G1-1,77,30),(G1-6,80,33.5)],"Gas to water heater|Cooktop|Water heater")
    fe=(fx0+18,73) if f else (fx0+18,22); run("Gas to furnace","gas",.4,[(a1+12,22,-16.6),(a0-22,22.4,-16.8),(fx0+20.8,22,-14.6),(fx0+20.8,22,3),(fx0+18,22,4)] if not f else [(a1+9.8,74,-16.6),(a0-22,74,-16.6),(fx0+21,74,-14.6),(fx0+21,74,3),(fx0+18,75,4)],"Gas main|Furnace|Black outlet|Frame rail, door side|Frame rail, road side|Battery")
    fw=(fx0+10,89.4,92.5) if f else (fx0+10,7,3.5); run("Furnace air in and exhaust","heat",1.6,[(fw[0],fw[1],5),(fw[0],fw[2],5)],"Furnace")
    run("Warm air to the tanks","heat",1.4,[(fx0+2.5,30 if not f else 66,5),(fx0+2.5,31 if not f else 65,-7),(a0+10,48,-8)] if f else [(fx0+3,24.6,5),(fx0+3,27.5,4),(fx0+3,28,-7),(a0-2,40,-7.5),(a0+10,40,-7.5)],"Furnace|Sofa base, door side|Fresh tank|Inverter-charger|Spare tire|"+"|".join(n for n in B if "Crossmember" in n))
    # split AC: head on the door-side wall, lines in the ceiling cove to the nose
    h=p["ac"].get("head",[100,132]); zt=I(p["top"],h[0]); b("AC inside unit","ac",h[0],h[1],5.6,13.1,61,72.7); top=lambda x:min(76.5,I(p["top"],x)-1)
    cb=p["base_xs"]; ch=lambda x:I(list(zip(cb,[8,6,6,6,9,10])),x); ye=lambda x:48-(I(p["outline"],x)-1.3*ch(x))+1.5      # where the flat roof starts, clear of the slanted corner panels
    run("AC lines","ac",.9,[(h[1]-1,8.6,71.5),(h[1]+1.6,ye(h[1]+1),76.2)]+[(x,ye(x),top(x)-.3) for x in range(int(h[1])+6,L-8,6)]+[(L-6,ye(L-6),I(p["top"],L-6)-1.6),(L-3,30,24),(L-2.6,56,20),(L+5,56,8)],"AC inside unit|AC outside unit")
    dz=h[0]-1.2; run("AC drain","drain",.45,[(h[0]+1,7,61.2),(dz,I([(x,48-y+1.5+.7) for x,y in p["outline"]],dz),58),(dz,I([(x,48-y+1.5+.7) for x,y in p["outline"]],dz),10),(dz,9,-1),(dz,18,-9)],"AC inside unit|Furnace|Tire cover door side|Frame rail, door side|Tire 1 door side")
    # electric
    if f: run("Battery cables","elec",.6,[(30,74,6),(38,66,6)],"Battery|Inverter-charger"); run("Main wire run","elec",.7,[(50,66,6),(60.5,89.6,8),(63,89.8,10),(63,89.8,58),(G1-6,89.8,58),(G1-6,89.6,62)],"Inverter-charger|Breaker panel|Gas to furnace|Fridge|Furnace"); ix=61
    else: run("Battery cables","elec",.6,[(G0+10,84,14),(G0+6.5,84,14)],"Battery|Inverter-charger"); run("Main wire run","elec",.7,[(G0+4,89.6,29),(G0+4,89.6,42),(G1-6,89.6,42),(G1-6,89.6,62)],"Inverter-charger|Breaker panel|Sink")
    run("Wire to car charger","elec",.45,[(G1-5,89.7,61),(G1-5,89.8,40.2),(G0+21.2,89.8,40.2),(G0+21.2,89.8,25),(G0+19,89.4,25)],"Breaker panel|Car charger|Main wire run")
    run("Solar wire","elec",.4,[(G1-12,60,77),(G1-12,96-ye(G1),76.3),(G1-7,89,72.5)],"Breaker panel"); run("Wire to AC outside unit","elec",.4,[(G1-3,89,72.5),(G1-2,96-ye(G1),75.4),(L-60,96-ye(L-60),75.4)]+[(x,96-ye(x),top(x)-.3) for x in range(L-54,L-8,6)]+[(L-3.4,66,22),(L+6,70,10)],"Breaker panel|AC outside unit|Solar wire")
    if p["id"]!="R":
        Y0,Y1=p["slide"]["y"]; b("Slide-out bed, parked","slide",.2,84,Y0,Y1,12.5,54)
        for n,y in (("door side",Y0-1.6),("road side",Y1+.05)): b(f"Slide rail, {n}","rail",1,83.5,y,y+1.55,16,19)
        for i,x in enumerate(range(34,82,10)): w=48-I(p["outline"],x)+1.5; b(f"Cushion, door side {i+1}","sofa",x,min(x+9.9,83),w+1.3,w+5.2,12.1,46)
        b("Sofa base, door side","sofa",33,83,24.6,24.9,0,12)
    fr=it("fridge"); b("Fridge","appl",fr["x"][0]+.2,fr["x"][1]-.2,fr["y"][0],fr["y"][1]-(0 if fr["y"][0]<48 else .9),fr.get("raise_",0)+.3,fr.get("raise_",0)+60.4)
    return B,N
def seg(p,k=.5):
    for a,c in zip(p,p[1:]):
        m=max(1,int(math.dist(a,c)/k))
        for i in range(m+1): yield tuple(a[j]+(c[j]-a[j])*i/m for j in range(3))
OKP={frozenset(q) for q in (("well","tire"),("tire","axle"),("axle","frame"),("bath","well"),("axle","axle"),("well","axle"),("sofa","heat"),("sofa","well"))}
if __name__=="__main__":
    for p in PL:
        B,N=build(p); bad=[]; n=list(B)
        for i,a in enumerate(n):
            for c in n[i+1:]:
                (g,q),(h,w)=B[a],B[c]
                if frozenset((g,h)) in OKP: continue
                o=[min(q[2*k+1],w[2*k+1])-max(q[2*k],w[2*k]) for k in range(3)]
                if min(o)>.03: bad.append((a,c,[round(v,1) for v in o]))
        S={k:list(seg(v[2])) for k,v in N.items()}; nm=list(N)
        for a in nm:
            for c,(h,q) in B.items():
                if c in N[a][3]: continue
                d,at=min((math.dist(t,[min(max(t[k],q[2*k]),q[2*k+1]) for k in range(3)]),t) for t in S[a])
                if d<N[a][1]-.03: bad.append((a,c,round(N[a][1]-d,2),[round(v,1) for v in at]))
            for c in nm[nm.index(a)+1:]:
                if c in N[a][3] or a in N[c][3]: continue
                d,at=min((math.dist(t,u),t) for t in S[a] for u in S[c][::2])
                if d<N[a][1]+N[c][1]: bad.append((a,c,round(N[a][1]+N[c][1]-d,2),[round(v,1) for v in at]))
        bl=lambda x:I(list(zip(p["base_xs"],[-10,-18,-18,-18,-7,3])),x)
        for j in [k for k in B if k.startswith("Jack ") and "guard" not in k]:      # folded jacks stay above the belly, and nothing is in the way when they open
            q=B[j][1]; lo=min(-bl(q[0]),-bl(q[1])); 
            if q[4]<-lo+.3: bad.append((j,"BELOW THE BELLY",round(-lo+.3-q[4],2)))
            for a in nm:
                if any(q[0]<=t[0]<=q[1] and q[2]-N[a][1]<t[1]<q[3]+N[a][1] and t[2]<q[5] for t in S[a]): bad.append((j,"CANNOT OPEN PAST",a))
            for c,(h,w) in B.items():
                if h not in("jack","guard") and min(q[1],w[1])-max(q[0],w[0])>0 and min(q[3],w[3])-max(q[2],w[2])>0 and w[4]<q[4]: bad.append((j,"CANNOT OPEN PAST",c))
        hf=lambda x:I(p["outline"],x)-1.2; tp=lambda x:I(p["top"],x)+1.3; cz=lambda x:I(list(zip(p["base_xs"],[8,6,6,6,9,10])),x)      # nothing may poke through a wall, corner panel or the roof
        for a in nm:
            for t in S[a]:
                x,y,z=t; r=N[a][1]
                if z<5 or not 1.2<x<p["length"]-1.2 or a in ("City water inlet","Furnace air in and exhaust","AC drain"): continue
                o=abs(y-48); lim=min(hf(x),hf(x)-1.3*(z+r-(tp(x)-cz(x)))) if z+r>tp(x)-cz(x) else hf(x)
                if o+r>lim+.05 or z+r>tp(x)+.05: bad.append((a,"OUTSIDE SKIN",round(o+r-lim,2),[round(v,1) for v in t])); break
        up=[k for k in N if "drain" in k.lower() or "outlet" in k or "drop" in k for z in [[q[2] for q in N[k][2]]] if any(b>=a for a,b in zip(z,z[1:]))]
        gal=lambda k:round((lambda q:(q[1]-q[0])*(q[3]-q[2])*(q[5]-q[4])/231*.92)(B[k][1]))
        OUT[p["id"]]=dict(name=p["name"],parts=len(B),runs=len(N),clashes=bad,uphill_drains=up,gallons={k:gal(k+" tank") for k in ("Fresh","Gray","Black")},boxes={k:dict(g=g,q=q) for k,(g,q) in B.items()},pipes={k:dict(g=v[0],r=v[1],p=v[2]) for k,v in N.items()})
        print("==",p["id"],"parts",len(B),"runs",len(N),"gallons",OUT[p["id"]]["gallons"],"uphill",up,"CLASHES",len(bad)); [print("  ",*x) for x in bad]
    (R/"plans/systems.json").write_text(json.dumps(OUT))
