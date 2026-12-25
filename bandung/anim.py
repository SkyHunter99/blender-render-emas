# animation, light and camera helpers shared by every scene
import bpy, math, os, json
from mathutils import Vector
import kit
from kit import *
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))

def lin(o):
    if o.animation_data and o.animation_data.action:
        for c in o.animation_data.action.fcurves:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
            c.extrapolation = 'LINEAR'

def move(o, v, n, t0=0.0):
    """constant speed; the object stands at its placed position at frame t0. v in m/s"""
    p = o.location.copy(); v = Vector(v)
    for f in (0, n):
        o.location = p+v*((f-t0)/FPS); o.keyframe_insert('location', frame=f)
    lin(o); return o

def swing(o, n, axis=0, amp=.02, per=2.0, ph=0.0):
    r0 = o.rotation_euler[axis]
    for f in range(-2, n+4, 4):
        o.rotation_euler[axis] = r0+amp*math.sin(2*math.pi*(f/FPS/per)+ph); o.keyframe_insert('rotation_euler', index=axis, frame=f)

STEP = 10.0
def gait(name, *a, phases=8, **k):
    """walking figure: shape keys go through one full step cycle"""
    k.pop('pose', None); base = person(name, *a, pose='gait', phase=0.0, **k); o = bpy.data.objects.new('tmp', base)
    o.shape_key_add(name='0', from_mix=False)
    for i in range(1, phases+1):
        m = person('x', *a, pose='gait', phase=2*math.pi*(i % phases)/phases, **k); sk = o.shape_key_add(name=str(i), from_mix=False)
        co = [0.0]*(3*len(m.vertices)); m.vertices.foreach_get('co', co); sk.data.foreach_set('co', co); bpy.data.meshes.remove(m)
    ks = base.shape_keys; ks.use_relative = False
    for i, b in enumerate(ks.key_blocks): b.interpolation = 'KEY_LINEAR'
    fr = [b.frame for b in ks.key_blocks]; f0, f1 = fr[0], fr[-1]
    ks.eval_time = f0; ks.keyframe_insert('eval_time', frame=0); ks.eval_time = f1; ks.keyframe_insert('eval_time', frame=1.06*FPS)
    c = ks.animation_data.action.fcurves[0]
    for p in c.keyframe_points: p.interpolation = 'LINEAR'
    c.modifiers.new('CYCLES'); bpy.data.objects.remove(o); return base

def walk(me, x, y, z, heading, n, speed=1.22, t0=0, sc=1.0):
    """heading in radians, 0 = +y"""
    o = put(me, 'walker', (x, y, z), heading, sc); return move(o, (-math.sin(heading)*speed*sc, math.cos(heading)*speed*sc, 0), n, t0)

def ease(t): t = max(0.0, min(1.0, t)); return t*t*(3-2*t)
def soft(t, a=.18):
    """almost constant speed, soft start and end"""
    t = max(0.0, min(1.0, t)); v = 1/(1-a)
    if t < a: return v*t*t/(2*a)
    if t > 1-a: return 1-v*(1-t)**2/(2*a)
    return v*(t-a/2)

def spline(keys, t):
    """keys: [(time, tuple)], Catmull-Rom through the keys"""
    ts = [k[0] for k in keys]; i = max(0, min(len(keys)-2, sum(1 for a in ts[1:] if t >= a))); t0, t1 = ts[i], ts[i+1]; u = max(0, min(1, (t-t0)/(t1-t0)))
    p = lambda j: Vector(keys[max(0, min(len(keys)-1, j))][1]); T = lambda j: ts[max(0, min(len(ts)-1, j))]
    def tang(j):
        a, b = max(0, j-1), min(len(keys)-1, j+1); return (p(b)-p(a))/(ts[b]-ts[a])
    a, b, m0, m1 = p(i), p(i+1), tang(i)*(t1-t0), tang(i+1)*(t1-t0)
    return a*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+b*(3*u*u-2*u**3)+m1*(u**3-u*u)

def camera(sc, loc, aim, n, lens=30, focus=None, fstop=4.0, up=None, tim=soft):
    """loc/aim: spline keys over 0..1; lens: number or spline keys of 1-tuples (x,0,0)"""
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_end = 60000; cam.data.clip_start = .1; cam.rotation_mode = 'QUATERNION'; prev = None
    eye = bpy.data.node_groups['haze'].nodes.get('eye') if bpy.data.node_groups.get('haze') else None
    for f in range(-1, n+2):
        t = tim(f/(n-1)); p = spline(loc, t); a = spline(aim, t); d = (a-p).normalized()
        if up is None: q = d.to_track_quat('-Z', 'Y')
        else:
            u = Vector((d.x, d.y, 0)).normalized()+Vector((0, 0, .02 if abs(d.z) > .98 else .4)) if up == 'dive' else Vector(up(t)); r = d.cross(u).normalized(); u2 = r.cross(d)
            from mathutils import Matrix
            q = Matrix((r, u2, -d)).transposed().to_quaternion()
        if prev and prev.dot(q) < 0: q.negate()
        prev = q.copy(); cam.location = p; cam.rotation_quaternion = q; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.lens = lens if isinstance(lens, (int, float)) else spline(lens, t)[0]; cam.data.keyframe_insert('lens', frame=f)
        if eye: eye.outputs[0].default_value = p.z; eye.outputs[0].keyframe_insert('default_value', frame=f)
    lin(cam)
    if focus:
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = focus; cam.data.dof.aperture_fstop = fstop
    return cam

def fogkeys(keys):
    v = bpy.data.node_groups['haze'].nodes['dist'].outputs[0]
    for f, d in keys: v.default_value = d; v.keyframe_insert('default_value', frame=f)

def sky(sc, sun=None, strength=.12, dust=2.2, air=1.1, cloud=.6, cc=(7.5, 6.2, 5.0), lo=.50, hi=.95, size=.9, ozone=1.0, drift=0.0, n=100, disc=True, stretch=5.5):
    sun = Vector(sun or kit.SUN).normalized()
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
    sk = N.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; sk.sun_elevation = math.asin(sun.z); sk.sun_rotation = (math.pi/2-math.atan2(sun.y, sun.x)) % (2*math.pi)
    sk.altitude = 770; sk.dust_density = dust; sk.air_density = air; sk.ozone_density = ozone; sk.sun_disc = disc; sk.sun_size = math.radians(size)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, stretch)
    if drift:
        for f, x in ((0, 0), (n, drift)): mp.inputs['Location'].default_value[0] = x; mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 9; nz.inputs['Distortion'].default_value = .1
    L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs['Vector'])
    rg = N.new('ShaderNodeMapRange'); L.new(nz.outputs[0], rg.inputs[0]); rg.inputs[1].default_value = lo; rg.inputs[2].default_value = hi; rg.inputs[4].default_value = cloud
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(rg.outputs[0], mx.inputs['Factor']); L.new(sk.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*cc, 1)
    L.new(mx.outputs[2], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = strength
    return w

def lib():
    """common materials"""
    M = dict(
        skins=[mat('skin%d' % i, c, .55) for i, c in enumerate(((.38, .20, .12), (.30, .15, .085), (.46, .26, .16)))],
        hair=mat('hair', (.012, .010, .009), .45),
        cloth=[mat('cl%d' % i, c, .85, var=.15, vscale=8) for i, c in enumerate(((.52, .50, .46), (.05, .09, .20), (.32, .05, .05), (.06, .18, .15), (.45, .30, .10), (.10, .10, .11), (.30, .38, .48), (.42, .20, .24)))],
        pants=[mat('denim', (.045, .065, .11), .85), mat('khaki', (.20, .15, .09), .85), mat('trous', (.018, .018, .021), .8)],
        black=mat('black', (.012, .012, .013), .5), chrome=mat('chrome', (.55, .55, .56), .2, 1), seat=mat('seat', (.015, .015, .016), .6),
        hl=mat('headl', (.9, .88, .8), .1, spec=.8, emit=1.2), tl=mat('taill', (.5, .01, .01), .2, emit=.4), wood=mat('wood', (.17, .070, .032), .5, var=.4, vscale=5),
        glass=mat('glass', (.018, .024, .028), .06, spec=.8), dark=mat('dark', (.012, .011, .010), .9), iron=mat('iron', (.012, .012, .013), .4, .6),
        cg=mat('carglass', (.012, .016, .018), .05, spec=.9, coat=1), white=mat('whitep', (.78, .76, .71), .75, var=.12))
    M['helm'] = [mat('helm%d' % i, c, .15, coat=.6) for i, c in enumerate(((.02, .02, .02), (.55, .02, .02), (.6, .6, .6), (.02, .28, .08)))]
    return M

def folk(M, n=8, seed=0):
    out = []
    for i in range(n):
        j = i+seed; c = M['cloth']
        out.append(gait('g%d' % j, c[j % 8], M['pants'][j % 3], M['skins'][j % 3], M['hair'], hijab=c[(j*3+1) % 8] if j % 3 == 1 else None, bag=c[(j+5) % 8] if j % 4 == 0 else None, shoe=M['black']))
    return out

def traffic(M):
    P = lambda n, c: mat(n, c, .25, coat=.8)
    bikes = [motorbike('bike%d' % i, P('bp%d' % i, c), M['black'], M['chrome'], M['seat'], M['hl'], M['tl']) for i, c in enumerate(((.02, .02, .022), (.45, .015, .015), (.55, .55, .55), (.02, .06, .28)))]
    jk = mat('jkt', (.02, .30, .09), .8); c = M['cloth']
    rid = [person('r%d' % i, (c[5], c[1], jk, c[2])[i], M['pants'][0 if i % 2 else 2], M['skins'][i % 3], M['helm'][(3, 0, 3, 2)[i]], 'ride', shoe=M['black']) for i in range(4)]
    ang = [van('angkot%d' % i, P('ang%d' % i, a), P('str%d' % i, b), M['cg'], M['black'], M['chrome'], M['hl'], M['tl']) for i, (a, b) in enumerate((((.03, .24, .10), (.70, .42, .02)), ((.03, .24, .10), (.03, .10, .42)), ((.42, .42, .43), (.40, .40, .41)), ((.03, .03, .035), (.03, .03, .035)), ((.45, .03, .03), (.45, .03, .03))))]
    return bikes, rid, ang

def setup(sc, scale=50, samples=32, ev=0.15, look='AgX - High Contrast', blur=.35):
    sc.render.fps = FPS; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = scale
    c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 24
    c.sample_clamp_indirect = 5; c.sample_clamp_direct = 30; c.caustics_reflective = c.caustics_refractive = False; c.use_animated_seed = True
    r.use_persistent_data = True; r.use_motion_blur = blur > 0; r.motion_blur_shutter = blur or .1; r.motion_blur_position = 'CENTER'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = ev
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; r.image_settings.color_mode = 'RGB'
