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
| **Fridge** | 12 V, sized for a 24 in wide opening. In the fixed bed camper it sits 6 in up, over the wheel cover. |
| **Wheels** | Two rubber torsion axles. The cover over the wheels has pins at the bottom and keyed latches on top, so it comes off for a flat tire. |
| **Leveling** | Four hand-cranked scissor jacks and a powered tongue jack. Powered leveling kits weigh around 350 lb. |

## What we fixed along the way

- The first check found 8 to 9 clashes in every layout. Tanks got narrower, crossmembers moved, and pump, drain and battery runs changed.
- The exact CAD model then showed air conditioning lines and wires poking through the slanted corners, which our own checker had missed. We moved them and taught the checker to test the outside skin.
- The propane tanks poked through the front cover, so the cover grew about 2 in on each side. The wind test ran with the slightly narrower one.
