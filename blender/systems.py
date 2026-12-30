"""Close-ups of the pipes, tanks, wires and solar, from plans/systems.json.
blender -b --factory-startup --python systems.py -- <plan> <under|water|power|front|solar|bath> [quick]   Writes ../media/<plan>-sys-<shot>.png"""
import bpy,bmesh,sys,json,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam
A=sys.argv[sys.argv.index("--")+1:]; ID,SHOT=A[:2]; Q="quick" in A; IN=.0254; OUT=kam.H.parent/"media"; D=json.loads((kam.H.parent/"plans/systems.json").read_text(encoding="utf8"))[ID]; P=kam.PLANS[ID]; L=P["length"]; B,N=D["boxes"],D["pipes"]
sc=kam.clear(); OUTSIDE=SHOT in ("solar","front","jacks")
if OUTSIDE:
    G=kam.outside(ID)
    for q in G["opened"]+G["aco"]: q.hide_render=SHOT!="front"
    if SHOT=="front":
        for q in G["shut"]+G["acs"]: q.hide_render=True
    if ID!="R":
        for q in G["sl"]: q.hide_render=True
    M0=G["M"]; b=[o for o in G["new"] if o.name.startswith("Body")][0]; bv=b.modifiers.new("b","BEVEL"); bv.width=.9*IN; bv.segments=4; bv.limit_method="ANGLE"; bv.angle_limit=math.radians(9); bv.harden_normals=True; [setattr(f,"use_smooth",True) for f in b.data.polygons]
def mat(n,c,r=.4,m=0,coat=0,tr=0,bump=0):
    q=bpy.data.materials.new(n); q.use_nodes=True; t=q.node_tree; p=t.nodes["Principled BSDF"].inputs; p["Base Color"].default_value=(*c,1); p["Roughness"].default_value=r; p["Metallic"].default_value=m; p["Coat Weight"].default_value=coat; p["Transmission Weight"].default_value=tr
    if bump: z=t.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=bump; z.inputs["Detail"].default_value=6; b_=t.nodes.new("ShaderNodeBump"); b_.inputs["Strength"].default_value=.12; b_.inputs["Distance"].default_value=.002; t.links.new(z.outputs[0],b_.inputs["Height"]); t.links.new(b_.outputs[0],t.nodes["Principled BSDF"].inputs["Normal"])
    return q
M=dict(frame=mat("Mill aluminum",(.62,.63,.64),.34,1,bump=60),axle=mat("Axle steel",(.03,.03,.032),.45,.3),tire=mat("Tire",(.018,.018,.018),.85,bump=90),fresh=mat("Blue PEX",(.015,.12,.62),.3,coat=.4),hot=mat("Red PEX",(.62,.02,.015),.3,coat=.4),gray=mat("White PVC",(.8,.8,.78),.32,coat=.3),black=mat("Black ABS",(.02,.02,.022),.32,coat=.4),gas=mat("Gas pipe",(.72,.48,.03),.4),elec=mat("Orange wire",(.8,.22,.02),.4),heat=mat("Duct",(.55,.56,.57),.3,1),ac=mat("AC line",(.86,.87,.86),.5),steel=mat("Stainless",(.62,.62,.62),.24,1),tankw=mat("Tank plastic",(.78,.79,.77),.42,tr=.12,bump=8),tankb=mat("Black tank",(.028,.028,.03),.45,bump=8),box=mat("Gray case",(.13,.14,.15),.42),lite=mat("White case",(.82,.82,.8),.35,coat=.2),blue=mat("Blue case",(.01,.09,.3),.35),cop=mat("Copper",(.8,.35,.18),.25,1),floor=mat("Honeycomb panel",(.75,.76,.74),.5),wood=mat("Birch ply",(.62,.46,.29),.5,bump=20),red=mat("Red cap",(.65,.02,.01),.35),rub=mat("Black rubber",(.02,.02,.02),.7),grnd=mat("Studio floor",(.40,.43,.45),.75),skin=mat("Wall panel",(.80,.81,.80),.45),org=mat("Label",(.75,.2,.03),.5))
def obj(n,me,m,bev=0,smooth=False):
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m])
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev*IN; b.segments=4; b.limit_method="ANGLE"; b.harden_normals=True; smooth=True
    if smooth: [setattr(f,"use_smooth",True) for f in me.polygons]
    return o
def box(n,q,m,bev=.15):
    x0,x1,y0,y1,z0,z1=q; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); me=bpy.data.meshes.new(n)
    for v in bm.verts: v.co=Vector((x0+(x1-x0)*(v.co.x+.5),y0+(y1-y0)*(v.co.y+.5),z0+(z1-z0)*(v.co.z+.5)))*IN
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return obj(n,me,m,min(bev,min(x1-x0,y1-y0,z1-z0)*.45))
def cyl(n,c,r,h,m,ax="Z",bev=.1,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=r*IN,radius2=(r if r2 is None else r2)*IN,depth=h*IN); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=obj(n,me,m,bev); o.location=Vector(c)*IN; o.rotation_euler={"Z":(0,0,0),"X":(0,math.pi/2,0),"Y":(math.pi/2,0,0)}[ax]; return o
def tube(n,pts,r,m,bend=2.2):
    """a pipe with real bends and a clamp or fitting at each end"""
    p=[Vector(q) for q in pts]; o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        k=min(max(bend,r*2.2),(b-a).length*.45,(c-b).length*.45); s,e=b+(a-b).normalized()*k,b+(c-b).normalized()*k; o+=[(1-t)**2*s+2*t*(1-t)*b+t*t*e for t in [i/8 for i in range(9)]]
    o.append(p[-1]); cu=bpy.data.curves.new(n,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r*IN; cu.bevel_resolution=8; s=cu.splines.new("POLY"); s.points.add(len(o)-1)
    for q,v in zip(s.points,o): q.co=(*(v*IN),1)
    s.use_smooth=True; cu.materials.append(M[m]); sc.collection.objects.link(bpy.data.objects.new(n,cu))
    for a,b in ((p[0],p[1]),(p[-1],p[-2])):
        d=(b-a).normalized(); q=cyl(n+" fitting",(0,0,0),r*1.32,r*2.4,"cop" if m in ("fresh","hot") else "rub" if m in ("gray","black") else "steel",bev=.06); q.location=(a+d*r*1.4)*IN; q.rotation_euler=d.to_track_quat("Z","Y").to_euler()
G2={"fresh":"fresh","hot":"hot","gray":"gray","black":"black","gas":"gas","elec":"elec","heat":"heat","ac":"ac"}
def part(n,q):
    x0,x1,y0,y1,z0,z1=q; cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; g=B[n]["g"]
    if g=="tire": 
        ax="Z" if "Spare" in n else "Y"; r=(x1-x0)/2; w=(z1-z0) if ax=="Z" else (y1-y0); cyl(n,(cx,cy,cz),r,w,"tire",ax,bev=1.4); [cyl(n+" groove",(cx,cy+(k if ax=="Y" else 0),cz+(k if ax=="Z" else 0)),r+.02,.25,"rub",ax,bev=.02) for k in (-1.8,0,1.8)]; cyl(n+" rim",(cx,cy,cz),r*.56,w+.12,"steel",ax,bev=.4); cyl(n+" hub",(cx,cy,cz),r*.2,w+.6,"axle",ax,bev=.2); return
    if n.startswith("Axle") and "arm" not in n: box(n,q,"axle",.3); return
    if "tank" in n and g in("fresh","gray","black"):
        m="tankb" if g=="black" else "tankw"; box(n,q,m,1.1)
        for k in range(1,5): x=x0+(x1-x0)*k/5; box(n+" rib",(x-.35,x+.35,y0-.12,y1+.12,z0-.12,z1-.6),m,.12)
        for k in (.25,.75): y=y0+(y1-y0)*k; box(n+" strap",(x0-.5,x1+.5,y-.75,y+.75,z0-.3,z0-.16),"frame",.05)
        return
    if n=="Water heater": box(n,q,"lite",.5); box("Heater door",(x0+.8,x1-.8,y1-.1,y1+.2,z0+.8,z1-.8),"lite",.2); cyl("Heater valve",(x0+2,y0-.4,z1-3),.7,1,"cop","Y"); box("Heater label",(x0+4,x1-3,y0-.03,y0,z0+3,z0+7),"org",.02); [box("Heater slot",(x0+3,x1-3,y0-.05,y0+.05,z,z+.35),"rub",.05) for z in (z1-2.2,z1-3.1,z1-4)]; return
    if n=="Water pump": cyl(n,(cx+1.4,cy,cz),1.9,x1-x0-3.2,"box","X",.3); box("Pump head",(x0,x0+3.4,y0+.4,y1-.4,z0+.6,z1-.6),"rub",.4); box("Pump foot",(x0+1,x1-1,y0,y1,z0,z0+.4),"rub",.15); return
    if n=="Battery":
        box(n,q,"blue",.4); box("Battery lid",(x0-.1,x1+.1,y0-.1,y1+.1,z1-1.2,z1-.9),"box",.05); [ (cyl("Terminal",(x,cy,z1+.35),.45,.9,"cop"),cyl("Terminal cap",(x,cy,z1+.9),.7,.5,c)) for x,c in ((x0+3,"red"),(x1-3,"rub"))]; box("Battery label",(x0+3.5,x1-3.5,y0-.03,y0,z0+2,z1-3),"lite",.02); return
    if n=="Inverter-charger": box(n,q,"blue",.35); [box("Fin",(x0+.7,x1-.7,y0-.25,y0,z0+2+k*1.1,z0+2.35+k*1.1),"box",.05) for k in range(6)]; box("Inverter face",(x0+1,x1-1,y0-.08,y0,z1-7,z1-3),"box",.1); cyl("Inverter light",(cx,y0-.1,z1-2),.25,.2,"org","Y",.03); return
    if n=="Breaker panel": box(n,q,"lite",.25); box("Panel door",(x0+.7,x1-.7,y0-.3,y0,z0+1,z1-1),"box",.15); [box("Breaker",(x0+1.4+k*1.05,x0+2.1+k*1.05,y0-.6,y0-.25,cz-.8,cz+1),"rub",.08) for k in range(5)]; return
    if n.startswith("Propane tank"): cyl(n,(cx,cy,(z0+z1)/2-.5),(x1-x0)/2-.05,z1-z0-1,"lite","Z",2.6); cyl("Collar",(cx,cy,z1+1),(x1-x0)*.3,3.2,"lite","Z",.1); cyl("Valve",(cx,cy,z1+1.6),.9,3.4,"cop","Z",.1); cyl("Valve knob",(cx,cy,z1+3.8),1.3,.7,"box","Z",.15); return
    if n=="AC outside unit": box(n,q,"lite",.6); cyl("Fan ring",(x1+.05,cy-4,cz),8.4,.4,"box","X",.1); [box("Grille",(x1+.2,x1+.35,cy-12,cy+4,cz-8+k*1.6,cz-7.75+k*1.6),"lite",.05) for k in range(11)]; return
    if n=="AC inside unit": box(n,q,"lite",1.2); box("AC slot",(x0+2,x1-2,y1-1.6,y1+.05,z0+.2,z0+1.3),"box",.2); return
    if n=="Furnace": box(n,q,"heat",.25); [box("Furnace slot",(x0+2+k*1.4,x0+2.7+k*1.4,y1-.05,y1+.06,z0+2,z1-2),"rub",.05) for k in range(6)]; return
    if n=="Toilet": box("Toilet base",(x0+1.5,x1-1.5,y0+2,y1-1.5,z0,z0+13),"lite",2.2); cyl("Toilet seat",(cx,cy+2,z0+15.6),(x1-x0)/2,1.6,"lite","Z",.6); box("Toilet lid",(x0+.8,x1-.8,y0,y0+2.6,z0+13,z1+11),"lite",.8); return
    if n=="Sink": box(n,(x0,x1,y0,y1,z1-6,z1),"steel",.8); return
    if n=="Cooktop": box(n,(x0,x1,y0,y1,z1-3,z1-.2),"rub",.3); return
    box(n,q,{"frame":"frame","axle":"axle","jack":"box","steel":"steel","elec":"box","heat":"heat","ac":"lite","bath":"lite","appl":"steel","gas":"lite"}.get(g,"lite"),.18)
if SHOT=="offroad":
    O_=json.loads((kam.H.parent/"plans/offroad.json").read_text(encoding="utf8"))[ID]["boxes"]; [B.pop(n) for n in list(B) if n.startswith("Axle")]
    for n in O_:
        if n.endswith(" (moved)"): B[n[:-8]]=dict(g=B[n[:-8]]["g"],q=O_[n]["q"])
    M["arm"]=mat("Swing arm",(.62,.16,.02),.4); M["bag"]=mat("Air bag",(.02,.2,.26),.55)
    for n,v in O_.items():
        q=v["q"]
        if "arm" in n: y=(q[2]+q[3])/2; box(n,(q[0],q[1],y-1.9,y+1.9,-15.6,-12.2),"arm",.6); cyl(n+" pivot",(q[1]-1.6,y,-12.5),1.9,8,"steel","Y",.3); cyl(n+" hub",(q[0]+1.9,(10 if y<48 else 86),-14),1.4,14,"steel","Y",.2)
        elif "bag" in n: [cyl(n,((q[0]+q[1])/2,(q[2]+q[3])/2,-15+k*2),3.2,1.95,"bag","Z",.7) for k in range(3)]
        elif "pump" in n: cyl("Air tank",((q[0]+q[1])/2,(q[2]+q[3])/2,-10),3.6,13,"bag","X",1.2); box("Air pump",(q[0]+3,q[0]+9,q[2]+1,q[3]-1,-6.4,-4.4),"box",.3)
SETS=dict(offroad=(("frame","axle","tire","jack","fresh","gray","black","gas"),("fresh","hot","gray","black","gas","heat")),under=(("frame","axle","tire","jack","fresh","gray","black","gas"),("fresh","hot","gray","black","gas","heat")),water=(("frame","fresh","gray","black","hot","steel"),("fresh","hot","gray","black","gas")),power=(("elec","frame"),("elec",)),bath=(("bath","black","gray","frame"),("black","gray","fresh","hot")),front=(("gas","ac"),("gas","ac")),solar=((),()),jacks=((),()))
boxes,pipes=SETS[SHOT]
for n,v in B.items():
    if v["g"] in boxes and not(OUTSIDE and n.startswith(("Sealed","Propane"))) and not (SHOT in("water","power","bath") and v["g"]=="tire") and not(SHOT=="power" and n.startswith("Sealed")): part(n,v["q"])
for n,v in N.items():
    if SHOT=="water" and any(k in n for k in ("bathroom","shower","toilet","Toilet","Bathroom","Shower","Black","furnace")) or SHOT=="bath" and any(k in n for k in ("kitchen","Kitchen","heater","City","pump")): continue
    if v["g"] in pipes and not OUTSIDE: tube(n,v["p"],v["r"],G2[v["g"]])
cd=bpy.data.cameras.new("C"); cd.clip_start=.02; cd.clip_end=200; cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam
def aim(p,q,l): cam.location=Vector(p)*IN; cam.rotation_euler=(Vector(q)*IN-cam.location).to_track_quat("-Z","Y").to_euler(); cd.lens=l; cd.dof.use_dof=True; cd.dof.focus_distance=(Vector(q)-Vector(p)).length*IN; cd.dof.aperture_fstop=4 if OUTSIDE else 5.6
def area(p,q,s,e,c=(1,1,1)):
    d=bpy.data.lights.new("Light","AREA"); d.size=s*IN; d.energy=e; d.color=c; o=bpy.data.objects.new("Light",d); sc.collection.objects.link(o); o.location=Vector(p)*IN; o.rotation_euler=(Vector(q)*IN-o.location).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False
c=lambda n:[(B[n]["q"][i]+B[n]["q"][i+1])/2 for i in (0,2,4)]
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(.82,.88,.94,1); bg.inputs[1].default_value=.55
# the shell around a close-up: floor panel and the wall behind it
half=lambda x:max((h for a_,h in P["outline"] if abs(a_-x)<40),default=44)
if SHOT in ("water","power","bath"):
    M["clear"]=mat("Clear floor",(.80,.88,.90),.05,tr=1); M["wallc"]=mat("Cabinet back",(.30,.34,.36),.6)
    H_=max(h for _,h in P["outline"]); sd=1 if SHOT!="bath" else -1; wl=sorted((48+sd*(H_-1.5),48+sd*H_)); box("Wall panel",(-60,L+60,*wl,-60,110),"wallc",.1)
    g0,g1=next(i_ for i_ in P["items"] if i_["k"]=="galley")["x"]
    if SHOT=="bath": M["clear"].node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value=1.12; box("Clear floor",(2,L-14,48-H_+1.5,48+H_-1.5,-.5,0),"clear",.1)
    else: box("Floor panel",(-60,L+60,48-H_-10,48+H_-1.5,-2,0),"wood" if SHOT=="water" else "floor",.1)
    if SHOT=="water" or SHOT=="power" and ID!="R":       # the kitchen cabinet, front taken off
        box("Counter",(g0-.5,g1+.5,68,48+H_-1.5,36,37.2),"lite",.3); box("Cabinet side",(g0-.7,g0,70,48+H_-1.5,0,36),"wood",.1); box("Cabinet side",(g1,g1+.7,70,48+H_-1.5,0,36),"wood",.1)
if SHOT in ("under","offroad"):       # seen from below: floor panel overhead
    o=P["outline"]; v=[(x,48-h+1.5) for x,h in o]+[(x,48+h-1.5) for x,h in o[::-1]]; k=len(v); me=bpy.data.meshes.new("Floor"); me.from_pydata([(x*IN,y*IN,z*IN) for z in (-2,0) for x,y in v],[],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]); obj("Floor panel",me,"floor")
    aim((L+30,-120,-96),(L*.50,50,-10),30); area((L*.5,-160,-140),(L*.5,48,-8),160,420); area((L+80,200,-150),(L*.5,48,-8),160,300,(1,.93,.85)); area((-120,40,-120),(L*.4,48,-8),140,220,(.8,.9,1)); bg.inputs[1].default_value=.8
elif SHOT=="water": x=(g0+g1)/2; aim((x+22,-6,42),(x+3,82,17),35); area((x-60,0,80),(x,84,14),50,42); area((x+60,10,50),(x,84,10),50,24,(1,.88,.75)); area((x,72,35.5),(x,84,5),30,5,(1,.9,.8))
elif SHOT=="power":
    if ID=="R": box("Bunk wall",(227.6,229,8,88,0,29),"wood",.1); box("Shelf",(229,243,11,50,3.4,4.3),"wood",.1)      # front storage, skin taken off
    if ID=="R": aim((318,-40,62),(214,52,24),27); area((290,-30,80),(234,30,10),40,34)
    else: x=(g0+g1)/2; aim((x+12,-14,52),(x+2,84,36),30)
    x=(g0+g1)/2 if ID!="R" else 80; area((x-60,0,90),(x,86,26),50,45); area((x+60,10,50),(x,86,20),50,24,(1,.88,.75))
elif SHOT=="bath": t=c("Toilet"); aim((t[0]+46,124,30),(t[0]-4,38,-1),30); area((t[0]-60,120,80),(t[0],20,4),60,60); area((t[0]+80,100,40),(t[0],30,-6),50,34,(1,.88,.75)); area((t[0],130,-40),(t[0],45,-10),60,26)
elif SHOT=="solar":
    so=G["SOL"]; x=sum((a+b_)/2 for a,b_,_,_ in so)/len(so); top=80; aim((L+36,-96,150),(x+18,46,top-4),42)
elif SHOT=="jacks":      # low at the back corner: the two back jacks down
    G["open_jacks"]([i for i,(q,_) in enumerate(G["JK"]) if q[0]<60]); aim((-20,-30,-24),(34,42,-18),29); area((20,-60,-24),(50,40,-14),50,28); area((-30,60,-24),(50,50,-14),40,16)
elif SHOT=="front": aim((L+96,-92,44),(L+10,30,2),44); G["box"]("AC unit",*B["AC outside unit"]["q"],"white",.5)
if OUTSIDE:
    AS=Path(__import__("os").environ.get("KAM_ASSETS","S:/kammper-work")); t=w.node_tree; e=t.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(str(AS/"hdri/golden_gate_hills_8k.hdr")); mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,math.radians(60)); co=t.nodes.new("ShaderNodeTexCoord"); t.links.new(co.outputs["Generated"],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1
    P0=M0["white"].node_tree.nodes["Principled BSDF"].inputs; P0["Base Color"].default_value=(.78,.78,.765,1); P0["Coat Weight"].default_value=.5
    bpy.ops.mesh.primitive_plane_add(size=60,location=(3,1.2,-28*IN)); g=mat("Gravel",(.33,.31,.28),.95,bump=30); bpy.context.object.data.materials.append(g)
kam.gpu(48 if Q else 300,*((1200,675) if Q else (2560,1440))); sc.view_settings.exposure=.1 if OUTSIDE else .1 if SHOT in ("under","offroad") else -.25
sc.render.filepath=str(OUT/f"{'q-' if Q else ''}{ID}-sys-{SHOT}.png"); bpy.ops.render.render(write_still=True); print("DONE sys",ID,SHOT)
