"""Clean studio pictures of the outside, for the outside-parts review.
blender -b --factory-startup --python outside_views.py -- PLAN VIEW OUT.jpg [lens=..] [samples=..] [w=..]
VIEW: row road door back hitch hose handle handle-open roofdoors top.  Env KAM_GPU picks the card."""
import sys,math,bpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam
a=sys.argv[sys.argv.index("--")+1:]; ID,VIEW,OUT=a[:3]; O=dict(x.split("=") for x in a[3:] if "=" in x); IN=.0254
sc=kam.clear(); G=kam.outside(ID,*[x for x in a[3:] if "=" not in x]); L=G["L"]; hx=G["hx"]
for q in G["opened"]+G["aco"]+(G["sl"] if VIEW not in ("back","hose") else []): q.hide_render=True
if VIEW=="hose": G["open_hose"]()
if VIEW=="handle-open": G["open_grab"]()
if VIEW in ("steps","steps-night"): G["open_steps"]()
if VIEW.startswith("fold"): G["open_steps"](*{"1":(1,0,0),"2":(1,.55,0),"3":(1,1,0),"4":(1,1,.5),"5":(1,1,1)}[VIEW[4]])
if VIEW=="steps-night": G["open_grab"](); sc.view_settings.exposure=1.7
for mt_,e_ in (("Tail light",.45),("Warm pod",.8)):      # studio light is bright already: glowing parts at full strength turn pink or peach
    m_=bpy.data.materials.get(mt_)
    if m_ and m_.use_nodes: m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=e_
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.82,.85,1); w.node_tree.nodes["Background"].inputs[1].default_value=float(O.get("world",.45))
bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-28*IN)); g=bpy.context.object; m=bpy.data.materials.new("Ground"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.5,.5,.48,1); b.inputs["Roughness"].default_value=.95; g.data.materials.append(m)
for loc,e,sz in (((-6,-8,10),4,6),((8,-9,6),2.2,8),((0,10,8),1.6,10)):
    l=bpy.data.lights.new("Key","AREA"); l.energy=e*900*float(O.get("lux",.5)); l.size=sz; o=bpy.data.objects.new("Key",l); o.visible_camera=False; o.location=loc; sc.collection.objects.link(o); d=o.location*-1+Vector((hx*IN/2,0,0)); o.rotation_euler=d.to_track_quat("-Z","Y").to_euler()
sun=bpy.data.lights.new("Sun","SUN"); sun.energy=float(O.get("sun",1.3)); sun.angle=math.radians(20); so=bpy.data.objects.new("Sun",sun); so.visible_camera=False; sc.collection.objects.link(so); so.rotation_euler=(math.radians(50),math.radians(15),math.radians(-35))
P=G["P"]; xh=G["xh"]; cx=hx/2; q_=G["GQ"]("Water heater"); TX=(q_[0]+q_[1])/2-8; qa=G["GQ"]("Fill cap box"); qb=G["GQ"]("50 amp cap box"); RX=(qa[0]+qb[1])/2; qf=G["GQ"]("Fridge intake vent box"); FX=(qf[0]+qf[1])/2; FR=qf[2]
V={"road":((cx-90,48+660,50),(cx,48,24),70),"door":((cx+90,48-660,50),(cx,48,24),70),"back":((-640,48+90,50),(0,48,30),110),"hitch":((hx+62,48+58,24),(hx-16,48,-6),45),
   "hose":((-34,150,26),(9,90,6),50),"handle":((xh+34,-58,50),(xh+1.5,4,43),50),"handle-open":((xh+34,-58,50),(xh+1.5,2,43),50),"roofdoors":((TX-26,92+88,34),(TX-4,92,22),50),"top":((cx,48,900),(cx,48,60),40),"fridge":((FX-70,92*(1 if FR>48 else -.0)+(80 if FR>48 else -76),30),(FX+8,92 if FR>48 else 4,22),50),"row":((RX-4,92+100,18),(RX+4,92,10),50)}
V["steps"]=V["fold1"]=V["fold2"]=V["fold3"]=V["fold4"]=V["fold5"]=V["steps-night"]=V["steps-closed"]=((G["ST1"]+62,-92,14),(G["ST0"]+5,-4,-9),40)
p,t,lens=V[VIEW]; 
cd=bpy.data.cameras.new("C"); cd.lens=float(O.get("lens",lens)); cd.clip_end=800; cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam; cam.location=Vector(p)*IN; cam.rotation_euler=(Vector(t)*IN-cam.location).to_track_quat("-Z","Y").to_euler()
W=int(O.get("w",1920)); kam.gpu(int(O.get("samples",128)),W,int(W*9/16)); sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=93; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True); print("DONE",OUT)

