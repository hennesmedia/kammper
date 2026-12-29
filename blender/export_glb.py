"""Light 3D models for the web viewer.  blender -b --factory-startup --python export_glb.py -- <plan|out-R|out-T>"""
import bpy,sys,os,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam
W=sys.argv[sys.argv.index("--")+1]; IN=.0254; AS=Path(os.environ.get("KAM_ASSETS","S:/kammper-work")); sc=kam.clear(); OUT_=W.startswith("out"); T_="site/models"
if OUT_:
    I="R" if W.endswith("R") else "U"; G=kam.outside(I)
    for q in G["opened"]+G["aco"]: bpy.data.objects.remove(q)
    objs=[o for o in sc.objects]; slide={o.name for o in G["sl"]}
    b=[o for o in objs if o.name.startswith("Body")][0]; bv=b.modifiers.new("b","BEVEL"); bv.width=.9*IN; bv.segments=2; bv.limit_method="ANGLE"; bv.angle_limit=math.radians(9); bv.harden_normals=True; [setattr(f,"use_smooth",True) for f in b.data.polygons]
else:
    G=kam.inside(W,"empty",60); objs=[o for o in sc.objects]; slide=set()
M=G["M"]
FLAT=dict(ply=(.72,.52,.33),ply2=(.74,.55,.36),cush=(.12,.135,.145),linen=(.86,.84,.8),blank=(.14,.22,.235),rust=(.55,.19,.07),pillow=(.9,.89,.86),counter=(.74,.73,.71),wetfl=(.42,.44,.45),steel=(.6,.61,.63),floor=(.32,.22,.14),white=(.82,.82,.81),grey=(.06,.063,.068) if OUT_ else (.07,.075,.08))
TEX={"ply":"oak_veneer_01","ply2":"oak_veneer_01","floor":"laminate_floor_02"}
for k,m in M.items():
    t=m.node_tree; b=t.nodes["Principled BSDF"]
    for i in ("Base Color","Normal","Roughness","Emission Strength","Alpha"):
        for l in list(b.inputs[i].links): t.links.remove(l)
    if k in FLAT: b.inputs["Base Color"].default_value=(*FLAT[k],1)
    if k in TEX and not OUT_ and (AS/f"tex/{TEX[k]}/diff.jpg").exists():
        im=bpy.data.images.load(str(AS/f"tex/{TEX[k]}/diff.jpg"),check_existing=True); im.scale(512,512) if im.size[0]>512 else None; n=t.nodes.new("ShaderNodeTexImage"); n.image=im; t.links.new(n.outputs[0],b.inputs["Base Color"])
    if k=="glass": b.inputs["Base Color"].default_value=(.02,.03,.035,1) if OUT_ else (.35,.5,.56,1); b.inputs["Alpha"].default_value=1 if OUT_ else .45
dg=bpy.context.evaluated_depsgraph_get(); GR={}
KEEP=("Sofa seat","Sofa back","Bench seat","Bench back","Table","Plate","Cup","Laptop","Stool","Folding leg"); inv={m.name:k for k,m in M.items()}
for o in objs:
    if o.type!="MESH": continue
    e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); n=o.name; xs=[v.co.x/IN for v in me.vertices]; cx=(min(xs)+max(xs))/2 if xs else 0
    g="Legs" if W!="R" and n.startswith(("Leg","Foot","Slide leg","Slide rail")) else "SlideFace" if n.startswith("Slide face") else "Slide" if (n in slide or (not OUT_ and W!="R" and (n.startswith("Slide") and "rail" not in n or (n.startswith("Pillow") and cx<0)))) else "SlideFace" if n.startswith("Slide face") else "Camp" if (not OUT_ and (n.startswith(KEEP) or n.startswith("Pillow") and 33<cx<110 and W!="R")) else "Body"
    if W=="R" and not OUT_: g="Body"
    if len(me.polygons)>2500:
        t=bpy.data.objects.new("t",me); sc.collection.objects.link(t); d=t.modifiers.new("d","DECIMATE"); d.ratio=2200/len(me.polygons)*(1 if len(me.polygons[0].vertices)>3 else 2); dg2=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg2)); bpy.data.objects.remove(t)
        for f in me.polygons: f.use_smooth=True
    k=inv.get(me.materials[0].name if me.materials else "",None)
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    if k in TEX and not OUT_:
        uv=me.uv_layers.new(name="UV"); sz=1.6 if k=="floor" else 1.1
        for f in me.polygons:
            a=max(range(3),key=lambda i:abs(f.normal[i]))
            for li in f.loop_indices:
                c=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((c.y,c.z) if a==0 else (c.z if k!="floor" and me.vertices and 0 else c.x,c.z) if a==1 else (c.x,c.y)); uv.data[li].uv=(uv.data[li].uv[1]/sz,uv.data[li].uv[0]/sz) if (a==0 or k=="floor" and 0) else (uv.data[li].uv[0]/sz,uv.data[li].uv[1]/sz)
    elif not OUT_: me.uv_layers.new(name="UV")
    GR.setdefault(g,[]).append(me)
for o in list(sc.objects): bpy.data.objects.remove(o)
for g,ms in GR.items():
    os_=[]
    for me in ms: o=bpy.data.objects.new(g,me); sc.collection.objects.link(o); os_.append(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join(); os_[0].name=g; print(g,len(os_[0].data.polygons))
f=kam.H.parent/T_/f"{W}.glb"; bpy.ops.export_scene.gltf(filepath=str(f),export_format="GLB",export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_image_format="JPEG",export_jpeg_quality=80,export_animations=False,export_apply=True); print("DONE",W,round(f.stat().st_size/1e6,2),"MB")
