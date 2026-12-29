"""Off-road option: swaps the two torsion axles for four swing arms with air bags and checks the new parts against everything around them.
  python -X utf8 tools/offroad_check.py  -> plans/offroad.json.  Boxes are room to leave, not a finished suspension. A trailer builder has to pick and size the real one."""
import json, math
from systems_check import build, seg, PL, R
LIFT = 3.0; ADD = 275          # inches up in trail mode, extra pounds (estimate: arms, bags, pump, air tank, off-road hitch, tires)
def parts(p):
    o = {}; a0, a1 = p["axles"]
    for i, x in enumerate(p["axles"]):
        for sd, y in (("door", (15.6, 23.9)), ("road", (72.1, 80.4))):
            o[f"Swing arm {i+1}, {sd} side"] = ("axle", [x - 1.9, x + 14.9, *y, -16, -10.1])
            o[f"Air bag {i+1}, {sd} side"] = ("air", [x - 8.7, x - 2, *((17, 23.9) if sd == "door" else (72.1, 79)), -16.1, -10.1])
    return o
if __name__ == "__main__":
    out = {}
    for p in PL:
        B, N = build(p); B = {k: v for k, v in B.items() if not k.startswith("Axle")}; bad = []; new = parts(p); a1 = p["axles"][1]; moved = {}
        # what shifts for the off-road version: the gas riser goes ahead of the front arm, and on the fixed bed the front jacks do too
        for k in ("Gas main", "Gas to water heater"):
            g, r, pts, e = N[k]; N[k] = (g, r, [((a1 + 16.8, y, -16.6 if z == -15 else z) if abs(x - a1 - 12) < .01 and y > 70 else (x, y, z)) for x, y, z in pts], e); moved[k] = N[k]
        if p["id"] == "R":
            for k in [k for k in B if k.startswith(("Jack front", "Jack guard, front"))]: g, q = B[k]; B[k] = (g, [q[0] + 3.25, q[1] + 3.25, *q[2:]]); new[k + " (moved)"] = B.pop(k)
        # pump and air tank: first free spot between the rails
        P0 = None
        for x in range(8, int(p["length"]) - 40):
            for y in (25, 30, 44, 52, 60):
                q = [x, x + 14, y, y + 9, -13.5, -5]
                if all(min(min(q[2*k+1], w[2*k+1]) - max(q[2*k], w[2*k]) for k in range(3)) <= 0 for g, w in [*B.values(), *new.values()]) and all(math.dist(t, [min(max(t[k], q[2*k]), q[2*k+1]) for k in range(3)]) >= v[1] + .3 for v in N.values() for t in seg(v[2], 1)): P0 = q; break
            if P0: break
        if P0: new["Air pump and tank"] = ("air", P0)
        else: bad.append("no room for the pump")
        for a, (g, q) in new.items():
            for c, (h, w) in B.items():
                if h in ("tire", "well") and "arm" in a: continue
                o = [min(q[2*k+1], w[2*k+1]) - max(q[2*k], w[2*k]) for k in range(3)]
                if min(o) > .03 and h != "frame": bad.append((a, c, [round(v, 1) for v in o]))
                elif min(o) > .03 and "Jack" not in a: bad.append((a, c, [round(v, 1) for v in o]))
            for c, v in N.items():
                d, at = min((math.dist(t, [min(max(t[k], q[2*k]), q[2*k+1]) for k in range(3)]), t) for t in seg(v[2]))
                if d < v[1] - .03: bad.append((a, c, round(v[1] - d, 2), [round(z, 1) for z in at]))
        S = {k: list(seg(v[2])) for k, v in N.items()}
        for a, v in moved.items():
            for c, w in N.items():
                if c == a or c in v[3] or a in w[3]: continue
                d, at = min((math.dist(t, u), t) for t in S[a] for u in S[c][::2])
                if d < v[1] + w[1]: bad.append((a, c, round(v[1] + w[1] - d, 2), [round(z, 1) for z in at]))
            for c, (h, q) in B.items():
                if c in v[3]: continue
                d, at = min((math.dist(t, [min(max(t[k], q[2*k]), q[2*k+1]) for k in range(3)]), t) for t in S[a])
                if d < v[1] - .03: bad.append((a, c, round(v[1] - d, 2), [round(z, 1) for z in at]))
        print(p["name"], len(new), "new parts,", len(bad), "clashes"); [print("   ", b) for b in bad]
        out[p["id"]] = {"lift": LIFT, "add_lb": ADD, "boxes": {k: {"g": g, "q": q} for k, (g, q) in new.items()}, "clashes": len(bad)}
    (R / "plans/offroad.json").write_text(json.dumps(out, indent=1), encoding="utf8")
