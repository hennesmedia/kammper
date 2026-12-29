"""Wind test shapes: both Kammper bodies, and an ordinary trailer of the same length, width and height for each.
blender -b --factory-startup --python tools/wind/shapes.py -- <out folder> [suv.stl]
Inches: x back to front, hitch ball at x 324, y centered on 48, z from the road. suv.stl is any vehicle in that same space, in meters.
The files we tested are already in wind/shapes/ with the SUV in them, so you only need this to test a change."""
import bpy,bmesh,json,math,sys
from pathlib import Path
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index("--")+1:]; OUT=Path(A[0]); OUT.mkdir(parents=True,exist_ok=True); SUV=A[1] if len(A)>1 else None; IN=.0254
PL={p["id"]:p for p in json.loads((Path(__file__).resolve().parents[2]/"plans/plans.json").read_text())["plans"]}
def lerp(t,x):
    if x<=t[0][0]: return t[0][1]
    for (a,u),(b,v) in zip(t,t[1:]):
        if x<=b: return u+(v-u)*(x-a)/(b-a)
    return t[-1][1]
class Tr:
    def __init__(s,dx): s.bm=bmesh.new(); s.dx=dx
    def solid(s,v,f):
        q=[s.bm.verts.new(((x+s.dx)*IN,y*IN,z*IN)) for x,y,z in v]; fs=[s.bm.faces.new([q[i] for i in g]) for g in f]; bmesh.ops.recalc_face_normals(s.bm,faces=fs)
    def box(s,x0,x1,y0,y1,z0,z1): s.solid([(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
    def prof(s,p,y0,y1): k=len(p); s.solid([(x,y0,z) for x,z in p]+[(x,y1,z) for x,z in p],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)])
    def cyl(s,x,y,z,r,w,ax="Y"): bmesh.ops.create_cone(s.bm,cap_ends=True,segments=40,radius1=r*IN,radius2=r*IN,depth=w*IN,matrix=Matrix.Translation(Vector((x+s.dx,y,z))*IN)@(Matrix.Rotation(math.pi/2,4,"X") if ax=="Y" else Matrix()))
    def tongue(s,L,T):
        for k in (-1,1): s.solid([(x,y,z) for z in (17,21) for x,y in ((L-12,48+k*30),(L-12,48+k*26),(L+T-3,48-k*1),(L+T-3,48+k*3))],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
        s.box(L+T-7,L+T+4,45,51,14,21); s.box(L+T-15,L+T-12,46.5,49.5,15,38)
    def wheels(s,axs,yo,r=14):
        for x in axs:
            for k in (-1,1): s.cyl(x,48+k*yo,r,r,8)
            s.box(x-1.5,x+1.5,48-yo,48+yo,13,16)
def final(p):
    L,T=p["length"],p["tongue"]; t=Tr(324-L-T); k=88/96; o=p["outline"]; xs=[a for a,_ in o]; bx=p.get("base_xs",xs)
    bot=lambda x:lerp(list(zip(bx,[-10,-18,-18,-18,-7,3])),x)+28; ch=lambda x:lerp(list(zip(bx,[8,6,6,6,9,10])),x); top=lambda x:lerp(p["top"],x)+30.5; V=[]; f=[]; n=len(xs)
    for x in xs:
        h,b,tz,c=lerp(o,x),bot(x),top(x),ch(x); s_=[(h-1.5,b),(h,b+3),(h,max(tz-c,b+4)),(h-c*1.3,tz)]; V+=[(x,48-y,z) for y,z in s_]+[(x,48+y,z) for y,z in s_[::-1]]
    for i in range(n-1): f+=[(i*8+j,i*8+(j+1)%8,i*8+8+(j+1)%8,i*8+8+j) for j in range(8)]
    t.solid(V,f+[tuple(range(8)),tuple(range((n-1)*8,n*8))])
    c=[(x,48+(y-48)*k) for x,y in [(L-1,12.5),(L+22,15.5),(L+27,32),(L+27,64),(L+22,80.5),(L-1,83.5)]]
    t.solid([(x,y,17) for x,y in c]+[(x-(x-L)*.25 if x>L else x,48+(y-48)*.92,48.5-max(x-L,0)*.12) for x,y in c],[tuple(range(6)),tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)])
    t.wheels(p["axles"],40*k); t.tongue(L,T); rt=top(100)
    a,b=((90,148.7) if p["id"]=="R" else (61,145.5)); t.prof([(a,rt-1),(a,rt+2.4),(b,rt+2.4),(b+4,rt-.2),(b+3.3,rt-1)],20.5,75.7)
    x=152 if p["id"]=="R" else 150; t.box(x,x+17,39,56,rt-1,rt+4.1)
    return t
def ordinary(p):
    L,T,rt=p["length"],p["tongue"],108; t=Tr(324-L-T); y0,y1=4,92
    t.prof([(0,30),(0,rt-14),(26,rt),(L-26,rt),(L,rt-14),(L,34),(L-10,22),(8,22)],y0,y1)
    m=L/258; t.box(110*m,110*m+28,34,62,rt-1,rt+13); t.box(20,L-20,20,24,16,23); t.box(20,L-20,72,76,16,23)
    t.box(38*m,214*m,y0-4,y0+1,rt-8,rt-2); [t.box(x,x+3,y0-3,y0+1,36,rt-6) for x in (39*m,210*m)]
    t.wheels(p["axles"],40); t.box(160*m,190*m,y0-2,y0+10,14,23); t.tongue(L,T); t.cyl(L+18,42,32,7,22,"Z"); t.cyl(L+18,55,32,7,22,"Z"); t.box(L+4,L+12,36,60,20,32); t.box(-6,1,14,82,20,25)
    return t
def finish(tr,name,voxel=.03,ratio=.35):
    """One sealed skin, nose toward -x, tires 8 mm into the road, then STL."""
    if SUV: bpy.ops.wm.stl_import(filepath=SUV); s=bpy.context.object; me=s.data.copy(); me.transform(s.matrix_world); tr.bm.from_mesh(me); bpy.data.objects.remove(s)
    me=bpy.data.meshes.new("raw"); tr.bm.to_mesh(me); o=bpy.data.objects.new("raw",me); bpy.context.scene.collection.objects.link(o)
    r=o.modifiers.new("Seal","REMESH"); r.mode="VOXEL"; r.voxel_size=voxel; o.modifiers.new("Lighter","DECIMATE").ratio=ratio; bpy.context.view_layer.update()
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.transform(Matrix.Rotation(math.pi,4,"Z")); c=[v.co for v in m.vertices]; ys=[v.y for v in c]
    m.transform(Matrix.Translation((-min(v.x for v in c),-(min(ys)+max(ys))/2,-min(v.z for v in c)-.008))); q=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(q)
    bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); bpy.context.view_layer.objects.active=q; bpy.ops.wm.stl_export(filepath=str(OUT/f"{name}.stl"),export_selected_objects=True); print("DONE",name,len(m.polygons)); bpy.data.objects.remove(o); q.hide_render=True
for k,i in (("T","U"),("R","R")): finish(final(PL[i]),"t_final_"+k); finish(ordinary(PL[i]),"t_ordinary_"+k)
