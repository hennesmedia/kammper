"""The style guide page (brand.html). Logo files, pictures and the PDF are in site/brand, copied from the approved brand kit."""
import shutil
import zipfile

NO = "Don&rsquo;t "


def L(n, alt="", st=""):
    return f'<img src="BASEbrand/logo/{n}.svg" alt="{alt}"' + (f' style="{st}"' if st else "") + ">"


def ver(n, cls, cap):
    return (f'<figure><div class="tile {cls}">{L(n, cap)}</div><figcaption><span>{cap}</span><span><a href="BASEbrand/logo/{n}.svg" download aria-label="{cap}, SVG">SVG</a> '
            f'<a href="BASEbrand/logo/{n}.png" download aria-label="{cap}, PNG">PNG</a></span></figcaption></figure>')


def col(h, name, rgb, use, cls=""):
    return (f'<button type="button" class="sw {cls}" style="--c:{h}" data-h="{h}"><span class="nm">{name}</span><span class="hx">{h}</span><span class="rg">RGB {rgb}</span>'
            f'<span class="us">{use}</span><span class="cp" aria-live="polite">Copy</span></button>')


def no(st, cap, n="kammper-k-color", cls="", box=""):
    return f'<figure><div class="tile sm {cls}"{box}>{L(n, "", st)}</div><figcaption>{NO}{cap}</figcaption></figure>'


def files(b):
    """Copy the kit, and zip it. The zip has the PDF for the rules; our own working notes stay out of it."""
    src, out = b["S"] / "brand", b["D"] / "brand"
    shutil.copytree(src, out, dirs_exist_ok=True)
    with zipfile.ZipFile(out / "kammper-brand-kit.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((src / "logo").iterdir()):
            z.write(f, f"logo/{f.name}")
        for f in ("kammper-brand-guide.pdf", "tokens.css"):
            z.write(src / f, f)
        z.write(b["S"] / "lib/franklin.woff2", "font/franklin.woff2")


def page(b):
    files(b)
    img = lambda n, alt, x="": f'<img src="BASEbrand/img/{n}.jpg" alt="{alt}" loading="lazy"{x}>'
    big = "font-size:clamp(1.75rem,3.6vw,3.25rem);line-height:1.05;"
    s = b["head"]("Kammper style guide: logo, colors and type", "The Kammper logo, brand colors and type, with the rules for using them and files to download.", path="brand.html",
                  extra='<link rel="stylesheet" href="BASEbrand.css">')
    s += f'''<section class="sg-hero" data-tone="light"><img src="BASEbrand/logo/kammper-k-color-on-dark.svg" alt=""><h1>Style guide</h1></section>
<div class="sg"><nav aria-label="Style guide sections"><a href="#color">Color</a><a href="#logo">Logo</a><a href="#type">Type</a><a href="#rules">Rules</a><a href="#in-use">In use</a><a href="#files">Files</a></nav>
<section><h2>The camper is in the K</h2><p>The orange goes up the nose and along the roof. The trimmed edge is the front of the trailer.</p><div class="g g2 idea"><img class="ph" src="BASEbrand/img/nose.jpg" alt="The front half of the Kammper from the side"><div class="tile">{L("kammper-k-color", "The Kammper K")}</div></div></section>
<section id="color"><h2>Color</h2><p>Gray and orange come straight from the camper: the skirt, and the line above it. Tap a color to copy it.</p><div class="sws">{col("#3e4245", "Skirt gray", "62, 66, 69", "Logo, text and dark backgrounds.")}{col("#d8702a", "Line orange", "216, 112, 42", "Logo and large shapes. Too light for small text.", "or")}{col("#b5480f", "Deep orange", "181, 72, 15", "Buttons, links and small orange text.", "de")}{col("#f7f9fa", "Paper", "247, 249, 250", "Light backgrounds.", "lt")}</div></section>
<section id="logo"><h2>Logo</h2><p>Use the full name first. Use the K alone in small or square spots, or when the name is close by.</p><div class="g g2">{ver("kammper-name-color", "", "On white or light")}{ver("kammper-name-color-on-dark", "dk", "On dark")}{ver("kammper-k-color", "k", "The K, on white or light")}{ver("kammper-k-color-on-dark", "k dk", "The K, on dark")}{ver("kammper-name-black", "", "One color, black")}{ver("kammper-name-white", "bl", "One color, white")}</div></section>
<section><div class="g g2"><div><h3>Space</h3><div class="space"><div>{L("kammper-name-color", "Logo with clear space around it")}</div></div><p class="nt">Keep a quarter of the K&rsquo;s height empty on every side.</p></div><div><h3>Smallest size</h3><div class="sz">{L("kammper-name-color", "", "width:90px")}{L("kammper-k-color", "", "height:16px")}{L("kammper-icon", "", "width:48px;border-radius:11px")}</div><p class="nt">The name: 90 pixels or 1 inch wide. The K: 16 pixels or 1/4 inch tall. The icon is for browser tabs, apps and profile pictures.</p></div></div></section>
<section id="type"><h2>Type</h2><p class="ty">Libre Franklin</p><div class="sp"><p>Headlines, 650</p><p style="font-weight:650;{big}letter-spacing:-.03em">The camper that goes farther</p><p>Numbers, 800</p><p style="font-weight:800;{big}letter-spacing:-.04em">{b["FAR"]}</p><p>Text, 400</p><p>In our computer test, an electric SUV or pickup tows it {b["FAR"]} farther on a charge than an ordinary trailer the same size.</p></div></section>
<section id="rules"><h2>Keep the logo as it is</h2><p>Orange stays on the nose and roof of the K. Everything else is gray on light, or white on dark.</p><div class="g g4">{no("transform:scaleX(-1)", "flip it")}{no("transform:scaleX(1.55)", "stretch it")}{no("transform:rotate(-14deg)", "tilt it")}{no("filter:hue-rotate(185deg) saturate(1.5)", "change the colors")}{no("filter:drop-shadow(5px 6px 4px #0009)", "add shadows")}{no("", "put the gray one on dark", cls="dk")}{no("width:58%;height:auto", "put it on a busy picture", "kammper-name-color", "", ' style="background:url(BASEbrand/img/night.jpg) 42% 100%/330%"')}<figure><div class="tile"><div class="pair">{L("kammper-k-color", "", "width:24%")}{L("kammper-name-color", "", "width:70%")}</div></div><figcaption>{NO}set the K next to the name</figcaption></figure></div></section>
<section id="in-use"><h2>In use</h2><p>These are mockups, not finished products.</p><div class="shots">{img("show-table", "Show table with a gray Kammper cover, a back wall and a 5 ft camper model")}{img("show-table-close", "Close view of the 5 ft Kammper model on the show table, with brochures and a card")}<div class="g g3 cv">{img("cover-a", "Brochure cover, camper at night")}{img("cover-b", "Brochure cover, large K")}{img("cover-c", "Brochure cover, Silverado EV towing the camper")}</div>{img("brochures-on-table", "Kammper brochures with three covers, an open spread, business cards and a mug on a picnic table in the woods")}{img("merchandise", "Gray cap, orange tumbler, two mugs and four stickers with the Kammper logo on a picnic table in the woods")}{img("shirts-and-tote", "Gray shirt with the Kammper name, white shirt with the K and a canvas tote, hanging from a wooden pole in the woods")}</div></section>
<section id="files" class="get"><h2>Files</h2><p>Every logo, the rules, the colors and the font.</p><div class="btns"><a class="btn" href="BASEbrand/kammper-brand-kit.zip" download>Download the brand kit</a><a class="btn dark" href="BASEbrand/kammper-brand-guide.pdf">Open the PDF guide</a></div><p class="small muted">Truck model in the mockups: &ldquo;2024 Chevrolet Silverado EV RST&rdquo; by Ddiaz Design, <a class="txt" href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Libre Franklin is free under the SIL Open Font License.</p></section></div>
<script>document.querySelectorAll('.sw').forEach(b=>b.addEventListener('click',async()=>{{const h=b.dataset.h,lt=b.classList.contains('lt'),t=b.querySelector(lt?'.hx':'.cp');let ok=false;try{{await navigator.clipboard.writeText(h);ok=true}}catch(e){{const i=document.createElement('textarea');i.value=h;document.body.append(i);i.select();ok=document.execCommand('copy');i.remove();b.focus()}}t.textContent=ok?'Copied':h;setTimeout(()=>t.textContent=lt?h:'Copy',1400)}}))</script>
'''
    b["write"]("brand.html", s + b["foot"]())
