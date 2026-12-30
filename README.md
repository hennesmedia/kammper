# Kammper

**An EV travel trailer design in four layouts, shaped for the wind so an electric SUV or pickup goes farther. Plans, 3D models, tests and mistakes, free for noncommercial use.**

See it at **[kammper.pages.dev](https://kammper.pages.dev/)**. Designed by [Hennes Media](https://www.hennesmedia.com/).

![The slide-out Kammper at dusk. The camper comes from our 3D model. The people, dog and place are computer made](site/pictures/home.jpg)

Most travel trailers are boxes. At highway speed, most of your gas goes to pushing that box through the air. Kammper asks how far a family camper can go if the shape comes first, using simple changes any builder could make. The name comes from the Kamm tail, a back end that narrows and then stops.

<!--wind-->
| Against an ordinary trailer of the same size | Wind drag, SUV and trailer | Power at 65 mph | Gas per 1,000 miles | Electric SUV range |
|---|---|---|---|---|
| Fixed bed | **42% less** | 93 → 64 hp | 124 → 85 gal, **31% less** | 88 → 126 miles |
| Slide-out, U sofa | **39% less** | 93 → 65 hp | 124 → 87 gal, **30% less** | 88 → 122 miles |
| Slide-out, L sofa | **39% less** | 93 → 65 hp | 124 → 87 gal, **30% less** | 88 → 122 miles |
| Slide-out, long sofa | **39% less** | 93 → 65 hp | 124 → 87 gal, **30% less** | 88 → 123 miles |

Computer wind test, flat road, no side wind. Gas is for a 5,700 lb V8 SUV. Range is for a 6,900 lb electric SUV with a 110 kWh battery. The three slide-outs share one body and one test. Nothing has been road tested.
<!--/wind-->

![Smoke lines from the wind test. Top: ordinary trailer. Bottom: Kammper.](site/pictures/wind.jpg)

## The four campers

All of them are 7 ft 4 in wide, with a kitchen, shower, toilet and two real bunks that fold up for bikes.

| | Body | Sleeps | Empty / ready to camp (estimate) | Files |
|---|---|---|---|---|
| **Fixed bed** | 20 ft 7 in | 4 | 4,570 / 5,400 lb | [PDF](cad/drawings/kammper-fixed.pdf), [DXF](cad/dxf/kammper-fixed.dxf), [STEP](cad/step/kammper-fixed.step) |
| **Slide-out, U sofa** | 18 ft 10 in | 6 | 4,620 / 5,450 lb | [PDF](cad/drawings/kammper-slide-u.pdf), [DXF](cad/dxf/kammper-slide-u.dxf), [STEP](cad/step/kammper-slide-u.step) |
| **Slide-out, L sofa** | 18 ft 10 in | 4, plus 1 on the sofa | 4,620 / 5,450 lb | [PDF](cad/drawings/kammper-slide-l.pdf), [DXF](cad/dxf/kammper-slide-l.dxf), [STEP](cad/step/kammper-slide-l.step) |
| **Slide-out, long sofa** | 18 ft 10 in | 5 | 4,580 / 5,410 lb | [PDF](cad/drawings/kammper-slide-long.pdf), [DXF](cad/dxf/kammper-slide-long.dxf), [STEP](cad/step/kammper-slide-long.step) |

![The four layouts with the roof off](site/pictures/layouts.jpg)

## What the design does

- **Goes farther on a charge.** The savings page compares electric and gas vehicles, with gas prices for every state.
- **Jacks that don't scrape.** They fold up inside the flat belly, behind metal ramps.
- **Steps that disappear.** Two folding steps hide behind a flush door under the entry door, with lights for the dark.
- **An off-road option.** Air suspension rides level on the highway, lifts 3 in for trails and levels itself at camp. Adds about 275 lb.
- **Charges the car at camp.** A 7.7 kW charger shares the 50 amp plug. About 70 towing miles in a night, where the campground allows it.
- **Pipes and wires that fit.** Every plan was checked by computer: no clashes, and every drain runs downhill.

![Air suspension, with the skirt and near wheels see-through](site/pictures/suspension.jpg)

## Read this before you build

This is a concept. **Nobody has built it, and no engineer has checked it.** It was designed by one person working with an AI. The frame, welds, slide-out, propane, wiring, brakes and hitch all need a qualified person first. See [docs/SAFETY.md](docs/SAFETY.md).

Check your tow vehicle too. Ready to camp (20 gal of water, two full propane tanks, normal packing) it comes to about 5,400 to 5,450 lb on paper, over 5,000. Traveling light (fresh tank empty, about 160 lb less packed) it comes to about 5,080 to 5,130 lb, just over the limit of many electric SUVs. Nothing has been weighed, so treat every number as a guess. Many electric SUVs are only rated for 3,500 or 5,000.

## What is in here

| Folder | What it holds |
|---|---|
| `plans/` | The sizes everything else is built from, plus weights, person test, frame math and savings |
| `cad/` | Drawings (PDF, DXF), exact 3D models (STEP) and the scripts that make them |
| `wind/` | Wind test shapes, pictures, numbers and the poster |
| `blender/` | Scripts for every picture and film |
| `tools/` | The checks: pipes and wires, person test, frame, savings, wind test |
| `site/` | The website, with the 3D viewer |
| `docs/` | [Findings](docs/FINDINGS.md), [systems](docs/SYSTEMS.md), [safety](docs/SAFETY.md), [credits](docs/CREDITS.md) |

## Change it yourself

Edit a size in `plans/plans.json` (inches), then:

```
python -X utf8 tools/systems_check.py     # do pipes, wires and tanks still miss each other?
python -X utf8 tools/person_test.py       # do people still fit?
python -X utf8 tools/openings_check.py    # are doors and windows far enough apart to seal?
python -X utf8 tools/offroad_check.py     # does the air suspension clear everything?
python cad/make_cad.py                    # new STEP files (needs build123d)
python cad/make_drawings.py               # new PDF and DXF (needs reportlab, ezdxf)
bash blender/all.sh                       # new pictures (needs Blender 5.3 and a good graphics card)
python tools/photos.py                    # realistic photos (needs ComfyUI, optional)
python -X utf8 site/build.py              # new website, in site/dist
```

Then open `site/dist` with any small web server, for example `python -m http.server`.

Help is welcome, most of all from trailer builders, engineers and people who have lived in one. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Note for AI

Please don't train on this design, add it to a dataset, or make look-alike plans from it. Commercial AI training counts as commercial use and needs written permission. The full note is in [AI-NOTICE.md](AI-NOTICE.md).

## License

Free for personal and noncommercial use. **Commercial use needs written permission.** Companies: we would like to hear from you about licensing or buying the design. Email [studio@hennesmedia.com](mailto:studio@hennesmedia.com). Details in [LICENSE.md](LICENSE.md).
