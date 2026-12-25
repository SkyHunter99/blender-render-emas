# scene 8: sunset over Bandung, looking north-west (world +x is west, -y is north), back into batik
from anim import *
import kota
from kota import bump as B
N = 144; LOOK = dict(ev=.0); sc = reset(); pi = math.pi
az = lambda a: Vector((-math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
s = az(297); kit.SUN = Vector((s.x, s.y, math.tan(math.radians(4.2)))).normalized(); FOG.update(dist=900, height=70, cam=150, warm=(1.0, .47, .20), cool=(.36, .33, .46), strength=.62)
C = kota.build(sc, night=True); C['drive'](N, 650)
for nm, e in (('winlit', 2.0), ('winlit2', 1.1), ('lampg', 11), ('hlg', 12), ('tlg', 8)): bpy.data.materials[nm].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e
view = az(318); side = Vector((view.y, -view.x, 0))
mm = mat('mount', (.040, .055, .045), .95, var=.3, vscale=.004)
# profile is seen from the city: Burangrang (peaked) and, right of it, Tangkuban Parahu, the "overturned boat" with a long flat top
def boat(x, c, w, h):
    u = abs(x-c)/w; return h*(1 if u < .55 else max(0, 1-((u-.55)/1.15))**1.35)*(1+.035*math.sin((x-c)/260.0))
front = kota.ridge('m1', mm, 6200, -15000, 15000, lambda x: 130+B(x, -5200, 2600, 260)+B(x, 1500, 3300, 240)+B(x, 8000, 3000, 330), seed=3.1)
back = kota.ridge('m2', mm, 11800, -24000, 24000, lambda x: 330+B(x, -1900, 1500, 1050)+B(x, -900, 2600, 420)+boat(x, 4300, 2700, 1180)+B(x, 11800, 3300, 900)+B(x, -9500, 3800, 700), seed=5.2, sc0=1/3600, rough=.16)
a = math.atan2(-view.x, view.y)
for o in (front, back): o.rotation_euler = (0, 0, a)
# Pasupati: long viaduct with one concrete pylon, red inlay and a fan of white stays
P = Mesh('pasupati'); conc = C['conc']; red = mat('pred', (.62, .03, .02), .5); cab = mat('cable', (.75, .74, .70), .5); asph = mat('deck', (.08, .078, .076), .7); lm = mat('lampb', (1.0, .66, .30), .5, emit=30); lm.cycles.emission_sampling = 'NONE'
P.box(-900, 900, -10.5, 10.5, 15.2, 17.4, conc); P.box(-900, 900, -10, 10, 17.4, 17.45, asph)
for s in (-1, 1): P.box(-900, 900, s*10.3-.2, s*10.3+.2, 17.4, 18.5, conc)
P.box(-900, 900, -.7, .7, 17.4, 18.1, conc)
for i in range(-19, 20):
    if abs(i*46-60) > 40: P.box(i*46-1.6, i*46+1.6, -4, 4, 0, 14, conc); P.box(i*46-1.8, i*46+1.8, -8, 8, 13.4, 15.3, conc)
P.box(-2.4, 2.4, -1.7, 1.7, 0, 66, conc); P.box(-2.5, 2.5, -.75, .75, 26, 66.6, red)
for k in range(10):
    for sd in (-1, 1): P.tube([(sd*2, 0, 62-3.1*k), (sd*(112-10.4*k), 0, 18)], .17, cab, 6, False)
for i in range(-22, 23):
    for s in (-1, 1): P.tube([(i*38, s*10.2, 17.4), (i*38, s*10.2, 26), (i*38, s*8.6, 26.6)], .08, conc, 5, False); P.ball((i*38, s*8.4, 26.5), .3, lm, 8)
br = P.obj(); br.location = (352, -330, 0); br.rotation_euler = (0, 0, .16)
r = C['r']; ML = [m for m in bpy.data.meshes if m.name.startswith('angkot')]; gl = bpy.data.meshes['glow']
for i in range(60):
    s = r.choice((-1, 1)); x = r.uniform(-700, 700); v = r.uniform(12, 17)
    for me in (r.choice(ML), gl):
        o = put(me, 'pc', (352+x*math.cos(.16)-(-s*r.choice((3.2, 3.2)))*math.sin(.16), -330+x*math.sin(.16)-s*3.2*math.cos(.16), 17.47), -pi/2*s+.16); move(o, (s*v*math.cos(.16), s*v*math.sin(.16), 0), N)
o, ctick = kota.cloth(N, [(0, 1500), (70, 1260), (84, 780), (124, -60), (N, -140)], z=66, glowc=(1.0, .42, .10))
for c in bpy.data.materials['batik'].node_tree.animation_data.action.fcurves:
    for k in c.keyframe_points: k.interpolation = 'LINEAR'
for f, h in ((69, True), (70, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
o.location = (0, 0, 0)
def tick(f):
    o.hide_render = f < 100   # the burning sheet is out of view before this; do not let it float past the skyline
    if f >= 70: ctick(f)
sky(sc, drift=.03, n=N, dust=5.5, cloud=.75, cc=(4.6, 1.45, .62), lo=.42, hi=.74, size=1.6, strength=.24)
v = view
def at(d, lat, z): return tuple(view*d+side*lat+Vector((0, 0, z)))
camera(sc, [(0, at(-120, -30, 105)), (.40, at(-95, -20, 128)), (.72, at(-40, 0, 270)), (1, at(0, 0, 400))], [(0, at(900, 60, 92)), (.40, at(700, 40, 60)), (.72, at(130, 8, 60)), (1, at(3, 0, 60))], N, lens=26, up='dive')
