"""A plain, unbranded electric SUV to tow with.  car.build(x0) puts it with its hitch ball at x0 (inches), nose toward +x, centered on y=48.
Scaled at the end to a full-size electric SUV, about 204 in long.  Simple shape, not a copy of any real car."""
import bpy,bmesh,math
from mathutils import Vector,Matrix
IN=.0254
def build(ball,y0=48,paint=(.1,.12,.15),lights=False):
    sc=bpy.context.scene; new=[]
    def mat(n,c,r,m=0,e=0,coat=0):
        q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value=(*c,1); b["Roughness"].default_value=r; b["Metallic"].default_value=m; b["Coat Weight"].default_value=coat; b["Coat Roughness"].default_value=.03
        if e: b["Emission Color"].default_value=(*c,1); b["Emission Strength"].default_value=e
        return q
    PA,GL,BK,RB,AL=mat("Car paint",paint,.3,.75,0,1),mat("Car glass",(.008,.01,.012),.02),mat("Car trim",(.012,.012,.013),.45),mat("Car tire",(.016,.016,.016),.85),mat("Car wheel",(.09,.09,.095),.3,.9)
    RL,WL=mat("Car tail light",(1,.02,.01),.3,0,6 if lights else 2),mat("Car headlight",(1,.97,.9),.2,0,8 if lights else 3)
    # stations: x, half width low/mid/shoulder, z bottom, z shoulder, belt z, roof half width, roof z   (x from the back bumper)
    ST=[(0,27,31,29,16,35,37,24,38.2),(3.5,32.5,35.5,33.5,11,36,41,26.5,43.5),(10,34.5,37,35.2,9,37,43,27.6,49),(24,35.2,37.8,36,8.6,37.2,43,27.4,57.6),(46,35.6,38,36.2,8.2,36.6,42.2,27.4,62.4),(72,35.6,38,36.2,8,36,41,27.2,64),(98,35.6,38,36.2,8,35.4,40,26.6,62.8),(118,35.6,38,36.2,8.2,35.2,39.6,25.6,57.8),(136,35.4,37.8,36,8.6,35,39.4,27,48),(147,35,37.5,35.8,9,34.6,38.6,29.5,42.2),(166,33.6,36.6,35,9.6,33.2,36.8,29,40),(180,30,34,32.6,10.5,30.6,33.8,26.5,36.6),(187,25,29,28,13,27,29.5,23,31.5)]
    V=[];F=[];mi=[]; n=10
    for x,a,b,c,z0,zs,zb,r,zr in ST:
        half=[(a-7,z0),(a,z0+1.4),(b,z0+(zs-z0)*.38),(b-.3,z0+(zs-z0)*.75),(c+.6,zs),(c-1.4,zb),(r+1,zr-(zr-zb)*.16),(r-4,zr-.3),(r*.45,zr+.5),(0,zr+.7)]
        V+=[(x,y,z) for y,z in half]+[(x,-y,z) for y,z in half[:-1][::-1]]
    m=2*n-1; G_=lambda i,j:(5<=j<=5 and 3<=i<=7) or (6<=j<=12 and i in (1,2) and 7<=j<=11) or (7<=j<=10 and i in (7,8)) or (13<=j<=13 and 3<=i<=7) or (j in (7,8,9,10) and 3<=i<=6)
    for i in range(len(ST)-1):
        for j in range(m):
            F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j)); k=0
            if (j in (5,12) and 2<=i<=7) or (j in (7,8,9,10) and (i in (1,2,3,4,5,6,7))): k=1      # side glass, back glass, glass roof, windshield
            if j in (0,17,18): k=2
            mi.append(k)
    F+=[tuple(range(m)),tuple(range((len(ST)-1)*m,len(ST)*m))]; mi+=[0,0]
    x0=ball+7-0      # ball sits 7 in behind the bumper
    W=Matrix.Scale(IN,4)@Matrix.Translation((x0,y0,-28))
    me=bpy.data.meshes.new("Car"); me.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    cr=bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
    for e in bm.edges:
        js=sorted(v.index%m for v in e.verts); i_=[v.index//m for v in e.verts]
        if js[0]==js[1] and js[0] in (4,5,13,14): e[cr]=.55
        if js[0]==js[1] and js[0] in (1,17): e[cr]=.6
        if {f.material_index for f in e.link_faces}=={0,1}: e[cr]=.7
    bm.to_mesh(me); bm.free()
    for q in (PA,GL,BK,RB): me.materials.append(q)
    for f,k in zip(me.polygons,mi): f.material_index=k; f.use_smooth=True
    o=bpy.data.objects.new("Car body",me); sc.collection.objects.link(o); new.append(o); o.matrix_world=W; s=o.modifiers.new("s","SUBSURF"); s.levels=s.render_levels=4
    WX=(36,150); cut=[]
    for x in WX:
        for s_ in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=15.6,depth=16,location=(0,0,0),rotation=(math.pi/2,0,0)); c=bpy.context.object; bpy.ops.object.transform_apply(rotation=True); c.data.materials.append(BK); c.matrix_world=W@Matrix.Translation((x,s_*35,14.3)); c.hide_render=True; c.display_type="WIRE"; b=o.modifiers.new("arch","BOOLEAN"); b.object=c; b.operation="DIFFERENCE"; b.solver="EXACT"; b.material_mode="TRANSFER"; new.append(c)
    spin=[]
    def lathe(prof,mt,par,side,seg=72):
        v=[(rr*math.cos(6.28319*k/seg),side*w,rr*math.sin(6.28319*k/seg)) for w,rr in prof for k in range(seg)]; f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(len(prof)-1) for k in range(seg)]
        q=bpy.data.meshes.new("Wheel"); q.from_pydata([[a*IN for a in p] for p in v],[],f); q.materials.append(mt); [setattr(p,"use_smooth",True) for p in q.polygons]; t=bpy.data.objects.new("Car wheel",q); sc.collection.objects.link(t); t.parent=par; new.append(t); return t
    for x in WX:
        for sd in (-1,1):
            e=bpy.data.objects.new("Car spin",None); sc.collection.objects.link(e); e.location=(Vector((x0+x,y0+sd*32.6,-28+14))*IN); spin.append(e); new.append(e)
            lathe([(-4,9.6),(-4.4,12),(-3.7,13.7),(-2,14),(2.4,14),(4,13.6),(4.6,12),(4.3,10)],RB,e,sd); lathe([(4.2,10.1),(4.4,9.7),(3.2,9.2),(-3.5,9)],AL,e,sd); lathe([(.4,9.2),(.4,.02)],BK,e,sd); lathe([(3.2,2.6),(3.5,2.1),(3.5,.02)],AL,e,sd)
            for k in range(5):
                a=2*math.pi*k/5
                for da in (-.13,.13):
                    v=[]
                    for rr,hw,yy in ((1.8,.8,3.4),(9.5,.62,3.9)):
                        for h,d in ((-hw,0),(hw,0),(hw,-1.6),(-hw,-1.6)): an=a+da*(rr/9.5)*2; v.append((rr*math.cos(an)-h*math.sin(an),sd*(yy+d),rr*math.sin(an)+h*math.cos(an)))
                    q=bpy.data.meshes.new("Spoke"); q.from_pydata([[c*IN for c in p] for p in v],[],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); q.materials.append(AL); t=bpy.data.objects.new("Car wheel",q); sc.collection.objects.link(t); t.parent=e; new.append(t)
    # lights, seams and trim, wrapped onto the body
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); inv=o.matrix_world.inverted()
    def ribbon(pts,wd,mt,off=.18,axis=(1,0,0),up=(0,0,1)):
        v=[]; d=Vector(axis); u=Vector(up)
        for p in pts:
            for s_ in (-1,1):
                q=Vector(p)+u*wd/2*s_; h,l,nn,_=ev.ray_cast(q-d*60,d); v.append((l+nn*off) if h else q)
        f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)]; q=bpy.data.meshes.new("Trim"); q.from_pydata([tuple(W@p) for p in v],[],f); q.materials.append(mt); t=bpy.data.objects.new("Car trim",q); sc.collection.objects.link(t); new.append(t); so=t.modifiers.new("s","SOLIDIFY"); so.thickness=.004; so.offset=1; [setattr(p,"use_smooth",True) for p in q.polygons]
    ln=lambda a,b,k=40:[tuple(a[j]+(b[j]-a[j])*i/k for j in range(3)) for i in range(k+1)]
    ribbon(ln((0,-30.5,34.2),(0,30.5,34.2)),1.7,RL,axis=(1,0,0)); ribbon(ln((0,-24,20.5),(0,24,20.5)),5,BK,.1)
    ribbon(ln((188,-29,28.6),(188,-14,28)),1.5,WL,axis=(-1,0,0)); ribbon(ln((188,14,28),(188,29,28.6)),1.5,WL,axis=(-1,0,0)); ribbon(ln((188,-22,16.5),(188,22,16.5)),3.6,BK,.1,axis=(-1,0,0))
    for sd in (-1,1):
        ax=(0,-sd,0)
        for x,zt in ((54,40),(93,39),(128,37)): ribbon([(x+(z-10)*0+(0 if x!=54 or z>26 else (26-z)*.4),sd*40,z) for z in [10+i*(zt-10)/24 for i in range(25)]],.28,BK,.02,axis=ax,up=(1,0,0))
        for x in (88,48.5): ribbon(ln((x-8,sd*40,34.2),(x-1,sd*40,34.2),8),1.0,BK,.05,axis=ax)
        for xa,za,xb,zb in ((93,41,88,58),(56,43,58,59)): ribbon([(xa+(xb-xa)*i/16,sd*40,za+(zb-za)*i/16) for i in range(17)],2.6,BK,.06,axis=ax,up=(1,0,0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=16); q=bpy.context.object; q.matrix_world=W@Matrix.Translation((119,sd*40.6,41.5))@Matrix.Diagonal((2.6,4.6,2.9,1)); q.data.materials.append(PA); [setattr(p,"use_smooth",True) for p in q.data.polygons]; new.append(q)
    def box(a,b,m_):
        bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.matrix_world=W@Matrix.Translation([(a[i]+b[i])/2 for i in range(3)])@Matrix.Diagonal([b[i]-a[i] for i in range(3)]+[1]); q.data.materials.append(m_); new.append(q)
    box((-9,-1.4,14),(20,1.4,16.8),BK); box((10,-24,10.5),(175,24,13),BK)
    k=1.09; par=bpy.data.objects.new("Car size",None); sc.collection.objects.link(par); par.location=Vector((ball,y0,-28))*IN; bpy.context.view_layer.update()      # full-size: about 204 in long and 70 in tall, the class that is rated to pull this
    for q in new:
        if q.parent is None: q.parent=par; q.matrix_parent_inverse=Matrix.Translation(-par.location)
    par.scale=(k,k,k)
    return dict(new=new,spin=spin,body=o)
if __name__=="__main__":
    import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam; sc=kam.clear(); c=build(0)
    w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load("S:/kammper-work/hdri/golden_gate_hills_8k.hdr"); w.node_tree.links.new(e.outputs[0],w.node_tree.nodes["Background"].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-28*IN)); q=bpy.data.materials.new("g"); q.use_nodes=True; q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.2,.2,.2,1); bpy.context.object.data.materials.append(q)
    cd=bpy.data.cameras.new("c"); cd.lens=45; cm=bpy.data.objects.new("c",cd); sc.collection.objects.link(cm); sc.camera=cm; kam.gpu(48,1000,560)
    for i,p in enumerate(((-190,-150,40),(420,-160,30),(100,-330,20))): cm.location=Vector(p)*IN; cm.rotation_euler=(Vector((100,48,-2))*IN-cm.location).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"S:/kammper-work/car{i}.png"; bpy.ops.render.render(write_still=True)
