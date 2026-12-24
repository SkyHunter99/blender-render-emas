# Worn "/" keycap, single still. Blender 4.2, Cycles CPU, transparent film.
# Called as: blender -b -P scene.py -- --t <n> --hdri <name> --out <png> --samples <n>
#   t < 7  -> small test (700 px);  t >= 7 -> full (2000 px)
#   hdri "studio" -> three-quarter view;  "interior" -> low dramatic view
import bpy, bmesh, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default
T = float(arg("--t", "1")); VIEW = arg("--hdri", "studio")
OUT = os.path.abspath(arg("--out", "out/keycap.png")); SAMPLES = int(arg("--samples", "64"))
RES = 2000 if T >= 7 else 700

def lin(h):
    h = h.lstrip("#"); out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)
NAVY, GOLD, WORN = lin("101B45"), lin("E9B522"), lin("7C87A8")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- keycap mesh ----------
H, R, S1, DISH, N, EXP = 0.95, 0.13, 0.86, 0.15, 72, 5.0
rings = [(1.0, 0.0), (1.0, 0.03)]
for i in range(1, 7):
    f = i / 6.0; rings.append((1.0 - (1.0 - S1) * f, 0.03 + f * (H - R - 0.03)))
for j in range(1, 7):
    a = j / 6.0 * math.pi / 2; rings.append((S1 - R * (1 - math.cos(a)), (H - R) + R * math.sin(a)))
S2 = S1 - R
for k in range(1, 12):
    kk = 1 - k / 12.0; rings.append((S2 * kk, H - DISH * (1 - kk * kk)))
bm = bmesh.new(); loops = []
for s, z in rings:
    loop = []
    for i in range(N):
        t = 2 * math.pi * i / N; c, sn = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** (2 / EXP), c) * s; y = math.copysign(abs(sn) ** (2 / EXP), sn) * s
        loop.append(bm.verts.new((x, y, z)))
    loops.append(loop)
for a, b in zip(loops, loops[1:]):
    for i in range(N):
        bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
top = bm.verts.new((0, 0, H - DISH))
for i in range(N):
    bm.faces.new((loops[-1][i], loops[-1][(i + 1) % N], top))
bm.faces.new(list(reversed(loops[0])))
bm.normal_update()
me = bpy.data.meshes.new("keycap"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
key = bpy.data.objects.new("keycap", me); scene.collection.objects.link(key)
key.modifiers.new("sub", "SUBSURF").levels = 1; key.modifiers["sub"].render_levels = 2

# ---------- material ----------
mat = bpy.data.materials.new("plastic"); mat.use_nodes = True
nt = mat.node_tree; nd = nt.nodes; lk = nt.links
bsdf = nd["Principled BSDF"]
def sock(v):
    return v
def math_n(op, a, b=None, c=None):
    n = nd.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: lk.new(v, n.inputs[i])
    return n.outputs[0]
def smooth(v, lo, hi):
    n = nd.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
    lk.new(v, n.inputs["Value"]); n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi
    return n.outputs["Result"]
def mixc(f, a, b):
    n = nd.new("ShaderNodeMix"); n.data_type = "RGBA"
    lk.new(f, n.inputs["Factor"])
    for name, v in (("A", a), ("B", b)):
        s = [i for i in n.inputs if i.name == name and i.type == "RGBA"][0]
        if isinstance(v, tuple): s.default_value = v
        else: lk.new(v, s)
    return [o for o in n.outputs if o.type == "RGBA"][0]
def noise(scale, detail=3.0):
    n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    lk.new(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs["Fac"]

tc = nd.new("ShaderNodeTexCoord"); sep = nd.new("ShaderNodeSeparateXYZ"); lk.new(tc.outputs["Object"], sep.inputs[0])
X, Y, Z = sep.outputs
r = math_n("SQRT", math_n("ADD", math_n("MULTIPLY", X, X), math_n("MULTIPLY", Y, Y)))
rmax = math_n("MAXIMUM", math_n("ABSOLUTE", X), math_n("ABSOLUTE", Y))
topm = smooth(Z, 0.74, 0.78)
# "/" legend: band along direction 62 degrees
ca, sa = math.cos(math.radians(62)), math.sin(math.radians(62))
along = math_n("ADD", math_n("MULTIPLY", X, ca), math_n("MULTIPLY", Y, sa))
across = math_n("SUBTRACT", math_n("MULTIPLY", X, sa), math_n("MULTIPLY", Y, ca))
band = math_n("MULTIPLY", math_n("SUBTRACT", 1.0, smooth(math_n("ABSOLUTE", across), 0.085, 0.10)),
              math_n("SUBTRACT", 1.0, smooth(math_n("ABSOLUTE", along), 0.46, 0.475)))
legend = math_n("MULTIPLY", band, topm)
# wear field: strongest where the finger lands (slightly below centre), broken up by noise
dx = math_n("SUBTRACT", X, 0.04); dy = math_n("ADD", Y, 0.10)
rf = math_n("SQRT", math_n("ADD", math_n("MULTIPLY", dx, dx), math_n("MULTIPLY", dy, dy)))
press = math_n("SUBTRACT", 1.0, smooth(rf, 0.05, 0.50))
wear = math_n("ADD", math_n("MULTIPLY", press, 0.75), math_n("MULTIPLY", noise(7.0, 5.0), 0.45))
rubbed = smooth(wear, 0.52, 0.72)                       # 1 = legend rubbed away
gold_f = math_n("MULTIPLY", legend, math_n("SUBTRACT", 1.0, rubbed))
ghost_f = math_n("MULTIPLY", math_n("MULTIPLY", legend, rubbed), 0.30)
# rim wear: lighter, matte chips along the top edge
rim = math_n("MULTIPLY", math_n("MULTIPLY", smooth(Z, 0.80, 0.90), smooth(rmax, 0.60, 0.72)), smooth(noise(16.0, 6.0), 0.46, 0.58))
rim = math_n("MULTIPLY", rim, 0.85)
col = mixc(rim, NAVY, WORN)
col = mixc(ghost_f, col, lin("5A6690"))
col = mixc(gold_f, col, GOLD)
lk.new(col, bsdf.inputs["Base Color"])
polish = math_n("MULTIPLY", math_n("SUBTRACT", 1.0, smooth(rf, 0.10, 0.62)), topm)
rough = math_n("ADD", math_n("SUBTRACT", 0.50, math_n("MULTIPLY", polish, 0.43)), math_n("MULTIPLY", rim, 0.30))
rough = math_n("SUBTRACT", rough, math_n("MULTIPLY", gold_f, 0.12))
lk.new(rough, bsdf.inputs["Roughness"])
# fine plastic grain everywhere except the polished patch
bump = nd.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.004
lk.new(math_n("MULTIPLY", noise(260.0, 2.0), math_n("SUBTRACT", 1.0, polish)), bump.inputs["Height"])
lk.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
me.materials.append(mat)

# ---------- camera, lights ----------
if VIEW == "interior":
    cam_pos, lens, target = Vector((3.9, -4.3, 1.75)), 62, Vector((0.05, 0.0, 0.42))
else:
    cam_pos, lens, target = Vector((3.1, -3.5, 3.6)), 55, Vector((0.05, 0.0, 0.36))
cd = bpy.data.cameras.new("cam"); cd.lens = lens
cam = bpy.data.objects.new("cam", cd); scene.collection.objects.link(cam); scene.camera = cam
cam.location = cam_pos; cam.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
# turn the key so "/" reads upright toward the camera, with a slight attitude
key.rotation_euler[2] = math.atan2(cam_pos.x, -cam_pos.y) - math.radians(14)

def area(name, loc, energy, size, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area("key", (-3.2, -2.6, 5.2), 1500, 1.1)
area("soft", (0.6, 1.2, 6.5), 500, 5.0)
area("rim", (3.4, 4.2, 2.6), 900, 1.6, (1.0, 0.93, 0.8))
area("fill", (4.5, -4.5, 1.2), 160, 4.0)
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.24, 0.30, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

pm = bpy.data.meshes.new("floor"); pm.from_pydata([(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [], [(0, 1, 2, 3)])
floor = bpy.data.objects.new("floor", pm); scene.collection.objects.link(floor); floor.is_shadow_catcher = True

# ---------- render ----------
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = SAMPLES
try: scene.cycles.use_denoising = True
except Exception: pass
scene.render.film_transparent = True
scene.render.resolution_x = RES; scene.render.resolution_y = RES; scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"; scene.view_settings.look = "None"
scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
os.makedirs(os.path.dirname(OUT), exist_ok=True); scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("SAVED", OUT, RES, SAMPLES, VIEW)
