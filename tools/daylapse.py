"""One camp, one camera, many times of day.  python tools/daylapse.py master | <time> [seed]
master: paints the empty summer lake camp from media/day/noon.png. Each time: asks the picture tool to change only the light of the master, then puts the camper back
from the 3D render made with that light, so the place and the camper stay in the same spot. Results in media/day/out/."""
import sys,time
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,str(Path(__file__).parent)); import photo as P, snapshots as S
D=P.H/"day"; O=D/"out"; O.mkdir(parents=True,exist_ok=True); W,H=1664,928
PLACE="A small campsite on the shore of a mountain lake in the southern Appalachians in summer: calm lake water behind the trailer, a far shore of green forested ridges in soft layers, a few tall trees at the far right edge, short patchy grass and gravel in front with a small ring of stones for a campfire on the left. No people, no animals, no other vehicles, no buildings. Open sky above. "
MASTER="It looks like an ordinary unedited snapshot on a summer day around noon: plain daylight, pale blue sky with soft white clouds, plain colors. "+PLACE
SAME="Change only the time of day and the light of this photograph. Keep the picture exactly the same: same camera, same trailer, same lake, same far shore, same ridges, same trees, same grass, same stones in the same places. Add nothing. "
T={"sunrise":"It is now early morning just before the sun comes up: a soft pink and pale gold glow low over the ridges, thin mist lying on the lake, dim cool ground, warm light in the trailer's windows. ",
"sunset":"It is now a few minutes after sunset: a glowing orange and pink band over the ridges fading to soft blue gray above, thin clouds lit orange, the lake reflects the color, the ground is in soft dim shadow, warm light in the trailer's windows and under the awning. ",
"morning":"It is now early morning, about an hour after sunrise: low soft warm sun from the left, long soft shadows, a pale clear blue sky with a little peach color low over the ridges, the last thin mist on the lake, dew on the grass. ",
"golden":"It is now late afternoon, golden hour: low warm golden sunlight, long shadows, a soft blue sky turning gold near the ridges, golden light on the hills and sparkles on the lake. ",
"night":"It is now a clear night: a very dark blue sky with many small stars, black ridges, the lake is dark with a faint reflection, the ground is almost black except for the warm light under the awning and from the trailer's windows. "}
def arr(im): return np.asarray(im.convert("RGB")).astype(np.float32)/255
def mask():
    al=Image.open(D/"noon-mask.png").split()[-1].resize((W,H),Image.LANCZOS); return np.asarray(al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[...,None]/255
GAIN=dict(sunset=.74,sunrise=.86)      # the 3D render is a bit brighter than the painted evening ground
MIX=dict(morning=('sunrise',.45,(1.0,.985,.95)),golden=('sunset',.35,(1.03,.97,.86)))      # in-between lights: noon camper mixed with another, tinted
def render(n):
    o=lambda k:arr(Image.open(D/f"{k}.png").resize((W,H),Image.LANCZOS))
    if n in MIX: k,f,t=MIX[n]; return np.clip((o('noon')*(1-f)+o(k)*f)*np.array(t,np.float32),0,1)
    return o(n)
def camper(n,p):
    m=mask(); c=S.fit_camper(S.skirt(render(n),m[...,0]),m[...,0],GAIN.get(n,1),(1,1,1)); return Image.fromarray((np.clip(c*m+arr(p)*(1-m),0,1)*255+.5).astype(np.uint8))
# never edit with the same seed that painted the photo: the same noise twice burns the picture
def edit(src,words,seed):
    k=P.KEEP; P.KEEP=""; t=O/"_in.png"; src.save(t); r=P.paint(t,words,seed+700,False,W,H); P.KEEP=k; return r.resize((W,H))
# life: (time, box as fractions that may change, words). Only the box is taken from the edit, the rest of the picture stays.
STORY={"deer":("sunrise",(0,.62,.34,1),"Add one white-tailed deer standing at the edge of the water on the left, small, looking at the lake. Its size fits the distance: it stands far behind the ring of stones. Change nothing else. "),
"kids":("noon",(.225,.6,.352,1),"Add two small children, a boy and a girl about eight and ten years old in t-shirts, shorts and sneakers, standing on the grass at the edge of the lake just left of the awning pole, halfway between the ring of stones and the trailer, seen from behind, looking at the water. They are far away from the camera and small, only as tall as half the height of the trailer door. The ring of stones stays empty exactly as it is. Change nothing else. "),
"supper":("sunset",(0,.6,.44,1),"Light the campfire in the ring of stones: small real flames and a warm glow on the ground. Add a mother, a father and two kids in jackets sitting in folding camp chairs behind and beside the fire on the left, and a golden Labrador lying near them. Nobody stands in front of the trailer. Change nothing else. "),
"fire":("night",(0,.55,.44,1),"Light the campfire in the ring of stones: small real flames, glowing coals and a warm orange glow on the stones and the ground around it. Add a mother and a father sitting in two folding camp chairs behind the fire on the left, lit by the fire. Change nothing else. ")}
# stop motion: the same people and animals in other positions. name: (time, box, picture to start from, words)
L=(0,.6,.355,1); F=(0,.55,.44,1); WHO="These are the same {0}, with exactly the same clothes, hair and size, only in different positions: "
POSE={"deer2":("sunrise",L,"sunrise-deer-21",WHO.format("deer")+"it lowers its head and drinks from the lake. "),
"deer3":("sunrise",L,"sunrise-deer-21",WHO.format("deer")+"one single deer stands by the water near the left edge of the picture with its head up. There is only this one deer. No people anywhere. "),
"coffee1":("morning",(.2,.6,.40,1),None,"Add one woman in a gray sweater and jeans, seen from behind, standing on the grass left of the awning pole with a coffee mug, looking at the lake. She is sized to fit the distance, about as tall as the trailer door. The ring of stones stays empty. "),
"coffee2":("morning",(.2,.6,.40,1),"morning-coffee1",WHO.format("woman")+"she lifts the mug to drink and turns her head to the left. "),
"coffee3":("morning",(.08,.45,.40,1),"morning-coffee1","Keep the same woman where she is. Add a man in a green flannel shirt and jeans standing next to her on her left, also with a mug, seen from behind. "),
"kids2":("noon",L,"noon-kids-31",WHO.format("boy and girl")+"the boy throws a stone at the water with his right arm back, the girl points at the lake. "),
"kids3":("noon",L,"noon-kids-31",WHO.format("boy and girl")+"they run to the left along the shore, both in the middle of a running step. "),
"kids4":("noon",L,"noon-kids-31",WHO.format("boy and girl")+"they sit side by side on the grass at the edge of the water, seen from behind. "),
"bikes1":("golden",(0,.6,.42,1),None,"Add a girl about ten in a yellow t-shirt and a white helmet riding a small mountain bike on the grass left of the awning pole, seen from the side, riding to the left. She is far from the camera and small, sized to fit the distance. The ring of stones stays empty. "),
"bikes2":("golden",(0,.6,.312,1),"golden-bikes1",WHO.format("girl and bike")+"she has ridden farther to the left, now behind the ring of stones, one foot on the ground. "),
"bikes3":("golden",(0,.6,.42,1),"golden-bikes1",WHO.format("girl and bike")+"she stands next to the bike holding the handlebars, and a boy in a blue t-shirt and a red helmet stands beside her with his own bike. "),
"supper2":("sunset",F,"sunset-supper-22",WHO.format("family and dog")+"the father leans forward and pokes the fire with a stick, the mother laughs and looks at the child in the green jacket, the dog sits up. "),
"supper3":("sunset",F,"sunset-supper-22",WHO.format("family and dog")+"the child in the green jacket eats from a bowl on the lap, the mother leans back in her chair and looks up at the sky, the dog lies on the ground beside the father. "),
"fire2":("night",F,"night-fire-21",WHO.format("couple")+"they lean together and look into the fire. "),
"fire3":("night",F,"night-fire-21",WHO.format("couple")+"they look up at the stars, the man points at the sky. ")}
def base(t): return O/("master.png" if t=="noon" else f"{t}.png")
def paste(t,a,b):
    a0=arr(Image.open(base(t))); z=np.zeros((H,W),np.float32); z[int(b[1]*H):int(b[3]*H),int(b[0]*W):int(b[2]*W)]=1; f=np.pad(z,60,"edge"); f=np.asarray(Image.fromarray((f*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32)[60:-60,60:-60,None]/255; f=f*(1-mask())
    return Image.fromarray((np.clip(a0+(a-a0)*f,0,1)*255+.5).astype(np.uint8))
def pose(n,seed):
    t,b,src,w=POSE[n]; a=arr(edit(Image.open(O/f"{src}.png") if src else Image.open(base(t)),"Keep this photograph exactly the same: same camera, light, trailer, lake, ridges, trees and ring of stones. "+w+"Change nothing else. ",seed)); paste(t,a,b).save(O/f"{t}-{n}.png")
def story(n,seed):
    t,b,w=STORY[n]; src=O/("master.png" if t=="noon" else f"{t}.png"); a0=arr(Image.open(src)); a=arr(edit(Image.open(src),"Keep this photograph exactly the same: same camera, light, trailer, lake, ridges and trees. "+w,seed))
    z=np.zeros((H,W),np.float32); z[int(b[1]*H):int(b[3]*H),int(b[0]*W):int(b[2]*W)]=1; f=np.pad(z,60,"edge"); f=np.asarray(Image.fromarray((f*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32)[60:-60,60:-60,None]/255; f=f*(1-mask())
    Image.fromarray((np.clip(a0+(a-a0)*f,0,1)*255+.5).astype(np.uint8)).save(O/f"{t}-{n}-{seed}.png")
if __name__=="__main__":
    n=sys.argv[1]; seed=int(sys.argv[2]) if len(sys.argv)>2 else 3; t=time.time()
    if n in STORY: story(n,seed)
    elif n in POSE: pose(n,seed)
    elif n=="master":
        a=P.paint(D/"noon.png",MASTER,seed,True,W,H,D/"noon-mask.png",S.SOFT); a=P.polish(a,MASTER,seed,W,H,.4).resize((W,H)); a.save(O/f"master-{seed}-raw.png"); camper("noon",a).save(O/f"master-{seed}.png")
    elif n=="clean":      # python tools/daylapse.py clean <seed of the master picked> -> master.png
        a=edit(Image.open(O/f"master-{seed}.png"),"Keep this photograph exactly the same: same camera, same trailer, same lake, same ridges, same trees, same clouds, same stones. Only two changes. The campfire is out: no flames and no smoke, only the same ring of stones with a few cold gray ashes and three charred logs. The ground under and behind the back end of the trailer is empty gravel and grass, without any dark objects lying there. ",seed); camper("noon",a).save(O/"master.png")
    else:
        a=edit(Image.open(O/"master.png"),SAME+T[n],seed); a.save(O/f"{n}-{seed}-raw.png"); camper(n,a).save(O/f"{n}-{seed}.png")
    print("done",n,seed,round(time.time()-t),"s",flush=True)
