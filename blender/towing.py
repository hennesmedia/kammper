"""On the road behind an unbranded electric SUV, wheels turning.  blender -b --factory-startup --python towing.py -- <plan> <site> <cam> [quick] [film seconds]
The camper stands still and the road, plants and wheels move, so the clip loops cleanly."""
import bpy,sys,os,math,random
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam,car
A=sys.argv[sys.argv.index("--")+1:]; ID,SITE,SHOT=A[:3]; Q="quick" in A; FILM=float(A[A.index("film")+1]) if "film" in A else 0; AS=Path(os.environ.get("KAM_ASSETS","S:/kammper-work")); IN=.0254; OUT=kam.H.parent/"media"; random.seed(11)
S=dict(hills=dict(h="golden_gate_hills",rot=150,ev=1,g="aerial_grass_rock",tint=(.5,.47,.27),plants=("grass_medium_02","shrub_04"),n=1500),desert=dict(h="goegap_road",rot=90,ev=1,g="sandy_gravel_02",tint=(1,.95,.9),plants=("wild_rooibos_bush",),n=500),alps=dict(h="alps_field",rot=330,ev=1,g="aerial_grass_rock",tint=(.42,.5,.26),plants=("grass_medium_02","dandelion_01"),n=1700),dusk=dict(h="qwantani_dusk_2",rot=150,ev=.6,g="gravelly_sand",tint=(1,.95,.9),plants=("wild_rooibos_bush",),n=450,lit=1))[SITE]
if "lift" in A: os.environ["KAM_OFFROAD"]="1"
sc=kam.clear(); FPS=24; SPEED=13.0; LOOP=max(FILM,4)*SPEED; G=kam.outside(ID); L=G["L"]; hx=G["hx"]; M=G["M"]
for q in G["opened"]+G["aco"]+G["sl"]: q.hide_render=True
if "lift" in A:      # off-road option in trail mode: the body tips up about the hitch ball, the wheels stay on the ground
    from mathutils import Matrix
    piv=Vector((hx,48,-8))*IN; T_=Matrix.Translation(piv)@Matrix.Rotation(3/(hx-sum(G["P"]["axles"])/2),4,"Y")@Matrix.Translation(-piv); bpy.context.view_layer.update()
    for o in [o for o in G["new"] if o.parent is None and not o.name.startswith("Wheel spin")]: o.matrix_world=T_@o.matrix_world
P_=lambda m:M[m].node_tree.nodes["Principled BSDF"].inputs
P_("white")["Base Color"].default_value=(.78,.78,.765,1); P_("white")["Coat Weight"].default_value=.5; P_("white")["Coat Roughness"].default_value=.08; P_("grey")["Specular IOR Level"].default_value=.2; P_("grey")["Roughness"].default_value=.75; P_("grey")["Base Color"].default_value=(.027,.036,.056,1) if SITE=="desert" else (.045,.048,.052,1); P_("grey")["Coat Weight"].default_value=0; P_("glass")["Roughness"].default_value=.02; P_("roof")["Base Color"].default_value=(.7,.7,.69,1)
P_("red")["Emission Strength"].default_value=2 if S.get("lit") else .4; P_("amb")["Emission Strength"].default_value=2 if S.get("lit") else .5
b=[o for o in G["new"] if o.name.startswith("Body")][0]; bv=b.modifiers.new("b","BEVEL"); bv.width=.9*IN; bv.segments=4; bv.limit_method="ANGLE"; bv.angle_limit=math.radians(9); bv.harden_normals=True; [setattr(f,"use_smooth",True) for f in b.data.polygons]
for o in list(G["new"]):       # tongue jack folds up on the road
    if o.name.startswith("Jack leg"): o.location.z+=10*IN
KEEP={o.name for o in sc.objects}
ball=hx; CR=car.build(ball,lights=bool(S.get("lit")))
Z=-28*IN; cy=48*IN; w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; t=w.node_tree; e=t.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(str(AS/f"hdri/{S['h']}_8k.hdr")); mp=t.nodes.new("ShaderNodeMapping"); co=t.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value=(0,0,math.radians(next((float(a[4:]) for a in A if a.startswith("rot=")),S["rot"]))); t.links.new(co.outputs["Generated"],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],t.nodes["Background"].inputs[0]); t.nodes["Background"].inputs[1].default_value=S["ev"]
MOVE=bpy.data.objects.new("Road moves",None); sc.collection.objects.link(MOVE); X0,X1=-70,90
def tex(tree,mp_,f,k,cs="Non-Color"):
    i=tree.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(str(next((AS/"tex"/f).glob(k+".*")))); i.image.colorspace_settings.name=cs; tree.links.new(mp_.outputs[0],i.inputs[0]); return i
def ground(n,y0,y1,z,g,tile,tint,fade):
    bpy.ops.mesh.primitive_plane_add(size=1,location=((X0+X1)/2,(y0+y1)/2,z)); o=bpy.context.object; o.scale=(X1-X0,y1-y0,1); m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; pb=t.nodes["Principled BSDF"]; ge=t.nodes.new("ShaderNodeNewGeometry"); mp=t.nodes.new("ShaderNodeMapping"); mp.vector_type="POINT"; mp.inputs["Scale"].default_value=(1/tile,)*3; t.links.new(ge.outputs["Position"],mp.inputs[0])
    if FILM:       # the picture slides toward the back at road speed; whole tiles per loop
        k=round(LOOP/tile); f=mp.inputs["Location"]; f.default_value[0]=0; f.keyframe_insert("default_value",index=0,frame=1); f.default_value[0]=k; f.keyframe_insert("default_value",index=0,frame=1+int(FILM*FPS))
    c=tex(t,mp,g,"diff","sRGB"); mx=t.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs["Factor"].default_value=1; mx.inputs["B"].default_value=(*tint,1); t.links.new(c.outputs[0],mx.inputs["A"]); t.links.new(mx.outputs["Result"],pb.inputs["Base Color"]); t.links.new(tex(t,mp,g,"rough").outputs[0],pb.inputs["Roughness"]); bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value=.03; bp.inputs["Strength"].default_value=.6; t.links.new(tex(t,mp,g,"disp").outputs[0],bp.inputs["Height"]); t.links.new(bp.outputs[0],pb.inputs["Normal"])
    if fade:
        d=t.nodes.new("ShaderNodeVectorMath"); d.operation="DISTANCE"; d.inputs[1].default_value=(6,cy,Z); t.links.new(ge.outputs["Position"],d.inputs[0]); fr=t.nodes.new("ShaderNodeMapRange"); fr.inputs[1].default_value=22; fr.inputs[2].default_value=44; fr.inputs[3].default_value=1; fr.inputs[4].default_value=0; t.links.new(d.outputs["Value"],fr.inputs[0]); t.links.new(fr.outputs[0],pb.inputs["Alpha"])
    o.data.materials.append(m); return o
RY0,RY1=cy-2.6,cy+5.0; ground("Land",cy-50,cy+50,Z-.012,S["g"],4,S["tint"],1); road=ground("Road",RY0-.12,RY1+.12,Z,"asphalt_02",4,(.62,.62,.64),1)
def wear(o,kind):       # real road edges: broken asphalt, grit washed off the road, faded paint, cracks (stills only, films repeat the road)
    m=o.data.materials[0]; t=m.node_tree; pb=t.nodes["Principled BSDF"]; N_=lambda k,**v: (lambda n:[setattr(n,a,b) for a,b in v.items()] and n or n)(t.nodes.new(k)); lk=t.links.new
    def val(op,a,b=None):
        n=N_("ShaderNodeMath",operation=op)
        for i,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: lk(x,n.inputs[i])
        return n.outputs[0]
    def noise(sc_,det=6,rough=.65): n=N_("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=sc_; n.inputs["Detail"].default_value=det; n.inputs["Roughness"].default_value=rough; lk(pos,n.inputs["Vector"]); return n.outputs[0]
    def rng(x,a,b,c=0,d=1): n=N_("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP"); lk(x,n.inputs[0]); [setattr(n.inputs[i+1],"default_value",q) for i,q in enumerate((a,b,c,d))]; return n.outputs[0]
    pos=N_("ShaderNodeNewGeometry").outputs["Position"]; y=N_("ShaderNodeSeparateXYZ"); lk(pos,y.inputs[0]); y=y.outputs[1]
    d=val("SUBTRACT",val("ABSOLUTE",val("SUBTRACT",y,(RY0+RY1)/2)),(RY1-RY0)/2)      # meters outside the road edge
    wob=val("ADD",val("MULTIPLY",val("SUBTRACT",noise(.55),.5),.75),val("MULTIPLY",val("SUBTRACT",noise(5),.5),.32))
    base=pb.inputs["Alpha"].links[0].from_socket if pb.inputs["Alpha"].links else None
    def alpha(a): lk(val("MULTIPLY",a,base) if base else a,pb.inputs["Alpha"])
    def dark(fac,to):
        src=pb.inputs["Base Color"].links[0].from_socket if pb.inputs["Base Color"].links else None; mx=N_("ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY"); lk(fac,mx.inputs["Factor"]); mx.inputs["B"].default_value=(*to,1)
        if src: lk(src,mx.inputs["A"])
        else: mx.inputs["A"].default_value=pb.inputs["Base Color"].default_value
        lk(mx.outputs["Result"],pb.inputs["Base Color"])
    if kind=="road":
        alpha(rng(val("ADD",d,wob),.02,-.02)); v=N_("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value=.42; w_=N_("ShaderNodeVectorMath",operation="ADD"); nn=N_("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value=1.6; nn.inputs["Detail"].default_value=8; lk(pos,nn.inputs["Vector"]); lk(pos,w_.inputs[0]); lk(nn.outputs[1],w_.inputs[1]); lk(w_.outputs[0],v.inputs["Vector"])
        dark(val("MULTIPLY",rng(v.outputs[0],.012,.002),rng(noise(.23),.47,.56)),(.25,.25,.25)); dark(rng(noise(.35),.42,.7,0,.55),(.72,.71,.69))
    if kind=="paint": alpha(rng(noise(9,8,.75),.36,.5))
    if kind=="grit":
        o_=val("ADD",d,wob); alpha(val("MULTIPLY",rng(val("ADD",d,val("MULTIPLY",wob,2.6)),-.36,-.12),rng(o_,1.75,.75)))
        rut=val("ADD",rng(val("ABSOLUTE",val("SUBTRACT",val("ADD",d,val("MULTIPLY",wob,.25)),.62)),.17,.05),0); dark(val("MULTIPLY",rut,.6),(.55,.52,.5)); dark(rng(noise(1.1),.4,.7,0,.6),(.7,.67,.63))
if not FILM:
    wear(road,"road"); GT=dict(desert=(1.5,1.12,.86),dusk=(1.1,.95,.85)).get(SITE,(1.25,1.18,1.06))
    for a,b_ in ((RY0-2.6,RY0+1.1),(RY1-1.1,RY1+2.6)): wear(ground("Shoulder",a,b_,Z+.007,"gravel_ground_01",1.1,GT,1),"grit")
pm=bpy.data.materials.new("Paint line"); pm.use_nodes=True; pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.75,.74,.7,1); ym=pm.copy(); ym.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.75,.5,.08,1)
def strip(x0,x1,y,wd,m,par=None):
    bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,y,Z+.004)); o=bpy.context.object; o.scale=(x1-x0,wd,1); o.data.materials.append(m)
    if par: o.parent=par
strip(-45,60,RY0+.35,.11,pm); strip(-45,60,RY1-.35,.11,pm)
DASH=LOOP/round(LOOP/9); x=-45-LOOP
x=-5*DASH-LOOP
while x<60+LOOP: strip(x,x+3,cy+1.75,.12,ym,MOVE); x+=DASH
if not FILM:
    for o in [o for o in sc.objects if o.type=="MESH" and o.data.materials and o.data.materials[0] in (pm,ym)]: o.location.z+=.001
    for m_ in (pm,ym): wear(next(o for o in sc.objects if o.type=="MESH" and o.data.materials and o.data.materials[0]==m_),"paint")
def lib(n):
    with bpy.data.libraries.load(str(AS/f"models/{n}/{n}.blend")) as (a,b_): b_.objects=[k for k in a.objects if "geometry_nodes" not in k and "_geo" not in k and ("LOD" not in k or k.endswith("LOD0"))]
    return [o for o in b_.objects if o and o.type=="MESH"]
def strew(objs,n,s0,s1,near):
    for i in range(n):
        x=random.uniform(0,LOOP); sd=random.random()<.6; d=near+24*random.random()**1.7; y=RY0-d if sd else RY1+d; o=random.choice(objs); r=random.random()*6.28; k=random.uniform(s0,s1); X=x-LOOP*math.ceil((x+35)/LOOP)
        while X<45+LOOP: q=bpy.data.objects.new("plant",o.data); sc.collection.objects.link(q); q.parent=MOVE; q.location=(X,y,Z-.012); q.rotation_euler=(0,0,r); q.scale=(k,k,k); X+=LOOP
for n in S["plants"]: strew(lib(n),S["n"]//(2 if Q else 1),.6,1.3,.35)
if not FILM:       # loose stones and weeds where cars throw them: thick at the edge, thin farther out, a few on the pavement
    rs=[]; GC=dict(desert=(.3,.19,.12),dusk=(.3,.24,.2)).get(SITE,(.36,.33,.28))
    for i in range(8):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(0,0,-50)); o=bpy.context.object; o.scale=(1,1,1)
        for q in o.data.vertices: q.co*=random.uniform(.78,1.15); q.co.z*=.6
        m=bpy.data.materials.new("Stone"); m.use_nodes=True; k=random.uniform(.6,1.35); pb=m.node_tree.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value=(*(min(1,c*k) for c in GC),1); pb.inputs["Roughness"].default_value=.95; o.data.materials.append(m); rs.append(o)
    clump=[random.uniform(-32,40) for _ in range(26)]
    for i in range(15000 if not Q else 9000):
        X=random.choice(clump)+random.gauss(0,1.4) if random.random()<.35 else random.uniform(-32,40); d=random.gauss(.28,.42) if random.random()<.85 else random.uniform(-1.1,2.4); y=RY0-d if random.random()<.55 else RY1+d; r=min(.05,.004+random.expovariate(1/.006)); r=min(r,.014) if d<-.15 else r
        q=bpy.data.objects.new("stone",random.choice(rs).data); sc.collection.objects.link(q); q.location=(X,y,Z+r*.25); q.scale=(r,)*3; q.rotation_euler=(0,0,random.random()*6.28)
    wd=lib("grass_medium_01")+(lib("grass_bermuda_01") if "grass" in S["plants"][0] else []); dry=SITE in("desert","dusk")
    if dry:
        for o in wd:
            for m_ in o.data.materials:
                pb=m_.node_tree.nodes.get("Principled BSDF"); c=pb and pb.inputs["Base Color"]
                if c and c.links: hs=m_.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value=.44; hs.inputs["Saturation"].default_value=.55; hs.inputs["Value"].default_value=1.5; m_.node_tree.links.new(c.links[0].from_socket,hs.inputs["Color"]); m_.node_tree.links.new(hs.outputs[0],c)
    for i in range(420 if dry else 1500):
        X=random.choice(clump)+random.gauss(0,1.1) if random.random()<.7 else random.uniform(-32,40); d=abs(random.gauss(.0,.75))+(.02 if random.random()<.25 else .3); y=RY0-d if random.random()<.55 else RY1+d
        q=bpy.data.objects.new("weed",random.choice(wd).data); sc.collection.objects.link(q); q.location=(X,y,Z-.01); k=random.uniform(.35,1.05)*(.6 if d<.3 else 1); q.scale=(k,k,k*random.uniform(.8,1.2)); q.rotation_euler=(0,0,random.random()*6.28)
if "grass" in S["plants"][0]: strew(lib("boulder_01"),5,.2,.6,3)
else: strew(lib("namaqualand_boulder_02"),10,.3,.9,3)
if FILM:
    N=int(FILM*FPS); sc.frame_start,sc.frame_end=1,N; sc.render.fps=FPS
    def lin(o):
        for l in o.animation_data.action.layers:
            for s_ in l.strips:
                for cb in s_.channelbags:
                    for f in cb.fcurves:
                        for k in f.keyframe_points: k.interpolation="LINEAR"
    MOVE.location.x=0; MOVE.keyframe_insert("location",frame=1); MOVE.location.x=-LOOP; MOVE.keyframe_insert("location",frame=N+1); lin(MOVE)
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data: lin(m.node_tree)
    circ=2*math.pi*14*IN
    for e in [o for o in sc.objects if o.name.startswith("Wheel spin")]+CR["spin"]:       # turns to match the road, whole spokes per loop
        tn=round(LOOP/circ*10)/10; e.rotation_mode="XYZ"; e.rotation_euler=(0,0,0); e.keyframe_insert("rotation_euler",frame=1); e.rotation_euler=(0,2*math.pi*tn,0); e.keyframe_insert("rotation_euler",frame=N+1); lin(e)
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5
mx=(hx+190)/2
CAM=dict(front=((hx+430,-215,18),(mx+40,40,4),30),side=((mx+20,-560,12),(mx,48,18),34),rear=((-300,-210,40),(mx-40,50,8),30),high=((hx+330,-380,190),(mx,40,0),32))
p,q,lens=CAM[SHOT]; cd=bpy.data.cameras.new("C"); cd.lens=lens; cd.clip_end=600; cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam
def aim(p,q): cam.location=Vector(p)*IN; cam.rotation_euler=(Vector(q)*IN-cam.location).to_track_quat("-Z","Y").to_euler()
aim(p,q)
if FILM:       # slow drift with a small road shake
    for f in range(1,N+1,6):
        u=(f-1)/N; k=(Vector(p)+Vector((-70*u+(1.2*math.sin(f*.9)),30*u,8*math.sin(u*3)+.6*math.sin(f*1.7)))); aim(k,q); cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_euler",frame=f)
kam.gpu(40 if Q else (72 if FILM else 220),*((1200,675) if Q else (1920,1080) if FILM else (2880,1620)))
if FILM and not Q or "seq" in A:
    d=AS/f"frames/{ID}-{SITE}-tow-{SHOT}"; d.mkdir(parents=True,exist_ok=True); sc.render.filepath=str(d/"f"); sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95; bpy.ops.render.render(animation=True)
else: sc.render.filepath=str(OUT/f"{'q-' if Q else ''}{next((a[4:] for a in A if a.startswith("out=")),f"{ID}-{SITE}-tow-{SHOT}")}.png"); bpy.ops.render.render(write_still=True)
if "mask" in A:
    # the camper alone, so the photo step knows which pixels are the design and must stay
    for o in sc.objects:
        if o.name not in KEEP: o.hide_render=True
    sc.render.film_transparent=True; sc.cycles.samples=24; sc.cycles.use_denoising=False; f_=Path(sc.render.filepath); sc.render.filepath=str(f_.with_name(f_.stem+"-mask.png")); sc.render.image_settings.color_mode="RGBA"; bpy.ops.render.render(write_still=True)
print("DONE tow",ID,SITE,SHOT)
