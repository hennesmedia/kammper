"""The real camper, seen flat from the side and from above, to lay into the wind test pictures.
blender -b --factory-startup --python blender/windview.py -- T|R final|ordinary <out folder>      Then run tools/wind/flow.py.
The SUV (and the ordinary trailer) are the exact shapes from the test, wind/shapes/*.stl. The Kammper is today's drawing, set on the same hitch ball."""
import bpy,bmesh,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam
B,C,OUT=sys.argv[sys.argv.index("--")+1:][:3]; ID="U" if B=="T" else "R"; IN=.0254; F=C=="final"; OUT=Path(OUT).resolve(); OUT.mkdir(parents=True,exist_ok=True)
sc=kam.clear(); P=kam.PLANS[ID]; hx=P["length"]+P["tongue"]
def mat(n,c,r,coat=0,m=0):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value=(*c,1); b["Roughness"].default_value=r; b["Coat Weight"].default_value=coat; b["Metallic"].default_value=m; return q
if F:
    G=kam.outside(ID)
    for q in G["opened"]+G["aco"]+G["sl"]: q.hide_render=True
    for q in G["new"]:
        if "step" in q.name.lower(): q.hide_render=True      # folded away on the road
    M=G["M"]["white"].node_tree.nodes["Principled BSDF"].inputs; M["Base Color"].default_value=(.8,.8,.785,1)
# test shape: nose of the SUV at x 0, air blows toward +x.  Camper: hitch ball at hx, nose toward +x.  Turn the test shape into camper space.
bpy.ops.wm.stl_import(filepath=str(kam.H.parent/f"wind/shapes/t_{'final' if F else 'ordinary'}_{B}.stl")); s=bpy.context.object; tail=max(v.co.x for v in s.data.vertices); ball=tail-(hx+(0 if F else 6))*IN
s.data.transform(Matrix.Translation((ball+hx*IN,48*IN,-28*IN+.008))@Matrix.Rotation(math.pi,4,"Z")); cut=(hx+5)*IN
def part(o,keep,name,m):
    d=o.data.copy(); q=bpy.data.objects.new(name,d); sc.collection.objects.link(q); b=bmesh.new(); b.from_mesh(d)
    g=b.verts[:]+b.edges[:]+b.faces[:]; bmesh.ops.bisect_plane(b,geom=g,plane_co=(cut,0,0),plane_no=(1,0,0),clear_inner=keep=="car",clear_outer=keep!="car"); b.to_mesh(d); d.materials.clear(); d.materials.append(m)
    sm=q.modifiers.new("s","SMOOTH"); sm.factor=.5; sm.iterations=4; [setattr(f,"use_smooth",True) for f in d.polygons]; return q
CAR=part(s,"car","Tested SUV",mat("SUV",(.055,.075,.09),.38,.5))
if not F:            # same blocks the test shape was sealed from, so the edges stay crisp
    src=(kam.H.parent/"tools/wind/shapes.py").read_text(encoding="utf8").split("def finish")[0].replace("A=sys.argv[sys.argv.index(\"--\")+1:]","A=[OUT_]").replace("__file__","SHAPES")
    ns={"OUT_":str(OUT),"SHAPES":str(kam.H.parent/"tools/wind/shapes.py")}; exec(src,ns); t=ns["ordinary"](P); d=bpy.data.meshes.new("Ordinary"); t.bm.to_mesh(d); d.transform(Matrix.Translation(((hx-324)*IN,0,-28*IN)))
    o=bpy.data.objects.new("Ordinary",d); sc.collection.objects.link(o); [d.materials.append(m) for m in (mat("Box",(.62,.6,.55),.45,.3),mat("Tire",(.02,.02,.022),.8),mat("Frame",(.05,.055,.06),.5),mat("Tanks",(.75,.76,.77),.35,.3))]
    for f in d.polygons:
        x,y,z=(f.center[i]/IN for i in range(3)); z+=28; L_=P["length"]
        f.material_index=1 if z<28.5 and abs(y-48)>33 and any(abs(x-a)<14.6 for a in P["axles"]) and x>40 else 3 if L_+8<x<L_+28 and z>21.5 else 2 if z<24 or x>L_+1 else 0
if not F:
    L_=P["length"]
    for u,v,z0,z1 in ((.1,.24,64,86),(.42,.56,66,84),(.72,.88,58,86)):       # painted on: the test shape has flat walls
        bpy.ops.mesh.primitive_cube_add(size=1,location=((u+v)/2*L_*IN,92.2*IN,((z0+z1)/2-28)*IN)); q=bpy.context.object; q.scale=((v-u)*L_*IN,.3*IN,(z1-z0)*IN); q.data.materials.append(mat("Glass",(.015,.018,.02),.1))
s.hide_render=True; bpy.data.objects.remove(s)
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.83,.9,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
for r,e in (((-52,0,205),2.6),((50,0,150),.7)):
    l=bpy.data.lights.new("Sun","SUN"); l.energy=e; l.angle=.25; o=bpy.data.objects.new("Sun",l); sc.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in r]
X0,X1,Z1,WD=-1.5,19.0,4.9,3840; X=lambda x:ball+hx*IN-x          # test x to camper x
sc.render.film_transparent=True; cx=X((X0+X1)/2); cd=bpy.data.cameras.new("C"); cd.type="ORTHO"; cd.ortho_scale=X1-X0; cd.clip_end=100; cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam
for view,H_ in (("side",Z1),("top",4.4)):
    h=round(1920*H_/(X1-X0)/2)*4; kam.gpu(96,WD,h); sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGBA"
    if view=="side": d=Vector((0,-1,0)); up=Vector((0,0,1)); cam.location=(cx,48*IN+20,-28*IN+h/WD*(X1-X0)/2)
    else: d=Vector((0,0,-1)); up=Vector((0,-1,0)); cam.location=(cx,48*IN,30)
    r=d.cross(up); cam.rotation_euler=Matrix((r,up,-d)).transposed().to_euler(); sc.render.filepath=str(OUT/f"{C}-{B}-{view}.png"); bpy.ops.render.render(write_still=True)
print("DONE wind view",B,C)
