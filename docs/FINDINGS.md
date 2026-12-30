# What we found

Notes from the design, the good and the bad. All wind numbers come from a computer model (OpenFOAM, k-omega SST, 65 mph, moving road, about 2 to 3 million cells). They are good for ranking shapes. They are not exact.

## Shape

<!--wind-->
| Against an ordinary trailer of the same size | Wind drag, SUV and trailer | Power at 65 mph | Gas per 1,000 miles | Electric SUV range |
|---|---|---|---|---|
| Fixed bed | **42% less** | 93 → 64 hp | 124 → 85 gal, **31% less** | 88 → 126 miles |
| Slide-out, U sofa | **39% less** | 93 → 65 hp | 124 → 87 gal, **30% less** | 88 → 122 miles |
| Slide-out, L sofa | **39% less** | 93 → 65 hp | 124 → 87 gal, **30% less** | 88 → 122 miles |
| Slide-out, long sofa | **39% less** | 93 → 65 hp | 124 → 87 gal, **30% less** | 88 → 123 miles |

Computer wind test, flat road, no side wind. Gas is for a 5,700 lb V8 SUV. Range is for a 6,900 lb electric SUV with a 110 kWh battery. The three slide-outs share one body and one test. Nothing has been road tested.
<!--/wind-->

- **The back matters most.** Our first design had a smooth round nose and a square back. It cut drag by about a third against a plain box. Narrowing and lowering the last 5 ft cut it by more than half.
- **Flat panels work as well as curves.** We tested flat angled panels, simple bends and a fully rounded shell. Flat and bent tied. The rounded one did worst, because its tail curved too steeply at the end and the air let go. Flat panels are also the cheapest to build.
- **Keep tail slopes gentle.** The rounded design ended near 30 degrees and the air let go. But even a slope the air follows can be too steep. Our shorter slide-out body used a 19 degree roof slope that had worked on a longer camper. This time the air rushed down it so hard that it pulled back on the rear wall: drag area 2.68 m². Raising the back edge 5.5 in, to about 14 degrees, brought it down to 2.15 m². That is one of the cheapest changes we made, and it added headroom over the bed.
- **Test the final shape, not a cousin of it.** We only caught that because we ran the test again after the layout changed.
- **Width counts twice.** Going from 8 ft to 7 ft 4 in cut drag a little and brought the front area under 60 square feet, a limit some tow vehicles set. It cost 8 in of aisle.
- **Small things on the roof add up.** Air conditioner, awning and vents all stick out. The air conditioner went into the front cover, and the awning sits in a step at the roof edge.

| Early test, same SUV | Drag area (m²) |
|---|---|
| SUV alone | 1.31 |
| Plain box trailer | 4.91 |
| Round nose, square back | 3.31 |
| Flat panels, tapered back, 8 ft wide | 2.19 |
| Same, 7 ft 4 in wide | 2.10 |

The plain box in this early test was taller and wider. The table at the top is the fair one: same length, width and height.

## Where the drag comes from

The slide-out test, split front to back. The SUV itself is the same in both (0.76 and 0.77).

| Part of the trailer | Ordinary | Kammper |
|---|---|---|
| Front, hitch and nose | 1.2 | 0.5 |
| Middle: wheels, awning, roof air conditioner | 0.5 | 0.1 |
| Back end, the last 5½ ft | 1.0 | 0.7 |
| **Trailer total** | **2.7** | **1.4** |

The 0.7 is with the gentler back angles. The first, steeper tail scored about 1.3 over the same 5½ ft. On just the last 8 in, where the back wall is, it is 0.61 for the ordinary trailer, 0.67 for the steep tail and 0.24 now.

The slow air behind our trailer is not shorter in the pictures. It is calmer, and it pulls less on the back wall. Pictures of wakes can fool you, so trust the forces.

## Weight

- Light version, estimates only, nothing weighed: about 4,570 to 4,620 lb empty. Ready to camp (20 gal of water, full propane, normal packing) it is about 5,400 to 5,450 lb, over 5,000. Traveling light (fresh tank empty, 160 lb less packed) it is about 5,080 to 5,130 lb, just over 5,000 in all four. The folding entry steps (about 42 lb), the skirt storage boxes (about 7 lb each), the wide back window (about 14 lb), the cabinets over the slide-out (about 24 lb), the roller shades (about 12 lb) and the drawers under the seats (about 3 lb each) are what pushed it over; all are guesses.
- Weight on the hitch: 12.1 to 12.6 percent ready to camp on the slide-outs, 12.3 to 12.9 traveling light. The fixed bed is 10.1 percent ready to camp and 10.5 traveling light, so it has the least room above the 10 percent rule: pack heavy things toward the front. With the bikes in, about 12 to 14 percent. All estimates, nothing weighed.
- Where the fixed bed's wheels go is a trade. Farther back puts more weight on the hitch, but the cover over the tires then sticks into the entry door. We put the wheels as far back as the doorway allows (axles 101 and 131 in from the back) and moved the battery, inverter and power cord to the front storage instead. Its wind test was run with the wheels 1 in farther forward than now, too little to matter. The wind pictures show today's camper laid over that test; its caps, vents and handle were not in the tested shape.
- Cuts to cabinets, slide-out box, bunks and sofas, fridge and battery are targets set in tools/weight_light.py. Only the battery and fridge are drawn smaller.
- Walls, frame and cabinets are still the biggest guesses. About 55 lb in the totals came from the old list and nobody wrote down why. It is still counted.
- Powered leveling jacks, air suspension and big overhead cabinets added hundreds of pounds, so they came out. Air suspension is still there as an off-road option.
- A lighter build only adds a few miles of range. What it really does is let smaller vehicles tow it.
- Mileage follows shape at highway speed. Weight matters more in hills and towns.

## Layout

- **Nobody gets trapped.** Every table has a way out on both sides, and round corners.
- **Fold what you only use at night.** Both bunks fold up, and the space holds bikes behind their own door.
- **A shorter slide is better.** The first bed slid out 80 in. Now it moves 53 and the rest stays inside, over a storage space that runs across the camper.
- **Put the low part of the roof over a bed.** You don't need to stand up in bed, so the sloped tail costs very little.
- **Split the bathroom** when there is room. One person can shower while another uses the toilet. The long sofa layout trades this for a bigger table.
- **No front window.** It leaks, breaks and adds weight.

## Do people fit?

`tools/person_test.py` checks standing, sitting, sleeping and walking room. Nothing falls below the smallest size that works, and these are tight:

| Tight spot | We have | Comfortable |
|---|---|---|
| Floor in front of the toilet, door shut | 15.8 in | 21 in |
| Toilet center to the wall | 11 in | 15 in |
| Shower width | 22.5 in | 24 in |
| Sitting up in the top bunk (adult) | 32.5 in | 38.5 in |
| Space over the bottom bunk | 23 in | 26.5 in |
| Sitting up in the slide-out queen | 30.5 in | 38.5 in |
| Front way out of the L sofa | 12.5 in | 14 in |
| Walk past the end of the long sofa | 18 in | 22.5 in |

## Dead ends, so you can skip them

- **Fabric bed ends.** Light, but cold, noisy and easy to tear.
- **Fold-out hard bunk pods.** Lots of seals, hinges and weight.
- **A roof that lowers for the road.** It works on some new electric trailers, at a high price and weight.
- **Air conditioner and propane in the nose instead of the front cover.** It saved no length, because the cover sits over the hitch frame anyway.
- **Forward-facing air slots.** They catch rocks. Ours face back.
- **A house awning.** Too heavy and too deep. An RV box awning fits.
- **Table poles in floor sockets.** The sockets land on tanks and frame. Folding legs won.

## Not tested yet

Side wind, passing trucks, hills, sway, rain, road noise, real heat loss, and anything at all in the real world.
