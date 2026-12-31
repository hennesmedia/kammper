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
    for sd,y in (("door",(5.6,16.8)),("road",(79.2,90.4))): b(f"Tire cover {sd} side","well",a0-6 if f and sd=="door" else a0-17,a1+17,*y,0,6)
    if f: b("Tire cover door side, sloped front","well",a0-12.5,a0-6,5.6,16.8,0,6)      # rises from the floor to 6 in, so less of it sits in the doorway; clears the tire at 5 in of bump
    # four standard scissor jacks, 24 1/2 x 5 x 4 1/4 in folded, set side to side under the frame rails, as far from the wheels as the belly and tanks allow
    for w,x0 in (("back",35.2),("front",156.8 if f else 170)):      # fixed bed: the rear jacks cannot move back with the axles (the belly rises there), so they are 6 in closer to the tires than before
        
        for sd,y in (("door",9.75),("road",61.75)):
            b(f"Jack {w} {sd} side","jack",x0,x0+5,y,y+24.5,-14.35,-10.1)
            for k,gx in (("back",(x0-3.1,x0-.3)),("front",(x0+5.3,x0+8.1))): yy=y+(12 if sd=="door" else 2.5); zb=max(belly(gx[0]),belly(gx[1])); b(f"Jack guard, {w} {sd} side, {k}","guard",*gx,yy,yy+10,zb-.75,zb+.6)
    # tanks: gray and black side by side right under the bathroom, fresh between the axles
    bx=tx-2; b("Black tank","black",bx,bx+17,24.6,71.4,-15,-4.1); b("Gray tank","gray",bx-15.5,bx-.5,24.6,71.4,-15,-4.1); fx=a0+10; b("Fresh tank","fresh",fx,fx+22,32,64,-15,-4.1)
    sx=[203,231] if f else [L-44,L-16]; sz=(-16,-9.5) if f else (-14.6,-8.1)
    if not f: B.pop(f"Crossmember {round(L-27)}"); b("Crossmember, spare","frame",L-14,L-12,24,72,-8,-4); 
    if not f: B.pop(f"Crossmember {round(L-50)}"); b("Crossmember, tanks front","frame",bx+18,bx+20,24,72,-10,-4)
    if f: B.pop(f"Crossmember {round(a0-19)}"); b("Crossmember, spare","frame",92,94,24,72,-10,-4); B.pop(f"Crossmember {round(L-54)}"); b("Crossmember, tanks front","frame",bx+18,bx+20,24,72,-10,-4)
    if f: B.pop("Crossmember 57"); b("Crossmember 59","frame",58,60,24,72,-10,-4)
    if f: sz=(-16.6,-10.1)
    b("Spare tire","tire",*sx,34,62,*sz)
    # kitchen
    for n_,q_ in enumerate(p.get("seat_storage",[])): b(f"Seat storage {n_+1}","steel",*q_["x"],*q_["y"],.4,11)      # drawers and bins under the seats
    b("Sink","steel",G0+3.5,G0+20.2,74.3,89,28.9,36); b("Cooktop","steel",G0+27.5,G0+45.7,73.9,87.4,33,36.9); DZ=7.85; b("Water heater","hot",G1-14,G1-1.5,75.5,90,7+DZ,19.5+DZ); hx=G1-14
    b("Water pump","fresh",hx-12.6,hx-2.8,73.6,79,.3,6.3) if not s or 1 else 0
    if f: b("Battery","elec",229.2,239.2,12.5,23,4.4,13.4)      # in the front storage, behind its own door: weight near the hitch (2026-12-29). About half the old volume; sizes are guesses
    if f: b("Inverter-charger","elec",229.2,235.7,25,48,4.4,19.4)      # stands against the bunk wall
    else: b("Battery","elec",G0+9,G0+19.5,79.6,89.6,6.4,15.4); b("Inverter-charger","elec",G0+.4,G0+7,75,90,6.6,28.4)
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
    run("Kitchen sink drain","gray",.95,[(kx,78,29),(kx,78,20.8),(G1-15.8,78,19.6 if not f else 18),(G1-15.8,78,8.2),(G1-15.8,74.6,7.4),(G1-15.8,74,-1.9),(bx-10,69,-3.1),(bx-10,69,-5)],"Sink|Gray tank|Frame rail, road side|Battery")
    run("Black outlet","black",1.6,[(bx+4,66,-14.6),(bx+4,74,-15.9),(bx+4,91.5,-16.3)],"Black tank"); run("Gray outlet","gray",1.2,[(bx-4,66,-14.4),(bx-4,75,-15.7),(bx+4,83,-16)],"Gray tank|Black outlet|Black tank")
    # water: blue cold, red hot
    P=(hx-6,76); run("Tank to pump","fresh",.45,[(fx+20,62,-14),(fx+20,70,-14),(P[0]-2,70.6,-10.6),(P[0]-2,70.6,-2),(P[0]-2,74.5,1)],"Fresh tank|Water pump|Frame rail, road side")
    run("Cold to water heater","fresh",.4,[(P[0]+3,78,5.5),(hx+3,78.5,6.6),(hx+3,80,8+DZ)],"Water pump|Water heater|Tire cover road side"); run("Cold to kitchen sink","fresh",.4,[(P[0],77,5),(P[0],74.4,7),(P[0],74.4,26),(G0+14,74.8,27.4),(G0+14,79,29.4)],"Water pump|Sink|Cooktop|Kitchen sink drain")
    run("Hot to kitchen sink","hot",.4,[(hx+2,76.5,17+DZ),(hx-1.2,75.6,17+DZ),(hx-1.2,75.6,26.6),(G0+18,75.8,28),(G0+18,79,29.4)],"Water heater|Sink|Cooktop|Cold to kitchen sink|Kitchen sink drain")
    wy=22 if not s else 22
    run("Cold to bathroom","fresh",.4,[(P[0]+1,74.2,3),(P[0]+1,72.6,-1),(cw,60,-1.4),(cw,28,-1.4),(cw,12,-1.4),(cw,7,10),(cw,7,26)],"Water pump|Tank to pump|Tire cover door side|Kitchen sink drain"); run("Cold to toilet","fresh",.35,[(cw,30,-1.4),(tx-4,30,-1.2),(tx-4,20,-1.2),(tx-4,14,2)],"Cold to bathroom|Toilet|Bathroom sink drain|Toilet drop|Shower drain|Hot to bathroom")
    run("Hot to bathroom","hot",.4,[(hx+1,75.6,17.5),(hx+1,75.6,12),(hx-.1,74.2,10),(hx-.1,73.2,-1),(hw,58,-1.4),(hw,12,-1.4),(hw,7,10),(hw,7,26)],"Water heater|Water pump|Cold to bathroom|Tire cover door side|Hot to kitchen sink|Kitchen sink drain|Cold to kitchen sink")
    if not s:
        q=it("shower"); x=q["x"][0]+3; run("Cold to shower","fresh",.4,[(cw,58,-1.4),(x,62,-1),(x,89.2,-.9),(x,89.2,42)],"Cold to bathroom|Hot to bathroom|Shower drain|Kitchen sink drain|Tire cover road side"); run("Hot to shower","hot",.4,[(hw,56,-1.4),(x+2,60.4,-1),(x+2,89.2,-.9),(x+2,89.2,42)],"Hot to bathroom|Cold to bathroom|Shower drain|Cold to shower|Kitchen sink drain|Tire cover road side")
    run("City water inlet","fresh",.4,[(G1-15,92,24),(G1-15,87.5,24),(G1-15,87.5,7),(G1-15,79,7),(P[0]+2,78.7,6.8),(P[0]+2,78.5,5)],"Water pump|Tire cover road side|Cold to water heater|Kitchen sink drain|Water heater")
    # gas, in its own sealed bay up front, runs under the floor
    b("AC outside unit","ac",L+4,L+16,46,76.1,-8,13.9); b("Propane tank 1","gas",L+3.9,L+16.1,18.6,30.8,-8,8); b("Propane tank 2","gas",L+3.9,L+16.1,30.9,43.1,-8,8); b("Sealed gas wall","frame",L+1,L+22.2,43.2,44.2,-8.5,5.7)
    gy=18.6; FX=156.8 if f else 170; run("Gas main","gas",.4,[(L+6,20,-8.5),(L-6,gy,-10.6),(FX+27,gy,-10.6),(FX+23,gy,-7.3),(FX-.9,gy,-7.3),(FX-.9,gy,-16.6)]+([(a1+9.8,17.3,-16.6),(a1+9.8,77.8,-16.6),(a1+12,77.8,-15)] if f else [(a1+20,22,-16.6),(a1+12,22,-16.6),(a1+12,77.8,-16.6)])+[(a1+12,77.8,-3)],"Propane tank 1|Black outlet|Gray outlet|Gray tank|Black tank")
    run("Gas to water heater","gas",.4,[(a1+12,77.8,-3),(a1+12,77.8,-1),(G1-1,77,-.8),(G1-1,77,10+DZ),(G1-3,78,10+DZ)],"Gas main|Water heater|Tire cover road side|Shower drain|Hot to shower|Cold to shower|Fridge")
    run("Gas to cooktop","gas",.4,[(G1-1,77,10),(G1-1,77,30),(G1-6,80,33.5)],"Gas to water heater|Cooktop|Water heater")
    fe=(fx0+18,73) if f else (fx0+18,22); run("Gas to furnace","gas",.4,[(a1+12,22,-16.6),(a0-22,22.4,-16.8),(fx0+20.8,22,-14.6),(fx0+20.8,22,3),(fx0+18,22,4)] if not f else [(a1+9.8,74,-16.6),(a0-22,74,-16.6),(fx0+21,74,-14.6),(fx0+21,74,3),(fx0+18,75,4)],"Gas main|Furnace|Black outlet|Frame rail, door side|Frame rail, road side|Battery")
    fw=(fx0+15.5,89.4,92.5) if f else (fx0+10,7,3.5); run("Furnace air in and exhaust","heat",1.6,[(fw[0],fw[1],5),(fw[0],fw[2],5)],"Furnace")
    run("Warm air to the tanks","heat",1.4,[(fx0+2.5,30 if not f else 66,5),(fx0+2.5,31 if not f else 65,-7),(a0+10,48,-8)] if f else [(fx0+3,24.6,5),(fx0+3,27.5,4),(fx0+3,28,-7),(a0-2,40,-7.5),(a0+10,40,-7.5)],"Furnace|Sofa base, door side|Fresh tank|Inverter-charger|Spare tire|"+"|".join(n for n in B if "Crossmember" in n))
    # split AC: head on the door-side wall, lines in the ceiling cove to the nose
    h=p["ac"].get("head",[100,132]); zt=I(p["top"],h[0]); b("AC inside unit","ac",h[0],h[1],5.6,13.1,61,72.7); top=lambda x:min(76.5,I(p["top"],x)-1)
    cb=p["base_xs"]; ch=lambda x:I(list(zip(cb,[8,6,6,6,9,10])),x); ye=lambda x:48-(I(p["outline"],x)-1.3*ch(x))+1.5      # where the flat roof starts, clear of the slanted corner panels
    run("AC lines","ac",.9,[(h[1]-1,8.6,71.5),(h[1]+1.6,ye(h[1]+1),76.2)]+[(x,ye(x),top(x)-.3) for x in range(int(h[1])+6,L-8,6)]+[(L-6,ye(L-6),I(p["top"],L-6)-1.6),(L-3,30,24),(L-2.6,56,20),(L+5,56,8)],"AC inside unit|AC outside unit")
    dz=h[0]-1.2; run("AC drain","drain",.45,[(h[0]+1,7,61.2),(dz,I([(x,48-y+1.5+.7) for x,y in p["outline"]],dz),58),(dz,I([(x,48-y+1.5+.7) for x,y in p["outline"]],dz),10),(dz,9,-1),(dz,18,-9)],"AC inside unit|Furnace|Tire cover door side|Frame rail, door side|Tire 1 door side")
    # electric
    if f: run("Battery cables","elec",.6,[(233,20,12),(233,28,12)],"Battery|Inverter-charger"); run("Main wire run","elec",.7,[(233,44,8),(233,44,-3),(233,84,-3),(151.5,84,-3),(151.5,89.6,-3),(151.5,89.6,58),(G1-6,89.8,58),(G1-6,89.6,62)],"Inverter-charger|Breaker panel|Gas to furnace|Fridge|Furnace"); ix=61
    else: run("Battery cables","elec",.6,[(G0+10,84,14),(G0+6.5,84,14)],"Battery|Inverter-charger"); run("Main wire run","elec",.7,[(G0+4,89.6,29),(G0+4,89.6,42),(G1-6,89.6,42),(G1-6,89.6,62)],"Inverter-charger|Breaker panel|Sink")
    run("Wire to car charger","elec",.45,[(G1-5,89.7,61),(G1-5,89.8,42.2),(G0+23,89.8,42.2),(G0+23,89.8,25),(G0+19,89.4,25)],"Breaker panel|Car charger|Main wire run")
    run("Solar wire","elec",.4,[(G1-12,60,77),(G1-12,96-ye(G1),76.3),(G1-7,89,72.5)],"Breaker panel"); run("Wire to AC outside unit","elec",.4,[(G1-3,89,72.5),(G1-2,96-ye(G1),75.4),(L-60,96-ye(L-60),75.4)]+[(x,96-ye(x),top(x)-.3) for x in range(L-54,L-8,6)]+[(L-3.4,66,22),(L+6,70,10)],"Breaker panel|AC outside unit|Solar wire")
    if p["id"]!="R":
        Y0,Y1=p["slide"]["y"]; b("Slide-out bed, parked","slide",.2,84,Y0,Y1,12.5,54)
        for n,y in (("door side",Y0-1.6),("road side",Y1+.05)): b(f"Slide rail, {n}","rail",1,83.5,y,y+1.55,16,19)
        for i,x in enumerate(range(34,82,10)): w=48-I(p["outline"],x)+1.5; b(f"Cushion, door side {i+1}","sofa",x,min(x+9.9,83),w+1.3,w+5.2,12.1,46)
        b("Sofa base, door side","sofa",33,83,24.6,24.9,0,12)
    # 8 cu ft tall 2-way propane fridge, freezer on top (cutout 59 7/8 h x 23 1/2 w x 24 d in), in the same opening on every layout, flush with the front, a 1 3/4 in air gap at the wall
    fr=it("fridge"); r_=fr.get("raise_",0)
    b("Fridge","appl",fr["x"][0]+.2,fr["x"][1]-.2,*((fr["y"][0],fr["y"][0]+24) if fr["y"][0]>48 else (fr["y"][1]-24,fr["y"][1])),r_+.3,r_+60.2)
    outside(p,B,N,b,run,it,G0,G1,P,hw,cw,bx,fx,a0,a1,f,s)
    return B,N
def outside(p,B,N,b,run,it,G0,G1,P,hw,cw,bx,fx,a0,a1,f,s):
    """Parts for the outside skin (v13): road side doors, hose box, door side handle and shower, back, hitch. Inches, true (squeezed) y."""
    L=p["length"]; HX=L+p["tongue"]; ol=lambda x:I(p["outline"],x); ys=lambda x:48+ol(x)-1.2; yc=lambda x:48-ol(x)+1.2; sq=lambda y:48+(y-48)*88/96
    # road side, one hookup row: four identical round flush caps on one level line, 6 in apart: fill, city water, internet (both connections), 50 amp power
    DZ=7.85; RZ=8.3
    # hookup row, low: center 8 in above the floor (36 in off the ground), above the orange line. Slides: under the road-side sofa, far from the battery and inverter. Fixed bed: under the car charger, water caps at the back, 12 in+ from the heater door.
    cx={"50 amp":36,"Internet":42,"City":48,"Fill":54} if not f else {"City":93.5,"Fill":99.5,"Internet":105.5,"50 amp":111.5}
    for nm_,g_ in (("Fill","fresh"),("City","fresh"),("Internet","elec"),("50 amp","elec")): b(f"{nm_} cap box",g_,cx[nm_]-2.2,cx[nm_]+2.2,ys(cx[nm_])-1.6,ys(cx[nm_]),RZ-2.2,RZ+2.2)
    # city water, fill and vent stay out of the room (the designer, 2026-12-30): along the wall (under the sofa, or under a low cover), across the back end of the kitchen, then low inside the cabinet
    fx0=cx["Fill"]; cx0=cx["City"]; px=P[0]-6.6
    if not f:
        run("City water inlet","fresh",.4,[(cx0,ys(cx0)-.7,RZ),(cx0,86.6,8.8),(83.9,86.6,8.8),(83.9,74.4,8.8),(83.9,74.4,4.5),(px,74.4,4.5),(px+1.5,75,4)],"City cap box|Water pump")
        run("Fresh water fill (drop)","fresh",.8,[(fx0,ys(fx0)-1.0,RZ),(fx0,88.2,7.8),(83.4,88.2,7.3),(83.4,77.6,7.0),(83.4,77.6,4.4),(91.5,77.6,3.0),(91.5,77.6,-3.05),(91.5,66,-3.4),(91.5,62.5,-5.4)],"Fill cap box|Fresh tank")
        run("Fresh tank vent","fresh",.3,[(95,60,-5),(95,66,-3.5),(95,75.6,-3.2),(95,75.6,5),(82.7,75.6,5.4),(82.7,75.6,10.1),(82.7,88.5,10.2),(fx0-2,88.5,10.4),(fx0-2,ys(fx0-2)-.6,9.4)],"Fresh tank|Fill cap box")
    else:
        run("City water inlet","fresh",.4,[(cx0,ys(cx0)-.7,RZ),(cx0,74.4,8.8),(cx0,74.4,4.5),(px,74.4,4.5),(px+1.5,75,4)],"City cap box|Water pump")
        run("Fresh water fill (drop)","fresh",.8,[(fx0,ys(fx0)-1.0,RZ),(fx0,77.6,7.0),(fx0,77.6,4.4),(108.8,77.6,3.0),(108.8,77.6,-3.05),(112.6,66,-3.4),(112.6,62.5,-5.4)],"Fill cap box|Fresh tank")
        run("Fresh tank vent","fresh",.3,[(115.5,60,-5),(115.5,66,-3.5),(110.9,75.6,-3.2),(110.9,75.6,5),(fx0-2,75.6,5.4),(fx0-2,75.6,10.1),(fx0-2,ys(fx0-2)-.6,10.3),(fx0-2,ys(fx0-2)-.6,9.4)],"Fresh tank|Fill cap box")
    if p["id"] in "LS": b("Pipe cover, wall","cover",45.5,84.4,85.8,89.6,6.1,11.4); b("Pipe cover, kitchen end","cover",82,84.4,72.6,79.1,.1,11.4); b("Pipe cover, over the tire","cover",82,84.4,79.2,85.7,6.1,11.4)      # no sofa on this side to hide them
    if s: b("Pipe cover, warm air","cover",38.6,42.5,24.95,29.4,.1,7)      # between the sofa and the folding stool
    # b: heater's own vented door, 15 x 15, shares its top edge with the car charger door (z 28.6)
    b("Water heater vent collar","hot",G1-14,G1-1.5,90,ys(G1),7+DZ,19.5+DZ)
    # c: black tank rinse, 6 1/2 in ahead of the sewer outlet, low in the skirt and far from the fill
    xr=bx+10.5; b("Black rinse fitting","black",xr-1.5,xr+1.5,90.3,91.8,-13.5,-10.5); run("Black tank rinse","black",.4,[(xr,90.4,-12),(xr,70,-12)],"Black rinse fitting|Black tank")
    # d: 50 amp inlet behind its cap, cable to the breaker panel
    yw5=min(88.4,ys(cx["50 amp"])-.9)
    run("Shore power cable","elec",.4,[(cx["50 amp"],ys(cx["50 amp"])-.6,RZ),(cx["50 amp"],yw5,13),(cx["50 amp"],yw5,50),*([(60,89.2,50)] if not f else []),(G1-5,yw5 if f else 88.4,50),(G1-5,88.4,53),(G1-5,88.4,62)],"50 amp cap box|Breaker panel")
    # f: sewer hose box, a sealed tube with its own door and drain; road side on all four layouts
    hc=9.25 if not f else 9.0; yE=ys(hc)-.2; yS=14 if not f else yE-49
    b("Sewer hose tube","hose",hc-2.75,hc+2.75,yS,yE,3.2,8.7); run("Sewer hose box drain","hose",.35,[(hc,yE-1.5,3.5),(hc,yE-1.5,-1),(hc,yE-1.5,-10.8)],"Sewer hose tube")
    if not f: Y0,Y1=p["slide"]["y"]; b("Slide-out bed, extended","slide",-53,.2,Y0,Y1,12.5,54)
    # power cord storage: a coiled 25 ft 50 amp cord is about 18 across and 6 thick; behind the road storage door, away from the hose tube
    if not f: b("Power cord coil box","cord",14,32,64,82,.2,6.2)
    else: b("Power cord coil box","cord",236,242,25,43,4.4,22.4)      # hangs in the front storage, near the door
    b("Fire extinguisher","steel",*((88.8,93.1,6.7,21.9,7.3,11.7) if f else (142.6,146.9,7.8,12.4,9,25)))      # beside the entry door at seat height, flush: on its side in the seat box, facing the doorway (fixed bed), or a pocket in the bathroom wall (slide-outs)
    # folded sewer hose support (about 20 ft type, about 24 x 8 x 6 in folded, 5 lb: guesses) on the door side of the storage, away from the cord and the water gear
    xs_=14 if not f else 12; b("Sewer hose support, folded (guess 24 x 8 x 6)","hose",xs_,xs_+8,yc(xs_)+2,yc(xs_)+26,.2,6.2)
    # power wall: solar charge controller, main battery switch, fuse block in one row beside the battery / inverter (sizes are typical guesses)
    if not f:
        for n_,x0,x1 in (("Main battery switch (guess 3.5 x 2.4 x 5.7)",G0+9.5,G0+13),("Fuse block (guess 6 x 2.4 x 5.7)",G0+14,G0+20),("Solar charge controller (guess 8 x 2.4 x 5.7)",G0+21,G0+29)): b(n_,"elec",x0,x1,77.1,79.5,6.8,12.5)
        b("Power wall board","frame",G0+19.6,G0+30,79.6,80.3,6.4,15.4)
    else:
        for n_,y0,y1 in (("Main battery switch (guess 3.5 x 2.4 x 5.7)",13,16.5),("Fuse block (guess 6 x 2.4 x 5.7)",18,24),("Solar charge controller (guess 8 x 2.4 x 5.7)",25.5,33.5)): b(n_,"elec",229.2,231.6,y0,y1,21,26.7)      # on the bunk wall, above the battery
    # propane fridge on all four (8 cu ft, tall, freezer on top; cutout 59 7/8 h x 23 1/2 w x 24 d). Gas branch with a shutoff, low intake vent door in the wall behind it (same 15 x 15 size and top edge as the heater door), flue up through a low roof vent.
    # U, L: fridge on the door side. S: road side, ahead of the galley, flue jogs forward past the solar panels. R: road side, behind the galley.
    fr=it("fridge"); fxc=(fr["x"][0]+fr["x"][1])/2; road=fr["y"][0]>48; wl=(lambda x:ys(x)) if road else (lambda x:yc(x)); sg=-1 if road else 1       # sg: from the wall toward the living space
    off=lambda x,a_,b_:tuple(sorted((wl(x)+sg*a_,wl(x)+sg*b_)))
    zt=fr.get("raise_",0)+60.8; jog=p["id"]=="S"; xd=(fr["x"][0]+8) if f else fxc if not road else fr["x"][1]-8.5; xc_=fxc if not jog else fr["x"][1]+7
    if not road:
        xg=a1+17.2; b("Fridge gas shutoff","gas",xg-1.1,xg+1.1,16.9,19.1,3.2,5.4)
        run("Gas to fridge","gas",.4,[(xg,22,-16.6),(xg,18.5,-16.3),(xg,18,-12),(xg,18,7.4),(fxc+4,18,7.4),(fxc+2,18,7.6)],"Gas main|Gas to furnace|Fridge|Fridge gas shutoff")
    elif f:
        b("Fridge gas shutoff","gas",fxc-1.2,fxc+1.2,76.6,79,-1.4,1.0)
        run("Gas to fridge","gas",.4,[(a1+9.8,77.8,-16.6),(fxc,77.8,-16.6),(fxc,77.8,-1),(fxc,77.8,7.4),(fxc-2,77.8,7.6)],"Gas main|Fridge|Fridge gas shutoff")
    else:
        b("Fridge gas shutoff","gas",G1-2.1,G1+.1,75.9,78.1,1.2,3.4)
        N["Gas to water heater"][3].add("Fridge gas shutoff"); N["Gas to cooktop"][3].add("Fridge gas shutoff")
        run("Gas to fridge","gas",.4,[(G1-1,77,2.3),(G1+2,77,2.3)],"Gas to water heater|Gas to cooktop|Fridge|Fridge gas shutoff")
    b("Fridge intake vent box","vent",xd-7.5,xd+7.5,*off(xd,.1,2.1),13.6,28.6)
    b("Fridge rear duct","vent",fxc-2,fxc+2,*off(fxc,.1,2.1),28.6,zt+3)
    if jog: b("Fridge flue jog","vent",fxc-2,xc_-2,*off(fxc,2.1,6.1),zt,zt+4)
    b("Fridge roof flue","vent",xc_-2,xc_+2,*off(xc_,2.1,6.1),zt,I(p["top"],xc_)+2.4)
    # door side. Grab handle: on the latch side of the door, hinged on a post beside it, folds away from the door into a shallow recess; open it sticks out 2 1/4 in
    fr_=p.get("door_hinge")=="front"; xh=p["door"][0]-4.3 if fr_ else p["door"][1]+4.3; b("Grab handle recess","frame",*((xh-2.9,xh+.9) if fr_ else (xh-.9,xh+2.9)),48-ol(xh),48-ol(xh)+.8,14,44.5)      # reach (the designer, 2026-12-29): the floor is 28 in off the ground, so the bar runs 44 to 70 in off the ground
    yo=48-ol(xh); b("Grab handle bar, open","handle",xh-.5,xh+.5,yo-3,yo-2.25,16,42); [b(f"Grab handle arm {n}, open","handle",xh-.4,xh+.4,yo-2.25,yo,z0,z0+1.2) for n,z0 in (("top",40.8),("bottom",16))]
    # entry steps, folded (blender/steps_geo.py): a double RV step on a steel frame, bolted up into two cross tubes that are welded to the frame rail
    xs0,xs1=(64,86) if f else (147.5,169.5); ys=48-ol(xs0); b("Entry steps, folded","frame",xs0+.6,xs1-.6,ys+.1,ys+12.5,-14.3,-5.5); [b(f"Entry step cross tube {n}","frame",x_,x_+2,ys+.6,20,-5.5,-4) for n,x_ in (("back",xs0+2),("front",xs1-4))]
    for n_,(s_,a_,b_) in enumerate(p.get("skirt_doors",[])): y_=48-ol((a_+b_)/2); b(f"Skirt storage {n_+1}","frame",a_+.3,b_-.3,*((y_+.3,19.6) if s_=="curb" else (76.4,96-y_-.3)),-14.2,-4.3)
    # outside shower: small box behind its own door, hot and cold tee off the bathroom lines, always above the sink pipes
    yw=yc(hw); b("Outside shower box","fresh",hw-8.5,hw-1.5,yw,yw+3.8,14.1,22.1)      # door 42 to 51 in off the ground, level with the bottom of the vent door
    run("Hot to outside shower","hot",.4,[(hw,7,24),(hw-6,7,24),(hw-6,7,21.8)],"Hot to bathroom|Cold to bathroom|Outside shower box")
    run("Cold to outside shower","fresh",.4,[(cw,7,25.6),(cw,8.6,25.6),(hw-3,8.6,25.6),(hw-3,8.6,21.8)],"Hot to bathroom|Cold to bathroom|Outside shower box")
    # outside outlet on the door side (the designer, 2026-12-29): 120 V, ground-fault protected, behind its own flush door, away from the shower
    ox=99.1 if f else 132.3; oz=14.1 if f else 20; yo_=yc(ox+2); b("Outside plug box","elec",ox,ox+4.6,yo_,yo_+2.6,oz,oz+5.6)
    ye_=lambda x:48-(I(p["outline"],x)-1.3*I(list(zip(p["base_xs"],[8,6,6,6,9,10])),x))+1.5
    run("Wire to door side plug","elec",.3,[(G1-9,88.4,72.5),(G1-9,96-ye_(G1-9),75.2),(ox+2.3,96-ye_(ox)-2,75.2),(ox+2.3,20,74.6),(ox+2.3,ye_(ox)+3,73.2),(ox+2.3,yc(ox+2)+.9,62),(ox+2.3,yc(ox+2)+.9,oz+5)],"Breaker panel|Outside plug box|Solar wire")
    # light strip under the awning case, the case's full length
    aw0,aw1=(62,183) if f else (62,162); az0=I(p["top"],100)+2.5-.4-5.35; b("Awning light strip","elec",aw0,aw1,4.45,6.7,az0-.12,az0)
    # back: blank plate and light low in the middle, camera high in the middle (all clear of the slide-out's path)
    b("License plate","frame",-.8,0,41.4,54.6,-.3,6.9); b("License plate light","elec",-1.8,0,44,52,7.2,8.6); b("Backup camera","elec",-1.8,0,46.5,49.5,56.5,59.5)
    # hitch: coupler, jack and spring bars drawn as they are, plus two chains, the breakaway cable, 7-pin plug and cord, and a holder to park the plug
    b("Coupler","hitch",HX-7,HX+4,sq(45),sq(51),-12,-5); b("Tongue jack","hitch",HX-14.65,HX-12.35,sq(46.85),sq(49.15),-14.6,3.5); b("Tongue jack head","hitch",HX-16.3,HX-10.7,sq(45.6),sq(50.4),3.5,11); b("Flip foot","hitch",HX-22.9,HX-14.65,sq(45),sq(51),-18.4,-12.4)
    for sd in (-1,1):
        yb=48+sd*10.8; nm="door" if sd<0 else "road"; run(f"Spring bar {nm} side","frame",.7,[(HX-1,sq(48+sd*2.5),-13.5),(HX-31,sq(yb+sd*1.6),-12)],f"Hitch bracket {nm} side")
        b(f"Hitch bracket {'door' if sd<0 else 'road'} side","frame",HX-31.6,HX-28.4,*sorted((sq(yb-1.2+sd*1.6),sq(yb+1.2+sd*1.6))),-13,-5)
    yd=lambda x:sq(22+25*(x-(L-10))/(HX-4-(L-10))); yr=lambda x:96-yd(x); x1=HX-21
    for n,(y,sg,dz) in {"door":(yd,1,0),"road":(yr,-1,2.2)}.items():
        pts=[(x1,y(x1),-10.2),(HX-17.5,y(HX-17.5)+sg*1.2,-13.8),(HX-12,48-sg*3.5,-16.3),(HX-6,48,-17.3),(HX-1,48+sg*6.5,-16),(HX+2,48+sg*9.5,-13.5),(HX+3,48+sg*11.5,-10.8)]
        run(f"Safety chain, {n} side","chain",.25,[(x,y_,z+(dz if z<-11 else 0)) for x,y_,z in pts],"")
    b("Breakaway switch","hitch",HX-27.5,HX-24,*sorted((yd(HX-25.75)-1.5,yd(HX-25.75)+1.5)),-6,-3); b("7-pin junction box","hitch",HX-27.5,HX-24,*sorted((yr(HX-25.75)-1.5,yr(HX-25.75)+1.5)),-6,-3)
    run("Breakaway cable","chain",.15,[(HX-25.75,yd(HX-25.75),-3),(HX-23,yd(HX-23)+2,-.5),(HX-17,yd(HX-17)+1,-.8),(HX-11,yd(HX-11),-1.2),(HX-8.5,yd(HX-8.5),-3.2)],"Breakaway switch|Breakaway cable clip")
    b("Breakaway cable clip","hitch",HX-9.5,HX-7.5,yd(HX-8.5)-1,yd(HX-8.5)+1,-4.2,-1.8)
    py=yr(HX-14); b("Plug holder","hitch",HX-16,HX-12,py-2,py+2,-6,-2); b("7-pin plug","hitch",HX-15.4,HX-12.6,py-1.2,py+1.2,-2,2.5)
    run("7-pin cord","chain",.3,[(HX-14,py,2.5),(HX-14,py,4.5),(HX-19,py+4.5,5),(HX-24,yr(HX-25.75)+.5,2.5),(HX-25.75,yr(HX-25.75),-3.3)],"7-pin plug|7-pin junction box")
def seg(p,k=.5):
    for a,c in zip(p,p[1:]):
        m=max(1,int(math.dist(a,c)/k))
        for i in range(m+1): yield tuple(a[j]+(c[j]-a[j])*i/m for j in range(3))
OKP={frozenset(q) for q in (("well","tire"),("tire","axle"),("axle","frame"),("bath","well"),("axle","axle"),("well","axle"),("sofa","heat"),("sofa","well"),("slide","slide"))}
if __name__=="__main__":
    for p in PL:
        B,N=build(p); bad=[]; n=list(B)
        for i,a in enumerate(n):
            for c in n[i+1:]:
                (g,q),(h,w)=B[a],B[c]
                if frozenset((g,h)) in OKP or "cover" in (g,h) and (a+c).count("cap box"): continue
                o=[min(q[2*k+1],w[2*k+1])-max(q[2*k],w[2*k]) for k in range(3)]
                if min(o)>.03: bad.append((a,c,[round(v,1) for v in o]))
        S={k:list(seg(v[2])) for k,v in N.items()}; nm=list(N)
        for a in nm:
            for c,(h,q) in B.items():
                if c in N[a][3] or h=="cover": continue
                d,at=min((math.dist(t,[min(max(t[k],q[2*k]),q[2*k+1]) for k in range(3)]),t) for t in S[a])
                if d<N[a][1]-.03: bad.append((a,c,round(N[a][1]-d,2),[round(v,1) for v in at]))
            for c in nm[nm.index(a)+1:]:
                if c in N[a][3] or a in N[c][3]: continue
                d,at=min((math.dist(t,u),t) for t in S[a] for u in S[c][::2])
                if d<N[a][1]+N[c][1]: bad.append((a,c,round(N[a][1]+N[c][1]-d,2),[round(v,1) for v in at]))
        bl=lambda x:I(list(zip(p["base_xs"],[-10,-18,-18,-18,-7,3])),x)
        for j in [k for k in B if B[k][0]=="jack"]:      # folded jacks stay above the belly, and nothing is in the way when they open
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
                if z<5 or not 1.2<x<p["length"]-1.2 or a in ("Furnace air in and exhaust","AC drain"): continue
                o=abs(y-48); lim=min(hf(x),hf(x)-1.3*(z+r-(tp(x)-cz(x)))) if z+r>tp(x)-cz(x) else hf(x)
                if o+r>lim+.05 or z+r>tp(x)+.05: bad.append((a,"OUTSIDE SKIN",round(o+r-lim,2),[round(v,1) for v in t])); break
        # nothing may cross the open room: below the windows every pipe and wire has to be inside a piece of furniture, or within 3 in of a wall
        room=[(*i["x"],*i["y"],99) for i in p["items"]]+[(*q[:4],q[5]) for h,q in B.values() if h in ("cover","well")]
        inside=lambda x,y,z:any(q[0]-.8<=x<=q[1]+.8 and q[2]-.35<=y<=q[3]+.35 and z<=q[4] for q in room)
        for a in nm:
            hit=[t for t in S[a] if .3<=t[2]<=54 and 2<t[0]<p["nose_from"]-3 and abs(t[1]-48)<hf(t[0])-3 and not (inside(t[0],t[1]-N[a][1],t[2]) and inside(t[0],t[1]+N[a][1],t[2]))]
            if hit: bad.append((a,"IN THE OPEN ROOM",len(hit)//2,"in, from",[round(v,1) for v in hit[0]],"to",[round(v,1) for v in hit[-1]]))
        up=[k for k in N if "drain" in k.lower() or "outlet" in k or "drop" in k for z in [[q[2] for q in N[k][2]]] if any(b>=a for a,b in zip(z,z[1:]))]
        gal=lambda k:round((lambda q:(q[1]-q[0])*(q[3]-q[2])*(q[5]-q[4])/231*.92)(B[k][1]))
        OUT[p["id"]]=dict(name=p["name"],parts=len(B),runs=len(N),clashes=bad,uphill_drains=up,gallons={k:gal(k+" tank") for k in ("Fresh","Gray","Black")},boxes={k:dict(g=g,q=q) for k,(g,q) in B.items()},pipes={k:dict(g=v[0],r=v[1],p=v[2]) for k,v in N.items()})
        print("==",p["id"],"parts",len(B),"runs",len(N),"gallons",OUT[p["id"]]["gallons"],"uphill",up,"CLASHES",len(bad)); [print("  ",*x) for x in bad]
    (R/"plans/systems.json").write_text(json.dumps(OUT))






