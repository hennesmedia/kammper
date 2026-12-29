# Pipes, power, heat and air

Everything has a real size and a real path in `plans/systems.json`. `tools/systems_check.py` tests every part against every other part, the walls and the floor. **Latest result: no clashes in any of the four layouts, and every drain runs downhill.** Fittings, brackets and small wires are not in the test.

You can see it all in the website's 3D viewer under "Pipes and power".

| System | How it works |
|---|---|
| **Water** | Fresh 31 gal, gray 30 gal, black 35 gal, hung between the frame rails near the axles. Blue and red PEX, PVC drains, all hidden. Travel with them empty and fill at camp. |
| **Freezing** | A flat foam-core belly closes in the tanks, and a furnace duct warms them. Low drains at both ends of the water lines, worked from outside. |
| **Air conditioning** | A split unit, like a house. The outside half sits in the front cover, so nothing stands on the roof and the cover helps smooth the air. The drain runs downhill the whole way out through the floor. |
| **Heat and hot water** | Propane furnace and tankless water heater. Two propane tanks slide out on a tray at the front, behind a sealed wall. |
| **Power** | 12 V battery bank, inverter-charger and three solar panels that lie nearly flat. About 1,850 watt-hours a day without air conditioning. Around 600 W of solar covers that on a sunny day. |
| **Air conditioning off the grid** | Not realistic. Eight hours a day would take about 2,200 W of panels, more than the roof holds. |
| **Car charger** | A 32 amp, 240 volt charger in the road-side wall next to the breaker panel, away from the propane. It needs a 50 amp plug and a load manager, so the camper and car never ask for more than the site gives. Up to 7.7 kW, about 40 lb with the heavier wire (estimate, not in the weight totals). |
| **Fridge** | 12 V, sized for a 24 in wide opening. In the fixed bed camper it sits 6 in up, over the wheel cover. |
| **Wheels** | Two rubber torsion axles. The cover over the wheels has pins at the bottom and keyed latches on top, so it comes off for a flat tire. |
| **Leveling** | Four hand-cranked scissor jacks and a powered tongue jack. The jacks fold up above the flat belly, and a small metal ramp in front and behind keeps curbs off them. Powered leveling kits weigh around 350 lb. |
| **Off-road option** | Four swing arms with air bags instead of two torsion axles, all-terrain tires, an air pump and a hitch that twists. Rises about 3 in for trails, levels itself on small slopes. About 275 lb more (estimate). |

## What we fixed along the way

- The first check found 8 to 9 clashes in every layout. Tanks got narrower, crossmembers moved, and pump, drain and battery runs changed.
- The exact CAD model then showed air conditioning lines and wires poking through the slanted corners, which our own checker had missed. We moved them and taught the checker to test the outside skin.
- The propane tanks poked through the front cover, so the cover grew about 2 in on each side. The wind test ran with the slightly narrower one.

## The off-road option

`tools/offroad_check.py` swaps the axles for swing arms and air bags and tests them against everything else. **No clashes in any layout.** One gas pipe moves, and on the fixed bed the front jacks move 3 1/4 in forward.

One published trailer air suspension has about 5.5 in of wheel travel. We use 3 in of that for lift and leave the rest for bumps. `blender/offroad_film.py` works out every arm angle from the ground under the wheel. The arms and bags are spaces to fill, not a finished suspension. A suspension maker has to pick and size the real parts.
