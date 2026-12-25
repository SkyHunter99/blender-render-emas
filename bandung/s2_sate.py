# scene 2: Gedung Sate in the morning, animated
from anim import *
import gedung
N = 216; LOOK = dict(ev=.15); sc = reset(); pi = math.pi
me, gm = gedung.building(); put(me, 'sate'); globals().update(gm)
asph = mat('asphalt', (.060,.058,.056), .72, color2=(.034,.033,.034), vscale=.22, bump=.35, bscale=60, wet=(.16, .22))
paint = mat('roadpaint', (.62,.61,.57), .6, var=.45, vscale=3.5)
pave = mat('paving', (.24,.225,.20), .72, var=.3, vscale=.5, color2=(.30,.28,.25), brick=(.6,.6,.012), bump=.5, wet=(.3, .30))
pavd = mat('drive', (.20,.19,.175), .7, var=.3, vscale=.4, color2=(.24,.225,.205), brick=(.4,.2,.01), bump=.6)
black = mat('black', (.012,.012,.013), .5); kerbw = mat('kerbw', (.62,.61,.58), .7, var=.3, vscale=4)
soil = mat('soil', (.05,.085,.02), .95, var=.5, vscale=.6)
g1 = mat('grass1', (.085,.19,.028), .6, trans=.35, rand=.15); g2 = mat('grass2', (.13,.23,.045), .6, trans=.35); g3 = mat('grass3', (.20,.22,.07), .7, trans=.3)
bark = mat('bark', (.16,.125,.095), .92, var=.45, vscale=3, bump=.9, bscale=12)
lf1 = mat('leaf1', (.055,.125,.022), .5, trans=.35, rand=.25); lf2 = mat('leaf2', (.085,.155,.03), .5, trans=.35, rand=.25)
pl = mat('palmleaf', (.060,.125,.028), .42, trans=.25, rand=.2); pdry = mat('palmdry', (.26,.17,.075), .8, trans=.2)
red = mat('redleaf', (.36,.022,.030), .5, trans=.35); yel = mat('yelleaf', (.62,.42,.035), .5, trans=.35); hed = mat('hedge', (.05,.13,.022), .5, trans=.3)
fr = mat('flagred', (.62,.018,.018), .7, trans=.3); fw = mat('flagwhite', (.8,.8,.78), .7, trans=.3)
lampg = mat('lampglass', (.85,.82,.72), .3)

# ---------- ground ----------
G = Mesh('ground')
def slab(x0, x1, y0, y1, z, m): G.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
slab(-4000, 4000, -400, 9000, -.06, soil)
slab(-200, 200, -70, -55, 0, asph); slab(-200, 200, -110, -70, .14, pave); slab(-200, 200, -55, -51, .14, pave)
slab(-60, 60, -14, 0, .03, pavd); slab(-6, 6, -51, -14, .035, pavd)
for x0, x1 in ((-60, -6), (6, 60)): slab(x0, x1, -50, -14, .02, soil)
for x in range(-120, 120, 6): slab(x, x+3, -62.57, -62.43, .006, paint)
for y in (-69.6, -55.5): slab(-200, 200, y, y+.12, .006, paint)
for i in range(14): slab(-3.4+0, 3.4, -69.2+i*.98, -69.2+i*.98+.5, .007, paint) if False else slab(9+i*.0, 13, -69.2+i*.98, -69.2+i*.98+.5, .007, paint)
for y0, y1 in ((-70.0, -69.8), (-55.2, -55.0)):
    for i in range(400): G.box(-100+i*.5, -100+i*.5+.5, y0, y1, 0, .17, kerbw if i % 2 else black)
# fence
for s in (-1, 1):
    for i in range(12):
        x = s*(7.4+4.6*i); G.box(x-.42, x+.42, -50.92, -50.08, .14, 2.1, white); G.box(x-.52, x+.52, -51.02, -49.98, 1.95, 2.12, trimw)
        G.face([(x-.5, -51, 2.12), (x+.5, -51, 2.12), (x, -50.5, 2.5)], trimw); G.face([(x+.5, -51, 2.12), (x+.5, -50, 2.12), (x, -50.5, 2.5)], trimw); G.face([(x-.5, -50, 2.12), (x-.5, -51, 2.12), (x, -50.5, 2.5)], trimw)
        a, b = sorted((x+s*.42, x+s*4.18)); G.box(a, b, -50.65, -50.35, .14, .62, white)
        for z in (.72, 1.72): G.box(a, b, -50.52, -50.48, z, z+.05, iron)
        for k in range(24): xx = a+(k+.5)*(b-a)/24; G.box(xx-.012, xx+.012, -50.512, -50.488, .62, 1.9, iron)
# flag pole
G.tube([(0, -27, 0), (0, -27, 17.5)], [.09, .05], trimw, 12); G.ball((0, -27, 17.6), .13, gold, 10); G.tube([(0, -27, 0), (0, -27, .5)], [1.2, 1.1], stone, 24)
FL = Mesh('flag'); FQ = []
def fpos(u, v, t): return (.06+2.7*u, -27+(.10+.24*u)*math.sin(5.5*u+1.1*v-5.2*t)*min(1, u*4), 17.2-1.8*v-.42*u*u+.05*math.sin(9*u-6*t))
for i in range(16):
    for k in range(8):
        FQ += [(i/16, (k+1)/8), ((i+1)/16, (k+1)/8), ((i+1)/16, k/8), (i/16, k/8)]; FL.face([fpos(u, v, 0) for u, v in FQ[-4:]], fr if k < 4 else fw, smooth=True)
flag = FL.obj()
def tick(f):
    flag.data.vertices.foreach_set('co', [c for u, v in FQ for c in fpos(u, v, f/FPS)]); flag.data.update()
# lamps
def lamp(x, y):
    G.tube([(x, y, 0), (x, y, .5), (x, y, .55), (x, y, 3.5)], [.16, .13, .075, .06], trimw, 12); G.box(x-.75, x+.75, y-.02, y+.02, 3.2, 3.32, gold)
    for dx, z in ((-.75, 3.35), (0, 3.75), (.75, 3.35)):
        G.tube([(x+dx, y, z-.1), (x+dx, y, z), (x+dx, y, z+.38)], [.05, .11, .19], lampg, 6); G.tube([(x+dx, y, z+.38), (x+dx, y, z+.5), (x+dx, y, z+.66)], [.23, .1, .015], trimw, 6)
for x in (-40, -27, -15, 15, 27, 40): lamp(x, -16.5)
for x in (-7.2, 7.2): lamp(x, -34); lamp(x, -44)
G.obj()

# ---------- planting ----------
gr = [tuft('tuft%d' % i, [g1, g1, g2, g2, g3], 2600, 2.0, .085, .008, i) for i in range(3)]
for x0, x1 in ((-60, -6), (6, 60)):
    for i in range(int((x1-x0)/1.8)):
        for j in range(20): put(R.choice(gr), 'g', (x0+.9+i*1.8, -49+j*1.8, .02), R.randrange(4)*pi/2)
beds = {k: [bush(k+str(i), m, 2600, 2.1, 1.3, .55, .10, i) for i in range(2)] for k, m in (('red', [red, red, red, hed]), ('yel', [yel, yel, hed]), ('hed', [hed]))}
for s in (-1, 1):
    for i in range(24):
        x = s*(9+2.05*i)
        put(R.choice(beds['red']), 'b', (x, -48.6, 0), 0); put(R.choice(beds['yel']), 'b', (x, -47.2, 0), 0, (1, 1, .7)); put(R.choice(beds['hed']), 'b', (x, -15.2, 0), 0)
    for i in range(15): put(R.choice(beds['red']), 'b', (s*7.4, -46+i*2.05, 0), pi/2, (1, .9, .8))
palms = [palm('palm%d' % i, bark, pl, pdry, h, seed=i, L=l, trunk=t) for i, (h, l, t) in enumerate(((6.0, 5.0, .42), (7.0, 4.8, .40), (13.5, 3.6, .24), (4.2, 3.6, .22)))]
for m, x, y in ((0, -21, -28), (1, 22, -28), (2, -34, -38), (2, 37, -36), (3, -13, -20), (3, 13.5, -20), (3, -30, -19), (3, 31, -19), (3, -40, -24), (3, 43, -26)): put(palms[m], 'palm', (x, y, 0), R.uniform(0, 6))
trees = [tree('tree%d' % i, bark, (lf1, lf2, lf1)[i], h, seed=i+4, spread=s, lsize=.19, leaves=52000) for i, (h, s) in enumerate(((17, 9), (15, 8), (20, 10)))]
for x, y, k in ((-54, -30, 0), (-60, -12, 2), (-57, 6, 1), (56, -31, 1), (61, -12, 0), (58, 8, 2), (-47, -57.5+4.5, 1), (52, -53, 0), (-68, -40, 2), (70, -40, 2)): put(trees[k], 't', (x, y, 0), R.uniform(0, 6), R.uniform(.85, 1.1))
for i in range(90): put(R.choice(trees), 't', (R.uniform(-240, 240), R.uniform(42, 260), 0), R.uniform(0, 6), R.uniform(.7, 1.15))
for s in (-1, 1):
    for i in range(22): put(R.choice(trees), 't', (s*R.uniform(72, 190), R.uniform(-50, 40), 0), R.uniform(0, 6), R.uniform(.7, 1.1))
    for i in range(5): put(trees[i % 3], 't', (s*(78+13*i), -53, 0), i, .8)
near = [tree('near%d' % i, bark, lf1, h, seed=20+i, spread=s, lsize=.12, leaves=110000) for i, (h, s) in enumerate(((16, 8), (18, 9)))]
put(near[0], 't', (-18.6, -74.5, 0), 1.1, 1); put(near[1], 't', (15.2, -74, 0), 2.6, 1); put(near[1], 't', (-33, -78, 0), 4, 1); put(near[0], 't', (29, -76, 0), 5, 1)
lfm = Mesh('fallen'); 
for i in range(1500):
    x, y = R.uniform(-40, 40), R.uniform(-80, -52); a = R.uniform(0, 6.28); s = R.uniform(.04, .09); z = .015 if -70 < y < -55 else .155
    u = Vector((math.cos(a), math.sin(a), .25))*s; w = Vector((-math.sin(a), math.cos(a), .15))*s*.5; c = Vector((x, y, z)); lfm.face([c-u, c+w, c+u, c-w], R.choice([pdry, yel, g3]))
lfm.obj()

# ---------- people and traffic, all moving ----------
M = lib(); F = folk(M, 12); bikes, rid, angk = traffic(M); skins, hairm, cloth, blk, den, khk, black = M['skins'], M['hair'], M['cloth'], M['pants'][2], M['pants'][0], M['pants'][1], M['black']
for i, (x, y, a) in enumerate(((-9, -53.2, -1.571), (-8.1, -52.6, -1.571), (9.5, -53.4, 1.571), (11, -68.5, 0), (11.8, -69.5, 0), (10.4, -56.5, 3.142), (-23, -53, 1.571), (-21.8, -53.4, 1.571), (22.5, -52.6, 1.571), (31, -53, 1.571), (-33, -52.8, -1.571),
        (2, -42, 0), (-2.4, -28, 3.142), (3, -14, .4), (-14, -11, -1.571), (24, -10.5, 1.571), (25, -10.9, 1.571), (-26, -11, 1.571), (-4, -73, -1.571), (6.5, -72.4, 1.571))):
    walk(F[i % 12], x, y, .14 if y < -70 or -55 < y < -50 else .02, a, N, R.uniform(1.05, 1.3), 0, R.uniform(.94, 1.03))
def bike(k, r, x, y, h, v):
    a = -pi/2*h
    for o in (put(bikes[k], 'bk', (x, y, 0), a), put(rid[r], 'rd', (x-.18*h, y, 0), a)): move(o, (v*h, 0, 0), N)
bike(0, 0, 14, -66.4, -1, 7.5); bike(1, 2, 31, -64.6, -1, 8.2); bike(2, 1, -20, -59.5, 1, 7.2); bike(3, 3, -44, -58.3, 1, 8); bike(0, 2, -62, -60.4, 1, 7.6); bike(1, 1, 55, -66, -1, 7.2); bike(3, 0, 78, -65, -1, 8); bike(2, 3, -84, -59, 1, 7.8)
for k, x, y, h, v, z in ((0, -33, -58.6, 1, 6.2, 1), (1, 44, -66.2, -1, 6.6, 1), (3, -66, -59, 1, 7, 1.05), (4, 70, -65.6, -1, 7, 1.05), (2, -8, -58.9, 1, 7.0, 1.05), (0, 100, -66, -1, 6.5, 1)):
    move(put(angk[k], 'v', (x, y, 0), -pi/2*h, z), (v*h, 0, 0), N)
for x in (-38, -34.5, -20, 29, 38.5): put(R.choice((angk[2], angk[3], angk[0])), 'v', (x, -7.5, 0), 0, 1.03)
# gerobak
K = Mesh('gerobak'); cp = mat('cartpaint', (.05, .22, .30), .45, var=.35, vscale=3); cr = mat('cartred', (.50, .05, .03), .5, var=.3, vscale=3); alu = mat('alu', (.6, .6, .6), .35, .9); food = mat('food', (.62, .40, .16), .6, var=.4, vscale=12)
K.box(-.95, .95, -.4, .4, .55, 1.05, cp); K.box(-.98, .98, -.43, .43, 1.03, 1.09, alu); K.box(-.97, .97, -.415, -.405, .72, .88, kerbw)
for x in (-.9, .9):
    for yy in (-.36, .36): K.box(x-.025, x+.025, yy-.025, yy+.025, 1.09, 2.0, wood)
K.box(-.9, .15, -.36, .30, 1.09, 1.12, wood); K.box(-.9, .15, -.365, -.36, 1.1, 1.62, mat('case', (.5, .55, .55), .05, spec=.9)) if False else None
for x in (-.9, .15): K.box(x-.012, x+.012, -.36, .30, 1.1, 1.62, alu)
K.box(-.9, .15, -.36, .30, 1.60, 1.63, alu); K.box(-.9, .15, -.36, .30, 1.34, 1.355, alu)
for i in range(16): K.ball((-.80+.12*(i % 8), -.2+.22*(i//8), 1.40), .055, food, 8, (1, 1, .7)); K.ball((-.80+.12*(i % 8), -.2+.22*(i//8), 1.16), .055, food, 8, (1, 1, .7))
K.tube([(.55, 0, 1.09), (.55, 0, 1.42)], .19, alu, 20); K.tube([(.55, 0, 1.42), (.55, 0, 1.47)], [.2, .05], alu, 20)
K.box(-1.15, 1.15, -.62, .55, 1.98, 2.03, cr); K.box(-1.15, 1.15, -.64, -.62, 1.80, 2.04, cr)
for i in range(24): K.box(-1.15+i*.096, -1.15+i*.096+.09, -.655, -.64, 1.70, 1.82, cr if i % 2 else kerbw)
for x in (-.55, .55): K.tube([(x+.27*math.cos(a*pi/12), .46, .29+.27*math.sin(a*pi/12)) for a in range(25)], .03, black, 7, False); K.tube([(x+.27*math.cos(a*pi/12), -.46, .29+.27*math.sin(a*pi/12)) for a in range(25)], .03, black, 7, False)
K.box(-.6, .6, -.44, .44, .27, .31, iron); K.box(.95, 1.45, -.33, -.28, .92, .97, wood); K.box(.95, 1.45, .28, .33, .92, .97, wood)
put(K.data(), 'cart', (-13.6, -72.2, .14), .12)
put(person('serve', cloth[0], khk, skins[1], hairm, 'serve'), 'p', (-13.4, -71.2, .14), pi); put(person('buy', cloth[3], den, skins[0], hairm, 'serve', cloth[7]), 'p', (-14.0, -73.4, .14), .1)
stool = Mesh('stool'); stool.tube([(0, 0, 0), (0, 0, .42), (0, 0, .45)], [.17, .14, .15], mat('plred', (.55, .03, .03), .4), 14)
for x, y in ((-15.8, -72.6), (-16.4, -72.0)): put(stool.data(), 's', (x, y, .14))
tx = bpy.data.curves.new('t', 'FONT'); tx.body = 'KUPAT TAHU'; tx.size = .24; tx.align_x = 'CENTER'; tx.extrude = .004; tx.materials.append(kerbw)
o = bpy.data.objects.new('t', tx); sc.collection.objects.link(o); o.rotation_euler = (pi/2, 0, .12); o.location = (-13.6+.655*math.sin(.12), -72.2-.655*math.cos(.12), .14+1.855)

# ---------- city and mountains behind ----------
hs = []
for i in range(6):
    H = Mesh('h%d' % i); w, d, h = R.uniform(8, 13), R.uniform(8, 13), R.choice((3.6, 6.8, 7)); H.box(-w/2, w/2, -d/2, d/2, 0, h, mat('hw%d' % i, R.choice(((.6, .56, .48), (.55, .42, .30), (.42, .50, .52), (.62, .60, .56))), .85, var=.3, streak=1))
    hiproof(H, (-w/2-.7, w/2+.7, -d/2-.7, d/2+.7), (-w/2+3, w/2-3, -.1, .1), h, h+2.6, mat('hr%d' % i, R.choice(((.28, .10, .055), (.20, .085, .05), (.12, .07, .05))), .85, var=.4), soff); hs.append(H.data())
for i in range(1300):
    y = 60+3200*R.random()**1.5; put(R.choice(hs), 'h', (R.uniform(-1, 1)*(160+y*.95), y, 0), R.choice((0, pi/2))+R.gauss(0, .1), R.uniform(.9, 1.3))
tw = Mesh('tower'); tw.box(-14, 14, -9, 9, 0, 58, mat('tw', (.50, .48, .45), .8, var=.2))
for k in range(16): tw.box(-14.06, 14.06, -9.06, 9.06, 4+3.4*k, 5.7+3.4*k, glass)
for x, y, s in ((-420, 900, 1), (380, 1100, 1.2), (640, 1500, 1.3), (-800, 1700, 1.1)): put(tw.data(), 'tw', (x, y, 0), .3, s)
from mathutils import noise
mm = mat('mount', (.050, .080, .035), .95, var=.4, vscale=.004)
for y0, amp, sd, sc0 in ((9500, 620, 3.1, 1/2600), (14500, 1150, 8.7, 1/4200)):
    T = Mesh('mt'); nx, ny = 160, 24; P = {}
    for i in range(nx+1):
        for j in range(ny+1):
            x, y = -16000+32000*i/nx, y0+4200*j/ny; e = math.sin(pi*min(1, j/ny*1.0))**.8
            n = noise.fractal(Vector((x*sc0+sd, y*sc0, sd)), 1.0, 2.1, 7)
            P[i, j] = (x, y, max(0, amp*e*(.62+.75*n))-5)
    for i in range(nx):
        for j in range(ny): T.face([P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]], mm, smooth=True)
    T.obj(True)

# ---------- light and camera ----------
sky(sc, drift=.05, n=N)
camera(sc, [(0, (-7.5, -101, 2.9)), (.55, (-2.5, -91, 5.0)), (1, (1.5, -74, 14.5))], [(0, (-1.5, 0, 9.5)), (.55, (-.5, 0, 12.0)), (1, (0, 6, 20.0))], N, lens=30, focus=80, fstop=4)
