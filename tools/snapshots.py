"""Snapshot-look photos (test recipe). python tools/snapshots.py <name> [seed] [--final] [--d .45] [--redo]
Steps: photo.paint (short plain words) -> photo.polish -> camper pasted back with its own mask -> charcoal skirt -> upscale to 2560.
Tries go to media/snap/tries, a --final goes to media/snap/<name>.png."""
import sys,time,argparse
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,str(Path(__file__).parent)); import photo as P, photos as X
P.ERODE=3  # was 9: the paint step may no longer redraw the hitch, jack and awning
S=P.H/"snap"; T=S/"tries"; B=X.B; W,H=1664,928
SNAP="It looks like an ordinary unedited snapshot a family member took on a {when}: real daylight, bright soft sky, plain colors, normal contrast. "
DUSK="It looks like an ordinary unedited phone snapshot taken at dusk: dim natural blue light, a little grain, plain colors, nothing glossy. "
SUN="It looks like an ordinary unedited phone snapshot taken just after sunset: the sky is the brightest part of the picture, a glowing orange and pink band at the horizon fading to soft blue-gray above, with thin streaks of cloud lit orange. Everything on the ground is in soft dim shadow, slightly soft focus, a little grain, plain colors. "
SOFTLOOK="It looks like an ordinary unedited phone snapshot: plain soft colors, low contrast, a little hazy, slightly soft, not sharp, not dramatic. "
D={ # short and plain: no props lists, no signs, no cracks, no stains, no ruts, no ditch, no litter
"U-boulders":SUN+"A flat, open desert plain with dry sandy gravel, low sagebrush and a few dry grass tufts, very low hills far away. The trailer stands alone on plain flat ground and nothing else is near it. One person in a dark jacket stands small and far to the left of the trailer, seen from behind, looking at the sunset. ",
"U-maple":SOFTLOOK+"A family campground under tall maples, thin patchy grass and bare dirt, light coming through the leaves. The trailer is parked on a messy parking spot of loose gray gravel and packed dirt with grass and weeds growing in, no border, no edge, no boards, the gravel fades into the grass in a ragged random way. Two folding camp chairs and a small white cooler stand on the left side of the trailer, far from the front hitch. A golden Labrador lies on the grass on the left. Nothing else stands next to or behind the trailer except trees. Far behind, small and out of focus between the tree trunks, a neighbor's older silver camper on a gravel road. ",
"tow-parkway":SNAP.format(when="October afternoon")+"A quiet two-lane Blue Ridge mountain road with fall color on the hills and a plain cloudy sky. A dark gray electric SUV without any badge pulls the white trailer. The road is ordinary old asphalt with faded lines. The edge of the road is uneven and crumbled, with gravel and dirt washed out onto it and tufts of weeds and grass growing in. Beside the road is a wide rough shoulder of loose gravel and packed dirt with many small stones and a few bigger ones the size of a fist, no boulders, patches of weeds and uneven clumps of grass that get taller and thicker toward the camera. No other trailers or campers anywhere. ",
"home-wide":DUSK+"A mountain campsite at blue hour in the Blue Ridge, dark trees and soft blue ridges far away, a bit of pink in the sky. The trailer's windows glow warm and a soft warm light shines under the awning and on the ground. A mother, father and two kids sit in camp chairs around a small campfire with glowing coals in a ring of stones in front of the trailer, a golden Labrador lies near them. Uneven gravel and patchy grass, a little firewood by the fire. Far away down the slope, small and blurred between dark trees, a neighbor's tent glowing. ",
}
# Round three (2026-12-29): all 28, soft light after sunset, places and people as in photos.py, few things on the ground
MIST="It looks like an ordinary unedited phone snapshot taken early in the morning before the sun is up: soft pale even light, no sunbeams, no hard shadows, a little mist, plain muted colors, a little grain. "
AFTER="It looks like an ordinary unedited phone snapshot taken a few minutes after sunset: soft even light with no sun and no hard shadows, a pale pink and soft blue sky with a few thin clouds, plain muted colors, slightly soft focus, a little grain. "
LAB="a golden Labrador"; WARM="The trailer's windows glow warm. "
RD="The road is ordinary old asphalt with faded lines, its edge is uneven, with gravel and dirt washed onto it and tufts of grass and weeds growing in. "
D|={
"home-tall":DUSK+f"A mountain campsite in the Blue Ridge, dark trees and soft blue ridges far away, a bit of pink low in the sky. {WARM}A couple sits in two camp chairs by a small campfire in a ring of stones, {LAB} lies next to them. Uneven gravel and patchy grass. Open calm sky above. ",
"R-top-wide":MIST+f"An Appalachian river campsite in October, red, orange and gold trees on the far bank, a shallow rocky river behind the trailer, wet fallen leaves on the ground. A father sits at a wooden picnic table with a mug, {LAB} lies on the ground next to the bench. The table top is empty. Open sky above. ",
"R-top-tall":MIST+f"An Appalachian river campsite in October, red, orange and gold trees on the hills behind, wet fallen leaves on the ground. A father and daughter sit at a wooden picnic table, {LAB} sits beside them. Open sky above. ",
"L-top-wide":AFTER+f"An Atlantic barrier island campsite, tall sand dunes with sea oats behind the trailer, a strip of ocean, plain uneven sand with footprints. {WARM}Left of the trailer a mother in a light shirt and long trousers walks with a small boy in a t-shirt and shorts, seen from behind, {LAB} walks beside them. Nothing else stands on the sand. Open sky above. ",
"L-top-tall":AFTER+f"An Atlantic barrier island campsite, tall sand dunes with sea oats behind the trailer, plain uneven sand. {WARM}A mother and a small boy in a t-shirt and shorts stand near the awning looking at the dunes. Open sky above. ",
"S-top-wide":SUN+f"The high desert of the Eastern Sierra, sagebrush and sandy gravel, low piles of weathered tan granite boulders far behind the trailer, a jagged mountain wall far away. {WARM}Two friends in jackets stand at a small folding table, {LAB} stands near them. Open sky above. ",
"S-top-tall":SUN+f"The high desert of the Eastern Sierra, sagebrush and sandy gravel, low piles of weathered tan granite boulders far behind the trailer, a jagged mountain wall far away. {WARM}One person sits in a camp chair with a book, {LAB} lies beside the chair. Open sky above. ",
"U-top-wide":AFTER+f"A southern Appalachian lake campsite, dark green forested ridges and calm water behind the trailer, short patchy grass and gravel. {WARM}A mother and son carry a canoe paddle toward the lake, {LAB} walks ahead of them. Open sky above. ",
"U-top-tall":AFTER+f"A southern Appalachian lake campsite, dark green forested ridges behind the trailer, short patchy grass and gravel. {WARM}A mother and son sit at a wooden picnic table, {LAB} lies in the grass. Open sky above. ",
"U-redwoods":MIST+"A coastal redwood grove, huge red-brown tree trunks, sword ferns, light fog between the trees, soft forest floor of brown needles. A woman in a sweater stands left of the trailer with a mug. ",
"U-lakepines":AFTER+f"A Piedmont lake campsite with tall loblolly pines, a calm lake behind, brown pine straw and gravel on the ground. Grandparents and a little girl sit at a wooden picnic table playing cards, {LAB} sleeps next to it. ",
"R-lake":MIST+f"A mountain lake at first light, distant mountains, patchy grass and gravel. A mother and father sit at a wooden picnic table with coffee, {LAB} stands near them. ",
"R-mesa":DUSK+"The high desert just after dark, flat sandstone mesas on the horizon, first stars in a deep blue sky, sandy ground with low brush. "+WARM+"A father and son sit in two camp chairs looking up at the sky. ",
"R-longleaf":AFTER+"A coastal longleaf pine campsite, tall straight pines far apart, wiregrass and sandy soil with pine needles. "+WARM+"A dad holds a kid's mountain bike beside the trailer, a girl in a helmet stands next to him. ",
"L-oregon":AFTER+f"A grassy bluff above the Pacific, waves and sea stacks far below, wind-shaped shore pines, gray-pink evening clouds. {WARM}A woman in a red rain jacket and {LAB} walk toward the trailer. ",
"L-liveoak":DUSK+f"A sandy campsite under giant coastal live oaks with hanging Spanish moss, marsh and water behind. {WARM}A family of four eats at a wooden picnic table. ",
"S-parkway":AFTER+f"A southern Appalachian forest in early summer, pink rhododendron in bloom, green mossy rocks, tall trees. {WARM}A young couple cooks on a small camp stove at a wooden picnic table, {LAB} sits watching. ",
"S-joshua":SUN+f"The Mojave desert seen from slightly above, Joshua trees, low piles of boulders far away, sandy ground. A soft, even pink and orange evening sky with a few faint clouds. {WARM}Three friends sit on camp chairs. ",
"tow-desert":AFTER+"An empty two-lane desert highway, red mesas and mountains ahead, low sagebrush. A dark gray electric SUV without any badge pulls the white trailer. "+RD+"No other vehicles. ",
"tow-parkway":AFTER+"A quiet two-lane Blue Ridge mountain road with fall color on the hills and layered blue mountains far away. A dark gray electric SUV without any badge pulls the white trailer. "+RD+"Beside the road is a rough shoulder of loose gravel and dirt with small stones, weeds and uneven grass. No other trailers or campers anywhere. ",
"tow-coast":AFTER+"A Pacific coast road with cliffs, ocean and surf beside it, dry golden grass. A dark gray electric SUV without any badge pulls the white trailer. "+RD+"No other vehicles. ",
"tow-pickup":AFTER+"A country road past green rolling farmland and split-rail fences. A blue electric pickup truck with plain smooth painted sides, no stripe, no badge, no lettering and no logo pulls the white trailer. "+RD+"No other vehicles. ",
"U-maple":AFTER+f"A family campground under tall maples, thin patchy grass and bare dirt. The trailer is parked on loose gray gravel and packed dirt that fades into the grass in a ragged way, no border, no edge, no boards. {WARM}Two folding camp chairs stand on the left side of the trailer, far from the front hitch. {LAB.capitalize()} lies on the grass on the left. Behind the trailer there are only trees. ",
"U-charge":DUSK+f"A quiet wooded campground, tall pines behind, last light in the sky. {WARM}A blue electric pickup truck with plain smooth painted sides, no stripe, no badge, no lettering and no logo is parked behind the trailer. A thin black charging cable runs along the ground from the round glowing port on the trailer to the front of the truck. A gray metal campground power post stands between them, with a thick black power cord on the ground from the post to the trailer. The truck is the only vehicle. A woman stands beside the truck. ",
"tow-trail":AFTER+"A rough rocky dirt trail in high desert canyon country, no pavement, loose stones, a little dust behind the wheels, juniper and sagebrush, red cliffs. A blue electric pickup truck with plain smooth painted sides, no stripe, no badge, no lettering and no logo pulls the white trailer. ",
"tow-night":DUSK+"An open two-lane desert road, deep blue sky with an orange horizon, red tail lights and small amber marker lights on. A dark gray electric SUV without any badge pulls the white trailer. "+RD+"No other vehicles. ",
}
# photo.KEEP told the painter "other campers far behind"; it then sprinkled trailers on every hill. Same text without that sentence (set here, photo.py untouched).
P.KEEP=P.KEEP.replace("Any other campers are far behind it, small, softly out of focus, partly hidden by trees, and of an ordinary different design. ","")+" The trailer's roof stays smooth and low, exactly as in the picture; open sky or trees sit directly above it. "   # the painter put air conditioners up there (the designer, 2026-12-30)
CROP={}  # round two: the road base has a real shoulder now, no crop needed
SOFT=.12  # photo.paint default .35 let the painter recolor parts of the camper (a bump turned brown)
STYLE={n:" Keep the trailer attached to the car." for n in D if n.startswith("tow-")}
# Round two additions. CFG per picture:
#  zone = (x0,y0,x1,y1) as fractions of the base: the painter must not invent anything under the hitch, so inside the zone the base render's empty ground
#         (with its real shadow, color-matched to the painted ground around it) replaces the painter's work before the polish pass. Set it for every new picture:
#         from just below the hitch bar to the bottom of the jack foot, across the whole tongue.
#  gain/tint = exposure and color of the whole pasted camper so it fits the scene light (windows and the warm strip lights keep their glow)
#  phone = (blur px, grain, contrast, saturation) the last step so it looks like a phone photo
CFG_ROUND2='see snapshots-round2.py'
CFG={n:dict(gain=.92 if D[n].startswith(DUSK) else .95,tint=(1,1,1),phone=(.7,.013,.94,.93)) for n in D}
def glow(a):       # warm bright pixels on the camper: lit windows, strip lights, tail lights. Keep these glowing when the rest is darkened.
    r,g,b=a[...,0],a[...,1],a[...,2]; w=np.clip((r-b*1.15-.04)/.15,0,1)*np.clip((r-.4)/.2,0,1)
    return np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255
def fit_camper(a,m,gain,tint):
    """The pasted camper: change exposure and color of the whole camper to fit the scene light. Doors, windows, orange line and skirt stay as designed."""
    if gain>=.99 and tint==(1,1,1): return a
    t=np.array(tint,np.float32); w=glow(a)[...,None]; g=a*gain*t; g=g*(1-w)+a*np.minimum(1,gain**.25)*w; return a+(g-a)*m[...,None]
def hitch_zone(a,base,m,zone):
    """Inside the zone put back the base render's empty ground and shadow, matched in brightness and color to the painted ground around it."""
    h,w=a.shape[:2]; x0,y0,x1,y1=[int(v) for v in (zone[0]*w,zone[1]*h,zone[2]*w,zone[3]*h)]; Z=np.zeros((h,w),np.float32); Z[y0:y1,x0:x1]=1
    ring=np.asarray(Image.fromarray((Z*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(81))).astype(np.float32)/255-Z; ok=(ring>.5)&(m<.2)
    inn=(Z>.5)&(m<.2); out=base.copy()
    for k in range(3):
        sb,ma=base[...,k][inn].std()+1e-4,a[...,k][ok].mean(); sa=a[...,k][ok].std()+1e-4; mb=base[...,k][inn].mean(); out[...,k]=(base[...,k]-mb)/sb*min(sa,sb*1.3)+ma
    soft=np.asarray(Image.fromarray((Z*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2,min(10,(y1-y0)/8))))).astype(np.float32)/255
    keep=np.maximum(m,0)[...,None]; src=a*keep+np.clip(out,0,1)*(1-keep)      # camper pixels always stay what the painter returned
    return a+(src-a)*soft[...,None]
def clone_zone(p,zone,m):
    """For a picture whose base shows no hitch at all: the polish pass invents a tongue and coupler there. Copy plain ground from just below over the zone (camper pixels are put back later)."""
    h,w=p.shape[:2]; x0,y0,x1,y1=[int(v) for v in (zone[0]*w,zone[1]*h,zone[2]*w,zone[3]*h)]; dy=min(int((y1-y0)*1.25),h-y1); src=p[y0+dy:y1+dy,x0:x1]
    Z=np.zeros((h,w),np.float32); Z[y0:y1,x0:x1]=1; Z=np.asarray(Image.fromarray((Z*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)/255; q=p.copy(); q[y0:y1,x0:x1]=src
    return p+(q-p)*Z[...,None]
def zone_ground(p,a,zone,m,src=None,strip=(.94,1.0),hpk=1.2):
    """After the polish pass: inside the zone the base render's ground (shadows, color) gives the large shapes and a copy of plain polished ground gives the texture,
    so the polish cannot grow a second bar, a wheel, legs or a bowl under the hitch. src=(x,y) fractions of a plain patch of the same size; default: the bottom strip, mirrored."""
    h,w=p.shape[:2]; x0,y0,x1,y1=[int(v) for v in (zone[0]*w,zone[1]*h,zone[2]*w,zone[3]*h)]; zh,zw=y1-y0,x1-x0
    if src: sx,sy=int(src[0]*w),int(src[1]*h); patch=p[sy:sy+zh,sx:sx+zw]
    else:
        st=p[int(strip[0]*h):int(strip[1]*h),x0:x1]; k=-(-zh//st.shape[0]); patch=np.concatenate([st if i%2==0 else st[::-1] for i in range(k)],0)[:zh]
    bl=lambda im,r:np.asarray(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
    hp=patch-bl(patch,6); low=bl(a,5)[y0:y1,x0:x1]; new=low+hp*hpk
    ring=np.zeros((h,w),bool); ring[max(y0-40,0):min(y1+40,h),max(x0-40,0):min(x1+40,w)]=True; ring[y0:y1,x0:x1]=False; ring&=(m<.2)      # match the brightness and color of the polished ground just outside, so there is no seam
    pl=bl(p,5); inn=np.zeros((h,w),bool); inn[y0:y1,x0:x1]=True; inn&=(m<.2); off=np.array([pl[...,k][ring].mean()-bl(a,5)[...,k][ring].mean() for k in range(3)],np.float32)*.9
    new=np.clip(new+off,0,1)
    Z=np.zeros((h,w),np.float32); Z[y0:y1,x0:x1]=1; Z=np.asarray(Image.fromarray((Z*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2,min(24,zh/8))))).astype(np.float32)/255; q=p.copy(); q[y0:y1,x0:x1]=new
    return p+(q-p)*Z[...,None]
def phone(img,blur,grain,con,sat,seed=1):
    a=np.asarray(img.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255; y=a.mean(2,keepdims=True); a=y.mean()+(a-y.mean())*con; y=a.mean(2,keepdims=True); a=y+(a-y)*sat
    a=a+np.random.default_rng(seed).normal(0,grain,a.shape[:2]+(1,)).astype(np.float32)*(1.1-a.mean(2,keepdims=True)); return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
def skirt(a,k):
    v,lo=a.max(2),a.min(2); s=(v-lo)/np.maximum(v,1e-3); st=lambda x,e0,e1:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
    w=k*(1-st(v,.52,.66))*(1-st(s,.68,.8)); w=np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
    navy=k*(1-st(v,.34,.46))*st(a[...,2]-a[...,0],.015,.05); w=np.maximum(w,np.asarray(Image.fromarray((navy*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255)      # the shaded part of the skirt goes navy under a blue sky: charcoal too
    y=(a*[.2126,.7152,.0722]).sum(2,keepdims=True); g=y*np.array([.97,1.0,1.06],np.float32); return a+(g-a)*(w*.86)[...,None]
def no_glow(p,m):
    """A thin pale line around the camper against dark trees: put the local background there instead. Only the upper part, only where it is brighter than what is around it."""
    h,w=m.shape; bl=lambda q,r:np.asarray(Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
    near=np.asarray(Image.fromarray(((m>.02)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))).astype(np.float32)/255; o=1-near; n=bl(o,9); bg=bl(p*o[...,None],9)/np.maximum(n,.02)[...,None]
    ys=np.where((m>.5).any(1))[0]; y0,y1=ys.min(),ys.max(); up=np.clip((y0+.6*(y1-y0)-np.arange(h))/20,0,1)[:,None]; d=p.mean(2)-bg.mean(2)
    f=bl(near,1.5)*np.clip((d-.02)/.05,0,1)*np.clip(n/.06,0,1)*up*np.clip((.47-bg.mean(2))/.1,0,1); f=bl(f,.8)[...,None]; return p*(1-f)+bg*f
MATCH=.55      # how far the camper's light follows the scene (0 = as rendered, 1 = all the way)
def scene_light(base,photo,m):
    """The camper was lit by the plain 3D scene. Compare that scene with the painted one all around the camper (sky, trees, ground) and give back the exposure and color change (the designer, 2026-12-29: match the light)."""
    ring=np.asarray(Image.fromarray(((m>.3)*255).astype(np.uint8)).resize((m.shape[1]//4,m.shape[0]//4)).filter(ImageFilter.MaxFilter(75)).resize((m.shape[1],m.shape[0]))).astype(np.float32)/255; ok=(ring>.5)&(m<.05)
    lin=lambda q:np.clip(q,0,1)**2.2
    r=(lin(photo)[ok].mean(0)+.01)/(lin(base)[ok].mean(0)+.01); r=r**(MATCH/2.2); g=float(np.clip(r.mean(),.68,1.12)); c=np.clip(r/r.mean(),.9,1.1); return g,tuple(float(v) for v in c)
KEEP_POLISH=False
TRUCK=.66      # how firmly the pickup holds its shape in the painting (the camper is 1): a little freedom makes the paint and glass look real
def masks(n):
    """Pictures with our own pickup: it has to stay as designed too. Gives the mask for the painter and the one for the paste."""
    cam=B/f"{n}-mask.png"; rig=B/f"{n}-rig.png"
    if not rig.exists(): return cam,cam
    r=Image.open(rig).split()[-1]; c=Image.open(cam).split()[-1].resize(r.size); out=T/f"{n}-paintmask.png"; z=Image.new("RGBA",r.size)
    from PIL import ImageChops
    if (B/f"{n}-car.png").exists(): c=ImageChops.subtract(c,Image.open(B/f"{n}-car.png").split()[-1].resize(r.size))
    z.putalpha(ImageChops.lighter(c,Image.eval(r,lambda v:round(v*TRUCK)))); z.save(out); return out,rig
PICKUP=.64     # the pickup in the photo pass: keeps its shape, gets real paint and glass
GROUND=.68     # how firmly the ground right under the camper is held in the photo pass
def held(n,W,H):
    """What the photo pass has to leave alone: the camper (and pickup) all the way, the ground under it mostly, fading out."""
    a=Image.open(masks(n)[1]).split()[-1].resize((W,H),Image.LANCZOS); m=np.asarray(a)>128; thick=np.asarray(a.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15)))>128
    low=np.where(m.any(1))[0].max(); z=np.zeros((H,W),np.uint8)
    for x in np.where(m.any(0))[0]:
        c=thick[:,x] if thick[:,x].any() else m[:,x]; y=np.where(c)[0].max(); z[max(0,y-2):min(H,low+int(.02*H)),x]=round(255*GROUND)
    z=Image.fromarray(z).filter(ImageFilter.GaussianBlur(10)); from PIL import ImageChops
    cam=Image.open(B/f"{n}-mask.png").split()[-1].resize((W,H),Image.LANCZOS)
    if (B/f"{n}-car.png").exists(): cam=ImageChops.subtract(cam,Image.open(B/f"{n}-car.png").split()[-1].resize((W,H),Image.LANCZOS))
    # a strip above the roof and a thin edge all around stay as painted: this pass kept inventing air conditioners, racks and extra hitch parts there (2026-12-30)
    c=np.asarray(cam)>100; up=c.copy(); s=max(8,round(.024*max(W,H)))
    for q in range(1,s+1): up[:-q]|=c[q:]
    up=Image.fromarray((up*212).astype(np.uint8)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(5)); cam=ImageChops.lighter(cam.filter(ImageFilter.MaxFilter(3)),up)
    return ImageChops.lighter(ImageChops.lighter(z,Image.eval(a,lambda v:round(v*PICKUP))),cam)
def make(n,seed,d=.45,final=False,redo=False):
    global W,H
    w_,h_=Image.open(B/f"{n}.png").size; k_=(1664*928/(w_*h_))**.5; W,H=round(w_*k_/16)*16,round(h_*k_/16)*16
    t=time.time(); T.mkdir(parents=True,exist_ok=True); words=D[n]+STYLE.get(n,"")+" No text. No litter. "; cf=CFG.get(n,{})
    pa=T/f"{n}-{seed}-paint.png"
    if pa.exists() and not redo: a=Image.open(pa).convert("RGB")
    else: a=P.paint(B/f"{n}.png",words,seed,True,W,H,masks(n)[0],SOFT); a.save(pa)
    print("paint",round(time.time()-t),flush=True)
    al=Image.open(B/f"{n}-mask.png").split()[-1].resize((W,H),Image.LANCZOS)
    if (B/f"{n}-car.png").exists():      # where the car stands in front of the camper, the camper is not pasted
        from PIL import ImageChops
        al=ImageChops.subtract(al,Image.open(B/f"{n}-car.png").split()[-1].resize((W,H),Image.LANCZOS))
    core=al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))  # soft edge; thin parts (awning poles, hitch, jack, legs) survive
    m=np.asarray(core).astype(np.float32)/255; a_=np.asarray(a).astype(np.float32)/255
    Zs=cf.get("zones") or ([(cf["zone"],cf.get("src"),cf.get("strip",(.94,1.0)))] if cf.get("zone") else [])      # (box, src patch or None, strip)
    if Zs:
        bs=np.asarray(Image.open(B/f"{n}.png").convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)/255; 
        for z_,_,_ in Zs: a_=hitch_zone(a_,bs,m,z_)
        Image.fromarray((a_*255+.5).astype(np.uint8)).save(T/f"{n}-{seed}-zone.png")
    pin=Image.fromarray((np.clip(a_,0,1)*255+.5).astype(np.uint8))
    pp=T/f"{n}-{seed}-polish.png"
    if KEEP_POLISH and pp.exists(): p=Image.open(pp).convert("RGB")
    else: p=P.polish(pin,words,seed,W,H,d,hold=held(n,W,H)).resize((W,H)); p.save(pp); print("polish",round(time.time()-t),flush=True)
    p_=np.asarray(p).astype(np.float32)/255
    if cf.get("ground"):
        for z_,sr_,st_ in Zs: p_=zone_ground(p_,a_,z_,m,sr_,st_,cf.get("hp",1.2))
    if cf.get("clone"): p_=clone_zone(p_,cf["zone"],m)
    b_=np.asarray(Image.open(B/f"{n}.png").convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)/255; g_,c_=scene_light(b_,p_,m); print("light",round(g_,2),[round(v,2) for v in c_],flush=True)
    p_=no_glow(p_,m)
    cam=fit_camper(skirt(a_,m),m,g_,c_)      # charcoal skirt first, then the light, so the lit windows are not grayed
    c=cam*m[...,None]+p_*(1-m[...,None])
    out=Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)); out=out.crop((0,0,W,round(H*CROP.get(n,1)))); small=T/f"{n}-{seed}.png"; out.save(small)
    o=(S/f"{n}.png") if final else (T/f"{n}-{seed}-big.png"); X.big(small,o,1440 if H>W else 2560)
    if cf.get("phone"): phone(Image.open(o).convert("RGB"),*cf["phone"]).save(o)
    print("done",n,seed,round(time.time()-t),"s",o,flush=True)
if __name__=="__main__":
    q=argparse.ArgumentParser(); q.add_argument("name"); q.add_argument("seed",type=int,nargs="?",default=3); q.add_argument("--final",action="store_true"); q.add_argument("--d",type=float,default=.45); q.add_argument("--redo",action="store_true"); q.add_argument("--keep-polish",action="store_true"); a=q.parse_args(); KEEP_POLISH=a.keep_polish
    make(a.name,a.seed,a.d,a.final,a.redo)
