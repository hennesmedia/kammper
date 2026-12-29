"""The off-road option: air suspension seen through the skirt, in three modes.
  blender -b --factory-startup --python offroad.py -- <plan> <highway|camp|trail> [quick]   -> ../media/<plan>-ride-<mode>.png
Parts and sizes come from plans/offroad.json (tools/offroad_check.py)."""
import bpy, sys, os, math, random, json
from pathlib import Path
from mathutils import Vector
os.environ["KAM_OFFROAD"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent)); import kam
A = sys.argv[sys.argv.index("--")+1:]; ID, MODE = A[:2]; Q = "quick" in A; IN = .0254; OUT = kam.H.parent/"media"; random.seed(4)
AS = Path(os.environ.get("KAM_ASSETS", "S:/kammper-work"))
sc = kam.clear(); G = kam.outside(ID); M = G["M"]; P = G["P"]; L = G["L"]; ax = P["axles"]; box = G["box"]
for q in G["opened"]+G["aco"]+G["sl"]: q.hide_render = True
LIFT = json.loads((kam.H.parent/"plans/offroad.json").read_text())[ID]["lift"]
DZ = dict(highway=(0, 0), camp=(1.4, -2.2), trail=(-LIFT-1.5, -LIFT+1))[MODE]      # how far each wheel sits above or below its highway spot
def mat(n, c, r=.4, m=0):
    k = bpy.data.materials.new(n); k.use_nodes = True; p = k.node_tree.nodes["Principled BSDF"].inputs; p["Base Color"].default_value = (*c, 1); p["Roughness"].default_value = r; p["Metallic"].default_value = m; M[n] = k; return k
mat("arm", (.62, .16, .02), .4); mat("bag", (.02, .2, .26), .55); mat("rail", (.6, .61, .62), .35, 1)
p = M["white"].node_tree.nodes["Principled BSDF"].inputs; p["Base Color"].default_value = (.78, .78, .765, 1); p["Coat Weight"].default_value = .5
# see through the skirt around the wheels
g = M["grey"].node_tree; pb = g.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value = (.05, .053, .057, 1); pb.inputs["Roughness"].default_value = .7
n = g.nodes; tc = n.new("ShaderNodeNewGeometry"); sx = n.new("ShaderNodeSeparateXYZ"); g.links.new(tc.outputs["Position"], sx.inputs[0]); mid = (ax[0]+ax[1])/2*IN
sub = n.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = mid; g.links.new(sx.outputs[0], sub.inputs[0]); ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; g.links.new(sub.outputs[0], ab.inputs[0])
mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 40*IN; mr.inputs[2].default_value = 58*IN; mr.inputs[3].default_value = .13; mr.inputs[4].default_value = 1; g.links.new(ab.outputs[0], mr.inputs[0]); fy = n.new("ShaderNodeMath"); fy.operation = "GREATER_THAN"; fy.inputs[1].default_value = 48*IN; g.links.new(sx.outputs[1], fy.inputs[0]); mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; g.links.new(mr.outputs[0], mx.inputs[0]); g.links.new(fy.outputs[0], mx.inputs[1]); g.links.new(mx.outputs[0], pb.inputs["Alpha"])
for o in bpy.data.objects:
    if o.name.startswith("Tire panel"): o.hide_render = True
sp = [o for o in sc.objects if o.name.startswith("Wheel spin")]
for o in sp: o.location.z += DZ[0 if abs(o.location.x/IN-ax[0]) < 3 else 1]*IN
def ghost(m, a):
    if "ghost "+m not in M: k = M[m].copy(); k.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a; M["ghost "+m] = k
    return M["ghost "+m]
for o in sp:       # the two near wheels are see-through, so the arms and air bags show
    if o.location.y < 48*IN:
        for c in o.children:
            for i, q in enumerate(c.data.materials):
                m = next(k for k in M if M[k] == q); c.data.materials[i] = ghost(m, .24 if m == "rub" else .14)
def beam(n, a, b, w, h, m):
    a, b = Vector(a)*IN, Vector(b)*IN; d = b-a; bpy.ops.mesh.primitive_cube_add(size=1, location=(a+b)/2); o = bpy.context.object; o.name = n; o.scale = (d.length, w*IN, h*IN); o.rotation_euler = (0, -math.atan2(d.z, d.x), 0); o.data.materials.append(M[m]); bv = o.modifiers.new("b", "BEVEL"); bv.width = .4*IN; bv.segments = 3
def cyl(n, x, y, z0, z1, r, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r*IN, depth=(z1-z0)*IN, location=(x*IN, y*IN, (z0+z1)/2*IN), vertices=64); o = bpy.context.object; o.data.materials.append(M[m]); [setattr(f, "use_smooth", True) for f in o.data.polygons]; bv = o.modifiers.new("b", "BEVEL"); bv.width = .7*IN; bv.segments = 4
for y in (20, 72): box("Frame rail", 4, L-4, y, y+4, -10, -4, "rail", .2)
for i, x in enumerate(ax):
    for y, s in ((17.6, -1), (78.4, 1)):
        z = -14+DZ[i]; beam("Swing arm", (x-.5, y, z), (x+13.5, y, -12.4), 3.6, 3.4, "arm"); beam("Bag seat", (x-9, y+(1.8 if s < 0 else -1.8), z-.6), (x+1, y+(1.8 if s < 0 else -1.8), z-.6), 5, 1.2, "arm")
        cyl("Pivot", x+13.5, y, -15, -9.8, 1.9, "rail"); zb, n_ = z, 3
        for k in range(n_): h = (-10-zb)/n_; cyl("Air bag", x-5.4, y+(2 if s < 0 else -2), zb+k*h, zb+(k+1)*h+.02, 3.2, "bag")
        bpy.ops.mesh.primitive_cylinder_add(radius=1.3*IN, depth=8*IN, location=(x*IN, (y+s*3)*IN, z*IN), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(M["rail"])
# ground that follows the wheels
def gz(x, y):
    z0, z1 = -28+DZ[0]-.15, -28+DZ[1]-.15
    if MODE == "highway": return -28
    t = (x-ax[0])/(ax[1]-ax[0]); t = max(-3.2, min(3.6, t)); base = z0+(z1-z0)*(t if MODE == "camp" else max(-.35, min(1.35, t)))
    if MODE == "camp": return base
    near = min(abs(x-ax[0]), abs(x-ax[1])); r = max(0, min(1, (near-7)/14)); return base-r*(1.6+1.5*math.sin(x*.09+1)+1.1*math.sin(x*.21+y*.05))
v, f = [], []; X = [i*3 for i in range(-90, 190)]; Y = [-300+i*8 for i in range(0, 110)]
for x in X:
    for y in Y: v.append((x*IN, y*IN, gz(x, y)*IN))
k = len(Y); f = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(len(X)-1) for j in range(k-1)]
me = bpy.data.meshes.new("Ground"); me.from_pydata(v, [], f); [setattr(q, "use_smooth", True) for q in me.polygons]; o = bpy.data.objects.new("Ground", me); sc.collection.objects.link(o)
tn = dict(highway="asphalt_02", camp="gravel_ground_01", trail="rocky_trail")[MODE]; tp = next(iter(AS.glob(f"tex/{tn}*/*diff*")), None) or next(iter(AS.glob(f"tex/{tn}*diff*")), None)
gm = mat("ground", (.33, .31, .28), .95); o.data.materials.append(gm); t = gm.node_tree; print("TEX", tp)
if tp:
    im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(tp)); im.projection = "BOX"; im.projection_blend = .2; co = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.4, .4, .4); t.links.new(co.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], im.inputs[0]); t.links.new(im.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .03; bp.inputs["Strength"].default_value = .6; t.links.new(im.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], t.nodes["Principled BSDF"].inputs["Normal"])
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; t = w.node_tree; e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(AS/"hdri/golden_gate_hills_8k.hdr")); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(60)); co = t.nodes.new("ShaderNodeTexCoord")
t.links.new(co.outputs["Generated"], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes["Background"].inputs[0]); t.nodes["Background"].inputs[1].default_value = .8
d = bpy.data.lights.new("Fill", "AREA"); d.size = 2.5; d.energy = 90; lo = bpy.data.objects.new("Fill", d); sc.collection.objects.link(lo); lo.location = (mid-1.5, -3.4, .1); lo.rotation_euler = (Vector((mid, .8, -.3))-lo.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("C"); cd.lens = 56; cd.clip_end = 400; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = Vector((mid/IN+22, -300, 0))*IN; cam.rotation_euler = (Vector((mid/IN+12, 48, 4))*IN-cam.location).to_track_quat("-Z", "Y").to_euler()
kam.gpu(48 if Q else 300, *((1200, 600) if Q else (2560, 1280))); sc.cycles.transparent_max_bounces = 24
sc.render.filepath = str(OUT/f"{'q-' if Q else ''}{ID}-ride-{MODE}.png"); bpy.ops.render.render(write_still=True); print("DONE ride", ID, MODE)
