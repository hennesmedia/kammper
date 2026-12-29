"""Campsite pictures.  blender -b --factory-startup --python campsite.py -- <plan> <site> <shot> [quick] [anim name]
Needs Poly Haven files (CC0) in KAM_ASSETS: hdri/, models/, tex/ (see docs/CREDITS.md). Writes ../media/<plan>-<site>-<shot>.png"""
import bpy,sys,os,math,random
from pathlib import Path
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam
A=sys.argv[sys.argv.index("--")+1:]; ID,SITE,SHOT=A[:3]; Q="quick" in A; AS=Path(os.environ.get("KAM_ASSETS","S:/kammper-work")); IN=.0254; OUT=kam.H.parent/"media"; random.seed(7)
SITES=dict(
 alps=dict(h="alps_field",rot=330,ev=1.0,g="aerial_grass_rock",tile=4,grass=1500,lawn=1,tint=(.42,.5,.26),trees=[],plants=("dandelion_01","celandine_01"),rocks=("rock_moss_set_01",),sat=1),
 dusk=dict(h="qwantani_dusk_2",rot=150,ev=.55,g="gravelly_sand",tile=3,grass=3500,tint=(.75,.68,.5),trees=[],plants=("wild_rooibos_bush",),rocks=("namaqualand_boulder_02","namaqualand_boulder_05"),sat=.8,dark=1),
 lake=dict(h="lakeside_sunrise",rot=120,ev=1.0,g="forrest_ground_01",tile=3,grass=5000,tint=(1,1,1),trees=["pine_tree_01"],plants=("fern_02",),rocks=("rock_moss_set_01",),sat=1),
 forest=dict(h="forest_slope",rot=30,ev=1.1,g="forest_leaves_02",tile=3,grass=3500,tint=(.62,.55,.45),trees=["fir_tree_01","fir_sapling_medium"],plants=("fern_02",),rocks=("rock_moss_set_01",),sat=.9),
 hills=dict(h="golden_gate_hills",rot=60,ev=1.0,g="aerial_grass_rock",tile=4,grass=1500,lawn=1,tint=(.55,.52,.3),trees=[],plants=("shrub_04",),rocks=("boulder_01",),sat=1),
 desert=dict(h="goegap_road",rot=0,ev=1.0,g="sandy_gravel_02",tile=3,grass=0,tint=(1,1,1),trees=[],plants=("wild_rooibos_bush",),rocks=("namaqualand_boulder_02","namaqualand_boulder_05"),sat=1))
S=SITES[SITE]; sc=kam.clear(); G=kam.outside(ID); L=G["L"]; hx=G["hx"]; camp=[o for o in G["new"]]; SL=ID!="R"
for q in G["opened"]+G["aco"]: q.hide_render=True
OPEN=SL and "closed" not in A
if SL:
    for q in G["sl"]: q.hide_render=not OPEN
    G["face"].hide_render=OPEN
M=G["M"]
# ---- better paint and glass
def P_(m): return M[m].node_tree.nodes["Principled BSDF"].inputs
P_("white")["Base Color"].default_value=(.78,.78,.765,1); P_("white")["Roughness"].default_value=.32; P_("white")["Coat Weight"].default_value=.5; P_("white")["Coat Roughness"].default_value=.08
P_("roof")["Base Color"].default_value=(.7,.7,.69,1); P_("roof")["Roughness"].default_value=.6
P_("grey")["Base Color"].default_value=(.045,.048,.052,1); P_("grey")["Roughness"].default_value=.38; P_("grey")["Coat Weight"].default_value=.3
P_("glass")["Roughness"].default_value=.02; P_("sol")["Coat Weight"].default_value=1.
P_("amb")["Emission Strength"].default_value=.4; P_("red")["Emission Strength"].default_value=.25; P_("redm")["Emission Strength"].default_value=.25
b=[o for o in camp if o.name.startswith("Body")][0]; bv=b.modifiers.new("b","BEVEL"); bv.width=.9*IN; bv.segments=4; bv.limit_method="ANGLE"; bv.angle_limit=math.radians(9); bv.harden_normals=True
for f in b.data.polygons: f.use_smooth=True
LIT=S.get("dark") or "lit" in A
if LIT:
    g=M["glass"].node_tree; t=g.nodes; pb=t["Principled BSDF"]; pb.inputs["Emission Color"].default_value=(1,.62,.3,1)
    tc=t.new("ShaderNodeNewGeometry"); n=t.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=2.2; n.inputs["Detail"].default_value=1; mr=t.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.35; mr.inputs[4].default_value=1.5
    g.links.new(tc.outputs["Position"],n.inputs["Vector"]); g.links.new(n.outputs[0],mr.inputs[0]); g.links.new(mr.outputs[0],pb.inputs["Emission Strength"])
    P_("amb")["Emission Strength"].default_value=4; P_("pod")["Emission Strength"].default_value=14
    for x in G["PX"]:
        for s_ in (-1,1):
            d=bpy.data.lights.new("Glow","SPOT"); d.energy=9; d.color=(1,.6,.3); d.spot_size=math.radians(150); d.spot_blend=.8; d.shadow_soft_size=.03; o=bpy.data.objects.new("Glow",d); sc.collection.objects.link(o); y=48+s_*(G["half"](x)-3); o.location=Vector((x,y,G["bot"](x)-1))*IN
# ---- awning out, as at camp
def rod(a,b_,r,m="alu"):
    a_,c_=Vector(a)*IN,Vector(b_)*IN; bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r*IN,depth=(c_-a_).length,location=(a_+c_)/2,rotation=(c_-a_).to_track_quat("Z","Y").to_euler()); o=bpy.context.object; o.data.materials.append(M[m]); return o
if "noawn" not in A:
    M["cloth"]=G["mat"]("Awning cloth",(.42,.43,.42),.9); pr=86; aw0,aw1,az0=G["aw0"],G["aw1"],G["az0"]; zf=az0-pr*.16; n=24
    v=[]; f=[]
    for i in range(n+1):
        for k in range(9): t=k/8; x=aw0+2+(aw1-aw0-4)*i/n; v.append((x,4-(pr+4)*t,az0+4+(zf+2.4-az0-4)*t-1.6*math.sin(math.pi*t)))
    for i in range(n):
        for k in range(8): f.append((i*9+k,i*9+k+1,i*9+10+k,i*9+9+k))
    c=G["mesh"]("Cloth",[(x,48+(y-4.05-48+4)/G["KY"] if 0 else 48+(y+0-48)/G["KY"],z) for x,y,z in v],f,"cloth"); [setattr(q,"use_smooth",True) for q in c.data.polygons]
    G["box"]("Front bar",aw0+.6,aw1-.6,48+(-pr-1.6-48)/G["KY"],48+(-pr-48)/G["KY"],zf,zf+3.6,"white",.4)
    for x,s_ in ((aw0+6,1),(aw1-6,-1)):
        rod((x,-pr-.8,zf+.5),(x,-pr-.8,-28),.6); e=(x+s_*18,-pr*.5,(az0+zf)/2+1.2); rod((x,4,az0+1.5),e,.7); rod(e,(x,-pr,zf+1.4),.7)
    if LIT:
        d=bpy.data.lights.new("Awning LED","AREA"); d.shape="RECTANGLE"; d.size=(aw1-aw0)*IN*.9; d.size_y=.03; d.energy=38; d.color=(1,.68,.4); o=bpy.data.objects.new("Awning LED",d); sc.collection.objects.link(o); o.location=((aw0+aw1)/2*IN,1.5*IN,(az0-1)*IN); o.rotation_euler=(math.radians(-22),0,0)
# ---- corner jacks down, tongue jack is in the body script
for x in (18,G["NF"]-16):
    for y in (22,74): rod((x,y,-12),(x+(7 if x<50 else -7),y,-27.3),.9,"blk"); G["box"]("Jack foot",x+(3 if x<50 else -11),x+(11 if x<50 else -3),48+(y-4-48)/G["KY"],48+(y+4-48)/G["KY"],-28,-27.2,"blk",.2)
# ---- world
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; t=w.node_tree; e=t.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(str(AS/f"hdri/{S['h']}_8k.hdr")); mp=t.nodes.new("ShaderNodeMapping"); co=t.nodes.new("ShaderNodeTexCoord")
ROT=next((float(a[4:]) for a in A if a.startswith("rot=")),S["rot"]); mp.inputs["Rotation"].default_value=(0,0,math.radians(ROT)); t.links.new(co.outputs["Generated"],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],t.nodes["Background"].inputs[0]); t.nodes["Background"].inputs[1].default_value=S["ev"]
# ---- ground that fades into the sky picture's own ground
Z=-28*IN; C=Vector((L*IN/2,48*IN,Z)); n=160; R_=34
bpy.ops.mesh.primitive_grid_add(x_subdivisions=n,y_subdivisions=n,size=2*R_,location=C); gr=bpy.context.object; gr.name="Ground"
from mathutils import noise
def gz(x,y):       # camper stands on a level pad, the land rolls a little further out
    dx=max(abs(x-C.x)-5.5,0); dy=max(-(y-C.y)-4.5,(y-C.y)-2.5,0); d=min(math.hypot(dx,dy)/6,1); return d*(noise.noise(Vector((x*.13,y*.13,3)))*.35+noise.noise(Vector((x*.5,y*.5,9)))*.06)
for v in gr.data.vertices: v.co.z=gz(v.co.x+C.x,v.co.y+C.y)
for f in gr.data.polygons: f.use_smooth=True
m=bpy.data.materials.new("Ground"); m.use_nodes=True; t=m.node_tree; pb=t.nodes["Principled BSDF"]; geo=t.nodes.new("ShaderNodeNewGeometry"); mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/S["tile"],)*3; t.links.new(geo.outputs["Position"],mp.inputs[0]); T=AS/"tex"/S["g"]
def img(k,cs="Non-Color"):
    p=next(T.glob(k+".*"),None); i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(str(p)); i.image.colorspace_settings.name=cs; t.links.new(mp.outputs[0],i.inputs[0]); return i
cl=img("diff","sRGB"); mx=t.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs["Factor"].default_value=1; mx.inputs["B"].default_value=(*S["tint"],1); t.links.new(cl.outputs[0],mx.inputs["A"])
nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=.35; nz.inputs["Detail"].default_value=4; rp=t.nodes.new("ShaderNodeMapRange"); rp.inputs[1].default_value=.3; rp.inputs[2].default_value=.7; rp.inputs[3].default_value=.72; rp.inputs[4].default_value=1.15; t.links.new(geo.outputs["Position"],nz.inputs[0]); t.links.new(nz.outputs[0],rp.inputs[0]); hs=t.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=S["sat"]; t.links.new(rp.outputs[0],hs.inputs["Value"]); t.links.new(mx.outputs["Result"],hs.inputs["Color"]); t.links.new(hs.outputs[0],pb.inputs["Base Color"])
t.links.new(img("rough").outputs[0],pb.inputs["Roughness"]); bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value=.05; bp.inputs["Strength"].default_value=.9; t.links.new(img("disp").outputs[0],bp.inputs["Height"]); t.links.new(bp.outputs[0],pb.inputs["Normal"])
sep=t.nodes.new("ShaderNodeVectorMath"); sep.operation="DISTANCE"; sep.inputs[1].default_value=C; t.links.new(geo.outputs["Position"],sep.inputs[0]); n2=t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=.5; t.links.new(geo.outputs["Position"],n2.inputs[0]); ad=t.nodes.new("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; ad.inputs[1].default_value=8; t.links.new(n2.outputs[0],ad.inputs[0]); t.links.new(sep.outputs["Value"],ad.inputs[2])
fr=t.nodes.new("ShaderNodeMapRange"); fr.inputs[1].default_value=S.get("fade",18); fr.inputs[2].default_value=S.get("fade",18)+16; fr.inputs[3].default_value=1; fr.inputs[4].default_value=0; t.links.new(ad.outputs[0],fr.inputs[0]); t.links.new(fr.outputs[0],pb.inputs["Alpha"]); gr.data.materials.append(m)
# ---- plants, rocks, camp things (all Poly Haven, CC0)
LIB={}
def lib(n,want=lambda k:True):
    key=n
    if key in LIB: return LIB[key]
    f=AS/f"models/{n}/{n}.blend"
    with bpy.data.libraries.load(str(f)) as (a,b_): b_.objects=[k for k in a.objects if want(k) and "geometry_nodes" not in k]
    r=[o for o in b_.objects if o and o.type=="MESH"]; LIB[key]=r
    for o in r: o.modifiers.clear() if 0 else None
    return r
def put(o,x,y,z=None,rot=None,s=1):
    q=bpy.data.objects.new(o.name,o.data); sc.collection.objects.link(q); q.location=(x,y,(Z+gz(x,y)) if z is None else z); q.rotation_euler=(0,0,random.random()*6.28 if rot is None else rot); q.scale=(s,)*3; return q
def clearpad(x,y,mg=0): return -1.6-mg<x<hx*IN+1.2+mg and -.1-mg<y<96*IN+.1+mg
def onmat(x,y): return .6<x<5.2 and -2.6<y<0
gs=[o for n_ in ("grass_medium_01","grass_medium_02") for o in lib(n_,lambda k:"LOD" not in k or k.endswith("LOD1"))]
gs=[o for o in gs if o.dimensions.z>.05 or 1]
cnt=S["grass"]//(3 if Q else 1)
for i in range(cnt):
    a=random.random()*6.28; d=2+22*random.random()**.75; x,y=C.x+math.cos(a)*d*1.25,C.y+math.sin(a)*d
    if clearpad(x,y,-.25) or onmat(x,y): continue
    if noise.noise(Vector((x*.35,y*.35,1)))<-.12 and random.random()<.8: continue
    if -6<y-C.y<-1 and -4<x-C.x<5 and random.random()<.72: continue       # worn grass where people walk
    put(random.choice(gs),x,y,s=random.uniform(.55,1.05))
if S.get("lawn"):       # square-yard patches of grass, short where people walk, longer outside
    small=[o for o in gs if o.dimensions.z<.2]; big=gs
    def patch(n,src,k0,k1,num):
        c=bpy.data.collections.new(n)
        for i in range(num):
            o=random.choice(src); q=bpy.data.objects.new("g",o.data); c.objects.link(q); q.location=(random.uniform(-.6,.6),random.uniform(-.6,.6),0); q.rotation_euler=(0,0,random.random()*6.28); q.scale=(random.uniform(k0,k1),)*3
        return c
    SH=[patch(f"short{i}",small,.35,.6,150) for i in range(4)]; TL=[patch(f"tall{i}",big,.7,1.15,75) for i in range(4)]
    for i in range(-22,23):
        for j in range(-20,21):
            x,y=C.x+i*1.0+random.uniform(-.1,.1),C.y+j*1.0+random.uniform(-.1,.1); d=math.hypot((x-C.x)*.8,y-C.y)
            if d>19: continue
            near=clearpad(x,y,1.2) or(-6<y-C.y<0 and abs(x-C.x)<5.5); e=bpy.data.objects.new("lawn",None); e.instance_type="COLLECTION"; e.instance_collection=random.choice(SH if near else TL); sc.collection.objects.link(e); e.location=(x,y,Z+gz(x,y)-.01); e.rotation_euler=(0,0,random.randrange(4)*1.5708); e.scale=(1,1,.55 if clearpad(x,y,0) else 1)
for n_ in S["plants"]:
    ps=lib(n_,lambda k:"LOD0" in k or "LOD" not in k)
    for i in range(90 if "bush" in n_ or "fern" in n_ else 420):
        a=random.random()*6.28; d=5+18*random.random(); x,y=C.x+math.cos(a)*d*1.3,C.y+math.sin(a)*d
        if not clearpad(x,y,.6) and not onmat(x,y) and not(-5.5<y-C.y<0 and abs(x-C.x)<5): put(random.choice(ps),x,y,s=random.uniform(.7,1.2))
for n_ in S["rocks"]:
    rs=[o for o in lib(n_,lambda k:"LOD0" in k or "LOD" not in k)]
    for i in range(9):
        a=random.random()*6.28; d=random.uniform(9,20); x,y=C.x+math.cos(a)*d*1.3,C.y+math.sin(a)*d; k=random.uniform(.25,.8) if d<13 else random.uniform(.6,1.3); put(random.choice(rs),x,y,z=Z+gz(x,y)-.12*k,s=k)
for n_ in S["trees"] if not {"wide","tall"}&set(A) else ():   # no tree behind the page title
    ts=lib(n_,lambda k:k.endswith("LOD1"))
    ts=[o for o in ts if o.dimensions.z>4]
    for i in range(7 if "sapling" not in n_ else 5):
        a=math.radians(random.uniform(15,165)); d=random.uniform(9,19); x,y=C.x+math.cos(a)*d*1.5,C.y+math.sin(a)*d; put(random.choice(ts),x,y,s=random.uniform(.8,1.1))
if "noprops" not in A:
    fx,fy=L*IN*.45,-4.3; put(lib("stone_fire_pit")[0],fx,fy,s=.72)
    st=lib("folding_wooden_stool")[0]
    for a in (30,95,160,215): put(st,fx+math.cos(math.radians(a))*1.35,fy+math.sin(math.radians(a))*1.25,s=1.05,rot=math.radians(a))
    put(lib("wooden_picnic_table")[0],L*IN*.36,-1.45,rot=math.radians(90),s=.8); tz=Z+.72*.8
    for i,o in enumerate(lib("Lantern_01")[:1]): put(o,L*IN*.36+.5,-1.45,z=tz)
    for o in lib("pot_enamel_01"): q=put(o,L*IN*.36-.3,-1.35,z=tz+(o.location.z),rot=.4)
    if LIT:
        for (x,y,z,en,c,r) in ((fx,fy,Z+.35,60,(1,.42,.12),.12),(L*IN*.36+.5,-1.45,tz+.16,5,(1,.65,.35),.04)):
            d=bpy.data.lights.new("Fire","POINT"); d.energy=en; d.color=c; d.shadow_soft_size=r; o=bpy.data.objects.new("Fire",d); sc.collection.objects.link(o); o.location=(x,y,z)
        fm=bpy.data.materials.new("Flame"); fm.use_nodes=True; t=fm.node_tree; t.nodes.clear(); N_=t.nodes.new; em=N_("ShaderNodeEmission"); tr=N_("ShaderNodeBsdfTransparent"); mi=N_("ShaderNodeMixShader"); lw=N_("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; o_=N_("ShaderNodeOutputMaterial"); ge=N_("ShaderNodeNewGeometry"); sx=N_("ShaderNodeSeparateXYZ"); t.links.new(ge.outputs["Position"],sx.inputs[0])
        hr=N_("ShaderNodeMapRange"); hr.inputs[1].default_value=Z+.1; hr.inputs[2].default_value=Z+.95; t.links.new(sx.outputs[2],hr.inputs[0]); cr=N_("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(1,.36,.07,1); cr.color_ramp.elements[1].color=(.8,.07,.004,1); t.links.new(hr.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],em.inputs[0]); em.inputs[1].default_value=1.5
        nz_=N_("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value=9; t.links.new(ge.outputs["Position"],nz_.inputs[0]); a1=N_("ShaderNodeMath"); a1.operation="MULTIPLY_ADD"; a1.inputs[1].default_value=.8; t.links.new(hr.outputs[0],a1.inputs[0]); t.links.new(lw.outputs["Facing"],a1.inputs[2]); a2=N_("ShaderNodeMath"); a2.operation="ADD"; t.links.new(a1.outputs[0],a2.inputs[0]); a3=N_("ShaderNodeMath"); a3.operation="SUBTRACT"; a3.inputs[1].default_value=.3; t.links.new(nz_.outputs[0],a3.inputs[0]); t.links.new(a3.outputs[0],a2.inputs[1]); a2.use_clamp=True
        t.links.new(a2.outputs[0],mi.inputs[0]); t.links.new(em.outputs[0],mi.inputs[1]); t.links.new(tr.outputs[0],mi.inputs[2]); t.links.new(mi.outputs[0],o_.inputs[0])
        for i in range(26):
            a=random.random()*6.28; r_=random.random()*.2; h=random.uniform(.16,.42); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=14,radius=1,location=(fx+math.cos(a)*r_,fy+math.sin(a)*r_,Z+.16+h*.75)); q=bpy.context.object; q.scale=(random.uniform(.025,.05),)*2+(h*random.uniform(.6,1),)
            for v in q.data.vertices: k=(v.co.z+1)/2; v.co.x*=(1-k)**.7*1.5; v.co.y*=(1-k)**.7*1.5; v.co.x+=.5*math.sin(k*5+i)*k
            q.data.materials.append(fm); [setattr(f,"use_smooth",True) for f in q.data.polygons]
# ---- cameras (inches around the camper)
CAM=dict(front=((L+215,-265,18),(L*.52,20,14),32),hero=((L+150,-330,4),(L*.5,10,22),30),rear=((-250,-250,30),(L*.36,40,14),32),side=((L*.5,-460,14),(L*.5,40,22),32),high=((L+190,-300,210),(L*.45,20,0),32),low=((L+130,-190,-14),(L*.55,30,24),24),road=((L+230,330,20),(L*.5,60,14),32))
p,q,lens=CAM[SHOT.split("_")[0]]; cd=bpy.data.cameras.new("C"); cd.lens=lens; cd.clip_end=500; cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam; cam.location=Vector(p)*IN; cam.rotation_euler=(Vector(q)*IN-cam.location).to_track_quat("-Z","Y").to_euler(); cd.dof.use_dof=True; cd.dof.aperture_fstop=5.6; cd.dof.focus_distance=(Vector((L*.7,0,20))*IN-cam.location).length
kam.gpu(40 if Q else 220,*((1200,675) if Q else (2880,1620))); sc.view_settings.exposure=S.get("exp",0)
TOP="wide" if "wide" in A else "tall" if "tall" in A else ""      # pictures for the top of a page: the camper sits low, sky above for the words
if TOP:
    cd.sensor_fit="HORIZONTAL"; cd.lens=lens*(.92 if TOP=="wide" else 1.0); cd.shift_x,cd.shift_y=(-.09,.145) if TOP=="wide" else (0,.32)
    sc.render.resolution_x,sc.render.resolution_y=[int(v*(.42 if Q else 1)) for v in ((2880,1620) if TOP=="wide" else (1440,2700))]
if "film" in A:      # film <slide|orbit> <seconds>
    KIND=A[A.index("film")+1]; N=int(float(A[A.index("film")+2])*24); sc.frame_start,sc.frame_end=1,N; sc.render.fps=24; ez=lambda u:u*u*(3-2*u); clamp=lambda u:min(max(u,0),1)
    if KIND=="slide":
        y_=G["P"]["slide"]; box_=bpy.data.objects.new("Slide moves",None); sc.collection.objects.link(box_); hinge=bpy.data.objects.new("Leg hinge",None); sc.collection.objects.link(hinge); hinge.parent=box_; hinge.location=Vector((G["SX"]-68,48,12.2))*IN
        for o_ in G["sl"]:
            if o_.name.startswith(("Leg","Foot")): o_.parent=hinge; o_.matrix_parent_inverse=Matrix.Translation(-hinge.location)
            else: o_.parent=box_
        G["face"].hide_render=True
        for f_ in range(1,N+1):
            u=(f_-1)/(N-1); box_.location.x=y_["travel"]*IN*(1-ez(clamp((u-.08)/.5))); box_.keyframe_insert("location",frame=f_); k=ez(clamp((u-.6)/.25)); hinge.rotation_euler=(0,math.radians(-84*(1-k)),0); hinge.scale=(1,1,.55+.45*ez(clamp((u-.72)/.18))); hinge.keyframe_insert("rotation_euler",frame=f_); hinge.keyframe_insert("scale",frame=f_)
    P0=Vector(p); Q0=Vector(q)
    for f_ in range(1,N+1,3):
        u=(f_-1)/N
        if KIND=="orbit": a=math.radians(-112+100*ez(u)); r_=430; k=Vector((L*.5+r_*math.cos(a),30+r_*math.sin(a)*.86,16+26*math.sin(u*3.14))); aim=Vector((L*.48,34,16))
        else: k=P0+Vector((26*u,-14*u,3*u)); aim=Q0
        cam.location=k*IN; cam.rotation_euler=(aim*IN-cam.location).to_track_quat("-Z","Y").to_euler("XYZ",cam.rotation_euler); cam.keyframe_insert("location",frame=f_); cam.keyframe_insert("rotation_euler",frame=f_)
    cd.dof.use_dof=False; kam.gpu(24 if Q else 64,*((960,540) if Q else (1920,1080))); sc.frame_step=N//5 if Q else 1; d=AS/f"frames/{'q-' if Q else ''}{ID}-{SITE}-{KIND}"; d.mkdir(parents=True,exist_ok=True); sc.render.filepath=str(d/"f"); sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95; bpy.ops.render.render(animation=True); print("DONE film",ID,SITE,KIND)
elif __name__=="__main__" and "nor" not in A:
    sc.render.filepath=str(OUT/f"{'q-' if Q else ''}{ID}-{SITE}-{SHOT}{"-"+TOP if TOP else ""}.png"); bpy.ops.render.render(write_still=True); print("DONE",ID,SITE,SHOT)
