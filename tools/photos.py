"""Makes every photo-like picture on the site: Blender renders the camper (KAM_GPU, second card), ComfyUI paints the place around it (first card).
  python tools/photos.py [names]      Finished pictures are kept; delete one to make it again. Seeds that drew the camper right are written down here."""
import os,subprocess,sys,threading,time
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent)); import photo as P
R=P.H.parent; BL=os.environ.get("BLENDER","C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"); F=P.H/"final"; B=P.H/"base"
GLOW="All the trailer's lights glow dimly: a soft warm light strip under the awning, gentle amber light under the bottom edge of the trailer falling on the ground, warm windows. "
DOG="a happy golden Labrador retriever"; FIRE="a small real campfire with glowing coals in a stone ring"
C="campsite.py"; T="towing.py"
# Real campsites are uneven and lived in. No litter, ever.
EARTH=dict(mountain="The ground is an ordinary, imperfect campsite: a gently sloping, lumpy pad of mixed gravel and packed dirt that spills into patchy worn grass, bare muddy spots, tire ruts, exposed roots, twigs, scattered stones and weeds, with no neat edges. ",
 pine="The ground is an ordinary, imperfect campsite: uneven packed dirt with exposed roots, drifts of pine straw, pine cones, fallen twigs, bare patches, tire ruts, scattered gravel and clumps of weeds, with no neat edges. ",
 sand="The ground is ordinary, uneven sand with deep footprints, tire tracks, wind ripples, bits of dry grass, broken shells and driftwood twigs. ",
 desert="The ground is ordinary, uneven desert dirt: lumpy sandy gravel, stones of all sizes, tire ruts, footprints, dry grass tufts, dead twigs and low weeds, with no neat edges. ",
 paved="The trailer stands on an old asphalt pad, faded gray and a little sloped, with long cracks full of weeds, dark oil stains, a crumbled edge, and leaves, pine needles and gravel blown across it. Around the pad the ground is lumpy dirt, roots, twigs and patchy worn grass. ")
LIVED="Short wooden boards level the wheels and jacks. The camp looks lived in: {} Natural and random. No litter. "
J={ # name: (script, arguments, words, seed)
"home-wide":(C,"U dusk front wide lit noprops",f"Blue hour after sunset at a Blue Ridge mountain campsite, layers of blue ridges fading into the distance, last pink light low in the sky, rhododendron and tall grass, gravel pad. {GLOW}A mother, father and two kids sit in camp chairs around {FIRE} in front of the trailer, {DOG} lies next to them. Leave the sky open and calm.",1),
"home-tall":(C,"U dusk front tall lit noprops",f"Blue hour after sunset at a Blue Ridge mountain campsite, layers of blue ridges fading into the distance, last pink light low in the sky, gravel pad. {GLOW}A couple sits in camp chairs around {FIRE}, {DOG} lies next to them. Leave the sky open and calm.",1),
"R-top-wide":(C,"R lake front wide noprops paved",f"Autumn morning at an Appalachian river campsite, red, orange and gold trees on the far bank, a clear rocky river behind the trailer, light mist, fallen leaves. A father pours coffee at a wooden picnic table under the awning, a girl in a yellow jacket throws a stick for {DOG}. Leave the sky open.",1),
"R-top-tall":(C,"R lake front tall noprops paved",f"Autumn morning at an Appalachian river campsite, red, orange and gold trees on hills behind, light mist, fallen leaves. A father and daughter sit at a wooden picnic table under the awning, {DOG} sits beside them. Leave the sky open.",1),
"L-top-wide":(C,"L alps front wide noprops","Bright early morning at an Atlantic barrier island campsite, tall sand dunes with sea oats behind the trailer, a strip of blue ocean, plain sand ground, soft clouds. The only shade is the awning attached to the trailer. On the sand left of the trailer a mother in a light linen shirt and long trousers walks toward the beach with a boy in a t-shirt and shorts who carries a small bucket, seen from the side at natural size, and a golden Labrador walks beside them. Nothing else stands on the sand. Leave the sky open.",11),
"L-top-tall":(C,"L alps front tall noprops","Bright early morning at an Atlantic barrier island campsite, tall sand dunes with sea oats behind the trailer, sandy ground, soft clouds. A mother and a small boy with a beach bucket stand under the awning. Leave the sky open.",1),
"S-top-wide":(C,"S hills hero wide noprops",f"Late afternoon in the Eastern Sierra desert, piles of weathered gray and tan granite boulders some distance behind the trailer, with sharp cracks, broken flat faces, coarse grain and lichen, no taller than the trailer and a snowy jagged mountain wall in the distance, sagebrush, sandy gravel. Two friends in light jackets look at a paper map at a folding table, {DOG} sniffs the sagebrush. Leave the sky open.",12),
"S-top-tall":(C,"S hills hero tall noprops",f"Late afternoon in the Eastern Sierra desert, piles of weathered gray and tan granite boulders some distance behind the trailer, with sharp cracks, broken flat faces, coarse grain and lichen, no taller than the trailer and a snowy jagged mountain wall in the distance, sagebrush, sandy gravel. One person sits in a camp chair with a book, {DOG} lies in the shade. Leave the sky open.",12),
"U-top-wide":(C,"U alps front wide noprops",f"Clear summer morning at a southern Appalachian mountain lake campsite, green forested ridges and calm water behind the trailer, short grass and a gravel pad, soft white clouds. A mother and son carry a red canoe paddle and life jackets, {DOG} runs ahead of them. Leave the sky open.",1),
"U-top-tall":(C,"U alps front tall noprops",f"Clear summer morning at a southern Appalachian mountain lake campsite, green forested ridges behind the trailer, short grass and a gravel pad, soft white clouds. A mother and son sit at a picnic table under the awning, {DOG} lies in the grass. Leave the sky open.",1),
"U-redwoods":(C,"U forest rear noprops","Morning in a coastal redwood grove campsite, huge red-brown tree trunks, sword ferns, sun rays through light fog, soft forest floor. A woman with a mug stands beside the trailer, a boy walks on a fallen log.",1),
"U-lakepines":(C,"U lake front noprops",f"Golden hour at a Piedmont lake campsite, tall loblolly pines, calm lake with a wooden dock, pine straw and gravel. Grandparents and a little girl play cards at a picnic table under the awning, {DOG} sleeps under the table, {FIRE}.",1),
"U-boulders":(C,"U dusk rear lit noprops",f"Dusk in the desert, piles of weathered gray and tan granite boulders some distance behind the trailer, with sharp cracks, broken flat faces, coarse grain and lichen, no taller than the trailer, first stars, purple horizon glow, snowy mountains far away. {GLOW}Two people sit by {FIRE}.",12),
"R-lake":(C,"R lake front noprops",f"Sunrise at a mountain lake, light mist, distant mountains, grass and gravel campsite. A mother and father sit at a wooden picnic table with coffee, two kids by {FIRE}, {DOG} stands near them.",1),
"R-mesa":(C,"R dusk side lit noprops",f"Clear night just after dusk in the high desert, sandstone mesas on the horizon, many stars and a faint Milky Way, sandy ground with low brush. {GLOW}A father and son look up at the stars from camp chairs, {DOG} sits next to them.",1),
"R-longleaf":(C,"R forest low noprops","Warm morning in a coastal longleaf pine campsite, tall straight pines, turkey oak, wiregrass and sandy soil, long soft shadows. A dad lifts a kid's mountain bike beside the trailer, a girl with a helmet waits.",1),
"L-oregon":(C,"L hills rear noprops",f"Windy bright afternoon at a Pacific Northwest ocean campsite on a grassy bluff, waves, sea stacks and wet dark sand behind, wind-shaped shore pines. A woman in a red rain jacket and {DOG} walk toward the trailer.",1),
"L-liveoak":(C,"L dusk front lit noprops",f"Dusk under giant coastal live oaks with hanging Spanish moss, sandy campsite, warm string of lanterns on a wooden post, marsh and water behind. {GLOW}A family of four eats at a picnic table under the awning, {FIRE}.",1),
"S-parkway":(C,"S forest front noprops paved",f"Early summer in a southern Appalachian forest, pink rhododendron in full bloom, green mossy rocks, dappled light. A young couple cooks on a camp stove at a picnic table, {DOG} watches the pan.",1),
"S-joshua":(C,"S desert high noprops","Sunset in the Mojave desert seen from slightly above, Joshua trees, piles of rounded boulders, pink and orange sky, sandy campsite. Three friends sit on camp chairs laughing.",1),
"tow-desert":(T,"U desert rear","Driving fast on an empty two-lane desert highway in the afternoon, red mesas and mountains ahead, heat haze, low sagebrush, motion blur on the road and wheels. A dark gray large modern electric SUV without any badge pulls the trailer. The pavement edge is broken and uneven, sandy gravel has washed over the white line in patches, loose stones and dry weeds collect along the shoulder, faint tire ruts in the dirt beside the road, cracked sun-bleached asphalt. Natural and random, no litter.",2),
"tow-parkway":(T,"R alps side","Driving on a winding Blue Ridge mountain road in October, colorful forest and stone guard wall behind, layered blue mountains, motion blur on road and wheels. A modern electric SUV without any badge pulls the trailer. The pavement edge is uneven and a little crumbled, with a narrow band of gravel, fallen leaves, moss and clumps of grass growing into the asphalt, a shallow ditch, a few loose stones and leaves on the road. Natural and random, no litter.",2),
"tow-coast":(T,"S hills front","Driving on a Pacific coast highway in morning light, cliffs, ocean and surf beside the road, dry golden grass, motion blur on the road and wheels. A modern family electric SUV without any badge pulls the trailer. The pavement edge is broken and uneven, coarse gravel and sand spill onto the road, tufts of dry grass and wildflowers grow through the cracks, tire ruts and small washouts in the shoulder. Natural and random, no litter.",2),
"tow-pickup":(T,"L hills front truck","Driving on a country road past green rolling farmland and split-rail fences in soft evening light, motion blur on road and wheels. Replace the car with a large modern four-door electric pickup truck without any badge or grille, dark blue, pulling the trailer. The country road has no curb, its edge is crumbled, with gravel washed out of the shoulder, ruts from passing tires, clover, dandelions and tall uneven grass growing over the edge. Natural and random, no litter.",2),
"U-maple":(C,"U alps front noprops paved",f"Bright summer day in a leafy family campground, tall maple and oak trees with full green canopy and dappled sunlight, one large rough tree trunk with bare dirt around it close to the camera at the far left edge. Two girls sit at a picnic table with a blue checkered tablecloth, their father lights a small grill, {DOG} lies on a woven patio mat under the awning.",3),
"U-charge":(C,"U dusk charge lit noprops paved truck","Dusk at a quiet wooded campground site, tall pines behind, last light in the sky, warm string lights far away. The trailer's windows glow softly. The dark gray modern electric SUV without any badge is parked behind the trailer. A thin black charging cable runs along the ground from the round glowing port on the trailer to the front of the SUV. A woman stands beside the SUV with a mug, a golden Labrador sits by her.",1),
"tow-trail":(T,"U desert rear lift truck","Driving slowly on a rough rocky dirt trail in high desert canyon country, no pavement at all, loose stones, ruts, red dust behind the wheels, juniper and sagebrush, red cliffs in warm late light. A dark gray large modern electric pickup truck without any badge pulls the trailer.",1),
"tow-night":(T,"U dusk side","Driving at dusk on an open desert road, deep blue sky with an orange horizon, red tail lights and amber marker lights glowing, headlights lighting the road, motion blur. A modern electric SUV without any badge pulls the trailer. The shoulder is rough, with scattered gravel, sand drifted over the white line, dry weeds and tire ruts, uneven broken pavement edge. Natural and random, no litter.",2)}
for k_,g_,l_ in [('home-wide', 'mountain', 'a cooler, a stack of split firewood, muddy boots by the step, a blanket over a chair, a lantern on the ground.'),
 ('home-tall', 'mountain', 'a stack of split firewood, a cooler and a pair of boots.'),
 ('R-top-wide', 'paved', 'a cooler, split firewood, a jacket hung on the awning pole, boots by the step, many wet fallen leaves.'),
 ('R-top-tall', 'paved', 'split firewood, a cooler, boots by the step, many wet fallen leaves.'),
 ('L-top-wide', 'sand', ''),
 ('L-top-tall', 'sand', 'a beach towel over a folding chair, sandals and a small shovel.'),
 ('S-top-wide', 'desert', 'a backpack leaning on the table, a water jug, boots by the step.'),
 ('S-top-tall', 'desert', 'a backpack, a water jug, climbing rope and boots by the step.'),
 ('U-top-wide', 'mountain', 'a paddle leaning on the awning pole, wet towels on a line, a cooler, sandals.'),
 ('U-top-tall', 'mountain', 'fishing rods leaning on the table, a cooler, wet towels on a line, sandals.'),
 ('U-redwoods', 'pine', 'a camp chair with a jacket on it, a stack of firewood, muddy boots.'),
 ('U-lakepines', 'pine', 'fishing rods, a cooler, a folded blanket, split firewood.'),
 ('U-boulders', 'desert', 'a cooler, firewood, a guitar case, boots.'),
 ('R-lake', 'mountain', "a cooler, split firewood, a kid's bike lying on the grass, boots."),
 ('R-mesa', 'desert', 'a small telescope case, a water jug, a blanket.'),
 ('R-longleaf', 'pine', 'a bike pump, a tool bag, a helmet on the ground, a camp chair.'),
 ('L-oregon', 'mountain', 'wet jackets on a line, rubber boots, firewood under a tarp.'),
 ('L-liveoak', 'sand', "a cooler, firewood, a kid's scooter lying on its side, sandals."),
 ('S-parkway', 'paved', 'a cooler, a dish tub, hiking packs, boots by the step.'),
 ('S-joshua', 'desert', 'a cooler, firewood, a frisbee, a blanket.'),
 ('U-maple', 'paved', 'a white cooler, folding chairs around a low steel fire ring, kids bikes leaning on a tree, yellow plastic blocks under the jacks, a string of small flags.'),
 ('U-charge', 'paved', 'a camp chair, a cooler, a coiled water hose and boots by the camper.')]: q_=J[k_]; J[k_]=(q_[0],q_[1],q_[2]+" "+EARTH[g_]+(LIVED.format(l_) if l_ else "No litter. "),q_[3])
# soft light after sunset for every picture that had hard sun (the designer picked the sunset and dusk look, 2026-12-29); the lake ones keep their soft sunrise
for k_,q_ in list(J.items()):
    if " dusk " not in f" {q_[1]} " and not (" lake " in f" {q_[1]} " and q_[0]==C): J[k_]=(q_[0],q_[1]+(" eve" if q_[0]==T or " lit" in q_[1] else " eve lit"),q_[2],q_[3])
BEHIND={'home-wide': 'Far down the slope on the left, two other campsites show as a small glowing tent and a tiny lit camper window between dark trees.',
 'home-tall': 'Far down the slope, a small glowing tent and a tiny lit camper window show between dark trees.',
 'R-top-wide': "Farther along the river bank, half hidden behind tree trunks, a neighbor's older tan camper with a parked car, a tent, and an empty site with a picnic table.",
 'R-top-tall': "Farther behind, half hidden by trees, a neighbor's tent and an older tan camper.",
 'L-top-tall': "Far behind near the dune, a neighbor's small camper and a wooden beach boardwalk with railings.",
 'L-top-wide': 'In the far distance a wooden boardwalk with railings crosses the dune, and a few small tents and campers stand along the beach campground.',
 'S-top-wide': "In the far distance between the boulders, a neighbor's small orange tent and an old van.",
 'S-top-tall': "In the far distance, a neighbor's small tent and an old van.",
 'U-top-wide': "Along the shore behind, half hidden by trees, two neighbors' campers, a tent, a small wooden dock with rental canoes and a brown shingled bathhouse.",
 'U-top-tall': "Behind, half hidden by trees, a neighbor's camper, a small dock with canoes and a brown wooden bathhouse.",
 'U-redwoods': "Deeper in the grove, a neighbor's small tent and a parked wagon between the giant trunks, and a narrow paved camp road.",
 'U-lakepines': "A thick pine trunk stands close to the camera at the far left edge. Behind, between the pines, a neighbor's older camper with an awning, kids' bikes, a camp road and a small camp store with a porch.",
 'U-boulders': "Far away among the rocks, a neighbor's small lit tent.",
 'R-lake': "Farther along the shore, half hidden by trees, a neighbor's camper, a tent and smoke from another campfire.",
 'R-longleaf': 'Behind, between the pines, another campsite with an older camper, a hammock between two trees, and a gravel camp road with a wooden site post.',
 'L-oregon': "Farther along the bluff, a neighbor's small camper and a yurt with a wooden deck.",
 'L-liveoak': "Behind, under the oaks, two neighbors' campers with warm lights and a small bathhouse with a porch lamp.",
 'S-parkway': "A large rough tree trunk with bare dirt around it stands close to the camera at the far left edge. Behind, between the trees, a neighbor's older camper, folding chairs, bikes, and an empty paved site with a picnic table.",
 'S-joshua': "Far behind, a neighbor's small van with a tent and a dirt camp road.",
 'U-charge': "Next to the pad stands a gray campground power post. Behind, between the pines, two neighbors' older campers with warm windows, string lights on an awning and a small lit bathhouse.",
 'U-maple': "Behind, between the tree trunks, a neighbor's older silver camper, an empty site with a picnic table, a gravel camp road, and a glimpse of a fenced swimming pool and a small camp store."}
for k_,b_ in BEHIND.items(): q_=J[k_]; J[k_]=(q_[0],q_[1],q_[2]+b_+" ",q_[3])
IN=[f"{p} {s}" for p in "RULS" for s in ("roofoff","back","table","kitchen","front","roofoff-family top","roofoff-night")]+["U bunks","R bunks","R bikes","U bikes","U under","U bath"]
# side graphics on some of the photos (the designer, 2026-12-29); the big page pictures stay plain white
ART={"S-joshua":"sierra","tow-parkway":"sierra","R-mesa":"sunset","tow-desert":"sunset","R-longleaf":"pines","U-boulders":"wolves","L-oregon":"topo","tow-trail":"compass"}
def blend(a): 
    r=subprocess.run([BL,"-b","--factory-startup","--python",a[0],"--",*a[1:]],cwd=R/"blender",capture_output=True,text=True,errors="replace",env={**os.environ,"KAM_GPU":os.environ.get("KAM_GPU","3060"),**({"KAM_GRAPHIC":g_} if (g_:=ART.get(next((x[9:] for x in a if x.startswith("out=base/")),""))) else {})}); ok="DONE" in r.stdout
    print(time.strftime("%H:%M"),"render"," ".join(a),"ok" if ok else (r.stdout+r.stderr)[-600:],flush=True)
def big(p,o,W):
    n=P.upload(p); im=P.run({"i":P.N("LoadImage",image=n),"m":P.N("UpscaleModelLoader",model_name="RealESRGAN_x4plus.safetensors"),"u":P.N("ImageUpscaleWithModel",upscale_model=["m",0],image=["i",0]),"s":P.N("ImageScaleBy",image=["u",0],upscale_method="lanczos",scale_by=.5),"save":P.N("SaveImage",images=["s",0],filename_prefix="kammper/big")}); k=W/im.width; im.resize((W,round(im.height*k)),Image.LANCZOS).save(o)
def renders(names):
    for n in names:
        if not (B/f"{n}-mask.png").exists(): s,a,*_=J[n]; blend([s,*a.split(),f"out=base/{n}","mask"])
    if len(names)==len(J):
        for a in IN: blend(["indoors.py",*a.split()])
        for p in "URLS":
            for k in "12": blend(["indoors.py",p,"pano"+k])
    print("RENDERS DONE",flush=True)
if __name__=="__main__":
    F.mkdir(exist_ok=True); B.mkdir(exist_ok=True); names=sys.argv[1:] or list(J); t=threading.Thread(target=renders,args=(names,)); t.start()
    for n in names:
        o=F/f"{n}.png"
        while not (B/f"{n}-mask.png").exists() and t.is_alive(): time.sleep(3)
        if o.exists() or not (B/f"{n}-mask.png").exists(): continue
        time.sleep(2); W,H_=Image.open(B/f"{n}.png").size; k=(1664*928/(W*H_))**.5; w,h=round(W*k/16)*16,round(H_*k/16)*16; words=J[n][2]
        if J[n][0]==T: words+=" Keep the hitch and the trailer attached to the car."
        P.paint(B/f"{n}.png",words,J[n][3],True,w,h,B/f"{n}-mask.png").save(F/f"{n}-s.png"); big(F/f"{n}-s.png",o,1440 if h>w else 2560); print(time.strftime("%H:%M"),"PHOTO",n,flush=True)
    t.join(); print("ALL DONE",flush=True)
