# Pipes, power, heat and air

Everything has a real size and a real path in `plans/systems.json`. `tools/systems_check.py` tests every part against every other part, the walls and the floor. **Latest result: no clashes in any of the four layouts, and every drain runs downhill.** Fittings, brackets and small wires are not in the test.

You can see it all in the website's 3D viewer under "Pipes and power".

| System | How it works |
|---|---|
| **Water** | Fresh 31 gal, gray 30 gal, black 35 gal, hung between the frame rails near the axles. Blue and red PEX, PVC drains, all hidden. Travel with them empty and fill at camp. |
| **Freezing** | A flat foam-core belly closes in the tanks, and a furnace duct warms them. Low drains at both ends of the water lines, worked from outside. |
| **Air conditioning** | A split unit, like a house. The outside half sits in the front cover, so nothing stands on the roof and the cover helps smooth the air. The drain runs downhill the whole way out through the floor. |
| **Heat and hot water** | Propane furnace and tankless water heater. Two 20 lb aluminum propane tanks slide out on a tray at the front, behind a sealed wall. |
| **Power** | A small lithium battery (about 100 Ah, half the old volume), inverter-charger and three solar panels that lie nearly flat. The 130 lb line for battery, inverter, charger and solar is roughly: panels 72 lb, battery 24, inverter-charger 24, charge controller, switch and fuse block 6, cables 4 (all estimates). Charge controller, main battery switch and fuse block sit in one row by the inverter (sizes are guesses). On the slide-outs all of it is in the kitchen cabinet. On the fixed bed it is in the front storage behind its own door, for weight on the hitch; the propane tanks are outside that wall in their own vented bay, and the wall has to stay gas tight. The fridge runs on propane, so the battery can stay small. The older 12 V design used about 1,850 watt-hours a day without air conditioning, and the fridge was a large part of that. The new total is not worked out yet. The battery holds about 1,280. |
| **Air conditioning off the grid** | Not realistic. Eight hours a day would take about 2,200 W of panels, more than the roof holds. |
| **Car charger** | A 32 amp, 240 volt charger in the road-side wall next to the breaker panel, away from the propane. It needs a 50 amp plug and a load manager, so the camper and car never ask for more than the site gives. Up to 7.7 kW, about 40 lb with the heavier wire (estimate, now in the weight totals). |
| **Fridge** | The same tall 8 cu ft two-way fridge (propane, or 120 V on hookups) with a freezer on top, in all four layouts. Cutout 59 7/8 in high, 23 1/2 wide, 24 deep. About 134 lb (shop listings run 122 to 150 lb, not confirmed by the maker). It sits 6 to 6 1/2 in up, over the wheel cover. A short propane line with its own shutoff comes off the gas main. A louvered intake door sits low in the wall behind it, the same 15 x 15 in size as the heater door with its top edge on the same line, and the hot air leaves through a sealed pipe to a low roof vent straight above, standing about 3 in over the roof, clear of the solar panels, fans and awning. On the long sofa layout the pipe jogs forward under the roof to clear the panels. The roof vent is not in the wind test. |
| **Hookups** | One row of four identical round flush caps on the road side, about 36 in off the ground, 6 in apart: fresh fill, city water, internet (both connections under one cap) and 50 amp power, with small labels above. Water caps are 12 in or more from the heater door and away from the battery and other power gear. The fill pipe falls the whole way to the tank, about 13 in in all. The sewer outlet stays low under the frame, about 12 in off the ground. |
| **Shore cord** | A separate 50 amp cord that plugs into the side, so the buyer picks the length. We count a 15 ft cord, about 11 lb; 25 ft weighs about 16 lb (from the wire: three 6 gauge and one 8 gauge copper, jacket and ends). It coils into a box of about 18 x 18 x 6 in in the storage. |
| **Sewer hose box** | A sealed tube about 5.5 in across and 4 ft long, on the road side in all four layouts, with its own door, stripe and skirt carried across, and a drain. A folded hose support (about 24 x 8 x 6 in, 5 lb, both guesses) is stored on the door side, away from the cord and the water. |
| **Mud tray** | A thin aluminum diamond plate pan just inside the entry door, set about 3/8 in down into the floor so its rim is level. It catches mud and melting snow and keeps them off the vinyl. About 5 lb (estimate). It has no drain: wipe it out. |
| **Entry door** | A thin aluminum screen door sits inside the main door; both swing out. Coat hooks beside it, with a low row for kids on the slide-outs. |
| **Entry steps** | Two steps, 9 in deep and about 20 in wide, behind a flush door under the entry door. Drop the door and it hangs straight down. Pull, and both steps swing out with the low one tucked under the top one; then the low one drops into place. Climbs of 9 1/4, 9 1/4 and 9 1/2 in. A steel frame bolts up into two cross tubes, and nothing touches the ground. Checked by computer that no part hits the opening or the door on the way out. Bought double steps are shorter than this, so the side arms may have to be made longer. |
| **Step lights** | A warm strip over the steps, one under the front edge of each step, one in the grab handle recess, and the glow lights under the skirt. |
| **Room for seals** | Every door and hatch frame is about 3 in or more from the next one, so each has its own seal and lip (`tools/gap_check.py`). |
| **Skirt storage** | Boxes behind flush doors where nothing else sits between the skirt and the frame rail: three on the slide-outs, two on the fixed bed, each about 18 x 14 x 10 in. Good for blocks, hoses and gloves. |
| **Outside plug** | One 120 volt outlet on the door side behind its own small flush door, away from the outside shower. It has to be a ground-fault (GFCI) outdoor type; an electrician picks the part. |
| **Wheels** | Two rubber torsion axles. The cover over the wheels has pins at the bottom and keyed latches on top, so it comes off for a flat tire. |
| **Leveling** | Four hand-cranked scissor jacks set side to side, and a powered tongue jack. The jacks are about 24 in long and 4 1/4 in tall when folded, and all four weigh about 60 lb (estimate). Wide rubber-faced pads stand on the ground and close the holes in the flat belly on the road, with small metal ramps for curbs. The pads and the round crank covers in the skirt are our idea. Level side to side first with stackable blocks under the wheels, then front to back with the tongue jack, then lower the scissor jacks to steady it. The tongue jack has a flip foot that folds up by itself for travel. We also tried two electric stabilizers: about 84 lb more, and they can't level. |
| **Off-road option** | Four swing arms with air bags instead of two torsion axles, all-terrain tires, an air pump and a hitch that twists. Rises about 3 in for trails, levels itself on small slopes. About 275 lb more (estimate). |

## What we fixed along the way

- The light version is the main version now. Roof is plain fiberglass with no spray-on liner. The cabinet, slide-out box, bunk and sofa weight cuts are targets, not drawn designs: the pictures and models show the same cabinets as before. The smaller battery and the new fridge are drawn.
- The first check found 8 to 9 clashes in every layout. Tanks got narrower, crossmembers moved, and pump, drain and battery runs changed.
- The exact CAD model then showed air conditioning lines and wires poking through the slanted corners, which our own checker had missed. We moved them and taught the checker to test the outside skin.
- The propane tanks poked through the front cover, so the cover grew about 2 in on each side. The wind test ran with the slightly narrower one.
- The front jacks sit under the gas main, so the pipe climbs over them.

## The off-road option

`tools/offroad_check.py` swaps the axles for swing arms and air bags and tests them against everything else. **No clashes in any layout.** One gas pipe moves.

One published trailer air suspension has about 5.5 in of wheel travel. We use 3 in of that for lift and leave the rest for bumps. `blender/offroad_film.py` works out every arm angle from the ground under the wheel. The arms and bags are spaces to fill, not a finished suspension. A suspension maker has to pick and size the real parts.
