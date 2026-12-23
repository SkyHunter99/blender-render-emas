"""Gold torus knot, 8 second animation. Renders ONE frame per call so frames can be spread over many machines.
usage: blender -b -noaudio --python-exit-code 1 -P scene.py -- --t 7.0 --out out/f0420.png --samples 128
Scene is authored in a Y-up space (same numbers as the web version) under a root empty that turns it Z-up."""
import bpy, sys, os, math, time, argparse, random
import numpy as np
from mathutils import Vector, Matrix

ap = argparse.ArgumentParser()
ap.add_argument('--t', type=float, default=7.0)
ap.add_argument('--out', default='out/frame.png')
ap.add_argument('--samples', type=int, default=128)
ap.add_argument('--scale', type=int, default=100)
ap.add_argument('--fps', type=float, default=60.0)
ap.add_argument('--hdri', default='studio')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
T0 = time.time()

# ---------- timing (same beats as the web version) ----------
clamp = lambda x: max(0.0, min(1.0, x))
def look_quat(pos, up=Vector((0, 1, 0))):
    # aim local -Z at the origin with +Y up inside the Y-up authoring space (to_track_quat assumes Z-up, which rolled the camera 90 degrees)
    z = Vector(pos).normalized(); x = up.cross(z).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_quaternion()
E_lin = lambda x: x
E_out = lambda x: 1 - (1 - x) ** 3
E_io = lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
E_sine = lambda x: math.sin(x * math.pi / 2)
def tw(t, start, dur, v0, v1, ease=E_lin):
    return v0 + (v1 - v0) * ease(clamp((t - start) / dur))

def state(t):
    s = {}
    s['form'] = tw(t, 0, 1.9, 0, 1, E_io)
    s['solid'] = tw(t, 1.5, 0.55, 0, 1)
    s['pfade'] = tw(t, 1.55, 0.5, 1, 0)
    k = E_io(clamp((t - 2) / 3))
    s['az'] = -0.55 + (0.62 + 0.55) * k + tw(t, 5, 3, 0, 0.08, E_sine)
    s['rad'] = 14.2 + (10.6 - 14.2) * k
    s['h'] = 0.5 + (1.15 - 0.5) * k
    s['shift'] = k
    s['spin'] = t / 8.0
    s['glow'] = tw(t, 0.4, 1.6, 0.55, 1, E_out)
    return s

S = state(a.t)

# ---------- empty scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection
def add(name, data, parent=None):
    o = bpy.data.objects.new(name, data); col.objects.link(o)
    if parent: o.parent = parent
    return o

root = add('root', None); root.rotation_euler = (math.pi / 2, 0, 0)      # Y-up authoring space
rig = add('rig', None, root); rig.rotation_mode = 'ZYX'

# ---------- knot curve (same formula as three.js TorusKnotGeometry p=2 q=3) ----------
P_, Q_, TUBE = 2, 3, 0.34
def knot(u):                       # u in 0..1, numpy ok
    ang = u * P_ * 2 * np.pi; cs = np.cos(Q_ / P_ * ang)
    return np.stack([(2 + cs) * .5 * np.cos(ang), (2 + cs) * .5 * np.sin(ang), np.sin(Q_ / P_ * ang) * .5], -1)

cu = bpy.data.curves.new('knot', 'CURVE'); cu.dimensions = '3D'
cu.bevel_depth = TUBE; cu.bevel_resolution = 20; cu.resolution_u = 6; cu.twist_mode = 'MINIMUM'
sp = cu.splines.new('NURBS'); N = 240; sp.points.add(N - 1)
for i, p in enumerate(knot(np.arange(N) / N)): sp.points[i].co = (p[0], p[1], p[2], 1.0)
sp.use_cyclic_u = True; sp.order_u = 4; sp.use_smooth = True
knot_ob = add('knot', cu, rig)

def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree.nodes, m.node_tree.links

gold, n, l = mat('gold')
o = n.new('ShaderNodeOutputMaterial'); b = n.new('ShaderNodeBsdfPrincipled')
b.inputs['Base Color'].default_value = (1.0, 0.63, 0.17, 1); b.inputs['Metallic'].default_value = 1.0
nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 240; nz.inputs['Detail'].default_value = 6
mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.17; mr.inputs['To Max'].default_value = 0.25
l.new(nz.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs['Result'], b.inputs['Roughness'])
b.inputs['Alpha'].default_value = clamp(S['solid'])
l.new(b.outputs['BSDF'], o.inputs['Surface'])
cu.materials.append(gold)
if S['solid'] <= 0.0: knot_ob.hide_render = True

def emit_mat(name, color, strength):
    m, n, l = mat(name); o = n.new('ShaderNodeOutputMaterial'); e = n.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    l.new(e.outputs['Emission'], o.inputs['Surface']); return m

def ico(name, radius, material):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius); bm.to_mesh(me); bm.free()
    me.materials.append(material); return me

def cloud(name, pts, radius, material, parent):
    me = bpy.data.meshes.new(name); me.vertices.add(len(pts)); me.vertices.foreach_set('co', np.asarray(pts, dtype=np.float32).ravel()); me.update()
    holder = add(name, me, parent); holder.instance_type = 'VERTS'
    add(name + '_dot', ico(name + '_dot', radius, material), holder)
    return holder

# ---------- particles that form the knot (0 to 2 s) ----------
rng = np.random.default_rng(20261223)
if S['pfade'] > 0.001:
    M = 26000
    u = rng.random(M); v = rng.random(M) * 2 * np.pi; d = rng.random(M)
    p0 = knot(u); p1 = knot(u + 1e-4); Tn = p1 - p0; Nn = p1 + p0
    Bn = np.cross(Tn, Nn); Nn = np.cross(Bn, Tn)
    Bn /= np.linalg.norm(Bn, axis=1, keepdims=True); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
    target = p0 + (TUBE + 0.006) * (np.cos(v)[:, None] * Nn + np.sin(v)[:, None] * Bn)
    dirs = rng.normal(size=(M, 3)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    start = dirs * (3.5 + 6.5 * rng.random(M))[:, None]
    e = np.clip(S['form'] * 1.35 - d * 0.35, 0, 1); e = np.where(e < .5, 4 * e ** 3, 1 - (-2 * e + 2) ** 3 / 2)
    sw = (1 - e) * 1.8; c, s_ = np.cos(sw), np.sin(sw)                     # swirl around Y while flying in
    st = np.stack([start[:, 0] * c + start[:, 2] * s_, start[:, 1], -start[:, 0] * s_ + start[:, 2] * c], -1)
    pos = st + (target - st) * e[:, None]
    cloud('spark', pos, 0.011 * (0.45 + 0.55 * S['pfade']), emit_mat('spark', (1.0, 0.56, 0.17), 9.0 * S['pfade']), rig)

# ---------- dust for depth (kept 3+ units away from the camera path) ----------
D = 460
dd = rng.normal(size=(D, 3)); dd /= np.linalg.norm(dd, axis=1, keepdims=True)
dp = dd * (7.4 * rng.random(D) ** (1 / 3))[:, None]; dp[:, 1] *= 0.68
vel = rng.normal(size=(D, 3)) * 0.035; vel[:, 1] += 0.03
dp = dp + vel * a.t
far = np.linalg.norm(dp, axis=1) > 2.4                                     # keep the air right around the knot clean
dust_m = emit_mat('dust', (1.0, 0.66, 0.34), 1.1)
cloud('dustA', dp[far][:300], 0.0045, dust_m, root); cloud('dustB', dp[far][300:], 0.008, dust_m, root)

# ---------- floor: catches the soft shadow only ----------
fm = bpy.data.meshes.new('floor'); Y = -2.25; R = 60
fm.from_pydata([(-R, Y, R), (R, Y, R), (R, Y, -R), (-R, Y, -R)], [], [(0, 1, 2, 3)]); fm.update()
floor = add('floor', fm, root); floor.is_shadow_catcher = True; floor.visible_glossy = False
dm, n, l = mat('floor'); o = n.new('ShaderNodeOutputMaterial'); df = n.new('ShaderNodeBsdfDiffuse'); l.new(df.outputs['BSDF'], o.inputs['Surface']); fm.materials.append(dm)

# ---------- lights ----------
def area(name, pos, size, watts, color):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = watts; L.color = color
    ob = add(name, L, root); ob.location = pos; ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = look_quat(pos, Vector((0, 0, 1)) if abs(Vector(pos).normalized().y) > 0.9 else Vector((0, 1, 0))); ob.visible_camera = False; return ob
area('key', (-1.8, 9.0, 3.2), 6.0, 5200, (1.0, 0.90, 0.76))
area('rim', (4.5, 1.5, -4.0), 2.2, 1300, (1.0, 0.76, 0.52))

# ---------- world: studio HDRI for light and reflections, warm dark gradient for the camera ----------
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; n.clear()
wo = n.new('ShaderNodeOutputWorld'); lp = n.new('ShaderNodeLightPath'); mix = n.new('ShaderNodeMixShader')
be = n.new('ShaderNodeBackground'); be.inputs['Strength'].default_value = 1.25
hdir = os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world')
print('HDRI available:', sorted(os.listdir(hdir)) if os.path.isdir(hdir) else 'none')
hp = os.path.join(hdir, a.hdri + '.exr')
if os.path.exists(hp):
    env = n.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(hp)
    tce = n.new('ShaderNodeTexCoord'); mpe = n.new('ShaderNodeMapping'); mpe.inputs['Rotation'].default_value = (0, 0, math.radians(120))
    l.new(tce.outputs['Generated'], mpe.inputs['Vector']); l.new(mpe.outputs['Vector'], env.inputs['Vector']); tint = n.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs['Fac'].default_value = 1.0; tint.inputs['Color2'].default_value = (1.0, 0.86, 0.68, 1)
    l.new(env.outputs['Color'], tint.inputs['Color1']); l.new(tint.outputs['Color'], be.inputs['Color'])
else:
    be.inputs['Color'].default_value = (0.9, 0.8, 0.7, 1)
cx = 0.5 + 0.208 * S['shift']; sx, sy = 1.46, 1.15
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
mp.inputs['Scale'].default_value = (sx, sy, 1); mp.inputs['Location'].default_value = (-cx * sx, -0.5 * sy, 0)
gr = n.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'EASE'
g = S['glow']; els = ramp.color_ramp.elements
els[0].position = 0.0; els[0].color = (0.013, 0.006, 0.003, 1)
els[1].position = 1.0; els[1].color = (0.07 + 0.17 * g, 0.028 + 0.066 * g, 0.011 + 0.019 * g, 1)
e1 = els.new(0.42); e1.color = (0.040, 0.016, 0.007, 1)
e2 = els.new(0.74); e2.color = (0.085 + 0.03 * g, 0.034 + 0.011 * g, 0.013, 1)
bc = n.new('ShaderNodeBackground')
l.new(tc.outputs['Window'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], gr.inputs['Vector']); l.new(gr.outputs['Fac'], ramp.inputs['Fac']); l.new(ramp.outputs['Color'], bc.inputs['Color'])
l.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); l.new(be.outputs['Background'], mix.inputs[1]); l.new(bc.outputs['Background'], mix.inputs[2])
l.new(mix.outputs['Shader'], wo.inputs['Surface'])

# ---------- camera (three.js: fov 30 vertical, filmOffset -7.3 on a 35 mm gauge) ----------
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 12 / math.tan(math.radians(15)); cd.clip_end = 300
cd.dof.use_dof = True; cd.dof.aperture_fstop = 0.5; cd.dof.aperture_blades = 0
cam = add('cam', cd, root); cam.rotation_mode = 'QUATERNION'; scene.camera = cam

def pose(s):
    pos = Vector((math.sin(s['az']) * s['rad'], s['h'], math.cos(s['az']) * s['rad']))
    return pos, look_quat(pos), (0.35 + s['spin'] * 0.5, s['spin'] * 1.9, 0.12), -0.2189 * s['shift']

# keys one frame before and after so Cycles can compute real motion blur for camera and knot
prevq = None
for f, dt in ((0, -1 / a.fps), (1, 0.0), (2, 1 / a.fps)):
    pos, q, rot, shift = pose(state(a.t + dt))
    if prevq is not None and prevq.dot(q) < 0: q.negate()
    prevq = q.copy()
    cam.location = pos; cam.rotation_quaternion = q; cd.shift_x = shift; rig.rotation_euler = rot
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
    cd.keyframe_insert('shift_x', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
pos, q, rot, shift = pose(S)
cd.dof.focus_distance = pos.length
scene.frame_start = 0; scene.frame_end = 2; scene.render.fps = int(a.fps); scene.frame_set(1)

# ---------- render settings ----------
r = scene.render; r.engine = 'CYCLES'; c = scene.cycles
c.device = 'CPU'; c.samples = a.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.015
c.use_denoising = True
try: c.denoiser = 'OPENIMAGEDENOISE'
except Exception as ex: print('denoiser fallback', ex)
c.max_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 8
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.resolution_x = 1920; r.resolution_y = 1080; r.resolution_percentage = a.scale
r.film_transparent = False; r.dither_intensity = 1.0; r.use_persistent_data = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'; r.image_settings.compression = 30
vs = scene.view_settings
for vt, look in (('AgX', 'AgX - Medium High Contrast'), ('Filmic', 'Medium High Contrast')):
    try: vs.view_transform = vt; vs.look = look; break
    except Exception as ex: print('view transform fallback', ex)
print('view:', vs.view_transform, '|', vs.look)

# ---------- thin bloom ----------
scene.use_nodes = True; nt = scene.node_tree; nt.nodes.clear()
rl = nt.nodes.new('CompositorNodeRLayers'); gl = nt.nodes.new('CompositorNodeGlare'); co = nt.nodes.new('CompositorNodeComposite')
try:
    gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'; gl.threshold = 1.6; gl.size = 7; gl.mix = -0.62
except Exception as ex: print('glare settings fallback', ex)
nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], co.inputs['Image'])

out = os.path.abspath(a.out); os.makedirs(os.path.dirname(out), exist_ok=True); r.filepath = out
print('STATE', {k: round(v, 4) for k, v in S.items()}, 'setup %.1fs' % (time.time() - T0))
T1 = time.time()
bpy.ops.render.render(write_still=True)
if not os.path.exists(out): raise SystemExit('render produced no file: ' + out)
print('RENDER_SECONDS %.1f t=%s samples=%d threads=%d' % (time.time() - T1, a.t, a.samples, os.cpu_count()))
