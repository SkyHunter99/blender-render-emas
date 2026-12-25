# Gedung Sate, the building only (front faces -y). proportions by eye from openly licensed photos
from kit import *
pi = math.pi
def building():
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
    return A.data(), dict(white=white, trimw=trimw, tile=tile, soff=soff, stone=stone, wood=wood, glass=glass, dark=dark, iron=iron, bronze=bronze, gold=gold)
