# scene 1: batik opens into Bandung from the air, morning. looks south, Gedung Sate in front
from anim import *
import kota
N = 144; LOOK = dict(ev=.25); sc = reset()
kit.SUN = Vector((-.86, -.34, .30)).normalized(); FOG.update(dist=520, height=55, cam=200, base=0, warm=(1.0, .76, .52), cool=(.56, .68, .84), strength=.95)
C = kota.build(sc); C['drive'](N)
mm = mat('mount', (.050, .080, .035), .95, var=.4, vscale=.004); B = kota.bump
kota.ridge('m1', mm, 7600, -17000, 17000, lambda x: 180+B(x, -7000, 2600, 760)+B(x, -1500, 2300, 560)+B(x, 4200, 2600, 820)+B(x, 9800, 2800, 640), seed=3.1)
kota.ridge('m2', mm, 13500, -26000, 26000, lambda x: 420+B(x, -3600, 3000, 1650)+B(x, -9500, 3600, 1200)+B(x, 6500, 3800, 1500)+B(x, 1800, 3000, 900)+B(x, 15000, 4000, 1300), seed=8.7, sc0=1/4200)
o, ctick = kota.cloth(N, [(0, -120), (34, -95), (100, 640), (112, 900), (N, 1100)])
for c in bpy.data.materials['batik'].node_tree.animation_data.action.fcurves:
    for k in c.keyframe_points: k.interpolation = 'LINEAR'
for f, h in ((113, False), (114, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
def tick(f):
    if f < 114: ctick(f)
sky(sc, drift=.03, n=N, dust=2.0)
# starts straight above the cloth, then tilts up to the horizon
camera(sc, [(0, (0, -175, 385)), (.30, (0, -196, 345)), (.62, (-14, -262, 225)), (1, (-34, -262, 112))], [(0, (0, -172, 60)), (.30, (0, -168, 60)), (.62, (0, -90, 40)), (1, (-4, 60, 46))], N, lens=28, up=lambda t: (0, 1, .001))
