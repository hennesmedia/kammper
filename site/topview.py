"""The look-down plan: stacked top pictures from one camera, pipes drawn from plans/systems.json, zoom and hot spots."""
import html, json

GROUPS = [("water", "Cold water", "#1f6fe0", ("fresh",)), ("hot", "Hot water", "#d8361f", ("hot",)), ("drains", "Drains", "#55636b", ("gray", "black")), ("gas", "Propane", "#c79200", ("gas",)), ("power", "Power", "#e8650a", ("elec",)), ("air", "Heat and air", "#0f8398", ("heat", "ac"))]
VIEWS = [("camp", "At camp", "-in-roofoff-top"), ("family", "With the family", "-in-roofoff-family-top"), ("night", "At night", "-in-roofoff-night-top"), ("road", "On the road", "-in-roofoff-road-top")]


def spots(p, slide):
    n = {i["k"]: i for i in p["items"]}
    mid = lambda q: ((q[0][0] + q[0][1]) / 2, (q[1][0] + q[1][1]) / 2)
    at = lambda k: mid((n[k]["x"], n[k]["y"]))
    o = [("Queen bed", (-11, 48), "60 by 80 in. It rolls out the back at camp and stands on two legs.", "back") if slide else ("Queen bed", at("bed"), "60 by 80 in, always made. Storage and the battery are underneath.", "back"),
         ("Table and seats", at("table"), "Round corners, and a way out on both sides.", "table"),
         ("Kitchen", at("galley"), "Sink with a cover, two burners, and cabinets above and below.", "kitchen"),
         ("Fridge", at("fridge"), "12 volt, so it runs from the battery and solar.", None),
         ("Wet bath" if "shower" not in n else "Toilet and sink", at("wc"), "Shower, toilet and sink in one sealed room." if "shower" not in n else "A room of its own, across from the shower.", None)]
    if "shower" in n:
        o.append(("Shower", at("shower"), "38 by 24 in, with a roof vent.", None))
    o += [("Bunks", at("bunks"), "Two real beds, about 33 by 80 in. Both fold up so the bikes can roll in.", "bunks" if p["id"] in "UR" else "front"),
          ("Propane", (p["length"] + 10, 31), "Two tanks on a tray that slides out. A sealed wall keeps the gas away from the inside.", None),
          ("Air conditioner", (p["length"] + 10, 61), "It sits in the front cover, so nothing stands on the roof.", None)]
    return o


def topview(b, k):
    pic, p, ME = b["pic"], b["PL"][k], b["ME"]
    sy = json.loads((b["H"] / "plans/systems.json").read_text(encoding="utf8"))[k]
    L = p["length"]
    x0, y0 = L - 326, -130            # the camera in blender/indoors.py: 400 in wide, 180 tall
    views = [(a, t, k + f) for a, t, f in VIEWS if (ME / (k + f + ".png")).exists()]
    g = ""
    for a, t, c, gs in GROUPS:
        d = ""
        for n, q in sy["boxes"].items():
            if q["g"] in gs:
                u, v, y, w, *_ = q["q"]
                d += f'<rect x="{u:.1f}" y="{-w:.1f}" width="{v - u:.1f}" height="{w - y:.1f}" rx="1.5" fill="{c}" fill-opacity=".34" stroke="{c}" stroke-width=".7"><title>{html.escape(n)}</title></rect>'
        for n, q in sy["pipes"].items():
            if q["g"] in gs:
                pts = " ".join(f"{x:.1f},{-y:.1f}" for x, y, _ in q["p"])
                w = max(1.1, min(2.6, q["r"] * 1.7))
                d += f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="{w + .9:.1f}" stroke-linejoin="round" stroke-linecap="round"/><polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w:.1f}" stroke-linejoin="round" stroke-linecap="round"><title>{html.escape(n)}</title></polyline>'
        g += f'<g data-pipe="{a}">{d}</g>'
    line = lambda a, c, y, t: f'<path d="M{a} {y - 2}v4M{c} {y - 2}v4M{a} {y}H{c}"/><text x="{(a + c) / 2}" y="{y - 3}" text-anchor="middle">{t}</text>'
    ft = b["ft"]
    half = max(h for _, h in p["outline"])
    w = -3 if k == "R" else -59
    sz = line(0, L, -110, f"{ft(L)} body") + line(0, L + 64, -120, f"{ft(L + 64)} with the hitch") + f'<path d="M{w - 2} {-48 - half}h4M{w - 2} {-48 + half}h4M{w} {-48 - half}V{-48 + half}"/><text x="{w - 4}" y="-46" text-anchor="end">{ft(2 * half)}</text>'
    if k != "R":
        sz += line(-53, 0, -4, "Slides out 53 in")
    sp = spots(p, k != "R")
    pins = "".join(f'<button class="pin" style="left:{(x - x0) / 4:.2f}%;top:{(-y - y0) / 1.8:.2f}%" data-pin="{i}"{(" data-road" if i == 0 else " data-hide" if i == 1 else "") if k != "R" else ""} aria-label="{t}"></button>' for i, (t, (x, y), _, _) in enumerate(sp))
    cards = "".join(f'<div class="tv-card" data-card="{i}" hidden>{pic(k + "-in-" + s, t, sizes="320px") if s else ""}<div><h3>{t}</h3><p>{d}</p></div></div>' for i, (t, _, d, s) in enumerate(sp))
    imgs = "".join(f'<div class="tv-img{" on" if i == 0 else ""}" data-see="{a}">{pic(f, b["PL"][k]["name"] + " camper floor plan from above, " + t.lower(), sizes="(max-width:736px) 260vw, 160vw")}</div>' for i, (a, t, f) in enumerate(views))
    seg = "".join(f'<button data-to="{a}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>' for i, (a, t, _) in enumerate(views))
    chips = "".join(f'<button class="chip" data-pipes="{a}" aria-pressed="false" style="--c:{c}"><i></i>{t}</button>' for a, t, c, _ in GROUPS)
    return f'''<section class="topview" id="inside" data-topview><div class="wrap v-head"><h2>Look down from the top</h2><div class="seg" role="group" aria-label="What to show">{seg}</div></div>
<div class="tv-stage" tabindex="0" aria-label="Floor plan. Drag to move, use the buttons to zoom."><div class="tv-move">{imgs}<svg viewBox="{x0} {y0} 400 180" data-ui aria-hidden="true">{g}<g class="tv-size" data-size>{sz}</g></svg>{pins}</div><div class="tv-zoom"><button data-z="1" aria-label="Zoom in">+</button><button data-z="-1" aria-label="Zoom out">−</button></div><div class="tv-cards" aria-live="polite">{cards}</div></div>
<div class="wrap tv-chips"><button class="chip" data-toggle="size" aria-pressed="false">Sizes</button><button class="chip" data-toggle="pins" aria-pressed="true">Hot spots</button>{chips}</div></section>
'''
