"""Outside of the camper, built from plans.json. Run through kam.py, which sets P (the plan), PID (R = fixed bed body, T = slide-out body) and A (options).
Inches: x from the back, y from the door side, z from the floor (the road is at -28)."""
import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector,Matrix
sc=bpy.context.scene; IN=.0254; L=P["length"]; NF=P["nose_from"]; hx=L+P["tongue"]
def lerp(t,x):
    if x<=t[0][0]: return t[0][1]
    for (a,u),(b,v) in zip(t,t[1:]):
        if x<=b: return u+(v-u)*(x-a)/(b-a)
    return t[-1][1]
SLD=PID in "ST"; KY=88/96 if PID in "RT" else 1      # narrow body: built at 96 in, then every y is squeezed to 88
half=lambda x:lerp(P["outline"],x)/KY; yt=lambda y:48+(y-48)/KY      # yt: a true y that must not be squeezed
top=lambda x:lerp(P["top"],x)+2.5
xs=[a for a,_ in P["outline"]]; bx_=P.get("base_xs",xs); bot=lambda x:lerp(list(zip(bx_,[-10,-18,-18,-18,-7,3])),x); ch=lambda x:lerp(list(zip(bx_,[8,6,6,6,9,10])),x)
def mat(n,c,r=.4,m=0,e=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    if e: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=e
    return M
M=dict(white=mat("White",(.84,.85,.84),float(__import__("os").environ.get("KAM_GLOSS",".28"))),grey=mat("Charcoal",(.075,.08,.085),.45),org=mat("Orange line",(.75,.2,.03),.4),glass=mat("Dark glass",(.012,.016,.02),.04),blk=mat("Black",(.02,.02,.02),.5),rub=mat("Rubber",(.018,.018,.018),.85),alu=mat("Aluminum",(.6,.61,.62),.35,1),sol=mat("Solar",(.008,.011,.022),.38),solf=mat("Solar frame black",(.015,.015,.017),.45),soll=mat("Solar cell lines",(.07,.075,.085),.5),smoke=mat("Smoked vent lid",(.035,.037,.04),.3),red=mat("Tail light",(1,.05,.02),.4,e=3),gr=mat("Ground",(.33,.33,.32),.9),roof=mat("Fiberglass roof",(.88,.89,.87),.2),grip=mat("Non-slip strip",(.3,.31,.32),.92))
GRAPHIC=__import__("os").environ.get("KAM_GRAPHIC")      # side graphic from graphics/<name>.png, printed straight onto the white sides (doors and hatches too)
if GRAPHIC:
    t_=M["white"].node_tree; n_=t_.nodes; l_=t_.links; ge_=n_.new("ShaderNodeNewGeometry"); sp_x=n_.new("ShaderNodeSeparateXYZ"); l_.new(ge_.outputs["Position"],sp_x.inputs[0]); cb_=n_.new("ShaderNodeCombineXYZ")
    for ax_,(k_,o_) in enumerate(((1/(288*IN),8/288),(1/(74*IN),-5/74))): q_=n_.new("ShaderNodeMath"); q_.operation="MULTIPLY_ADD"; q_.inputs[1].default_value=k_; q_.inputs[2].default_value=o_; l_.new(sp_x.outputs["X" if ax_==0 else "Z"],q_.inputs[0]); l_.new(q_.outputs[0],cb_.inputs[ax_])
    im_=n_.new("ShaderNodeTexImage"); im_.image=bpy.data.images.load(str(Path(__file__).resolve().parents[1]/f"graphics/{GRAPHIC}.png")); im_.extension="CLIP"; l_.new(cb_.outputs[0],im_.inputs[0])
    ns_=n_.new("ShaderNodeSeparateXYZ"); l_.new(ge_.outputs["Normal"],ns_.inputs[0]); ab_=n_.new("ShaderNodeMath"); ab_.operation="ABSOLUTE"; l_.new(ns_.outputs["Y"],ab_.inputs[0]); gt_=n_.new("ShaderNodeMath"); gt_.operation="GREATER_THAN"; gt_.inputs[1].default_value=.6; l_.new(ab_.outputs[0],gt_.inputs[0])
    fa_=n_.new("ShaderNodeMath"); fa_.operation="MULTIPLY"; l_.new(gt_.outputs[0],fa_.inputs[0]); l_.new(im_.outputs["Alpha"],fa_.inputs[1]); mi_=n_.new("ShaderNodeMix"); mi_.data_type="RGBA"; mi_.inputs["A"].default_value=(.78,.78,.765,1); l_.new(fa_.outputs[0],mi_.inputs["Factor"]); l_.new(im_.outputs["Color"],mi_.inputs["B"]); l_.new(mi_.outputs["Result"],n_["Principled BSDF"].inputs["Base Color"])
if __import__("os").environ.get("KAM_GLOSS"): M["white"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0      # no glare: tools/add_graphic.py needs the clean print
def mesh(n,v,f,m,bev=0):
    me=bpy.data.meshes.new(n); me.from_pydata([[q[0]*IN,(48+(q[1]-48)*KY)*IN,q[2]*IN] for q in v],[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    for q in (m if isinstance(m,list) else [m]): me.materials.append(M[q])
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev*IN; b.segments=3; b.limit_method="ANGLE"; b.angle_limit=.6
    return o
def box(n,x0,x1,y0,y1,z0,z1,m,bev=0):
    v=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; return mesh(n,v,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m,bev)
# body: 5 points up each side
def ring(x):
    h,b,t,c=half(x),bot(x),top(x),ch(x); s=[(h-1.5,b),(h,min(b+3,4)),(h,4.4),(h,5.3),(h,t-c),(h-c*1.3,t)]
    return [(x,48-y,z) for y,z in s]+[(x,48+y,z) for y,z in s[::-1]]
V=[q for x in xs for q in ring(x)]; n=12; F_=[]; mi=[]
band=[1,1,2,0,0,3,0,0,2,1,1,1]
for i in range(len(xs)-1):
    for j in range(n): F_.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)); mi.append(band[j])
F_+= [(0,1,2,9,10,11),(2,3,8,9),(3,4,5,6,7,8),tuple(range((len(xs)-1)*n,len(xs)*n))]; mi+=[1,2,0,0]      # the skirt color and the line go around the back
b=mesh("Body",V,F_,["white","grey","org","roof"])
for f,k in zip(b.data.polygons,mi): f.material_index=k
def panel(side,x0,x1,z0,z1,m,r=3,off=.35,th=.5):
    q_=off; off=off*.2 if 0<off<=.6 else off      # every door and hatch sits flush with the skin (the designer, 2026-12-29); the leftover hundredths only keep the layers in order
    if any(x0<x<x1 for x in xs): return wrap(side,x0,x1,z0,z1,m,r,q_)      # a door over a slight bend follows it
    s=-1 if side=="curb" else 1; pts=[]
    for cx,cz,a0 in ((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for k in range(7): a=math.radians(a0+k*15); pts.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    y=lambda x,o:48+s*(half(x)+o); k=len(pts); v=[(x,y(x,-1),z) for x,z in pts]+[(x,y(x,off),z) for x,z in pts]
    return mesh("Panel",v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m)
def wrap(side,x0,x1,z0,z1,m,r,off):      # like panel, but bends with the body where the nose angles in
    if 0<off<=.6: off*=.2
    s=-1 if side=="curb" else 1; X=sorted({x0+r*(1-math.cos(math.radians(a))) for a in range(0,91,15)}|{x1-r*(1-math.cos(math.radians(a))) for a in range(0,91,15)}|{x for x in xs if x0+r<x<x1-r}); v=[]; f=[]
    for x in X:
        d=max(x0+r-x,x-x1+r,0); e=r-math.sqrt(max(r*r-d*d,0)); v+=[(x,48+s*(half(x)+o),z) for z,o in ((z0+e,-1),(z0+e,off),(z1-e,off),(z1-e,-1))]
    for i in range(len(X)-1): f+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
    k=4*(len(X)-1); return mesh("Panel",v,f+[(0,1,2,3),(k,k+1,k+2,k+3)],m)
def win(side,x0,x1,z0,z1):
    if any(x0<x<x1 for x in xs): raise ValueError("window over a bend in the wall")
    panel(side,x0-.8,x1+.8,z0-.8,z1+.8,"blk",3.6,.14); panel(side,x0,x1,z0,z1,"glass",3,.22)
W=P["windows"]      # doors and windows sit on flat wall, at least 3 in from a bend and 5 in from each other, so the seals can work
for w in W: win(*w)
d0,d1=P["door"]; dz=P["door_z"][1]; panel("curb",d0-.4,d1+.4,-.4,dz+.4,"blk",2.6,.12); panel("curb",d0,d1,0,dz,"white",2.2,.3); panel("curb",d0,d1,-.03,4.4,"grey",.6,.36); panel("curb",d0,d1,4.4,5.3,"org",.1,.38); panel("curb",d0+5.6,d1-5.6,43.6,62.4,"blk",3.2,.38); panel("curb",d0+6,d1-6,44,62,"glass",3,.44); DF=P.get("door_hinge")=="front"; dl=lambda a,b:(d0+d1-b,d0+d1-a) if DF else (a,b); panel("curb",*dl(d1-6.4,d1-1.7),26.6,32.4,"blk",.7,.34)      # slide-outs: hinge on the front edge, latch on the awning side (the designer, 2026-12-29); fixed bed: its awning is ahead of the door, so the other way round
#      # flush paddle latch with a lock in the paddle and a deadbolt below it, like the designer's camper
panel("curb",*dl(d1-5.7,d1-3.7),27.3,31.7,"grey",.35,.5); panel("curb",*dl(d1-5.2,d1-4.2),30.2,31.2,"alu",.49,.58); panel("curb",*dl(d1-3.2,d1-2.2),27.3,28.3,"alu",.49,.46)
# entry steps (the designer, 2026-12-29): a flush door under the entry door drops and hangs down; a normal RV double step, bolted up under the floor, folds out from behind it
import steps_geo as SG; STB,STT=SG.STB,SG.STT; ST0,ST1=(64,86) if PID in "FR" else (147.5,169.5)      # opening 22 in wide, clear of the tire and the front jack; everything else about the steps is in steps_geo.py
def steps_closed():
    panel("curb",ST0-.35,ST1+.35,STB-.35,STT+.35,"blk",.9,.12); panel("curb",ST0,ST1,STB,STT,"grey",.6,.3); xc=(ST0+ST1)/2; panel("curb",xc-2.4,xc+2.4,STT-2.1,STT-1.1,"blk",.45,.42)
STC=set(sc.objects); steps_closed(); STC=[o for o in sc.objects if o not in STC]
def open_steps(door=1,slide=1,swing=1):      # for camp scenes; each number runs 0 (closed) to 1 (ready)
    for o in STC: o.hide_render=True
    ft=48-half((ST0+ST1)/2)*KY; X0,X1=ST0+1.8,ST1-1.8; d1,d2,l1,l2=SG.pose(slide,swing)      # true inches: "out" from the wall
    def pr(n,x0,x1,q,m,bev=0):
        w=[(yt(ft-o),z) for o,z in q]; k=len(w); return mesh(n,[(x0,*c) for c in w]+[(x1,*c) for c in w],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m,bev)
    bx=lambda n,x0,x1,o0,o1,z0,z1,m,bev=0,d=(0,0): pr(n,x0,x1,[(o0+d[0],z0+d[1]),(o1+d[0],z0+d[1]),(o1+d[0],z1+d[1]),(o0+d[0],z1+d[1])],m,bev)
    M["steplight"]=mat("Step light",(1,.74,.42),.4,e=9 if "glow" in A else 5)
    panel("curb",ST0-.35,ST1+.35,STB-.35,STT+.35,"blk",.9,.12); bx("Entry step light, sill",ST0+.6,ST1-.6,-.3,.12,STT-.3,STT+.05,"steplight",.03)
    rd=math.radians(180*door); dq=lambda o,z:(.15+(o-.15)*math.cos(rd)+(z-STB+.1)*math.sin(rd),STB-.1-(o-.15)*math.sin(rd)+(z-STB+.1)*math.cos(rd))
    dr=lambda n,x0,x1,o0,o1,z0,z1,m,bev: pr(n,x0,x1,[dq(o0,z0),dq(o1,z0),dq(o1,z1),dq(o0,z1)],m,bev)
    dr("Entry step door",ST0,ST1,-.3,.1,STB+.1,STT,"grey",.1); dr("Entry step door seal",ST0+.7,ST1-.7,-.42,-.25,STB+.8,STT-.7,"blk",.05); dr("Entry step door inside",ST0+1.1,ST1-1.1,-.45,-.25,STB+1.2,STT-1.1,"grey",.03)      # the seal runs around the inside
    def tread(o,z,d,X0,X1):
        bx("Entry step",X0,X1,o[0],o[1],z-1,z,"alu",.15,d); bx("Entry step edge",X0,X1,o[1]-.05,o[1]+.08,z-.7,z-.35,"org",.02,d); bx("Entry step light",X0+.5,X1-.5,o[1]-.6,o[1]-.3,z-1.15,z-.98,"steplight",.02,d)
        for i in range(4): a_=o[0]+.6+i*2; bx("Entry step grip",X0+.5,X1-.5,a_,a_+1.2,z-.05,z+.05,"blk",.02,d)
    tread(SG.TOP,SG.Z1,d1,X0-.75,X1+.75); tread(SG.LOW,SG.Z2,d2,X0,X1)      # the top step is a little wider, so the low one nests inside it
    def link(x,p,q,w=.42):
        n=math.dist(p,q); u,v=(q[0]-p[0])/n,(q[1]-p[1])/n; c=[(p[0]+w*math.cos(a_),p[1]+w*math.sin(a_)) for a_ in [math.atan2(v,u)+math.pi/2+math.pi*k/8 for k in range(9)]]+[(q[0]+w*math.cos(a_),q[1]+w*math.sin(a_)) for a_ in [math.atan2(v,u)-math.pi/2+math.pi*k/8 for k in range(9)]]; pr("Entry step link",x-.13,x+.13,c,"dgr")
    for s0,s1 in ((X0,-1),(X1,1)):
        ln=lambda a_,b_: sorted((s0+s1*a_,s0+s1*b_))
        for p,q in l1: link(s0+s1*1.3,p,q)
        for p,q in l2: link(s0+s1*.55,p,q)
        for rl,d,w_,c_ in ((SG.RAIL1,d1,(.75,1.1),(SG.TOP[1],SG.Z1)),(SG.RAIL2,d2,(.0,.35),(SG.LOW[1],SG.Z2))):
            pr("Entry step side rail",*ln(*w_),[(o+d[0],z+d[1]) for o,z in rl],"alu",.08); bx("Entry step end cap",*ln(w_[0]-.06,w_[1]+.06),c_[0]-.3,c_[0]+.18,c_[1]-1.45,c_[1]+.3,"dgr",.08,d)
        for q in (l1[0][1],l1[1][1]): bx("Entry step bolt",*ln(1.4,1.55),q[0]-.25,q[0]+.25,q[1]-.25,q[1]+.25,"alu",.1)
SKD=P.get("skirt_doors",[])      # storage behind the skirt, only where nothing else is (the designer, 2026-12-29): flush doors, hinged at the bottom
for s_,a_,b_ in SKD: panel(s_,a_-.35,b_+.35,-14,-3.65,"blk",.9,.12); panel(s_,a_,b_,-13.65,-4,"grey",.6,.3); panel(s_,(a_+b_)/2-2.4,(a_+b_)/2+2.4,-6.1,-5.1,"blk",.45,.42)
M["chg"]=mat("Charge ring",(.05,.75,.6),.3,0,3); g0_=next(i_ for i_ in P["items"] if i_["k"]=="galley")["x"][0]      # car charger door and the 50 amp plug, road side
panel("road",g0_+11.6,g0_+17.4,17.1,22.9,"blk",2.89,.34); panel("road",g0_+12.1,g0_+16.9,17.6,22.4,"chg",2.39,.4); panel("road",g0_+12.7,g0_+16.3,18.2,21.8,"blk",1.79,.46)
a,c=P["axles"]
def lathe(n,prof,x,y,side,m,seg=72,ang=360):
    """prof = [(out, radius)] turned around the axle; out is toward the outside of the camper"""
    v=[(x+rr*math.cos(2*math.pi*k/seg),48+(y+side*o-48)/KY,-14+rr*math.sin(2*math.pi*k/seg)) for o,rr in prof for k in range(seg)]; q=len(prof)
    return mesh(n,v,[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(q-1) for k in range(seg)],m)
def wheel(x,y,side):
    t=[lathe("Tire",[(-4,8.2),(-4,12.6),(-3.3,13.7),(-2,14),(2,14),(3.3,13.7),(4,12.6),(4.15,10.5),(3.7,8.2)],x,y,side,"rub"),lathe("Rim",[(3.7,8.3),(3.9,7.9),(2.6,7.3),(-3.5,7.2)],x,y,side,"alu"),lathe("Rim back",[(.2,7.3),(.2,0.05)],x,y,side,"blk"),lathe("Hub",[(2.3,2.3),(2.6,1.9),(2.8,0.05)],x,y,side,"alu")]
    for o in t:
        for f in o.data.polygons: f.use_smooth=True
    if __import__("os").environ.get("KAM_OFFROAD"):      # off-road option: same size tire with a chunky tread
        for k in range(30):
            for row,(o0,o1) in enumerate(((-4.1,-1.5),(-1.1,1.1),(1.5,4.1))):
                an=2*math.pi*(k+(.5 if row==1 else 0))/30; hw=.062; q=[]
                for rr in (13.2,14.45):
                    for da,oo in ((-hw,o0),(hw,o0),(hw,o1),(-hw,o1)):
                        r_=rr-(.75 if row!=1 and abs(oo)>3 and rr>14 else 0); q.append((x+math.cos(an+da)*r_,48+(y+side*oo-48)/KY,-14+math.sin(an+da)*r_))
                t.append(mesh("Tread",q,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"rub"))
    for k in range(10):
        an=2*math.pi*k/10+.15; u=(math.cos(an),math.sin(an)); w=(-u[1],u[0]); q=[]
        for rr,hw,o in ((1.6,.75,2.5),(7.5,.55,3.0)):
            for h,oo in ((-hw,o),(hw,o),(hw,o-1.4),(-hw,o-1.4)): q.append((x+u[0]*rr+w[0]*h,48+(y+side*oo-48)/KY,-14+u[1]*rr+w[1]*h))
        t.append(mesh("Spoke",q,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"alu"))
    e=bpy.data.objects.new("Wheel spin",None); sc.collection.objects.link(e); e.location=(x*IN,y*IN,-14*IN)
    for o in t: o.parent=e; o.matrix_parent_inverse=Vector((0,0,0)) and None or e.matrix_world.inverted() if 0 else __import__("mathutils").Matrix.Translation(-e.location)
for s in ("curb","road"):
    e_=-1 if s=="curb" else 1; T0,T1=a-15,c+15; tz=P["tire_panel_z"][1]; g_=.38      # tire panel: flush with the skirt, you only see the seam and three flat locks
    q_=lambda x,z,o:(x,48+e_*(half(x)-max(0,-15-z)*.5+o),z)
    def strip(x0,x1,z0,z1): v_=[q_(x,z,o) for o in (-.4,.03) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]; mesh("Tire panel seam",v_,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],"blk")
    strip(T0,T1,tz-g_,tz)
    for x in (T0,T1-g_): strip(x,x+g_,-15,tz); strip(x,x+g_,-17.9,-15)
    for x in (a-10,(a+c)/2,c+10): panel(s,x-.9,x+.9,tz-3.4,tz-1.6,"blk",.89,.04); panel(s,x-.7,x+.7,tz-3.2,tz-1.8,"alu",.69,.07)
    for x in (a,c):
        wheel(x,48+(-1 if s=="curb" else 1)*40*KY,-1 if s=="curb" else 1)
# roof: three real 200 W panels (Renogy 58.7 x 27.5 x 1.38) 1 in above the roof, two fans, sewer vent caps, stove vent on the road side
RT=top(100)
SOL,FAN,CAP,HV={"T":([(61,88.5,yt(20),yt(78.7)),(89.5,117,yt(20),yt(78.7)),(118,145.5,yt(25.3),yt(84))],[(127,139,yt(12.3),yt(24.3),3),(150,164,yt(67),yt(81),3)],[(160,yt(28)),(155,yt(61))],119),"R":([(90,148.7,yt(28.4),yt(55.9)),(90,148.7,yt(56.1),yt(83.6)),(61,88.5,yt(20),yt(78.7))],[(172,186,yt(15),yt(29),3),(172,186,yt(67),yt(81),3)],[(162,yt(24)),(162,yt(72))],121),"S":([(97,155.7,33,60.4),(97,155.7,60.6,88),(67,94.5,8,66.7)],[(99,116,12,29,4.1),(74,91,69,86,5)],[(118.5,30.3),(123.5,30.3)],118),
 "F":([(147,205.7,33,60.4),(147,205.7,60.6,88),(86,144.7,10,37.5)],[(78,95,66,83,4.1),(120,137,60,77,5)],[(98,56),(103,56)],136)}[PID]
def wedge(x,ya,yb,h,ln,m="blk"): mesh("Fairing",[(x,ya,RT),(x,yb,RT),(x,ya,RT+h),(x,yb,RT+h),(x+ln,ya,RT),(x+ln,yb,RT)],[(0,1,3,2),(2,3,5,4),(0,2,4),(1,3,5),(0,1,5,4)],m)
for a,b_,c_,d_ in SOL:
    box("Solar frame",a,b_,c_,d_,RT+1,RT+2.38,"solf",.1); box("Solar panel",a+.6,b_-.6,c_+.6,d_-.6,RT+2.2,RT+2.42,"sol")      # black frame, dark matte glass, thin lines between the cells
    nx_,ny_=(max(2,round((v_)/6.6)) for v_ in (b_-a-1.2,d_-c_-1.2))
    for k_ in range(1,nx_): x_=a+.6+(b_-a-1.2)*k_/nx_; box("Cell line",x_-.05,x_+.05,c_+.7,d_-.7,RT+2.42,RT+2.435,"soll")
    for k_ in range(1,ny_): y_=c_+.6+(d_-c_-1.2)*k_/ny_; box("Cell line",a+.7,b_-.7,y_-.05,y_+.05,RT+2.42,RT+2.435,"soll")
    for x in (a+8,b_-10): box("Solar rail",x,x+1.5,c_+1,d_-1,RT,RT+1,"alu")
wedge(148.8,yt(28.4),yt(83.6),2.3,4) if PID=="R" else wedge(145.6,yt(25.3),yt(84),2.3,4) if PID=="T" else wedge(xs[2]-.2,33,88,2.3,4) if PID=="F" else wedge(155.8,33,88,2.3,4)
if PID=="F": wedge(144.8,10,32.8,2.3,4)
for a,b_,c_,d_,h_ in FAN: box("Roof fan",a,b_,c_,d_,RT,RT+h_-1.2,"white",.6); box("Roof fan lid",a+.7,b_-.7,c_+.7,d_-.7,RT+h_-1.25,RT+h_,"smoke",.55); [box("Roof fan rib",a+1.6,b_-1.6,y_-.12,y_+.12,RT+h_-.02,RT+h_+.1,"smoke",.05) for y_ in (c_+(d_-c_)*k_/4 for k_ in (1,2,3))]; wedge(b_-.3,c_+.6,d_-.6,h_-1.3,5,"white")
for x,y in CAP: [(bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r_*IN,depth=h_*IN,location=(x*IN,(48+(y-48)*KY)*IN,(z_+h_/2)*IN)),setattr(bpy.context.object,"name","Sewer vent"),bpy.context.object.data.materials.append(M["white"])) for r_,z_,h_ in ((2.3,RT,.4),(1.1,RT+.3,1.9),(1.8,RT+2.1,.8))]      # round pipe with a rain cap
panel("road",HV,HV+11.5,63,68.2,"white",.6,.9); [panel("road",HV+1,HV+10.5,z,z+.5,"blk",.1,1) for z in (64.2,65.6,67)]
# box awning in a step cut into the roof corner; Fiamma F45s case is 136 x 85 mm, face level with the wall
aw0,aw1=(63,154) if PID=="S" else (62,183) if PID=="R" else (62,162) if PID=="T" else (62,200); az1=top(100)-.4; az0=az1-5.35
box("Awning case",aw0,aw1,.05,3.4,az0,az1,"white",.7); box("Awning bar",aw0+.6,aw1-.6,-.15,.3,az0+.7,az0+2.6,"alu",.15)
for x0,x1 in ((aw0,aw0-3),(aw1,aw1+(2 if PID=="S" else 6))):      # angled end pieces so the wind slides past
    mesh("Awning end",[(x0,.05,az0),(x0,3.4,az0),(x0,.05,az1-.3),(x0,3.4,az1-.3),(x1,.05,az0),(x1,3.4,az0)],[(0,1,3,2),(0,1,5,4),(0,2,4),(1,3,5),(2,3,5,4)],"white")
tl=-3.3 if SLD else 0
# storage doors: front bay both sides, plus under the bed (F) or the sofa corners (S)
def store(side,x0,x1,z0,z1):
    wrap(side,x0-.4,x1+.4,z0-.4,z1+.4,"blk",1.9,.12); wrap(side,x0,x1,z0,z1,"white",1.6,.28)
    if z0<4: panel(side,x0,x1,z0,4.4,"grey",.8,.34); panel(side,x0,x1,4.4,5.3,"org",.1,.36)
    for x in (x0+(x1-x0)*.25,x0+(x1-x0)*.75) if x1-x0>25 else ((x0+x1)/2,): panel(side,x-1.6,x+1.6,z1-3.2,z1-1.8,"blk",.5,.45)
for s_ in ("curb","road"):
    if PID not in "RT": store(s_,NF+.8,L-5,6,30)
    elif s_=="curb":       # bike door, flat, 32 x 46, with the bottom bunk's window in it
        c0,c1=P["cargo"]; panel(s_,c0-.4,c1+.4,-.4,46.4,"blk",2.5,.12); panel(s_,c0,c1,0,46,"white",2.1,.3); panel(s_,c0,c1,-.03,4.4,"grey",.6,.36); panel(s_,c0,c1,4.4,5.3,"org",.1,.38); panel(s_,c0+5.6,c1-5.6,14.6,29.4,"blk",3.2,.38); panel(s_,c0+6,c1-6,15,29,"glass",2.8,.44)
        for z_ in (10,36): panel(s_,c0+1.6,c0+3.2,z_,z_+4,"blk",.5,.6)
    if PID=="R" and s_=="curb": store(s_,NF+.8,L-5,6,30)      # front storage: battery, inverter, power cord
    if PID in "FR": store(s_,16.1 if s_=="road" else 10,48,.8,15.5)      # fixed bed: the road side hatch starts 16 in from the back, the hose door goes in the gap
PS=P.get("pass")
if PS: [store(q_,PS[0] if q_=="curb" else 16.3,PS[1],.8,10.5) for q_ in ("curb","road")]      # the road-side end of the pass-through gives 9 in to the sewer hose door
elif SLD: store("curb",8,26,.8,10); store("road",7,20,.8,10)
# outside lights
GL="glow" in A; M["amb"]=mat("Amber marker",(1,.32,.02),.4,e=4 if GL else .5); M["redm"]=mat("Red marker",(1,.03,.01),.4,e=4 if GL else .5); M["pod"]=mat("Warm pod",(1,.62,.3),.4,e=30 if GL else 1.5); M["rev"]=mat("Backup pod",(1,.97,.92),.3,e=.6)
for s_ in ("curb","road"):
    panel(s_,L-3.6,L-1,7,8.4,"amb",.5,.6); panel(s_,1.6,4.4,7,8.4,"redm",.5,.6); panel(s_,NF+(8 if PID in "RT" else 3),NF+(11.2 if PID in "RT" else 6.2),33.5,34.9,"amb",.5,.6)
for s_ in (-1,1): box("Rear clearance lamp",tl-.4,tl+.5,48+s_*38-.6*(1 if tl else 2)-(0 if tl else s_*1.2),48+s_*38+.6-(0 if tl else s_*1.2),50.5,53.5,"redm")
for y in (41,48,55): box("Rear ID lamp",tl-.4,tl+.5,y-1.5,y+1.5,min(61.4,top(0)-1.7),min(62.4,top(0)-.7),"redm")
REV=[(-1.2,18),(-1.2,78)]
for x,y in REV: box("Backup pod",x,.2,y-2.2,y+2.2,-3.5,-.5,"blk",.3); box("Backup lens",x-.15,x+.1,y-1.7,y+1.7,-3,-1,"rev")
RX=57 if PID in "FR" else P["axles"][0]-23
for s_ in ("curb","road"): panel(s_,RX-2.2,RX+2.2,-6.5,-3.5,"blk",.6,.7); panel(s_,RX-1.7,RX+1.7,-6,-4,"rev",.5,.9)
PX=(20,50,140,185) if SLD else (22,76,176,205) if PID=="R" else (22,76,165,215)
for x in PX:
    for s_ in (-1,1): y=48+s_*(half(x)-3); box("Glow pod",x-1.5,x+1.5,y-1,y+1,bot(x)-.45,bot(x)+.2,"pod")
for s in (-1,1): box("Tail light",tl-.4,tl+.5,48+s*(39.2 if tl else 37)-(.6 if tl else 1.2),48+s*(39.2 if tl else 37)+(.6 if tl else 1.2),8,48,"red")
mesh("Tongue",[(L-10,20,-10),(L-10,24,-10),(hx-4,49,-10),(hx-4,45,-10),(L-10,20,-6),(L-10,24,-6),(hx-4,49,-6),(hx-4,45,-6)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"alu"); mesh("Tongue2",[(L-10,72,-10),(L-10,76,-10),(hx-4,51,-10),(hx-4,47,-10),(L-10,72,-6),(L-10,76,-6),(hx-4,51,-6),(hx-4,47,-6)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"alu")
for s in (-1,1):          # weight distribution hitch: bars under the tongue, brackets 30 in behind the ball (Equal-i-zer asks for 27 to 32)
    yb=48+s*10.8; a_,b_=Vector((hx-1,48+s*2.5,-13.5))*IN,Vector((hx-31,yb+s*1.6,-12))*IN; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=.7*IN,radius2=.6*IN,depth=(b_-a_).length); me=bpy.data.meshes.new("Spring bar"); bm.to_mesh(me); bm.free(); q=bpy.data.objects.new("Spring bar",me); sc.collection.objects.link(q); me.materials.append(M["blk"]); q.location=(a_+b_)/2; q.rotation_euler=(b_-a_).to_track_quat("Z","Y").to_euler()
    box("Hitch bracket",hx-31.6,hx-28.4,yb-1.2+s*1.6,yb+1.2+s*1.6,-13,-5,"blk",.2)
# four scissor jacks set side to side fold up inside the flat belly. The rubber-faced foot pad closes the slot, and metal ramps in front and behind take the hit from a curb
import json as js_
import kam as kam_
SB=js_.loads((kam_.H.parent/"plans/systems.json").read_text(encoding="utf8"))[P["id"]]["boxes"]; JK=[]
def slab(n,x0,x1,y0,y1,d0,d1,m):      # follows the slope of the belly: d0 to d1 inches below it
    y0,y1=yt(y0),yt(y1); v_=[(x,y,bot(x)-d) for d in (d1,d0) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; return mesh(n,v_,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m)
for n_,q_1 in SB.items():
    if q_1["g"]=="guard":
        x0,x1,y0,y1,_,_=q_1["q"]; k_=n_.endswith("back"); y0,y1=yt(y0),yt(y1); hi,lo=(x0-3,x1) if k_ else (x1+3,x0); sg=(x1-x0)*.45*(1 if k_ else -1)      # ramp: thin edge away from the jack, .75 in deep next to it
        v_=[(hi,y0,bot(hi)),(hi,y1,bot(hi)),(lo-sg,y0,bot(lo-sg)-.75),(lo-sg,y1,bot(lo-sg)-.75),(lo,y0,bot(lo)-.75),(lo,y1,bot(lo)-.75),(lo,y0,bot(lo)),(lo,y1,bot(lo))]; mesh("Jack guard",v_,[(0,1,3,2),(2,3,5,4),(4,5,7,6),(0,6,7,1),(0,2,4,6),(1,7,5,3)],"alu")
        for y in (y0+1,y1-1): xb=(hi+lo-sg)/2; box("Guard bolt",xb-.35,xb+.35,y-.35,y+.35,bot(xb)-.62,bot(xb)-.2,"blk",.1)
    elif n_.startswith("Jack "):
        x0,x1,y0,y1,z0,z1=q_1["q"]; slab("Jack seam",x0-.15,x1+.15,y0-.15,y1+.15,0,.03,"blk"); JK.append((q_1["q"],[slab("Jack pad",x0+.1,x1-.1,y0+.05,y1-.05,0,.12,"grey")]))
def T3(x,y,z): return Vector((x*IN,(48+(yt(y)-48)*KY)*IN,z*IN))      # true inches to the scene
def link_(n,p,q,wx,th,m,bev=.12,up=None):      # a straight steel member from p to q: wx wide along the camper, th thick
    a_,b_=T3(*p),T3(*q); d=(b_-a_).normalized(); X=Vector((1,0,0)); X=(X-d*X.dot(d)).normalized(); Y=d.cross(X); me=bpy.data.meshes.new(n); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(wx*IN,th*IN,(b_-a_).length),verts=bm.verts); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    R_=Matrix((X,Y,d)).transposed().to_4x4(); R_.translation=(a_+b_)/2; o.matrix_world=R_; me.materials.append(M[m]); e=o.modifiers.new("b","BEVEL"); e.width=bev*IN; e.segments=2; return o
def pin_(n,x0,x1,y,z,r,m):      # a round pin along the camper
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r*IN,radius2=r*IN,depth=(x1-x0)*IN); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m]); o.matrix_world=Matrix.Translation(T3((x0+x1)/2,y,z))@Matrix.Rotation(math.pi/2,4,"Y"); return o
def open_jacks(which=None,ground=None):
    """The jacks wound down until the pads stand on the ground: two pairs of arms, a screw, and a wide rubber-faced pad. ground(x,y) gives its height in inches."""
    ground=ground or (lambda x,y:-28)
    for i_,(q,pl) in enumerate(JK):
        if which is not None and i_ not in which: continue
        x0,x1,y0,y1,z0,z1=q; xc,yc=(x0+x1)/2,(y0+y1)/2; [setattr(o,"hide_render",True) for o in pl]; slab("Jack hole",x0+.1,x1-.1,y0+.05,y1-.05,0,.05,"blk")
        zg=max(ground(xc+a_,yc+b_) for a_ in (-2,0,2) for b_ in (-9,-4,0,4,9))-.25; zt,zb=z1-.9,zg+2.1; zm=(zt+zb)/2; w_=(max(11**2-(zt-zm)**2,9))**.5+1.4
        bx=lambda n,a_,b_,c_,d_,e_,f_,m,v=.1: box(n,a_,b_,yt(c_),yt(d_),e_,f_,m,v)
        for s1 in (-1,1):
            link_("Jack arm",(xc,yc+s1*1.4,zt),(xc,yc+s1*w_,zm),3.4,.9,"blk",.15); link_("Jack arm",(xc,yc+s1*w_,zm),(xc,yc+s1*1.4,zb),2.8,.9,"blk",.15)
            for zz in (zt,zb): pin_("Jack pin",xc-1.9,xc+1.9,yc+s1*1.4,zz,.35,"alu")
            pin_("Jack pivot",xc-2,xc+2,yc+s1*w_,zm,.85,"alu")
        link_("Jack screw",(xc,yc-w_-1.8,zm),(xc,yc+w_+1.8,zm),.7,.7,"alu",.3); so=-1 if yc<48 else 1; link_("Jack hex",(xc,yc+so*(w_+1.6),zm),(xc,yc+so*(w_+3),zm),1.1,1.1,"alu",.15)
        bx("Jack top",xc-2,xc+2,yc-3,yc+3,zt-.2,zt+.9,"blk"); bx("Jack foot",xc-2,xc+2,yc-3,yc+3,zg+.8,zg+2.3,"blk")
        bx("Jack pad rubber",x0+.25,x1-.25,y0+.25,y1-.25,zg,zg+.5,"blk",.12); bx("Jack pad",x0+.1,x1-.1,y0+.05,y1-.05,zg+.5,zg+.85,"grey")
box("Coupler",hx-7,hx+4,45,51,-12,-5,"blk",.8); box("Jack plate",hx-17,hx-10,44.5,51.5,-5.9,-5.2,"blk",.2)
# small round covers in the skirt: a cordless drill or the crank reaches each jack from the side
for q_j,_ in JK: xj=(q_j[0]+q_j[1])/2; sj="curb" if q_j[2]<48 else "road"; panel(sj,xj-1.5,xj+1.5,-11.6,-8.6,"blk",1.5,.1); panel(sj,xj-1.2,xj+1.2,-11.3,-8.9,"grey",1.2,.2)
def tube_(n,z0,z1,r,m,y=48):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=r*IN,radius2=r*IN,depth=(z1-z0)*IN); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); q=bpy.data.objects.new(n,me); sc.collection.objects.link(q); me.materials.append(M[m]); q.location=((hx-13.5)*IN,y*IN,(z0+z1)/2*IN); return q
tube_("Jack",-13,4,1.15,"alu"); TJ=[tube_("Jack leg",-14.6,-9,1,"alu")]      # powered tongue jack. On the road its foot is folded up and back
for n_,b_ in (("Flip foot",(-22.5,-13.4,46.6,49.4,-16.6,-14)),("Flip foot plate",(-22.9,-22.5,45,51,-18.4,-12.4)),("Flip foot edge",(-22.9,-22,45,45.25,-18.4,-12.4)),("Flip foot edge",(-22.9,-22,50.75,51,-18.4,-12.4))): TJ.append(box(n_,hx+b_[0],hx+b_[1],*b_[2:],"blk",.1))
def open_tongue(ground=None):
    """Tongue jack down: the inner tube comes out, the flip foot swings under it and locks, and its plate stands on the ground."""
    x=hx-13.5; zg=max((ground or (lambda x,y:-28))(x+a_,48+b_) for a_ in (-2,0,2) for b_ in (-2.5,0,2.5))-.2; [setattr(o,"hide_render",True) for o in TJ]
    tube_("Jack leg",zg+3.2,-9,1,"alu")
    for s1 in (-1,1): box("Flip foot side",x-1.35,x+1.5,*sorted((48+s1*1.15,48+s1*1.4)),zg+.4,zg+9.6,"blk",.06); box("Flip foot edge",x-2.6,x+2.6,*sorted((48+s1*3.3,48+s1*3.05)),zg,zg+.9,"blk",.08)
    box("Flip foot back",x-1.6,x-1.35,46.6,49.4,zg+.4,zg+9.6,"blk",.06); box("Flip foot plate",x-2.6,x+2.6,44.7,51.3,zg,zg+.35,"blk",.1)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=.5*IN,radius2=.5*IN,depth=3.3*IN); me=bpy.data.meshes.new("Flip foot bolt"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("Flip foot bolt",me); sc.collection.objects.link(o); me.materials.append(M["alu"]); o.location=(x*IN,48*IN,(zg+6.8)*IN); o.rotation_euler=(math.pi/2,0,0)
box("Jack head",hx-16.3,hx-10.7,45.6,50.4,3.5,11,"blk",1.1)
cv=[(L+.5,10.5),(L+22,13.5),(L+27,32),(L+27,64),(L+22,82.5),(L+.5,85.5)]      # front cover: the skirt color and the orange line carry on across it
def cvp(x,y,z): t=(z+11)/(31.5-(x-L)*.12); return (x-(x-L)*.25*t,48+(y-48)*(1-.08*t),z)
lv=[lambda x:-11,lambda x:4.4,lambda x:5.3,lambda x:20.5-(x-L)*.12]; v=[cvp(x,y,g(x)) for g in lv for x,y in cv]
cvo=mesh("Front cover",v,[tuple(range(6)),tuple(range(18,24))]+[(6*j+i,6*j+(i+1)%6,6*j+6+(i+1)%6,6*j+6+i) for j in range(3) for i in range(6)],["white","grey","org"],1.0)
for k_,f_ in enumerate(cvo.data.polygons): f_.material_index=1 if k_==0 or 2<=k_<8 else 2 if 8<=k_<14 else 0
def ck(s,u,v,o,open_=0):      # point on the front cover's side, u back to front, v bottom to top, o out from the skin
    bx=L+.5+21.5*u; z=-11+v*(31.5-.12*(bx-L)); X=bx-(bx-L)*.25*v; y=(37.5-3*u)*(1-.08*v)+o
    if open_:
        hu=.94; hx_=L+.5+21.5*hu; hX=hx_-(hx_-L)*.25*v; hy=(37.5-3*hu)*(1-.08*v); a=math.radians(open_); dx,dy=X-hX,y-hy; X,y=hX+dx*math.cos(a)+dy*math.sin(a),hy-dx*math.sin(a)+dy*math.cos(a)
    return (X,48+s*y,z)
class Group(list): pass      # several pieces that open and hide together
def cheek(s,u0,u1,v0,v1,m,off,r=.09,open_=0,th=.6):
    pts=[]
    for cu,cv_,a0 in ((u1-r,v1-r,0),(u0+r,v1-r,90),(u0+r,v0+r,180),(u1-r,v0+r,270)):
        for k in range(7): a=math.radians(a0+k*15); pts.append((cu+r*math.cos(a),cv_+r*math.sin(a)))
    if m=="white" and v1-v0>.5:      # carry the skirt color and the orange line across the door
        def cut(P,z,up):
            o=[]; g=lambda q:(ck(s,*q,0)[2]-z)*(1 if up else -1)
            for a_,b_ in zip(P,P[1:]+P[:1]):
                if g(a_)>=0: o.append(a_)
                if g(a_)*g(b_)<0: t=g(a_)/(g(a_)-g(b_)); o.append((a_[0]+(b_[0]-a_[0])*t,a_[1]+(b_[1]-a_[1])*t))
            return o
        parts=[(cut(pts,5.3,1),"white"),(cut(cut(pts,4.4,1),5.3,0),"org"),(cut(pts,4.4,0),"grey")]; objs=[]
        for P_,m_ in parts: k=len(P_); objs.append(mesh("Service door",[ck(s,u,w,off-th,open_) for u,w in P_]+[ck(s,u,w,off,open_) for u,w in P_],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m_))
        for q in objs[1:]: q.parent=objs[0]
        return Group(objs)
    k=len(pts); v=[ck(s,u,w,off-th,open_) for u,w in pts]+[ck(s,u,w,off,open_) for u,w in pts]
    return mesh("Service door",v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m)
shut=[]; opened=[]
for s in (-1,1):
    cheek(s,.055,.965,.075,.965,"blk",.08); q=cheek(s,.07,.95,.09,.95,"white",.22); l=cheek(s,.10,.17,.60,.68,"blk",.4,.02)
    if s<0: shut+=[*q,l]
    else:
        for i in range(5): cheek(s,.24+i*.12,.29+i*.12,.2,.82,"blk",.75,.015); cheek(s,.265+i*.12,.325+i*.12,.18,.84,"white",1.5,.02)      # hooded slots, open toward the back
def fp(tt,w,o):      # point on the angled road-side corner of the nose, tt across, w up, o out
    z=-11+w*29.2; bx,by=L+22+5*tt,82.5-18.5*tt; return Vector((bx-(bx-L)*.25*w+o*.957,48+(by-48)*(1-.08*w)+o*.29,z))
def flap(t0,t1,w0,w1,o0,o1,m,op=0):
    q=[fp(a,b,o) for o in (o0,o1) for a,b in ((t0,w0),(t1,w0),(t1,w1),(t0,w1))]
    if op:
        from mathutils import Matrix
        a_,b_=fp(t0,w1,0),fp(t1,w1,0); R_=Matrix.Rotation(math.radians(op),3,(b_-a_).normalized()); q=[a_+R_@(v-a_) for v in q]
    return mesh("AC flap",[tuple(v) for v in q],[(0,1,2,3),(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)],m)
flap(.08,.92,.13,.9,-.3,.75,"blk"); acs=[flap(.1,.9,.15,.527,0,.95,"grey"),flap(.1,.9,.527,.558,0,.96,"org"),flap(.1,.9,.558,.88,0,.95,"white"),flap(.44,.56,.19,.225,.9,1.2,"blk")]      # solid on the road
aco=[flap(.1,.9,.15,.88,.7,1.1,"white",68)]+[flap(.12,.88,.18+k*.045,.195+k*.045,.7,1,"alu") for k in range(15)]
opened+=cheek(-1,.07,.94,.09,.95,"white",.55,open_=118)
opened.append(box("Tray",L+2.5,L+16,-8,18,-7,-6,"alu",.2))
M["tank"]=mat("Propane tank",(.8,.8,.78),.35)
for y in (-1.4,11.2):
    for r0,z0,z1,m_ in ((6.2,-5,6,"tank"),(4.2,6,11.5,"tank"),(4.4,-6,-5,"tank")):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=r0*IN,radius2=(r0 if m_!="x" else 0)*IN,depth=(z1-z0)*IN); me=bpy.data.meshes.new("Tank"); bm.to_mesh(me); bm.free(); q=bpy.data.objects.new("Tank",me); sc.collection.objects.link(q); me.materials.append(M[m_]); q.location=((L+9.2)*IN,y*IN,(z0+z1)/2*IN); bv=q.modifiers.new("b","BEVEL"); bv.width=(1.6 if r0>6 else .3)*IN; bv.segments=5; bv.limit_method="ANGLE"; opened.append(q)
if SLD:
    Y0,Y1=P["slide"]["y"]; sl=[]; SX=P["slide"]["x"][0]+80 if PID=="T" else 0; ST_=P["slide"]["top"]
    r0=ring(0); cy=sum(q[1] for q in r0)/12; cz=sum(q[2] for q in r0)/12      # 3 in rain lip: roof and sides run past the back wall
    inn=[(q[0],cy+(q[1]-cy)*.965,cz+(q[2]-cz)*.955) for q in r0]
    v=[(0,q[1],q[2]) for q in r0]+[(-3,q[1],q[2]) for q in r0]+[(0,q[1],q[2]) for q in inn]+[(-3,q[1],q[2]) for q in inn]; f=[]
    for i in range(12):
        j=(i+1)%12
        if i==11: continue        # open at the bottom so water falls out
        f+=[(i,j,12+j,12+i),(24+i,24+j,36+j,36+i),(12+i,12+j,36+j,36+i)]
    mesh("Rain lip",v,f,"white"); face=box("Slide face closed",-2.6,.5,yt(Y0-1.5),yt(Y1+1.5),10.8,ST_+1.2,"white",.8)
    sl.append(box("Slide box",SX-80,2,yt(Y0),yt(Y1),12.5,ST_,"white",.8)); sl.append(box("Slide band",SX-80.3,1.5,yt(Y0-.3),yt(Y1+.3),12.5,15,"org"))
    for y in (Y0-.3,Y1-.4): sl.append(box("Slide window",SX-60,min(SX-26,-13),yt(y),yt(y+.7),30,ST_-7,"glass",.2))
    def rod(p,q,r,m="alu"):
        a_,b_=Vector(p)*IN,Vector(q)*IN; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r*IN,radius2=r*IN,depth=(b_-a_).length); me=bpy.data.meshes.new("Leg"); bm.to_mesh(me); bm.free(); q_=bpy.data.objects.new("Leg",me); sc.collection.objects.link(q_); me.materials.append(M[m]); q_.location=(a_+b_)/2; q_.rotation_euler=(b_-a_).to_track_quat("Z","Y").to_euler(); sl.append(q_)
    for y in (Y0+7,Y1-7):          # hinged telescoping legs with a brace, like a VW van bed slide
        rod((SX-68,y,12.5),(SX-72,y,-8),1.3); rod((SX-71.6,y,-6),(SX-76,y,-27.4),1); rod((SX-48,y,12.5),(SX-70.6,y,-1),.6); sl.append(box("Foot",SX-79,SX-73,yt(y-3),yt(y+3),-28,-27.3,"blk",.2))
else: sl=[]
# wide window in the back (the designer, 2026-12-30): 48 x 18, over the bed; on the slide-outs it rides out with the bed box
def rear_pane(n,x,y0,y1,z0,z1,m,r,d):      # rounded sheet facing back, true inches
    pts=[]
    for cy_,cz_,a0 in ((y1-r,z1-r,0),(y0+r,z1-r,90),(y0+r,z0+r,180),(y1-r,z0+r,270)):
        for k_ in range(9): a_=math.radians(a0+k_*90/8); pts.append((cy_+r*math.cos(a_),cz_+r*math.sin(a_)))
    N_=len(pts); return mesh(n,[(x,yt(y),z) for y,z in pts]+[(x-d,yt(y),z) for y,z in pts],[tuple(range(N_)),tuple(range(N_,2*N_))]+[(i,(i+1)%N_,N_+(i+1)%N_,N_+i) for i in range(N_)],m)
if P.get("rear_window"):
    RW=P["rear_window"]
    def rear_win(x,tag): return [rear_pane(tag+" window frame",x,RW[0]-.8,RW[1]+.8,RW[2]-.8,RW[3]+.8,"blk",2.8,.14),rear_pane(tag+" window",x-.1,*RW,"glass",2.2,.14)]
    if SLD: rear_face=rear_win(-2.55,"Slide face"); sl+=rear_win(SX-80,"Slide back")
    else: rear_win(0,"Rear")

# ---- v13: parts from the designer's walk-around. Positions come from plans/systems.json, so what is drawn is what the clash test checked. True inches (y 4 door side to 92 road side).
SYS=js_.loads((kam_.H.parent/"plans/systems.json").read_text(encoding="utf8"))[P["id"]]; SP=SYS["pipes"]; GQ=lambda n:SB[n]["q"]; W_=lambda x:lerp(P["outline"],x); GP=lambda x,s=1:48+s*W_(x)      # GP: where the skin is
M["steel"]=mat("Chain steel",(.5,.51,.53),.35,1); M["brass"]=mat("Brass",(.72,.52,.2),.3,1); M["gry"]=mat("Gray box",(.2,.21,.22),.5); M["redc"]=mat("Red",(.6,.03,.02),.5); M["plate"]=mat("Plate",(.8,.8,.78),.5)
M["led"]=mat("Light strip",(1,.88,.6),.3,e=6 if GL else 2); M["hose"]=mat("Hose",(.15,.15,.16),.8); M["dgr"]=mat("Dark gray",(.09,.095,.1),.55); M["blu"]=mat("Blue cap",(.04,.16,.55),.4)
def bxT(n,x0,x1,y0,y1,z0,z1,m,bev=0): return box(n,x0,x1,yt(y0),yt(y1),z0,z1,m,bev)
def peg(n,c,ax,r,d,m,seg=32):      # round part, true inches: c is the start (x,y,z), ax "y" or "x", d the length (sign = direction)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r*IN,radius2=r*IN,depth=abs(d)*IN); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m]); o.matrix_world=Matrix.Translation((Vector(c)+Vector({"y":(0,d/2,0),"x":(d/2,0,0)}[ax]))*IN)@Matrix.Rotation(math.pi/2,4,"X" if ax=="y" else "Y"); return o
def made(f,*a):
    old=set(sc.objects); f(*a); return [o for o in sc.objects if o not in old]
def hdoor(s,x0,x1,z0,z1,r=1.6): panel(s,x0-.4,x1+.4,z0-.4,z1+.4,"blk",r+.3,.12); return panel(s,x0,x1,z0,z1,"white",r,.26)
def cord(n,pts,r,m):      # a smooth round cable through the points
    cu=bpy.data.curves.new(n,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r*IN; cu.bevel_resolution=3; cu.use_fill_caps=True; sp_=cu.splines.new("NURBS"); sp_.points.add(len(pts)-1)
    for p_,c_ in zip(sp_.points,pts): p_.co=(c_[0]*IN,c_[1]*IN,c_[2]*IN,1)
    sp_.order_u=min(4,len(pts)); sp_.use_endpoint_u=True; o=bpy.data.objects.new(n,cu); sc.collection.objects.link(o); cu.materials.append(M[m]); return o
def chain(pts,sp=.95):
    k=0
    for a_,b_ in zip(pts,pts[1:]):
        d=Vector(b_)-Vector(a_); m=max(1,int(d.length/sp)); u=d.normalized()
        for i in range(m):
            k+=1; c=Vector(a_)+d*(i+.5)/m; w_,t_=((.85,.27) if k%2 else (.27,.85)); link_("Chain link",tuple(c-u*.75),tuple(c+u*.75),w_,t_,"steel",.1)
# road side. One flush door for fresh water fill and city water, the water heater's own vented door, rinse, plug cap, internet box
q=GQ("Water heater"); xc=(q[0]+q[1])/2; zc=(q[4]+q[5])/2; hdoor("road",xc-7.5,xc+7.5,zc-7.5,zc+7.5,2.2)
for k in range(8): z=zc-6.2+k*1.55; panel("road",xc-5.8,xc+5.8,z,z+.6,"blk",.2,.34)
# car charger door: same corner radius, outline and top edge (28.6) as the heater door
hdoor("road",g0_+9.4,g0_+19.6,16.9,28.6,2.2)
xr=GQ("Black rinse fitting"); xr=(xr[0]+xr[1])/2; ws=GP(xr); peg("Rinse plate",(xr,ws-.1,-12),"y",2.1,.3,"blk"); peg("Rinse cap",(xr,ws+.2,-12),"y",1.35,.7,"gry"); peg("Sewer outlet cap",(xr-6.5,ws-.9,-15.5),"y",1.5,.9,"blk"); peg("Sewer outlet ring",(xr-6.5,ws-.2,-15.5),"y",1.85,.2,"gry")
# fridge (propane): louvered intake door low in the wall behind it, same 15 x 15 size, corners and top edge as the heater door; low roof vent straight above
q=GQ("Fridge intake vent box"); xf_=(q[0]+q[1])/2; zf_=(q[4]+q[5])/2; sf_="road" if q[2]>48 else "curb"; hdoor(sf_,xf_-7.5,xf_+7.5,zf_-7.5,zf_+7.5,2.2)
for k in range(8): z=zf_-6.2+k*1.55; panel(sf_,xf_-5.8,xf_+5.8,z,z+.6,"blk",.2,.34)
q=GQ("Fridge roof flue"); xr_=(q[0]+q[1])/2; yr_=(q[2]+q[3])/2; rz_=top(xr_)
bxT("Fridge roof vent",xr_-3.6,xr_+3.6,yr_-3.0,yr_+3.0,rz_-.1,rz_+3.0,"white",.7); bxT("Fridge roof vent slot",xr_-2.6,xr_+2.6,yr_-3.15,yr_-2.9,rz_+.6,rz_+2.2,"blk",.1); bxT("Fridge roof vent slot",xr_-2.6,xr_+2.6,yr_+2.9,yr_+3.15,rz_+.6,rz_+2.2,"blk",.1)
# furnace: two round screened openings on one small plate, fresh air in below, exhaust above; the screens keep wasps out
fq=SP["Furnace air in and exhaust"]["p"][-1]; fs_="road" if fq[1]>48 else "curb"; panel(fs_,fq[0]-2.1,fq[0]+2.1,.9,9.1,"alu",.5,.3)
for z_ in (3.05,6.95):
    panel(fs_,fq[0]-1.55,fq[0]+1.55,z_-1.55,z_+1.55,"alu",1.54,.95); panel(fs_,fq[0]-1.25,fq[0]+1.25,z_-1.25,z_+1.25,"blk",1.24,1)
    for k in range(-2,3): e_=math.sqrt(1.25**2-(k*.45)**2); panel(fs_,fq[0]-e_,fq[0]+e_,z_+k*.45-.05,z_+k*.45+.05,"alu",.04,1.04); panel(fs_,fq[0]+k*.45-.05,fq[0]+k*.45+.05,z_-e_,z_+e_,"alu",.04,1.04)
# the hookup row: four identical round flush caps on one level line, 6 in apart, plain labels below
M["lab"]=mat("Label",(.03,.03,.035),.6)
def label(t,x,z,sz=1.15):
    cu=bpy.data.curves.new("Label "+t,"FONT"); cu.body=t; cu.size=sz*IN; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=.01*IN; o=bpy.data.objects.new("Label "+t,cu); sc.collection.objects.link(o); cu.materials.append(M["lab"])
    o.location=(x*IN,(GP(x)+.3)*IN,z*IN); o.rotation_euler=(math.pi/2,0,math.pi); return o
for nm_,tx_ in (("Fill","FILL"),("City","CITY"),("Internet","NET"),("50 amp","50A")):
    q=GQ(nm_+" cap box"); xc_=(q[0]+q[1])/2; zc_=(q[4]+q[5])/2; ws=GP(xc_)
    peg("Cap collar",(xc_,ws-.1,zc_),"y",2.15,.55,"gry"); peg("Cap",(xc_,ws+.15,zc_),"y",1.8,.5,"blk"); peg("Cap tab",(xc_,ws+.5,zc_+1.0),"y",.45,.3,"gry",16); label(tx_,xc_,zc_+3.9)
# door side: shower door, grab handle
q=GQ("Outside shower box"); hdoor("curb",q[0]-1,q[1]+1,q[4]-.5,q[5]+.5,1.8); panel("curb",q[1]-1.8,q[1]+.2,q[4]+3,q[4]+5,"blk",.5,.45)
q=GQ("Outside plug box"); hdoor("curb",q[0],q[1],q[4],q[5],1); panel("curb",(q[0]+q[1])/2-.8,(q[0]+q[1])/2+.8,q[4]+.5,q[4]+1.1,"blk",.29,.32)      # outlet door, flush
q=GQ("Grab handle recess"); xh=q[1]-.9 if DF else q[0]+.9; fs=-1 if DF else 1; fx=lambda a,b:tuple(sorted((xh+fs*a,xh+fs*b))); yw=48-W_(xh); panel("curb",q[0],q[1],q[4],q[5],"blk",1.0,.1)      # slot (a real recess is .8 deep; here a black plate .1 proud)
for z0 in (15.8,40.5): bxT("Handle hinge",xh-.5,xh+.5,yw-.18,yw+.5,z0,z0+1.7,"dgr",.2)
def grab_fold():
    bxT("Handle bar, folded",*fx(1.7,2.7),yw-.14,yw+.6,16,42,"alu",.25)
    for z0 in (16,40.7): bxT("Handle arm, folded",*fx(-.4,2.2),yw-.14,yw+.4,z0,z0+1.3,"alu",.15)
    bxT("Handle latch",*fx(1.85,2.55),yw-.2,yw+.3,42.2,43.4,"blk",.2)
GH=made(grab_fold)
def open_grab():      # the handle swung out 2 1/4 in from the wall, for camp scenes
    M["steplight"]=M.get("steplight") or mat("Step light",(1,.74,.42),.4,e=5); bxT("Handle light",xh-.12,xh+.12,yw-.06,yw+.1,18,40,"steplight",.02)      # a thin line in the recess, behind the bar
    [setattr(o,"hide_render",True) for o in GH]
    bxT("Handle bar, open",xh-.5,xh+.5,yw-3,yw-2.25,16,42,"alu",.25)
    for z0 in (16,40.8): bxT("Handle arm, open",xh-.4,xh+.4,yw-2.25,yw,z0,z0+1.2,"alu",.15)
    bxT("Handle latch",xh-.35,xh+.35,yw-2.5,yw-1.8,42.1,43.3,"blk",.2)
# the awning's light strip, its full length
box("Awning light",aw0,aw1,.5,2.9,az0-.12,az0,"led",.03)
# sewer hose door: road side on the slide-outs, door side on the fixed bed
q=GQ("Sewer hose tube"); HC_=(q[0]+q[1])/2; HS="road"; HG=1; HZ1=15.5 if PID in "FR" else 10.5; HX0,HX1=HC_-3.25,HC_+3.25
HD=made(store,HS,HX0,HX1,.8,HZ1)
def open_hose(ang=100):
    [setattr(o,"hide_render",True) for o in HD]; wrap(HS,HX0-.4,HX1+.4,.4,HZ1+.4,"blk",1.9,.12); yw_=GP(HC_,HG)+.26*HG; cz=6.1; hd_=HZ1-.8; hz_=(.8+HZ1)/2
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(6.5*IN,.28*IN,hd_*IN),verts=bm.verts); bmesh.ops.translate(bm,vec=(-3.25*IN,.14*IN*HG,0),verts=bm.verts); me=bpy.data.meshes.new("Hose door open"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("Hose door open",me); sc.collection.objects.link(o); me.materials.append(M["white"])
    o.matrix_world=Matrix.Translation(Vector((HC_+3.25,yw_,hz_))*IN)@Matrix.Rotation(-HG*math.radians(ang),4,"Z"); b_=o.modifiers.new("b","BEVEL"); b_.width=.06*IN; b_.segments=2
    ws=GP(HC_,HG)+.2*HG; peg("Hose box mouth",(HC_,ws,cz),"y",2.95,.5*HG,"blk"); peg("Hose box tube",(HC_,ws+.5*HG,cz),"y",2.5,.05*HG,"dgr")
    for k in range(7): peg("Hose rib",(HC_,ws+(.5+.13*k)*HG,cz),"y",2.25-.3*(k%2),.1*HG,"hose")
    peg("Hose adapter",(HC_,ws+1.4*HG,cz),"y",1.9,.25*HG,"steel"); peg("Hose adapter hole",(HC_,ws+1.65*HG,cz),"y",1.2,.02*HG,"blk")# back: blank plate, small light above it, camera high in the middle
bxT("Plate frame",-.45,0,41.4,54.6,-.3,6.9,"blk",.3); bxT("License plate",-.8,-.45,42,54,.3,6.3,"plate",.2); bxT("Plate light",-1.8,0,44,52,7.2,8.6,"blk",.3); bxT("Plate lens",-1.6,-.2,44.6,51.4,7.05,7.25,"rev")
bxT("Camera body",-1.8,0,46.5,49.5,56.5,59.5,"blk",.5); bxT("Camera visor",-2.1,-1.6,46.3,49.7,59,59.8,"blk",.15); peg("Camera ring",(-1.75,48,57.8),"x",1.1,-.3,"dgr"); peg("Camera lens",(-2.0,48,57.8),"x",.8,-.15,"glass")
# hitch: chains, breakaway switch and cable, 7-pin junction box, cord, plug and holder
for n_ in ("Safety chain, door side","Safety chain, road side"): c_=SP[n_]["p"]; chain(c_); link_("Chain hook",tuple(Vector(c_[-1])-Vector((.2,0,0))),tuple(Vector(c_[-1])+Vector((.2,0,1.3))),.8,.3,"steel",.1); link_("Chain eye",c_[0],tuple(Vector(c_[0])+Vector((0,0,-.5))),.8,.4,"steel",.1)
q=GQ("Breakaway switch"); bxT("Breakaway switch",*q[:4],q[4],q[5],"blk",.3); bxT("Breakaway pin",q[0]+.8,q[1]-.8,(q[2]+q[3])/2-.35,(q[2]+q[3])/2+.35,q[5],q[5]+.7,"redc",.1)
cord("Breakaway cable",SP["Breakaway cable"]["p"],.17,"redc"); q=GQ("Breakaway cable clip"); bxT("Breakaway clip",*q[:4],q[4],q[5],"steel",.3)
q=GQ("7-pin junction box"); bxT("7-pin junction box",*q[:4],q[4],q[5],"gry",.3); cord("7-pin cord",SP["7-pin cord"]["p"],.32,"blk")
q=GQ("Plug holder"); bxT("Plug holder",*q[:4],q[4],q[5],"dgr",.3); bxT("Plug holder flap",q[0]-.2,q[1]+.2,q[2]-.2,q[3]+.2,q[5]-.5,q[5]+.2,"blk",.15); q=GQ("7-pin plug"); bxT("7-pin plug",*q[:4],q[4],q[5],"blk",.35)
# roof: smooth light fiberglass, a few non-slip strips by the fans (same shape as before)
for a,b_,c_,d_,h_ in FAN:
    if b_-a>11: box("Grip strip",a-3.2,a-.4,c_+1,d_-1,RT-.02,RT+.1,"grip",.04)

