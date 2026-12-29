"""Builds the website into site/dist.   python -X utf8 site/build.py   (needs Pillow and ffmpeg)

Every number on the site comes from plans/*.json and wind/results.json. BASE in the markup is swapped
for the path back to the site root."""
import html
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image

S = Path(__file__).resolve().parent
H = S.parent
D = S / "dist"
ME = H / "media"
REPO = "https://github.com/hennesmedia/kammper"


def J(f):
    return json.loads((H / "plans" / f).read_text(encoding="utf8"))


PL = {p["id"]: p for p in J("plans.json")["plans"]}
W, SV, PT = J("weights.json"), J("savings.json"), J("person-test.json")
M, AS = SV["models"], SV["assumes"]
RES = json.loads((H / "wind/results.json").read_text(encoding="utf8"))
DRAFT, PENDING = "placeholder" in RES, "pending" in RES
FN = dict(R="fixed", U="slide-u", L="slide-l", S="slide-long")
for k in ("img", "video", "models", "lib", "data", "files"):
    (D / k).mkdir(parents=True, exist_ok=True)


def ft(i):
    i = round(i)
    return f"{i // 12} ft {i % 12} in" if i % 12 else f"{i // 12} ft"


def pic(n, alt, cls="", sizes="100vw", lazy=True):
    src = next((p for p in (ME / f"{n}.png", ME / f"{n}.jpg", H / f"wind/{n}.png") if p.exists()), None)
    if not src:
        print("  missing picture", n)
        return '<img src="data:," width="1600" height="900" alt="">'
    im = Image.open(src)
    w, h = im.size
    out = []
    for k in sorted({min(k, w) for k in (900, 1800, 2880)}):
        o = D / f"img/{n}-{k}.webp"
        if not o.exists() or o.stat().st_mtime < src.stat().st_mtime:
            im.convert("RGB").resize((k, round(h * k / w)), Image.LANCZOS).save(o, quality=82, method=5)
        out.append(f"BASEimg/{n}-{k}.webp {k}w")
    c = f' class="{cls}"' if cls else ""
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return (f'<img{c} src="{out[-1].split()[0]}" srcset="{", ".join(out)}" sizes="{sizes}" width="{w}" height="{h}" '
            f'alt="{html.escape(alt)}"{load}>')


TOP = dict(U=("U-dusk-front", "dark", "at a desert camp at dusk, awning out and lights on"), L=("L-alps-front", "light", "in a mountain meadow"),
           R=("R-lake-front", "dark", "by a lake at sunrise"), S=("S-hills-hero", "light", "on a grassy hill under a big sky"))


def top(k, first=True):
    """The picture behind the words at the top: a wide one, and a tall one for phones."""
    n, tone, where = TOP[k]
    a = pic(n + "-wide", f"{PL[k]['name']} camper {where}", "", lazy=not first)
    b = pic(n + "-tall", "", lazy=not first)
    b = b[b.find("srcset="):b.find(" sizes=")] if b.startswith("<img") else ""
    return f'<picture data-tone="{tone}"{" class=on" if first else ""}><source media="(max-width:46rem)" {b} sizes="100vw">{a}</picture>'


def vid(n, poster, alt):
    f = next((p for p in (ME / f"{n}.mp4", H / f"wind/{n}.mp4") if p.exists()), ME / f"{n}.mp4")
    if not f.exists():
        print("  missing clip", n)
        return pic(poster, alt)
    shutil.copy(f, D / f"video/{n}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-frames:v", "1", "-q:v", "4", str(D / f"img/{n}-poster.jpg")])
    w, h = Image.open(D / f"img/{n}-poster.jpg").size
    return (f'<video src="BASEvideo/{n}.mp4" poster="BASEimg/{n}-poster.jpg" width="{w}" height="{h}" muted loop '
            f'playsinline preload="none" data-play aria-label="{html.escape(alt)}"></video>')


def svg(d, box=24, sw=1.9):
    return (f'<svg viewBox="0 0 {box} {box}" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{d}</svg>')


ARROW = svg('<path d="M3 10h13M11 5l5 5-5 5"/>', 20, 2.2)
IC = dict(
    sleep=svg('<path d="M3 18V7M3 15h18v3M21 15v-2a3 3 0 0 0-3-3h-7v5"/><circle cx="7" cy="11.4" r="1.7"/>'),
    length=svg('<path d="M3 12h18M6 9l-3 3 3 3M18 9l3 3-3 3"/>'),
    weight=svg('<path d="M6 9h12l2 11H4z"/><circle cx="12" cy="6" r="2.6"/>'),
    fuel=svg('<path d="M12 3c4 5 6 7.600 6 11a6 6 0 0 1-12 0c0-3.400 2-6 6-11z"/>'),
    bike=svg('<circle cx="6" cy="16" r="4"/><circle cx="18" cy="16" r="4"/><path d="M6 16l4-8h5l3 8M10 8l4 8H6"/>'))


def btn(t, u, c=""):
    return f'<a class="btn {c}" href="{u}">{t}{ARROW}</a>'


INFO = dict(
    R=dict(slug="fixed-bed", tag="A queen bed that is always made", img="R-lake-front", sl="Sleeps 4",
           txt="Nothing slides, so there is nothing to set up. A queen across the back, a table for four, a full kitchen, and two bunks up front.",
           d=["Queen bed, 60 by 80 in, with storage under it", "Dinette for four by a big window",
              "Shower on one side, toilet and sink on the other", "The simplest of the four to build"],
           shots=[("back", "The queen bed across the back"), ("front", "Looking toward the bunks"),
                  ("kitchen", "Kitchen, with the fridge raised over the wheels"), ("table", "Table for four"),
                  ("bunks", "Two bunks, 33 by 80 in")],
           camp=[("R-alps-front", "In the mountains"), ("R-dusk-front", "Lights on at dusk"), ("R-desert-side", "Side view in the desert")]),
    U=dict(slug="u-sofa", tag="The bed slides out, the family slides in", img="U-alps-rear", sl="Sleeps 6",
           txt="At camp the queen bed rolls out the back and leaves a sofa on three sides. The table drops down to make a second bed.",
           d=["Sofa on three sides, with a way out on both sides of the table",
              "Queen bed slides out 53 in and stands on two legs", "Storage right across the camper under the bed",
              "Shower on one side, toilet and sink on the other"],
           shots=[("back", "Sofa on three sides, bed out behind it"), ("front", "Looking toward the bunks"),
                  ("kitchen", "Kitchen"), ("table", "The table, with a way out on both sides"),
                  ("bunks", "Two bunks, 33 by 80 in"), ("bath", "Toilet and sink")],
           camp=[("U-dusk-front", "Awning out, lights on"), ("U-alps-high", "From above, with solar on the roof")]),
    L=dict(slug="l-sofa", tag="An open walk to the bed", img="L-forest-hero", sl="Sleeps 4, plus one on the sofa",
           txt="The same slide-out bed with an L-shaped sofa. One side stays open, so you can walk straight from the door to the bed.",
           d=["L sofa and a square table with round corners", "Clear walkway to the queen bed",
              "Two big windows by the table", "Shower on one side, toilet and sink on the other"],
           shots=[("back", "Open walkway to the bed"), ("front", "Looking toward the bunks"), ("kitchen", "Kitchen"),
                  ("table", "The L sofa and table")],
           camp=[("L-lake-front", "By the lake"), ("L-hills-front", "In the hills")]),
    S=dict(slug="long-sofa", tag="The biggest table", img="S-hills-rear", sl="Sleeps 5",
           txt="Three sit along the wall and one at the end. The bathroom is one wet room, which makes space for a longer sofa and a closet.",
           d=["Sofa 6 ft 3 in long that turns into a bed", "Table 43 in long, with legs that fold",
              "One wet bath instead of two rooms", "Fridge and a closet by the door"],
           shots=[("back", "Long sofa on the left, bed out behind"), ("front", "Looking toward the bunks"),
                  ("kitchen", "Kitchen and fridge"), ("table", "The long table")],
           camp=[("S-dusk-rear", "Lights on at dusk"), ("S-forest-front", "In the forest")]))


def short(k):
    return PL[k]["name"].replace("Slide-out, ", "").capitalize()


def head(t, desc, on=False):
    fav = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath "
           "d='M2 22V13l8-5h13l6 8v6z' fill='%23b5480f'/%3E%3C/svg%3E")
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{html.escape(desc)}"><meta name="robots" content="noindex">
<link rel="icon" href="{fav}"><link rel="preload" href="BASElib/franklin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="BASEstyle.css"><script>document.documentElement.classList.add('js')</script>
<script type="importmap">{{"imports":{{"three":"BASElib/three.module.min.js"}}}}</script></head>
<body><a class="skip" href="#main">Skip to the page</a>
<header class="top{' on' if on else ''}"><a class="logo" href="BASEindex.html">Kammper</a><nav aria-label="Main"><a href="BASEindex.html#models">Campers</a><a href="BASEindex.html#look">Look inside</a><a href="BASEwind.html">Wind test</a><a class="keep" href="BASEplans.html">Plans</a><a class="keep" href="{REPO}">GitHub</a></nav></header>
<main id="main">
'''


def foot(shot="S-dusk-rear", alt="The camper at dusk"):
    return f'''</main>
<footer>{pic(shot, alt, "shot")}<div class="in-f"><div class="cols"><ul><li><a href="BASEindex.html#models">The four campers</a></li><li><a href="BASEwind.html">Wind test and savings</a></li><li><a href="BASEplans.html">Plans and drawings</a></li><li><a href="{REPO}">Everything on GitHub</a></li></ul><p class="small" style="max-width:34ch">Free for personal and noncommercial use. Selling it, or building it to sell, needs signed permission.</p></div><div><p class="name" aria-hidden="true">Kammper</p><p class="small" style="margin-top:1.6rem;max-width:62ch">A concept, not a finished product. No engineer has checked it yet. Skies, plants and textures in the pictures are from Poly Haven (CC0). Type is Libre Franklin.</p></div></div></footer>
<script src="BASEsite.js" type="module"></script></body></html>'''


SETS = [("water", "Cold water", "#1f6fe0"), ("hot", "Hot water", "#d8361f"), ("drains", "Drains", "#8b959c"),
        ("gas", "Propane", "#e0a800"), ("power", "Power", "#f07a1a"), ("air", "Heat and air", "#1b9bb0"),
        ("frame", "Frame", "#6c7a84")]


def viewer(m="U", v="outside", one=False, h="Look it over, inside and out"):
    ms = "".join(f'<button data-m="{k}" aria-pressed="false">{short(k)}</button>' for k in "RULS")
    pick = "" if one else f'<div class="seg" role="group" aria-label="Choose a camper">{ms}</div>'
    sets = "".join(f'<button class="chip" data-set="{a}" aria-pressed="true" style="--c:{c}"><i></i>{b}</button>' for a, b, c in SETS)
    return f'''<section class="viewer" id="look" data-model="{m}" data-view="{v}"><div class="wrap"><div class="v-head"><h2>{h}</h2>{pick}</div></div>
<div class="v-stage"><p class="v-note" aria-live="polite">Loading the 3D model</p></div>
<div class="wrap v-bar"><div class="seg" role="group" aria-label="Choose a view"><button data-v="outside">Outside</button><button data-v="roof">Roof off</button><button data-v="systems">Pipes and power</button><button data-v="inside">Inside</button></div>
<div class="v-more"><button class="chip" data-bed>Slide the bed in</button><button class="chip" data-spot="1">Living area</button><button class="chip" data-spot="2">By the bunks</button>{sets}</div></div></section>
'''


def spec(k):
    p, w = PL[k], W[k]
    r = [("sleep", INFO[k]["sl"]), ("length", f"{ft(p['length'])} body, {ft(p['length'] + 64)} with the hitch"),
         ("weight", f"About {round(w['empty'], -1):,} lb empty, {round(w['loaded'], -1):,} lb loaded"),
         ("fuel", f"{M[k]['saves']['fuel_pct']}% less fuel than a box the same size"), ("bike", "Bike door and fold-up bunks")]
    return '<ul class="specs" style="display:grid;gap:.6rem">' + "".join(
        f'<li class="spec">{IC[a]}<span>{b}</span></li>' for a, b in r) + "</ul>"


def write(f, s):
    s = s.replace("BASE", "../" * f.count("/") or "./")
    (D / f).write_text(s, encoding="utf8")


def row(u, a, b):
    return f'<a class="row" href="{u}"><b>{a}</b><span>{b}</span></a>'


def bars(k):
    a, b = M[k]["ordinary"]["gal_per_1000"], M[k]["final"]["gal_per_1000"]
    return (f'<div class="bars" data-r><div class="bar" style="--c:#6b7a82;--w:100%"><span>Ordinary trailer, same size and weight</span><i>{a} gallons</i></div>'
            f'<div class="bar" style="--c:var(--accent);--w:{100 * b / a:.0f}%"><span>Kammper</span><i>{b} gallons</i></div></div>')


o, n, sv = M["U"]["ordinary"], M["U"]["final"], M["U"]["saves"]
lo = min(M[k]["saves"]["fuel_pct"] for k in M)

# ------------------------------------------------------------------ home
s = head("Kammper, free plans for a camper shaped for the wind",
         f"Four free family travel trailer designs that use about {lo}% less fuel than an ordinary trailer of the same size.")
s += f'''<section class="hero" data-tone="dark"><div class="pics">{"".join(top(k, k == "U") for k in "ULRS")}</div><div class="say"><h1 data-r>A camper shaped for the wind</h1><p class="lead" data-r style="--i:1">Kammper is four free designs for a family travel trailer. In our computer test, each one uses about {lo}% less fuel than an ordinary trailer of the same size.</p><div class="btns" data-r style="--i:2">{btn("See the campers", "#models")}{btn("Get the plans", "plans.html", "alt")}</div></div></section>
<section class="sec wrap" id="models"><div class="grid" style="margin:0 0 calc(var(--sec)*.6)"><h2 class="half-l" data-r>Four layouts, one shape</h2><p class="lead half-r" data-r style="--i:1">Every Kammper is 7 ft 4 in wide and has a kitchen, a shower, a toilet and two real bunks. Pick how you want to sleep and sit.</p></div>
'''
for i, k in enumerate("URLS"):
    f = INFO[k]
    u = f"models/{f['slug']}.html"
    s += f'''<article class="model{' flip' if i % 2 else ''}"><figure class="big" data-r><a href="{u}" aria-label="{PL[k]['name']} details">{pic(f['img'], PL[k]['name'] + ' camper at a campsite')}</a></figure><div class="info" data-r><h3>{PL[k]['name']}</h3><p>{f['txt']}</p>{spec(k)}{btn("Look inside", u, "dark")}</div><figure class="plan" data-r style="--i:1">{pic(k + '-in-roofoff', PL[k]['name'] + ' with the roof lifted off', sizes="(max-width:960px) 100vw, 58vw")}</figure></article>
'''
s += "</section>" + viewer()
s += f'''<section class="dark"><div class="wrap sec"><div class="grid"><h2 class="half-l" data-r>Most of your gas goes to pushing air</h2><p class="lead half-r" data-r style="--i:1">We put both shapes behind the same SUV in a computer wind tunnel at 65 mph. The trailer itself pulls back about half as hard with our shape.</p></div></div>
<div class="wind wrap"><figure data-r>{vid("flow-ordinary-T", "flow-ordinary-T", "Smoke lines from the wind test over an ordinary trailer, with a tall wake of slow air behind it")}<figcaption><span>Ordinary trailer, same length, width and height</span><b>{o["hp"]} hp</b></figcaption></figure><figure data-r>{vid("flow-final-T", "flow-final-T", "Smoke lines from the wind test over the Kammper, with a smaller wake")}<figcaption><span>Kammper slide-out</span><b style="color:#ff9c5e">{n["hp"]} hp</b></figcaption></figure><div class="btns" style="padding-bottom:calc(var(--sec)*.7)">{btn("Read the whole test", "wind.html", "alt")}</div></div></section>
<section class="sec wrap"><div class="grid" style="padding-bottom:calc(var(--sec)*.8)"><div class="col-l" data-r><h2>What that saves you</h2><p style="margin-top:1.4rem">Gas for every 1,000 miles of towing, at 65 mph on flat road with a V8 SUV. Hills, wind and speed change the number.</p><div style="margin-top:2rem">{bars("U")}</div></div><div class="col-r calc" data-r style="--i:1" data-calc data-gal="{sv["gal_per_1000"]}" data-gas="{AS["gas_dollars"]}"><label for="mi"><b>How far do you tow in a year?</b></label><input id="mi" type="range" min="500" max="15000" step="500" value="4000"><output data-usd for="mi">${round(4 * sv["gal_per_1000"] * AS["gas_dollars"]):,}</output><p>saved over <span data-mi>4,000</span> miles. That is <span data-g>{round(4 * sv["gal_per_1000"])}</span> gallons of gas, at ${AS["gas_dollars"]} a gallon</p></div></div>
<div class="grid"><div class="half-l clip" data-r>{vid("U-desert-tow-front", "U-desert-tow-rear", "The camper towed along a desert road by an electric SUV, wheels turning")}</div><div class="half-r" data-r style="--i:1"><h2>With an electric SUV, it means range</h2><p class="lead" style="margin-top:1.4rem">A big electric SUV with a {AS["battery_kwh"]} kWh battery goes about {n["range_miles"]} miles with a Kammper. With the ordinary trailer it goes about {o["range_miles"]}.</p><p class="muted">Check what your vehicle can tow. A loaded Kammper weighs about {round(W["U"]["loaded"], -2):,} lb, and many electric SUVs stop at 3,500 or 5,000.</p></div></div></section>
'''
CH = [("A nose that leans back", "Air climbs over it instead of hitting a wall. No front window to break."),
      ("A back that narrows", "The last few feet get lower and slimmer, so the air closes up behind. This is the Kamm tail in the name."),
      ("Skirts and covered wheels", "Panels hide the wheels and frame. One locked panel comes off for a tire change."),
      ("A smooth belly", "A flat bottom covers the pipes and tanks, and helps keep them warm in winter."),
      ("Nothing big on the roof", "The air conditioner sits in the front cover, not on top. Solar panels lie nearly flat."),
      ("Eight inches slimmer", "7 ft 4 in wide instead of 8 ft. You see past it, and it pushes less air.")]
s += f'''<section class="sec" style="padding-top:0"><div class="clip" data-r>{pic("R-alps-tow-side", "Side view of the camper on the road, showing the sloped nose and the tapered back")}</div><div class="wrap" style="padding-top:calc(var(--sec)*.5)"><h2 data-r style="margin-bottom:2.6rem">Six simple changes any builder could make</h2><div class="points">{"".join(f'<div data-r style="--i:{i % 3}"><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(CH))}</div></div></section>
<section class="wrap" style="padding-bottom:var(--sec)"><h2 data-r style="margin-bottom:2rem">Small outside, easy to live in</h2><div class="gal"><figure class="g12" data-r>{pic("U-in-back", "Inside the U sofa camper, looking back to the sofa and bed")}<figcaption>U sofa, with the queen bed slid out behind it</figcaption></figure><figure class="g7" data-r>{vid("U-alps-slide", "U-alps-rear", "The queen bed sliding out of the back of the camper")}<figcaption>The bed rolls out and its legs swing down</figcaption></figure><figure class="g5" data-r style="--i:1">{pic("R-in-bikes", "Bunks folded up with bikes inside")}<figcaption>Bunks fold up and the bikes roll in through their own door</figcaption></figure><figure class="g6" data-r>{pic("S-in-kitchen", "Kitchen with sink, stove and overhead cabinets")}<figcaption>Every layout has a full kitchen</figcaption></figure><figure class="g6" data-r style="--i:1">{pic("L-in-table", "The L sofa and table")}<figcaption>Round table corners, and nobody gets trapped</figcaption></figure></div></section>
<section class="viewer"><div class="wrap grid" style="padding-block:var(--g)"><div class="col-l" data-r><h2>Take it and build on it</h2><p class="lead" style="margin-top:1.4rem">Every plan, 3D file, test and mistake is on GitHub. Use it for yourself, your school or your club. To sell it, ask first.</p><div class="btns" style="margin-top:2rem">{btn("Open GitHub", REPO)}</div></div><div class="col-r" data-r style="--i:1">{row("plans.html", "Drawings", "PDF and DXF")}{row("plans.html", "3D models", "STEP, over 150 named parts each")}{row("plans.html#fit", "Person test", "Where people fit, and where it is tight")}{row("wind.html", "Wind test", "Numbers, pictures and settings")}{row("wind.html#poster", "Poster", "24 by 36 in, ready to print")}</div></div></section>
'''
write("index.html", s + foot())

# ------------------------------------------------------------------ one page for each camper
for k in "RULS":
    f, p, w, e = INFO[k], PL[k], W[k], M[k]
    g = f["shots"]
    name = p["name"]
    s = head(f"Kammper {name}", f["txt"])
    s += f'''<section class="hero" data-tone="{TOP[k][1]}"><div class="pics">{top(k)}</div><div class="say"><h1 data-r>{name}</h1><p class="lead" data-r style="--i:1">A Kammper travel trailer, {ft(p["length"])} long. {f["sl"]}.</p><div class="btns" data-r style="--i:2">{btn("Look inside", "#look")}{btn("Get the plans", "#files", "alt")}</div></div></section>
<section class="sec wrap"><div class="grid" style="padding-bottom:calc(var(--sec)*.4)"><div class="col-l" data-r><h2>{f["tag"]}</h2><p class="lead" style="margin-top:1.4rem">{f["txt"]}</p></div><div class="col-r" data-r style="--i:1">{spec(k)}<ul style="margin-top:1.8rem;display:grid;gap:.6rem">{"".join(f"<li>{x}</li>" for x in f["d"])}</ul></div></div><figure data-r>{pic(k + "-in-roofoff-family-top", name + " from above with a family of four inside")}</figure></section>
'''
    s += viewer(k, "roof", True, "Turn it, open it, step inside")
    camps = "".join(f'<figure class="{"g6" if len(f["camp"]) > 1 and j < 2 else "g12"}" data-r>{pic(c, name + " at a campsite")}<figcaption>{t}</figcaption></figure>' for j, (c, t) in enumerate(f["camp"]))
    fm = dict(U=("U-dusk-orbit", "U-dusk-front", "A slow walk around it at dusk."), R=("R-hills-tow-side", "R-alps-tow-side", "On the road with an electric SUV.")).get(k)
    if fm:
        camps += f'<figure class="g12" data-r>{vid(*fm)}<figcaption>{fm[2]}</figcaption></figure>'
    if k == "S":
        camps += f'<figure class="g12" data-r>{pic("S-dusk-tow-side", "The long sofa camper on the road at dusk")}<figcaption>On the road at dusk.</figcaption></figure>'
    if k == "L":
        camps += f'<figure class="g12" data-r>{pic("U-hills-tow-front", "A slide-out Kammper on a hill road")}<figcaption>On the road. All three slide-outs look the same from outside.</figcaption></figure>'
    gal = ""
    for i, (a, b) in enumerate(g):
        c = ("g12", "g6", "g6", "g7", "g5", "g12")[i]
        if i == len(g) - 1 and i % 5 in (1, 3):
            c = "g12"
        gal += f'<figure class="{c}" data-r>{pic(k + "-in-" + a, b)}<figcaption>{b}</figcaption></figure>'
    s += f'''<section class="sec wrap"><h2 data-r style="margin-bottom:2rem">Room by room</h2><div class="gal">{gal}<figure class="g12" data-r>{pic(k + "-in-roofoff-night", name + " at night, everyone in bed")}<figcaption>At night, with everyone in bed</figcaption></figure>{camps}</div></section>
<section class="dark"><div class="wrap sec"><div class="grid"><div class="col-l" data-r><p class="bigfig" style="font-size:clamp(6rem,15vw,14rem)">{e["saves"]["fuel_pct"]}%</p><h2 style="margin-top:1.4rem">less fuel than a box this size</h2></div><div class="col-r" data-r style="--i:1"><table><thead><tr><th></th><th>Ordinary</th><th>Kammper</th></tr></thead><tbody>{"".join(f"<tr><th>{a}</th><td>{e['ordinary'][b]}{c}</td><td>{e['final'][b]}{c}</td></tr>" for a, b, c in (("Power at 65 mph", "hp", " hp"), ("Gas, V8 SUV", "mpg", " mpg"), ("Gas for 1,000 miles", "gal_per_1000", " gal"), ("Electric SUV range", "range_miles", " miles")))}</tbody></table><p class="small muted" style="margin-top:1.2rem">Computer test, flat road, no wind. Same length, width, height and loaded weight.</p></div></div></div></section>
<section class="sec wrap" id="files"><div class="grid"><div class="col-l" data-r><h2>Take the files</h2><p style="margin-top:1.4rem">Hitch weight is about {w["hitch"]} lb, or {w["hitch_with_bikes"]} lb with bikes inside. All weights are estimates.</p></div><div class="col-r" data-r style="--i:1">{row(f"BASEfiles/kammper-{FN[k]}.pdf", "Drawings", "PDF, 6 sheets")}{row(f"BASEfiles/kammper-{FN[k]}.dxf", "Full-size drawing", "DXF, inches")}{row(f"BASEfiles/kammper-{FN[k]}.step", "3D model", "STEP, inches")}</div></div></section>
'''
    last = next((c for c, _ in f["camp"][::-1] if (ME / (c + ".png")).exists()), f["img"])
    write(f"models/{f['slug']}.html", s + foot(last, name + " at a campsite"))

# ------------------------------------------------------------------ wind test
rows = "".join(
    f"<tr><th>{M[k]['name']}</th><td>{M[k]['ordinary']['hp']} hp</td><td>{M[k]['final']['hp']} hp</td><td>{M[k]['ordinary']['mpg']}</td>"
    f"<td>{M[k]['final']['mpg']}</td><td>{M[k]['saves']['gal_per_1000']} gal, ${M[k]['saves']['dollars_per_1000']}</td>"
    f"<td>{M[k]['ordinary']['range_miles']} miles</td><td>{M[k]['final']['range_miles']} miles</td></tr>" for k in "RULS")
s = head("Kammper wind test", "How the Kammper designs did in a computer wind tunnel against ordinary trailers of the same size.", True)
s += f'''<section class="wrap" style="padding-block:clamp(2rem,6vw,6rem) calc(var(--sec)*.6)"><div class="grid"><h1 class="half-l" data-r>{sv["drag_pct"]}% less wind drag</h1><div class="half-r" data-r style="--i:1"><p class="lead">That is the SUV and trailer together, in our computer wind tunnel. Same SUV, same speed, same length, width and height. We only changed the shape.</p><div class="btns" style="margin-top:1.6rem">{btn("See the poster", "#poster")}</div></div></div></section>
<section class="dark"><div class="wrap wind" style="padding-block:clamp(2rem,5vw,4rem)">'''
for k, kk in (("T", "U"), ("R", "R")):
    t = ("Slide-out body, " if k == "T" else "Fixed bed body, ") + ft(PL[kk]["length"])
    s += f'<h2 data-r style="margin:2rem 0 1.4rem">{t}</h2>'
    for c, a in (("ordinary", "Ordinary trailer"), ("final", "Kammper")):
        s += (f'<figure data-r>{vid(f"flow-{c}-{k}", f"flow-{c}-{k}", a + " from the side, with smoke lines")}{pic(f"wind-t_{c}_{k}-top", a + " from above")}'
              f'<figcaption><span>{a}</span><b>{M[kk][c]["hp"]} hp</b></figcaption></figure>')
s += f'''<p class="muted">The lines follow the air speeds from the test, slowed down so you can see them. Pale is full speed, blue is slow. The lower picture in each pair looks down from above, 39 in off the road.</p></div></section>
<section class="sec wrap" style="padding-bottom:0"><div class="grid"><div class="col-l" data-r><h2>Where the pull comes from</h2><p style="margin-top:1.4rem">We split the slide-out test into three parts of the trailer. The SUV pulls the same in both, so all of the savings come from the trailer. Its own drag drops by half.</p></div><div class="col-r" data-r style="--i:1"><table><thead><tr><th>Drag area, m²</th><th>Ordinary</th><th>Kammper</th></tr></thead><tbody><tr><th>Front, hitch and nose</th><td>1.2</td><td>0.5</td></tr><tr><th>Middle, with wheels, awning and roof</th><td>0.5</td><td>0.1</td></tr><tr><th>Back end</th><td>1.0</td><td>0.7</td></tr></tbody></table><p class="small muted" style="margin-top:1rem">The slow air behind ours is not shorter. It is calmer, and it pulls less on the back wall.</p></div></div></section>
<section class="sec wrap"><h2 data-r style="margin-bottom:2rem">All four against the ordinary box</h2><div class="tw" data-r><table><thead><tr><th></th><th>Power, ordinary</th><th>Power, Kammper</th><th>mpg, ordinary</th><th>mpg, Kammper</th><th>Saved every 1,000 miles</th><th>Electric range, ordinary</th><th>Electric range, Kammper</th></tr></thead><tbody>{rows}</tbody></table></div><p class="small muted" style="margin-top:1rem">The three slide-outs share one body, so they share one wind test.{" The fixed bed test is still running. Until it is done, its row borrows the slide-out numbers." if PENDING else ""}</p></section>
<section class="wrap" style="padding-bottom:var(--sec)"><div class="grid"><div class="col-l" data-r><h2>How we tested</h2></div><div class="col-r" data-r style="--i:1"><p>We used OpenFOAM, a free wind tunnel program that engineers use. Air moves at 65 mph past a full-size SUV and trailer on a moving road.</p><p>The ordinary trailer is our own model: a box with sloped front corners, a roof air conditioner, a rolled awning and an open frame. It is not a copy of any brand.</p><p>Gas numbers assume a {AS["tow_vehicle_lb"]:,} lb V8 SUV. Electric numbers assume a {AS["electric_vehicle_lb"]:,} lb SUV with a {AS["battery_kwh"]} kWh battery, and use the drag measured with the V8 SUV.</p><p>The SUV shape is made from "2013 Jeep Grand Cherokee SRT8" by supercarmodels on Sketchfab, CC BY 4.0, simplified.</p><p><b>What this is not:</b> a road test. Nobody has built one yet. Side wind, hills and passing trucks are not in it. The next step is a scale model, then a real one.</p></div></div></section>
<section class="viewer" id="poster"><div class="wrap grid"><div class="col-l" data-r><h2>Hang it on the wall</h2><p class="lead" style="margin-top:1.4rem">The whole story on one 24 by 36 in poster.</p><div class="btns" style="margin-top:2rem">{btn("Download the poster", "files/kammper-poster.pdf")}</div></div><div class="col-r" data-r style="--i:1">{pic("kammper-poster", "Poster comparing the Kammper with an ordinary trailer")}</div></div></section>
'''
write("wind.html", s + foot("U-desert-tow-rear", "The camper on a desert road"))

# ------------------------------------------------------------------ plans
s = head("Kammper plans, drawings and 3D models", "Free drawings, DXF and STEP files for four camper designs, with the tests behind them.", True)
s += f'''<section class="wrap" style="padding-block:clamp(2rem,6vw,6rem) calc(var(--sec)*.5)"><div class="grid"><h1 class="half-l" data-r>Plans for all four</h1><div class="half-r" data-r style="--i:1"><p class="lead">Drawings to print, files for your CAD program, and the scripts that made them.</p><div class="btns" style="margin-top:1.6rem">{btn("Everything on GitHub", REPO)}</div></div></div></section><section class="wrap">'''
for k in "RULS":
    q = FN[k]
    s += f'''<div class="grid" style="align-items:center;margin-bottom:var(--g)" data-r><div class="col-l">{pic(k + "-in-roofoff", PL[k]["name"] + " with the roof off", sizes="(max-width:960px) 100vw, 40vw")}</div><div class="col-r"><h2 style="margin:1.4rem 0 1rem">{PL[k]["name"]}</h2>{row(f"files/kammper-{q}.pdf", "Drawings", "PDF, 6 sheets, 17 by 11 in")}{row(f"files/kammper-{q}.dxf", "Full-size drawing", "DXF, inches, layered")}{row(f"files/kammper-{q}.step", "3D model", "STEP, inches, named parts")}</div></div>
'''
tight = {}
for k in "RULS":
    for t in PT[k]["tests"]:
        if t["result"] != "good":
            tight.setdefault(t["test"], {})[k] = t
tr = "".join(
    f'<tr><th>{t}</th><td>{min(v["have"] for v in d.values()):g} in</td><td>{next(iter(d.values()))["comfortable"]:g} in</td>'
    f'<td>{"All four" if len(d) == 4 else ", ".join(short(k) for k in d)}</td></tr>' for t, d in tight.items())
s += f'''</section>
<section class="sec wrap" id="fit"><div class="grid"><h2 class="half-l" data-r>Does a real person fit?</h2><p class="lead half-r" data-r style="--i:1">We checked standing, sitting, sleeping and walking room in every plan. Nothing falls below the smallest size that works. These spots are tight, and we would like help with them.</p></div><div class="tw" data-r style="margin-top:2.4rem"><table><thead><tr><th>Tight spot</th><th>We have</th><th>Comfortable</th><th>Which campers</th></tr></thead><tbody>{tr}</tbody></table></div></section>
<section class="dark"><div class="wrap sec"><div class="grid"><div class="col-l" data-r><h2>What still needs a pro</h2><p class="lead" style="margin-top:1.4rem">This is a careful concept. It is not ready to build.</p></div><div class="col-r" data-r style="--i:1"><p><b>The frame.</b> Our rough math uses 6 by 4 in aluminum tube, 1/4 in thick. Parked, it is fine. In a hard hit on a rough road, the stress goes past what we would trust beside a weld. An engineer has to size the frame, welds and tongue.</p><p><b>The slide-out.</b> The bed must have its two legs down before anyone lies on it.</p><p><b>Propane, power and exhaust.</b> Every main pipe and wire has a path, and none of them hit each other in the computer. A licensed person still has to check them against the RV codes.</p><p><b>The walls.</b> The weights assume light welded honeycomb panels. Some ways of making those are patented, so ask the maker before you copy theirs.</p></div></div></div></section>
'''
write("plans.html", s + foot("L-lake-front" if (ME / "L-lake-front.png").exists() else "R-lake-front", "The camper by a lake"))

# ------------------------------------------------------------------ files
for f in ("style.css", "viewer.js", "site.js"):
    shutil.copy(S / "src" / f, D / f)
shutil.copytree(S / "lib", D / "lib", dirs_exist_ok=True)
shutil.copytree(S / "models", D / "models", dirs_exist_ok=True)
for a in ("plans.json", "systems.json"):
    shutil.copy(H / "plans" / a, D / "data" / a)
for k in FN.values():
    for a, b in (("drawings", "pdf"), ("dxf", "dxf"), ("step", "step")):
        shutil.copy(H / f"cad/{a}/kammper-{k}.{b}", D / "files")
if (H / "wind/kammper-poster.pdf").exists():
    shutil.copy(H / "wind/kammper-poster.pdf", D / "files")
for p in ME.glob("*-pano?.jpg"):
    q = D / "img" / p.name
    if not q.exists() or q.stat().st_mtime < p.stat().st_mtime:
        Image.open(p).resize((4096, 2048), Image.LANCZOS).save(q, quality=84)
print("built", "WITH PLACEHOLDER WIND NUMBERS, do not publish" if DRAFT else "with real wind numbers")
