"""The 24 x 36 in poster: python -X utf8 tools/poster.py  -> wind/kammper-poster.pdf and .png  (needs Chrome)"""
import json, os, subprocess, tempfile
from pathlib import Path
H = Path(__file__).resolve().parents[1]
S = json.loads((H / "plans/savings.json").read_text(encoding="utf8")); M = S["models"]; A = S["assumes"]
P = {p["id"]: p["name"] for p in json.loads((H / "plans/plans.json").read_text(encoding="utf8"))["plans"]}
CH = os.environ.get("CHROME_PATH", "C:/Program Files/Google/Chrome/Application/chrome.exe")
U = lambda p: (H / p).as_uri()
hero = next(p for p in ("media/final/silverado-rear.png", "media/final/tow-desert.png", "media/final/home-wide.png", "media/base/tow-desert.png") if (H / p).exists())
lo = min(m["saves"]["fuel_pct"] for m in M.values()); mx = max(m["ordinary"]["gal_per_1000"] for m in M.values()); u = M["U"]
rows = ""
for k in "RULS":
    o, f, s = M[k]["ordinary"], M[k]["final"], M[k]["saves"]
    rows += f'''<div class="m"><h3>{P[k]}</h3><div class="b"><i style="width:{100*o['gal_per_1000']/mx:.1f}%;background:#6b7074">{o['gal_per_1000']} gal</i><i style="width:{100*f['gal_per_1000']/mx:.1f}%;background:#b5480f">{f['gal_per_1000']} gal</i></div><p><b>${s['dollars_per_1000']}</b> saved</p><p><b>{f['range_miles']} mi</b> electric range, not {o['range_miles']}</p></div>'''
html = f'''<!doctype html><meta charset="utf-8"><title>Kammper poster</title><style>
@font-face{{font-family:LF;src:url({U("site/lib/franklin.woff2")});font-weight:100 900}}@page{{size:24in 36in;margin:0}}
*{{box-sizing:border-box;margin:0}}body{{width:24in;height:36in;background:#3e4245;color:#f7f9fa;font:400 .34in/1.4 LF;-webkit-print-color-adjust:exact;overflow:hidden}}
.top{{height:12.6in;position:relative;overflow:hidden}}.top img{{width:100%;height:100%;object-fit:cover;object-position:50% 70%}}
h1{{font-size:2.75in;line-height:.95;letter-spacing:-.045em;font-weight:720}}h2{{font-size:.85in;line-height:1.02;letter-spacing:-.03em;font-weight:680}}h3{{font-size:.4in;letter-spacing:-.01em;font-weight:680;line-height:1.1}}
.pad{{padding:.95in 1.2in 0}}.lead{{font-size:.52in;line-height:1.32;margin-top:.4in;max-width:20in}}
.w{{display:grid;grid-template-columns:1fr 1fr;gap:.5in;margin-top:.7in}}.w img{{width:100%;display:block}}.w p{{display:flex;justify-content:space-between;align-items:baseline;margin-top:.2in;font-size:.4in}}.w b{{font-size:.95in;letter-spacing:-.03em;line-height:1}}
.m{{display:grid;grid-template-columns:4.7in 1fr 3.1in 5.6in;gap:.4in;align-items:center;padding:.17in 0}}.b{{display:grid;gap:.07in}}.b i{{height:.42in;display:flex;align-items:center;justify-content:flex-end;padding-right:.16in;font-style:normal;font-weight:650;font-size:.27in;white-space:nowrap}}
.foot{{position:absolute;left:1.2in;right:1.2in;top:34.05in;display:flex;justify-content:space-between;align-items:flex-end;font-size:.25in;line-height:1.4}}.foot img{{width:4.6in;display:block}}
</style><body><div class="top"><img src="{U(hero)}"></div>
<div class="pad"><h1>Same size.<br>{lo}% less fuel.</h1><p class="lead">Most of your gas goes to pushing air. Lean the nose back, narrow the tail, cover the wheels, smooth the belly, clear the roof. The trailer itself pulls back half as hard.</p>
<div class="w"><div><img src="{U("wind/flow-ordinary-T.png")}"><p><span>Ordinary trailer</span><b>{u['ordinary']['hp']} hp</b></p></div><div><img src="{U("wind/flow-final-T.png")}"><p><span>Kammper slide-out</span><b style="color:#d8702a">{u['final']['hp']} hp</b></p></div></div>
<h2 style="margin:.75in 0 .35in">Every 1,000 miles you tow</h2>{rows}</div>
<div class="foot"><p style="max-width:14.2in">Computer wind tunnel, 65 mph, flat road, no side wind. Power is for the SUV and trailer together. Ordinary means a plain box trailer with the same length, width, height and weight. Gas at ${A['gas_dollars']} a gallon with a V8 SUV, range with a {A['battery_kwh']} kWh electric SUV. A concept: not built or road tested yet. SUV shape in the test by supercarmodels, pickup model by Ddiaz Design, both CC BY 4.0. Free plans at kammper.pages.dev</p><img src="{U("site/brand/logo/kammper-name-color-on-dark.svg")}" alt="Kammper"></div></body>'''
t = Path(tempfile.mkdtemp()) / "poster.html"; t.write_text(html, encoding="utf8")
c = [CH, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars", "--virtual-time-budget=8000"]
subprocess.run(c + ["--no-pdf-header-footer", f"--print-to-pdf={H/'wind/kammper-poster.pdf'}", t.as_uri()], capture_output=True)
subprocess.run(c + ["--window-size=2304,3456", f"--screenshot={H/'wind/kammper-poster.png'}", t.as_uri()], capture_output=True)
print("poster", (H / "wind/kammper-poster.pdf").stat().st_size)
