"""Pictures for the living hero.  python tools/daypage.py [folder, default media/day/web]
Full pictures of the empty camp at each light, plus small see-through cutouts of the people and animals (left part only), plus the mask (red camper, green water, blue sky)."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import numpy as np, daylapse as D, photos as X
from PIL import Image,ImageFilter
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else D.D/"web"; OUT.mkdir(parents=True,exist_ok=True); W,H=D.W,D.H; w,h=2048,1142; CX,CY=.45,.55
LIGHT=dict(night="night",sunrise="sunrise",morning="morning",noon="master",golden="golden",sunset="sunset")
LIFE={"deer1":"sunrise-deer-21","deer2":"sunrise-deer2","deer3":"sunrise-deer3","coffee1":"morning-coffee1","coffee2":"morning-coffee2","coffee3":"morning-coffee3","kids1":"noon-kids-31","kids2":"noon-kids2","kids3":"noon-kids3","kids4":"noon-kids4",
"bikes1":"golden-bikes1","bikes2":"golden-bikes2","bikes3":"golden-bikes3","supper1":"sunset-supper-22","supper2":"sunset-supper2","supper3":"sunset-supper3","fire1":"night-fire-21","fire2":"night-fire2","fire3":"night-fire3"}
SKIP=set(sys.argv[2].split(",")) if len(sys.argv)>2 else set()
def big(f):
    b=D.O/f"big-{f}.png"; s=D.O/f"{f}.png"
    if not b.exists() or b.stat().st_mtime<s.stat().st_mtime: X.big(s,b,2560)
    return Image.open(b).convert("RGB").resize((w,h),Image.LANCZOS)
gb=lambda a,r:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
B={k:big(f) for k,f in LIGHT.items()}
for k,im in B.items(): im.save(OUT/f"{k}.webp",quality=84,method=6)
cx,cy=int(w*CX),int(h*CY); back={"sunrise":"sunrise","morning":"morning","noon":"noon","golden":"golden","sunset":"sunset","night":"night"}
for k,f in LIFE.items():
    if k in SKIP or not (D.O/f"{f}.png").exists(): print("skip",k); continue
    im=big(f); a=np.asarray(im).astype(np.float32)/255; b=np.asarray(B[f.split("-")[0]]).astype(np.float32)/255; d=np.abs(a-b).max(2); d=gb(np.maximum(d,gb(d,3)),2.2)
    fire=k.startswith(("supper","fire")); lo,hi=(.012,.07) if fire else (.05,.13); al=np.clip((d-lo)/(hi-lo),0,1); al=al*al*(3-2*al)
    ex=np.clip((CX*w-np.arange(w))/40,0,1)[None]*np.clip((np.arange(h)-CY*h)/30,0,1)[:,None]; al=al*ex
    Image.fromarray((np.dstack([a,al])*255+.5).astype(np.uint8)).crop((0,cy,cx,h)).save(OUT/f"{k}.webp",quality=84,method=6,exact=True)
a=D.arr(Image.open(D.O/"sunset.png")); cam=D.mask()[...,0]; y,x=np.mgrid[0:H,0:W]; y=y/H; x=x/W; lum=a.mean(2)
trees=np.asarray(Image.fromarray(((lum<.22)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))/255; sky=(y<.62)*(trees<.5)*(cam<.05)
for c in range(W):
    col=np.where((lum[:,c]<.2)&(y[:,c]>.45))[0]
    if len(col): sky[col[0]:,c]=0
fat=np.asarray(Image.fromarray((cam*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(17)))/255; wat=((y>.697)*(y<.823)*(fat<.05)*((x<.43)|((x>.83)&(x<.865)))).astype(float)
Image.fromarray((np.stack([cam,wat,sky.astype(float)],2)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)).resize((1024,571)).save(OUT/"mask.png")
print("ok",sum(p.stat().st_size for p in OUT.iterdir())//1024,"KB in all")
