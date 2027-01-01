"""Builds the website into site/dist.   python -X utf8 site/build.py   (needs Pillow and ffmpeg)

Every number on the site comes from plans/*.json and wind/results.json. BASE in the markup is swapped
for the path back to the site root."""
import html
import os
import json
import shutil
import subprocess
import re
from pathlib import Path

from PIL import Image

import pages2 as P2
import savings as SA
import offroad as OR
import topview as TV
import brandpage as BP

S = Path(__file__).resolve().parent
H = S.parent
D = S / "dist"
ME = H / "media"
REPO = "https://github.com/hennesmedia/kammper"  # public since 2026-12-30
SET = json.loads((S / "settings.json").read_text(encoding="utf8"))
PAGES = []
MAKER = {"@type": "Organization", "name": "Hennes Media", "url": "https://www.hennesmedia.com/"}
REPO_LI = f'<li><a href="{REPO}">GitHub</a></li>' if REPO else ""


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


NICE = {"U-maple": "family-travel-trailer-shaded-campground-summer", "home-wide": "aerodynamic-travel-trailer-blue-ridge-campsite-dusk", "home-tall": "aerodynamic-travel-trailer-campfire-dusk", "R-top-wide": "fixed-bed-travel-trailer-river-campsite-fall", "L-top-wide": "l-sofa-travel-trailer-beach-dunes", "S-top-wide": "long-sofa-travel-trailer-desert-boulders", "U-top-wide": "u-sofa-travel-trailer-mountain-lake",
        "silverado-front": "silverado-ev-towing-travel-trailer-desert", "silverado-side": "silverado-ev-towing-travel-trailer-side", "silverado-rear": "silverado-ev-towing-travel-trailer-dusk", "U-in-bikes-film": "travel-trailer-bunks-folded-up-bikes-inside",
        "tow-pickup": "electric-pickup-towing-aerodynamic-travel-trailer", "tow-desert": "electric-suv-towing-travel-trailer-desert", "tow-parkway": "electric-suv-towing-travel-trailer-mountains", "tow-coast": "electric-suv-towing-travel-trailer-coast", "tow-night": "electric-suv-towing-travel-trailer-night"}


def pic(n, alt, cls="", sizes="100vw", lazy=True):
    src = next((p for p in (ME / f"final/{n}.png", ME / f"{n}.png", ME / f"{n}.jpg", *([ME / f"base/{n}.png"] if os.environ.get("DRAFT") else []), H / f"wind/{n}.png") if p.exists()), None)
    if not src:
        print("  missing picture", n)
        return '<img src="data:," width="1600" height="900" alt="">'
    im = Image.open(src)
    w, h = im.size
    n = NICE.get(n, n)
    out = []
    for k in sorted({min(k, w) for k in (900, 1800, 2880) + ((4800,) if n.endswith("-top") else ())}):
        o = D / f"img/{n}-{k}.webp"
        if not o.exists() or o.stat().st_mtime < src.stat().st_mtime:
            o.parent.mkdir(parents=True, exist_ok=True)
            im.convert("RGB").resize((k, round(h * k / w)), Image.LANCZOS).save(o, quality=82, method=5)
        out.append(f"BASEimg/{n}-{k}.webp {k}w")
    c = f' class="{cls}"' if cls else ""
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return (f'<img{c} src="{out[-1].split()[0]}" srcset="{", ".join(out)}" sizes="{sizes}" width="{w}" height="{h}" '
            f'alt="{html.escape(alt)}"{load}>')


TOP = dict(U=("U-top", "light", "by a mountain lake"), L=("L-top", "light", "behind the dunes on a barrier island"),
           R=("R-top", "light", "beside a river in the fall"), S=("S-top", "light", "among granite boulders"), H=("home", "light", "at a mountain campsite at dusk with every light glowing"))


def day():
    """The living hero: a day at the lake (tools/daypage.py makes the pictures, site/day/day.js plays them). The still under it shows first, and stays if the film can't run."""
    web = ME / "day/web"
    shutil.copytree(web, D / "day", dirs_exist_ok=True); shutil.copy(H / "site/day/day.js", D / "day/day.js")
    return ('<div class="pics"><img src="BASEday/noon.webp" width="2048" height="1142" fetchpriority="high" alt="The slide-out Kammper travel trailer with its awning out beside a mountain lake">'
            '<script>(()=>{const q=new URLSearchParams(location.search).get("h"),h=q===null?new Date().getHours():+q;document.querySelector(".day img").src="BASEday/"+(h<5||h>=22?"night":h<7?"sunrise":h<10?"morning":h<16?"noon":h<19?"golden":"sunset")+".webp"})()</script><canvas aria-hidden="true"></canvas></div>'
            '<button class="ctl" type="button" data-play aria-label="Pause the moving picture"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-pause" d="M7 5h3.6v14H7zM13.4 5H17v14h-3.6z"/><path class="i-play" d="M8 4.8v14.4L19.5 12z"/></svg></button><script src="BASEday/day.js" defer></script>')


def film():
    """The launch film: a button in the hero opens it over the whole screen, with sound. Without JavaScript the link opens the file. Keep the file under 24 MB: pub-online.sh shrinks bigger ones and drops their sound."""
    shutil.copy(ME / "film/kammper-film.mp4", D / "video/kammper-film.mp4")
    return ('<a class="btn play" href="BASEvideo/kammper-film.mp4" data-film><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>Watch the launch video</a>',
            '<dialog class="film" aria-label="The Kammper film"><video controls playsinline preload="none" width="1920" height="1080" src="BASEvideo/kammper-film.mp4"></video><button type="button" class="film-x" aria-label="Close the film"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M6 6l12 12M18 6 6 18"/></svg></button></dialog>')


def top(k, first=True):
    """The picture behind the words at the top: a wide one, and a tall one for phones."""
    n, tone, where = TOP[k]
    a = pic(n + "-wide", f"{PL[k]['name'] if k in PL else 'Kammper aerodynamic'} travel trailer {where}", "", lazy=not first)
    b = pic(n + "-tall", "", lazy=not first)
    b = b[b.find("srcset="):b.find(" sizes=")] if b.startswith("<img") else ""
    return f'<picture data-tone="{tone}"{" class=on" if first else ""}><source media="(max-width:46rem)" {b} sizes="100vw">{a}</picture>' + (mov(n + "-wide", "", "hv") if first else "")


def mov(n, alt, cls=""):
    """The moving version of a photo, when tools/clips.py has made one. It starts from the same picture."""
    f = ME / f"clips/{n}.mp4"
    if not f.exists():
        return "" if cls else pic(n, alt)
    m = NICE.get(n, n)
    shutil.copy(f, D / f"video/{m}.mp4")
    pic(n, alt)
    src = Image.open(ME / f"final/{n}.png").width
    c = f' class="{cls}"' if cls else ""
    return (f'<video{c} src="BASEvideo/{m}.mp4" poster="BASEimg/{m}-{min(1800, src)}.webp" width="1920" height="1080" muted loop playsinline preload="none" data-play '
            + ('aria-hidden="true"' if cls else f'aria-label="{html.escape(alt)}"') + '></video>')


def smoke(k, views=("side",), cls=""):
    """The wind films, ordinary trailer first: k = T (slide-outs) or R (fixed bed)"""
    m = M["R" if k == "R" else "U"]; o = ""
    for c, a in (("ordinary", "Ordinary trailer"), ("final", "Kammper")):
        o += f'<figure data-r>' + "".join(vid(f"flow-{'top-' if v == 'top' else ''}{c}-{k}", "", f"{a} in the wind test, smoke lines seen from {'above' if v == 'top' else 'the side'}") for v in views) + f'<figcaption><span>{a}</span><b>{m[c]["hp"]} hp</b></figcaption></figure>'
    return f'<div class="wind {cls}">{o}</div>'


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


def see(k):
    """The button that opens a camper's own page."""
    return "See the " + dict(R="fixed bed", U="U sofa", L="L sofa", S="long sofa")[k] + " camper"


def btn(t, u, c=""):
    return f'<a class="btn {c}" href="{u}">{t}{ARROW}</a>'


INFO = dict(
    R=dict(slug="fixed-bed", tag="A queen bed that is always made", img="R-lake", sl="Sleeps 4",
           txt="Nothing slides, so there is nothing to set up. A queen across the back, a table for four, a full kitchen, and two bunks up front.",
           d=["Queen bed, 60 by 80 in, with storage under it", "Dinette for four by a big window",
              "Shower on one side, toilet and sink on the other", "The simplest of the four to build", "Wide window behind the bed", "Drawers under both dinette seats", "Pull-down shades on every window", "Two steps fold away behind a flush door, with a light under each one"],
           shots=[("back", "The queen bed across the back"), ("front", "Looking toward the bunks"),
                  ("kitchen", "Kitchen, with the tall fridge raised over the wheels"), ("table", "Table for four"),
                  ("bunks", "Two bunks, 33 by 80 in")],
           camp=[("R-lake", "Sunrise by a mountain lake"), ("R-longleaf", "Bikes out under the longleaf pines"), ("R-mesa", "High desert, lights down low")], road=("silverado-side", "A slide-out Kammper behind a Silverado EV. The fixed bed is 21 in longer")),
    U=dict(slug="u-sofa", tag="The bed slides out, the family slides in", img="U-lakepines", sl="Sleeps 6",
           txt="At camp the queen bed rolls out the back and leaves a sofa on three sides. The table drops down to make a second bed.",
           d=["Sofa on three sides, with a way out on both sides of the table",
              "Queen bed slides out 53 in and stands on two legs", "Storage right across the camper under the bed",
              "Shower on one side, toilet and sink on the other", "Wide window over the pillows, and cabinets above the bed", "Drawers and a lift-up bin under the seats", "Pull-down shades on every window", "Two steps fold away behind a flush door, with a light under each one"],
           shots=[("back", "Sofa on three sides, bed out behind it"), ("front", "Looking toward the bunks"),
                  ("kitchen", "Kitchen"), ("table", "The table, with a way out on both sides"),
                  ("bunks", "Two bunks, 33 by 80 in"), ("bath", "Toilet and sink"), ("bed", "The queen bed at night, slid out the back")],
           camp=[("U-maple", "Summer at a family campground"), ("U-lakepines", "Card game by the lake"), ("U-redwoods", "Morning in the redwoods"), ("U-boulders", "Dusk among the boulders")], road=("silverado-rear", "Behind a Silverado EV at dusk")),
    L=dict(slug="l-sofa", tag="An open walk to the bed", img="L-liveoak", sl="Sleeps 4, plus one on the sofa",
           txt="The same slide-out bed with an L-shaped sofa. One side stays open, so you can walk straight from the door to the bed.",
           d=["L sofa and a square table with round corners", "Clear walkway to the queen bed",
              "Two big windows by the table", "Shower on one side, toilet and sink on the other", "Wide window over the pillows, and cabinets above the bed", "Drawers and a lift-up bin under the seats", "Pull-down shades on every window", "Two steps fold away behind a flush door, with a light under each one"],
           shots=[("back", "Open walkway to the bed"), ("front", "Looking toward the bunks"), ("kitchen", "Kitchen"),
                  ("table", "The L sofa and table")],
           camp=[("L-oregon", "A windy bluff over the Pacific"), ("L-liveoak", "Dinner under the live oaks")], road=("silverado-front", "A slide-out Kammper behind a Silverado EV")),
    S=dict(slug="long-sofa", tag="The biggest table", img="S-parkway", sl="Sleeps 5",
           txt="Three sit along the wall and one at the end. The bathroom is one wet room, which makes space for a longer sofa and a closet.",
           d=["Sofa 6 ft 3 in long that turns into a bed", "Table 43 in long, with legs that fold",
              "One wet bath instead of two rooms", "Fridge and a closet by the door", "Wide window over the pillows, and cabinets above the bed", "Drawers and a lift-up bin under the seats", "Pull-down shades on every window", "Two steps fold away behind a flush door, with a light under each one"],
           shots=[("back", "Long sofa on the left, bed out behind"), ("front", "Looking toward the bunks"),
                  ("kitchen", "Kitchen and fridge"), ("table", "The long table")],
           camp=[("S-parkway", "Rhododendron season"), ("S-joshua", "Sunset with the Joshua trees")], road=("silverado-side", "A slide-out Kammper behind a Silverado EV")))



def logo():
    """The full name from site/brand/logo. Its gray part takes the text color, so it is the color version on light and the white-and-orange one on dark."""
    t = (S / "brand/logo/kammper-name-color.svg").read_text(encoding="utf8")
    t = re.sub(r"<title>.*?</title>", "", t).replace("#3e4245", "currentColor")
    return t.replace("<svg ", '<svg aria-hidden="true" ', 1)


LOGO = logo()


def short(k):
    return PL[k]["name"].replace("Slide-out, ", "").capitalize()


def head(t, desc, on=False, path="index.html", img="home-wide", ld=(), extra=""):
    """Everything search engines and link previews read. The address and the go-ahead come from settings.json."""
    url, e = SET["url"].rstrip("/"), html.escape
    here = f"{url}/{'' if path == 'index.html' else path.removesuffix('.html')}"  # Cloudflare serves pages without .html
    PAGES.append(here)
    src = next((p for p in (ME / f"final/{img}.png", ME / f"{img}.png") if p.exists()), None)
    og = f"{NICE.get(img, img)}-share.jpg"
    if src:
        im = Image.open(src).convert("RGB")
        w, h = im.size
        c = round(w * 630 / 1200)
        im.crop((0, max(0, h - c), w, h)).resize((1200, 630), Image.LANCZOS).save(D / "img" / og, quality=84)
    if path == "index.html" and (ME / "final/silverado-front.png").exists():      # the card people see when the link is texted: electric truck and camper, close up
        og = "ev-travel-trailer-kammper-share.jpg"
        im = Image.open(ME / "final/silverado-front.png").convert("RGB"); k = im.width / 1920
        im.crop([round(v * k) for v in (500, 240, 1800, 922)]).resize((1200, 630), Image.LANCZOS).save(D / "img" / og, quality=88)
    m = '<meta name="robots" content="index, follow, max-image-preview:large, noai, noimageai"><meta name="tdm-reservation" content="1"><meta name="tdm-policy" content="/ai.txt">' if SET["public"] else '<meta name="robots" content="noindex, noai, noimageai"><meta name="tdm-reservation" content="1"><meta name="tdm-policy" content="/ai.txt">'
    if SET.get("google_verify"): m += f'<meta name="google-site-verification" content="{SET["google_verify"]}">'  # keep: Google checks it again now and then
    if url:
        m += f'<link rel="canonical" href="{here}"><meta property="og:url" content="{here}"><meta property="og:image" content="{url}/img/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="The Kammper travel trailer"><meta name="twitter:image" content="{url}/img/{og}"><meta name="twitter:card" content="summary_large_image">'
    crumb = [] if path == "index.html" or not url else [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Kammper", "item": url + "/"}, {"@type": "ListItem", "position": 2, "name": t.split(" | ")[0], "item": here}]}]
    g = [*ld, *crumb]
    lds = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False)}</script>' if g else ""
    sub = "".join(f'<a href="BASEmodels/{INFO[k]["slug"]}.html">{PL[k]["name"]}</a>' for k in "RULS")
    links = [("savings.html", "Savings"), ("wind.html", "Wind test"), ("plans.html", "Plans"), ("use.html", "Use the design")]
    cur = lambda u: ' aria-current="page"' if u == path else ""
    nav = "".join(f'<a href="BASE{u}"{cur(u)}>{n}</a>' for u, n in links)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)}</title><meta name="description" content="{e(desc)}">{m}<meta property="og:type" content="website"><meta property="og:site_name" content="Kammper"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(desc)}">
<link rel="icon" href="BASEicon-32.png" sizes="32x32" type="image/png"><link rel="icon" href="BASEicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="BASEicon.png"><link rel="preload" href="BASElib/franklin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="BASEstyle.css">{extra}<script>document.documentElement.classList.add('js')</script>{lds}
<script type="importmap">{{"imports":{{"three":"BASElib/three.module.min.js"}}}}</script></head>
<body><a class="skip" href="#main">Skip to the page</a>
<header class="top{' on' if on else ''}"><a class="logo" href="BASEindex.html" aria-label="Kammper home">{LOGO}</a><nav aria-label="Main"><div class="drop"><a href="BASEcampers.html"{cur("campers.html")}>Campers</a><div class="sub">{sub}</div></div>{nav}<a class="talk" href="BASEcontact.html"{cur("contact.html")}>Contact</a></nav>
<details class="menu"><summary>Menu</summary><div><a href="BASEcampers.html">All campers</a>{sub}{nav}<a href="BASEcontact.html">Contact</a></div></details></header>
<main id="main">
"""


def foot(*_):
    f = lambda u, n: f'<li><a href="BASE{u}">{n}</a></li>'
    col = lambda h, x: f"<div><h2>{h}</h2><ul>{x}</ul></div>"
    return f"""</main>
<footer><div class="in-f"><div class="cols"><div class="brand"><a class="name" href="BASEindex.html" aria-label="Kammper home">{LOGO}</a><p>An EV travel trailer design, shaped to go farther on a charge.</p></div>{col("Campers", f("campers.html", "Compare all four") + "".join(f("models/" + INFO[k]["slug"] + ".html", PL[k]["name"]) for k in "RULS"))}{col("Learn more", f("savings.html", "EV and gas savings") + f("wind.html", "Wind test") + f("plans.html", "Free plans") + f("brand.html", "Style guide") + REPO_LI)}{col("Get in touch", f("contact.html", "Contact") + f("use.html", "Use the design") + '<li><a href="https://www.hennesmedia.com/">Hennes Media</a></li>')}</div>
<div class="legal"><p>© 2026 Hennes Media. Designed by <a href="https://www.hennesmedia.com/">Hennes Media</a>. Free for personal use. Companies need written permission. <a href="BASEuse.html#ai">No AI training</a>.</p><p>Kammper is a concept, and no engineer has checked it yet. The pictures are computer made. Vehicle names belong to their owners, who have no part in this project. Silverado EV model by Ddiaz Design, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, badges removed.</p></div></div></footer>
<script src="BASEsite.js" type="module"></script></body></html>"""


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
         ("weight", f"About {round(w['empty'], -1):,} lb empty, {round(w['loaded'], -1):,} lb ready to camp"),
         ("fuel", f"{M[k]['saves']['fuel_pct']}% less fuel than a box the same size"), ("bike", "Bike door and fold-up bunks")]
    return '<ul class="specs" style="display:grid;gap:.6rem">' + "".join(
        f'<li class="spec">{IC[a]}<span>{b}</span></li>' for a, b in r) + "</ul>"


def stack(h):
    """Tables with four or more columns turn into a stack on phones: each number gets its column name in front."""
    def one(m):
        t=m.group(0); heads=re.findall(r"<th>(.*?)</th>",t.split("</thead>")[0])
        if len(heads)<4: return t
        def tr(r):
            k=iter(heads[1:]); return re.sub(r"<td>",lambda _: f'<td data-h="{html.escape(next(k,""))}">',r.group(0))
        a,b=t.split("</thead>"); return a.replace("<table>",'<table class="stack">')+"</thead>"+re.sub(r"<tr>.*?</tr>",tr,b,flags=re.S)
    return re.sub(r"<table>.*?</table>",one,h,flags=re.S)


def write(f, s):
    s = s.replace("BASE", "../" * f.count("/") or "./")
    (D / f).write_text(stack(s), encoding="utf8")


def row(u, a, b):
    return f'<a class="row" href="{u}"><b>{a}</b><span>{b}</span></a>'


def bars(k):
    a, b = M[k]["ordinary"]["gal_per_1000"], M[k]["final"]["gal_per_1000"]
    return (f'<div class="bars" data-r><div class="bar" style="--c:#6b7074;--w:100%"><span>Ordinary trailer, same size and weight</span><i>{a} gallons</i></div>'
            f'<div class="bar" style="--c:var(--accent);--w:{100 * b / a:.0f}%"><span>Kammper</span><i>{b} gallons</i></div></div>')


o, n, sv = M["U"]["ordinary"], M["U"]["final"], M["U"]["saves"]
lo = min(M[k]["saves"]["fuel_pct"] for k in M)

EV0, EV1 = SA.rig("silverado", SA.AREA["o"], SA.FULL), SA.rig("silverado", SA.AREA["k"], SA.FULL)
GA = SA.gains()
FAR = f"{GA['range'][0]} to {GA['range'][1]}%"
FAQ = [("What makes a good EV travel trailer?", "A shape that slips through the air, a weight your vehicle is rated to tow, and a way to charge the car at camp. At highway speed, air is most of the work, so shape does more for your range than anything else."),
       ("Does an aerodynamic travel trailer really save energy?", f"In our computer wind test, yes. At 65 mph the Kammper slide-out needs {n['hp']} horsepower to keep moving, and an ordinary trailer of the same size and weight needs {o['hp']}. Nobody has road tested one yet."),
       ("How far can an electric SUV tow a travel trailer?", f"Our math gives about {SA.rig('ioniq9', SA.AREA['o'], SA.FULL)['range']:.0f} to {SA.rig('r1s', SA.AREA['o'], SA.FULL)['range']:.0f} miles for large electric SUVs with an ordinary trailer this size, and about {SA.rig('ioniq9', SA.AREA['k'], SA.FULL)['range']:.0f} to {SA.rig('r1s', SA.AREA['k'], SA.FULL)['range']:.0f} with a Kammper. Cold, wind and hills take more."),
       ("Why does weight matter less than shape on the highway?", "Weight costs the most when you speed up or climb, and an electric vehicle gets some of that back when it slows down or goes downhill. Air pushes on you every second, and you never get that back."),
       ("Can the camper charge an electric car?", f"Yes, once the camper is plugged in to a 50 amp site. Ten hours adds about {5 * round(SA.night() / 5)} miles of towing. Ask the campground first, because some don't allow it. Electric cars don't take a charge while they are driving, so the camper can't top one up on the road."),
       ("Can I build a camper from these plans?", "Yes, for yourself. The plans are a careful concept, so have an engineer size the frame and a licensed person check the propane and wiring first.")]
FQ = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in FAQ]}
faq = '<div class="faq">' + "".join(f"<details data-r><summary><h3>{a}</h3></summary><p>{b}</p></details>" for a, b in FAQ) + "</div>"

# ------------------------------------------------------------------ home
s = head("EV travel trailer shaped to go farther | Kammper",
         f"An aerodynamic EV travel trailer design for families. In our computer test, an electric SUV or pickup tows it {FAR} farther on a charge. Four layouts, free plans.",
         ld=[{"@type": "WebSite", "name": "Kammper", "url": SET["url"].rstrip("/") + "/", "description": "An aerodynamic EV travel trailer design with free plans", "publisher": MAKER, "copyrightHolder": MAKER}, FQ])
s += f"""<section class="hero day" data-tone="light" data-day="BASEday/">{day()}<div class="say"><div class="biglogo" aria-hidden="true">{LOGO}</div><h1 data-r>The camper that goes farther</h1><p class="lead" data-r style="--i:1">An EV travel trailer for families, shaped for the wind. In our computer test, an electric SUV or pickup tows it {FAR} farther on a charge than an ordinary trailer the same size.</p><div class="btns" data-r style="--i:2">{film()[0]}{btn("Work out your savings", "#save", "alt")}</div></div>{film()[1]}</section>
<section class="sec wrap" id="save"><div class="grid" style="margin-bottom:2.4rem"><h2 class="half-l" data-r>See what the shape saves you</h2><p class="lead half-r" data-r style="--i:1">Same size and weight as an ordinary trailer. Only the shape is different. Pick what you drive.</p></div>{SA.tool()}<p class="small muted" style="margin-top:1.2rem">Estimates at 65 mph on flat road. <a class="txt" href="savings.html">How we worked it out, and every vehicle side by side</a></p></section>
<section class="sec wrap"><div class="grid" style="margin-bottom:2.4rem"><h2 class="half-l" data-r>What the shape gives you</h2><p class="lead half-r" data-r style="--i:1">Kammper against an ordinary trailer of the same size and weight. All of it comes from our computer wind test, on flat road.</p></div>{SA.advantage()}</section>
<section class="dark"><div class="wrap sec"><div class="grid" style="align-items:center"><div class="col-l" data-r><h2>Torque is easy. Air is the hard part.</h2><p class="lead" style="margin-top:1.4rem">An electric truck barely feels a trailer pulling away from a light. The long, steady stretch is what drains it.</p><p style="margin-top:1.2rem">At highway speed about {100 * EV0["air"] / EV0["hp"]:.0f}% of the work is pushing air. A boxy trailer makes that worse every mile, so the shape matters most on the longest days.</p></div><div class="col-r" data-r style="--i:1">{SA.curve()}</div></div></div><div class="clip" data-r>{pic("silverado-front", "Silverado EV towing the Kammper aerodynamic travel trailer on a desert road")}</div></section>
<section class="dark" id="air"><div class="wrap sec"><div class="grid" style="margin-bottom:2.4rem"><h2 class="half-l" data-r>Watch the air go around it</h2><p class="lead half-r" data-r style="--i:1">Same SUV, same 65 mph, same size trailer. Pale lines are fast air. Blue is slow, tumbling air that pulls you back.</p></div>{smoke("T")}<div class="btns">{btn("See the whole wind test", "wind.html", "alt")}</div></div></section>
<section class="sec wrap"><div class="grid" style="margin-bottom:2.4rem"><h2 class="half-l" data-r>Four campers, one shape</h2><p class="lead half-r" data-r style="--i:1">Each one has a kitchen, a shower, a toilet and two real bunks. Pick how you want to sleep and sit.</p></div><div class="four">{"".join(f'<a href="models/{INFO[k]["slug"]}.html" data-r style="--i:{i}"><div>{pic(INFO[k]["img"], PL[k]["name"] + " travel trailer at a campsite", sizes="(max-width:736px) 100vw, 48vw")}</div><h3>{PL[k]["name"]}</h3><p>{INFO[k]["tag"]}. {INFO[k]["sl"]}.</p><span class="btn">{see(k)}{ARROW}</span></a>' for i, k in enumerate("URLS"))}</div><div class="btns" style="margin-top:2.4rem">{btn("Compare all four", "campers.html", "dark")}</div></section>
"""
CH = [("A nose that leans back", "Air climbs over it instead of hitting a wall. No front window to break."),
      ("A back that narrows", "The last few feet get lower and slimmer, so the air closes up behind. This is the Kamm tail in the name."),
      ("Skirts and covered wheels", "Panels hide the wheels and frame. One locked panel comes off for a tire change."),
      ("A smooth belly", "Tanks, pipes and jacks all sit above a flat bottom. Nothing hangs down to scrape or get torn off."),
      ("Nothing big on the roof", "The air conditioner sits in the front cover, not on top. Solar panels lie nearly flat."),
      ("Eight inches slimmer", "7 ft 4 in wide instead of 8 ft. You see past it, and it pushes less air.")]
s += f"""<section class="sec" style="padding-top:0"><div class="clip" data-r>{pic("silverado-side", "Side view of the Kammper aerodynamic travel trailer behind a Silverado EV")}</div><div class="wrap" style="padding-top:calc(var(--sec)*.5)"><h2 data-r style="margin-bottom:2.6rem">Six simple changes any builder could make</h2><div class="points">{"".join(f'<div data-r style="--i:{i % 3}"><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(CH))}</div><div class="btns" style="margin-top:2.6rem">{btn("See the wind test", "wind.html", "dark")}</div></div></section>
<section class="wrap" style="padding-bottom:var(--sec)"><h2 data-r style="margin-bottom:2rem">Small outside, easy to live in</h2><div class="gal"><figure class="g12" data-r>{pic("U-in-back", "Inside the U sofa travel trailer, looking back to the sofa and queen bed")}<figcaption>U sofa, with the queen bed slid out behind it</figcaption></figure><figure class="g7" data-r>{pic("L-in-table", "L sofa and table with round corners inside the camper")}<figcaption>Round table corners, and nobody gets trapped</figcaption></figure><figure class="g5" data-r style="--i:1">{pic("U-in-bikes-film", "Camper bunks folded up with two bikes inside")}<figcaption>Bunks fold up and the bikes roll in through their own door</figcaption></figure></div></section>
<section class="dark"><div class="wrap sec"><div class="grid duo"><a class="half-l" href="savings.html#charge" data-r>{pic("U-charge", "EV travel trailer plugged in to campground power, charging an electric pickup", sizes="(max-width:960px) 100vw, 50vw")}<h2>Wake up with more range</h2><p class="lead">Plug the camper in to a 50 amp campsite. It charges the car while you sleep.</p><span class="btn">See how charging works{ARROW}</span></a><a class="half-r" href="models/{INFO["U"]["slug"]}.html#suspension" data-r style="--i:1">{pic("tow-trail", "Electric pickup towing the Kammper travel trailer with off-road air suspension", sizes="(max-width:960px) 100vw, 50vw")}<h2>Take the dirt road</h2><p class="lead">Add air suspension that rises 3 in for trails and levels itself at camp.</p><span class="btn">See the air suspension{ARROW}</span></a></div></div></section>
<section class="offer"><div class="wrap sec grid"><div class="col-l" data-r><h2>Build one yourself, free</h2><p class="lead" style="margin-top:1.4rem">Every drawing, 3D file and test is here for people building their own camper.</p><div class="btns" style="margin-top:2rem">{btn("Get the plans", "plans.html")}</div></div><div class="col-r" data-r style="--i:1"><h2>Build campers for a living?</h2><p class="lead" style="margin-top:1.4rem">Companies need written permission. We would love to see this on the road, so talk to us about licensing or buying the design.</p><div class="btns" style="margin-top:2rem">{btn("Talk to us", "contact.html", "dark")}</div></div></div></section>
<section class="sec wrap"><h2 data-r style="margin-bottom:1.6rem">Good questions</h2>{faq}</section>
"""
write("index.html", s + foot())

# ------------------------------------------------------------------ side graphics (drawn by tools/graphics.py, camper pictures in media/graphics)
ART = dict(pines="Pines and peaks", sunset="Sunset stripe", topo="Topo lines", compass="Compass", sierra="Sierra desert", wolves="Wolf pack")


def graphics():
    b = "".join(f'<button type="button" data-g="{k}" aria-pressed="{str(i == 0).lower()}">{n}</button>' for i, (k, n) in enumerate(ART.items()))
    p = "".join(f'<figure data-art="{k}"{"" if i == 0 else " hidden"}>{pic("graphics/" + k, f"Kammper travel trailer with the {n} vinyl graphic on its side")}<figcaption><a href="BASEfiles/kammper-graphic-{k}.svg" download>Download {n} (SVG)</a></figcaption></figure>' for i, (k, n) in enumerate(ART.items()))
    return f'''<section class="sec art" id="graphics" data-pick><div class="wrap"><div class="grid" style="margin-bottom:1.8rem"><h2 class="half-l" data-r>Put your own mark on it</h2><p class="lead half-r" data-r style="--i:1">The sides are plain white, so they are ready for vinyl. Try one of our six drawings, or bring your own.</p></div><div class="seg" role="group" aria-label="Side graphic">{b}</div></div><div class="art-stage">{p}</div><p class="wrap small muted">Drawn at full size, 24 ft long. They are shown on a slide-out. Windows sit in different places on each camper and each side, so move the art to fit before you cut it.</p></section>'''


# ------------------------------------------------------------------ inside choices (pictures from the light furniture study, media/options)
CAB = {"kitchen-green": "Solid green", "kitchen-light": "Solid warm gray", "kitchen-oak": "Oak-look vinyl", "kitchen-print": "Printed vinyl"}
BUNK = {"bunks-green": "Real wood", "bunks-oak": "Oak-look vinyl"}


def inside():
    def pick(d, label, alt, sizes):
        b = "".join(f'<button type="button" data-g="{k}" aria-pressed="{str(i == 0).lower()}">{n}</button>' for i, (k, n) in enumerate(d.items()))
        f = "".join(f'<figure data-art="{k}"{"" if i == 0 else " hidden"}>{pic("options/" + k, alt.format(n.lower()), sizes=sizes)}</figure>' for i, (k, n) in enumerate(d.items()))
        return f'<div class="seg" role="group" aria-label="{label}">{b}</div>', f
    kb, kf = pick(CAB, "Cabinet finish", "Travel trailer kitchen and sofa with cabinets in {}", "(max-width:1760px) 100vw, 1760px")
    bb, bf = pick(BUNK, "Bunk rail finish", "Travel trailer bunk beds with rails in {} and an aluminum ladder", "(max-width:960px) 100vw, 58vw")
    return f'''<section class="sec opts" id="inside"><div data-pick><div class="wrap"><div class="grid" style="margin-bottom:1.8rem"><h2 class="half-l" data-r>Choose your cabinets</h2><p class="lead half-r" data-r style="--i:1">Light fiberglass on an aluminum frame. Pick a solid color, or wrap the fronts in vinyl and change them later.</p></div>{kb}</div><div class="opt-stage">{kf}</div></div>
<div class="wrap grid bunk" data-pick><div class="bunk-t"><h2>Then the bunks</h2><p style="margin:1rem 0 1.4rem">Aluminum frames, wood slats and a store-bought aluminum ladder. The rails can be real wood with cut-outs, or solid panels in oak-look vinyl.</p>{bb}</div><div class="bunk-p">{bf}</div></div>
<p class="wrap small muted" style="margin-top:1.6rem">New ideas, drawn in the slide-out with the U sofa. They are not in the plans, drawings or weights yet.</p></section>'''


# ------------------------------------------------------------------ all campers
s = head("EV travel trailer floor plans: four family layouts | Kammper", "Compare four aerodynamic EV travel trailers with bunks: a fixed queen bed or a slide-out bed, with a U sofa, L sofa or long sofa. Free plans for each.", True, "campers.html", "U-lakepines",
         [{"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Kammper {PL[k]['name']}"} for i, k in enumerate("RULS")]}])
s += f"""<section class="wrap" style="padding-block:clamp(2rem,6vw,5rem) calc(var(--sec)*.4)"><div class="grid"><h1 class="half-l" data-r>Pick your Kammper</h1><div class="half-r" data-r style="--i:1"><p class="lead">All four share the same shape, width, kitchen and bunks. The big choice is a bed that is always made, or one that slides out to make room.</p><div class="seg jump" style="margin-top:1.4rem">{"".join(f'<a href="#{INFO[k]["slug"]}">{PL[k]["name"]}</a>' for k in "RULS")}</div></div></div></section>"""
for i, k in enumerate("RULS"):
    f = INFO[k]
    u = f"models/{f['slug']}.html"
    s += f"""<article class="camper c{i}" id="{f['slug']}"><a class="big" href="{u}" aria-label="{PL[k]['name']} details">{pic(f['camp'][0][0], PL[k]['name'] + ' travel trailer at a campsite')}</a><div class="wrap grid body"><div class="col-l" data-r><h2>{PL[k]['name']}</h2><p class="lead" style="margin:1rem 0 1.4rem">{f['txt']}</p>{spec(k)}<div class="btns" style="margin-top:1.8rem">{btn(see(k), u)}</div></div><figure class="col-r" data-r style="--i:1">{pic(k + '-in-roofoff', PL[k]['name'] + ' travel trailer floor plan with the roof lifted off', sizes="(max-width:960px) 100vw, 50vw")}</figure></div></article>
"""
cmp_ = [("Sleeps", lambda k: INFO[k]["sl"].replace("Sleeps ", "")), ("Main bed", lambda k: "Queen, always made" if k == "R" else "Queen, slides out 53 in"), ("Seats", lambda k: dict(R="Dinette for four", U="Sofa on three sides", L="L-shaped sofa", S="Long sofa and an end seat")[k]),
        ("Bathroom", lambda k: "One wet room" if k == "S" else "Shower and toilet in separate rooms"), ("Body length", lambda k: ft(PL[k]["length"])), ("Ready to camp", lambda k: f"About {round(W[k]['loaded'], -1):,} lb"), ("Less gas than a box", lambda k: f"{M[k]['saves']['fuel_pct']}%")]
s += f"""<section class="sec wrap"><h2 data-r style="margin-bottom:2rem">Side by side</h2><div class="tw" data-r><table><thead><tr><th></th>{"".join(f"<th>{PL[k]['name']}</th>" for k in "RULS")}</tr></thead><tbody>{"".join(f"<tr><th>{a}</th>{''.join(f'<td>{b(k)}</td>' for k in 'RULS')}</tr>" for a, b in cmp_)}</tbody></table></div></section>
""" + viewer(h="Walk around all four") + inside() + graphics()
write("campers.html", s + foot("L-liveoak", "Travel trailer under live oaks at dusk with every light glowing"))

# ------------------------------------------------------------------ savings
tiles, gal4 = SA.states()
G_ = SA.GAS
hi, low = max(G_["states"], key=G_["states"].get), min(G_["states"], key=G_["states"].get)
CUTS = [("Lighter cabinets and trim", 190), ("Lighter slide-out box", 120), ("Smaller battery, inverter and solar", 120), ("Lighter bunks and sofas", 105), ("Plain fiberglass roof, no spray-on liner", 60)]
s = head("EV towing range and cost with a travel trailer | Kammper", f"See how far an electric SUV or pickup can tow, and what an aerodynamic travel trailer saves in charging or gas. Compare {len(SA.VE)} tow vehicles and every state's gas price.", True, "savings.html", "silverado-front")
s += f"""<section class="wrap" style="padding-block:clamp(2rem,6vw,5rem) calc(var(--sec)*.5)"><div class="grid" style="margin-bottom:2.4rem"><h1 class="half-l" data-r>Farther on every charge</h1><p class="lead half-r" data-r style="--i:1">A big battery is no use if the trailer drains it. Choose electric or gas, pick your vehicle, and compare an ordinary trailer with ours.</p></div>{SA.tool()}</section>
<section class="dark"><div class="wrap sec"><div class="grid" style="align-items:center"><div class="col-l" data-r><h2>Why electric gains the most</h2><p class="lead" style="margin-top:1.4rem">Electric motors have plenty of torque. Getting a heavy trailer moving is the easy part.</p><p style="margin-top:1.2rem">The hard part is mile after mile at speed. Air drag climbs with the square of your speed, so going from 55 to 75 mph pushes back almost twice as hard. A gas driver pays for that at the pump. An electric driver pays for it by stopping to charge.</p><p>Going downhill or slowing down, an electric vehicle gets some of the energy spent on weight back. The energy spent on air is gone for good.</p></div><div class="col-r" data-r style="--i:1">{SA.curve()}</div></div><h3 data-r style="margin:3rem 0 1.4rem">Where the power goes, in our wind test at 65 mph</h3>{smoke("T", cls="two")}</div></section>
{SA.charge(pic)}<section class="sec wrap"><div class="grid" style="margin-bottom:2rem"><h2 class="half-l" data-r>Which vehicles can tow it?</h2><p class="lead half-r" data-r style="--i:1">Ready to camp, a slide-out Kammper weighs about {round(SA.FULL, -1):,} lb, with about {round(W["U"]["hitch"], -1)} lb of that on the hitch.</p></div>{SA.table()}<p class="small muted" style="margin-top:1rem;max-width:80ch">Limits come from published specs and change with trim, wheels and options. People and bags count too, so read the sticker in your door and on your hitch. Range is a full battery run to empty. Every vehicle uses the same wind test, which had one SUV in front.</p><p class="small muted" style="margin-top:.6rem;max-width:80ch">The dark pickup in our pictures is the 3D model &ldquo;2024 Chevrolet Silverado EV RST&rdquo; by Ddiaz Design, <a class='txt' href='https://creativecommons.org/licenses/by/4.0/'>CC BY 4.0</a>, with the badges taken off. The blue one is our own 3D drawing, shaped after the same truck. Vehicle names belong to their makers. Kammper has no connection to Chevrolet or any other vehicle maker.</p><div class="next" data-r><h3>{SA.V["coming"]["name"]}</h3><p>{SA.V["coming"]["text"]} We will add it here when real numbers are out.</p></div></section>
<section class="offer"><div class="wrap sec grid"><div class="col-l" data-r><h2>Lighter opens more doors</h2><p class="lead" style="margin-top:1.4rem">Many electric SUVs stop at 5,000 lb. Traveling light, the slide-out comes to about {round(SA.LIGHT, -1):,} lb on paper. {"That is just over the limit, so for those the answer is still no." if SA.LIGHT > 5000 else "That is right at the limit."}</p><p style="margin-top:1.2rem">Traveling light means the fresh tank is empty and about 160 lb of gear stays home. With 20 gallons of water and normal packing it is about {round(SA.FULL, -1):,} lb, which is too much for those vehicles.</p><p>Some SUVs also limit the weight on the hitch to less than our {round(W["U"]["hitch_travel"], -1)} lb. Every number here is an estimate. Nothing has been built or weighed, so don't pick a tow vehicle from this page alone.</p></div><div class="col-r" data-r style="--i:1"><table><thead><tr><th>Where we cut weight</th><th>Saves about</th></tr></thead><tbody>{"".join(f"<tr><th>{a}</th><td>{b} lb</td></tr>" for a, b in CUTS)}</tbody></table><p class="small muted" style="margin-top:1rem">The cabinets, slide-out box, bunks and sofas are targets. We have not designed the lighter ones yet.</p></div></div></section>
<section class="sec wrap"><div class="grid" style="margin-bottom:2rem"><h2 class="half-l" data-r>Gas prices across the country</h2><p class="lead half-r" data-r style="--i:1">The US average is ${G_["us"]:.2f}, up from ${G_["year_ago"]:.2f} a year ago. {hi} pays the most at ${G_["states"][hi]:.2f}. {low} pays the least at ${G_["states"][low]:.2f}.</p></div><ul class="usa" data-r>{tiles}</ul><p class="small muted" style="margin-top:1.2rem">Regular gas, dollars a gallon, from AAA on December 29, 2026. Behind a gas SUV, 4,000 miles with a Kammper takes about {gal4:.0f} fewer gallons. That is about ${gal4 * G_["states"][low]:.0f} in {low} and ${gal4 * G_["states"][hi]:.0f} in {hi}. Public charging averaged ${G_["ev_kwh"]:.3f} per kWh the same day.</p></section>
<section class="wrap" style="padding-bottom:var(--sec)"><h2 data-r style="margin-bottom:1.6rem">Good questions</h2>{faq}</section>
"""
write("savings.html", s + foot("tow-coast", "Electric SUV towing the Kammper on a coast highway"))

# ------------------------------------------------------------------ one page for each camper
for k in "RULS":
    f, p, w, e = INFO[k], PL[k], W[k], M[k]
    g = f["shots"]
    name = p["name"]
    s = head(f"{name} travel trailer, {ft(p['length'])}, {f['sl'].lower()} | Kammper", f"{f['tag']}. {f['txt']} See the photos, 3D model and free plans.", path=f"models/{f['slug']}.html", img=TOP[k][0] + "-wide",
             ld=[{"@type": "CreativeWork", "name": f"Kammper {name} travel trailer design", "description": f["txt"], "creator": MAKER, "copyrightHolder": MAKER, "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/"}])
    s += f'''<section class="hero" data-tone="{TOP[k][1]}"><div class="pics">{top(k)}</div><div class="say"><h1 data-r>{name}</h1><p class="lead" data-r style="--i:1">A Kammper travel trailer, {ft(p["length"])} long. {f["sl"]}.</p><div class="btns" data-r style="--i:2">{btn("Look inside", "#inside")}{btn("Get the plans", "#files", "alt")}</div></div></section>
<section class="sec wrap"><div class="grid" style="padding-bottom:calc(var(--sec)*.4)"><div class="col-l" data-r><h2>{f["tag"]}</h2><p class="lead" style="margin-top:1.4rem">{f["txt"]}</p></div><div class="col-r" data-r style="--i:1">{spec(k)}<ul style="margin-top:1.8rem;display:grid;gap:.6rem">{"".join(f"<li>{x}</li>" for x in f["d"])}</ul></div></div></section>
'''
    s += TV.topview(globals(), k)
    s += viewer(k, "roof", True, "Turn it, open it, step inside")
    s += OR.option(globals(), k)
    camps = "".join(f'<figure class="{"g12" if j == 0 and len(f["camp"]) == 3 else "g6"}" data-r>{mov(c, name + " at a campsite")}<figcaption>{t}</figcaption></figure>' for j, (c, t) in enumerate(f["camp"]))
    camps += f'<figure class="g12" data-r>{pic(f["road"][0], "Silverado EV towing a slide-out Kammper travel trailer on a desert road")}<figcaption>{f["road"][1]}</figcaption></figure>'
    gal = ""
    for i, (a, b) in enumerate(g):
        c = ("g12", "g6", "g6", "g7", "g5", "g12", "g12")[i]
        if i == len(g) - 1 and i % 5 in (1, 3):
            c = "g12"
        gal += f'<figure class="{c}" data-r>{pic(k + "-in-" + a, b)}<figcaption>{b}</figcaption></figure>'
    ea, eb = SA.rig("silverado", RES[f"t_ordinary_{'R' if k == 'R' else 'T'}"]["drag_area_m2"], w["loaded"]), SA.rig("silverado", RES[f"t_final_{'R' if k == 'R' else 'T'}"]["drag_area_m2"], w["loaded"])
    s += f'''<section class="sec wrap"><h2 data-r style="margin-bottom:2rem">Out at camp</h2><div class="gal">{camps}</div></section>
<section class="wrap" style="padding-bottom:calc(var(--sec)*.7)"><h2 data-r style="margin-bottom:2rem">Room by room</h2><div class="gal">{gal}<figure class="g12" data-r>{pic(k + "-in-roofoff-night", name + " at night, everyone in bed")}<figcaption>At night, with everyone in bed</figcaption></figure></div></section>
<section class="dark"><div class="wrap sec"><div class="grid"><div class="col-l" data-r><p class="bigfig" style="font-size:clamp(6rem,15vw,14rem)">{100 * (eb["range"] / ea["range"] - 1):.0f}%</p><h2 style="margin-top:1.4rem">farther on a charge</h2></div><div class="col-r" data-r style="--i:1"><table><thead><tr><th></th><th>Ordinary</th><th>Kammper</th></tr></thead><tbody><tr><th>Electric pickup, 205 kWh</th><td>{ea["range"]:.0f} miles</td><td>{eb["range"]:.0f} miles</td></tr>{"".join(f"<tr><th>{a}</th><td>{e['ordinary'][b]}{c}</td><td>{e['final'][b]}{c}</td></tr>" for a, b, c in (("Electric SUV, 110 kWh", "range_miles", " miles"), ("Gas for 1,000 miles", "gal_per_1000", " gallons"), ("Power at 65 mph", "hp", " hp")))}</tbody></table><p class="small muted" style="margin-top:1.2rem">Computer test, flat road, no wind. Same length, width, height and loaded weight.</p><div class="btns" style="margin-top:1.4rem">{btn("Try your own vehicle", "BASEsavings.html", "alt")}</div></div></div><div style="margin-top:3rem">{smoke("R" if k == "R" else "T", cls="two")}</div></div></section>
<section class="sec wrap" id="files"><div class="grid"><div class="col-l" data-r><h2>Take the files</h2><p style="margin-top:1.4rem">Hitch weight is about {round(w["hitch"], -1)} lb, or {round(w["hitch_with_bikes"], -1)} lb with bikes inside. All weights are estimates.</p>{"<p>That is too light for a trailer this heavy, and it could sway. We are still working on the balance of this one.</p>" if w["hitch"] < .1 * w["loaded"] else ""}<div class="btns" style="margin-top:1.6rem">{btn("See how it works", "BASEplans.html#" + f["slug"], "dark")}</div></div><div class="col-r" data-r style="--i:1">{row(f"BASEfiles/kammper-{FN[k]}.pdf", "Drawings", "PDF, 6 sheets")}{row(f"BASEfiles/kammper-{FN[k]}.dxf", "Full-size drawing", "DXF, inches")}{row(f"BASEfiles/kammper-{FN[k]}.step", "3D model", "STEP, inches")}{row("BASEuse.html", "What you can do with them", "Free for your own build")}</div></div></section>
'''
    last = f["camp"][-1][0]
    write(f"models/{f['slug']}.html", s + foot(last, name + " at a campsite"))

# ------------------------------------------------------------------ wind test
rows = "".join(
    f"<tr><th>{M[k]['name']}</th><td>{M[k]['ordinary']['hp']} hp</td><td>{M[k]['final']['hp']} hp</td><td>{M[k]['ordinary']['mpg']}</td>"
    f"<td>{M[k]['final']['mpg']}</td><td>{M[k]['saves']['gal_per_1000']} gal, ${M[k]['saves']['dollars_per_1000']}</td>"
    f"<td>{M[k]['ordinary']['range_miles']} miles</td><td>{M[k]['final']['range_miles']} miles</td></tr>" for k in "RULS")
s = head(f"Travel trailer aerodynamics test: {sv['drag_pct']}% less wind drag | Kammper", "We put a boxy travel trailer and an aerodynamic one of the same size in a computer wind tunnel at 65 mph. See the smoke lines, the numbers and how we tested.", True, "wind.html", "silverado-side")
s += f'''<section class="wrap" style="padding-block:clamp(2rem,6vw,6rem) calc(var(--sec)*.6)"><div class="grid"><h1 class="half-l" data-r>{sv["drag_pct"]}% less wind drag</h1><div class="half-r" data-r style="--i:1"><p class="lead">That is the SUV and trailer together, in our computer wind tunnel. Same SUV, same speed, same length, width and height. We only changed the shape.</p><div class="btns" style="margin-top:1.6rem">{btn("See the poster", "#poster")}</div></div></div></section>
<section class="dark"><div class="wrap wind" style="padding-block:clamp(2rem,5vw,4rem)">'''
for k, kk in (("T", "U"), ("R", "R")):
    t = ("Slide-out body, " if k == "T" else "Fixed bed body, ") + ft(PL[kk]["length"])
    s += f'<h2 data-r style="margin:2rem 0 1.4rem">{t}</h2>'
    s += smoke(k, ("side", "top"))
s += f'''<p class="muted">The lines follow the air speeds from the test, slowed down so you can see them. Pale is full speed, blue is slow. The lower film in each pair looks down from above, at the air 39 in off the road. The camper is our current drawing laid over the test. Small parts like vents and hookup caps were not in the tested shape.</p></div></section>
<section class="sec wrap" style="padding-bottom:0"><div class="grid"><div class="col-l" data-r><h2>Where the pull comes from</h2><p style="margin-top:1.4rem">We split the slide-out test into three parts of the trailer. The SUV pulls the same in both, so all of the savings come from the trailer. Its own drag drops by half.</p></div><div class="col-r" data-r style="--i:1"><table><thead><tr><th>Drag area, m²</th><th>Ordinary</th><th>Kammper</th></tr></thead><tbody><tr><th>Front, hitch and nose</th><td>1.2</td><td>0.5</td></tr><tr><th>Middle, with wheels, awning and roof</th><td>0.5</td><td>0.1</td></tr><tr><th>Back end, the last 5½ ft</th><td>1.0</td><td>0.7</td></tr></tbody></table><p class="small muted" style="margin-top:1rem">The angles at the back matter. Our first try was steeper and scored about 1.3 there, worse than the ordinary trailer. The gentler angles cut that to 0.7. On just the last 8 inches, where the back wall is, it is 0.6 for the ordinary trailer and 0.2 for ours. The slow air behind ours is not shorter. It is calmer, and it pulls less on the back wall.</p></div></div></section>
<section class="sec wrap"><div class="grid" style="margin-bottom:2.4rem"><h2 class="half-l" data-r>What the shape gives you</h2><p class="lead half-r" data-r style="--i:1">Kammper against an ordinary trailer of the same size and weight. All of it comes from our computer wind test, on flat road.</p></div>{SA.advantage()}</section>
<section class="sec wrap" style="padding-top:0"><h2 data-r style="margin-bottom:2rem">All four against the ordinary box</h2><div class="tw" data-r><table><thead><tr><th></th><th>Power, ordinary</th><th>Power, Kammper</th><th>mpg, ordinary</th><th>mpg, Kammper</th><th>Saved every 1,000 miles</th><th>Electric range, ordinary</th><th>Electric range, Kammper</th></tr></thead><tbody>{rows}</tbody></table></div><p class="small muted" style="margin-top:1rem">The three slide-outs share one body, so they share one wind test.{" The fixed bed test is still running. Until it is done, its row borrows the slide-out numbers." if PENDING else ""}</p></section>
<section class="wrap" style="padding-bottom:var(--sec)"><div class="grid"><div class="col-l" data-r><h2>How we tested</h2></div><div class="col-r" data-r style="--i:1"><p>We used OpenFOAM, a free wind tunnel program that engineers use. Air moves at 65 mph past a full-size SUV and trailer on a moving road.</p><p>The ordinary trailer is our own model: a box with sloped front corners, a roof air conditioner, a rolled awning and an open frame. It is not a copy of any brand.</p><p>Gas numbers assume a {AS["tow_vehicle_lb"]:,} lb V8 SUV. Electric numbers assume a {AS["electric_vehicle_lb"]:,} lb SUV with a {AS["battery_kwh"]} kWh battery, and use the drag measured with the V8 SUV.</p><p>The SUV shape is made from "2013 Jeep Grand Cherokee SRT8" by supercarmodels on Sketchfab, CC BY 4.0, simplified.</p><p><b>What this is not:</b> a road test. Nobody has built one yet. Side wind, hills and passing trucks are not in it. The next step is a scale model, then a real one.</p></div></div></section>
<section class="viewer" id="poster"><div class="wrap grid"><div class="col-l" data-r><h2>Hang it on the wall</h2><p class="lead" style="margin-top:1.4rem">The whole story on one 24 by 36 in poster.</p><div class="btns" style="margin-top:2rem">{btn("Download the poster", "files/kammper-poster.pdf")}</div></div><div class="col-r" data-r style="--i:1">{pic("kammper-poster", "Poster comparing the Kammper with an ordinary trailer")}</div></div></section>
'''
write("wind.html", s + foot("tow-desert", "Electric SUV towing the Kammper on a desert road"))

# ------------------------------------------------------------------ plans
s = P2.plans(globals())
tight = {}
for k in "RULS":
    for t in PT[k]["tests"]:
        if t["result"] != "good":
            tight.setdefault(t["test"], {})[k] = t
tr = "".join(
    f'<tr><th>{t}</th><td>{min(v["have"] for v in d.values()):g} in</td><td>{next(iter(d.values()))["comfortable"]:g} in</td>'
    f'<td>{"All four" if len(d) == 4 else ", ".join(short(k) for k in d)}</td></tr>' for t, d in tight.items())
s += f'''<section class="sec wrap" id="fit"><div class="grid"><h2 class="half-l" data-r>Does a real person fit?</h2><p class="lead half-r" data-r style="--i:1">We checked standing, sitting, sleeping and walking room in every plan. Nothing falls below the smallest size that works. These spots are tight, and we would like help with them.</p></div><div class="tw" data-r style="margin-top:2.4rem"><table><thead><tr><th>Tight spot</th><th>We have</th><th>Comfortable</th><th>Which campers</th></tr></thead><tbody>{tr}</tbody></table></div></section>
<section class="dark"><div class="wrap sec"><div class="grid"><div class="col-l" data-r><h2>What still needs a pro</h2><p class="lead" style="margin-top:1.4rem">This is a careful concept. It is not ready to build.</p></div><div class="col-r" data-r style="--i:1"><p><b>The frame.</b> Our rough math uses 6 by 4 in aluminum tube, 1/4 in thick. Parked, it is fine. In a hard hit on a rough road, the stress goes past what we would trust beside a weld. An engineer has to size the frame, welds and tongue.</p><p><b>The slide-out.</b> The bed must have its two legs down before anyone lies on it.</p><p><b>Propane, power and exhaust.</b> Every main pipe and wire has a path, and none of them hit each other in the computer. A licensed person still has to check them against the RV codes.</p><p><b>The walls.</b> The weights assume light welded honeycomb panels. Some ways of making those are patented, so ask the maker before you copy theirs.</p></div></div></div></section>
'''
write("plans.html", s + foot("U-boulders", "The camper at dusk among boulders"))
write("use.html", P2.use(globals()) + foot("S-parkway", "Travel trailer in a forest with rhododendron in bloom"))
write("contact.html", P2.contact(globals()) + foot("R-lake", "Family by a campfire next to the Kammper at sunrise"))
BP.page(globals())
P2.engines(globals())

# ------------------------------------------------------------------ files
for f in ("style.css", "brand.css", "viewer.js", "site.js"):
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
    for g in ART:
        shutil.copy(H / f"graphics/{g}.svg", D / f"files/kammper-graphic-{g}.svg")
for p in ME.glob("*-pano?.jpg"):
    q = D / "img" / p.name
    if not q.exists() or q.stat().st_mtime < p.stat().st_mtime:
        Image.open(p).resize((4096, 2048), Image.LANCZOS).save(q, quality=84)
for a, b in (("kammper-icon.svg", "icon.svg"), ("kammper-icon-180.png", "icon.png"), ("kammper-icon-32.png", "icon-32.png")):
    shutil.copy(S / "brand/logo" / a, D / b)
print("built", "WITH PLACEHOLDER WIND NUMBERS, do not publish" if DRAFT else "with real wind numbers")
