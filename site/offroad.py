"""The off-road option: air suspension with three modes. Pictures from blender/offroad.py, parts from plans/offroad.json."""
import json

MODES = [("highway", "Highway", "It rides at the height we wind tested. The flat belly sits about 10 in off the road."),
         ("camp", "Camp", "Each wheel moves up or down on its own until the floor is level. It handles small slopes, and the jacks steady it."),
         ("trail", "Trail", "The camper rises about 3 in, so the belly clears about 13 in. Slow speeds only.")]


def option(b, k):
    pic, W = b["pic"], b["W"][k]
    o = json.loads((b["H"] / "plans/offroad.json").read_text(encoding="utf8"))[k]
    m = "R" if k == "R" else "U"
    name = b["PL"][k]["name"]
    seg = "".join(f'<button data-go="{a}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>' for i, (a, t, _) in enumerate(MODES))
    ims = "".join(f'<div class="flip{" on" if i == 0 else ""}" data-on="{a}">{pic(m + "-ride-" + a, name + " camper with air suspension, " + t.lower() + " mode")}</div>' for i, (a, t, _) in enumerate(MODES))
    txt = "".join(f'<p class="lead" data-on="{a}"{"" if i == 0 else " hidden"}>{d}</p>' for i, (a, _, d) in enumerate(MODES))
    film = b["ME"] / "U-ride.mp4"
    film = f'<figure data-r style="margin-top:2.4rem">{b["vid"]("U-ride", "U-ride-trail", "Film of the air suspension moving from the highway to a rocky trail, then leveling at camp")}<figcaption>Watch it work: highway, then a rocky trail, then leveling on a slope</figcaption></figure>' if film.exists() else ""
    row = lambda a, c, d: f"<tr><th>{a}</th><td>{c}</td><td>{d}</td></tr>"
    return f'''<section class="sec wrap" id="suspension" data-flip><div class="v-head" style="padding:0"><h2>Take the dirt road</h2><div class="seg" role="group" aria-label="Suspension mode">{seg}</div></div>
<div class="flips" data-r>{ims}</div><div class="grid" style="margin-top:1.6rem"><div class="col-l" aria-live="polite">{txt}<p class="small muted" style="margin-top:1rem">The skirt and near wheels are see-through here. Swing arms are orange and air bags are teal.</p></div>
<div class="col-r"><div class="tw"><table><thead><tr><th></th><th>Standard</th><th>Off-road option</th></tr></thead><tbody>{row("Suspension", "Two rubber torsion axles", "Four swing arms with air bags, no axle tubes")}{row("Tires", "Highway", "All-terrain, same size")}{row("Under the belly", "About 10 in", "About 10 in, 13 in lifted")}{row("Leveling", "Drive-on blocks", "Air, from inside")}{row("Loaded weight", f"About {round(W['loaded'], -1):,} lb", f"About {round(W['loaded'] + o['add_lb'], -1):,} lb")}{row("Best for", "Campgrounds and gravel", "Rough forest roads and washboard")}</tbody></table></div></div></div>{film}</section>
'''
