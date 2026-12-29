"""Drawing sheets from plans.json and systems.json: one PDF set (17 x 11 in) and one full-size DXF (inches, 1:1, layered) per model.
python make_drawings.py   (needs ezdxf, reportlab)"""
import json,math
from pathlib import Path
import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
H=Path(__file__).resolve().parent; PL=json.loads((H.parent/"plans/plans.json").read_text())["plans"]; SY=json.loads((H.parent/"plans/systems.json").read_text())
LAY=dict(BODY=("#111111",1.1,7),OPENINGS=("#111111",.6,7),FURNITURE=("#6b6b6b",.5,8),FRAME=("#3c4a57",.8,5),TIRES=("#333333",.8,8),FRESH=("#1457d9",1.2,5),HOT=("#d02a1e",1.2,1),GRAY=("#7a7f86",1.4,9),BLACK=("#111111",1.6,7),GAS=("#c79200",1.2,2),ELEC=("#e0660b",1.1,30),AC=("#148a9c",1.2,4),HEAT=("#a8382a",1.2,12),DIM=("#8a8a8a",.35,3),TEXT=("#222222",.4,7))
G2=dict(fresh="FRESH",hot="HOT",gray="GRAY",black="BLACK",gas="GAS",elec="ELEC",ac="AC",heat="HEAT",drain="AC",frame="FRAME",axle="FRAME",jack="FRAME",tire="TIRES",well="TIRES",rail="FRAME")
lerp=lambda t,x:t[0][1] if x<=t[0][0] else next((u+(v-u)*(x-a)/(b-a) for (a,u),(b,v) in zip(t,t[1:]) if x<=b),t[-1][1])
def ft(v):
    a=int(v//12); i=round((v-a*12)*4)/4
    if i==12: a+=1; i=0
    s=f"{int(i)}"+{0:"",.25:" 1/4",.5:" 1/2",.75:" 3/4"}[i-int(i)]; return f"{a}' {s}\"" if a else f"{s}\""
class View(list):
    key=()
    def poly(s,pts,l="BODY",close=True,fill=None): s.append(("p",pts,l,close,fill))
    def rect(s,x0,x1,y0,y1,l="FURNITURE",fill=None): s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],l,True,fill)
    def circ(s,x,y,r,l): s.append(("c",(x,y),r,l))
    def text(s,x,y,t,h=2.4,a="c",l="TEXT",rot=0): s.append(("t",(x,y),t,h,a,l,rot))
    def dim(s,a,b,o,t=None):      # straight dimension, o = how far off the line it sits
        (x0,y0),(x1,y1)=a,b; v=abs(x1-x0)<.01; d=math.hypot(x1-x0,y1-y0)
        if d<.1: return
        p,q=((x0+o,y0),(x1+o,y1)) if v else ((x0,y0+o),(x1,y1+o)); s.poly([p,q],"DIM",False); s.poly([a,p],"DIM",False); s.poly([b,q],"DIM",False)
        for m in (p,q): s.poly([(m[0]-1,m[1]-1),(m[0]+1,m[1]+1)],"DIM",False)
        s.text((p[0]+q[0])/2-(1.6 if v else 0),(p[1]+q[1])/2+(0 if v else 1.2),t or ft(d),2.6,"c","DIM",90 if v else 0)
def views(p):
    i_=p["id"]; fx=i_=="R"; L=p["length"]; hx=L+p["tongue"]; xs=[a for a,_ in p["outline"]]; half=lambda x:lerp(p["outline"],x); top=lambda x:lerp(p["top"],x)+2.5; bx=p["base_xs"]; bot=lambda x:lerp(list(zip(bx,[-10,-18,-18,-18,-7,3])),x); B=SY[i_]["boxes"]; N=SY[i_]["pipes"]; T=p["wall"]; NM={"bed":"Queen bed 60 x 80, storage under","fridge":"Fridge","bench":"Bench","table":"Table","galley":"Kitchen","tall":"Closet","wc":"Toilet and sink","shower":"Shower","bunks":"Two bunks, 33 x 80","sofa":"Sofa","ubench":"Bench","pass":"Storage under the bed"}; V={}
    if i_=="S": NM["ubench"]="Stool"; NM["wc"]="Wet bath"
    def shell(v,plan=True):
        v.poly([(x,48-half(x)) for x in xs]+[(x,48+half(x)) for x in xs[::-1]]); v.poly([(x,48-half(x)+T) for x in xs if x<=p["nose_from"]]+[(x,48+half(x)-T) for x in xs[::-1] if x<=p["nose_from"]],"BODY")
        v.poly([(L,13.6),(L+22,16.4),(L+27,33.3),(L+27,62.7),(L+22,79.6),(L,82.4)],"BODY",False)
        for s in (-1,1): v.poly([(L-10,48+s*26),(hx-4,48+s)],"FRAME",False)
        v.rect(hx-7,hx+4,45,51,"FRAME")
    v=View(); shell(v)
    if not fx: X0,X1=p["slide"]["x"]; Y0,Y1=p["slide"]["y"]; v.rect(X0,X1,Y0,Y1,"BODY"); v.rect(X0+1.5,X0+81.5,Y0+1.5,Y1-1.5,"FURNITURE","#eef2f5"); v.text(-20,48,"Queen bed 60 x 80, slides out 53 in",2.8)
    for k in p["items"]:
        x0,x1=k["x"]; y0,y1=k["y"]
        if k["k"]=="pass": continue
        fl="#eef2f5" if k["k"] in ("bed","bunks","sofa","bench","ubench") else "#faf7f1"; q=[x0]+[x for x in xs if x0<x<x1]+[x1]; v.poly([(x,max(y0,48-half(x)+T)) for x in q]+[(x,min(y1,48+half(x)-T)) for x in q[::-1]],"FURNITURE",True,fl); w=x1-x0; t=NM.get(k["k"],k["k"])
        if w<16 or (k["k"]=="bunks"): v.text((x0+x1)/2,(y0+y1)/2,t,2.3,rot=90)
        else:
            v.text((x0+x1)/2,(y0+y1)/2+.5,t,2.3); v.text((x0+x1)/2,(y0+y1)/2-3,f"{w:g} x {y1-y0:g}",2)
    y=48-half(p["door"][0]); v.rect(*p["door"],y-.6,y+T+.3,"OPENINGS","#ffffff"); v.text(sum(p["door"])/2,y-4,"Door 24 x 75",2.4); y=48-half(p["cargo"][0]); v.rect(*p["cargo"],y-.6,y+T+.3,"OPENINGS","#ffffff"); v.text(sum(p["cargo"])/2,y-4,"Bike door 32 x 46",2.4)
    v.dim((0,92),(L,92),16); v.dim((0 if fx else X0,92),(hx+4,92),24); 
    if not fx: v.dim((X0,92),(0,92),16)
    v.dim((hx+4,4),(hx+4,92),8); br=sorted({0,L}|{q for k in p["items"] if k["y"][0]>48 for q in k["x"]}); 
    for a,b in zip(br,br[1:]):
        if b-a>5: v.dim((a,92),(b,92),7)
    br=sorted({0,L}|{q for k in p["items"] if k["y"][1]<60 for q in k["x"]}|set(p["door"])); 
    for a,b in zip(br,br[1:]):
        if b-a>5: v.dim((a,4),(b,4),-12)
    V["Floor plan"]=(v,"Door side is at the bottom. Hitch is on the right.")
    def side(sd):
        v=View(); m=(lambda x:x) if sd=="curb" else (lambda x:L-x)
        P=lambda pts:[(m(x),z) for x,z in pts]
        v.poly(P([(x,top(x)) for x in xs]+[(x,bot(x)) for x in bx[::-1]])); v.poly(P([(0,4.4),(L,4.4)]),"BODY",False); v.poly(P([(x,top(x)-lerp(list(zip(bx,[8,6,6,6,9,10])),x)) for x in xs]),"OPENINGS",False)
        v.poly(P([(L,-11),(L+27,-11),(L+20,17.5),(L,20.5)]),"BODY"); v.poly(P([(L-6,-10),(hx+4,-10),(hx+4,-6),(L-6,-6)]),"FRAME"); v.poly(P([(-60,-28),(hx+20,-28)]),"DIM",False)
        def r(a,b,c,d,l="OPENINGS",f=None): v.poly(P([(a,c),(b,c),(b,d),(a,d)]),l,True,f)
        for a in p["axles"]: v.circ(m(a),-14,14,"TIRES"); v.circ(m(a),-14,7.5,"TIRES")
        r(p["axles"][0]-14.7,p["axles"][1]+14.7,-17.2,2,"BODY")
        bw=p["bunk_window"]; W=([("curb",20,54,33,53),("road",20,54,33,53),("curb",100,143,38,60),("road",91,111,44,56),("road",200,218,14,26)] if fx else [("curb",36,66,33,53),("road",36,66,33,53),("road",88,108,44,56),("road",179,197,14,26)])+[("curb",*bw),("road",*bw)]
        for s,a,b,c,d in W:
            if s==sd: r(a,b,c,d,f="#dfe7ec"); v.text(m((a+b)/2),(c+d)/2-1,f"{b-a:g} x {d-c:g}",2.4)
        if sd=="curb": r(*p["door"],0,75); r(*p["cargo"],0,46); v.text(m(sum(p["door"])/2),30,"24 x 75",2.4); v.text(m(sum(p["cargo"])/2),8,"32 x 46",2.4)
        if not fx: q=p["slide"]; r(q["x"][0],0,12.5,q["top"],"BODY"); r(-39,-13,30,47,f="#dfe7ec"); v.poly(P([(q["x"][0]+12,12.5),(q["x"][0]+4,-28)]),"FRAME",False)
        z=max(top(x) for x in xs); X=-66 if sd=="curb" else m(-66); e=1 if sd=="curb" else -1; v.dim((X,-28),(X,z),-8*e); v.dim((X,-28),(X,0),0); v.dim((m(0),-28),(m(p["axles"][0]),-28),-8); v.dim((m(p["axles"][0]),-28),(m(p["axles"][1]),-28),-8); v.dim((m(p["axles"][1]),-28),(m(hx),-28),-8); v.dim((m(0),z),(m(L),z),8)
        return v
    V["Door side"]=(side("curb"),"Tempered glass everywhere. No front window."); V["Road side"]=(side("road"),"Hitch is on the left.")
    v=View()
    def ring(x): h,b,t,c=half(x),bot(x),top(x),lerp(list(zip(bx,[8,6,6,6,9,10])),x); s=[(h-1.5,b),(h,min(b+3,4)),(h,t-c),(h-c*1.3,t)]; return [(48-y,z) for y,z in s]+[(48+y,z) for y,z in s[::-1]]
    for x in xs: v.poly(ring(x),"BODY" if x in (100,) or x==xs[1] else "OPENINGS")
    v.dim((4,-28),(92,-28),-8); v.dim((100,-28),(100,80),8); v.dim((100,-28),(100,-18),16); v.rect(7.3,15.3,-28,0,"TIRES"); v.rect(80.7,88.7,-28,0,"TIRES"); v.text(48,30,"Every outline ring, back to front, drawn over each other",2.4); 
    if not fx: v.rect(*p["slide"]["y"],12.5,p["slide"]["top"],"FURNITURE")
    V["End view"]=(v,"Seen from the back.")
    def sysv(gs,lab=True,sidev=False):
        v=View(); c=(lambda q:(q[0],q[2])) if sidev else (lambda q:(q[0],q[1])); 
        if sidev: v.poly([(x,top(x)) for x in xs]+[(x,bot(x)) for x in bx[::-1]],"OPENINGS"); v.poly([(0,0),(L,0)],"OPENINGS",False)
        else: shell(v)
        for n,q in B.items():
            if q["g"] in gs:
                x0,x1,y0,y1,z0,z1=q["q"]; a,b=(z0,z1) if sidev else (y0,y1); v.rect(x0,x1,a,b,G2.get(q["g"],"FURNITURE"))
                if lab and not sidev and x1-x0>9 and "Cross" not in n and "Axle arm" not in n: v.text((x0+x1)/2,(a+b)/2-1,n,1.9 if x1-x0<24 else 2.3)
        v.key=[]
        for n,q in N.items():
            if q["g"] in gs:
                pts=[c(k) for k in q["p"]]; v.poly(pts,G2.get(q["g"],"FURNITURE"),False)
                if lab and not sidev: a,b=max(zip(pts,pts[1:]),key=lambda e:math.dist(*e)); v.key.append((f"{len(v.key)+1}  {n}",G2.get(q["g"],"TEXT"))); v.text((a[0]+b[0])/2,(a[1]+b[1])/2-.7,str(len(v.key)),2.3,l=G2.get(q["g"],"TEXT"))
        return v
    f=sysv({"frame","axle","tire","jack","rail"}); f.dim((0,92),(p["axles"][0],92),8); f.dim((p["axles"][0],92),(p["axles"][1],92),8); f.dim((p["axles"][1],92),(hx,92),8); f.dim((0,20),(0,76),-8); V["Frame, axles, jacks and slide rails"]=(f,"6 x 4 x 1/4 aluminum tube, 6061-T6, as a starting point. An engineer must size the frame and welds.")
    V["Water and drains, from above"]=(sysv({"fresh","hot","gray","black","bath","steel"}),"Blue cold, red hot (1/2 in PEX), gray and black drains (PVC). Every drain falls all the way to its tank."); V["Water and drains, from the side"]=(sysv({"fresh","hot","gray","black"},sidev=True),"Heights are from the floor.")
    V["Gas, heat and air conditioning"]=(sysv({"gas","heat","ac","drain","hot"}),"Propane sits in its own sealed bay up front, vented to the outside at the bottom."); V["Electric"]=(sysv({"elec","ac","sol"}),"12 V battery, inverter and charger, breaker panel. Solar comes down from the roof to the panel.")
    return V
def pdf(p,V):
    c=canvas.Canvas(str(H/f"drawings/kammper-{p['key']}.pdf"),pagesize=(17*72,11*72)); c.setTitle("Kammper drawings: "+p["name"]); SH=[("Floor plan",),("Door side","Road side"),("End view","Frame, axles, jacks and slide rails"),("Water and drains, from above",),("Water and drains, from the side",),("Gas, heat and air conditioning","Electric")]
    for k,sh in enumerate(SH):
        W_,H_=17*72,11*72; n=len(sh)
        for j,name in enumerate(sh):
            v,note=V[name]; P=[q for o in v for q in (o[1] if o[0]=="p" else [o[1]])]; x0,x1=min(q[0] for q in P)-6,max(q[0] for q in P)+6; y0,y1=min(q[1] for q in P)-6,max(q[1] for q in P)+6
            bh=(H_-110)/n; by=H_-24-bh*(j+1)+(0 if n==1 else 0)
            s=min((W_-80)/(x1-x0),(bh-44)/(y1-y0)); den=next(d for d in (8,10,12,15,16,18,20,24,30,32,36,40,48,64) if 72/d<=s); s=72/d if (d:=den) else s; ox=W_/2-s*(x0+x1)/2; oy=by+20+(bh-44)/2-s*(y0+y1)/2
            X=lambda q:(ox+s*q[0],oy+s*q[1])
            for o in v:
                if o[0]=="p":
                    _,pts,l,cl,fi=o; col,w,_c=LAY[l]; c.setStrokeColor(HexColor(col)); c.setLineWidth(w); q=c.beginPath(); q.moveTo(*X(pts[0])); [q.lineTo(*X(a)) for a in pts[1:]]; cl and q.close(); 
                    if fi: c.setFillColor(HexColor(fi))
                    c.drawPath(q,stroke=1,fill=1 if fi else 0)
                elif o[0]=="c": c.setStrokeColor(HexColor(LAY[o[3]][0])); c.setLineWidth(.8); c.circle(*X(o[1]),o[2]*s)
            for o in v:
                if o[0]=="t":
                    _,a,t,h,al,l,rot=o; z=max(h*s,4.6); c.saveState(); c.translate(*X(a)); c.rotate(rot); c.setFont("Helvetica",z); w=c.stringWidth(t,"Helvetica",z)
                    c.setFillColor(HexColor("#ffffff")); c.setFillAlpha(.8); c.rect(-w/2-1,-z*.2,w+2,z,stroke=0,fill=1); c.setFillAlpha(1); c.setFillColor(HexColor(LAY[l][0])); c.drawCentredString(0,0,t); c.restoreState()
            kx,ky=40,by+bh-44
            for t,l in v.key:
                c.setFillColor(HexColor(LAY[l][0])); c.setFont("Helvetica-Bold",8); c.drawString(kx,ky,t); ky-=11
                if ky<by+bh-44-11*(12 if n==1 else 7): ky=by+bh-44; kx+=150
            c.setFillColor(HexColor("#111111")); c.setFont("Helvetica-Bold",12); c.drawString(40,by+bh-12,name); c.setFont("Helvetica",8.5); c.drawString(40,by+bh-24,note+f"   Scale 1:{den} at 17 x 11 in.")
        c.setFont("Helvetica-Bold",15); c.drawString(40,44,"Kammper  "+p["name"]); c.setFont("Helvetica",8.5); c.drawString(40,30,"Concept drawing. Not checked by an engineer. Do not build or tow from this without one. All sizes in inches unless marked."); c.drawRightString(W_-40,44,f"Sheet {k+1} of {len(SH)}   2026-12-29"); c.drawRightString(W_-40,30,"Free for personal and noncommercial use. Commercial use needs signed permission. See LICENSE."); c.showPage()
    c.save()
def dxf(p,V):
    d=ezdxf.new("R2010",setup=True); d.units=ezdxf.units.IN; m=d.modelspace(); [d.layers.add(k,color=v[2]) for k,v in LAY.items()]; oy=0
    for name,(v,note) in V.items():
        for o in v:
            if o[0]=="p": m.add_lwpolyline([(x,y+oy) for x,y in o[1]],close=o[3],dxfattribs=dict(layer=o[2]))
            elif o[0]=="c": m.add_circle((o[1][0],o[1][1]+oy),o[2],dxfattribs=dict(layer=o[3]))
            else: m.add_text(o[2],height=o[3],rotation=o[6],dxfattribs=dict(layer=o[5])).set_placement((o[1][0],o[1][1]+oy),align=ezdxf.enums.TextEntityAlignment.CENTER)
        for i,(t,l) in enumerate(v.key): m.add_text(t,height=3,dxfattribs=dict(layer=l)).set_placement((330,oy+90-i*5))
        m.add_text(name,height=6,dxfattribs=dict(layer="TEXT")).set_placement((-60,oy+125)); oy-=190
    e=d.audit().errors; d.saveas(H/f"dxf/kammper-{p['key']}.dxf"); return len(e)
if __name__=="__main__":
    [(H/k).mkdir(exist_ok=True) for k in ("drawings","dxf")]
    for p in PL: V=views(p); pdf(p,V); print(p["name"],len(V),"views, DXF errors",dxf(p,V))
