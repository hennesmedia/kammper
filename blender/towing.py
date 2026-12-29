"""On the road behind an unbranded electric SUV, wheels turning.  blender -b --factory-startup --python towing.py -- <plan> <site> <cam> [quick] [film seconds]
The camper stands still and the road, plants and wheels move, so the clip loops cleanly."""
import bpy,sys,os,math,random
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam,car
A=sys.argv[sys.argv.index("--")+1:]; ID,SITE,SHOT=A[:3]; Q="quick" in A; FILM=float(A[A.index("film")+1]) if "film" in A else 0; AS=Path(os.environ.get("KAM_ASSETS","S:/kammper-work")); IN=.0254; OUT=kam.H.parent/"media"; random.seed(11)
S=dict(hills=dict(h="golden_gate_hills",rot=150,ev=1,g="aerial_grass_rock",tint=(.5,.47,.27),plants=("grass_medium_02","shrub_04"),n=1500),desert=dict(h="goegap_road",rot=90,ev=1,g="sandy_gravel_02",tint=(1,.95,.9),plants=("wild_rooibos_bush",),n=500),alps=dict(h="alps_field",rot=330,ev=1,g="aerial_grass_rock",tint=(.42,.5,.26),plants=("grass_medium_02","dandelion_01"),n=1700),dusk=dict(h="qwantani_dusk_2",rot=150,ev=.6,g="gravelly_sand",tint=(1,.95,.9),plants=("wild_rooibos_bush",),n=450,lit=1))[SITE]
sc=kam.clear(); FPS=24; SPEED=13.0; LOOP=max(FILM,4)*SPEED; G=kam.outside(ID); L=G["L"]; hx=G["hx"]; M=G["M"]
for q in G["opened"]+G["aco"]+G["sl"]: q.hide_render=True
P_=lambda m:M[m].node_tree.nodes["Principled BSDF"].inputs
P_("white")["Base Color"].default_value=(.78,.78,.765,1); P_("white")["Coat Weight"].default_value=.5; P_("white")["Coat Roughness"].default_value=.08; P_("grey")["Base Color"].default_value=(.045,.048,.052,1); P_("grey")["Coat Weight"].default_value=.3; P_("glass")["Roughness"].default_value=.02; P_("roof")["Base Color"].default_value=(.7,.7,.69,1)
P_("red")["Emission Strength"].default_value=2 if S.get("lit") else .4; P_("amb")["Emission Strength"].default_value=2 if S.get("lit") else .5
b=[o for o in G["new"] if o.name.startswith("Body")][0]; bv=b.modifiers.new("b","BEVEL"); bv.width=.9*IN; bv.segments=4; bv.limit_method="ANGLE"; bv.angle_limit=math.radians(9); bv.harden_normals=True; [setattr(f,"use_smooth",True) for f in b.data.polygons]
for o in list(G["new"]):       # tongue jack folds up on the road
    if o.name.startswith("Jack"): o.location.z+=12*IN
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
RY0,RY1=cy-2.6,cy+5.0; ground("Land",cy-50,cy+50,Z-.012,S["g"],4,S["tint"],1); ground("Road",RY0,RY1,Z,"asphalt_02",4,(.62,.62,.64),1)
pm=bpy.data.materials.new("Paint line"); pm.use_nodes=True; pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.75,.74,.7,1); ym=pm.copy(); ym.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.75,.5,.08,1)
def strip(x0,x1,y,wd,m,par=None):
    bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,y,Z+.004)); o=bpy.context.object; o.scale=(x1-x0,wd,1); o.data.materials.append(m)
    if par: o.parent=par
strip(-45,60,RY0+.35,.11,pm); strip(-45,60,RY1-.35,.11,pm)
DASH=LOOP/round(LOOP/9); x=-45-LOOP
x=-5*DASH-LOOP
while x<60+LOOP: strip(x,x+3,cy+1.75,.12,ym,MOVE); x+=DASH
def lib(n):
    with bpy.data.libraries.load(str(AS/f"models/{n}/{n}.blend")) as (a,b_): b_.objects=[k for k in a.objects if "geometry_nodes" not in k and "_geo" not in k and ("LOD" not in k or k.endswith("LOD0"))]
    return [o for o in b_.objects if o and o.type=="MESH"]
def strew(objs,n,s0,s1,near):
    for i in range(n):
        x=random.uniform(0,LOOP); sd=random.random()<.6; d=near+24*random.random()**1.7; y=RY0-d if sd else RY1+d; o=random.choice(objs); r=random.random()*6.28; k=random.uniform(s0,s1); X=x-LOOP*math.ceil((x+35)/LOOP)
        while X<45+LOOP: q=bpy.data.objects.new("plant",o.data); sc.collection.objects.link(q); q.parent=MOVE; q.location=(X,y,Z-.012); q.rotation_euler=(0,0,r); q.scale=(k,k,k); X+=LOOP
for n in S["plants"]: strew(lib(n),S["n"]//(2 if Q else 1),.6,1.3,.35)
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
else: sc.render.filepath=str(OUT/f"{'q-' if Q else ''}{ID}-{SITE}-tow-{SHOT}.png"); bpy.ops.render.render(write_still=True)
print("DONE tow",ID,SITE,SHOT)
