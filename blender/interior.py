"""Inside of the camper, built from plans.json. Run through kam.py, which sets P (the plan), PID, MODE (day, night, bikes, road, under, empty),
ELL / ELL2 (L sofa / long sofa) and CUT (60 = roof lifted off at 60 in; 200 = full height with a ceiling). Inches, z from the floor."""
import bpy,bmesh,json,math,random
from mathutils import Vector,Matrix
sc=bpy.context.scene; IN=.0254; L=P["length"]; random.seed(4); FULL=CUT>100; PEOPLE=MODE=="day"; MODE="day" if MODE=="empty" else MODE
def lerp(t,x):
    t=[tuple(q) for q in t]
    if x<=t[0][0]: return t[0][1]
    for (a,u),(b,v) in zip(t,t[1:]):
        if x<=b: return u+(v-u)*(x-a)/(b-a)
    return t[-1][1]
half=lambda x: lerp(P["outline"],x); top=lambda x: lerp(P["top"],x); HT=lambda x:min(CUT,top(x)+2.4); HC=lambda x:HT(x)-.3; UPZ=min(CUT,76); WT=P.get("wall",2.5); inner=lambda x: half(x)-WT
# ---- materials
def mat(n,c,r=.5,m=0,noise=None,bump=0,c2=None,emit=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; b=t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    if emit: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=emit
    if noise:
        g=t.nodes.new("ShaderNodeNewGeometry"); mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=noise
        nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1; nz.inputs["Detail"].default_value=8
        t.links.new(g.outputs["Position"],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs["Vector"])
        if c2:
            cr=t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.32; cr.color_ramp.elements[1].position=.68
            cr.color_ramp.elements[0].color=(*c2,1); cr.color_ramp.elements[1].color=(*c,1)
            t.links.new(nz.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],b.inputs["Base Color"])
        if bump:
            bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=.004
            t.links.new(nz.outputs[0],bp.inputs["Height"]); t.links.new(bp.outputs[0],b.inputs["Normal"])
    return M
M=dict(ply=mat("Birch ply",(.68,.48,.28),.45,noise=(3,45,45),c2=(.55,.36,.19)),
 ply2=mat("Birch ply across",(.70,.50,.30),.45,noise=(45,3,45),c2=(.57,.38,.2)),
 grey=mat("Dark grey",(.07,.075,.08),.5), cush=mat("Seat fabric",(.17,.19,.2),.95,noise=(260,260,260),c2=(.11,.125,.135),bump=.6),
 linen=mat("Bed linen",(.83,.81,.77),.95,noise=(9,14,9),bump=.5), blank=mat("Blanket",(.16,.23,.24),.95,noise=(200,200,200),c2=(.11,.17,.18),bump=.6),
 rust=mat("Rust cushion",(.55,.2,.08),.95,noise=(260,260,260),c2=(.45,.15,.05),bump=.5), pillow=mat("Pillow",(.88,.87,.84),.95,noise=(12,12,12),bump=.4),
 counter=mat("Counter",(.72,.71,.69),.25,noise=(60,60,60),c2=(.62,.61,.6)), black=mat("Black glass",(.012,.012,.014),.08),
 ring=mat("Cooktop ring",(.25,.25,.26),.3), steel=mat("Stainless",(.62,.63,.65),.28,1,noise=(4,300,4),bump=.05),
 dark=mat("Dark metal",(.04,.04,.042),.4,.8), porc=mat("Porcelain",(.9,.9,.89),.12), wetfl=mat("Shower floor",(.42,.44,.45),.4,noise=(50,50,50),c2=(.35,.37,.38)),
 shade=mat("Shade cloth",(.5,.48,.43),.95), cap=mat("Wall cut",(.06,.062,.066),.7), skin_=mat("White shell",(.86,.87,.87),.3), glass=mat("Window",(.12,.2,.24),.08),
 ground=mat("Concrete pad",(.34,.335,.32),.95,noise=(1.6,1.6,1.6),c2=(.27,.265,.255)), alu=mat("Aluminum",(.6,.61,.62),.4,1),
 led=mat("LED",(1,.72,.45),.5,emit=7), plate=mat("Plate",(.85,.84,.8),.25), leaf=mat("Leaf",(.07,.2,.05),.6),
 screen=mat("Laptop",(.3,.31,.33),.4,.6), rug=mat("Rug",(.46,.43,.38),1,noise=(160,160,160),c2=(.36,.33,.29),bump=.8),
 skinA=mat("Skin",(.62,.38,.26),.55), hairA=mat("Hair brown",(.05,.028,.016),.7), hairB=mat("Hair light brown",(.16,.085,.04),.7),
 navy=mat("Navy shirt",(.045,.09,.17),.9), teal=mat("Teal shirt",(.05,.27,.27),.9), mustard=mat("Mustard shirt",(.6,.36,.06),.9), red=mat("Red shirt",(.5,.07,.05),.9),
 jeans=mat("Jeans",(.06,.09,.15),.95), khaki=mat("Khaki",(.36,.28,.18),.95), shoe=mat("Shoes",(.7,.69,.66),.7))
for k_ in ("ply","ply2"):      # end panels get upright grain
    t=M[k_].node_tree; mp=next(n for n in t.nodes if n.type=="MAPPING"); ge=next(n for n in t.nodes if n.type=="NEW_GEOMETRY"); m2=t.nodes.new("ShaderNodeMapping"); m2.inputs["Scale"].default_value=(45,45,3); t.links.new(ge.outputs["Position"],m2.inputs[0]); sx_=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(ge.outputs["Normal"],sx_.inputs[0]); ab=t.nodes.new("ShaderNodeMath"); ab.operation="ABSOLUTE"; t.links.new(sx_.outputs[0],ab.inputs[0]); gt=t.nodes.new("ShaderNodeMath"); gt.operation="GREATER_THAN"; gt.inputs[1].default_value=.7; t.links.new(ab.outputs[0],gt.inputs[0]); mv=t.nodes.new("ShaderNodeMix"); mv.data_type="VECTOR"; t.links.new(gt.outputs[0],mv.inputs["Factor"]); t.links.new(mp.outputs[0],mv.inputs[4]); t.links.new(m2.outputs[0],mv.inputs[5]); nz=next(n for n in t.nodes if n.type=="TEX_NOISE"); t.links.new(mv.outputs[1],nz.inputs["Vector"])
# floor planks
pf=mat("Floor planks",(.4,.27,.16),.42); t=pf.node_tree; b=t.nodes["Principled BSDF"]
g=t.nodes.new("ShaderNodeNewGeometry"); br=t.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value=1/IN
br.inputs["Brick Width"].default_value=44; br.inputs["Row Height"].default_value=6; br.inputs["Mortar Size"].default_value=.07; br.inputs["Mortar Smooth"].default_value=.3
br.inputs["Color1"].default_value=(.36,.25,.16,1); br.inputs["Color2"].default_value=(.27,.18,.11,1); br.inputs["Mortar"].default_value=(.07,.045,.03,1)
mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(3,60,1); nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1; nz.inputs["Detail"].default_value=8
mx=t.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs["Factor"].default_value=.55
t.links.new(g.outputs["Position"],br.inputs["Vector"]); t.links.new(g.outputs["Position"],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs["Vector"])
t.links.new(br.outputs["Color"],mx.inputs["A"]); t.links.new(nz.outputs["Color"],mx.inputs["B"]); t.links.new(mx.outputs["Result"],b.inputs["Base Color"]); M["floor"]=pf
# real cloth and wood (Poly Haven, CC0), tinted to our colors. Without the files the plain colors above stay
import os as os_
from pathlib import Path as Pa_
TX=Pa_(os_.environ.get("KAM_ASSETS","S:/kammper-work"))/"tex"
def cloth_(k,tex,size,tint=None,bump=.5,gain=1.):
    """tex laid over the part from three sides, one repeat every size inches. tint colors a gray version of it."""
    p=TX/tex/"diff.jpg"
    if not p.exists(): return
    t=M[k].node_tree; b=t.nodes["Principled BSDF"]; ge=t.nodes.new("ShaderNodeNewGeometry"); mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/(size*IN),)*3; t.links.new(ge.outputs["Position"],mp.inputs[0])
    def im(q,cs): i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(str(q),check_existing=True); i.image.colorspace_settings.name=cs; i.projection="BOX"; i.projection_blend=.15; t.links.new(mp.outputs[0],i.inputs[0]); return i
    c=im(p,"sRGB"); o=c.outputs[0]
    if tint:
        import numpy as np
        v=np.empty(len(c.image.pixels),dtype=np.float32); c.image.pixels.foreach_get(v); m=float((v.reshape(-1,4)[::97,:3].mean())**2.2); bw=t.nodes.new("ShaderNodeRGBToBW"); t.links.new(o,bw.inputs[0]); mr=t.nodes.new("ShaderNodeMath"); mr.operation="MULTIPLY"; mr.inputs[1].default_value=gain/max(m,.01); t.links.new(bw.outputs[0],mr.inputs[0]); mx_=t.nodes.new("ShaderNodeVectorMath"); mx_.operation="SCALE"; mx_.inputs[0].default_value=tint; t.links.new(mr.outputs[0],mx_.inputs["Scale"]); o=mx_.outputs[0]
    for l in list(b.inputs["Base Color"].links): t.links.remove(l)
    t.links.new(o,b.inputs["Base Color"])
    if (TX/tex/"disp.jpg").exists():
        bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=.003; t.links.new(im(TX/tex/"disp.jpg","Non-Color").outputs[0],bp.inputs["Height"])
        for l in b.inputs["Normal"].links: t.links.new(l.from_socket,bp.inputs["Normal"]); break
        t.links.new(bp.outputs[0],b.inputs["Normal"])
cloth_("cush","poly_wool_herringbone",11,(.15,.175,.19)); cloth_("rust","rough_linen",9,(.40,.125,.04),.7); cloth_("blank","waffle_pique_cotton",8,(.075,.125,.135),.8); cloth_("linen","rough_linen",16,(.80,.775,.73),.45); cloth_("pillow","rough_linen",14,(.86,.845,.81),.4)
cloth_("floor","laminate_floor_02",46,(.36,.245,.155)); cloth_("ply","oak_veneer_01",40,(.60,.42,.25)); cloth_("ply2","oak_veneer_01",40,(.62,.44,.265))
# ---- geometry (inches, z from the floor surface)
def add(n,me,m,bev=0,sm=False,seg=3):
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m])
    if bev:
        q=o.modifiers.new("b","BEVEL"); q.width=bev*IN; q.segments=seg; q.limit_method="ANGLE"
    if sm: [setattr(f,"use_smooth",True) for f in me.polygons]
    return o
def prism(n,pts,z0,z1,m,bev=0,sm=False,seg=3):
    """pts = [(x,y)] ; z0/z1 numbers or functions of x"""
    z0f=z0 if callable(z0) else (lambda x:z0); z1f=z1 if callable(z1) else (lambda x:z1)
    k=len(pts); v=[(x*IN,y*IN,z0f(x)*IN) for x,y in pts]+[(x*IN,y*IN,z1f(x)*IN) for x,y in pts]
    f=[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(n,me,m,bev,sm,seg)
def box(n,x0,x1,y0,y1,z0,z1,m,bev=0,sm=False,seg=3): return prism(n,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,m,bev,sm,seg)
def ell(n,c,r,m,rot=None):
    me=bpy.data.meshes.new(n); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((*r,1))); 
    if rot: me.transform(rot.to_4x4())
    me.transform(Matrix.Translation(c)); me.transform(Matrix.Scale(IN,4)); return add(n,me,m,0,True)
def cyl(n,x,y,z0,z1,r,m,seg=40):
    me=bpy.data.meshes.new(n); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=z1-z0); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Translation((x,y,(z0+z1)/2))); me.transform(Matrix.Scale(IN,4)); return add(n,me,m,.08)
def soft(n,pts,z0,z1,m,bev=2,wr=.5):
    """puffy cushion or bedding with light wrinkles"""
    o=prism(n,pts,z0,z1,m,bev,True,4); s=o.modifiers.new("r","REMESH"); s.mode="VOXEL"; s.voxel_size=.7*IN; s.use_smooth_shade=True
    sm=o.modifiers.new("s","SMOOTH"); sm.iterations=6
    tx=bpy.data.textures.new(n,"CLOUDS"); tx.noise_scale=.22; d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.texture_coords="GLOBAL"; d.strength=wr*IN; d.mid_level=.5; return o
def rect(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def pillow(x,y,w,h,z,m="pillow",ang=0):
    o=ell("Pillow",(0,0,0),(w/2,h/2,2.8),m); me=o.data      # squared-off ellipsoid
    for v in me.vertices:
        for i,a in ((0,w/2),(1,h/2)):
            q=v.co[i]/(a*IN); v.co[i]=math.copysign(abs(q)**.45,q)*a*IN
    me.transform(Matrix.Rotation(ang,4,"Z")); me.transform(Matrix.Translation((x*IN,y*IN,(z+2.2)*IN))); return o
def limb(pts,m,n):
    """rounded body part through [(point, radius)]"""
    bm=bmesh.new()
    for p,r in pts:
        q=bmesh.new(); bmesh.ops.create_uvsphere(q,u_segments=20,v_segments=12,radius=r); q.transform(Matrix.Translation(p)); me=bpy.data.meshes.new("t"); q.to_mesh(me); q.free(); bm.from_mesh(me)
    for (p,r),(q,s) in zip(pts,pts[1:]):
        d=Vector(q)-Vector(p); c=bmesh.new(); bmesh.ops.create_cone(c,cap_ends=True,segments=20,radius1=r,radius2=s,depth=d.length)
        c.transform(Matrix.Translation((Vector(p)+Vector(q))/2)@d.to_track_quat("Z","Y").to_matrix().to_4x4()); me=bpy.data.meshes.new("t"); c.to_mesh(me); c.free(); bm.from_mesh(me)
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); return me
def person(x,y,z,head,H,pose,shirt,pants,hair="hairA",wide=1.0,long=False):
    """head = facing angle in degrees (0 = toward the front). Lying: angle the head points to, on the back. Built at 73 in, scaled to H."""
    k=H/73; seat=pose=="sit"; lie=pose=="lie"
    hz=0 if seat else 37; w=wide
    parts={}
    parts[shirt]=[[((0,0,hz+3),6*w),((0,0,hz+12),6*w),((.3,0,hz+19),5.6*w)],[((0,-7*w,hz+19),3.1*w),((0,7*w,hz+19),3.1*w)],[((0,-4*w,hz+3),4.6*w),((0,4*w,hz+3),4.6*w)],[((0,-4*w,hz+14),4.8*w),((0,4*w,hz+14),4.8*w)]]
    leg=[]; feet=[]; arm=[]; hand=[]
    for s in (-1,1):
        if seat: leg.append([((0,s*4,2.4),3.6*w),((17,s*4.4,2.6),2.9),((18.5,s*4.4,-14),2.2)]); feet.append([((17.8,s*4.4,-16),1.9),((25,s*4.9,-16.3),1.7)])
        else: leg.append([((0,s*3.9,hz),3.9*w),((.4,s*4,19),2.7),((0,s*4,4),2.1)]); feet.append([((-1,s*4.1,1.9),1.9),((6.5 if not lie else 4,s*5,1.8 if not lie else 0),1.7)])
        e=(3,s*10.6*w,hz+9) if not lie else (0,s*11*w,hz+8); h=(11,s*7.5*w,hz+6.5) if not lie else (2,s*10.5*w,hz-2)
        arm.append([((0,s*8.6*w,hz+19),2.7*w),((e[0]*.6,s*10*w,hz+13),2.2)]); hand.append([((e[0]*.6,s*10*w,hz+13),1.7),(e,1.6),(h,1.25)]); hand.append([(h,1.4),((h[0]+3,h[1]-s*.6,h[2]),1.0)])
    parts[shirt]+=arm; parts[pants]=leg; parts["shoe" if not lie else "skinA"]=feet; 
    parts.setdefault("skinA",[]); parts["skinA"]=parts["skinA"]+hand+[[((.3,0,hz+22),2.3),((.6,0,hz+26),2.3)]]
    if lie: Rm=Matrix(((0,0,1),(0,1,0),(-1,0,0))).transposed() if False else Matrix(((0,0,1),(0,-1,0),(1,0,0)))
    else: Rm=Matrix.Identity(3)
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(head),4,"Z")@Rm.to_4x4()@Matrix.Scale(k,4)
    if lie: T=T@Matrix.Translation((0,0,-36.5))
    T=Matrix.Scale(IN,4)@T
    for m,ls in parts.items():
        bm=bmesh.new()
        for l in ls: bm.from_mesh(limb(l,m,"p"))
        me=bpy.data.meshes.new("Person "+m); bm.to_mesh(me); bm.free(); me.transform(T); o=add("Person "+m,me,m,0,True)
        r=o.modifiers.new("r","REMESH"); r.mode="VOXEL"; r.voxel_size=.45*IN; r.use_smooth_shade=True; s=o.modifiers.new("s","SMOOTH"); s.iterations=8
    hc=(1,0,hz+31.3)
    for n,c,rad,m in (("head",hc,(3.9,3.1,4.6),"skinA"),("nose",(4.9,0,hz+30.6),(.8,.55,.9),"skinA"),("hair",(hc[0]-.75,0,hc[2]+.75),(4.0,3.4,4.5),hair))+((("longhair",(-2.4,0,hz+27),(2.2,3.6,6),hair),) if long else ()):
        me=ell("Person "+n,c,rad,m).data; me.transform(Matrix.Scale(1/IN,4)); me.transform(T)
# ---- body
o=P["outline"]; xs=[a for a,_ in o]; NF=P["nose_from"]; floorpts=[(x,48-inner(x)) for x in xs]+[(x,48+inner(x)) for x in xs[::-1]]
prism("Floor",floorpts,-4,0,"floor")
wz=lambda x:min(CUT,top(x)+2.5)
UB=next((i for i in P["items"] if i["k"]=="ubench"),None); DN=bool(UB) and MODE=="night" and not ELL      # U sofa; DN = table down, made up as a bed
BIKES=MODE=="bikes" or (PID=="T" and MODE=="road")      # both bunks folded up, bikes inside
M_=M["doormesh"]=bpy.data.materials.new("Door screen"); M_.use_nodes=True; t_=M_.node_tree; t_.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.02,.02,.022,1); x_=t_.nodes.new("ShaderNodeBsdfTransparent"); m_=t_.nodes.new("ShaderNodeMixShader"); m_.inputs[0].default_value=.24; t_.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0; t_.nodes["Principled BSDF"].inputs["Roughness"].default_value=1      # fine black mesh: you see through it
t_.links.new(x_.outputs[0],m_.inputs[1]); t_.links.new(t_.nodes["Principled BSDF"].outputs[0],m_.inputs[2]); t_.links.new(m_.outputs[0],t_.nodes["Material Output"].inputs[0])
WIN=[tuple(w) for w in P["windows"] if w[4]>40]
def wall(side):
    s=-1 if side=="curb" else 1; br_=sorted(set(xs+[NF]+[q for w in WIN if w[0]==side for q in w[1:3]]+(P["door"]+P.get("cargo",[]) if side=="curb" else [])))
    for a,b_ in zip(br_,br_[1:]):
        if a>=NF: continue
        mid=(a+b_)/2; q=[(a,48+s*half(a)),(b_,48+s*half(b_)),(b_,48+s*inner(b_)),(a,48+s*inner(a))]
        if side=="curb" and P["door"][0]<mid<P["door"][1]:
            prism("Door sill",q,-4,.05,"alu"); continue
        if side=="curb" and BIKES and P["cargo"][0]<mid<P["cargo"][1]: prism("Cargo sill",q,-4,.4,"alu"); continue
        win=next((w for w in WIN if w[0]==side and w[1]<mid<w[2] and (FULL or w[3]<wz(mid)-1)),None)      # each window at its real height
        if win:
            prism("Wall",q,-14,win[3],"skin_"); g_=[(a,48+s*(half(a)-.8)),(b_,48+s*(half(b_)-.8)),(b_,48+s*(half(b_)-1.5)),(a,48+s*(half(a)-1.5))]; z1_=win[4]; prism("Glass",g_,win[3],(lambda x:min(z1_,wz(x)-.5)),"glass"); (FULL or z1_<wz(mid)-1) and prism("Wall over window",q,z1_,wz,"skin_")
        else:
            prism("Wall",q,-14,lambda x:wz(x)-.3,"skin_"); prism("Wall cut",q,lambda x:wz(x)-.3,wz,"cap")
wall("curb"); wall("road")
slide=P.get("slide")
if slide:
    for y0,y1 in ((48-half(0),slide["y"][0]),(slide["y"][1],48+half(0))): box("Rear post",0,WT,y0,y1,-14,HC,"skin_"); box("Rear cut",0,WT,y0,y1,HC,HT,"cap")
    box("Rear wall low",0,WT,slide["y"][0],slide["y"][1],-14,12.4,"skin_")
else:
    r_=P["rear_window"]; h_=HC(0) if callable(HC) else HC; g1=min(r_[3],h_); [box("Rear wall",0,WT,*q,"skin_") for q in ((48-half(0),r_[0],-14,h_),(r_[1],48+half(0),-14,h_),(r_[0],r_[1],-14,r_[2]),(r_[0],r_[1],r_[3],h_)) if q[3]-q[2]>.1]
    box("Rear glass",.8,1.3,r_[0],r_[1],r_[2],g1,"glass"); box("Rear cut",0,WT,48-half(0),48+half(0),HC,HT,"cap")
nx=[NF]+[x for x in xs if x>NF]     # nose: the real sloped roof skin over the front storage
if PID in "RT":      # nose cut open to show the gear: propane and AC, each in its own sealed bay
    NC=22; prism("Nose floor",[(x,48-half(x)+.05) for x in nx]+[(x,48+half(x)-.05) for x in nx[::-1]],-14,.2,"counter")
    for s in (-1,1):
        for a,b_ in zip(nx,nx[1:]):
            e=[(a,48+s*half(a)),(b_,48+s*half(b_)),(b_,48+s*inner(b_)),(a,48+s*inner(a))]; prism("Nose wall",e,-3,NC-.3,"skin_"); prism("Nose cut",e,NC-.3,NC,"cap")
    e=(L-WT,L,48-inner(L),48+inner(L)); box("Nose front",*e,-3,NC-.3,"skin_"); box("Nose front cut",*e,NC-.3,NC,"cap")
    if not BIKES:
        for x_ in (L-14,L-10): box("Folded chair",x_,x_+2.6,13,33,.2,20,"grey",.6)
        box("Toy bin",L-13.5,L-4,37,57,.2,13,"ply2",1); box("Bin lid",L-14,L-3.6,36.6,57.4,13,14.2,"plate",.5)
        for r_ in (5.6,4.4,3.2): bpy.ops.mesh.primitive_torus_add(location=((L-8.4)*IN,67*IN,(2+(5.6-r_))*IN),major_radius=r_*IN,minor_radius=.6*IN); bpy.context.object.data.materials.append(M["blank"])
    # front cover cut open: propane on the door side, AC on the road side
    kc=88/96; cv=[(L+1,10.5),(L+22,13.5),(L+27,32),(L+27,64),(L+22,82.5),(L+1,85.5)]; CZ=6
    ou=[(x,48+(y-48)*kc) for x,y in cv]; iu=[(L+1+(x-L-1)*.955,48+(y-48)*kc*.965) for x,y in cv]
    prism("Cover floor",ou,-10,-8.5,"counter")
    for a in range(5): e=[ou[a],ou[a+1],iu[a+1],iu[a]]; prism("Cover wall",e,-8.5,CZ-.3,"skin_"); prism("Cover cut",e,CZ-.3,CZ,"cap")
    box("Gas wall",L+1,L+25.5,43.2,44.2,-8.5,CZ-.3,"alu"); box("Gas wall cut",L+1,L+25.5,43.2,44.2,CZ-.3,CZ,"cap")
    for y in (23.6,36.4): cyl("Propane tank",L+10,y,-8,5,6.1,"porc",56); ell("Tank dome",(L+10,y,5),(6.1,6.1,3),"porc"); cyl("Tank collar",L+10,y,6.5,10.5,3.6,"alu"); cyl("Tank valve",L+10,y,6,11.5,1.3,"dark")
    box("AC outside unit",L+4,L+16,46,76.1,-8,13.9,"porc",.8); cyl("AC fan ring",L+10,55.5,13.9,14.2,4.6,"dark")
    for i in range(9): box("AC grille",L+4.6+i*1.3,L+5.1+i*1.3,62,74.5,13.9,14.3,"dark")
else: prism("Nose",[(x,48-half(x)+.05) for x in nx]+[(x,48+half(x)-.05) for x in nx[::-1]],-14,lambda x:min(top(x)+2.6,62),"skin_",.6)
PID in "RT" or box("Nose bulkhead",NF-1,NF,48-inner(NF),48+inner(NF),0,60,"ply2")
hx=L+P["tongue"]
for s in (-1,1): prism("Tongue",[(L-10,48+s*30),(L-10,48+s*26),(hx-6,48+s*1),(hx-6,48+s*4)],-12,-7,"alu",.3)
box("Coupler",hx-9,hx+3,45,51,-13,-6,"dark",1); cyl("Tongue jack",hx-14,48,-14,8,1.4,"dark")
kW=max(h for _,h in o)/48; PID in "RT" or prism("Front cover",[(x,48+(y-48)*kW) for x,y in [(L+1,10.5),(L+22,13.5),(L+27,32),(L+27,64),(L+22,82.5),(L+1,85.5)]],-10,lambda x:19-(x-L)*.12,"skin_",2.5,seg=4)
for i in range(0 if PID in "RT" else 7): box("AC vent slot",L+13+i*1.8,L+13.9+i*1.8,54,76-i*1.2,14,18.2,"dark")
d0,d1=P["door"]; DF=P.get("door_hinge")=="front"; dh=d1 if DF else d0; box("Entry door",*((d1-1.2,d1+.5) if DF else (d0-.5,d0+1.2)),48-half(dh)-26,48-half(dh),2,P["door_z"][1] if FULL else 60,"skin_",.3); FULL and prism("Wall over door",[(d0,48-half(d0)),(d1,48-half(d1)),(d1,48-inner(d1)),(d0,48-inner(d0))],P["door_z"][1],wz,"skin_")
if PID=="R": box("Seat box end",88.6,90.6,5.5,39.5,0,14,"ply2",.2)      # flat seat box right after the door; the tire cover is behind it, nothing sits in the doorway
# mud and snowmelt tray inside the door (the designer, 2026-12-29): thin aluminum pan set 3/8 in down into the floor, rim level with the floor, nothing to trip on
ty0,ty1=48-inner(d0)+.3,30
c_=box("Tray pocket",d0+.2,d1-.2,ty0,ty1,-.42,1,"dark"); c_.hide_render=True; c_.hide_viewport=True
for o in [o for o in bpy.data.objects if o.name=="Floor" or o.name.startswith("Floor.")]: q=o.modifiers.new("tray","BOOLEAN"); q.operation="DIFFERENCE"; q.object=c_; q.solver="EXACT"
box("Mud tray",d0+.2,d1-.2,ty0,ty1,-.42,-.36,"steel")
for a_ in ((d0+.2,d0+.7,ty0,ty1),(d1-.7,d1-.2,ty0,ty1),(d0+.7,d1-.7,ty0,ty0+.5),(d0+.7,d1-.7,ty1-.5,ty1)): box("Mud tray rim",*a_,-.38,.02,"alu")
for i_ in range(int((d1-d0-2.4)//1.5)):
    for j_ in range(int((ty1-ty0-2)//1.5)): ell("Plate bump",(d0+1.9+i_*1.5,ty0+1.6+j_*1.5,-.36),(.55,.13,.05),"steel",Matrix.Rotation(math.radians(45 if (i_+j_)%2 else -45),3,"Z"))
# screen door (the designer, 2026-12-29): thin aluminum frame with fine mesh in the doorway, inside the main door; both swing out
SD=[]; sy_=48-half(d0)+.25; sz_=P["door_z"][1]-.4 if FULL else 60
if FULL:
    for a_ in ((d0+.2,d0+1.7,.3,sz_),(d1-1.7,d1-.2,.3,sz_),(d0+1.7,d1-1.7,sz_-1.5,sz_),(d0+1.7,d1-1.7,.3,2.2),(d0+1.7,d1-1.7,33,34.6)): SD.append(box("Screen door frame",a_[0],a_[1],sy_,sy_+.8,a_[2],a_[3],"alu",.1))
    SD.append(box("Screen door mesh",d0+1.6,d1-1.6,sy_+.35,sy_+.4,2.1,sz_-1.4,"doormesh")); SD.append(box("Screen door latch",*((d0+.5,d0+1.5) if DF else (d1-1.5,d1-.5)),sy_+.8,sy_+1.5,28,32,"dark",.2))
s0_,s1_=(65.8,84.2) if PID=="R" else (149.3,167.7); fy_=48-half(s0_); box("Step",s0_,s1_,fy_-10.2,fy_-1.2,-10.5,-9.5,"alu",.3); box("Step low",s0_,s1_,fy_-19.5,fy_-10.5,-19.75,-18.75,"alu",.3)      # the entry steps, same as steps_geo.py
# ---- furniture
def pulls(x0,x1,y,z,n):
    for i in range(n): c=x0+(x1-x0)*(i+.5)/n; box("Pull",c-3,c+3,y-.5,y+.5,z,z+.7,"dark",.15)
def follow(x0,x1,yf,side,off=0,n=8):   # back edge follows the wall
    s=-1 if side=="curb" else 1; X=[x0+(x1-x0)*i/n for i in range(n+1)]
    return [(x,yf) for x in X]+[(x,48+s*(inner(x)-off)) for x in X[::-1]]
def bedding(x0,x1,y0,y1,z,ends,blanket=True,poly=None):
    soft("Mattress",poly or rect(x0,x1,y0,y1),z,z+8,"linen",1.8,.25)
STORED=[]
for it in P["items"]:
    (x0,x1),(y0,y1)=it["x"],it["y"]; k=it["k"]
    if k=="bed":
        bc=P.get("bed_corner",22); q=[(x0,48-inner(x0)+.4),(bc,y0),(x1,y0),(x1,y1),(bc,y1),(x0,48+inner(x0)-.4)]
        lo=lambda x,d:max(y0,48-inner(x)+.4)+d if PID in "NR" else y0+d       # bedding follows the cut corner
        prism("Bed base",[(2.6,48-inner(3)),(20,48-inner(20)),(x1,48-inner(x1)),(x1,48+inner(x1)),(20,48+inner(20)),(2.6,48+inner(3))],0,16,"ply")
        soft("Mattress",q,16,25,"linen",1.8,.3)
        if MODE=="day": soft("Duvet",[(x0+2,lo(x0+2,1)),(bc,lo(bc,0)),(x1+.8,y0-.6),(x1+.8,y1-24),(x0+2,y1-24)],24.4,26.8,"linen",1.2,1.3); soft("Throw",[(x0+3,lo(x0+3,4)),(bc,lo(bc,3)),(x1+1,y0+3),(x1+1,y0+24),(x0+3,y0+24)],25.6,27.6,"blank",1,1)
        for cx in (19,47): pillow(cx,min(y1,48+inner(cx-9))-11 if PID in "NR" else y1-11,25,15,25.5)
        if MODE=="day": pillow(26,y1-19,15,10,27.5,"rust",.1); pillow(42,y1-19,15,10,27.5,"blank",-.12)
    elif k=="bunks" and BIKES:      # both bunks folded up against the hall side, bikes in their place
        box("Bunk up",x0,x0+1.4,y0,y1,3,HC,"ply2"); box("Bunk up cut",x0,x0+1.4,y0,y1,HC,HT,"cap"); soft("Mattress up",rect(x0+1.5,x0+6.5,y0+.5,y1-.5),38,59,"linen",1.2,.2)
        def tube(pts,r,m): me=limb([(p_,r) for p_ in pts],m,"Bike"); me.transform(Matrix.Scale(IN,4)); add("Bike",me,m,0,True)
        def bike(x,y,k_,m,f=1):      # k_ = size against an adult bike with 27.5 in wheels, bars turned in line
            Y=lambda a:y+f*a*k_
            for a in (-21,21):
                bpy.ops.mesh.primitive_torus_add(location=(x*IN,Y(a)*IN,13.7*k_*IN),rotation=(0,math.pi/2,0),major_radius=12.7*k_*IN,minor_radius=1.05*IN,major_segments=64); bpy.context.object.data.materials.append(M["dark"]); cyl("Hub",x,Y(a),13*k_,14.4*k_,1.2,"alu")
            Z=lambda b:b*k_; bb=(x,Y(-3.5),Z(11.5)); st=(x,Y(-9),Z(29)); hd=(x,Y(13),Z(31)); 
            for p_ in ([bb,st],[st,hd],[bb,hd],[bb,(x,Y(-21),Z(13.7))],[st,(x,Y(-21),Z(13.7))]): tube(p_,.8,m)
            tube([hd,(x,Y(21),Z(13.7))],.8,"dark"); tube([hd,(x,Y(12),Z(39))],.6,"dark"); tube([(x,Y(2),Z(39.5)),(x,Y(22),Z(39.5))],.65,"dark"); tube([st,(x,Y(-10.5),Z(36))],.5,"alu"); ell("Seat",(x,Y(-10.5),Z(37)),(2.6,5,1.1),"grey"); tube([(x-6,Y(-3.5),Z(8)),(x+6,Y(-3.5),Z(15))],.45,"alu")
        bike(L-39.5,47,1,"navy"); bike(L-28,51,1,"teal",-1); bike(L-17.5,46,.84,"mustard"); bike(L-9,51,.74,"red",-1)
        c0,c1=P["cargo"]; box("Bike door (open)",c1,c1+1.2,48-half(c1)-32,48-half(c1),2,48,"skin_",.3); box("Bike door window",c1-.3,c1+1.5,48-half(c1)-26,48-half(c1)-8,48,48.5,"glass")
    elif k=="bunks":
        box("Bunk board",x0,x1,48-inner(x1)+.2,48+inner(x1)-.2,35,37,"ply2",.2); soft("Upper mattress",rect(x0+1,x1-.5,y0,y1),37,44,"linen",1.4,.2)
        ly=P.get("ladder_y",y0+1.5); [box("Bunk rail",x0-.2,x0+.9,a,b,37,48,"ply2",.3) for a,b in (((y0+16,y1),) if "ladder_y" not in P else ((y0,ly-1),(ly+15,y1)))]
        pillow((x0+x1)/2+.5,y1-9,24,14,44.3)
        if MODE!="night": soft("Bunk blanket",rect(x0+1.2,x1-.8,y0+2,y1-24),43.6,45.6,"blank",1,1)
        for q in (ly,ly+12.5): box("Ladder",x0-1.6,x0-.4,q,q+1.2,0,50,"ply2",.2)
        for z in (9,18,27,36): box("Rung",x0-1.8,x0-.3,ly,ly+13.5,z,z+1.2,"ply2",.2)
        box("Lower bunk",x0,x1,48-inner(x1),48+inner(x1),0,8,"ply2")
    elif k=="galley":
        box("Kitchen base",x0,x1,y0+1,y1,3,34.5,"ply",.2); box("Toe kick",x0,x1,y0+3,y1,0,3,"grey")
        box("Counter",x0-.2,x1+.2,y0,y1,34.5,36,"counter",.25); pulls(x0,x1,y0+.4,30,3)
        thin=y1-y0<20; sx=x0+3.5; sy0=y0+(1.8 if thin else 5)      # sink with glass lid 16.7 x 14.7, lid standing open at the back
        sd=7      # a real bowl, 7 in deep, cut into the counter (the designer: it looked shallow)
        b0,b1,c0,c1=sx+1.5,sx+15.2,sy0+1.5,sy0+11; rim=box("Sink rim",sx,sx+16.7,sy0,sy0+14.7,36,36.2,"steel",1.6); cut_=box("Sink hole",b0,b1,c0,c1,36-sd-.1,40,"steel",1.6); cut_.hide_render=True; cut_.hide_viewport=False
        bpy.context.view_layer.update()
        for o in [o for o in bpy.data.objects if o.name.startswith(("Counter","Kitchen base","Sink rim"))]:
            q_=o.modifiers.new("sink","BOOLEAN"); q_.operation="DIFFERENCE"; q_.object=cut_; q_.solver="EXACT"
        dg_=None; bpy.context.view_layer.update(); dg_=bpy.context.evaluated_depsgraph_get()
        for o in [o for o in bpy.data.objects if o.name.startswith(("Counter","Kitchen base","Sink rim"))]: me_=bpy.data.meshes.new_from_object(o.evaluated_get(dg_)); o.modifiers.clear(); o.data=me_
        bpy.data.objects.remove(cut_)
        bowl=box("Sink bowl",b0+.02,b1-.02,c0+.02,c1-.02,36-sd,36.18,"steel",1.6); bm=bmesh.new(); bm.from_mesh(bpy.data.meshes.new_from_object(bowl.evaluated_get(bpy.context.evaluated_depsgraph_get())))
        zt_=max(v.co.z for v in bm.verts); bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(v.co.z for v in f.verts)>zt_-.004],context="FACES"); bowl.modifiers.clear(); bm.to_mesh(bowl.data); bm.free()
        cyl("Drain",(b0+b1)/2,(c0+c1)/2,36-sd+.02,36-sd+.14,1.6,"ring"); cyl("Drain hole",(b0+b1)/2,(c0+c1)/2,36-sd+.14,36-sd+.2,1.0,"dark")
        cyl("Faucet",sx+8.35,sy0+12.6,36,38.6,.7,"steel"); box("Spout",sx+7.95,sx+8.75,sy0+7,sy0+12.6,38.2,38.9,"steel",.25); box("Sink lid",sx+.4,sx+16.3,sy0+14.6,sy0+15.1,36.5,49,"black",.2)
        if thin:       # Suburban SDN2: 18.25 x 13.5 in top, burners side by side, hole 4 in from the back wall
            cx=x0+27.5; cy=y1-3.1-13.5; box("Cooktop",cx,cx+18.25,cy,cy+13.5,35,36.9,"black",.4)
            for bx in (4.9,13.3):
                X_,Y_=cx+bx,y1-8.2; cyl("Burner",X_,Y_,36.9,37.4,1.8,"ring"); cyl("Burner cap",X_,Y_,37.4,37.7,1.1,"black")
                for q in (-3.4,0,3.4): box("Grate",X_+q-.2,X_+q+.2,Y_-3.8,Y_+3.8,37.9,38.3,"ring",.1); box("Grate",X_-3.8,X_+3.8,Y_+q-.2,Y_+q+.2,37.9,38.3,"ring",.1)
                cyl("Knob",X_,cy+1.5,36.9,38,.8,"ring")
            X_,Y_=cx+13.3,y1-8.2; cyl("Pan",X_,Y_,38.3,40.1,4.4,"dark"); box("Pan handle",X_-.5,X_+.5,Y_-10.5,Y_-4,39.4,40.2,"dark",.3); ell("Eggs",(X_-.4,Y_+.3,40.1),(2.1,1.8,.3),"plate"); ell("Yolk",(X_-.4,Y_+.3,40.4),(.8,.8,.35),"mustard"); continue
        cx=x0+32.5; box("Cooktop",cx,cx+11.75,y0+.2,y0+22.7,32,36.5,"black",.3); box("Cooktop lid",cx+.6,cx+11.15,y0+20.6,y0+21.6,36.5,46,"black",.2)
        for by in (6.6,15.4):
            cyl("Burner",cx+5.9,y0+by,36.5,37,1.9,"ring"); cyl("Burner cap",cx+5.9,y0+by,37,37.3,1.2,"black")
            for q in (-4.4,0,4.4): box("Grate",cx+5.9+q-.2,cx+5.9+q+.2,y0+by-4,y0+by+4,37.5,37.9,"ring",.1); box("Grate",cx+1.2,cx+10.6,y0+by+q*.9-.2,y0+by+q*.9+.2,37.5,37.9,"ring",.1)
        for q in (3.4,8.3): box("Knob",cx+q-.8,cx+q+.8,y0-1,y0+.2,33.2,34.8,"dark",.4)
        py=y0+6.6; cyl("Pan",cx+5.9,py,37.9,39.7,4.4,"dark"); box("Pan handle",cx-3.6,cx+1.8,py-.5,py+.5,39,39.8,"dark",.3); ell("Eggs",(cx+5.4,py+.3,39.7),(2.1,1.8,.3),"plate"); ell("Yolk",(cx+5.4,py+.3,40),(.8,.8,.35),"mustard")
    elif k=="fridge":
        if y0<48:         # on the curb side, doors toward the aisle, on a base over the tire
            b=it.get("raise_",0); box("Fridge base",x0,x1,y0,y1-1,0,b,"ply",.2); box("Fridge",x0+.2,x1-.2,y0,y1-2,b+.3,min(CUT,b+60.4),"steel",.5); box("Fridge door",x0+.2,x1-.2,y1-1.9,y1,b+.3,min(CUT,b+60.4),"steel",.5); box("Fridge handle",x0+2,x0+3,y1,y1+1.6,34,52,"dark",.3); continue
        b=it.get("raise_",0); (box("Fridge base",x0,x1,y0+1,y1,0,b,"ply",.2) if b else None); box("Fridge",x0+.2,x1-.2,y0+2,y1,b+.6,min(CUT,b+60.4),"steel",.5); box("Fridge door",x0+.2,x1-.2,y0,y0+1.9,b+.6,min(CUT,b+60.4),"steel",.5); box("Fridge handle",x0+2,x0+3,y0-1.6,y0,30,48,"dark",.3)
    elif k=="tall":
        box(it["label"],x0,x1,y0+1,y1,0,UPZ-.4,"ply",.2); box("Door front",x0+.2,x1-.2,y0,y0+.9,3,UPZ-.4,"ply",.15); pulls(x0+1,x1-1,y0-.4,40,1)
    elif k=="low":
        if PID=="N":
            if y0>48: box("Drawers",x0,x1,y0+.7,y1,0,33,"ply",.2); box("Drawer top",x0,x1,y0,y1,33,34,"counter",.2); pulls(x0,x1,y0,28,2); box("Tray",x0+3,x0+14,y0+4,y0+13,34,34.6,"dark",.4); cx,cy=x0+19,y1-6
            else: prism("Shoe shelf",follow(x0,x1,y1,"curb"),0,18,"ply",.2); [box("Shoe",x0+c,x0+c+3.4,y1-12,y1-2,18,20.5,"rust",1.2) for c in (1.2,5.2)]; continue
            cyl("Pot",cx,cy,34,39,2.6,"plate")
            for i in range(16): a=i*2.4; rr=1.4+i*.17; ell("Leaf",(cx+rr*math.cos(a),cy+rr*math.sin(a),41+random.random()*2),(1.9,.7,.3),"leaf",Matrix.Rotation(a,3,"Z"))
            continue
        prism("Drawers",follow(x0,x1,y1,"curb"),0,33,"ply",.2); prism("Drawer top",follow(x0,x1,y1+.6,"curb"),33,34,"counter",.2); pulls(x0,x1,y1+.7,28,2)
        cx=(x0+x1)/2; cyl("Pot",cx-8,10,34,39,2.6,"plate")
        for i in range(16): a=i*2.4; rr=1.4+i*.17; ell("Leaf",(cx-8+rr*math.cos(a),10+rr*math.sin(a),41+random.random()*2),(1.9,.7,.3),"leaf",Matrix.Rotation(a,3,"Z"))
        box("Tray",cx,cx+11,6,15,34,34.6,"dark",.4)
    elif k=="bench":
        r=it["back"]=="rear"; box("Bench base",x0,x1,y0,y1,0,14,"ply2",.2)
        if r:      # back board (the designer, 2026-12-29): holds the back cushions up on Velcro strips. The front seat's cushions stick to the bathroom wall
            box("Seat back board",x0+.1,x0+.7,y0+.1,y1,14,35,"ply",.25); box("Seat back foot",x0+.7,x0+1.5,y0+.4,y1-.3,14,15.4,"ply2",.1)
            for z_ in (20,30): box("Velcro strip",x0+.7,x0+.76,y0+1,y1-1,z_,z_+1,"dark")
        for i in range(2):
            a=y0+(y1-y0)*i/2; soft("Seat cushion",rect(x0+(4 if r else .2),x1-(.2 if r else 4),a+.3,a+(y1-y0)/2-.3),14,18.5,"cush",1.3,.25)
            soft("Back cushion",rect(x0+.75 if r else x1-3.8,x0+5 if r else x1+.6,a+.3,a+(y1-y0)/2-.3),17,34,"cush",1.3,.2)
    elif k=="pass":      # storage across the camper under the inner end of the bed; MODE under = bed lifted away to show it
        box("Storage panel",x1-.8,x1,48-inner(x1)+.2,48+inner(x1)-.2,0,12.3,"ply2",.1)
        if MODE!="road": [box("Bed side panel",x1-.8,x1,a,b_,12.3,HC,"ply2") for a,b_ in ((48-inner(x1)+.2,14.8),(81.2,48+inner(x1)-.2))]
        if MODE=="under":
            box("Tote",5,28,16,31,.2,9.5,"blank",1); box("Tote lid",4.6,28.4,15.6,31.4,9.5,10.3,"grey",.5); box("Tote",6,27,64,80,.2,9.5,"rust",1); box("Tote lid",5.6,27.4,63.6,80.4,9.5,10.3,"grey",.5)
            for x_ in (6,9.4,12.8): box("Folded chair",x_,x_+2.7,33.5,62,.2,9.5,"navy" if x_!=9.4 else "teal",.7)
            for r_ in (5.6,4.4,3.2): bpy.ops.mesh.primitive_torus_add(location=(22.2*IN,41*IN,(2+(5.6-r_))*IN),major_radius=r_*IN,minor_radius=.6*IN); bpy.context.object.data.materials.append(M["alu"])
            box("Folded table",17,29,48.5,62,.2,3,"plate",.4)
            a_,b2=P["pass"]
            for s in (-1,1): prism("Storage door (open)",[(a_,48+s*half(a_)),(b2,48+s*half(b2)),(b2,48+s*(half(b2)+10)),(a_,48+s*(half(a_)+10))],10.2,11,"skin_",.2)
    elif k=="table" and MODE=="road" and not it.get("wall"): pass   # table is stowed: the slide passes 19 in above the floor
    elif k=="ubench":
        if it.get("stool"):
            if MODE=="day": [cyl("Stool leg",a,c,0,15,.6,"alu") for a in (x0+1.5,x1-1.5) for c in (y0+1.5,y1-1.5)]; box("Stool seat",x0,x1,y0,y1,15,17.5,"cush",1.2)
            if MODE=="night": soft("Sofa bed",rect(33.6,107.6,9.3,49),12.5,17.5,"linen",1.4,.3); pillow(98,29,15,26,17.6); soft("Sofa bed blanket",rect(34,84,9.8,48.6),17,19.2,"blank",1.1,1.2)
            continue
        box("Bench base",x0,x1,y0,y1,0,12,"ply",.2)
        if MODE!="road" and not DN and not (ELL2 and MODE=="night"):
            for i in range(2):
                a=y0+(y1-y0)*i/2; soft("Bench seat",rect(x0+(3.6 if ELL2 else 4.6),x1,a+.3,a+(y1-y0)/2-.3),12,17,"cush",1.4,.3); soft("Bench back",rect(x0+.2,x0+(3.7 if ELL2 else 5),a+.3,a+(y1-y0)/2-.3),16,30,"cush",1.3 if ELL2 else 1.6,.25)
        if ELL2 and MODE=="night": soft("Sofa bed",rect(33.6,107.6,9.3,49),12.5,17.5,"linen",1.4,.3); box("Bench seat",33.4,52,49.4,55.8,12,17,"cush",1); pillow(98,29,15,26,17.6); soft("Sofa bed blanket",rect(34,84,9.8,48.6),17,19.2,"blank",1.1,1.2)
        if DN: soft("Sofa bed",rect(x0+.5,82.6,9.3,86.7),12.5,17.5,"linen",1.4,.3); pillow(47,76.5,24,14,17.6); pillow(70,76.5,24,14,17.6); soft("Sofa bed blanket",rect(x0+1,82.2,9.8,60),17,19.2,"blank",1.1,1.2)
    elif k=="table" and it.get("wall"):      # hung on the bathroom wall: folds in half, then up flat against it
        if MODE in ("night","road"): box("Table folded up",105.7,108.7,y0,y1,29,51,"ply2",.6); continue
        rc=5; prism("Table top",[(x0+rc+rc*math.cos(math.radians(a0+k_*10)),cy_+rc*math.sin(math.radians(a0+k_*10))) for cy_,a0 in ((y1-rc,90),(y0+rc,180)) for k_ in range(10)]+[(x1-rc+rc*math.cos(math.radians(a0+k_*10)),cy_+rc*math.sin(math.radians(a0+k_*10))) for cy_,a0 in ((y0+rc,270),(y1-rc,0)) for k_ in range(10)],28,29.2,"ply2",.4)
        box("Table hinge",(x0+x1)/2-.12,(x0+x1)/2+.12,y0+.5,y1-.5,29.15,29.25,"dark"); [cyl("Folding leg",px,py,0,28,.6,"alu") for px in (x0+6,x1-6) for py in (y0+3,y1-3)]      # two leg frames that fold flat under the top
        for a,c in ((x0+6,y1-5),(x0+8,y0+5),(71,y0+5),(86.5,y0+5)): cyl("Plate",a,c,29.2,29.6,4.2,"plate"); cyl("Plate in",a,c,29.6,29.7,3,"counter")
        cyl("Cup",83,y1-5,29.2,33,1.4,"rust"); cyl("Cup",70,y1-5,29.2,33,1.4,"rust")
    elif k=="table" and (DN or (ELL2 and MODE=="night")): pass
    elif k=="table":
        rc=4 if PID in "RT" else .5; prism("Table top",[(cx_+rc*math.cos(math.radians(a0+k*10)),cy_+rc*math.sin(math.radians(a0+k*10))) for cx_,cy_,a0 in ((x1-rc,y1-rc,0),(x0+rc,y1-rc,90),(x0+rc,y0+rc,180),(x1-rc,y0+rc,270)) for k in range(10)],28,29.2,"ply2",.4); [cyl("Table leg",px,py,0,28,.7,"alu") for px in (x0+5,x1-5) for py in ((y0+y1)/2-4,(y0+y1)/2+4)]
        if MODE=="day":
            cxs=[(x0+6,y0+9),(x1-6,y0+9),(x0+6,y1-9),(x1-6,y1-9)] if PID in "FNR" else [(x0+7,y0+5),(x1-7,y0+5)]
            for a,c in cxs: cyl("Plate",a,c,29.2,29.6,4.4,"plate"); cyl("Plate in",a,c,29.6,29.7,3.1,"counter")
            cyl("Cup",(x0+x1)/2,y0+6,29.2,33,1.4,"rust")
            if PID in "ST": box("Laptop",x0+11,x0+23,y1-9,y1-1,29.2,29.8,"screen",.3)
    elif k=="sofa":
        side=it["back"]; s=-1 if side=="curb" else 1; yf=y1 if s<0 else y0; road=MODE=="road"; n=3 if ELL2 else 2 if "pass" in P else 3
        prism("Sofa base",follow(x0,x1,yf,side),0,12,"ply",.2)
        for i in range(n):
            a=x0+(x1-x0)*i/n+.3; b_=x0+(x1-x0)*(i+1)/n-.3
            c=lambda x,o_: 48+s*(inner(x)-o_); bk=0 if road else 3.5 if ELL2 else 5.5
            if road:        # seat and back stand against the wall, one above the other, so the bed box can sit lower
                a2=max(a,10); soft('Cushions on the wall',[(a2,c(a2,.2)),(b_,c(b_,.2)),(b_,c(b_,5.2)),(a2,c(a2,5.2))],12,48,'cush',1.3,.2); continue
            if DN or (ELL2 and MODE=="night"): continue
            soft("Sofa seat",[(a,yf),(b_,yf),(b_,c(b_,bk+.3)),(a,c(a,bk+.3))],12,17,"cush",1.4,.3)
            if not road: soft("Sofa back",[(a,c(a,.3)),(b_,c(b_,.3)),(b_,c(b_,bk)),(a,c(a,bk))],16,33,"cush",1.3 if ELL2 else 1.6,.25)
        if not road and UB: DN or (ELL2 and MODE=="night") or pillow(x0+9,48+s*30,13,11,19,"rust" if s>0 else "blank",-.5*s)
        elif not road: pillow(x1-10,48+s*(31 if PID=="S" else 29),14,12,19,"rust",.5); pillow(x0+12,48+s*(28 if PID=="S" else 27),13,11,19,"blank",-.4)
    elif k in ("wc","shower"):
        def W(a,b_,c,d_): box("Bath wall",a,b_,c,d_,0,HC,"ply"); box("Bath cut",a,b_,c,d_,HC,HT,"cap")
        W(x0,x0+1,y0,y1); W(x1-1,x1,y0,y1)
        if k=="wc":        # toilet and sink, curb side, pocket door to the hall
            W(x0+1,x0+14,y1-1,y1); W(x1-2,x1-1,y1-1,y1); box("Pocket door (open)",x0+2,x0+16,y1-.8,y1-.2,1,UPZ-2,"grey",.1); box("Bath floor",x0+1,x1-1,y0,y1-1,0,.4,"wetfl")
            tx=x1-12; box("Toilet tank",tx-7.5,tx+7.5,y0+.4,y0+5.2,14,19.5,"porc",1.2); ell("Toilet bowl",(tx,y0+11.6,12),(6.4,7.5,6),"porc"); ell("Toilet seat",(tx,y0+11.6,17.6),(6.7,7.6,1),"porc"); ell("Toilet hole",(tx,y0+12.1,18.5),(4,5,.25),"counter")
            box("Vanity",x0+1.1,x0+16.5,y0+.1,y0+19,0,32,"ply",.2); box("Vanity top",x0+1.1,x0+16.8,y0+.1,y0+19.4,32,33.2,"counter",.3); ell("Basin rim",(x0+9,y0+11,33.2),(6,6,.5),"porc"); ell("Basin",(x0+9,y0+11,33.5),(4.9,4.9,.4),"counter"); cyl("Bath faucet",x0+9,y0+3,33.2,37,.6,"steel"); box("Bath spout",x0+8.6,x0+9.4,y0+3,y0+8,36.6,37.3,"steel",.2)
        else:              # shower stall across the hall
            box("Shower pan",x0+1.1,x1-1.1,y0+.2,y1-.1,0,3.6,"porc",.6); box("Shower inside",x0+3,x1-3,y0+2.2,y1-1.8,3.6,3.75,"counter",.4); cyl("Shower drain",x0+8,(y0+y1)/2,3.7,4,1.8,"steel")
            cyl("Rain head",x1-11,(y0+y1)/2,56,56.8,4,"steel"); box("Shower arm",x1-11,x1-1,(y0+y1)/2-.4,(y0+y1)/2+.4,56.8,57.5,"steel"); box("Shower glass",x0+1,x0+19,y0,y0+.4,3.6,57,"glass"); box("Shower glass 2",x0+17,x1-1,y0+.7,y0+1.1,3.6,57,"glass")
        if it.get("wet"): cyl("Rain head",x0+22,y0+26,56,56.8,4,"steel"); box("Shower arm",x0+21.6,x0+22.4,y0+26,y1-1,56.8,57.5,"steel"); cyl("Shower drain",x0+22,y0+28,.4,.7,1.8,"steel")
    elif k=="lbunks":     # two bunks end to end with the wall, open at the side by the ladder
        box("Bunk end wall",x0-1,x0,5.6,y1,0,HC,"ply2"); box("Bunk end cut",x0-1,x0,5.6,y1,HC,HT,"cap")
        prism("Bunk board",follow(x0,x1,y1,"curb",.2),35,37,"ply2",.2); prism("Lower bunk",follow(x0,x1,y1,"curb",.2),0,8,"ply2",.2)
        soft("Upper mattress",rect(x0+.4,x1-.6,y0,y1-1),37,44,"linen",1.4,.2); pillow(x1-9.5,(y0+y1)/2-.4,15,23,44.3)
        box("Bunk rail",x0+16,x1,y1-1,y1+.1,37,48,"ply2",.3)
        if MODE!="night": soft("Bunk blanket",rect(x0+2,x1-24,y0+.3,y1-1.4),43.6,45.6,"blank",1,1)
        for q_ in (x0+1.5,x0+14): box("Ladder",q_,q_+1.2,y1+.3,y1+1.5,0,50,"ply2",.2)
        for z in (9,18,27,36): box("Rung",x0+1.5,x0+15,y1+.2,y1+1.7,z,z+1.2,"ply2",.2)
    elif k=="drybath":    # a real shower beside a dry toilet and sink
        sx1=x0+27; sy=57.5
        def W(a,b_,c,d_): box("Bath wall",a,b_,c,d_,0,HC,"ply"); box("Bath cut",a,b_,c,d_,HC,HT,"cap")
        W(x0,x1-1,y0,y0+1); W(x0,x0+1.2,sy-.6,y1+1.7); W(x0,x0+1.2,y0+1,y0+2); W(sx1,sx1+1,sy,48+inner(sx1)-.1)
        box("Pocket door (open)",x0+.3,x0+.9,sy-3,sy+14,1,UPZ-2,"grey",.1)
        prism("Bath floor",[(x0+1.2,y0+1),(x1-1,y0+1)]+[(x,48+inner(x)) for x in (x1-1,222,x0+1.2)],0,.4,"wetfl")
        prism("Shower pan",[(x0+1.4,sy),(sx1-.1,sy),(sx1-.1,48+inner(sx1)-.2),(x0+1.4,48+inner(x0)-.2)],.4,3.6,"porc",.6); box("Shower inside",x0+3.2,sx1-1.9,sy+1.8,88.4,3.6,3.75,"counter",.4)
        cyl("Shower drain",(x0+sx1)/2+.6,84,3.7,4,1.8,"steel"); cyl("Rain head",(x0+sx1)/2+.6,79,56,56.8,3.8,"steel"); box("Shower arm",(x0+sx1)/2+.2,(x0+sx1)/2+1,79,90.3,56.8,57.5,"steel")
        box("Shower glass",x0+1.4,x0+14,sy,sy+.4,3.6,57,"glass")
        ty=52.3; box("Toilet tank",x1-6,x1-1.2,ty-7.5,ty+7.5,14,19.5,"porc",1.2); ell("Toilet bowl",(x1-12.4,ty,12),(7.5,6.4,6),"porc"); ell("Toilet seat",(x1-12.4,ty,17.6),(7.6,6.7,1),"porc"); ell("Toilet hole",(x1-12.9,ty,18.5),(5,4,.25),"counter")
        prism("Vanity",[(sx1+1.2,69),(x1-1.2,69),(x1-1.2,48+inner(x1-1.2)-.2),(222,48+inner(222)-.2),(sx1+1.2,48+inner(sx1)-.2)],0,32,"ply",.2); prism("Vanity top",[(sx1+1.1,68.5),(x1-1.1,68.5),(x1-1.1,48+inner(x1-1.1)-.1),(222,48+inner(222)-.1),(sx1+1.1,48+inner(sx1)-.1)],32,33.2,"counter",.3)
        c_=(sx1+x1)/2; ell("Basin rim",(c_,77,33.2),(7,5,.5),"porc"); ell("Basin",(c_,77,33.5),(5.8,3.9,.4),"counter"); cyl("Bath faucet",c_,83.5,33.2,37,.6,"steel"); box("Bath spout",c_-.4,c_+.4,79,83.5,36.6,37.3,"steel",.2)
    elif k=="bath":
        curb=y0<48; ya=y1 if curb else y0; h=CUT
        def W(a,b_,c,d): box("Bath wall",a,b_,c,d,0,HC,"ply",0); box("Bath cut",a,b_,c,d,HC,HT,"cap")
        W(x0,x0+1.2,y0,y1); W(x1-1.2,x1,y0,y1); y_i=ya-1.2 if curb else ya; dx0,dx1=(x0+19,x0+40)
        W(x0+1.2,dx0,y_i,y_i+1.2); W(dx1,x1-1.2,y_i,y_i+1.2)
        box("Bath floor",x0+1.2,x1-1.2,y0+(0 if curb else 1.2),y1-(1.2 if curb else 0),0,.8,"wetfl")
        box("Pocket door (open)",dx0-16,dx0+2,y_i+.3,y_i+.9,1,h-2,"grey",.1)
        out_=y0 if curb else y1; i_=1 if curb else -1        # i_: from the outside wall toward the aisle
        sh1=x1-1.2; sy=lambda a:out_+i_*a
        def B(n,a,b_,c,d,z0,z1,m,bev=0): box(n,a,b_,*sorted((sy(c),sy(d))),z0,z1,m,bev)
        B("Wet bath pan",x0+1.2,sh1,.1,(y1-y0)-1.3,.8,1.4,"porc",.4); B("Wet bath floor",x0+2.6,sh1-1.4,1.4,(y1-y0)-2.7,1.4,1.5,"wetfl",.4); cyl("Shower drain",x1-6,sy(25.5),1.7,1.9,1.9,"steel")
        cyl("Rain head",x1-9,sy(14.5),57,57.8,3.6,"steel"); B("Shower arm",x1-9,x1-1.2,14.1,14.9,57.8,58.5,"steel")
        for wx in [(max(x0+1.3,min(P['axles'])-17),min(sh1,max(P['axles'])+17))]: B('Ledge over the tire',wx[0],wx[1],.1,11,1.2,6.4,'porc',.8)
        tx=x0+22 if False else x1-15                      # toilet sits on the wall opposite the shower
        T0=x0+1.2; B("Toilet tank",T0+.3,T0+5,17.5,32.5,14,19.5,"porc",1.2) 
        ell("Toilet bowl",(T0+11.5,sy(25),12),(7.5,6.4,6),"porc"); ell("Toilet seat",(T0+11.5,sy(25),17.6),(7.6,6.7,1),"porc"); ell("Toilet hole",(T0+12,sy(25),18.5),(5,4,.25),"counter")
        B("Corner sink",T0,T0+13,.2,7.4,30,33,"porc",1.2); ell("Basin",(T0+7,sy(4),33),(4.4,2.4,.3),"steel")
# split AC inside unit
ac=P["ac"]
if "head" in ac: a,b_=ac["head"]; box("Split AC inside unit",a,b_,48-inner(a),48-inner(a)+7.5,*((ac["z"][0],ac["z"][1]) if FULL else (46,58)),"porc",1.4,seg=5); box("AC louver",a+1.5,b_-1.5,48-inner(a)+7.2,48-inner(a)+7.8,*((ac["z"][0]+1,ac["z"][0]+3) if FULL else (47,49)),"dark")
else: a,b_=ac["head_bath_wall"]; box("Split AC inside unit",ac["x"]-7.5,ac["x"],a,b_,46,58,"porc",1.4,seg=5) if MODE!="road" else None
# drawers and lift-up bins under the seats, where nothing else lives (the designer, 2026-12-30)
for q in P.get("seat_storage",[]):
    (a_,b_),(c_,d_)=q["x"],q["y"]; it_=next((i for i in P["items"] if i["k"] in ("bench","sofa","ubench") and i["x"][0]-.1<=a_ and b_<=i["x"][1]+.1 and i["y"][0]-.1<=c_ and d_<=i["y"][1]+.1),None)
    if not it_ or MODE=="road": continue
    if q["face"]=="lid": box("Seat lid pull",it_["x"][1]-.1,it_["x"][1]+.35,(c_+d_)/2-3,(c_+d_)/2+3,10.6,11.4,"black",.1); continue
    s_,yf_=(1,it_["y"][1]) if q["face"]=="y+" else (-1,it_["y"][0]); Y_=lambda a,b:sorted((yf_+s_*a,yf_+s_*b))
    box("Seat drawer gap",a_-.15,b_+.15,*Y_(-.1,.12),1.05,10.95,"dark"); box("Seat drawer",a_,b_,*Y_(-.1,.6),1.2,10.8,"ply",.1); box("Seat drawer pull",(a_+b_)/2-3,(a_+b_)/2+3,*Y_(.6,1.2),8.6,9.4,"black",.2)
# slide box
if slide:
    off=slide["travel"] if MODE=="road" else 0; X0,X1=slide["x"][0]+off,slide["x"][1]+off; Y0,Y1=slide["y"]; u=slide["under"]; X1=-1 if MODE=="under" else X1      # under: bed cut off at the back wall
    box("Slide floor",X0,X1,Y0,Y1,u-1.5,u,"ply")
    for n,q in (("a",(X0,X1,Y0,Y0+1)),("b",(X0,X1,Y1-1,Y1)),("c",(X0,X0+1,Y0+1,Y1-1))): box("Slide wall",*q,u-1.5,slide["top"]-.3,"skin_") if not FULL else None; box("Slide cut",*q,slide["top"]-.3,slide["top"],"cap")
    soft("Slide mattress",rect(X0+1.3,X1-1,Y0+1.4,Y1-1.4),u,u+8,"linen",1.8,.3)
    for cy in (33.5,62.5): pillow(X0+11,cy,15,25,u+8.5)
    if MODE!="night": soft("Slide duvet",rect(X0+22,X1+.2,Y0+3,Y1-3),u+7.4,u+9.8,"linen",1.2,1.3); soft("Slide throw",rect(X1-24,X1-3,Y0+3.5,Y1-3.5),u+8.6,u+10.6,"blank",1,1)
    if MODE!="road":
        for y in (Y0+6,Y1-6): cyl("Slide leg",X0+8,y,-28,u-1.5,1.3,"alu"); box("Slide rail",X0+4,8,y-1,y+1,u-4,u-1.5,"alu")
# ---- people
if PEOPLE and PID=="F":
    person(168,54,0,90,73,"stand","navy","jeans",wide=1.12); person(144,58,0,90,65,"stand","teal","khaki","hairB",.92,True)
    person(136.5,23,18.5,0,66,"sit","mustard","jeans"); person(186,23,18.5,180,49,"sit","red","jeans","hairB",1.05)
if PEOPLE and PID=="N":
    person(113,45,0,-90,73,"stand","navy","jeans",wide=1.12); person(147.3,59.5,0,90,65,"stand","teal","khaki","hairB",.92,True)
    person(137,24,18.5,0,66,"sit","mustard","jeans"); person(179,24,18.5,180,49,"sit","red","jeans","hairB",1.05)
if PEOPLE and PID=="R":
    person(76,50,0,90,73,"stand","navy","jeans",wide=1.12); person(129.6,59.5,0,90,65,"stand","teal","khaki","hairB",.92,True)
    person(101.5,22.5,18.5,0,66,"sit","mustard","jeans"); person(142.5,24,18.5,180,49,"sit","red","jeans","hairB",1.05)
if PEOPLE and ELL2:      # three on the wall side, one on the end
    person(41,37.5,17,0,73,"sit","navy","jeans",wide=1.12); person(52,14.7,17,90,49,"sit","red","jeans","hairB",1.05); person(70,14.7,17,90,66,"sit","mustard","jeans"); person(90.5,14.7,17,90,65,"sit","teal","khaki","hairB",.92,True)
elif PEOPLE and PID=="T":
    person(43,45,17,0,73,"sit","navy","jeans",wide=1.12) if ELL else person(70,77,17,270,73,"sit","navy","jeans",wide=1.12); person(125.3,59.5,0,90,65,"stand","teal","khaki","hairB",.92,True)
    person(68,16.5,17,90,66,"sit","mustard","jeans"); person(*((50,74,0,180,49,"stand") if ELL else (43,48,17,0,49,"sit")),"red","jeans","hairB",1.05)
if PEOPLE and PID=="S":
    person(18,79,17,270,73,"sit","navy","jeans",wide=1.12); person(122.5,57,0,90,65,"stand","teal","khaki","hairB",.92,True)
    person(47,14.5,17,90,66,"sit","mustard","jeans"); person(145,42,0,180,49,"stand","red","jeans","hairB",1.05)
def cover(x0,x1,y0,y1,z,m="blank"): soft("Blanket over",rect(x0,x1,y0,y1),z,z+2.2,m,1.2,1.4)
if MODE=="night":
    b=next(i for i in P["items"] if i["k"]=="bunks"); bx=(b["x"][0]+b["x"][1])/2+.5; person(bx,46,48.5,90,66,"lie","mustard","jeans")
    if PID=="R": person(46,49,30,90,73,"lie","navy","jeans",wide=1.12); person(17.5,50,29.5,90,65,"lie","teal","khaki","hairB",.92,True)      # the tall one gets the long side
    elif PID in "FN": person(18,46.5,30,90,73,"lie","navy","jeans",wide=1.12); person(46,51.5,29.5,90,65,"lie","teal","khaki","hairB",.92,True)
    elif PID=="T": person(75,29,20,0,66,"lie","red","jeans","hairB",1) if ELL2 else ELL or person(58,53,20,90,49,"lie","red","jeans","hairB",1.05); person(-12.5,34,27,180,73,"lie","navy","jeans",wide=1.12); person(-17,62.5,26.5,180,65,"lie","teal","khaki","hairB",.92,True)
    else: person(-39.5,34,27,180,73,"lie","navy","jeans",wide=1.12); person(-44,62.5,26.5,180,65,"lie","teal","khaki","hairB",.92,True)

# coat hooks by the entry door (the designer, 2026-12-29): on the bathroom wall facing the door, a high row and a low row for kids; fixed bed: on the wall over the seat beside the door
def hook(x,y,z,dx,dy):
    def bx(n,o0,o1,w,z0,z1): box(n,min(x+dx*o0-abs(dy)*w,x+dx*o1-abs(dy)*w),max(x+dx*o0+abs(dy)*w,x+dx*o1+abs(dy)*w),min(y+dy*o0-abs(dx)*w,y+dy*o1-abs(dx)*w),max(y+dy*o0+abs(dx)*w,y+dy*o1+abs(dx)*w),z0,z1,"dark",.12)
    bx("Coat hook plate",0,.2,.55,z-1.6,z+1.4); bx("Coat hook arm",.2,1.9,.25,z-1.2,z-.7); bx("Coat hook tip",1.5,1.9,.25,z-1.2,z+.1); bx("Coat hook top",.2,1.3,.25,z+.7,z+1.1)
if FULL:
    if PID=="R":
        x_=P["door"][1]+1.6; yw_=48-inner(x_+4); box("Coat hook rail",x_,x_+9,yw_,yw_+.7,60.4,63.6,"ply",.15)
        for k in range(3): hook(x_+1.5+k*3,yw_+.7,62,0,1)
    else:
        x_=next(i for i in P["items"] if i["k"]=="wc")["x"][1]
        for z_,n_ in ((62,5),(43,3)):
            box("Coat hook rail",x_,x_+.7,14,14+n_*4,z_-1.6,z_+1.6,"ply",.15)
            for k in range(n_): hook(x_+.7,16+k*4,z_,1,0)

# fire extinguisher beside the entry door, at seat height: the wall corner of the seat (fixed bed) or a pocket in the bathroom wall (slide-outs)
M["fire"]=mat("Extinguisher red",(.62,.02,.015),.25)
def extinguisher(cx,cy,z):
    cyl("Extinguisher",cx,cy,z,z+10.6,1.6,"fire"); ell("Extinguisher top",(cx,cy,z+10.5),(1.6,1.6,1),"fire"); cyl("Extinguisher valve",cx,cy,z+11.2,z+12.6,.55,"steel"); box("Extinguisher handle",cx-1.5,cx+1.2,cy-.35,cy+.35,z+12.4,z+13.5,"dark",.2); box("Extinguisher strap",cx-1.68,cx+1.68,cy-1.68,cy+1.68,z+5.6,z+6.3,"dark",.3)
if PID=="R":      # lying on its side in a recess in the seat box, facing the doorway, under the seat and clear of the cushions (the designer, 2026-12-29)
    c_=box("Ext cutter",88,93.2,6.6,22,7.2,11.8,"dark"); c_.hide_render=True; c_.hide_viewport=True
    for o in [o for o in bpy.data.objects if o.name.startswith(("Seat box end","Bench base"))]: q=o.modifiers.new("pocket","BOOLEAN"); q.operation="DIFFERENCE"; q.object=c_; q.solver="EXACT"
    box("Ext liner",92.9,93.15,6.7,21.9,7.3,11.7,"dark"); box("Ext liner",88.7,93.1,6.62,6.7,7.3,11.7,"dark"); box("Ext liner",88.7,93.1,21.9,21.98,7.3,11.7,"dark"); box("Ext liner",88.7,93.1,6.7,21.9,7.22,7.3,"dark"); box("Ext liner",88.7,93.1,6.7,21.9,11.7,11.78,"dark")
    was=set(bpy.data.objects); extinguisher(0,0,0); mv_=Matrix.Translation(Vector((90.9,7.4,9.5))*IN)@Matrix.Rotation(math.radians(-90),4,"X")
    for o in set(bpy.data.objects)-was: o.matrix_world=mv_@o.matrix_world
elif PID in "ULST":
    x_=next(i for i in P["items"] if i["k"]=="wc")["x"][1]; box("Cutter",x_-4.4,x_+1,7.8,12.4,9,25,"dark"); c_=bpy.context.scene.objects[-1]
    c_=[o for o in bpy.data.objects if o.name.startswith("Cutter")][0]
    for o in [o for o in bpy.data.objects if o.name.startswith("Bath wall")]: q=o.modifiers.new("pocket","BOOLEAN"); q.operation="DIFFERENCE"; q.object=c_; q.solver="EXACT"
    bpy.context.view_layer.update(); dg_=bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.name.startswith("Bath wall")]: me_=bpy.data.meshes.new_from_object(o.evaluated_get(dg_)); o.modifiers.clear(); o.data=me_
    bpy.data.objects.remove(c_)
    for q in ((x_-4.5,x_-4.3,7.7,12.5,8.9,25.1),(x_-4.4,x_-.05,7.6,7.8,8.9,25.1),(x_-4.4,x_-.05,12.4,12.6,8.9,25.1),(x_-4.4,x_-.05,7.7,12.5,8.8,9),(x_-4.4,x_-.05,7.7,12.5,25,25.2)): box("Extinguisher pocket",*q,"grey")
    extinguisher(x_-2.3,10.1,9.1)

if FULL:
    c_=[a for a,_ in P["top"]]; v=[]
    for x in c_: v+=[(x*IN,(48-half(x)+.1)*IN,top(x)*IN),(x*IN,(48+half(x)-.1)*IN,top(x)*IN)]
    me=bpy.data.meshes.new("Ceiling"); me.from_pydata(v,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(c_)-1)]); add("Ceiling",me,"ply2" if 0 else "skin_").modifiers.new("t","SOLIDIFY").thickness=2.3*IN
    for i in P["items"]:
        if i["k"]=="galley":
            a,b_=i["x"]; n=3; box("Overhead cabinet",a,b_,78.5,90.4,58.5,75.5,"ply",.15)
            for k in range(n): box("Overhead door",a+(b_-a)*k/n+.2,a+(b_-a)*(k+1)/n-.2,77.6,78.5,58.8,75.3,"ply",.15)
            box("LED strip",a+1,b_-1,80,80.5,58.2,58.5,"led")
            m0=a+(b_-a)*2/n; box("Microwave",m0+.8,b_-.8,76.9,78.6,60,71.5,"black",.3); box("Microwave window",m0+1.8,b_-5,76.75,76.95,61.2,70.3,"dark",.2); box("Microwave handle",b_-4.4,b_-3.8,76,76.9,61.5,70,"steel",.2)
            h0=min(a+27.5,b_-19); box("Stove hood",h0,h0+18.25,77.8,90,55.9,58.3,"black",.4); box("Stove hood light",h0+6,h0+12,80,83,55.8,55.95,"led")
            ws=[(w[1],w[2]) for w in P["windows"] if w[0]=="road"]; cx=next((x for x in range(int(a)+3,int(b_)-8) if all(x+7<w0-2 or x>w1+2 for w0,w1 in ws) and not (h0-9<x<h0+19)),None)
            if cx: yw_=48+inner(cx)-.05; box("Tank and battery panel",cx,cx+3.4,yw_-.8,yw_,48,54,"porc",.2); box("Panel screen",cx+.5,cx+2.9,yw_-.86,yw_-.78,51,53.3,"dark",.05); box("Thermostat",cx+4.4,cx+7.4,yw_-1,yw_,49.4,52.4,"porc",.3); box("Thermostat screen",cx+5,cx+6.8,yw_-1.06,yw_-.98,50.8,51.9,"dark",.05)
            box("Propane and CO alarm",a+2,a+7,i["y"][0]+.2,i["y"][0]+1.1,5,8.6,"porc",.25)
    cyl("Smoke alarm",sum(P["door"])/2,40,76.6,77.6,2.6,"porc")
    for y in (14,82): box("Ceiling LED",62 if PID=="R" else 60,L-62,y-.4,y+.4,77.2,77.5,"led")
    # roller shades in every window (the designer, 2026-12-30): a slim case on top, blackout shade pulled down part way, a bug screen shares the frame
    sh_=.42 if MODE=="night" else .2
    def shade_wall(s,a,b,z0,z1):
        Q=lambda i0,i1,e=0:[(a-e,48+s*(inner(a-e)-i0)),(b+e,48+s*(inner(b+e)-i0)),(b+e,48+s*(inner(b+e)-i1)),(a-e,48+s*(inner(a-e)-i1))]; zs=z1-(z1-z0)*sh_
        prism("Shade case",Q(.05,1.9,.5),z1,z1+2.1,"porc"); prism("Shade cloth",Q(.7,.8),zs,z1,"shade"); prism("Shade bar",Q(.55,1.0),zs-.6,zs,"porc")
        for e0,e1 in ((a-.5,a+.15),(b-.15,b+.5)): prism("Shade track",[(e0,48+s*(inner(e0)-.05)),(e1,48+s*(inner(e1)-.05)),(e1,48+s*(inner(e1)-1.1)),(e0,48+s*(inner(e0)-1.1))],z0-.5,z1,"porc")
    for w in WIN: shade_wall(-1 if w[0]=="curb" else 1,*w[1:5])
    def shade_back(x,y0,y1,z0,z1):
        zs=z1-(z1-z0)*sh_; box("Shade case",x+.02,x+1.6,y0-.5,y1+.5,z1,z1+1.25,"porc",.2); box("Shade cloth",x+.6,x+.7,y0,y1,zs,z1,"shade"); box("Shade bar",x+.45,x+.95,y0,y1,zs-.6,zs,"porc",.1)
        for y in (y0-.5,y1-.15): box("Shade track",x+.02,x+1.0,y,y+.65,z0-.5,z1,"porc")
    if P.get("rear_window"): shade_back(slide["x"][0]+(slide["travel"] if MODE=="road" else 0)+1 if slide else WT,*P["rear_window"])
    if slide:      # bed box walls with a window each side, and its roof
        u=slide["under"]; zt=slide["top"]; w0,w1=X0+20,min(X0+54,-13)
        for y in (Y0,Y1-1):
            for q in ((X0,w0,u-1.5,zt),(w1,X1,u-1.5,zt),(w0,w1,u-1.5,30),(w0,w1,47,zt)): box("Slide wall",q[0],q[1],y,y+1,q[2],q[3],"skin_")
            box("Slide glass",w0,w1,y+.3,y+.7,30,47,"glass")
            yi,sg=(y+1,1) if y==Y0 else (y,-1); zs=47-17*sh_; S_=lambda n,d0,d1,z0,z1,a0=w0,a1=w1,m="porc": box(n,a0,a1,*sorted((yi+sg*d0,yi+sg*d1)),z0,z1,m)
            S_("Shade case",.02,1.5,47,48.8,w0-.5,w1+.5); S_("Shade cloth",.5,.6,zs,47,m="shade"); S_("Shade bar",.4,.9,zs-.6,zs); S_("Shade track",.02,1,29.5,47,w0-.5,w0+.15); S_("Shade track",.02,1,29.5,47,w1-.15,w1+.5)
        r_=P.get("rear_window")
        for q in ((Y0,r_[0],u-1.5,zt),(r_[1],Y1,u-1.5,zt),(r_[0],r_[1],u-1.5,r_[2]),(r_[0],r_[1],r_[3],zt)): box("Slide wall end",X0,X0+1,*q,"skin_")
        box("Slide glass back",X0+.3,X0+.7,*r_,"glass"); box("Slide roof",X0,X1,Y0,Y1,zt-1,zt,"skin_"); box("Slide LED",X0+1.2,X0+1.6,Y0+8,Y1-8,52.2,52.6,"led")
        # oak frame around the bed opening, with cabinets in the space over the slide-out (the designer, 2026-12-30). The box parks right under them, 1 1/4 in clear.
        cz=lambda x:top(x)-.1; CB=P["over_slide"]; f0,f1=CB["x"]; w_=inner(f1)-.3; zb=CB["z"]
        prism("Over-slide cabinet",[(f0,48-inner(f0)+.3),(f1-.8,48-w_),(f1-.8,48+w_),(f0,48+inner(f0)-.3)],zb,cz,"ply")
        nd=4; dw=(2*w_-1)/nd
        for k in range(nd):
            y_=48-w_+.5+dw*k; box("Over-slide door",f1-.8,f1,y_+.12,y_+dw-.12,zb+.25,cz(f1)-.9,"ply",.12); box("Over-slide finger pull",f1-.35,f1+.03,y_+dw/2-3,y_+dw/2+3,zb+.35,zb+1.1,"black",.1)
        box("Over-slide LED",f1-3,f1-2.4,Y0+4,Y1-4,zb-.25,zb,"led")
        for y0,y1 in ((48-w_,Y0-.5),(Y1+.5,48+w_)): box("Slide side trim",f1-.8,f1,y0,y1,.2,zb,"ply")
        if MODE!="road":
            for q in ((Y0-.05,Y0+1.6,u+6,zt),(Y1-1.6,Y1+.05,u+6,zt),(Y0+1.6,Y1-1.6,zt-1.6,zt)): box("Slide edge trim",X1-.6,X1+.25,*q,"ply",.1)
        prism("Rear wall over bed",[(0,48-inner(0)),(WT,48-inner(WT)),(WT,48+inner(WT)),(0,48+inner(0))],zt,lambda x:top(x)+.5,"skin_")
    for sd in (-1,1):
        for a,b_ in zip(nx,nx[1:]): prism("Nose wall high",[(a,48+sd*half(a)),(b_,48+sd*half(b_)),(b_,48+sd*inner(b_)),(a,48+sd*inner(a))],0,lambda x:top(x)+2,"skin_")
    box("Nose front high",L-WT,L,48-inner(L),48+inner(L),0,top(L)+2,"skin_")
