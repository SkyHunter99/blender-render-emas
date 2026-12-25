# scene 4: Lembur Katumbiri, coloured houses stepping up the Cikapundung valley. drone climbs with the slope
from kampung import *
N = 168; LOOK = dict(ev=.1); sc = reset()
kit.SUN = Vector((-.62, -.55, .62)).normalized(); FOG.update(dist=700, height=70, cam=30, warm=(1.0, .88, .72), cool=(.62, .74, .88), strength=.9)
K = Kit(True, 8); r = K.r; M = K.M
def gz(x, y):   # ground height of the slope behind the river
    if y < 7: return -2.2 if abs(y) < 6 else 0.0
    t = (y-9)/92.0; b = 3.0+44*max(0, t)**1.12; return b+2.2*math.sin(x*.035+y*.03)*min(1, max(0, t)*5)
soil = mat('soil', (.060, .100, .022), .95, var=.45, vscale=.35, color2=(.11, .085, .045), bump=.6, bscale=3); grass = mat('kgrass', (.050, .105, .018), .9, var=.5, vscale=.12, color2=(.085, .125, .030), bump=1, bscale=2)
G = Mesh('slope'); st = 2.5; V = {}
for i in range(-60, 61):
    for j in range(0, 70): V[i, j] = (i*st, 7+j*st, gz(i*st, 7+j*st)-.4)
for i in range(-60, 60):
    for j in range(69): G.face([V[i, j], V[i+1, j], V[i+1, j+1], V[i, j+1]], soil, smooth=True)
G.obj(True)
# terraces with houses
lanes = []
row = 0; y = 11.0
while y < 104:
    d = r.uniform(5.4, 7.2); x = -118+r.uniform(0, 5); z = gz(0, y)
    while x < 118:
        w = r.uniform(4.6, 8.2); q = r.random(); zz = gz(x+w/2, y)+r.uniform(-.25, .25); fl = r.choice((1, 2, 2, 2, 3) if row < 5 else (1, 1, 2, 2))
        if q < .915: K.house(x+w/2, y+r.uniform(-.7, .7), zz, w-.12, d, fl, mural=.35, wm=K.w[(int(x*1.7)+row*5+r.randrange(3)) % 12], rz=r.gauss(0, .035)); x += w+(r.uniform(.9, 1.5) if r.random() < .28 else 0)
        else:
            for _ in range(3): put(r.choice(K.bush), 'kb', (x+r.uniform(0, w), y+r.uniform(0, 4), zz-.3), r.uniform(0, 6), r.uniform(1.6, 3.2))
            x += w*.8
    lanes.append((y-1.5, d)); y += d+r.uniform(1.6, 2.5); row += 1
# painted retaining wall and walkway along the water
Wl = Mesh('embank')
for i in range(-60, 60):
    a, b = i*2.0, i*2.0+2.0; m = K.w[(i*7+3) % 12]; m2 = K.w[(i*5+1) % 12]
    Wl.face([(a, 7.0, -2.4), (b, 7.0, -2.4), (b, 7.0, -.6), (a, 7.0, -.6)], K.stone); Wl.face([(a, 7.0, -.6), (b, 7.0, -.6), (b, 7.0, 2.6)], m); Wl.face([(a, 7.0, -.6), (b, 7.0, 2.6), (a, 7.0, 2.6)], m2)
    Wl.box(a, b, 6.8, 7.2, 2.55, 2.75, K.conc)
    for k in range(5): Wl.box(a+k*.4, a+k*.4+.03, 6.98, 7.01, 2.75, 3.6, M['iron'])
Wl.box(-120, 120, 6.96, 7.03, 3.58, 3.66, K.w[1]); Wl.box(-120, 120, 7.0, 10.4, 2.4, 2.62, K.conc)
Wl.obj()
# steps climbing the slope, each riser painted
for x0, sg in ((-31, 1), (6, -1), (43, 1), (-74, 1)):
    S = Mesh('steps')
    for i in range(150):
        yy = 9.6+i*.6; z0 = gz(x0, yy); xx = x0+2.6*math.sin(yy*.11)*sg; S.box(xx-.8, xx+.8, yy, yy+.62, z0-1.5, z0+.30, K.conc); S.box(xx-.8, xx+.8, yy-.012, yy, z0-.02, z0+.29, K.w[i % 10])
    S.obj()
# far crest: trees and plain houses above, near bank trees
TR = [tree('ktr%d' % i, K.bark, K.lf[i % 3], h, seed=60+i, spread=s, lsize=.2, leaves=26000) for i, (h, s) in enumerate(((13, 8), (10, 6.5), (16, 9)))]
for _ in range(420): x, y = r.uniform(-230, 230), 106+94*r.random()**1.3; put(r.choice(TR), 'kt', (x, y, gz(x, min(y, 178))-1.5), r.uniform(0, 6), r.uniform(.8, 1.3))
for _ in range(46): x, y = r.uniform(-118, 118), r.uniform(12, 100); put(r.choice(TR), 'kt', (x, y, gz(x, y)-.5), r.uniform(0, 6), r.uniform(.42, .72))
for s in (-1, 1):
    for _ in range(60): x, y = s*r.uniform(122, 200), r.uniform(8, 120); put(r.choice(TR), 'kt', (x, y, gz(x, y)-1), r.uniform(0, 6), r.uniform(.7, 1.2))
B2 = Mesh('back'); B2.face([(-500, 170, gz(0, 175)-3), (500, 170, gz(0, 175)-3), (500, 900, 95), (-500, 900, 95)], grass); B2.face([(-200, -60, 1), (200, -60, 1), (200, -8.2, .2), (-200, -8.2, .2)], grass); B2.obj()
BN = [banana('ban%d' % i, K, h, i) for i, h in enumerate((2.4, 3.1))]
for _ in range(34):
    x = r.uniform(-90, 90)
    if -47 < x < 14: continue
    put(r.choice(BN), 'bn', (x, r.uniform(-14, -8.6), .2), r.uniform(0, 6))
# river below
water = mat('kwater', (.17, .125, .070), .10, var=.25, vscale=.35, bump=.5, bscale=2.2); rk = mat('krock', (.17, .16, .145), .9, var=.4, vscale=2, bump=.6, bscale=6)
Rv = Mesh('kriver'); Rv.face([(-300, -9, -1.55), (300, -9, -1.55), (300, 7.2, -1.55), (-300, 7.2, -1.55)], water); Rv.obj()
import air
RK = [air.rock_mesh('krk%d' % i, rk, i, 3) for i in range(4)]
for _ in range(120): x = r.uniform(-100, 100); put(r.choice(RK), 'kr', (x, r.choice((r.uniform(-9, -6.5), r.uniform(5.6, 7), r.uniform(-6, 6))), -1.7), r.uniform(0, 6), r.uniform(.3, 1.0))
# laundry between houses, people on the lanes and stairs, children playing on the walkway
for i in range(40):
    ly, d = r.choice(lanes[:9]); x = r.uniform(-60, 60); L = r.uniform(3, 5); z = gz(x, ly)+r.uniform(2.1, 2.4); K.laundry((x, ly+.35, z), (x+L, ly+.35, z))
F = folk(M, 12)
for i in range(18): h = r.choice((-1, 1)); walk(F[i % 12], r.uniform(-48, 48), r.uniform(7.8, 9.7), 2.62, -pi/2*h, N, r.uniform(.9, 1.3), 0, r.uniform(.92, 1.0))
for i in range(7): h = r.choice((-1, 1)); walk(F[(i*5) % 12], r.uniform(-20, 20), 8.0+r.random(), 2.62, -pi/2*h, N, 1.9, 0, .68)
for x0, sg in ((-31, 1), (6, -1), (43, 1)):
    for i in range(4):
        y0 = 14+i*13+r.uniform(0, 5); up = r.random() < .5; o = put(F[(i*3+int(x0)) % 12], 'st', (0, 0, 0), 0 if up else pi)
        for f in range(0, N+13, 12): yy = y0+(.55 if up else -.55)*f/FPS; o.location = (x0+2.6*math.sin(yy*.11)*sg+.3, yy, gz(x0, yy)+.32); o.keyframe_insert('location', frame=f)
        lin(o)
# kites, a common sight above the kampung
for i, (x, y, z) in enumerate(((-18, 60, 66), (24, 74, 78), (4, 88, 88))):
    Q = Mesh('kite'); Q.face([(0, 0, .75), (.55, 0, .1), (0, 0, -.75), (-.55, 0, .1)], K.cl[(1, 3, 2)[i]]); o = put(Q.data(), 'kite', (x, y, z), 0, 1.3); swing(o, N, 1, .35, 2.4, i); swing(o, N, 0, .25, 3.1, i*2)
sky(sc, n=N, drift=.03, strength=.12, dust=1.2, cloud=.85, cc=(8.5, 8.3, 8.0), lo=.44, hi=.74)
camera(sc, [(0, (-30, -13, 3.2)), (.5, (-14, -21, 21)), (1, (8, -26, 50))], [(0, (-10, 24, 9.5)), (.5, (0, 40, 19)), (1, (6, 58, 29))], N, lens=27)
