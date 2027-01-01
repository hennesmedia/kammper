"""The savings tool: which vehicle, how far, what it costs. The same math runs in the browser (src/site.js, function rig).
Drag comes from wind/results.json, measured behind one SUV and used for every vehicle."""
import html, json, math
from pathlib import Path
H = Path(__file__).resolve().parents[1]
J = lambda f: json.loads((H / f).read_text(encoding="utf8"))
V, GAS, W, RES = J("plans/vehicles.json"), J("plans/gas-prices.json"), J("plans/weights.json"), J("wind/results.json")
CARGO = 600
AREA = dict(o=RES["t_ordinary_T"]["drag_area_m2"], k=RES["t_final_T"]["drag_area_m2"])
FULL, LIGHT = W["U"]["loaded"], W["U"]["loaded_travel"]
OFF = FULL + J("plans/offroad.json")["U"]["add_lb"]
VE = {v["id"]: v for v in V["vehicles"]}


def hp(area, lb, mph=65):
    v = mph * .44704
    return .5 * 1.2 * area * v ** 3 / 745.7, .012 * lb * 4.448 * v / 745.7


def rig(vid, area, trailer, mph=65):
    c = VE[vid]
    a, r = hp(area, c["curb"] + CARGO + trailer, mph)
    p = a + r
    o = dict(hp=p, air=a, mpg=mph / (p / .85 * .45 / 6.1))
    if c["kind"] == "ev":
        o["kwh"] = p * .7457 / .88 / mph + .8 / mph
        o["range"] = c["kwh"] / o["kwh"]
        o["stops"] = max(0, math.ceil((500 - .9 * o["range"]) / (.7 * o["range"])))
    return o


def data():
    return json.dumps(dict(v=V["vehicles"], area=AREA, full=FULL, light=LIGHT, off=OFF, cargo=CARGO, gas=GAS["states"], us=GAS["us"], kwh=GAS["ev_kwh"]), separators=(",", ":"))


def tool(btn=""):
    """Electric first. The numbers in the page are right before any script runs."""
    a, b = rig("silverado", AREA["o"], FULL), rig("silverado", AREA["k"], FULL)
    opt = lambda k: "".join(f'<option value="{v["id"]}">{v["name"]}</option>' for v in V["vehicles"] if v["kind"] == k)
    st = "".join(f'<option value="{p}">{html.escape(s)}, ${p:.2f}</option>' for s, p in GAS["states"].items())
    save = 4000 * (a["kwh"] - b["kwh"]) * GAS["ev_kwh"]
    return f'''<div class="tool" data-tool data-kind="ev"><script type="application/json">{data()}</script>
<div class="switch" role="group" aria-label="Electric or gas"><button data-k="ev" aria-pressed="true">Electric</button><button data-k="gas" aria-pressed="false">Gas</button></div>
<div class="t-in"><label><span>Tow vehicle</span><select data-car="ev">{opt("ev")}</select><select data-car="gas" hidden aria-label="Gas tow vehicle">{opt("gas")}</select></label>
<label><span>Camper weight, loaded</span><select data-w><option value="full">Ready to camp, {round(FULL, -1):,} lb</option><option value="off">Off-road, {round(OFF, -1):,} lb</option><option value="light">Traveling light, {round(LIGHT, -1):,} lb</option></select></label>
<label data-only="gas" hidden><span>Gas price</span><select data-price><option value="{GAS["us"]}">US average, ${GAS["us"]:.2f}</option>{st}</select></label>
<label class="wide"><span>Miles towed in a year: <b data-mi>4,000</b></span><input type="range" data-miles min="500" max="15000" step="500" value="4000"></label></div>
<div class="t-out" aria-live="polite"><p class="t-head" data-head>{b["range"] - a["range"]:.0f} more miles on every charge</p>
<div class="bars two"><div class="bar" style="--c:#6b7074;--w:{100 * a["range"] / b["range"]:.0f}%"><span>Ordinary trailer, same size</span><i data-a>{a["range"]:.0f} miles</i></div><div class="bar" style="--c:var(--accent);--w:100%"><span>Kammper</span><i data-b>{b["range"]:.0f} miles</i></div></div>
<dl class="t-facts"><div><dt data-f1>Saved in a year</dt><dd data-usd>${save:,.0f}</dd></div><div><dt data-f2>Charging stops on a 500 mile day</dt><dd data-stops>{b["stops"]}, not {a["stops"]}</dd></div><div><dt>Can it tow this?</dt><dd class="fit" data-fit>Yes, with about {(VE["silverado"]["tow"] - FULL) // 100 * 100:,.0f} lb to spare.</dd></div></dl></div></div>{btn}'''


def curve():
    """Power needed at each speed, electric pickup, ordinary trailer against Kammper."""
    X, Y = lambda m: 60 + (m - 40) / 35 * 520, lambda p: 330 - p / 150 * 300
    pts = {k: [(m, rig("silverado", AREA[k], FULL, m)["hp"]) for m in range(40, 76)] for k in "ok"}
    d = lambda k: "M" + "L".join(f"{X(m):.1f} {Y(p):.1f}" for m, p in pts[k])
    grid = "".join(f'<line x1="60" x2="580" y1="{Y(p)}" y2="{Y(p)}" stroke="currentColor" stroke-opacity=".14"/><text x="50" y="{Y(p) + 5}" text-anchor="end">{p}</text>' for p in (0, 50, 100, 150))
    ticks = "".join(f'<text x="{X(m)}" y="356" text-anchor="middle">{m}</text>' for m in (45, 55, 65, 75))
    dot = "".join(f'<circle class="pt" cx="{X(m):.1f}" cy="{Y(p):.1f}" r="13" fill="transparent"><title>{n}, {m} mph: {p:.0f} hp</title></circle>' for k, n in (("o", "Ordinary trailer"), ("k", "Kammper")) for m, p in pts[k][::5])
    o, k = pts["o"][-1][1], pts["k"][-1][1]
    return f'''<figure class="chart"><svg viewBox="0 0 700 372" role="img" aria-label="Power needed to keep moving. At 45 mph the ordinary trailer needs {pts["o"][5][1]:.0f} horsepower and the Kammper {pts["k"][5][1]:.0f}. At 75 mph it is {o:.0f} against {k:.0f}." data-ui>{grid}{ticks}<path d="{d("o")}" fill="none" stroke="#b9c0c4" stroke-width="3"/><path d="{d("k")}" fill="none" stroke="#d8702a" stroke-width="3"/><text x="590" y="{Y(o) + 5}" class="lb">Ordinary</text><text x="590" y="{Y(k) + 5}" class="lb">Kammper</text>{dot}</svg><figcaption>Horsepower needed to hold a steady speed, by miles per hour. Electric pickup and a loaded slide-out trailer, flat road.</figcaption></figure>'''


def table():
    r = ""
    for v in V["vehicles"]:
        a, b, l = rig(v["id"], AREA["o"], FULL), rig(v["id"], AREA["k"], FULL), None
        if v["kind"] == "ev":
            c = f'{a["range"]:.0f} miles</td><td>{b["range"]:.0f} miles'
        else:
            c = f'{a["mpg"]:.1f} mpg</td><td>{b["mpg"]:.1f} mpg'
        fit = "Yes" if v["tow"] >= FULL * 1.05 else ("Only traveling light, with almost nothing to spare" if v["tow"] >= LIGHT else "No")
        r += f'<tr><th>{v["name"]}<br><span class="muted">{v["type"]}</span></th><td>{v["towtxt"]}</td><td>{fit}</td><td>{c}</td></tr>'
    return f'<div class="tw" data-r><table><thead><tr><th>Vehicle</th><th>Tow limit</th><th>Tows one ready to camp?</th><th>With an ordinary trailer</th><th>With a Kammper</th></tr></thead><tbody>{r}</tbody></table></div>'


TILE = """AK:0,0 ME:11,0 VT:10,1 NH:11,1 WA:1,2 ID:2,2 MT:3,2 ND:4,2 MN:5,2 IL:6,2 WI:7,2 MI:8,2 NY:9,2 RI:10,2 MA:11,2 OR:1,3 NV:2,3 WY:3,3 SD:4,3 IA:5,3 IN:6,3 OH:7,3 PA:8,3 NJ:9,3 CT:10,3 CA:1,4 UT:2,4 CO:3,4 NE:4,4 MO:5,4 KY:6,4 WV:7,4 VA:8,4 MD:9,4 DE:10,4 AZ:2,5 NM:3,5 KS:4,5 AR:5,5 TN:6,5 NC:7,5 SC:8,5 DC:9,5 OK:4,6 LA:5,6 MS:6,6 AL:7,6 GA:8,6 HI:0,7 TX:4,7 FL:9,7"""
AB = dict(zip("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(),
              "Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming".split(",")))


def states():
    """Gas price in every state, and what a Kammper saves there on 4,000 miles behind a gas SUV."""
    g = 4000 / rig("gcv8", AREA["o"], FULL)["mpg"] - 4000 / rig("gcv8", AREA["k"], FULL)["mpg"]
    s = ""
    for t in TILE.split():
        k, xy = t.split(":")
        x, y = map(int, xy.split(","))
        p = GAS["states"][AB[k]]
        lv = sum(p >= q for q in (3, 3.25, 3.75))
        s += f'<li class="s{lv}" style="grid-column:{x + 1};grid-row:{y + 1}" title="{AB[k]}: ${p:.2f} a gallon, saves about ${g * p:.0f}"><b>{k}</b><span>{p:.2f}</span></li>'
    return s, g


KW, NIGHT, SUN = 7.7, 10, 2.0        # 32 amps at 240 volts, hours on the plug, kWh a sunny day of roof solar could put in the car


def night(vid="silverado"):
    """Towing miles added by a night on the camper's charger. 90 percent of the power reaches the battery."""
    return KW * NIGHT * .9 / rig(vid, AREA["k"], FULL)["kwh"]


def charge(pic):
    mi = 5 * round(night() / 5)
    sun = SUN / rig("silverado", AREA["k"], FULL)["kwh"]
    return f'''<section class="dark" id="charge"><div class="clip" data-r>{pic("U-charge", "Kammper EV travel trailer plugged in to a campground power post, with an electric pickup charging from the camper")}</div><div class="wrap sec"><div class="grid"><div class="col-l" data-r><h2>Wake up with more range</h2><p class="lead" style="margin-top:1.4rem">Plug the camper into a 50 amp site. Then plug the car into the camper.</p><p style="margin-top:1.2rem">Ten hours adds about {mi} miles of towing. Leave the camper at the site and it goes about twice as far.</p></div>
<dl class="col-r points two" data-r style="--i:1"><div><dt><h3>Shares the power</h3></dt><dd>The charger gives the car up to {KW} kW. It slows down when the air conditioner needs a turn.</dd></div><div><dt><h3>Sun helps a little</h3></dt><dd>The roof can spare about {sun:.0f} towing miles on a sunny day. The camper uses most of its solar itself.</dd></div><div><dt><h3>Works both ways</h3></dt><dd>Some electric trucks can power the camper. The Silverado EV offers up to 10.2 kW.</dd></div><div><dt><h3>Ask the campground</h3></dt><dd>Some charge extra for cars, and some don't allow it.</dd></div></dl></div></div></section>
'''


def gains():
    """Every advantage in one place, worked out from the wind test: lowest and highest over all four campers and every vehicle, same trailer weight on both sides."""
    out = dict(range=[], mpg=[], fuel=[], stops=[], fast=[])
    for o, k, lay in (("t_ordinary_T", "t_final_T", "U"), ("t_ordinary_R", "t_final_R", "R")):
        lb, ao, ak = W[lay]["loaded"], RES[o]["drag_area_m2"], RES[k]["drag_area_m2"]
        for v, c in VE.items():
            a, b = rig(v, ao, lb), rig(v, ak, lb)
            if c["kind"] == "ev":
                out["range"].append(100 * (b["range"] / a["range"] - 1)); out["stops"].append(a["stops"] - b["stops"])
                out["fast"].append(100 * (rig(v, ak, lb, 75)["range"] / rig(v, ao, lb, 75)["range"] - 1))
            else:
                out["mpg"].append(100 * (b["mpg"] / a["mpg"] - 1)); out["fuel"].append(100 * (1 - a["mpg"] / b["mpg"]))
    out = {k: (round(min(q)), round(max(q))) for k, q in out.items()}
    out["pull"] = tuple(round(RES[a]["drag_lb"] - RES[b]["drag_lb"], -1) for a, b in (("t_ordinary_T", "t_final_T"), ("t_ordinary_R", "t_final_R")))
    return out


def advantage():
    g = gains()
    r = lambda q: f"{q[0]} to {q[1]}%"
    T = [(r(g["range"]), "farther on a charge", "Every electric SUV and pickup we checked, at 65 mph."),
         (r(g["mpg"]), "more miles per gallon", f"That is {g['fuel'][0]} to {g['fuel'][1]}% less gas for the same trip."),
         ("Half", "the wind drag of an ordinary trailer", "The trailer on its own, same length, width and height."),
         (f"{g['pull'][0]:.0f} lb", "less pull on the hitch at 65 mph", f"Steady, for as long as you drive. The fixed bed saves {g['pull'][1]:.0f} lb."),
         (f"Up to {g['stops'][1]}", "fewer charging stops", "On a 500 mile day, with the smaller batteries."),
         (r(g["fast"]), "farther at 75 mph", "The faster you drive, the more the shape is worth.")]
    return '<ul class="adv" data-r>' + "".join(f"<li><b>{a}</b><h3>{b}</h3><p>{c}</p></li>" for a, b, c in T) + "</ul>"
