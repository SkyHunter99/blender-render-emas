# Gedung Sate, morning. modelled by code, proportions measured by eye from openly licensed photos
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'job.json')))
sc = reset(); pi = math.pi

white = mat('stucco', (.80,.775,.72), .82, var=.24, vscale=.9, bump=.18, bscale=14, streak=1)
trimw = mat('trim', (.82,.80,.75), .7, var=.08, bump=.1)
tile = mat('shingle', (.034,.025,.021), .72, var=.5, vscale=.5, color2=(.085,.056,.043), brick=(.34,.30,.035), bump=1.0)
soff = mat('soffit', (.045,.033,.027), .7, var=.3)
stone = mat('andesite', (.16,.145,.125), .88, var=.35, vscale=2.5, bump=.5, bscale=9)
wood = mat('wood', (.17,.070,.032), .5, var=.4, vscale=5)
glass = mat('glass', (.018,.024,.028), .06, spec=.8)
dark = mat('dark', (.012,.011,.010), .9)
iron = mat('iron', (.012,.012,.013), .4, .6)
bronze = mat('bronze', (.36,.46,.42), .45, .5, var=.3)
gold = mat('gold', (.62,.36,.08), .35, .8)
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

# ---------- building ----------
A = Mesh('sate'); front = lambda y0: (lambda u, z, d: (u, y0+d, z))
bays = [13.4+3.65*i for i in range(9)]
def cyl(x, y, z0, z1, r, m=trimw):
    A.box(x-r*1.35, x+r*1.35, y-r*1.35, y+r*1.35, z0, z0+.14, m); A.box(x-r*1.4, x+r*1.4, y-r*1.4, y+r*1.4, z1-.16, z1, m)
    A.tube([(x, y, z0+.14), (x, y, z1-.16)], [r, r*.86], m, 12, False)
for s in (-1, 1):
    a, b = sorted((s*4.2, s*46.5)); xs = [s*x for x in bays]
    ops = [(x, 1.18, .45, 2.45, True) for x in xs]+[(s*7.6, .55, 1.6, 3.2, False), (s*10.4, .55, 1.6, 3.2, False)]
    facade(A, front(0), a, b, .0, 5.45, ops, white, .75, trimw)
    facade(A, front(0), a, b, 5.45, 9.3, [(x, 1.28, 5.95, 7.85, False) for x in xs], white, .55)
    A.box(a, b, -.22, 0, 5.30, 5.52, trimw); A.box(a, b, -.14, 0, 5.18, 5.30, trimw); A.box(a, b, -.16, 0, .0, .45, stone); A.box(a, b, -.16, 0, 8.35, 8.55, trimw)
    # side wall and back
    side = (lambda sx: (lambda u, z, d: (sx-s*d, u, z)))(s*46.5)
    facade(A, side, 0, 26, 0, 5.45, [(2.8+3.4*i, 1.15, .45, 2.45, True) for i in range(7)], white, .7, trimw)
    facade(A, side, 0, 26, 5.45, 9.3, [(2.8+3.4*i, 1.25, 5.95, 7.85, False) for i in range(7)], white, .5)
    A.box(*sorted((s*46.5, s*46.72)), 0, 26, 5.30, 5.52, trimw); A.box(a, b, 25.7, 26, 0, 9.3, white)
    A.box(a, b, 2.6, 2.7, 0, 9.3, dark)
    for x in xs:
        # carved arch door: frame, mullions, dark glass
        A.box(x-1.18, x+1.18, .62, .66, .45, 3.7, glass)
        for dx in (-1.13, -.42, .42, 1.13): A.box(x+dx-.05, x+dx+.05, .52, .64, .45, 3.62 if abs(dx) < 1 else 2.6, wood)
        for zz in (.5, 1.25, 2.35): A.box(x-1.15, x+1.15, .54, .64, zz-.05, zz+.06, wood)
        A.box(x-1.15, x+1.15, .56, .63, .45, 1.2, wood)
        n = 12; A.tube([(x-1.13*math.cos(pi*i/n), .58, 2.42+1.13*math.sin(pi*i/n)) for i in range(n+1)], .06, wood, 5, False)
        # upper window with two slim columns
        for dx in (-1.02, 1.02): cyl(x+dx, .16, 5.95, 7.85, .11)
        A.box(x-.86, x+.86, .46, .50, 5.95, 7.85, glass)
        for dx in (-.82, 0, .82): A.box(x+dx-.045, x+dx+.045, .38, .48, 5.95, 7.85, wood)
        for zz in (6.0, 7.2, 7.8): A.box(x-.84, x+.84, .39, .48, zz-.04, zz+.05, wood)
        A.box(x-1.28, x-.86, .44, .5, 5.95, 7.85, white); A.box(x+.86, x+1.28, .44, .5, 5.95, 7.85, white)
        A.box(x-1.4, x+1.4, -.16, .05, 5.80, 5.95, trimw)
        # low planter railing in the arch
        A.box(x-1.75-.0, x-1.4, -.07, 0, .45, 2.35, trimw); A.box(x+1.4, x+1.75, -.07, 0, .45, 2.35, trimw)
        A.box(x-1.8, x-1.36, -.12, 0, 2.3, 2.46, trimw); A.box(x+1.36, x+1.8, -.12, 0, 2.3, 2.46, trimw)
    for x in [xs[0]-s*1.825]+[x+s*1.825 for x in xs]:
        A.box(x-.40, x+.40, -.12, 0, 5.52, 8.35, white); A.box(x-.46, x+.46, -.17, 0, 7.75, 7.95, trimw); A.box(x-.46, x+.46, -.17, 0, 5.52, 5.8, trimw)
    # brackets under the lower eave
    for i in range(int((46.5-4.2)/.9)):
        x = s*(4.8+.9*i); A.box(x-.07, x+.07, -1.9, 0, 8.72, 8.95, soff)
    hiproof(A, sorted((s*3.0, s*49.4))+[-2.6, 28.4], sorted((s*9.2, s*42.3))+[5.0, 21], 9.05, 12.35, tile, soff)
    # second storey
    a2, b2 = sorted((s*5, s*41.6))
    facade(A, front(4.9), a2, b2, 9, 15.7, [(s*x, 1.32, 12.55, 14.45, False) for x in bays[:8]]+[(s*9.75, 1.32, 12.55, 14.45, False)], white, .5)
    A.box(a2, b2, 4.75, 4.9, 14.75, 14.95, trimw); A.box(a2, b2, 4.72, 4.9, 12.33, 12.53, trimw); A.box(a2, b2, 21, 21.2, 9, 15.7, white); A.box(a2, b2, 5.3, 5.36, 12.4, 14.5, glass)
    side2 = (lambda sx: (lambda u, z, d: (sx-s*d, u, z)))(s*41.6)
    facade(A, side2, 4.9, 21.2, 9, 15.7, [(7.6+3.6*i, 1.3, 12.55, 14.45, False) for i in range(4)], white, .5)
    A.box(*sorted((s*41.1, s*41.0)), 5, 21, 12.4, 14.5, glass)
    for x in [s*q for q in bays[:8]]+[s*9.75]:
        for k in range(4): cyl(x-.79+.527*k, 5.08, 12.55, 14.45, .10)
        A.box(x-1.36, x+1.36, 4.84, 5.3, 14.28, 14.46, white)
    for x in [s*(11.575+3.65*i) for i in range(9)]: A.box(x-.16, x+.16, 4.78, 4.9, 12.5, 14.8, trimw)
    for i in range(int(36/.9)):
        x = s*(6.5+.9*i); A.box(x-.07, x+.07, 3.0, 4.9, 15.1, 15.32, soff)
    hiproof(A, sorted((s*6.2, s*44.3))+[2.3, 23.6], sorted((s*6.9, s*31.5))+[12.6, 13.4], 15.45, 19.3, tile, soff)
    crest(A, s*7.7, s*31.4, 13, 19.32, tile)
    crest(A, s*9.4, s*42, 5.0, 12.36, tile, 1.0, .12)
    # corner piers with caps
    for (x, y, z0, z1, r) in ((s*46.2, .25, 7.0, 8.9, .62), (s*41.3, 5.1, 12.4, 15.0, .55)):
        A.box(x-r, x+r, y-r, y+r, z0, z1, white); A.box(x-r-.12, x+r+.12, y-r-.12, y+r+.12, z1-.35, z1-.12, trimw)
    # tower corner turrets
    x, y = s*7.55, 4.75
    A.tube([(x, y, 16.6), (x, y, 17.0), (x, y, 17.35), (x, y, 17.5), (x, y, 20.4), (x, y, 20.5), (x, y, 20.8), (x, y, 20.9), (x, y, 21.7), (x, y, 21.8), (x, y, 22.1), (x, y, 22.35)],
           [.35, .75, .8, .62, .62, .85, .85, .66, .62, .72, .5, .12], trimw, 20)
# tower shaft
A.box(-7.6, 7.6, 4.6, 20.4, 0, 20.9, white)
for z0, z1, d in ((19.75, 19.95, .12), (20.55, 20.75, .22), (20.75, 20.95, .35)): A.box(-7.6-d, 7.6+d, 4.6-d, 20.4+d, z0, z1, trimw)
for i in range(38): A.box(-7.35+.395*i, -7.35+.395*i+.2, 4.42, 4.6, 20.25, 20.52, trimw)
for i in range(30):   # pierced parapet
    x = -6.75+13.5*i/29; A.tube([(x+.2*math.cos(t*pi/5), 4.55, 21.28+.2*math.sin(t*pi/5)) for t in range(11)], .045, trimw, 5, False)
A.box(-7, 7, 4.45, 4.66, 20.95, 21.06, trimw); A.box(-7, 7, 4.45, 4.66, 21.48, 21.58, trimw)
# lantern storey
lan = lambda sx: (lambda u, z, d: (u, 7.4+d, z))
facade(A, lan(0), -5.1, 5.1, 20.9, 24.6, [(-3.7+1.85*i, .68, 21.7, 23.75, False) for i in range(5)], white, .35)
for s in (-1, 1): facade(A, (lambda sx: (lambda u, z, d: (sx-s*d, u, z)))(s*5.1), 7.4, 17.6, 20.9, 24.6, [(8.8+1.85*i, .68, 21.7, 23.75, False) for i in range(5)], white, .35)
A.box(-5.1, 5.1, 17.3, 17.6, 20.9, 24.6, white); A.box(-4.8, 4.8, 7.72, 17.3, 21, 24.4, glass)
for i in range(6): x = -4.62+1.85*i; cyl(x, 7.28, 21.6, 23.85, .17)
A.box(-5.3, 5.3, 7.15, 7.4, 23.85, 24.1, trimw); A.box(-5.2, 5.2, 7.2, 7.4, 21.35, 21.6, trimw)
cy = 12.5
hiproof(A, (-7.6, 7.6, cy-7.6, cy+7.6), (-4.5, 4.5, cy-4.5, cy+4.5), 24.35, 26.5, tile, soff, .3, .4)
A.box(-4.3, 4.3, cy-4.3, cy+4.3, 26.2, 27.1, soff)
hiproof(A, (-5.5, 5.5, cy-5.5, cy+5.5), (-3.0, 3.0, cy-3.0, cy+3.0), 26.95, 28.55, tile, soff, .28, .4)
A.box(-2.8, 2.8, cy-2.8, cy+2.8, 28.3, 29.0, soff)
hiproof(A, (-3.7, 3.7, cy-3.7, cy+3.7), (-.35, .35, cy-.35, cy+.35), 28.9, 30.5, tile, soff, .25, .4)
A.tube([(0, cy, 30.3), (0, cy, 36.6)], [.09, .025], bronze, 8); A.ball((0, cy, 30.62), .42, bronze, 14, (1, 1, .55))
for i in range(6): A.ball((0, cy, 31.15+.5*i), .30-.026*i, bronze, 14, (1, 1, .72))
# central dark stone window
y = 4.6
A.box(-1.95, 1.95, y-.35, y, 10.0, 15.7, stone); A.box(-1.35, 1.35, y-.42, y-.33, 10.5, 14.4, glass)
for x in (-1.75, -1.35, -.45, .45, 1.35, 1.75): A.box(x-.13, x+.13, y-.62, y-.3, 10.3, 14.6, stone)
A.box(-1.8, 1.8, y-.55, y-.3, 11.5, 11.65, stone)
A.box(-2.35, 2.35, y-.75, y, 14.5, 15.0, stone); A.box(-2.6, 2.6, y-.9, y, 15.0, 15.7, stone); A.box(-2.4, 2.4, y-.75, y, 9.9, 10.3, stone)
for i in range(11): w = 2.25*(1-i/12.5); A.box(-w, w, y-.62+.03*i, y, 15.7+.31*i, 15.7+.31*(i+1)-.05, stone)
for i in range(7): w = 1.95*(1-i/7.5); A.box(-w, w, y-.4, y, 9.9-.3*(i+1), 9.9-.3*i-.04, stone)
A.box(-.32, .32, y-.5, y, 19.0, 19.5, stone)
# portico
facade(A, front(-7), -9.7, 9.7, 0, 5.4, [(0, 2.3, .3, 3.9, False), (-6.6, .55, 1.5, 3.2, False), (6.6, .55, 1.5, 3.2, False)], white, .8)
for s in (-1, 1):
    A.box(*sorted((s*9.4, s*9.7)), -7, 0, 0, 5.4, white); A.box(s*6.6-.6, s*6.6+.6, -6.4, -6.36, 1.5, 3.2, glass)
    for x in (s*9.3, s*3.1): A.box(x-.55, x+.55, -7.25, -7, 0, 4.75, white); A.box(x-.68, x+.68, -7.36, -7, 4.45, 4.75, trimw); A.box(x-.65, x+.65, -7.33, -7, 0, .6, stone)
    for i in range(3): A.box(*sorted((s*(1.2+.42*i), s*(1.45+.42*i))), -7.1, -6.4, .3, 3.9, stone)
A.box(-9.9, 9.9, -7.14, -7, 4.8, 5.0, trimw); A.box(-1.4, 1.4, -5.6, -5.5, .3, 3.6, wood); A.box(-3.4, 3.4, -9.2, -7, 0, .15, stone); A.box(-3.1, 3.1, -8.5, -7, .15, .3, stone)
hiproof(A, (-11.9, 11.9, -9.5, 2), (-4.4, 4.4, -2.4, 4.5), 5.45, 8.1, tile, soff); crest(A, -4.4, 4.4, -2.4, 8.12, tile, .8, .14)
A.obj()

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
for i in range(12):
    for k in range(8):
        def f(u, v): return (.06+2.7*u, -27+.30*u*math.sin(5.5*u+1.1*v), 17.2-1.8*v-.55*u*u+.05*math.sin(9*u))
        G.face([f(i/12, (k+1)/8), f((i+1)/12, (k+1)/8), f((i+1)/12, k/8), f(i/12, k/8)], fr if k < 4 else fw, smooth=True)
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

# ---------- people, traffic, street vendor ----------
skins = [mat('skin%d' % i, c, .55) for i, c in enumerate(((.38, .20, .12), (.30, .15, .085), (.46, .26, .16)))]
hairm = mat('hair', (.012, .010, .009), .45); cloth = [mat('cl%d' % i, c, .85, var=.15, vscale=8) for i, c in enumerate(((.52, .50, .46), (.05, .09, .20), (.32, .05, .05), (.06, .18, .15), (.45, .30, .10), (.10, .10, .11), (.30, .38, .48), (.42, .20, .24)))]
den = mat('denim', (.045, .065, .11), .85); khk = mat('khaki', (.20, .15, .09), .85); blk = mat('trous', (.018, .018, .021), .8)
ppl = []
for i in range(12): ppl.append(person('p%d' % i, cloth[i % 8], (den, khk, blk)[i % 3], skins[i % 3], hairm, 'walk', cloth[(i*3+1) % 8] if i % 3 == 1 else None, cloth[(i+5) % 8] if i % 4 == 0 else None, i*.9))
for i, (x, y, a) in enumerate(((-3.5, -53.2, -1.5), (-2.7, -52.7, -1.5), (4.5, -53.4, 1.6), (11, -66, 0), (11.8, -64.5, .1), (10.4, -59.5, 3.1), (-19, -53, 1.5), (-17.8, -53.4, 1.5), (18.5, -52.6, -1.5), (31, -53, 1.6), (-31, -52.8, -1.6), (2, -40, 0), (-2.4, -30, 3.1), (3, -12, .4), (-12, -11, 1.4), (21, -10.5, -1.5), (22, -10.9, -1.5), (-26, -11, 1.5))):
    put(ppl[i % 12], 'p', (x, y, .14 if y < -70 or -55 < y < -50 else .02), a, R.uniform(.94, 1.03))
chrome = mat('chrome', (.55, .55, .56), .2, 1); seat = mat('seat', (.015, .015, .016), .6); hl = mat('headl', (.9, .88, .8), .1, spec=.8, emit=1.2); tl = mat('taill', (.5, .01, .01), .2)
helm = [mat('helm%d' % i, c, .15, coat=.6) for i, c in enumerate(((.02, .02, .02), (.55, .02, .02), (.6, .6, .6), (.02, .28, .08)))]
bikes = [motorbike('bike%d' % i, mat('bp%d' % i, c, .25, coat=.8), black, chrome, seat, hl, tl) for i, c in enumerate(((.02, .02, .022), (.45, .015, .015), (.55, .55, .55), (.02, .06, .28)))]
rid = [person('r%d' % i, (cloth[5], cloth[1], mat('jkt', (.02, .30, .09), .8), cloth[2])[i], den if i % 2 else blk, skins[i % 3], helm[(3, 0, 3, 2)[i]] if i != 2 else helm[3], 'ride', shoe=blk) for i in range(4)]
def bike(k, r, x, y, h):  # h=1 heads +x
    a = -pi/2*h; put(bikes[k], 'bk', (x, y, 0), a); put(rid[r], 'rd', (x-.18*h, y, 0), a)
bike(0, 0, -8.5, -66.4, -1); bike(1, 2, 3.2, -64.6, -1); bike(2, 1, -14, -59.5, 1); bike(3, 3, 24, -58.3, 1); bike(0, 2, -30, -60.4, 1); bike(1, 1, 33, -66, -1)
cg = mat('carglass', (.012, .016, .018), .05, spec=.9, coat=1)
angk = [van('angkot%d' % i, mat('ang%d' % i, a, .28, coat=.9), mat('str%d' % i, b, .3, coat=.9), cg, black, chrome, hl, tl) for i, (a, b) in enumerate((((.03, .24, .10), (.70, .42, .02)), ((.03, .24, .10), (.03, .10, .42)), ((.42, .42, .43), (.40, .40, .41))))]
put(angk[0], 'v', (-20.5, -58.6, 0), -pi/2); put(angk[1], 'v', (15.5, -66.2, 0), pi/2); put(angk[2], 'v', (42, -59, 0), -pi/2, 1.05); put(angk[2], 'v', (-43, -65.6, 0), pi/2, 1.05)
for x in (-38, -34.5, -20, 29, 38.5): put(R.choice((angk[2], angk[2], angk[0])), 'v', (x, -7.5, 0), 0, 1.03)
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

# ---------- light, camera, render ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
sk = N.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; sk.sun_elevation = math.asin(SUN.z); sk.sun_rotation = (pi/2-math.atan2(SUN.y, SUN.x)) % (2*pi)
sk.altitude = 770; sk.dust_density = 2.2; sk.air_density = 1.1; sk.sun_disc = True; sk.sun_size = math.radians(.9)
# soft high cloud streaks
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 5.5); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 9; nz.inputs['Distortion'].default_value = .1
L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs['Vector'])
rg = N.new('ShaderNodeMapRange'); L.new(nz.outputs[0], rg.inputs[0]); rg.inputs[1].default_value = .50; rg.inputs[2].default_value = .95; rg.inputs[4].default_value = .6
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(rg.outputs[0], mx.inputs['Factor']); L.new(sk.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (7.5, 6.2, 5.0, 1)
L.new(mx.outputs[2], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = J.get('sky', .12)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = J.get('lens', 30); cam.data.clip_end = 40000; cam.location = J.get('cam', [-4.5, -95, 4.2]); tgt = Vector(J.get('aim', [-1.0, 0, 11.0]))
cam.rotation_euler = (tgt-cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 70; cam.data.dof.aperture_fstop = 2.0
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = J.get('scale', 50)
c = sc.cycles; c.device = 'CPU'; c.samples = J.get('samples', 48); c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'
r.image_settings.file_format = 'PNG'
os.makedirs('bandung/out', exist_ok=True)
import time; t = time.time()
r.image_settings.file_format = 'OPEN_EXR'; r.filepath = os.path.abspath('bandung/out/raw.exr'); bpy.ops.render.render(write_still=True); print('RENDER SECONDS', time.time()-t)
im = bpy.data.images['Render Result']; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
for ev in J.get('ev', [0]):
    sc.view_settings.exposure = ev; im.save_render(os.path.abspath('bandung/out/sate_ev%+.1f.png' % ev), scene=sc)
print('POLYS', sum(len(m.polygons) for m in bpy.data.meshes), 'OBJ', len(bpy.data.objects))
