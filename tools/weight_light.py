"""Light Kammper: item by item weight list for all four layouts, old and new, with the new outside parts.
python -X utf8 tools/weight_light.py -> plans/weights-light.json.   Every number is an estimate (basis says 'guess' where it is less than that). Nothing is tuned to a target.
Old list = exports/camper-v12-weights.json (the item lists) + the 55 lb that the old plans/weights.json carried over v12 in 'Frame and wheels' (source of the 55 is not written down anywhere).
Loaded (a) = ready to camp: 20 gal fresh water, two full propane tanks, normal packing.  Loaded (b) = travel light: fresh tank empty, 160 lb less packed."""
import json,os
from pathlib import Path
FRIDGE_LB=int(os.environ.get("KAM_FRIDGE",134))      # ONE constant: the 8 cu ft propane fridge, listings run 122 to 150 lb. KAM_FRIDGE=122 (or 150) prints the table for another weight and writes nothing.
R=Path(__file__).resolve().parents[1]; X=R.parent/"exports"
PL={p["id"]:p for p in json.loads((R/"plans/plans.json").read_text())["plans"]}; V12=json.loads((X/"camper-v12-weights.json").read_text()); CUR=json.loads((R.parent/"_before-light-2026-12-29/plans/weights.json").read_text())      # the old (heavy) totals, kept in the backup folder
SYS=json.loads((R/"plans/systems.json").read_text()); VEH=json.loads((R/"plans/vehicles.json").read_text())["light"]
RATE=dict(roof_old=1.6,roof_new=1.2)       # lb per sq ft, from the designer's 'no spray-on liner' and the plain skin
def bx(pid,n):
    q=SYS[pid]["boxes"][n]["q"]; return round((q[0]+q[1])/2,1)
def build(pid):
    p=PL[pid]; L=p["length"]; HX=L+p["tongue"]; fixed=pid=="R"; ax=sum(p["axles"])/2; base=json.loads(json.dumps(V12[pid]["items"])); areas=V12[pid]["areas"]
    I=[]      # group, name, old, new, x, why, basis
    def add(g,n,old,new,x,why,basis="estimate"): I.append(dict(group=g,name=n,old=round(old,1),new=round(new,1),x=round(x,1),why=why,basis=basis))
    for i in base:
        n=i["name"]; o=i["lb"]; w=o; why="unchanged"; bs="maker" if "maker" in i.get("src","") else "estimate"
        if n.startswith("Roof with bed liner"):
            n="Roof, plain fiberglass skin (was: with bed liner)"; o=round(areas["roof"]*RATE["roof_old"]); w=areas["roof"]*RATE["roof_new"]; why=f"{areas['roof']} sq ft: 1.6 lb per sq ft with the liner, 1.2 without it (the designer, 2026-12-29; the 0.4 is our guess)"; bs="guess"
        add(i["group"],n,o,w,i["x"],why,bs)
    g=lambda s:next(t for t in I if t["name"].startswith(s))
    # positions from the drawing (2026-12-29): the v12 list still had some of these where an older layout had them
    q_=SYS[pid]["boxes"]; C_=lambda n:(q_[n]["q"][0]+q_[n]["q"][1])/2; mid=lambda *k:(lambda v:sum(v)/len(v))([sum(i["x"])/2 for i in p["items"] if i["k"] in k]); js=[C_(n) for n in q_ if q_[n]["g"]=="jack"]; ai,ao=C_("AC inside unit"),C_("AC outside unit")
    wt=.36*(C_("Fresh tank")+C_("Gray tank")+C_("Black tank"))/3+.28*C_("Water heater")+.04*C_("Water pump")+.32*(C_("Water heater")+C_("Gray tank"))/2      # a third empty tanks, the heater, the pump, the rest pipes between them (split is a guess)
    for k_,x_ in {"Fresh water, 20 gal":C_("Fresh tank"),"Furnace":.8*C_("Furnace")+.2*L/2,"Split AC, inside":.55*ai+.45*(ai+ao)/2,"Split AC, outside":ao,"Two 20 lb propane":C_("Propane tank 1"),"Dinette":mid("bench","table"),"Two sofas":mid("sofa","ubench","table"),"Water heater, pump":wt,"Blowout tank":wt,"Four scissor":sum(js)/len(js),"Wet bath":mid("wc","shower")}.items():
        for t in I:
            if t["name"].startswith(k_): t["x"]=round(x_,1)
    t=g("Two 20 lb propane"); t.update(name="Two 20 lb propane tanks, aluminum, full",new=t["old"]-6,basis="estimate",why="aluminum tanks (the designer, 2026-12-29): about 14 lb each empty (a Worthington listing), steel about 17 as counted before, so 3 lb less each")
    if fixed:      # the axle pair moved (plans.json: axles 101 and 131, was 102 and 132 in v12): the parts that ride on the axles move with it (tanks, tire covers and the rest stay on their own positions)
        for t in I:
            if t["name"].startswith(("Two rubber torsion axles","Four wheels","Tire panels")): t["x"]=round(t["x"]+(ax-117),1)
    # cuts. Slide-outs: the five from vehicles.json. Fixed bed: the same PERCENT where the part is the same kind of thing, the same pounds where it is the same part.
    cab_s=290+140; cab_cut_pct=190/cab_s; sof_pct=105/(120+185)
    pool=(g("Cabinets and wall panels")["old"],g("Flooring, trim, ceiling")["old"])
    for s in ("Cabinets and wall panels","Flooring, trim, ceiling"):
        t=g(s); t.update(new=round(t["old"]*(1-cab_cut_pct),1),basis="guess",why=f"cabinets and trim cut {round(cab_cut_pct*100)}%: the slide-out cut of 190 lb is {round(cab_cut_pct*100)}% of its cabinets+trim ({cab_s} lb); same percent here"+(f", so {round(sum(pool)*cab_cut_pct)} lb on this layout's bigger {sum(pool)} lb" if fixed else ""))
    t=g("Bunks and bunk mattresses"); t.update(new=round(t["old"]*(1-sof_pct),1),why=f"bunks and sofas cut {round(sof_pct*100)}% (105 lb of 305 lb in the slide-outs)",basis="guess")
    if fixed: t=g("Dinette"); t.update(new=round(t["old"]*(1-sof_pct),1),why=f"same {round(sof_pct*100)}% as the sofas in the slide-outs (fixed bed has a dinette, no sofas)",basis="guess"); g("Queen bed base and mattress").update(why="no cut: the 120 lb slide-out box cut does not apply, and no number exists for a fixed bed platform")
    else:
        t=g("Two sofas and table"); t.update(new=round(t["old"]*(1-sof_pct),1),why=f"bunks and sofas cut {round(sof_pct*100)}%",basis="guess"); t=g("Slide-out box"); t.update(new=t["old"]-120,why="slide-out box 120 lb lighter (vehicles.json, slide-outs only)",basis="guess")
    # battery, inverter, charger, solar: 250 -> 130 lb (vehicles.json), split into rough parts so the 130 can be judged; positions follow the boxes in plans/systems.json
    t=g("Battery, inverter"); I.remove(t); pc={"U":[74.75,103.25,131.75],"L":[74.75,103.25,131.75],"R":[118.85,118.85,74.75],"S":[126.35,126.35,80.75]}[pid]; sy=SYS[pid]["boxes"]
    def bc(*ns): return round(sum((sy[n]["q"][0]+sy[n]["q"][1])/2 for n in ns)/len(ns),1)
    wall=[n for n in sy if n.startswith(("Main battery switch","Fuse block","Solar charge controller"))]
    parts=[("Three 200 W solar panels with frames, rails and roof wiring (about 24 lb each)",72,round(sum(pc)/3,1),"estimate: 58.7 x 27.5 in rigid panels run about 24 lb"),
           ("Battery, about 100 Ah lithium (half the old volume)",24,bc("Battery"),"guess"),
           ("Inverter-charger, about 2000 W",24,bc("Inverter-charger"),"guess"),
           ("Charge controller, battery switch, fuse block",6,bc(*wall),"guess"),
           ("Heavy battery and inverter cables",4,bc("Battery","Inverter-charger"),"guess")]
    for n_,lb_,x_,bs_ in parts: add("Systems",n_,t["old"]*lb_/130,lb_,x_,"part of the old 'Battery, inverter, charger, solar' line (250 lb), cut to 130 lb in total (vehicles.json); the old split was not recorded, so the old weights here are pro rata. The drawings show the smaller battery",bs_)
    t=g("Fridge"); t.update(name="Fridge, 8 cu ft propane, tall, freezer on top (listings run 122 to 150 lb)",new=FRIDGE_LB,x=bc("Fridge"),why=f"the designer chose the 8 cu ft 2-way propane fridge for all four layouts. Cutout 59 7/8 x 23 1/2 x 24 in. {FRIDGE_LB} lb is the middle of the listings (122 to 150); not confirmed by the maker",basis="guess")
    t=g("Spare wheel"); t.update(x=bc("Spare tire"),why="unchanged weight; position now follows the drawing"+(" (moved forward on the fixed bed)" if fixed else ""))
    if fixed: t=g("Small air pump and bottle jack"); t.update(x=241,why="rides in the front storage on the fixed bed, to keep over 10% on the hitch with the back window in (2026-12-30)")
    # carry-over so the old column matches plans/weights.json
    add("Frame and wheels","Carried over from plans/weights.json (+55 lb over v12, reason not written down)",55,55,L/2,"kept so the old total matches plans/weights.json","carried over")
    # new outside parts. old = 0
    ycl=lambda n:bx(pid,n)
    hl=SYS[pid]["boxes"]["Sewer hose tube"]["q"]; tube_in=round(hl[3]-hl[2]); aw=(62,183) if fixed else (62,162); awl=(aw[1]-aw[0])/12
    CU=3*.0795+.0504; INS=.084; JK=.175; ENDS=2.4; CORD=round((CU+INS+JK)*15+ENDS,1)
    N=[("Inside","Fire extinguisher by the entry door, with bracket",5.0,ycl("Fire extinguisher"),"2 1/2 lb dry powder type, about 5 lb in all (estimate; the designer, 2026-12-29)","estimate"),
       ("Inside","Aluminum mud tray inside the entry door",5.0,sum(p["door"])/2,"about 24 x 24 in of 1/16 in diamond plate with a rim (estimate; the designer, 2026-12-29)","estimate"),
       *([("Inside","Seat back board with Velcro",4.0,91,"1/2 in light plywood, 29 x 21 in (estimate; the designer, 2026-12-29)","estimate")] if fixed else []),
       ("Inside","Coat hooks by the entry door",1.5,sum(p["door"])/2,"wood rails with metal hooks (estimate; the designer, 2026-12-29)","estimate"),
       ("Body","Screen door in the entry door",12.0,sum(p["door"])/2,"thin aluminum frame and mesh, about 24 x 70 in (estimate; the designer, 2026-12-29)","estimate"),
       ("Systems","Outside outlet on the door side, box, flush door and wire",2.5,ycl("Outside plug box"),"ground-fault outlet, box and about 25 ft of wire (estimate; the designer, 2026-12-29)","estimate"),
       ("Systems","Fresh water fill and city water: two round caps, fill neck, city fitting, check valve",2.0,ycl("Fill cap box"),"two flush round caps in the hookup row, no separate door any more (guess)","guess"),
       ("Systems","Fresh fill hose, 1.25 in, about 6 ft, and vent tube",1.6,ycl("Fill cap box")-8,"1.25 in hose about 0.2 lb per ft plus a small vent tube and clamps (guess)","guess"),
       ("Systems","Water heater vent collar and trim (the 15 x 15 in door is part of the heater kit, in the 125 lb line)",1.0,ycl("Water heater vent collar"),"collar only; kit door assumed already counted (guess)","guess"),
       ("Systems","Black tank rinse: fitting, valve, 6 ft of line",1.5,ycl("Black rinse fitting"),"small garden-hose fitting with check valve (guess)","guess"),
       ("Systems","50 amp inlet and round cap",.6,ycl("50 amp cap box"),"inlet body and weather cap in the hookup row (guess)","guess"),
       ("Systems","Shore power cord, 15 ft of 50 amp, stowed (the designer, 2026-12-29; buyer can pick a longer one)",CORD,ycl("Power cord coil box"),f"from the wire: copper 3 x 6 AWG (0.0795 lb/ft) + 1 x 8 AWG (0.0504) = {CU:.3f} lb/ft x 15 ft = {CU*15:.1f} lb; conductor insulation {INS*15:.1f} lb; outer jacket and filler {JK*15:.1f} lb; two molded ends {ENDS:.1f} lb; total {CORD:.1f} lb (replaces the 12 lb guess)","estimate"),
       ("Systems","32 amp car charger with its heavy wire (estimate from docs/SYSTEMS.md; was never in the totals)",40.0,ycl("Car charger"),"charger about 10 lb plus about 30 lb of heavy copper wire to the breaker panel (estimate)","estimate"),
       ("Systems","Folded sewer hose support, about 20 ft type (guess 24 x 8 x 6 in, 5 lb)",5.0,ycl("Sewer hose support, folded (guess 24 x 8 x 6)"),"stowed in the storage on the door side, away from the power cord and the water gear (both size and weight are guesses)","guess"),
       ("Systems","Fridge gas branch, shutoff, wall vent door and roof flue",6.0,bc("Fridge"),"guess: short gas line, valve, louvered door, duct and roof cap (the designer, 2026-12-29: about 6 lb)","guess"),
       ("Systems","Internet cap with two connections and short cables",1.2,ycl("Internet cap box"),"one round cap, two sockets behind it, 10 ft of cable (guess)","guess"),
       ("Systems","Sewer hose box: sealed tube "+str(tube_in)+" in long, door, seal, drain",round(tube_in/12*.85+2.0,1),ycl("Sewer hose tube"),f"{tube_in} in of 5.5 in thin plastic tube at 0.85 lb per ft, plus door, seal and drain (guess)","guess"),
       ("Systems","Sewer hose, 20 ft kit with fittings and clear elbow",9.0,ycl("Sewer hose tube"),"store-bought 20 ft kits weigh 8 to 10 lb (estimate)","estimate"),
       ("Systems","Outside shower: box, door, valve, 15 ft hose and spray wand",4.0,ycl("Outside shower box"),"(guess)","guess"),
       ("Body","Entry steps: folding double step on a steel frame, two cross tubes, flush door, lights",42.0,ycl("Entry steps, folded"),"double RV step about 32 lb, two 1 1/2 in cross tubes about 5 lb, door, hinges and seal about 5 lb (guess; the designer, 2026-12-29)","guess"),
       *[("Body",f"Skirt storage {n+1}: thin aluminum box, flush door, seal",6.5,(a_+b_)/2,"about 18 x 14 x 10 in (guess; the designer, 2026-12-29)","guess") for n,(s_,a_,b_) in enumerate(PL[pid].get("skirt_doors",[]))],
       ("Body","Rear window, 48 x 18, double pane, with screen",14.0,0 if pid=="R" else 1,"about 6 sq ft at 2.5 lb plus frame, less the wall panel cut out (guess; the designer, 2026-12-30)","guess"),
       *([("Body","Cabinets over the slide-out, 4 light doors, oak trim, light strip",24.0,22,"honeycomb panels, about 15 sq ft at 1.1 lb plus hinges, trim and light (guess; the designer, 2026-12-30)","guess")] if PL[pid].get("over_slide") else []),
       ("Inside","Roller shades with bug screens, every window",12.0,(.45 if pid=="R" else .3)*L,"about 1.5 to 2.5 lb a window (guess; the designer, 2026-12-30)","guess"),
       *[("Inside",f"Seat storage {n+1}: drawer or bin",3.0,sum(q["x"])/2,"thin ply and slides or a lid (guess; the designer, 2026-12-30)","guess") for n,q in enumerate(PL[pid].get("seat_storage",[]))],
       ("Body","Fold-flat grab handle: aluminum bar, hinges, latch, recess liner",2.4,ycl("Grab handle recess"),"26 in aluminum bar about 1.1 lb hollow, plus hinges, latch and a liner in the wall recess (guess)","guess"),
       ("Systems","Light strip under the awning, full length of the case",round(.3*awl,1),(aw[0]+aw[1])/2,f"{round(awl,1)} ft of LED strip in a channel at about 0.3 lb per ft (guess)","guess"),
       ("Systems","License plate holder and plate light",1.0,0,"(guess). The backup camera is already in the 10 lb 'Outside lights and rear camera' line","guess"),
       ("Frame and wheels","Two safety chains with hooks",10.0,HX-20,"5/16 in chain about 1.3 lb per ft, 30 in each with a hook (estimate)","estimate"),
       ("Frame and wheels","Breakaway switch and cable",2.0,HX-26,"typical breakaway kit 1.5 to 2 lb (estimate)","estimate"),
       ("Frame and wheels","7-pin plug, 10 ft cord, junction box and parking holder",4.0,HX-22,"(estimate)","estimate"),
       ("Body","Non-slip roof strips by the fans",1.0,(aw[0]+aw[1])/2+30,"a few 3 in strips (guess)","guess")]
    for gr,n,lb,x,why,bs in N: add(gr,n,0,lb,x,why,bs)
    return I,L,HX,ax
def totals(I,L,HX,ax,water,less):
    it=[dict(t) for t in I]
    for t in it:
        if t["name"].startswith("Fresh water, 20 gal"): t["new"]=0 if not water else t["new"]
        if t["name"].startswith("Food, clothes"): t["new"]-=less
    tot=sum(t["new"] for t in it); cg=sum(t["new"]*t["x"] for t in it)/tot; h=tot*(cg-ax)/(HX-ax); return round(tot),round(h),round(100*h/tot,1),round(cg,1)
OUT={}
for pid in PL:
    I,L,HX,ax=build(pid); empty_old=sum(t["old"] for t in I if t["group"]!="Load for a trip"); empty_new=round(sum(t["new"] for t in I if t["group"]!="Load for a trip"))
    lo=sum(t["old"] for t in I); to,ho,po,_=totals([dict(t,new=t["old"]) for t in I],L,HX,ax,True,0)
    a=totals(I,L,HX,ax,True,0); b=totals(I,L,HX,ax,False,160)
    ba=a[0]-empty_new; bb=b[0]-empty_new
    flag=lambda pc:"under 10%: too little on the hitch" if pc<10 else "over 15%: too much on the hitch" if pc>15 else "ok (10 to 15%)"
    ck=CUR.get(pid,{})
    OUT[pid]=dict(name=PL[pid]["name"],empty_old=round(empty_old),empty_new=empty_new,loaded_a=a[0],loaded_b=b[0],hitch_a=a[1],hitch_a_pct=a[2],hitch_b=b[1],hitch_b_pct=b[2],cg_a=a[3],
        under_5000_a=a[0]<5000,under_5000_b=b[0]<5000,margin_a=5000-a[0],margin_b=5000-b[0],flag_a=flag(a[2]),flag_b=flag(b[2]),load_a=ba,load_b=bb,
        old_check=dict(empty_here=round(empty_old),empty_weights_json=ck.get("empty"),loaded_here=round(lo),loaded_weights_json=ck.get("loaded"),hitch_here=ho,hitch_weights_json=ck.get("hitch")),
        old_vs_light_target=dict(target_empty=VEH["empty"],target_loaded=VEH["loaded"],target_hitch=VEH["hitch"]),items=I)
    print(pid,"empty",round(empty_old),"->",empty_new,"| (a)",a[0],"hitch",a[1],f"{a[2]}%",flag(a[2]),"under5000",a[0]<5000,"| (b)",b[0],"hitch",b[1],f"{b[2]}%",flag(b[2]),"under5000",b[0]<5000,"| old check",round(lo),ck.get("loaded"),ho,ck.get("hitch"))
OUT["note"]="All numbers are estimates, not weighed. 'guess' means less sure than 'estimate'. The 32 amp car charger with heavy wire (40 lb, estimate) is now counted. The charge controller, battery switch and fuse block are in the 250 lb battery/inverter line, not added twice. The drawings still show the older, bigger battery, inverter, fridge and cabinets."
if "KAM_FRIDGE" in os.environ: raise SystemExit(0)      # a what-if table: print only
(R/"plans/weights-light.json").write_text(json.dumps(OUT,indent=1),encoding="utf8")

# the light version is now the main Kammper: write plans/weights.json (same keys as before, so everything that reads it keeps working)
W={}
for pid in PL:
    o=OUT[pid]; gs={}
    for t in o["items"]: gs[t["group"]]=gs.get(t["group"],0)+t["new"]
    d_=o["loaded_a"]-sum(round(v) for v in gs.values()); gs["Inside"]=gs.get("Inside",0)+d_      # rounding: the groups add up to the loaded total
    W[pid]=dict(empty=o["empty_new"],loaded=o["loaded_a"],hitch=o["hitch_a"],hitch_pct=o["hitch_a_pct"],hitch_with_bikes=o["hitch_a"]+66,groups={k:round(v) for k,v in gs.items()},
        loaded_travel=o["loaded_b"],hitch_travel=o["hitch_b"],hitch_travel_pct=o["hitch_b_pct"],
        note=f"Light version. Estimates only, nothing has been weighed. All four layouts use the 8 cu ft tall propane fridge ({FRIDGE_LB} lb; listings run 122 to 150). loaded = ready to camp with 20 gal of water, two full propane tanks and normal packing (over 5,000 lb). loaded_travel = fresh tank empty and 160 lb less packed. hitch_with_bikes adds the same 66 lb as before. The 55 lb carried over from the old totals (reason never written down) is STILL counted in Frame and wheels. Cabinets, slide-out, battery, fridge and roof cuts are targets, not drawn designs. Source: tools/weight_light.py.")
(R/"plans/weights.json").write_text(json.dumps(W,indent=1),encoding="utf8")
