"""The plans, "use the design" and contact pages. Called by build.py, which passes its helpers in as b."""
import json

HOW = dict(
    R=("The bed never moves, so the heavy electrical parts live under it. The battery and inverter sit side by side under the queen, and one wire runs up the wall and along to the breaker panel by the kitchen.",
       [("power", "Battery and inverter with the bed taken away. The orange line is the main wire", "g12"), ("water", "Kitchen with the front off: sink drain, pump and tankless water heater", "g6"),
        ("bath", "Clear floor, so you can see the tanks right under the bathroom", "g6"), ("under", "Frame, tanks, propane line and spare tire from below", "g6"), ("solar", "Solar panels lie nearly flat behind a small wind ramp", "g6")]),
    U=("The bed slides through the back, so nothing can live there. Battery, inverter, pump and water heater all share the kitchen cabinet instead. That keeps most pipe and wire runs short.",
       [("water", "Kitchen with the front off: cold water in blue, hot in red, drain in white, propane in yellow", "g12"), ("power", "The same cabinet, from the power side. The breaker panel is at eye level", "g6"),
        ("bath", "Clear floor, so you can see the drains fall into the tanks", "g6"), ("front", "Propane rolls out on a tray. A sealed wall splits it from the air conditioner", "g6"), ("under", "Frame, tanks and propane line from below", "g6")]),
    L=("Pipes, tanks and power match the U sofa plan part for part. Only the furniture changes, so one set of parts builds either one.",
       [("water", "The same kitchen cabinet as the U sofa plan", "g6"), ("solar", "The same roof and solar panels", "g6")]),
    S=("One wet room means one shower drain that drops straight into the gray tank, and two fewer water lines across the floor. The fridge moves to the road side by the kitchen, which frees a wall for the longer sofa.",
       [("bath", "One wet room. The drain drops straight down into the tank", "g12"), ("water", "Kitchen with the front off", "g6"), ("power", "Battery and inverter in the kitchen cabinet", "g6")]))


def plans(b):
    pic, row, PL, INFO, FN = b["pic"], b["row"], b["PL"], b["INFO"], b["FN"]
    SY = json.loads((b["H"] / "plans/systems.json").read_text(encoding="utf8"))
    s = b["head"]("Free camper plans: drawings, DXF and STEP files | Kammper", "Free travel trailer plans for four layouts. Floor plans, frame, plumbing, wiring, propane and solar, worked out up close, with PDF, DXF and STEP files.", True, "plans.html", "U-sys-water")
    jump = "".join(f'<a href="#{INFO[k]["slug"]}">{PL[k]["name"]}</a>' for k in "RULS")
    s += f'''<section class="wrap" style="padding-block:clamp(2rem,6vw,5rem) calc(var(--sec)*.4)"><div class="grid"><h1 class="half-l" data-r>Free camper plans</h1><div class="half-r" data-r style="--i:1"><p class="lead">Drawings to print, files for your CAD program, and a close look at how the pipes, power and tanks work in each one.</p><div class="seg jump" style="margin-top:1.4rem">{jump}</div></div></div></section>'''
    for i, k in enumerate("RULS"):
        q, (t, shots), g = FN[k], HOW[k], SY[k]["gallons"]
        gal = "".join(f'<figure class="{c}" data-r>{pic(("U" if k == "L" else k) + "-sys-" + n, cap + ", " + PL[k]["name"] + " camper plans")}<figcaption>{cap}</figcaption></figure>' for n, cap, c in shots)
        s += f'''<section class="planset c{i}" id="{INFO[k]["slug"]}"><div class="wrap"><div class="grid" style="align-items:center"><div class="col-l" data-r><h2>{PL[k]["name"]}</h2><p class="lead" style="margin:1rem 0 1.2rem">{t}</p><p>Tanks hold {g["Fresh"]} gallons of fresh water, {g["Gray"]} of gray and {g["Black"]} of black. We checked {SY[k]["parts"]} parts and {SY[k]["runs"]} pipes and wires against each other, with no clashes. Every drain runs downhill.</p></div><figure class="col-r" data-r style="--i:1">{pic(k + "-in-roofoff", PL[k]["name"] + " camper floor plan with the roof off", sizes="(max-width:960px) 100vw, 50vw")}</figure></div><div class="gal" style="margin-top:var(--g)">{gal}</div><div class="files">{row(f"files/kammper-{q}.pdf", "Drawings", "PDF, 6 sheets, 17 by 11 in")}{row(f"files/kammper-{q}.dxf", "Full-size drawing", "DXF, inches, layered")}{row(f"files/kammper-{q}.step", "3D model", "STEP, inches, named parts")}</div></div></section>
'''
    s += f'''<section class="dark"><div class="wrap sec"><div class="grid" style="align-items:center"><div class="col-l" data-r><h2>Jacks that stay out of the way</h2><p class="lead" style="margin-top:1.4rem">Many trailer jacks hang below the frame and catch on driveways. Ours fold up inside the flat belly.</p><p style="margin-top:1.2rem">The jack's own foot plate closes the hole, so the bottom stays smooth. A metal ramp in front and behind sits three quarters of an inch lower. If you drag over a curb, the ramp hits first and slides across.</p><p>They are ordinary hand-cranked scissor jacks, about 4 1/4 in tall when folded.</p></div><figure class="col-r" data-r style="--i:1">{pic("U-sys-jacks", "Camper scissor jack wound down behind its metal ramp, the other jack folded flush")}<figcaption>One jack down, the other folded flush behind its ramp</figcaption></figure></div></div></section>
'''
    return s


def use(b):
    btn, pic = b["btn"], b["pic"]
    yes = ["Build one for yourself or your family", "Change the plans to fit you", "Teach with them, or use them at a school or club", "Share your version for free, with credit to Kammper and the same terms"]
    no = ["Sell the plans, or put them in something you sell", "Sell campers or parts made from the design", "Build one for a paying customer", "Use the pictures or films to advertise a product"]
    li = lambda x: "".join(f"<li>{q}</li>" for q in x)
    s = b["head"]("Use the camper design: free to build, licensed to sell | Kammper", "Build your own camper from these plans for free. Companies need written permission to sell or build it commercially. See what is allowed, and how to license or buy the design.", True, "use.html", "S-parkway")
    s += f'''<section class="wrap" style="padding-block:clamp(2rem,6vw,5rem) calc(var(--sec)*.5)"><div class="grid"><h1 class="half-l" data-r>Free to build, not free to sell</h1><p class="lead half-r" data-r style="--i:1">If you are building your own camper, take the plans and go. If money changes hands, you need written permission first.</p></div></section>
<section class="wrap" style="padding-bottom:var(--sec)"><div class="grid"><div class="half-l ok" data-r><h2>Go ahead</h2><ul>{li(yes)}</ul></div><div class="half-r ask" data-r style="--i:1"><h2>Ask first</h2><ul>{li(no)}</ul></div></div><p class="small muted" style="margin-top:1.4rem;max-width:80ch">The plans, drawings, pictures and text are © 2026 Hennes Media, shared under <a class="txt" href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. The code is under PolyForm Noncommercial 1.0.0. This page is a summary, and the license files are what counts.</p></section>
<section class="dark"><div class="wrap sec grid"><h2 class="col-l" data-r>Why we made this</h2><div class="col-r" data-r style="--i:1"><p class="lead">We would love to see camping move this way. Towing is going electric, and most trailers are still boxes.</p><p style="margin-top:1.2rem">So here is a worked-out starting point for anyone with the tools and the nerve. Welded honeycomb panels, like some lightweight trailers already use, would suit it well. If you build one, please show us.</p></div></div></section>
<section class="offer" id="companies"><div class="wrap sec grid" style="align-items:center"><div class="col-l" data-r><h2>For camper builders</h2><p class="lead" style="margin-top:1.4rem">Electric trucks and SUVs need a trailer that doesn't drain them. Here is one already worked out: four layouts, 3D models, a wind test and a weight list.</p><p style="margin-top:1.2rem">License it or buy it outright. We are open on how it is paid for, and a finished camper as part of the deal would make us very happy.</p><div class="btns" style="margin-top:2rem">{btn("Start a conversation", "contact.html?about=license")}</div></div><figure class="col-r" data-r style="--i:1">{pic("tow-pickup", "Electric pickup towing the Kammper")}</figure></div></section>
<section class="sec wrap"><h2 data-r style="margin-bottom:2rem">What a builder gets</h2><div class="points"><div data-r><h3>3D models and drawings</h3><p>STEP files with named parts, full-size DXF drawings and print sheets for all four layouts.</p></div><div data-r style="--i:1"><h3>Tests to check</h3><p>Wind, weight, person fit, pipes and wires, with the scripts that ran them.</p></div><div data-r style="--i:2"><h3>Honest open items</h3><p>A list of what still needs an engineer. The frame, welds, slide-out and hitch come first.</p></div></div></section>
'''
    return s


def contact(b):
    s = b["head"]("Contact: camper plans, licensing and questions | Kammper", "Ask about the free camper plans, or about licensing or buying the Kammper travel trailer design.", True, "contact.html", "R-lake")
    f = lambda i, t, k="input", x="": f'<label for="{i}">{t}</label><{k} id="{i}" name="{i}" {x}>' + (f"</{k}>" if k == "textarea" else "")
    s += f'''<section class="wrap" style="padding-block:clamp(2rem,6vw,5rem) var(--sec)"><div class="grid"><div class="col-l"><h1 data-r>Talk to us</h1><p class="lead" data-r style="margin-top:1.4rem;--i:1">Building your own, or thinking of building many? Send a note.</p><p data-r style="margin-top:1.2rem;--i:2">You don't need to ask before building one for yourself. The <a class="txt" href="plans.html">plans are here</a>.</p></div>
<form class="col-r form" data-contact="{b["SET"]["contact"]}" data-r style="--i:1"><label for="about" style="margin-top:0">What is it about?</label><select id="about" name="about" required><option value="plans">A question about the plans</option><option value="license">Licensing the design for a company</option><option value="buy">Buying the design</option><option value="other">Something else</option></select>{f("name", "Your name", x='autocomplete="name" required maxlength="100"')}{f("email", "Your email", x='type="email" autocomplete="email" required maxlength="200"')}{f("company", "Company, if there is one", x='autocomplete="organization" maxlength="150"')}{f("message", "Message", "textarea", 'rows="6" required maxlength="4000"')}<div class="hp" aria-hidden="true">{f("website", "Leave this empty", x='tabindex="-1" autocomplete="off"')}</div><button class="btn" type="submit">Send{b["ARROW"]}</button><p class="form-say" role="status"></p><p class="small muted">We only use your email to write back.</p></form></div></section>
'''
    return s


def engines(b):
    """robots.txt and sitemap.xml. Closed to search engines until settings.json says public."""
    D, S = b["D"], b["SET"]
    if S["public"] and S["url"]:
        (D / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in b["PAGES"]) + "</urlset>", encoding="utf8")
        (D / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {S['url'].rstrip('/')}/sitemap.xml\n", encoding="utf8")
    else:
        (D / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf8")
