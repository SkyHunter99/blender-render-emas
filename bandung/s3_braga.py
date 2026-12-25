# scene 3: Jalan Braga. colonial and art deco fronts, andesite setts, morning. camera walks the street (+y)
from anim import *
N = 216; LOOK = dict(ev=.45); sc = reset(); pi = math.pi
kit.SUN = Vector((-.62, .60, .52)).normalized(); FOG.update(dist=260, height=22, warm=(1.0, .80, .58), cool=(.62, .70, .80), strength=.85)
M = lib(); black, glass, wood, iron, white = M['black'], M['glass'], M['wood'], M['iron'], M['white']; r = random.Random(23)
sett = mat('sett', (.135, .13, .125), .62, var=.35, vscale=.35, color2=(.095, .092, .09), brick=(.34, .17, .014), bump=.9, wet=(.22, .24))
pave = mat('pave', (.27, .165, .12), .7, var=.3, vscale=.6, color2=(.33, .22, .165), brick=(.4, .4, .012), bump=.5, wet=(.3, .34))
kerb = mat('kerb', (.30, .295, .28), .8, var=.35, vscale=3); stone = mat('astone', (.17, .155, .14), .9, var=.4, vscale=2, bump=.7, bscale=7, brick=(.5, .28, .02))
cols = [(.80, .775, .71), (.74, .69, .58), (.78, .77, .74), (.66, .60, .46), (.70, .72, .68), (.76, .66, .52), (.82, .80, .76), (.58, .63, .60)]
W = [mat('wall%d' % i, c, .85, var=.26, vscale=.9, bump=.2, bscale=14, streak=1) for i, c in enumerate(cols)]
tr = mat('trim', (.83, .81, .76), .7, var=.12); shut = [mat('sh%d' % i, c, .5, var=.2, vscale=3) for i, c in enumerate(((.05, .16, .11), (.16, .065, .03), (.05, .10, .16), (.20, .03, .025)))]
tile = mat('tile', (.26, .095, .05), .85, var=.5, vscale=.5, brick=(.24, .30, .03), bump=1); soff = mat('soffit', (.22, .17, .13), .8); flat = mat('flat', (.22, .215, .205), .9, var=.4)
canv = [mat('cv%d' % i, c, .8, var=.15, trans=.25) for i, c in enumerate(((.30, .03, .03), (.05, .20, .12), (.62, .55, .40), (.06, .10, .22), (.55, .30, .06)))]
inn = mat('inside', (1.0, .62, .30), .7, emit=.75); bulb = mat('bulb', (1.0, .74, .42), .4, emit=7); bulb.cycles.emission_sampling = 'NONE'; inn.cycles.emission_sampling = 'NONE'
lf = [mat('lf%d' % i, c, .5, trans=.35, rand=.2) for i, c in enumerate(((.05, .12, .022), (.08, .16, .03)))]; bark = mat('bark', (.17, .135, .10), .92, var=.45, vscale=3, bump=.9, bscale=12); pot = mat('pot', (.34, .14, .07), .85, var=.3, vscale=4)
sign = [mat('sg%d' % i, c, .45) for i, c in enumerate(((.05, .13, .09), (.24, .03, .03), (.04, .06, .13), (.12, .07, .04)))]; cream = mat('cream', (.86, .78, .58), .5); gold = mat('gold', (.62, .40, .12), .35, .7)

HW = 3.9; SW = 3.3   # half carriageway, pavement width
def text(s, size, loc, rz, m, ex=.012):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = ex; c.materials.append(m); c.space_character = 1.12
    o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); o.rotation_euler = (pi/2, 0, rz); o.location = loc; return o

def building(sd, y0, w, style, wm, h1=4.3, h2=8.6, name=''):
    """sd=-1 left, +1 right. front plane at x = sd*(HW+SW). local u runs along +y"""
    X = sd*(HW+SW); A = Mesh('b'); P = lambda u, z, d: (X+sd*d, y0+u, z); sh = r.choice(shut)
    def bx(u0, u1, d0, d1, z0, z1, m): x0, x1 = sorted((X+sd*d0, X+sd*d1)); A.box(x0, x1, y0+u0, y0+u1, z0, z1, m)
    A.box(*sorted((X+sd*.55, X+sd*13)), y0+.02, y0+w-.02, 0, h2-.05, wm)
    n = max(2, round(w/3.6)); bay = w/n; cx = [bay*(i+.5) for i in range(n)]
    # ground floor: shop windows and doors
    door = r.randrange(n); arch = style == 'arch'
    facade(A, P, 0, w, 0, h1, [(c, bay*.36, .05 if i == door else .55, 2.35 if arch else 3.05, arch) for i, c in enumerate(cx)], wm, .55, tr if arch else None)
    bx(0, w, -.06, 0, 0, .5, stone)
    for i, c in enumerate(cx):
        g = bay*.36; top = 2.35+g if arch else 3.05; b = .05 if i == door else .55
        lit = r.random() < .6
        bx(c-g, c+g, .50, .54, b, top, inn if lit else glass)
        if lit: bx(c-g, c+g, .44, .455, b, top, mat('pane', (.03, .03, .03), .05, spec=.9) if False else glass) if r.random() < .0 else None
        for k in range(5 if i != door else 3): 
            u = c-g+2*g*k/(4 if i != door else 2); bx(u-.035, u+.035, .34, .47, b, top if not arch else 2.35+math.sqrt(max(0, g*g-(u-c)**2)), sh)
        for z in (b+.04, 2.35, top-.05 if not arch else 2.35): bx(c-g, c+g, .34, .46, z-.05, z+.05, sh)
        if i == door: bx(c-g, c+g, .36, .42, b, 1.0, sh)
        else:
            for q in range(5): A.ball((X+sd*(.62), y0+c-g+.3+q*(2*g-.6)/4, b+.45+r.uniform(0, .5)), r.uniform(.12, .24), r.choice(canv), 8, (.6, 1, 1.4))
    # upper floors
    fl = 1 if h2 < 9.5 else 2; fh = (h2-h1)/fl
    for f in range(fl):
        z0 = h1+fh*f; z1 = z0+fh
        if style == 'deco':
            facade(A, P, 0, w, z0, z1, [(c, bay*.30, z0+1.0, z0+fh-1.05, False) for c in cx], wm, .4)
            for c in cx:
                bx(c-bay*.30, c+bay*.30, .32, .35, z0+1.0, z0+fh-1.05, glass)
                for k in range(4): u = c-bay*.30+bay*.60*k/3; bx(u-.03, u+.03, .26, .34, z0+1.0, z0+fh-1.05, tr)
                for z in (z0+1.04, z0+1.75, z0+fh-1.1): bx(c-bay*.30, c+bay*.30, .26, .34, z-.03, z+.03, tr)
            for q in (.72, .86, 1.0): bx(-.0, w, -.10-.05*(q == .86), 0, z0+q-.045, z0+q+.045, tr)     # speed lines
            bx(0, w, -.62, 0, z0+fh-.98, z0+fh-.86, tr)
        elif style == 'pilaster':
            facade(A, P, 0, w, z0, z1, [(c, bay*.24, z0+.8, z0+fh-.95, False) for c in cx], wm, .45)
            for c in cx:
                bx(c-bay*.24, c+bay*.24, .36, .39, z0+.8, z0+fh-.95, glass); bx(c-.04, c+.04, .28, .38, z0+.8, z0+fh-.95, sh); bx(c-bay*.24, c+bay*.24, .28, .38, z0+fh-1.75, z0+fh-1.67, sh); bx(c-bay*.28, c+bay*.28, -.14, .02, z0+.66, z0+.8, tr)
            for i in range(n+1): u = min(max(bay*i, .28), w-.28); bx(u-.26, u+.26, -.20, 0, z0, z1, tr if i % 2 else wm); bx(u-.33, u+.33, -.26, 0, z1-.35, z1-.12, tr)
        else:
            facade(A, P, 0, w, z0, z1, [(c, bay*.22, z0+.55, z0+fh-1.35, arch) for c in cx], wm, .4, tr if arch else None)
            for c in cx:
                g = bay*.22; bx(c-g, c+g, .30, .34, z0+.55, z0+fh-1.35+(g if arch else 0), glass); bx(c-.03, c+.03, .24, .33, z0+.55, z0+fh-1.35+(g if arch else 0), sh)
                for s in (-1, 1):   # louvred shutters
                    u0, u1 = sorted((c+s*g*1.05, c+s*g*2.0)); bx(u0, u1, -.09, -.03, z0+.55, z0+fh-1.35, sh)
                    for k in range(14): z = z0+.62+k*(fh-2.05)/14; bx(u0+.05, u1-.05, -.115, -.085, z, z+.045, sh)
                if r.random() < .5:   # small balcony
                    bx(c-g*1.6, c+g*1.6, -.75, 0, z0+.38, z0+.5, tr)
                    for k in range(15): u = c-g*1.6+3.2*g*k/14; bx(u-.012, u+.012, -.73, -.706, z0+.5, z0+1.35, iron)
                    bx(c-g*1.6, c+g*1.6, -.75, -.69, z0+1.33, z0+1.38, iron)
                    for q in range(5): p = (X-sd*.55, y0+c-g*1.3+q*g*.62, z0+.62); A.ball(p, .12, pot, 7)
    # top
    bx(-.05, w+.05, -.34, 0, h2-.28, h2-.10, tr); bx(-.05, w+.05, -.22, 0, h2-.42, h2-.28, tr)
    if style == 'deco':
        c = w/2; bx(0, w, 0, .3, h2, h2+.9, wm)
        for k, (a, z) in enumerate(((.30, 1.6), (.20, 2.3), (.10, 3.1))): bx(c-w*a, c+w*a, -.05-.06*k, .35, h2, h2+z, wm); bx(c-w*a-.05, c+w*a+.05, -.10-.06*k, .38, h2+z, h2+z+.12, tr)
        for k in range(3): u = c-.5+.5*k; bx(u-.09, u+.09, -.34, 0, h1+.9, h2+2.9-.5*abs(k-1), tr)
    elif style == 'gable':
        c = w/2; steps = 7
        for k in range(steps): a = w*.46*(1-k/steps); bx(c-a, c+a, -.04, .4, h2+k*.62, h2+(k+1)*.62, wm); bx(c-a-.06, c+a+.06, -.12, .44, h2+(k+1)*.62-.1, h2+(k+1)*.62, tr)
        A.tube([(X-sd*.05, y0+c, h2+1.6), (X-sd*.12, y0+c, h2+1.6)], .55, tr, 24)
    elif style == 'arch':
        x0, x1 = sorted((X-sd*.9, X+sd*13)); hiproof(A, (x0, x1, y0-.05, y0+w+.05), (*sorted((X+sd*4, X+sd*8)), y0+w*.45, y0+w*.55), h2, h2+3.4, tile, soff, .22, .2)
    else:
        bx(0, w, 0, .3, h2, h2+1.0, wm)
        for i in range(n+1): u = min(max(bay*i, .28), w-.28); bx(u-.3, u+.3, -.12, .4, h2, h2+1.35, tr); A.ball((X+sd*.12, y0+u, h2+1.58), .22, tr, 10)
        for k in range(int(w/.42)): bx(.1+k*.42, .24+k*.42, .02, .2, h2+.12, h2+.86, tr)
        bx(0, w, -.04, .34, h2+.86, h2+1.0, tr)
    bx(.3, w-.3, 1, 12, h2+.02, h2+.06, flat)
    # awning or steel canopy
    k = r.random()
    if k < .62:
        cv, c2 = r.choice(canv), cream; m = int(w/.42)
        for i in range(m):
            a, b = .15+i*(w-.3)/m, .15+(i+1)*(w-.3)/m; mt = cv if i % 2 else c2; q = lambda u, d, z: (X-sd*d, y0+u, z)
            A.face([q(a, 0, 3.75), q(b, 0, 3.75), q(b, 1.75, 3.0), q(a, 1.75, 3.0)], mt); A.face([q(a, 1.75, 3.0), q(b, 1.75, 3.0), q(b, 1.76, 2.74), q((a+b)/2, 1.76, 2.66), q(a, 1.76, 2.74)], mt)
        for u in (.2, w/2, w-.2): A.tube([(X, y0+u, 2.9), (X-sd*1.7, y0+u, 2.98)], .02, iron, 5)
    else:
        bx(0, w, -2.0, 0, 3.55, 3.68, shut[0]); bx(0, w, -2.04, -1.96, 3.42, 3.74, tr)
        for i in range(n+1): u = min(max(bay*i, .1), w-.1); A.tube([(X, y0+u, 5.0), (X-sd*1.9, y0+u, 3.7)], .022, iron, 5)
    # sign
    if name:
        sg = r.choice(sign); z = 4.08; u0, u1 = w*.5-len(name)*.17-.35, w*.5+len(name)*.17+.35; bx(u0, u1, -.12, 0, z-.32, z+.32, sg); bx(u0-.03, u1+.03, -.10, 0, z-.36, z+.36, gold)
        text(name, .42, (X-sd*.135, y0+w*.5, z), -pi/2 if sd > 0 else pi/2, cream)
        if r.random() < .8:     # hanging sign seen along the street
            u = w*.88; A.tube([(X, y0+u, 5.5), (X-sd*1.25, y0+u, 5.5)], .025, iron, 6); A.box(*sorted((X-sd*.25, X-sd*1.2)), y0+u-.035, y0+u+.035, 4.62, 5.4, sg)
            t = text(name.split()[-1], min(.26, 1.35/max(4, len(name.split()[-1]))), (X-sd*.725, y0+u-.045, 5.0), 0, cream)
    # drain pipe, wall lamps, air conditioner
    A.tube([(X-sd*.08, y0+.12, .3), (X-sd*.08, y0+.12, h2-.4)], .05, r.choice((tr, iron)), 7)
    for i in range(n+1):
        if r.random() < .5: u = min(max(bay*i, .4), w-.4); A.tube([(X, y0+u, 2.62), (X-sd*.22, y0+u, 2.70)], .02, iron, 5); A.tube([(X-sd*.24, y0+u, 2.44), (X-sd*.24, y0+u, 2.72)], [.05, .10], bulb, 8)
    if r.random() < .5: u = r.uniform(1, w-1); bx(u-.4, u+.4, -.32, 0, h1+.5, h1+1.05, tr); A.tube([(X-sd*.325, y0+u-.12, h1+.77), (X-sd*.335, y0+u-.12, h1+.77)], .21, black, 14)
    A.obj()

names = ['KOPI TJIKAPOENDOENG', 'TOKO LUKISAN', 'ROTI & KUE', 'BATIK PRIANGAN', 'TOKO BUKU', 'GALERI SENI', 'ES KRIM LAWAS', 'WARUNG KOPI', 'KERAJINAN SUNDA', 'STUDIO FOTO', 'TOKO JAM', 'RUMAH MAKAN', 'SUVENIR', 'KEDAI TEH', 'ANGKLUNG', 'KAIN & BENANG']; r.shuffle(names)
k = 0
for sd in (-1, 1):
    y = -14.0 if sd < 0 else -10.0; st = ['deco', 'shutter', 'pilaster', 'gable', 'arch', 'deco', 'pilaster', 'shutter', 'gable', 'arch', 'deco', 'pilaster', 'shutter', 'deco', 'arch', 'gable', 'pilaster', 'deco']; i = 0 if sd < 0 else 2
    while y < 168:
        w = r.uniform(9.5, 16); h2 = r.choice((8.2, 8.6, 9.2, 11.6, 12.2)); building(sd, y, w, st[i % len(st)], W[(i*3+(sd > 0)) % 8], r.uniform(4.2, 4.6), h2, names[k % len(names)] if y < 110 else ''); k += 1; i += 1; y += w+(0 if r.random() < .8 else .06)
# taller city beyond the vanishing point, with trees
B = Mesh('far'); B.box(-26, -9, 178, 200, 0, 34, W[2]); B.box(6, 22, 190, 214, 0, 26, W[4])
for f in range(9):
    for a in range(5): B.box(-25+a*3.3, -23+a*3.3, 177.9, 178, 2+3.6*f, 4+3.6*f, glass)
B.obj()
# ground
G = Mesh('g'); sl = lambda x0, x1, y0, y1, z, m: G.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
sl(-HW, HW, -40, 400, 0, sett)
for s in (-1, 1):
    a, b = sorted((s*(HW+.28), s*(HW+SW+.6))); sl(a, b, -40, 400, .15, pave)
    for i in range(330): G.box(*sorted((s*HW, s*(HW+.28))), -20+i*.8, -20+i*.8+.785, 0, .155, kerb)
    G.box(*sorted((s*(HW-.32), s*HW)), -40, 400, -.02, .004, iron) if False else None
    for i in range(9): y = -4+i*18.0; G.box(*sorted((s*(HW-.5), s*(HW-.05))), y, y+.7, 0, .006, iron)
G.obj()
# Braga lamp posts: black fluted post, square lantern
def lantern(x, y):
    L = Mesh('lamp'); L.tube([(0, 0, 0), (0, 0, .3), (0, 0, .35), (0, 0, .95), (0, 0, 1.05), (0, 0, 3.5)], [.17, .16, .10, .09, .065, .05], iron, 12); L.tube([(0, 0, 3.5), (0, 0, 3.6)], [.12, .16], iron, 6)
    L.tube([(0, 0, 3.6), (0, 0, 4.15)], [.15, .235], mat('milk', (.86, .84, .76), .35, emit=.35), 6, False); L.tube([(0, 0, 4.15), (0, 0, 4.2), (0, 0, 4.42), (0, 0, 4.6)], [.29, .28, .09, .015], iron, 6)
    for a in range(6): t = a*pi/3; L.tube([(.155*math.cos(t), .155*math.sin(t), 3.6), (.24*math.cos(t), .24*math.sin(t), 4.16)], .012, iron, 4)
    return L.data()
lp = lantern(0, 0)
for i in range(10):
    for s in (-1, 1): put(lp, 'lp', (s*(HW+.62), 4+i*15+(7 if s > 0 else 0), .15))
# small street trees and pots
TR = [tree('tr%d' % i, bark, lf[i % 2], h, seed=40+i, spread=s, lsize=.12, leaves=26000) for i, (h, s) in enumerate(((5.6, 3.2), (6.2, 3.5)))]
for i in range(8):
    for s in (-1, 1): put(TR[(i+(s > 0)) % 2], 'tr', (s*(HW+.75), 12+i*15+(7 if s > 0 else 0)-1.5, .1), r.uniform(0, 6), r.uniform(.85, 1.05))
bs = [bush('pb%d' % i, [lf[0], lf[1], lf[1]], 700, .62, .62, .6, .10, i) for i in range(3)]; pt = Mesh('pot'); pt.tube([(0, 0, 0), (0, 0, .42), (0, 0, .47)], [.20, .29, .31], pot, 14); pt = pt.data()
for i in range(46):
    s = r.choice((-1, 1)); y = r.uniform(2, 120); put(pt, 'pt', (s*(HW+SW-.42), y, .15)); put(r.choice(bs), 'pb', (s*(HW+SW-.42), y, .55), r.uniform(0, 6), r.uniform(.8, 1.2))
# benches, cafe tables
BE = Mesh('bench')
for i in range(4): BE.box(-.24+i*.13, -.14+i*.13, -.8, .8, .43, .47, wood)
for i in range(3): BE.box(.27, .30, -.8, .8, .56+i*.13, .66+i*.13, wood)
for y in (-.65, .65): BE.box(-.25, .3, y-.025, y+.025, 0, .43, iron); BE.box(.26, .3, y-.025, y+.025, .43, .95, iron)
BE = BE.data()
for i in range(6): put(BE, 'bn', (-(HW+.95), 9+i*15, .15), pi); put(BE, 'bn', (HW+.95, 16+i*15, .15), 0)
TB = Mesh('table'); TB.tube([(0, 0, .72), (0, 0, .75)], .36, wood, 20); TB.tube([(0, 0, 0), (0, 0, .72)], .03, iron, 7); TB.tube([(0, 0, 0), (0, 0, .03)], .22, iron, 14)
for s in (-1, 1):
    TB.box(-.2, .2, s*.72-.2, s*.72+.2, .43, .46, wood); TB.box(-.2, .2, s*.92-.015, s*.92+.015, .46, .9, wood)
    for a in (-.17, .17):
        for b in (-.17, .17): TB.box(a-.012, a+.012, s*.72+b-.012, s*.72+b+.012, 0, .43, iron)
TB.tube([(.1, .1, .75), (.1, .1, .83)], .04, white, 10); TB.tube([(-.1, -.1, .75), (-.1, -.1, .83)], .04, white, 10); TB = TB.data()
for y in (21, 23.4, 47, 49.3): put(TB, 'tb', (HW+SW-1.05, y, .15))
for y in (33, 35.3, 60): put(TB, 'tb', (-(HW+SW-1.05), y, .15))
# painters' display: canvases leaning on easels, all painted by code
pc = [mat('pc%d' % i, c, .7, var=.6, vscale=5+i, color2=d) for i, (c, d) in enumerate((((.10, .28, .45), (.62, .55, .35)), ((.55, .20, .05), (.80, .60, .20)), ((.06, .22, .08), (.35, .50, .18)), ((.45, .06, .10), (.12, .06, .18)), ((.05, .12, .25), (.60, .30, .15)), ((.70, .62, .45), (.20, .30, .30))))]
def easel(x, y, sd, i):
    E = Mesh('easel'); w, h = r.uniform(.6, 1.0), r.uniform(.5, .8); T = lambda a, z: (x+sd*(.18*(z-.6)), y+a, z+.15)
    E.face([T(-w/2-.05, .75), T(w/2+.05, .75), T(w/2+.05, .85+h), T(-w/2-.05, .85+h)], wood); f = lambda a, z: (x+sd*(.18*(z-.6))-sd*.02, y+a, z+.15)
    E.face([f(-w/2, .80), f(w/2, .80), f(w/2, .80+h*.45), f(-w/2, .80+h*.40)], pc[i % 6]); E.face([f(-w/2, .80+h*.40), f(w/2, .80+h*.45), f(w/2, .80+h), f(-w/2, .80+h)], pc[(i+3) % 6])
    pk = [f(-w*.3, .8+h*.41), f(w*.35, .8+h*.44), f(w*.02, .8+h*.80)]; E.face([(p[0]-sd*.006, p[1], p[2]) for p in pk], pc[(i+2) % 6])
    for a in (-.3, .3): E.tube([(x-sd*.05, y+a, .15), (x+sd*.2, y+a*.4, 2.0)], .018, wood, 5)
    E.tube([(x+sd*.75, y, .15), (x+sd*.2, y, 1.9)], .018, wood, 5); E.obj()
for i in range(7): easel(-(HW+SW-.75), 13.5+i*1.35, -1, i)
for i in range(5): easel(HW+SW-.75, 33+i*1.4, 1, i+2)
# festoon lights over the street
FL = Mesh('festoon')
for i in range(12):
    y = 8+i*11; p = [Vector((-HW-SW+.1, y, 6.6)), Vector((HW+SW-.1, y+3, 6.6))]; q = [p[0].lerp(p[1], t/20)-Vector((0, 0, .75*4*(t/20)*(1-t/20))) for t in range(21)]; FL.tube(q, .012, black, 4, False)
    for a in q[1:-1]: FL.ball(a-Vector((0, 0, .09)), .048, bulb, 7)
FL.obj()
# food cart (cuanki / batagor)
K = Mesh('cart'); cp = mat('cartp', (.42, .06, .04), .45, var=.3, vscale=3); alu = mat('alu', (.6, .6, .6), .35, .9); food = mat('food', (.62, .40, .16), .6, var=.4, vscale=12)
K.box(-.9, .9, -.38, .38, .5, 1.0, cp); K.box(-.94, .94, -.42, .42, 1.0, 1.05, alu)
for a in (-.86, .86):
    for b in (-.34, .34): K.box(a-.025, a+.025, b-.025, b+.025, 1.05, 1.95, wood)
K.box(-1.1, 1.1, -.6, .6, 1.95, 2.0, canv[1]); 
for i in range(23): K.box(-1.1+i*.096, -1.1+i*.096+.09, -.615, -.6, 1.72, 1.95, canv[1] if i % 2 else cream)
for i in range(14): K.ball((-.72+.11*(i % 7), -.18+.2*(i//7), 1.12), .06, food, 8)
K.tube([(.5, 0, 1.05), (.5, 0, 1.36)], .2, alu, 18); K.tube([(.5, 0, 1.36), (.5, 0, 1.42)], [.21, .05], alu, 18)
for a in (-.5, .5):
    for b in (-.44, .44): K.tube([(a+.26*math.cos(t*pi/12), b, .29+.26*math.sin(t*pi/12)) for t in range(25)], .03, black, 7, False)
put(K.data(), 'cart', (HW+.55-1.0, 27.5, 0), -pi/2)
text('BATAGOR', .2, (HW-.45-.622, 27.5, 1.84), -pi/2, tr)
put(person('serve', M['cloth'][0], M['pants'][1], M['skins'][1], M['hair'], 'serve'), 'p', (HW+.35, 27.6, .1), pi/2)
put(person('buy', M['cloth'][3], M['pants'][0], M['skins'][0], M['hair'], 'serve', M['cloth'][7]), 'p', (HW-1.35, 27.1, 0), -pi/2+.2)
# people strolling, motorbikes, parked bikes
F = folk(M, 12); bikes, rid, ang = traffic(M)
for i in range(44):
    s = r.choice((-1, 1)); y = r.uniform(6, 110); up = r.random() < .5
    x = s*(HW+r.uniform(1.25, 2.2)); 
    if 25 < y < 30 and s > 0: continue
    walk(F[i % 12], x, y, .15, 0 if up else pi, N, r.uniform(1.0, 1.3), 0, r.uniform(.94, 1.04))
    if r.random() < .4: walk(F[(i+5) % 12], x+.62*(-s), y+r.uniform(-.2, .2), .15, 0 if up else pi, N, 1.15, 0, r.uniform(.94, 1.02))
for i, (x0, y0, a) in enumerate(((-3.2, 30, -pi/2), (3.4, 52, pi/2), (-3.0, 66, -pi/2), (1.6, 90, .1))): walk(F[(i*5+2) % 12], x0, y0, 0, a, N, 1.1)
for i, (x, y, h, v, b, q) in enumerate(((1.4, -6, 1, 5.4, 0, 0), (2.4, 34, 1, 5.0, 1, 2), (-1.5, 74, -1, 5.6, 2, 1), (-2.2, 128, -1, 6.0, 3, 3), (.9, 62, 1, 5.2, 3, 1), (-1.2, 100, -1, 5.3, 0, 2))):
    a = 0 if h > 0 else pi
    for o in (put(bikes[b], 'bk', (x, y, 0), a), put(rid[q], 'rd', (x, y-.18*h, 0), a)): move(o, (0, v*h, 0), N)
o = put(ang[0], 'v', (-1.7, 150, 0), pi); move(o, (0, -5.5, 0), N); o = put(ang[2], 'v', (1.7, 86, 0), 0, 1.05); move(o, (0, 5.0, 0), N)
for i in range(9): put(bikes[i % 4], 'pk', (-(HW-.75), 40+i*.85, 0), -pi/2+.35)
for i in range(6): put(bikes[(i+1) % 4], 'pk', (HW-.75, 60+i*.9, 0), pi/2-.35)
sky(sc, drift=.03, n=N, strength=.13, dust=1.8, cloud=.7, cc=(7.5, 6.9, 6.2))
camera(sc, [(0, (-1.9, -6.5, 1.55)), (.5, (-.7, 4.5, 1.75)), (1, (.55, 16.5, 2.9))], [(0, (.9, 24, 3.3)), (.5, (.3, 38, 3.4)), (1, (-.5, 52, 3.8))], N, lens=27, focus=19, fstop=3.2)
