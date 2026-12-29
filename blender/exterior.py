"""Outside of the camper, built from plans.json. Run through kam.py, which sets P (the plan), PID (R = fixed bed body, T = slide-out body) and A (options).
Inches: x from the back, y from the door side, z from the floor (the road is at -28)."""
import bpy,bmesh,math
from mathutils import Vector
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
M=dict(white=mat("White",(.84,.85,.84),.28),grey=mat("Charcoal",(.075,.08,.085),.45),org=mat("Orange line",(.75,.2,.03),.4),glass=mat("Dark glass",(.012,.016,.02),.04),blk=mat("Black",(.02,.02,.02),.5),rub=mat("Rubber",(.018,.018,.018),.85),alu=mat("Aluminum",(.6,.61,.62),.35,1),sol=mat("Solar",(.01,.015,.04),.12),red=mat("Tail light",(1,.05,.02),.4,e=3),gr=mat("Ground",(.33,.33,.32),.9),roof=mat("Bed liner",(.6,.61,.6),.95))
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
F_+= [tuple(range(n)),tuple(range((len(xs)-1)*n,len(xs)*n))]; mi+=[0,0]
b=mesh("Body",V,F_,["white","grey","org","roof"])
for f,k in zip(b.data.polygons,mi): f.material_index=k
def panel(side,x0,x1,z0,z1,m,r=3,off=.35,th=.5):
    s=-1 if side=="curb" else 1; pts=[]
    for cx,cz,a0 in ((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for k in range(7): a=math.radians(a0+k*15); pts.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    y=lambda x,o:48+s*(half(x)+o); k=len(pts); v=[(x,y(x,-1),z) for x,z in pts]+[(x,y(x,off),z) for x,z in pts]
    return mesh("Panel",v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m)
def wrap(side,x0,x1,z0,z1,m,r,off):      # like panel, but bends with the body where the nose angles in
    s=-1 if side=="curb" else 1; X=sorted({x0+r*(1-math.cos(math.radians(a))) for a in range(0,91,15)}|{x1-r*(1-math.cos(math.radians(a))) for a in range(0,91,15)}|{x for x in xs if x0+r<x<x1-r}); v=[]; f=[]
    for x in X:
        d=max(x0+r-x,x-x1+r,0); e=r-math.sqrt(max(r*r-d*d,0)); v+=[(x,48+s*(half(x)+o),z) for z,o in ((z0+e,-1),(z0+e,off),(z1-e,off),(z1-e,-1))]
    for i in range(len(X)-1): f+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
    k=4*(len(X)-1); return mesh("Panel",v,f+[(0,1,2,3),(k,k+1,k+2,k+3)],m)
def win(side,x0,x1,z0,z1):
    if any(x0<x<x1 for x in xs): wrap(side,x0-.8,x1+.8,z0-.8,z1+.8,"blk",3.6,.3); wrap(side,x0,x1,z0,z1,"glass",3,.5); return
    panel(side,x0-.8,x1+.8,z0-.8,z1+.8,"blk",3.6,.3); panel(side,x0,x1,z0,z1,"glass",3,.5)
BW=P["bunk_window"]
W={"T":[("curb",36,66,33,53),("road",36,66,33,53),("road",88,108,44,56),("curb",*BW),("road",*BW),("road",179,197,14,26)],"R":[("curb",20,54,33,53),("road",20,54,33,53),("curb",100,143,38,60),("road",91,111,44,56),("curb",*BW),("road",*BW),("road",200,218,14,26)],"F":[("curb",20,54,33,53),("road",20,54,33,53),("curb",143,179,38,60),("road",112,147,44,56),("road",78,92,57,67),("curb",211,231,14,26),("curb",211,231,48,60),("road",211,231,14,26),("road",211,231,48,60)],
   "S":[("curb",20,54,33,53),("road",20,54,33,53),("curb",99,113,57,67),("road",92,127,44,56),("curb",161,181,14,26),("curb",161,181,48,60),("road",161,181,14,26),("road",161,181,48,60)]}[PID]
for w in W: win(*w)
d0,d1=P["door"]; panel("curb",d0-.5,d1+.5,-.5,75.5,"blk",2.5,.3); panel("curb",d0,d1,0,75,"white",2.2,.7); panel("curb",d0+6,d1-6,44,66,"glass",3,1); box("Handle",d1-4,d1-2.5,48-half(d1)-2,48-half(d1),32,40,"blk",.3)
box("Step",d0+2,d1-2,-11,0,-14,-13,"alu",.2)
a,c=P["axles"]
def lathe(n,prof,x,y,side,m,seg=72,ang=360):
    """prof = [(out, radius)] turned around the axle; out is toward the outside of the camper"""
    v=[(x+rr*math.cos(2*math.pi*k/seg),48+(y+side*o-48)/KY,-14+rr*math.sin(2*math.pi*k/seg)) for o,rr in prof for k in range(seg)]; q=len(prof)
    return mesh(n,v,[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(q-1) for k in range(seg)],m)
def wheel(x,y,side):
    t=[lathe("Tire",[(-4,8.2),(-4,12.6),(-3.3,13.7),(-2,14),(2,14),(3.3,13.7),(4,12.6),(4.15,10.5),(3.7,8.2)],x,y,side,"rub"),lathe("Rim",[(3.7,8.3),(3.9,7.9),(2.6,7.3),(-3.5,7.2)],x,y,side,"alu"),lathe("Rim back",[(.2,7.3),(.2,0.05)],x,y,side,"blk"),lathe("Hub",[(2.3,2.3),(2.6,1.9),(2.8,0.05)],x,y,side,"alu")]
    for o in t:
        for f in o.data.polygons: f.use_smooth=True
    for k in range(10):
        an=2*math.pi*k/10+.15; u=(math.cos(an),math.sin(an)); w=(-u[1],u[0]); q=[]
        for rr,hw,o in ((1.6,.75,2.5),(7.5,.55,3.0)):
            for h,oo in ((-hw,o),(hw,o),(hw,o-1.4),(-hw,o-1.4)): q.append((x+u[0]*rr+w[0]*h,48+(y+side*oo-48)/KY,-14+u[1]*rr+w[1]*h))
        t.append(mesh("Spoke",q,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"alu"))
    e=bpy.data.objects.new("Wheel spin",None); sc.collection.objects.link(e); e.location=(x*IN,y*IN,-14*IN)
    for o in t: o.parent=e; o.matrix_parent_inverse=Vector((0,0,0)) and None or e.matrix_world.inverted() if 0 else __import__("mathutils").Matrix.Translation(-e.location)
for s in ("curb","road"):
    panel(s,a-15.2,c+15.2,-17.6,2.6,"blk",3,.3); panel(s,a-14.7,c+14.7,-17.2,2,"grey",2.6,.8)
    for x in (a-11,(a+c)/2,c+11): panel(s,x-1.2,x+1.2,-1.6,.8,"alu",1.1,1.1)
    for x in (a,c):
        wheel(x,48+(-1 if s=="curb" else 1)*40*KY,-1 if s=="curb" else 1)
# roof: three real 200 W panels (Renogy 58.7 x 27.5 x 1.38) 1 in above the roof, two fans, sewer vent caps, stove vent on the road side
RT=top(100)
SOL,FAN,CAP,HV={"T":([(61,88.5,yt(20),yt(78.7)),(89.5,117,yt(20),yt(78.7)),(118,145.5,yt(25.3),yt(84))],[(150,167,yt(38),yt(55),4.1),(127,139,yt(12.3),yt(24.3),3),(150,164,yt(67),yt(81),3)],[(160,yt(28)),(155,yt(61))],119),"R":([(90,148.7,yt(28.4),yt(55.9)),(90,148.7,yt(56.1),yt(83.6)),(61,88.5,yt(20),yt(78.7))],[(152,169,yt(40),yt(57),4.1),(172,186,yt(15),yt(29),3),(172,186,yt(67),yt(81),3)],[(162,yt(24)),(162,yt(72))],121),"S":([(97,155.7,33,60.4),(97,155.7,60.6,88),(67,94.5,8,66.7)],[(99,116,12,29,4.1),(74,91,69,86,5)],[(118.5,30.3),(123.5,30.3)],118),
 "F":([(147,205.7,33,60.4),(147,205.7,60.6,88),(86,144.7,10,37.5)],[(78,95,66,83,4.1),(120,137,60,77,5)],[(98,56),(103,56)],136)}[PID]
def wedge(x,ya,yb,h,ln,m="blk"): mesh("Fairing",[(x,ya,RT),(x,yb,RT),(x,ya,RT+h),(x,yb,RT+h),(x+ln,ya,RT),(x+ln,yb,RT)],[(0,1,3,2),(2,3,5,4),(0,2,4),(1,3,5),(0,1,5,4)],m)
for a,b_,c_,d_ in SOL:
    box("Solar frame",a,b_,c_,d_,RT+1,RT+2.38,"alu",.1); box("Solar panel",a+.5,b_-.5,c_+.5,d_-.5,RT+2.2,RT+2.42,"sol"); [box("Cell line",a+.5+(b_-a-1)*k_/10-.05,a+.5+(b_-a-1)*k_/10+.05,c_+.6,d_-.6,RT+2.42,RT+2.44,"alu") for k_ in range(1,10)]
    for x in (a+8,b_-10): box("Solar rail",x,x+1.5,c_+1,d_-1,RT,RT+1,"alu")
wedge(148.8,yt(28.4),yt(83.6),2.3,4) if PID=="R" else wedge(145.6,yt(25.3),yt(84),2.3,4) if PID=="T" else wedge(xs[2]-.2,33,88,2.3,4) if PID=="F" else wedge(155.8,33,88,2.3,4)
if PID=="F": wedge(144.8,10,32.8,2.3,4)
for a,b_,c_,d_,h_ in FAN: box("Roof fan",a,b_,c_,d_,RT,RT+h_,"white",1.3); wedge(b_+.1,c_,d_,h_-1,5,"white")
for x,y in CAP: box("Sewer vent",x-1.7,x+1.7,y-1.7,y+1.7,RT,RT+3,"white",.8)
panel("road",HV,HV+11.5,63,68.2,"white",.6,.9); [panel("road",HV+1,HV+10.5,z,z+.5,"blk",.1,1) for z in (64.2,65.6,67)]
# box awning in a step cut into the roof corner; Fiamma F45s case is 136 x 85 mm, face level with the wall
aw0,aw1=(63,154) if PID=="S" else (62,183) if PID=="R" else (62,162) if PID=="T" else (62,200); az1=top(100)-.4; az0=az1-5.35
box("Awning case",aw0,aw1,.05,3.4,az0,az1,"white",.7); box("Awning bar",aw0+.6,aw1-.6,-.15,.3,az0+.7,az0+2.6,"alu",.15)
for x0,x1 in ((aw0,aw0-3),(aw1,aw1+(2 if PID=="S" else 6))):      # angled end pieces so the wind slides past
    mesh("Awning end",[(x0,.05,az0),(x0,3.4,az0),(x0,.05,az1-.3),(x0,3.4,az1-.3),(x1,.05,az0),(x1,3.4,az0)],[(0,1,3,2),(0,1,5,4),(0,2,4),(1,3,5),(2,3,5,4)],"white")
tl=-3.3 if SLD else 0
# storage doors: front bay both sides, plus under the bed (F) or the sofa corners (S)
def store(side,x0,x1,z0,z1):
    wrap(side,x0-.5,x1+.5,z0-.5,z1+.5,"blk",1.9,.3); wrap(side,x0,x1,z0,z1,"white",1.6,.6)
    if z0<4: panel(side,x0,x1,z0,4.4,"grey",.8,.68); panel(side,x0,x1,4.4,5.3,"org",.1,.7)
    for x in (x0+(x1-x0)*.25,x0+(x1-x0)*.75) if x1-x0>25 else ((x0+x1)/2,): panel(side,x-1.6,x+1.6,z1-3.2,z1-1.8,"blk",.5,.95)
for s_ in ("curb","road"):
    if PID not in "RT": store(s_,NF+.8,L-5,6,30)
    elif s_=="road": store(s_,L-28.5,L-5,6,30)
    else:       # bike door, flat, 32 x 46, with the bottom bunk's window in it
        c0,c1=P["cargo"]; panel(s_,c0-.5,c1+.5,-.5,46.5,"blk",2.4,.3); panel(s_,c0,c1,0,46,"white",2.1,.6); panel(s_,c0,c1,.1,4.4,"grey",.6,.68); panel(s_,c0,c1,4.4,5.3,"org",.1,.7); panel(s_,c0+6,c1-6,15,29,"blk",2.6,.8); panel(s_,c0+6.7,c1-6.7,15.7,28.3,"glass",2.2,1)
        for z_ in (10,36): panel(s_,c0+1.6,c0+3.2,z_,z_+4,"blk",.5,1)
        for z_ in (8,37): panel(s_,c1-1,c1+1.6,z_,z_+4,"alu",.5,.9)
    if PID in "FR": store(s_,10,48,.8,15.5)
PS=P.get("pass")
if PS: [store(q_,*PS,.8,10.5) for q_ in ("curb","road")]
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
PX=(20,50,140,180) if SLD else (22,76,155,200) if PID=="R" else (22,76,165,215)
for x in PX:
    for s_ in (-1,1): y=48+s_*(half(x)-3); box("Glow pod",x-1.5,x+1.5,y-1,y+1,bot(x)-.45,bot(x)+.2,"pod")
for s in (-1,1): box("Tail light",tl-.4,tl+.5,48+s*(39.2 if tl else 37)-(.6 if tl else 1.2),48+s*(39.2 if tl else 37)+(.6 if tl else 1.2),8,48,"red")
mesh("Tongue",[(L-10,20,-10),(L-10,24,-10),(hx-4,49,-10),(hx-4,45,-10),(L-10,20,-6),(L-10,24,-6),(hx-4,49,-6),(hx-4,45,-6)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"alu"); mesh("Tongue2",[(L-10,72,-10),(L-10,76,-10),(hx-4,51,-10),(hx-4,47,-10),(L-10,72,-6),(L-10,76,-6),(hx-4,51,-6),(hx-4,47,-6)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],"alu")
for s in (-1,1):          # weight distribution hitch: bars under the tongue, brackets 30 in behind the ball (Equal-i-zer asks for 27 to 32)
    yb=48+s*10.8; a_,b_=Vector((hx-1,48+s*2.5,-13.5))*IN,Vector((hx-31,yb+s*1.6,-12))*IN; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=.7*IN,radius2=.6*IN,depth=(b_-a_).length); me=bpy.data.meshes.new("Spring bar"); bm.to_mesh(me); bm.free(); q=bpy.data.objects.new("Spring bar",me); sc.collection.objects.link(q); me.materials.append(M["blk"]); q.location=(a_+b_)/2; q.rotation_euler=(b_-a_).to_track_quat("Z","Y").to_euler()
    box("Hitch bracket",hx-31.6,hx-28.4,yb-1.2+s*1.6,yb+1.2+s*1.6,-13,-5,"org",.2)
box("Coupler",hx-7,hx+4,45,51,-12,-5,"blk",.8); box("Jack",hx-15,hx-12,46.5,49.5,-26,12,"blk",.6)
cv=[(L+.5,10.5),(L+22,13.5),(L+27,32),(L+27,64),(L+22,82.5),(L+.5,85.5)]; v=[(x,y,-11) for x,y in cv]+[(x-(x-L)*.25,48+(y-48)*.92,20.5-(x-L)*.12) for x,y in cv]
mesh("Front cover",v,[tuple(range(6)),tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],"white",1.2)
def ck(s,u,v,o,open_=0):      # point on the front cover's side, u back to front, v bottom to top, o out from the skin
    bx=L+.5+21.5*u; z=-11+v*(31.5-.12*(bx-L)); X=bx-(bx-L)*.25*v; y=(37.5-3*u)*(1-.08*v)+o
    if open_:
        hu=.94; hx_=L+.5+21.5*hu; hX=hx_-(hx_-L)*.25*v; hy=(37.5-3*hu)*(1-.08*v); a=math.radians(open_); dx,dy=X-hX,y-hy; X,y=hX+dx*math.cos(a)+dy*math.sin(a),hy-dx*math.sin(a)+dy*math.cos(a)
    return (X,48+s*y,z)
def cheek(s,u0,u1,v0,v1,m,off,r=.09,open_=0,th=.6):
    pts=[]
    for cu,cv_,a0 in ((u1-r,v1-r,0),(u0+r,v1-r,90),(u0+r,v0+r,180),(u1-r,v0+r,270)):
        for k in range(7): a=math.radians(a0+k*15); pts.append((cu+r*math.cos(a),cv_+r*math.sin(a)))
    k=len(pts); v=[ck(s,u,w,off-th,open_) for u,w in pts]+[ck(s,u,w,off,open_) for u,w in pts]
    return mesh("Service door",v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m)
shut=[]; opened=[]
for s in (-1,1):
    cheek(s,.05,.97,.07,.97,"blk",.12); q=cheek(s,.07,.95,.09,.95,"white",.55); l=cheek(s,.10,.17,.48,.56,"alu",.95,.02)
    if s<0: shut+=[q,l]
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
flap(.08,.92,.13,.9,-.3,.75,"blk"); acs=[flap(.1,.9,.15,.88,0,1.05,"white"),flap(.44,.56,.19,.225,1,1.4,"blk")]      # solid on the road
aco=[flap(.1,.9,.15,.88,.7,1.1,"white",68)]+[flap(.12,.88,.18+k*.045,.195+k*.045,.7,1,"alu") for k in range(15)]
opened.append(cheek(-1,.07,.94,.09,.95,"white",.55,open_=118))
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
