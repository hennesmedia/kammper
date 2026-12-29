"""Person test: do real people fit? Runs body sizes against every final layout and draws a clearance map per layout.
python -X utf8 tools/person_test.py -> plans/person-test.json and plans/person-test-<id>.png
Body sizes are rounded from the public US Army survey (ANSUR II, 2012), light clothes added. Not a medical or safety certification."""
import json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1]; PL=json.loads((R/"plans/plans.json").read_text())["plans"]
BIG=dict(tall=74.5,shoulder=22.5,depth=12,sit=38.5,hip=17,knee=26.5); KID=dict(tall=50,shoulder=13,depth=7.5,sit=26.5,hip=11,knee=16)
I=lambda t,x:float(np.interp(x,[a for a,_ in t],[b for _,b in t])); s=4; out={}
for p in PL:
    L=p["length"]; it={}; [it.setdefault(i["k"],[]).append(i) for i in p["items"]]; T=[]
    def t(n,have,need,tight,unit="in"): T.append(dict(test=n,have=round(have,1),comfortable=need,minimum=tight,result="good" if have>=need else "tight" if have>=tight else "FAIL"))
    H=np.interp((np.arange(L*s)+.5)/s,*zip(*p["outline"]))[:,None]-p["wall"]; X,Y=np.meshgrid((np.arange(L*s)+.5)/s,(np.arange(96*s)+.5)/s,indexing="ij")
    solid=(abs(Y-48)>H)|(X<2.5)
    for a in p["items"]:
        if a.get("stool"): continue
        solid|=(X>a["x"][0])&(X<a["x"][1])&(Y>a["y"][0])&(Y<a["y"][1])
    # clearance = widest circle that covers each point
    e=np.argwhere(solid&~(np.roll(solid,1,0)&np.roll(solid,-1,0)&np.roll(solid,1,1)&np.roll(solid,-1,1)))/s; fr=np.argwhere(~solid); D=np.zeros(solid.shape)
    for k in range(0,len(fr),1500): f=fr[k:k+1500]; D[f[:,0],f[:,1]]=np.sqrt(((f[:,None]/s-e[None])**2).sum(2).min(1))
    def path(a,b,tol=13):          # widest circle that can travel a to b
        lo=6
        for w in np.arange(8,44,.5):
            ok=D>=w/2; seen=ok&(np.hypot(X-a[0],Y-a[1])<tol)
            while True:
                n=seen.copy(); n[1:]|=seen[:-1]; n[:-1]|=seen[1:]; n[:,1:]|=seen[:,:-1]; n[:,:-1]|=seen[:,1:]; n&=ok
                for _ in range(24): m=n.copy(); m[1:]|=n[:-1]; m[:-1]|=n[1:]; m[:,1:]|=n[:,:-1]; m[:,:-1]|=n[:,1:]; n=m&ok
                if (n==seen).all(): break
                seen=n
            if (seen&(np.hypot(X-b[0],Y-b[1])<tol)).any(): lo=w
            else: break
        return lo
    door=(sum(p["door"])/2,24); W={k:path(door,g) for k,g in p["goals"].items()}
    for k,w in W.items(): t(f"Walk from the door: {k.lower()}",w,22.5,16)
    t("Entry door width",p["door"][1]-p["door"][0],24,22); t("Entry door height",p["door_z"][1],72,68)
    ks=[x for a in it["galley"] for x in a["x"]]; t("Headroom at the kitchen",min(I(p["top"],x) for x in ks),76,74.5)
    wc=it["wc"][0]; t("Headroom in the bathroom",min(I(p["top"],x) for x in wc["x"]),76,74.5)
    t("Bathroom, inside width",wc["x"][1]-wc["x"][0]-2,30,24); t("Floor in front of the toilet, door shut",wc["y"][1]-1-(wc["y"][0]+19.2),21,14); t("Toilet center to the wall",11,15,10.5)
    if "shower" in it: q=it["shower"][0]; t("Shower, inside width",q["y"][1]-q["y"][0]-2,24,21); t("Shower, inside length",q["x"][1]-q["x"][0]-2,32,30)
    b=it["bunks"][0]; t("Bunk length",80,77.5,75); t("Bunk width, adult shoulders",34,30,24); t("Top bunk, kid sits up (hall side)",I(p["top"],b["x"][0])-44,26.5,22); t("Top bunk, adult sits up",I(p["top"],b["x"][0])-44,38.5,30); t("Bottom bunk, space over the mattress",35-12,26.5,20)
    t("Guard rail above the top mattress",p["rail_top"]-44,5,5); bw=p["bunk_window"]; t("Top bunk escape window, long side",bw[1]-bw[0],24,24); t("Top bunk escape window, short side",bw[3]-bw[2],17,17); t("Bottom bunk escape through the bike door",min(p["cargo"][1]-p["cargo"][0],46),24,17)
    if p["id"]=="R": t("Queen, headroom sitting up",I(p["top"],62)-25,38.5,32)
    else: t("Queen, headroom sitting up",p["slide"]["top"]-1.5-p["slide"]["under"]-8,38.5,28); t("Queen length",80,77.5,75)
    t("Table, space over the thighs",28-17,8,7)
    if p["id"]=="S":
        tb=it["table"][0]; sf=it["sofa"][0]; t("Way out of the sofa, front end",sf["x"][1]+1-tb["x"][1],14,12); t("Way out of the sofa, bed end, stool moved",tb["x"][0]-sf["x"][0],14,12); t("Seat width, three on the wall",(sf["x"][1]-sf["x"][0]-13)/3,20,17); t("Fridge door swing past the bathroom corner",((it["fridge"][0]["x"][1]-wc["x"][1])**2+(it["fridge"][0]["y"][0]-wc["y"][1])**2)**.5,24.3,24.3)
    if p["id"]=="L":
        tb=it["table"][0]; t("Way out of the sofa, front end",84.5-tb["x"][1],14,12); t("Way out of the sofa, walkway end",60-it["ubench"][0]["y"][0]+20,14,12)
    if p["id"]=="U": tb=it["table"][0]; t("Way out from the back of the U, table up",tb["y"][0]-24.5,14,12)
    if p["id"]=="R": t("Way out of the booth, aisle side",W.get("Dinette",W.get("Fridge",24)),14,12)
    out[p["id"]]=dict(name=p["name"],tests=T,good=sum(x["result"]=="good" for x in T),tight=sum(x["result"]=="tight" for x in T),fail=[x["test"] for x in T if x["result"]=="FAIL"])
    print("==",p["id"],p["name"],"good",out[p["id"]]["good"],"tight",out[p["id"]]["tight"],"FAIL",out[p["id"]]["fail"]); [print("   tight:",x["test"],x["have"],"wants",x["comfortable"]) for x in T if x["result"]=="tight"]
    # map: green = walk straight, amber = turn sideways, red = nobody
    from numpy import maximum
    C=np.zeros(D.shape)
    for w in np.arange(8,40,1.0):
        c=np.argwhere(D>=w/2)
        if not len(c): break
        r=int(w/2*s); m=D>=w/2; k=m.copy()
        yy,xx=np.ogrid[-r:r+1,-r:r+1]; ang=np.linspace(0,2*np.pi,40)
        for rr in range(2,r+1,3):
            for a in ang: k|=np.roll(np.roll(m,int(rr*np.cos(a)),0),int(rr*np.sin(a)),1)
        C[k&~solid]=w
    img=np.full((*D.shape,4),0,np.uint8); img[~solid&(X<L)]=(200,60,50,255); img[~solid&(C>=16)]=(226,164,60,255); img[~solid&(C>=22)]=(70,150,110,255); img[solid&(abs(Y-48)<=H)]=(205,208,210,255); img[(abs(Y-48)>H)&(abs(Y-48)<=H+p["wall"])]=(40,44,48,255)
    im=Image.fromarray(np.flipud(img.transpose(1,0,2))); im.save(R/f"plans/person-test-{p['id']}.png")
(R/"plans/person-test.json").write_text(json.dumps(out,indent=1))
