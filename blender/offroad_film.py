"""Film of the air suspension working: highway, rough trail, then leveling at camp.
  blender -b --factory-startup --python offroad_film.py -- <plan> film [quick]   frames -> KAM_ASSETS/frames/<plan>-ride
Every arm angle and bag height is worked out from the ground under that wheel."""
import sys
from pathlib import Path
src = (Path(__file__).resolve().parent/"offroad.py").read_text(encoding="utf8").split("for y in (20, 72): box(\"Frame rail\"")[0]
src = src.replace("DZ = dict(highway=(0, 0), camp=(1.4, -2.2), trail=(-LIFT-1.5, -LIFT+1))[MODE]", "DZ = (0, 0)")
exec(compile(src, "offroad.py", "exec"))
from mathutils import Matrix
FPS = 24; T = dict(road=4.0, turn=5.0, stop=11.5, level=13.0, end=16.5); N = int(T["end"]*FPS)
sm = lambda t, a, b: (lambda u: u*u*(3-2*u))(max(0, min(1, (t-a)/(b-a))))
def speed(t): return (330*(1-sm(t, 2.6, 4.4))+75*sm(t, 2.6, 4.4))*(1-sm(t, 10.2, T["stop"]))      # inches a second
D = [0]
for i in range(N+1): D.append(D[-1]+speed(i/FPS)/FPS)
at = lambda t: D[min(N, int(t*FPS))]
FX = ax[1]; X1 = FX+at(4.3)+40; X2 = at(T["stop"])+ax[0]-10      # where the pavement ends, where the camp slope starts
SL = math.tan(math.radians(2.6))
def h(x, y):
    a = sm(x, X1, X1+90)*(1-sm(x, X2-110, X2-20)); s = 0 if y < 48 else 2.1
    b = 1.5*(.62*math.sin(2*math.pi*x/83+s)+.38*math.sin(2*math.pi*x/47+1.3+s*1.7))
    return a*b-max(0, x-X2+40)*SL*sm(x, X2-60, X2+10)
# everything but the wheels rides on one handle
BODY = bpy.data.objects.new("Body handle", None); sc.collection.objects.link(BODY); wheels = set(sp) | {c for o in sp for c in o.children}
for y in (20, 72): box("Frame rail", 4, L-4, y, y+4, -10, -4, "rail", .2)
bpy.context.view_layer.update()
for o in list(sc.objects):
    if o.parent is None and o not in wheels and o is not BODY and o.type in ("MESH", "EMPTY", "CURVE", "LIGHT", "FONT"): o.parent = BODY
piv = (ax[0]+ax[1])/2
def unit(n, m, rad=None):
    if rad: bpy.ops.mesh.primitive_cylinder_add(radius=rad*IN, depth=IN, vertices=48); 
    else: bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = n; o.data.materials.append(M[m]); [setattr(q, "use_smooth", bool(rad)) for q in o.data.polygons]; return o
RIG = []
for w in sp:
    x, y = w.location.x/IN, w.location.y/IN; s = -1 if y < 48 else 1; ya = 17.6 if s < 0 else 78.4
    RIG.append(dict(w=w, x=x, y=y, ya=ya, s=s, arm=unit("Swing arm", "arm"), seat=unit("Bag seat", "arm"), piv=unit("Pivot", "rail", 1.9), bags=[unit("Air bag", "bag", 3.2) for _ in range(3)], stub=unit("Stub axle", "rail", 1.3)))
    for b in RIG[-1]["bags"]: v = b.modifiers.new("b", "BEVEL"); v.width = .32*IN; v.segments = 4; v.limit_method = "ANGLE"
def put(o, f, loc, rot=None, sc_=None):
    o.location = Vector(loc)*IN; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if sc_ is not None: o.scale = sc_; o.keyframe_insert("scale", frame=f)
G_ = bpy.data.objects.new("Ground handle", None); sc.collection.objects.link(G_)
hi = 0
for f in range(1, N+1):
    t = (f-1)/FPS; d = D[f-1]; mean = lambda x, w=70: sum(h(x+d+k*w/8, 48) for k in range(-8, 9))/17
    lift = LIFT*sm(t, 4.4, 6.2)*(1-.55*sm(t, T["level"]-1.6, T["level"]-.2)); lev = sm(t, T["level"], T["level"]+2.2)
    m0 = mean(piv); tilt = math.atan2(mean(piv+45)-mean(piv-45), 90)*(1-lev); z = m0+lift+.12*math.sin(t*9)*(speed(t)/330)
    BODY.location = Vector((piv, 0, z))*IN-(Matrix.Rotation(-tilt, 3, "Y") @ (Vector((piv, 0, 0))*IN)); put(BODY, f, BODY.location/IN, (0, -tilt, 0))
    B = lambda x, zz: (x+(zz+0)*math.sin(-tilt), z+(x-piv)*math.sin(tilt)+zz)
    for r in RIG:
        g = max(h(r["x"]+d+k, r["y"])-(14-math.sqrt(196-k*k)) for k in range(-9, 10)); hz = -14+g
        put(r["w"], f, (r["x"], r["y"], hz), (0, d/14, 0)); px, pz = B(r["x"]+13.5, -12.4); a = math.atan2(pz-hz, px-r["x"]); ln = math.hypot(pz-hz, px-r["x"])
        put(r["arm"], f, ((px+r["x"])/2, r["ya"], (pz+hz)/2), (0, -a, 0), ((ln+1)*IN, 3.6*IN, 3.4*IN)); yb = r["ya"]+(2 if r["s"] < 0 else -2)
        put(r["seat"], f, (r["x"]-4, yb, hz-.5), (0, 0, 0), (10*IN, 5*IN, 1.2*IN)); put(r["piv"], f, (px, r["ya"], pz+.2), None, (1, 1, 5)); put(r["stub"], f, (r["x"], r["ya"]+r["s"]*3, hz), (math.pi/2, 0, 0), (1, 1, 8))
        bx, top = B(r["x"]-5.4, -10); q = (top-hz-.1)/3; hi = max(hi, abs(top-hz-4))
        for k, b in enumerate(r["bags"]): put(b, f, (r["x"]-5.4, yb, hz+.1+(k+.5)*q), None, (1, 1, q))
    put(G_, f, (-d, 0, 0))
print("largest bag change", round(hi, 2))
# the ground, one long strip that slides by
x0, x1 = -420, int(D[-1])+ax[1]+520; X = list(range(x0, int(x1), 4)); Y = [-300+i*7 for i in range(0, 46)]+[30+i*30 for i in range(0, 26)]; Y = sorted(set(Y))
v = [(x*IN, y*IN, (h(x, y)-28.05-(.5*abs(math.sin(x*.31+y*.23))*sm(x, X1, X1+60) if not (2 < y < 18 or 78 < y < 94) else 0))*IN) for x in X for y in Y]; k = len(Y)
fc = [(i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1) for i in range(len(X)-1) for j in range(k-1)]
me = bpy.data.meshes.new("Ground"); me.from_pydata(v, [], fc); o = bpy.data.objects.new("Ground", me); sc.collection.objects.link(o); o.parent = G_
def tex(n, tn, sz):
    m = mat(n, (.33, .31, .28), .95); t = m.node_tree; tp = AS/f"tex/{tn}/diff.jpg"; im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(tp)); im.projection = "BOX"; im.projection_blend = .2
    co = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sz,)*3; t.links.new(co.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], im.inputs[0]); t.links.new(im.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .03; bp.inputs["Strength"].default_value = .6; t.links.new(im.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], t.nodes["Principled BSDF"].inputs["Normal"]); return m
me.materials.append(tex("Pavement", "asphalt_02", .4)); me.materials.append(tex("Trail", "rocky_trail", .4))
for p_ in me.polygons: p_.use_smooth = True
def crumble(pav, trl):       # the pavement breaks up into the dirt: one material that fades with noise, grit first, then broken asphalt
    t = pav.node_tree; pb = t.nodes["Principled BSDF"]; L_ = t.links.new; A_ = pb.inputs["Base Color"].links[0].from_socket; im = t.nodes.new("ShaderNodeTexImage"); src = next(n for n in trl.node_tree.nodes if n.type == "TEX_IMAGE"); im.image = src.image; im.projection = "BOX"; im.projection_blend = .2
    co = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.4,)*3; L_(co.outputs["Object"], mp.inputs[0]); L_(mp.outputs[0], im.inputs[0]); sx = t.nodes.new("ShaderNodeSeparateXYZ"); L_(co.outputs["Object"], sx.inputs[0])
    def m_(op, a, b):
        n = t.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L_(x, n.inputs[i])
        return n.outputs[0]
    def nz(sc_): n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc_; n.inputs["Detail"].default_value = 10; n.inputs["Roughness"].default_value = .7; L_(co.outputs["Object"], n.inputs["Vector"]); return m_("SUBTRACT", n.outputs[0], .5)
    d = m_("SUBTRACT", m_("ADD", sx.outputs[0], m_("ADD", m_("MULTIPLY", nz(1.3), 2.2), m_("MULTIPLY", nz(14), .9))), X1*IN); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.05; mr.inputs[2].default_value = .05; L_(d, mr.inputs[0])
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L_(mr.outputs[0], mx.inputs["Factor"]); L_(A_, mx.inputs["A"]); L_(im.outputs[0], mx.inputs["B"]); L_(mx.outputs["Result"], pb.inputs["Base Color"])
    for n in t.nodes:
        if n.type == "BUMP": L_(mx.outputs["Result"], n.inputs["Height"])
crumble(me.materials[0], me.materials[1])
random.seed(5)
for i in range(420):       # loose stones, off the wheel paths
    x = random.uniform(X1+20, x1-60); y = random.choice([random.uniform(-150, -6), random.uniform(24, 72), random.uniform(100, 260)]); r = random.uniform(.6, 3.2)*(1 if y > -40 else 1.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r*IN, location=(x*IN, y*IN, (h(x, y)-28+r*.2)*IN)); o = bpy.context.object; o.scale = (1, random.uniform(.6, 1), random.uniform(.45, .8)); o.rotation_euler = (0, 0, random.random()*6)
    for q in o.data.vertices: q.co *= random.uniform(.86, 1.12)
    o.data.materials.append(M["Trail"]); o.parent = G_
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; t = w.node_tree; e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(AS/"hdri/golden_gate_hills_8k.hdr")); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(60)); co = t.nodes.new("ShaderNodeTexCoord")
t.links.new(co.outputs["Generated"], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes["Background"].inputs[0]); t.nodes["Background"].inputs[1].default_value = .8
mid = piv*IN; dl = bpy.data.lights.new("Fill", "AREA"); dl.size = 2.5; dl.energy = 90; lo = bpy.data.objects.new("Fill", dl); sc.collection.objects.link(lo); lo.location = (mid-1.5, -3.4, .1); lo.rotation_euler = (Vector((mid, .8, -.3))-lo.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("C"); cd.lens = 60; cd.clip_end = 400; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
for f in range(1, N+1, 12):       # slow push in for the trail, back out for leveling
    t_ = (f-1)/FPS; u = sm(t_, 3.5, 6.5)*(1-sm(t_, 11, 13.5)); cam.location = Vector((piv+22-6*u, -300+70*u, -2-3*u))*IN; cam.rotation_euler = (Vector((piv+12-8*u, 48, -4-5*u))*IN-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
sc.frame_start, sc.frame_end = 1, N; sc.render.fps = FPS; kam.gpu(20 if Q else 36, *((960, 480) if Q else (1600, 800))); sc.cycles.transparent_max_bounces = 12; sc.cycles.max_bounces = 5; sc.cycles.adaptive_threshold = .05; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
d_ = AS/f"frames/{ID}-ride{'-q' if Q else '-film'}"; d_.mkdir(parents=True, exist_ok=True); sc.render.filepath = str(d_/"f"); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95; sc.render.use_overwrite = False
if Q: sc.frame_step = 24
bpy.ops.render.render(animation=True); print("DONE ride film", ID, N)
