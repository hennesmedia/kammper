"""The electric pickup in the towing and charging pictures.  truck.build(x0) works like car.build: hitch ball at x0 (inches), nose toward +x, centered on y=48.
Shaped after the Silverado EV photos the designer sent (2026-12-29), at his request, with no badge and no lettering anywhere. Never add a brand mark.
About 235 in long, 80 wide, 77 tall, 146 between the wheels.  blender -b --factory-startup --python blender/truck.py   makes test pictures."""
import bpy,bmesh,math
from mathutils import Vector,Matrix
IN=.0254; WX=(56,202); TR=17
def lerp(t,x):          # smooth curve through the points
    if x<=t[0][0]: return t[0][1]
    for i,((a,u),(b,v)) in enumerate(zip(t,t[1:])):
        if x<=b:
            s=lambda p,q:(q[1]-p[1])/(q[0]-p[0]); d=s((a,u),(b,v)); l=s(t[i-1],(a,u)) if i else d; r=s((b,v),t[i+2]) if i+2<len(t) else d
            m0=0 if l*d<=0 else 2*l*d/(l+d); m1=0 if r*d<=0 else 2*r*d/(r+d); h=b-a; q=(x-a)/h
            return u*(2*q**3-3*q*q+1)+m0*h*(q**3-2*q*q+q)+v*(3*q*q-2*q**3)+m1*h*(q**3-q*q)
    return t[-1][1]
def chaikin(p,n=3):
    for _ in range(n): p=[p[0]]+[tuple(a[k]*(1-f)+b[k]*f for k in range(len(a))) for a,b in zip(p,p[1:]) for f in (.25,.75)]+[p[-1]]
    return p
def build(ball,y0=48,paint=(.01,.075,.32),lights=False):
    sc=bpy.context.scene; new=[]; x0=ball+7; W=Matrix.Scale(IN,4)@Matrix.Translation((x0,y0,-28))
    def mat(n,c,r,m=0,e=0,coat=0):
        q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value=(*c,1); b["Roughness"].default_value=r; b["Metallic"].default_value=m; b["Coat Weight"].default_value=coat; b["Coat Roughness"].default_value=.03
        if e: b["Emission Color"].default_value=(*c,1); b["Emission Strength"].default_value=e
        return q
    PA,GL,BK,RB,AL=mat("Car paint",paint,.32,.6,0,1),mat("Car glass",(.008,.01,.012),.02),mat("Car trim",(.016,.016,.018),.55),mat("Car tire",(.016,.016,.016),.85),mat("Car rim",(.2,.2,.21),.3,.9)
    GL.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.22      # darker glass: less flat sky in the windshield
    RL,WL=mat("Car tail light",(1,.02,.01),.3,0,5 if lights else 1.2),mat("Car headlight",(1,.97,.9),.2,0,8 if lights else 3); BG=mat('Car gloss black',(.008,.008,.009),.12,0,0,1); MS=(PA,GL,BK,RB,AL,BG)
    def obj(n,v,f,mi=None,smooth=True,m=W,mats=MS):
        me=bpy.data.meshes.new(n); me.from_pydata([tuple(m@Vector(p)) for p in v],[],f); [me.materials.append(q) for q in mats]
        b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
        for i,p in enumerate(me.polygons): p.material_index=mi[i] if mi else 0; p.use_smooth=smooth
        o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); new.append(o); return o
    # body: slices from the back bumper to the nose
    Z0=[(0,25),(6,21),(24,18),(206,18),(224,18.5),(235,22)]; HW=[(0,37),(2,38.4),(8,39.4),(24,39.8),(206,39.8),(219,39.2),(227,37.4),(232,34.6),(235,30.5)]; ZT=[(0,56.6),(3,57.4),(84,57),(150,55.6),(184,54),(206,52.4),(222,50.2),(231,47.6),(234,45.2),(235,43)]
    xs=[0,.4,1,2,3.5,5.5]+[8+i*2.5 for i in range(83)]+[215,217,219,221,223,225,226.5,228,229.5,231,232,233,234,234.6,235]; V=[];F=[];mi=[]
    for x in xs:
        a,h,t=lerp(Z0,x),lerp(HW,x),lerp(ZT,x); g=t-a; half=chaikin([(0,a),(h-7,a),(h-1.2,a+4),(h+.5,a+g*.26),(h-1.1,a+g*.4),(h+.1,a+g*.68),(h-.9,t-7),(h-1.7,t-1.2),(h-5,t),(h*.5,t+(.9 if x>184 else .1)),(0,t+(1.2 if x>184 else .1))])
        V+=[(x,y,z) for y,z in half]+[(x,-y,z) for y,z in half[1:-1][::-1]]
    m=len(V)//len(xs)
    for i in range(len(xs)-1):
        for j in range(m):
            q=(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j); F.append(q); c=[sum(V[k][d] for k in q)/4 for d in range(3)]; mi.append(2 if c[2]<24.5 or (c[2]<33 and (c[0]<34 or c[0]>223)) else 0)
    n=len(xs)
    def cap(i0):        # close the ends in level strips, so the bumper line carries across
        h=m//2
        for j in range(h):
            a,b=i0+j,i0+j+1; c,d=i0+(m-j)%m,i0+(m-j-1)%m; q=tuple(dict.fromkeys((a,b,d,c)))
            if len(q)>2: F.append(q); mi.append(2 if sum(V[k][2] for k in q)/len(q)<33 else 0)
    cap(0); cap((n-1)*m); body=obj("Car body",V,F,mi)
    def cut(q,ob=body): b=ob.modifiers.new("cut","BOOLEAN"); b.object=q; b.operation="DIFFERENCE"; b.solver="EXACT"; b.material_mode="TRANSFER"; q.hide_render=True; q.display_type="WIRE"
    def box(a,b,mt,r=0,seg=3):
        bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.data.transform(W@Matrix.Translation([(a[i]+b[i])/2 for i in range(3)])@Matrix.Diagonal([b[i]-a[i] for i in range(3)]+[1])); q.data.materials.append(mt); q.name="Car part"; new.append(q)
        if r: k=q.modifiers.new("b","BEVEL"); k.width=r*IN; k.segments=seg; [setattr(p,"use_smooth",True) for p in q.data.polygons]
        return q
    cut(box((4.2,-32.5,35),(84,32.5,75),BK))
    for x in WX:
        for sd in (-1,1):
            sq=lambda t,R,n=2.9:(R*math.copysign(abs(math.cos(t))**(2/n),math.cos(t)),R*math.copysign(abs(math.sin(t))**(2/n),math.sin(t))); K=96; zc=TR+.4
            v=[(x+px,sd*yy,zc+pz) for yy in (28,44) for px,pz in (sq(2*math.pi*k/K,19.6) for k in range(K))]; c=obj("Car arch",v,[tuple(range(K)),tuple(range(K,2*K))]+[(k,(k+1)%K,K+(k+1)%K,K+k) for k in range(K)],[2]*(K+2),False); cut(c)
            v=[];f=[];K=64       # squared dark flare around the wheel
            for i in range(K+1):
                a=math.radians(-6+192*i/K)
                for rr,yy in ((19.3,34),(19.3,40.8),(20,41.2),(22.6,40.9),(23.6,39.6),(23.6,34)): px,pz=sq(a,rr); v.append((x+px,sd*yy,zc+pz))
            for i in range(K): f+=[(i*6+j,i*6+j+1,i*6+j+7,i*6+j+6) for j in range(5)]
            obj("Car flare",v,f+[tuple(range(6)),tuple(range(K*6,K*6+6))],[2]*(5*K+2))
    # cab: rounded rings stacked from the belt line to the roof
    XR=[(54,85),(60,86),(70,88.5),(75.5,91.5),(78,98)]; XF=[(54,197),(60,185),(70,165.5),(75.5,153),(78,141)]; CW=[(54,37.8),(60,36.9),(70,34.4),(75.5,32.2),(78,27)]; zs=[54+i*.75 for i in range(28)]+[75,75.8,76.5,77.1,77.6,77.9,78]; V=[];F=[];mi=[]; ST=24;CR=10;EN=16
    def ring(z):
        a,b,h=lerp(XR,z),lerp(XF,z),lerp(CW,z); r=6.5; p=[]
        p+=[(a+r+(b-r*1.9-a-r)*i/ST,h,"s") for i in range(ST)]; p+=[(b-r*1.9+r*1.9*math.sin(math.pi/2*i/CR),h-r+r*math.cos(math.pi/2*i/CR),"a") for i in range(CR)]
        p+=[(b+1.8*math.sin(math.pi*i/EN)*(1 if z<75 else .5),(h-r)*(1-2*i/EN),"w") for i in range(EN)]; p+=[(b-r*1.9+r*1.9*math.cos(math.pi/2*i/CR),-(h-r)-r*math.sin(math.pi/2*i/CR),"a") for i in range(CR)]
        p+=[(b-r*1.9-(b-r*1.9-a-r)*i/ST,-h,"s") for i in range(ST)]; p+=[(a+r-r*math.sin(math.pi/2*i/CR),-(h-r)-r*math.cos(math.pi/2*i/CR),"c") for i in range(CR)]
        p+=[(a,-(h-r)*(1-2*i/EN),"b") for i in range(EN)]; p+=[(a+r-r*math.cos(math.pi/2*i/CR),h-r+r*math.sin(math.pi/2*i/CR),"c") for i in range(CR)]; return p
    R=[ring(z) for z in zs]; m=len(R[0])
    for z,r in zip(zs,R): V+=[(x,y,z+.9*max(0,(z-75.5)/2.5)**2*(1-(y/33)**2)) for x,y,_ in r]
    for i in range(len(zs)-1):
        for j in range(m):
            F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j)); z=(zs[i]+zs[i+1])/2; k=R[i][j][2]; x=(R[i][j][0]+R[i][(j+1)%m][0])/2; g=5 if z>57.6 or k=='w' else 0
            if k=="w" and 56.5<z<74.6: g=1
            if k=="b" and 58<z<73: g=1
            if k=="s" and 57.2<z<73.4: g=1 if x>100-(73-z)*.2 else 5
            mi.append(g)
    for i in range(0): pass
    top=(len(zs)-1)*m; F.append(tuple(range(top,top+m))); mi.append(1); cab=obj("Car cab",V,F,mi)
    # the sails: body color kicks up behind the back door, gloss black runs from the roof down to the bed rail
    def slab(poly,mt,o0,o1):
        k=len(poly); cw=lambda z:lerp(CW,max(54,min(z,77))); v=[(x,sd*(cw(z)+o),z) for o in (o0,o1) for x,z in poly]; q=obj("Car sail",v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],[mt]*(k+2),False); b=q.modifiers.new("b","BEVEL"); b.width=.35*IN; b.segments=3
    for sd in (-1,1):
        slab([(99.5,55.5),(97,66),(94.5,67.6),(90.5,67.2),(66,57.2),(66,55.5)],0,-3.2,.55)
        slab([(100,76.3),(93,76),(60.5,57.9),(58,56.6),(68,56.6),(91.5,66.6),(97.5,67),(101,72)],5,-3.4,.3)
    dg=bpy.context.evaluated_depsgraph_get(); dg.update()
    EV=[o.evaluated_get(dg) for o in (body,cab)]
    def ribbon(pts,wd,mt,off=.12,axis=(1,0,0),up=(0,0,1),thick=.1,on=None):
        d=Vector(axis); u=Vector(up).normalized(); v=[]; ok=[]
        for p in pts:
            hit=[]
            for s_ in (-1,-.5,0,.5,1):
                q=Vector(p)+u*wd/2*s_; best=None
                for e in (EV if on is None else [EV[on]]):
                    h,l,nn,_=e.ray_cast((W@(q-d*70)),d)
                    if h: l=W.inverted()@l; best=l+nn*off if best is None or (l-q+d*70).length<(best-q+d*70).length else best
                hit.append(best)
            v+=[h or Vector(p) for h in hit]; ok.append(all(hit))
        f=[(5*i+j,5*i+j+1,5*i+j+6,5*i+j+5) for i in range(len(pts)-1) if ok[i] and ok[i+1] for j in range(4)]
        if not f: return
        t=obj("Car line",v,f,mats=(mt,)); so=t.modifiers.new("s","SOLIDIFY"); so.thickness=thick*IN; so.offset=1
    ln=lambda a,b,k=60:[tuple(a[j]+(b[j]-a[j])*i/k for j in range(3)) for i in range(k+1)]
    for sd in (-1,1):
        ax=(0,-sd,0)
        for x,zt in ((98,56),(142.5,55.5),(185,54)): ribbon(ln((x,sd*40,25.5),(x,sd*40,zt-1.4)),.28,BK,.02,ax,(1,0,0),.03,0)
        ribbon(ln((98,sd*40,25.6),(185,sd*40,25.6)),.28,BK,.02,ax,(0,0,1),.03,0)
        ribbon(ln((142.5,sd*36,56.8),(138.5,sd*36,74)),3.6,BG,.06,ax,(1,0,0),.05,1)
        for x in (103,147): ribbon(ln((x,sd*40,49),(x+8.5,sd*40,49),12),1.5,PA,.45,ax,thick=.35,on=0)
        ribbon(ln((100,sd*38,56.5),(188,sd*38,55.2)),.9,BK,.05,ax,thick=.05)
        box((171,sd*37.5-1.2,57),(174,sd*37.5+1.2,59.2),BK); mr=box((169.5,min(sd*39.5,sd*47.5),57),(174.5,max(sd*39.5,sd*47.5),64.6),BK,1.8,5)
        box((82,min(sd*35,sd*43),14.6),(176,max(sd*35,sd*43),17.2),BK,.9)
        # tail light: a long point along the side at the top, then down the corner and onto the tailgate edge
        ribbon(ln((2.2,sd*40,52.4),(15,sd*40,53.1)),2.0,RL,.12,ax,thick=.2,on=0); ribbon(ln((2.5,sd*40,37.5),(3,sd*40,52.4)),4.4,RL,.12,ax,(1,0,0),.2,0)
        ribbon(ln((0,sd*35.8,37.4),(0,sd*35.8,53)),2.6,RL,.2,(1,0,0),(0,1,0),.25,0)
        # front: slim headlight strip that wraps the corner, black lamp pod with its light lower down
        ribbon(ln((235,sd*17,44),(235,sd*34,44.3)),1.7,WL,.12,(-1,0,0),thick=.2,on=0); ribbon(ln((221,sd*40,44.9),(231,sd*40,44.3)),1.3,WL,.12,ax,thick=.2,on=0)
        ribbon(ln((235,sd*31.6,32.6),(235,sd*31.6,40)),5.4,BG,.12,(-1,0,0),(0,1,0),.15,0); ribbon(ln((235,sd*31.6,34.4),(235,sd*31.6,38.6)),2.6,WL,.3,(-1,0,0),(0,1,0),.15,0)
        ribbon(ln((235,sd*21,22.6),(235,sd*29,31.6)),2.2,AL,.15,(-1,0,0),(0,1,0),.3,0)
    ribbon(ln((235,-34,46),(235,34,46)),1.3,BG,.08,(-1,0,0),thick=.08,on=0); ribbon(ln((235,-17,44.4),(235,17,44.4)),.8,WL,.12,(-1,0,0),thick=.15,on=0)
    ribbon(ln((235,-21,29.6),(235,21,29.6)),5,RB,.1,(-1,0,0),thick=.05,on=0); ribbon(ln((235,-21,23.4),(235,21,23.4)),1.8,AL,.15,(-1,0,0),thick=.3,on=0)
    for z in (34.2,): ribbon(ln((0,-32.4,z),(0,32.4,z)),.3,BK,.02,thick=.03,on=0)
    for y in (-32.4,32.4): ribbon(ln((0,y,34.2),(0,y,54)),.3,BK,.02,(1,0,0),(0,1,0),.03,0)
    ribbon(ln((0,-33,56),(0,33,56)),1.6,BK,.05,thick=.06,on=0); ribbon(ln((0,-16,28.6),(0,16,28.6)),4.4,RB,.1,thick=.05,on=0)
    for y in (-26,-16,-6,6,16,26): box((5,y-.6,35),(82,y+.6,35.7),RB)
    box((-9,-1.4,16),(24,1.4,19),BK); box((14,-26,14),(218,26,20),BK)
    spin=[]
    def lathe(prof,mt,par,side,seg=96):
        v=[(rr*math.cos(2*math.pi*k/seg)*IN,side*w*IN,rr*math.sin(2*math.pi*k/seg)*IN) for w,rr in prof for k in range(seg)]; f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(len(prof)-1) for k in range(seg)]
        t=obj("Car wheel",v,f,mats=(mt,),m=Matrix()); t.parent=par
    for x in WX:
        for sd in (-1,1):
            e=bpy.data.objects.new("Car spin",None); sc.collection.objects.link(e); e.location=Vector((x0+x,y0+sd*34.4,-28+TR))*IN; spin.append(e); new.append(e)
            lathe([(-5,12),(-5.4,14.4),(-4.7,16.4),(-2.8,TR),(3.2,TR),(4.9,16.4),(5.5,14.4),(5.2,12.2)],RB,e,sd); lathe([(5.1,12.3),(5.3,11.9),(4,11.4),(-4.5,11.2)],AL,e,sd); lathe([(.6,11.4),(.6,.02)],BK,e,sd); lathe([(3.9,3),(4.3,2.5),(4.3,.02)],BK,e,sd)
            for k in range(12):
                a=2*math.pi*(k//2)/6+(.19 if k%2 else -.19); v=[]
                for rr,hw,yy in ((2,.75,4),(7,.8,4.3),(11.8,1.05,4.7)):
                    for h,d in ((-hw,0),(hw,0),(hw,-2),(-hw,-2)): v.append(((rr*math.cos(a)-h*math.sin(a))*IN,sd*(yy+d)*IN,(rr*math.sin(a)+h*math.cos(a))*IN))
                t=obj("Car wheel",v,[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in (0,4) for j in range(4)],smooth=False,mats=(AL,),m=Matrix()); t.parent=e; b=t.modifiers.new("b","BEVEL"); b.width=.25*IN; b.segments=2
    par=bpy.data.objects.new("Car size",None); sc.collection.objects.link(par); par.location=Vector((ball,y0,-28))*IN; bpy.context.view_layer.update()
    for q in new:
        if q.parent is None: q.parent=par; q.matrix_parent_inverse=Matrix.Translation(-par.location)
    return dict(new=new,spin=spin,body=body)
if __name__=="__main__":
    import sys,os; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); import kam; sc=kam.clear(); build(0,lights=True); T=os.environ["TEMP"]
    w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load("S:/kammper-work/hdri/golden_gate_hills_8k.hdr"); w.node_tree.links.new(e.outputs[0],w.node_tree.nodes["Background"].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-28*IN)); q=bpy.data.materials.new("g"); q.use_nodes=True; q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.2,.2,.2,1); bpy.context.object.data.materials.append(q)
    cd=bpy.data.cameras.new("c"); cd.lens=45; cm=bpy.data.objects.new("c",cd); sc.collection.objects.link(cm); sc.camera=cm; kam.gpu(64,1100,620)
    for i,p in enumerate(((-190,-170,60),(470,-190,30),(120,-400,24),(-110,-140,190))): cm.location=Vector(p)*IN; cm.rotation_euler=(Vector((122,48,8))*IN-cm.location).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"{T}/truck{i}.png"; bpy.ops.render.render(write_still=True)
