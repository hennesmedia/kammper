"""Puts the latest wind and savings numbers into README.md and docs/FINDINGS.md"""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parents[1]; S = json.loads((H / "plans/savings.json").read_text()); M = S["models"]; A = S["assumes"]
t = "| Against an ordinary trailer of the same size | Wind drag, SUV and trailer | Power at 65 mph | Gas per 1,000 miles | Electric SUV range |\n|---|---|---|---|---|\n"
for k in "RULS":
    o, f, s = M[k]["ordinary"], M[k]["final"], M[k]["saves"]
    t += f"| {M[k]['name']} | **{s['drag_pct']}% less** | {o['hp']} → {f['hp']} hp | {o['gal_per_1000']} → {f['gal_per_1000']} gal, **{s['fuel_pct']}% less** | {o['range_miles']} → {f['range_miles']} miles |\n"
t += f"\nComputer wind test, flat road, no side wind. Gas is for a {A['tow_vehicle_lb']:,} lb V8 SUV. Range is for a {A['electric_vehicle_lb']:,} lb electric SUV with a {A['battery_kwh']} kWh battery. The three slide-outs share one body and one test. Nothing has been road tested."
if "pending" in json.loads((H / "wind/results.json").read_text()): t += " The fixed bed test is still running, so its row borrows the slide-out drag for now."
for f in ("README.md", "docs/FINDINGS.md"):
    p = H / f; s = p.read_text(encoding="utf8").replace("WINDTABLE", "<!--wind-->\n<!--/wind-->"); s = re.sub(r"<!--wind-->.*?<!--/wind-->", lambda m: f"<!--wind-->\n{t}\n<!--/wind-->", s, flags=re.S); p.write_text(s, encoding="utf8", newline="\n")
print("tables written")
