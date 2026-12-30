"""Side graphics for the camper, our own drawings (no bought or copied art).  python -X utf8 tools/graphics.py
Writes graphics/<name>.svg (real size, inches) and graphics/<name>.png (for Blender, white becomes see-through).
Canvas: 288 x 74 in. x = inches from the back of the camper + 8, y = 79 - height above the floor. Runs forward to the right, so both sides face forward (no letters, they would read backward on one side).
Wolves: made with the local image maker, traced to vectors with C:/RenderBox/tools/trace.cmd (graphics/_wolf)."""
import math,random,re,sys
from pathlib import Path
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parents[1]; G=H/"graphics"; sys.path.insert(0,"C:/RenderJobs/3D_design/_shared/scripts")
INK="#15191c"; OR="#c4501a"; AM="#e39a2d"; TEAL="#2f6670"; BASE=73.4
def poly(p,f=INK): return f'<path d="M{" L".join(f"{x:.2f},{y:.2f}" for x,y in p)}Z" fill="{f}"/>'
def ridge(a,b,n,j,r):      # a rough line from a to b
    out=[]
    for i in range(n+1):
        t=i/n; k=0 if i in (0,n) else 1; out.append((a[0]+(b[0]-a[0])*t+k*r.uniform(-j,j),a[1]+(b[1]-a[1])*t+k*r.uniform(-j,j)*.8))
    return out
def peak(x,top,wl,wr,base,r,ink=INK):
    """One rocky peak: white body, thin ridge line on the lit side, broken shadow on the other side with snow gaps"""
    h=base-top; L=ridge((x,top),(x-wl,base),9,h*.022,r); R=ridge((x,top),(x+wr,base),9,h*.022,r); s=poly(L[::-1]+R[1:],"#fff")
    th=h*.022; s+=poly(L+[(a+th*1.7*(1-i/10),b+th*.6) for i,(a,b) in enumerate(L)][::-1],ink)
    # shadow side: from the ridge inward, its inner edge zigzags
    inner=[]; n=11
    for i in range(n+1):
        t=i/n; yy=top+h*t*.93; xr=x+wr*t*.93; w=wr*(.10+.62*t)*(1.12 if i%2 else .42)*r.uniform(.8,1.15); inner.append((max(xr-w,x-wl*.22*t),yy+(h*.035 if i%2 else 0)))
    s+=poly(R[:10]+inner[::-1][:-1],ink)
    for _ in range(int(3+h/5)):      # loose shards on the lit face
        t=r.uniform(.22,.8); a=x-wl*t*r.uniform(.15,.72); b=top+h*t; q=h*r.uniform(.05,.13); s+=poly([(a,b),(a+q*.32,b+q*.35),(a-q*.35,b+q*1.25),(a-q*.18,b+q*.5)],ink)
    for _ in range(int(2+h/7)):      # snow cuts in the shadow
        t=r.uniform(.35,.85); a=x+wr*t*r.uniform(.45,.85); b=top+h*t; q=h*r.uniform(.05,.12); s+=poly([(a,b),(a+q*.25,b+q*.3),(a-q*.5,b+q*1.1),(a-q*.25,b+q*.4)],"#fff")
    return s
def pine(x,base,h,r,ink=INK):
    n=max(6,int(h/1.7)); w=h*r.uniform(.17,.22); L=[];R=[]
    for i in range(n):
        t=(i+1)/n; y=base-h+h*.95*t; hw=w*(t**.85)
        L+= [(x-hw*r.uniform(.8,1.12),y+h*.012),(x-hw*r.uniform(.3,.45),y-h*.012)]; R+=[(x+hw*r.uniform(.8,1.12),y+h*.012),(x+hw*r.uniform(.3,.45),y-h*.012)]
    return poly([(x,base-h)]+L+[(x-h*.02,base),(x+h*.02,base)]+R[::-1],ink)
def pines(x0,x1,h,r,base=BASE,dens=.33,ink=INK):
    s=""; x=x0; W=x1-x0
    while x<x1:
        t=(x-x0)/W; hh=h(t)*r.uniform(.55,1.08); s+=pine(x,base+.3,max(hh,2.5),r,ink); x+=max(1.1,hh*dens*r.uniform(.6,1.2))
    return s
def ground(x0,x1,r,ink=INK,h=1.1):
    n=int((x1-x0)/4); top=[(x0+(x1-x0)*i/n,BASE-h*math.sin(math.pi*min(1,max(0,i/n)))**.4*r.uniform(.6,1.1)) for i in range(n+1)]; return poly(top+[(x1,BASE+.3),(x0,BASE+.3)],ink)
def birds(pts): return "".join(f'<path d="M{x-w:.1f},{y-w*.35:.1f} Q{x-w*.4:.1f},{y-w*.55:.1f} {x:.1f},{y:.1f} Q{x+w*.4:.1f},{y-w*.55:.1f} {x+w:.1f},{y-w*.35:.1f} Q{x+w*.4:.1f},{y-w*.3:.1f} {x:.1f},{y+w*.18:.1f} Q{x-w*.4:.1f},{y-w*.3:.1f} {x-w:.1f},{y-w*.35:.1f}Z" fill="{INK}"/>' for x,y,w in pts)
def wolf(n,x,base,L,flip=False,ink=INK):
    """L = length in inches, feet on base"""
    im=np.asarray(Image.open(G/f"_wolf/{n}.png").convert("L"))<128; ys,xs=np.where(im); s=(G/f"_wolf/{n}-traced.svg").read_text(encoding="utf8"); body=s[s.index(">",s.index("<svg"))+1:s.rindex("</svg>")]
    body=re.sub(r'fill="[^"]*"',f'fill="{ink}"',body); k=L/(xs.max()-xs.min()); return f'<g transform="translate({x:.2f},{base:.2f}) scale({k/2:.5f}) translate({-2*xs.min()},{-2*ys.max()})">{body}</g>'
def joshua(x,base,h,r):
    s=""
    def limb(a,b,ang,l,w,d):
        nonlocal s
        c,e=a+l*math.cos(ang),b-l*math.sin(ang); nx,ny=math.sin(ang)*w/2,math.cos(ang)*w/2; s+=poly([(a-nx,b-ny),(a+nx,b+ny),(c+nx*.8,e+ny*.8),(c-nx*.8,e-ny*.8)])
        if d==0:
            R_=h*.115; pts=[]
            for i in range(26): q=2*math.pi*i/26; m=R_*(1.15 if i%2 else .55)*r.uniform(.85,1.15); pts.append((c+m*math.cos(q),e-R_*.25-m*math.sin(q)))
            s+=poly(pts); return
        for sg in (-1,1): limb(c,e,min(2.75,max(.4,ang+sg*r.uniform(.45,.8))),l*r.uniform(.6,.8),w*.78,d-1)
    limb(x,base,math.pi/2+r.uniform(-.08,.08),h*.36,h*.075,2); return s
def sun(x,y,R,f=AM,lines=0):
    s=f'<circle cx="{x}" cy="{y}" r="{R}" fill="{f}"/>'
    for i in range(lines): yy=y+R*(.1+.2*i); s+=f'<rect x="{x-R}" y="{yy:.2f}" width="{2*R}" height="{R*(.03+.02*i):.2f}" fill="#fff"/>'
    return s
def contours(fn,x0,x1,y0,y1,levels,step=.5):
    """marching squares on a smooth height map, joined into lines"""
    xs=np.arange(x0,x1+step,step); ys=np.arange(y0,y1+step,step); X,Y=np.meshgrid(xs,ys); Z=fn(X,Y); out=[]
    for lv in levels:
        seg={}
        def add(p,q): seg.setdefault(p,[]).append(q); seg.setdefault(q,[]).append(p)
        A=Z>lv; idx=np.argwhere((A[:-1,:-1]!=A[:-1,1:])|(A[:-1,:-1]!=A[1:,:-1])|(A[1:,1:]!=A[:-1,1:])|(A[1:,1:]!=A[1:,:-1]))
        for j,i in idx:
            e=[]
            for k,((a,b),(c,d)) in {("h",j,i):((j,i),(j,i+1)),("v",j,i+1):((j,i+1),(j+1,i+1)),("h",j+1,i):((j+1,i),(j+1,i+1)),("v",j,i):((j,i),(j+1,i))}.items():
                if A[a,b]!=A[c,d]: e.append(k)
            for u,v in zip(e[::2],e[1::2]): add(u,v)
        def pt(k):
            o,j,i=k; a=Z[j,i]; b=Z[j,i+1] if o=="h" else Z[j+1,i]; t=(lv-a)/(b-a); return (xs[i]+step*t,ys[j]) if o=="h" else (xs[i],ys[j]+step*t)
        left=set(seg)
        while left:
            s0=next((k for k in left if len(seg[k])==1),None) or next(iter(left)); line=[s0]; left.discard(s0)
            while True:
                n=next((q for q in seg[line[-1]] if q in left),None)
                if n is None: break
                line.append(n); left.discard(n)
            closed=len(line)>3 and line[0] in seg[line[-1]]
            if len(line)>6: out.append((lv,[pt(k) for k in line],closed))
    return out
def stroke(pts,w,c,closed): return f'<path d="M{" L".join(f"{x:.2f},{y:.2f}" for x,y in pts[::2]+([] if closed else [pts[-1]]))}{"Z" if closed else ""}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def compass(cx,cy,R,tilt=-14):
    s=f'<g transform="translate({cx},{cy}) rotate({tilt})"><circle r="{R}" fill="{INK}"/><circle r="{R*.9}" fill="#fff"/><circle r="{R*.86}" fill="{INK}"/><circle r="{R*.72}" fill="#fff"/>'
    for i in range(72): a=math.radians(i*5); q=.745 if i%6 else .73; s+=f'<line x1="{R*q*math.sin(a):.2f}" y1="{-R*q*math.cos(a):.2f}" x2="{R*.835*math.sin(a):.2f}" y2="{-R*.835*math.cos(a):.2f}" stroke="#fff" stroke-width="{R*(.012 if i%6 else .035)}"/>'
    for off,l,w in ((45,.66,.13),(0,1.34,.17)):
        for i in range(4):
            s+=f'<g transform="rotate({off+i*90})">'+poly([(0,-R*l),(0,0),(-R*w,-R*w)],INK)+poly([(0,-R*l),(R*w,-R*w),(0,0)],"#fff" if not(off==0 and i==0) else OR)+f'<path d="M0,{-R*l} L{R*w},{-R*w} L0,0" fill="none" stroke="{INK}" stroke-width="{R*.02}"/></g>'
    return s+f'<circle r="{R*.13}" fill="{INK}"/><circle r="{R*.07}" fill="#fff"/></g>'
def d_pines():
    r=random.Random(4); s=""
    for x,t,a,b in ((214,52,20,22),(120,50,20,22),(190,46,26,28),(143,42,26,26),(160,38,32,34)): s+=peak(x,t,a,b,BASE-1.5,r)
    s+=pines(8,128,lambda t:6+25*t**1.3,r)+pines(126,206,lambda t:15*(1-t)**1.2+3,r)+ground(4,232,r); return s+birds([(96,30,2.6),(104,26,1.9),(88,25,1.6)])
def d_sunset():
    r=random.Random(9); s=sun(92,40,13.5,AM); s+="".join(f'<rect x="{x0}" y="{BASE-9.6+i*3.1:.2f}" width="{278-x0}" height="2.5" fill="{c}"/>' for i,(c,x0) in enumerate(((AM,106),(OR,110),("#8e2f16",114))))
    for x,t,a,b in ((112,49,17,20),(28,53,15,18),(82,34,25,26),(56,48,22,22)): s+=peak(x,t,a,b,BASE-.6,r)
    return s+pines(124,186,lambda t:17*(1-t)**.9+3.5,r)+pines(6,52,lambda t:5+6*t,r)+ground(4,188,r)
def d_topo():
    r=np.random.default_rng(5); B=[(r.uniform(-10,170),r.uniform(-5,85),r.uniform(11,26),r.uniform(-1,1.3)) for _ in range(20)]
    f=lambda X,Y:sum(a*np.exp(-(((X-x)/1.5)**2+(Y-y)**2)/(2*w*w)) for x,y,w,a in B)
    cut=lambda x:f"{x},25 {x+0},25"; s='<defs><clipPath id="c">'
    sl=22; top=33; X0=0; X1=118
    s+=f'<path d="M{X0},{top} L{X1-0},{top} L{X1+sl},{BASE+.3} L{X0},{BASE+.3}Z"/>'; x=X1+6
    for w in (15,12,9,6,3.5): s+=f'<path d="M{x},{top} h{w} l{sl},{BASE+.3-top} h{-w}Z"/>'; x+=w+5.5
    s+=f'</clipPath></defs><g clip-path="url(#c)"><rect x="0" y="20" width="288" height="60" fill="{INK}"/>'
    for i,(lv,p,c) in enumerate(contours(f,0,215,20,75,np.arange(-1.6,2.2,.17))): k=round((lv+1.6)/.17); s+=stroke(p,.85 if k%4==0 else .32,OR if k%4==0 else "#f4f1ea",c)
    return s.replace("#f4f1ea","#ffffff")+"</g>"
def d_wolves():
    r=random.Random(12); C=86; s=f'<circle cx="{C+1}" cy="33" r="18" fill="{INK}"/><circle cx="{C+1}" cy="33" r="17.1" fill="#fff"/>'+"".join(f'<circle cx="{C+x}" cy="{y}" r="{q}" fill="#d9dbdc"/>' for x,y,q in ((-9,25,2.6),(-11,37,3.4),(-3,20,1.6),(11,41,2.2)))
    y=lambda x:BASE-1.0-11*math.exp(-((x-C)/26)**2); hill=[(4,BASE)]+[(4+i*4,y(4+i*4)-r.uniform(0,.5)) for i in range(1,56)]+[(232,BASE)]; s+=poly(hill+[(232,BASE+.3),(4,BASE+.3)])
    s+=wolf("howl",C-16,y(C)+.9,31)+pines(6,62,lambda t:17*(1-t)+4,r,base=BASE-.4)
    return s+wolf("run",122,y(140)-.2,43)+wolf("trot",203,y(214)-.1,26)
def d_sierra():
    r=random.Random(21); s=sun(141,40,14.5,OR,4)
    for x,t,a,b in ((196,52,24,30),(108,50,24,24),(172,45,24,24),(128,43,26,26),(149,48,16,16)): s+=peak(x,t,a,b,BASE-1.2,r)
    s+=ground(4,236,r,h=1.6)
    for x,h in ((18,24),(38,20),(76,40),(100,17),(214,20),(229,12)): s+=joshua(x,BASE-.4,h,r)
    for _ in range(26): x=r.uniform(8,230); q=r.uniform(1,2.4); s+=poly([(x-q*1.4,BASE)]+[(x-q*1.4+q*2.8*i/8,BASE-q*(1.1 if i%2 else .6)*math.sin(math.pi*i/8+.05)-.6) for i in range(1,8)]+[(x+q*1.4,BASE)])
    return s
def d_compass():
    r=random.Random(33); s=""
    for x,t,a,b in ((140,47,22,22),(186,50,22,24),(158,39,28,30),(116,54,18,18)): s+=peak(x,t,a,b,BASE-1.5,r)
    s+=pines(98,222,lambda t:12+9*math.sin(math.pi*t*3)**2*(1-t*.5),r)+ground(14,230,r)+pines(16,58,lambda t:5+5*t,r); return s+compass(84,44,16.5)+pines(58,108,lambda t:7+3*math.sin(9*t),r)
D=dict(pines=d_pines,sunset=d_sunset,topo=d_topo,compass=d_compass,sierra=d_sierra,wolves=d_wolves)
NAMES=dict(pines="Pines and peaks",sunset="Sunset stripe",topo="Topo lines",compass="Compass",sierra="Sierra desert",wolves="Wolf pack")
if __name__=="__main__":
    import subprocess,tempfile
    from pc_image_tools import CHROME
    for n,f in D.items():
        body=f(); sv=f'<svg xmlns="http://www.w3.org/2000/svg" width="288in" height="74in" viewBox="0 0 288 74">{body}</svg>'; (G/f"{n}.svg").write_text(sv,encoding="utf8")
        t=Path(tempfile.mkdtemp()); (t/"p.html").write_text(f'<!doctype html><style>*{{margin:0}}html{{background:#fff}}svg{{display:block;width:2880px;height:740px}}</style>{sv}',encoding="utf8")
        subprocess.run([CHROME,"--headless=new","--disable-gpu","--no-first-run","--hide-scrollbars","--force-device-scale-factor=2",f"--user-data-dir={t/'pr'}","--window-size=2880,940",f"--screenshot={t/'s.png'}",(t/"p.html").as_uri()],check=True,capture_output=True,timeout=180)
        a=np.asarray(Image.open(t/"s.png").convert("RGB").crop((0,0,5760,1480))).astype(np.float32)/255; al=np.clip((1-a.min(2))*1.12,0,1); c=np.where(al[...,None]>.01,(a-(1-al[...,None]))/np.maximum(al[...,None],.01),0); Image.fromarray((np.dstack([np.clip(c,0,1),al])*255+.5).astype(np.uint8),"RGBA").save(G/f"{n}.png"); print(n,flush=True)
