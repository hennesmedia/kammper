"""Inside at eye level, and the roof-off layouts.  blender -b --factory-startup --python indoors.py -- <plan> <back|front|kitchen|table|bath|bunks|roofoff|roofoff-night|bikes|under> [quick] [site=alps]"""
import bpy,sys,os,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam
A=sys.argv[sys.argv.index("--")+1:]; ID,SHOT=A[:2]; Q="quick" in A; AS=Path(os.environ.get("KAM_ASSETS","S:/kammper-work")); IN=.0254; OUT=kam.H.parent/"media"; EYE=not SHOT.startswith(("roofoff","bikes","under"))
HD=dict(alps=("alps_field",150),lake=("lakeside_sunrise",120),dusk=("qwantani_dusk_2",150),forest=("forest_slope",30),hills=("golden_gate_hills",60))[next((a[5:] for a in A if a.startswith("site=")),"alps")]
sc=kam.clear(); MODE={"roofoff-night":"night","roofoff-road":"road","roofoff-family":"day","bikes":"bikes","under":"under"}.get(SHOT,"empty"); G=kam.inside(ID,MODE,200 if EYE else 60); M=G["M"]; L=G["L"]; R_=ID=="R"
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes["Background"]
cd=bpy.data.cameras.new("C"); cd.clip_start=.02; cd.clip_end=500; cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam
P_=lambda m:M[m].node_tree.nodes["Principled BSDF"].inputs
def aim(p,q): cam.location=Vector(p)*IN; cam.rotation_euler=(Vector(q)*IN-cam.location).to_track_quat("-Z","Y").to_euler()
def area(x,y,z,sx,sy,e,c=(1,.93,.85),rot=(0,0,0)):
    d=bpy.data.lights.new("Light","AREA"); d.shape="RECTANGLE"; d.size=sx*IN; d.size_y=sy*IN; d.energy=e; d.color=c; o=bpy.data.objects.new("Light",d); sc.collection.objects.link(o); o.location=Vector((x,y,z))*IN; o.rotation_euler=rot; o.visible_camera=False; return o
if EYE:
    e=t.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(str(AS/f"hdri/{HD[0]}_8k.hdr")); mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,math.radians(HD[1])); co=t.nodes.new("ShaderNodeTexCoord"); t.links.new(co.outputs["Generated"],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.3
    g=M["glass"]; n=g.node_tree; pb=n.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value=(.9,.94,.94,1); pb.inputs["Alpha"].default_value=.08; pb.inputs["Roughness"].default_value=.02
    P_("skin_")["Base Color"].default_value=(.82,.81,.78,1); P_("skin_")["Roughness"].default_value=.6
    P_("led")["Emission Strength"].default_value=5
    y0=20 if R_ else 24
    for x in range(int(70 if R_ else 62),int(L-60),34): area(x,48,75.5,20,30,4.5)
    ga=[i for i in G["P"]["items"] if i["k"]=="galley"][0]["x"]; area(sum(ga)/2,82,58,44,3,3)
    if not R_: area(-20,48,52,30,30,2.5)
    else: area(32,48,64,36,40,3.5)
    # bunk guard rail, reading lights
    b=[i for i in G["P"]["items"] if i["k"]=="bunks"][0]["x"]; area(sum(b)/2,48,68,12,50,1.6)
    if SHOT.startswith("pano"):      # full 360 view to look around in
        p=dict(R=((122,56,57),(172,53,57)),U=((104,58,57),(158,54,57)),L=((100,66,57),(158,54,57)),S=((112,56,57),(160,54,57)))[ID][int(SHOT[-1])-1]
        cd.type="PANO"; cd.panorama_type="EQUIRECTANGULAR"; cam.location=Vector(p)*IN; cam.rotation_euler=(math.pi/2,0,math.pi/2); kam.gpu(60 if Q else 384,*((1600,800) if Q else (5120,2560))); sc.view_settings.exposure=.55; sc.cycles.max_bounces=10; sc.cycles.diffuse_bounces=6
        sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=90; sc.render.filepath=str(OUT/f"{'q-' if Q else ''}{ID}-{SHOT}.jpg"); bpy.ops.render.render(write_still=True); print("DONE pano",ID,SHOT); sys.exit()
    C=dict(R=dict(door=((66,58,60),(91,4,30),15),back=((151,58,57),(20,44,34),16),front=((66,49,56),(200,50,36),17),kitchen=((128,46,54),(92,88,38),20),table=((78,56,52),(128,18,30),20),bath=((172,64,58),(172,8,26),16),bunks=((160,60,54),(214,40,38),18)),
     U=dict(door=((172,46,58),(150,6,34),15),back=((131,59,57),(-10,46,28),16),front=((40,49,56),(190,50,36),17),kitchen=((134,50,54),(90,88,36),20),table=((100,60,58),(44,36,20),18),bath=((131,47,74),(122,11,24),21),bunks=((142,60,54),(192,40,38),18)),
     L=dict(back=((131,59,57),(-10,46,28),16),front=((40,64,56),(190,48,36),17),kitchen=((134,50,54),(90,88,36),20),table=((92,68,56),(48,28,22),18),bath=((126,64,58),(126,8,26),16),bunks=((142,60,54),(192,40,38),18)),
     S=dict(back=((131,59,57),(-10,46,28),16),front=((36,58,56),(190,48,36),17),kitchen=((128,46,54),(92,88,36),20),table=((112,66,56),(56,20,22),18),bath=((126,64,58),(126,8,26),16),bunks=((142,58,54),(192,40,38),18)))[ID][SHOT]
    aim(*C[:2]); cd.lens=C[2]; kam.gpu(60 if Q else 400,*((1200,750) if Q else (2400,1500))); sc.view_settings.exposure=.55; sc.cycles.max_bounces=10; sc.cycles.diffuse_bounces=6
else:
    N=MODE=="night"; bg.inputs[0].default_value=(.8,.88,1,1); bg.inputs[1].default_value=.12 if N else .8
    s=bpy.data.lights.new("Sun","SUN"); s.energy=.15 if N else 3.2; s.angle=.09; s.color=(.6,.75,1) if N else (1,.93,.84); so=bpy.data.objects.new("Sun",s); sc.collection.objects.link(so); so.rotation_euler=(math.radians(-24),math.radians(-20),0)
    bpy.ops.mesh.primitive_plane_add(size=80,location=(3,1.2,-28*IN)); gp=bpy.context.object; m=bpy.data.materials.new("Pad"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.32,.33,.33,1) if N else (.62,.64,.64,1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.95; gp.data.materials.append(m)
    if N:
        for x in ((30,48) if R_ else (-20,48)),(110,60),((sum([i for i in G["P"]["items"] if i["k"]=="bunks"][0]["x"])/2),48): area(x[0],x[1],72,30,30,14,(1,.66,.38))
    c="top" if "top" in A else "air"
    x0=0 if R_ else -53; hx=L+60; mx=(x0+hx)/2
    if c=="top": cd.type="ORTHO"; cd.ortho_scale=400*IN; cam.location=((L+74-200)*IN,40*IN,12)
    else: aim((mx+55,-170,400),(mx+2,40,0)); cd.lens=41
    kam.gpu(48 if Q else 256,*((1400,630) if c=="top" else (1200,750)) if Q else ((4800,2160) if c=="top" else (2400,1500))); sc.view_settings.exposure=.25
sc.render.filepath=str(OUT/f"{'q-' if Q else ''}{ID}-in-{SHOT}{'-top' if 'top' in A else ''}.png"); bpy.ops.render.render(write_still=True); print("DONE in",ID,SHOT)
