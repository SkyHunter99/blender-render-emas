# the city from the air. the street lattice follows the batik lines (tile 240 m, streets on x+-y = 60 mod 120)
from anim import *
import gedung
from mathutils import noise
pi = math.pi; Q2 = math.sqrt(.5); CELL = 120*Q2; TILE = 240.0

def build(sc, night=False):
    G = {}
    roofs = [mat('rf%d' % i, c, .85, var=.45, vscale=.25, rand=.22, brick=(.5, .35, .03), bump=.4) for i, c in enumerate(((.30, .105, .055), (.24, .085, .045), (.36, .14, .07), (.16, .075, .05), (.20, .12, .085)))]
    zinc = mat('zinc', (.30, .31, .32), .5, .3, var=.5, vscale=.3); rust = mat('rust', (.26, .13, .075), .8, var=.5, vscale=.3); green = mat('zgreen', (.07, .20, .12), .6, var=.3)
    walls = [mat('wl%d' % i, c, .85, var=.3, vscale=.3, rand=.15) for i, c in enumerate(((.62, .58, .50), (.55, .44, .32), (.40, .50, .52), (.64, .62, .58), (.50, .56, .42), (.62, .46, .40)))]
    conc = mat('conc', (.34, .33, .31), .85, var=.35, vscale=.12, streak=1); flat = mat('flatroof', (.24, .235, .225), .9, var=.4, vscale=.2)
    win = mat('win', (.03, .038, .045), .12, spec=.8); lit = mat('winlit', (1.0, .44, .12), .4, emit=1.5) if night else win; lit2 = mat('winlit2', (1.0, .62, .30), .4, emit=1.0) if night else win
    soff = mat('soff', (.12, .10, .085), .8); tank = mat('tank', (.55, .16, .03), .4); tankb = mat('tankb', (.03, .10, .30), .4)
    asph = mat('asph', (.075, .073, .072), .75, var=.35, vscale=.06); lane = mat('lane', (.60, .60, .56), .6); yard = mat('yard', (.17, .145, .115), .9, var=.4, vscale=.12, color2=(.12, .13, .07)); grass = mat('lawn', (.10, .19, .04), .8, var=.4, vscale=.05, color2=(.15, .21, .06)); clay = mat('clay', (.33, .17, .09), .9)
    lf = [mat('lfa', (.045, .10, .02), .6, trans=.25, rand=.3), mat('lfb', (.075, .135, .03), .6, trans=.25, rand=.3), mat('lfc', (.035, .080, .025), .6, trans=.2, rand=.3)]; bark = mat('barkc', (.12, .09, .065), .9)
    pool = mat('pool', (.05, .30, .36), .1); water = mat('river', (.17, .115, .06), .12, var=.2, vscale=.05, bump=.25, bscale=.8)
    r = random.Random(4)
    def clump(M, x, y, h, w, n=260):
        M.tube([(x, y, 0), (x, y, h*.55)], [.22, .14], bark, 5, False); m = r.choice(lf)
        k = [Vector((r.gauss(0, .30)*w, r.gauss(0, .30)*w, h*(.66+r.uniform(-.14, .2)))) for _ in range(6)]
        for _ in range(n):
            c = r.choice(k); d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.25, .9))).normalized(); p = Vector((x, y, 0))+c+Vector((d.x*w*.27, d.y*w*.27, d.z*h*.17))*r.uniform(.75, 1.08)
            a = (d.orthogonal()+Vector((r.gauss(0, .5), r.gauss(0, .5), r.gauss(0, .5)))).normalized(); b = d.cross(a).normalized(); s = r.uniform(.32, .62)
            M.face([p-a*s, p-b*s*.7, p+a*s, p+b*s*.7], m)
    def house(M, x, y, w, d, h, storey, rot):
        """one dwelling, w along local x. rot 0/1 swaps axes"""
        def T(px, py, pz): return Vector((x+(py if rot else px), y+(px if rot else py), pz))
        wm = r.choice(walls)
        def bx(a, b, c, e, z0, z1, m):
            p, q = T(a, c, z0), T(b, e, z1); M.box(min(p.x, q.x), max(p.x, q.x), min(p.y, q.y), max(p.y, q.y), z0, z1, m)
        bx(-w/2, w/2, -d/2, d/2, 0, h, wm)
        for s in (-1, 1):
            for k in range(storey):
                for t in (-.28, .05, .32):
                    if r.random() < .8: bx(t*w-.55, t*w+.55, *sorted((s*d/2, s*(d/2+.05))), 1.0+3.1*k, 2.3+3.1*k, r.choice((win, win, lit, win, lit2)))
            if r.random() < .5: bx(w*.05, w*.05+.9, *sorted((s*d/2, s*(d/2+.06))), 0, 2.1, soff)
        kind = r.random()
        if kind < .70:
            m = r.choice(roofs); rise = d*r.uniform(.24, .34); o = .65; e = [T(-w/2-o, -d/2-o, h-.15), T(w/2+o, -d/2-o, h-.15), T(w/2+o, d/2+o, h-.15), T(-w/2-o, d/2+o, h-.15)]
            hip = r.random() < .5; k = d*.42 if hip else 0; a, b = T(-w/2-o+k, 0, h+rise), T(w/2+o-k, 0, h+rise)
            L = lambda p, q: (p-q).length
            for f in ((e[0], e[1], b, a), (e[2], e[3], a, b)): M.face(f if not rot else f[::-1], m, [(0, 0), (L(f[0], f[1]), 0), (L(f[0], f[1])-k, L(f[1], f[2])), (k, L(f[1], f[2]))])
            for f in ((e[1], e[2], b), (e[3], e[0], a)): M.face(f if not rot else f[::-1], m if hip else wm, [(0, 0), (d, 0), (d/2, d*.5)])
            M.face([p-Vector((0, 0, .02)) for p in (e if rot else e[::-1])], soff)
        elif kind < .86:
            m = r.choice((zinc, rust, zinc, green)); e = [T(-w/2-.5, -d/2-.5, h), T(w/2+.5, -d/2-.5, h), T(w/2+.5, d/2+.5, h+1.1), T(-w/2-.5, d/2+.5, h+1.1)]; M.face(e if not rot else e[::-1], m)
        else:
            bx(-w/2, w/2, -d/2, d/2, h, h+.06, flat)
            for q in ((-w/2, w/2, -d/2, -d/2+.15), (-w/2, w/2, d/2-.15, d/2), (-w/2, -w/2+.15, -d/2, d/2), (w/2-.15, w/2, -d/2, d/2)): bx(*q, h, h+.9, wm)
            p = T(w*.2, d*.15, 0); 
            for k in range(4): bx(w*.2-.6+(k % 2)*1.2-.05, w*.2-.6+(k % 2)*1.2+.05, d*.15-.6+(k//2)*1.2-.05, d*.15-.6+(k//2)*1.2+.05, h, h+1.8, conc)
            M.tube([(p.x, p.y, h+1.8), (p.x, p.y, h+3.0), (p.x, p.y, h+3.25)], [.62, .62, .2], r.choice((tank, tankb, tank)), 10)
    H = CELL/2-4.6    # half size of a block inside its streets
    def ground(M, m): M.box(-H, H, -H, H, -.3, .12, m); 
    def kampung(k):
        M = Mesh('kpg%d' % k); ground(M, yard); n = 6; st = 2*H/n
        for i in range(n):
            y = -H+st*(i+.5); x = -H+.8
            while x < H-5.5:
                w = r.uniform(6.2, 11); w = min(w, H-.6-x); d = r.uniform(8.0, st-1.3); s = r.choice((1, 1, 2, 2, 2, 3)); h = 3.2*s
                if r.random() < .10: clump(M, x+w/2, y, r.uniform(7, 11), 6.5, 420)
                else: house(M, x+w/2, y+r.uniform(-.5, .5), w-.3, d, h, s, 0) if r.random() < .75 else house(M, x+w/2, y, d, w-.3, h, s, 1)
                x += w+r.choice((.15, .2, 1.2, 1.8))
        for _ in range(10): clump(M, r.choice((-1, 1))*(H-1), r.uniform(-H, H), r.uniform(5, 8), 5, 260)
        for _ in range(8): clump(M, r.uniform(-H, H), -H+st*r.randint(1, 5), r.uniform(6, 9), 4.5, 260)
        return M.data()
    def villas(k):
        M = Mesh('vil%d' % k); ground(M, grass); n = 4; st = 2*H/n
        for i in range(n):
            for j in range(n):
                x, y = -H+st*(i+.5), -H+st*(j+.5); house(M, x, y, 13, 10.5, 6.4, 2, r.randint(0, 1))
                for _ in range(3): clump(M, x+r.choice((-1, 1))*(st/2-1.5), y+r.uniform(-st/2, st/2), r.uniform(7, 13), 7.5, 420)
        return M.data()
    def office(k):
        M = Mesh('off%d' % k); ground(M, conc)
        for x, y, w, d, fl in ((-H*.45, -H*.3, 30, 44, r.choice((5, 7, 9))), (H*.5, H*.45, 30, 26, r.choice((4, 6, 12))), (H*.5, -H*.5, 26, 26, 3)):
            m = r.choice((walls[3], conc, walls[0])); M.box(x-w/2, x+w/2, y-d/2, y+d/2, 0, fl*3.7+1, m); M.box(x-w/2+.4, x+w/2-.4, y-d/2+.4, y+d/2-.4, fl*3.7+.3, fl*3.7+.35, flat)
            for f in range(fl):
                for s in (-1, 1):
                    for a in range(int(w/3)): 
                        q = r.random(); M.box(x-w/2+.6+a*3, x-w/2+2.9+a*3, *sorted((y+s*d/2, y+s*(d/2+.06))), 1.2+3.7*f, 3.1+3.7*f, lit2 if q < .13 else win)
                    for a in range(int(d/3)): 
                        q = r.random(); M.box(*sorted((x+s*w/2, x+s*(w/2+.06))), y-d/2+.6+a*3, y-d/2+2.9+a*3, 1.2+3.7*f, 3.1+3.7*f, lit2 if q < .13 else win)
            M.box(x-3, x+3, y-3, y+3, fl*3.7, fl*3.7+4, m); M.tube([(x+6, y, fl*3.7), (x+6, y, fl*3.7+2.5)], 1.2, tankb, 10)
        for _ in range(16): clump(M, r.choice((-1, 1))*(H-2.5), r.uniform(-H, H), r.uniform(8, 13), 7, 420)
        return M.data()
    def park(k):
        M = Mesh('prk%d' % k); ground(M, grass)
        if k == 0:
            M.box(-24, 24, -15, 15, .1, .16, clay); M.box(-20, 20, -11, 11, .15, .2, grass)
        for _ in range(34):
            x, y = r.uniform(-H, H), r.uniform(-H, H)
            if k == 0 and abs(x) < 27 and abs(y) < 18: continue
            clump(M, x, y, r.uniform(9, 17), 10, 900)
        return M.data()
    def mosque():
        M = Mesh('msq'); ground(M, conc); w = walls[3]; M.box(-14, 14, -14, 14, 0, 9, w); M.ball((0, 0, 9.5), 8, mat('dome', (.05, .30, .22), .35), 24, (1, 1, .95)); M.tube([(0, 0, 17), (0, 0, 20.5)], [.12, .05], mat('domeg', (.6, .4, .1), .3, .8), 6)
        for s in (-1, 1): M.tube([(s*21, -17, 0), (s*21, -17, 26), (s*21, -17, 26.2), (s*21, -17, 27), (s*21, -17, 33)], [1.7, 1.4, 2.4, 1.6, .1], w, 14)
        for a in range(8):
            for s in (-1, 1): M.box(-12+a*3.1, -10.6+a*3.1, *sorted((s*14, s*14.06)), 1, 6.5, lit if a % 2 else win); M.box(*sorted((s*14, s*14.06)), -12+a*3.1, -10.6+a*3.1, 1, 6.5, lit if a % 2 else win)
        for _ in range(9): house(M, r.choice((-1, 1))*(H-6), r.uniform(-H+6, H-6), 9, 9, 6.4, 2, 0)
        for _ in range(14): clump(M, r.uniform(-H, H), r.choice((-1, 1))*(H-4), r.uniform(8, 12), 7, 500)
        return M.data()
    KP = [kampung(i) for i in range(7)]; VL = [villas(i) for i in range(3)]; OF = [office(i) for i in range(4)]; PK = [park(i) for i in range(2)]; MQ = mosque()
    # high rise
    tw = []
    for k, (w, d, fl) in enumerate(((26, 17, 18), (20, 20, 24), (34, 15, 15))):
        M = Mesh('tw%d' % k); m = (walls[3], conc, walls[0])[k]; M.box(-w/2, w/2, -d/2, d/2, 0, fl*3.3+2, m); M.box(-w/2-8, w/2+8, -d/2-8, d/2+8, 0, 9, conc)
        for f in range(3, fl):
            for s in (-1, 1):
                for a in range(int(w/3.2)): q = r.random(); M.box(-w/2+.7+a*3.2, -w/2+3+a*3.2, *sorted((s*d/2, s*(d/2+.07))), 3.3*f+.8, 3.3*f+2.7, lit if q < .16 else (lit2 if q < .22 else win))
                for a in range(int(d/3.2)): q = r.random(); M.box(*sorted((s*w/2, s*(w/2+.07))), -d/2+.7+a*3.2, -d/2+3+a*3.2, 3.3*f+.8, 3.3*f+2.7, lit if q < .16 else (lit2 if q < .22 else win))
        M.box(-4, 4, -3, 3, fl*3.3+2, fl*3.3+6, conc); tw.append(M.data())
    # streets: a dark plane with lane marks laid along the lattice
    S = Mesh('street'); S.face([(-9000, -9000, -.02), (9000, -9000, -.02), (9000, 9000, -.02), (-9000, 9000, -.02)], asph)
    ax = lambda a, b: Vector(((a-b)*Q2, (a+b)*Q2, 0))        # lattice coords -> world
    for k in range(-14, 15):
        c = (k+.5)*CELL
        for j in range(-160, 160):
            if abs((j*7+1.5) % CELL-CELL/2) > CELL/2-7: continue
            for f in (0, 1):
                q = [(j*7, c-.09), (j*7+3, c-.09), (j*7+3, c+.09), (j*7, c+.09)]; q = [(b, a) for a, b in q][::-1] if f else q; S.face([ax(*p)+Vector((0, 0, .01)) for p in q], lane)
    S.obj()
    # blocks
    sate, gm = gedung.building(); put(sate, 'sate', (0, -10, .15))
    L = Mesh('satelawn'); sl = lambda a, b, c, d, z, m: L.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], m)
    q = 120-7; L.face([(0, -q, .1), (q, 0, .1), (0, q, .1), (-q, 0, .1)], grass); sl(-52, 52, -24, 20, .13, conc); sl(-6, 6, -96, -24, .14, conc)
    for a, b in ((-40, -8), (8, 40)): sl(a, b, -60, -28, .13, mat('bed%d' % a, (.24, .10, .05), .9)); sl(a+1.5, b-1.5, -58.5, -29.5, .15, grass)
    for i in range(46):
        a = r.uniform(0, 4); k = int(a); f = a-k; c = [(0, -q), (q, 0), (0, q), (-q, 0), (0, -q)]; x, y = c[k][0]*(1-f)+c[k+1][0]*f, c[k][1]*(1-f)+c[k+1][1]*f
        if abs(x) < 14 and y < -80: continue
        clump(L, x*.94, y*.94, r.uniform(9, 14), 8, 1300)
    L.obj()
    def riv(x, y): return abs((x-330-55*math.sin(y/170.0))) < 15     # Cikapundung runs north-south, west of Gedung Sate
    RM = Mesh('riv'); pts = [-1600+25*i for i in range(240)]
    for a, b in zip(pts, pts[1:]):
        xa, xb = 330+55*math.sin(a/170.0), 330+55*math.sin(b/170.0)
        RM.face([(xa-8, a, .35), (xa+8, a, .35), (xb+8, b, .35), (xb-8, b, .35)], water)
        for s in (-1, 1): RM.face([(xa+s*8, a, .3), (xa+s*21, a, .5), (xb+s*21, b, .5), (xb+s*8, b, .3)][::s], grass)
        if abs(a) < 1500:
            for s in (-1, 1): clump(RM, (xa+s*14), a+r.uniform(0, 20), r.uniform(8, 13), 8, 500)
    RM.obj()
    blocks = 0
    for i in range(-36, 37):
        for j in range(-36, 37):
            c = ax(i*CELL, j*CELL); 
            if (abs(c.x)+abs(c.y)) < 100: continue
            if G.get('skip') and G['skip'](c): continue
            d = c.length; u = r.random(); near = abs(c.x-330-55*math.sin(c.y/170.0))
            if d > 3050: continue
            if near < 45: 
                me = PK[1]; 
                put(me, 'b', c+Vector((math.copysign(62, c.x-330-55*math.sin(c.y/170.0)), 0, 0)), pi/4+pi/2*r.randrange(4), (.55, .55, .9)); continue
            if abs(c.x) < 90 and -260 < c.y < -100: me = PK[0]           # Gasibu
            elif abs(c.x)+abs(c.y) < 200: me = PK[1] if u < .55 else r.choice(VL)
            elif u < .60: me = r.choice(KP)
            elif u < .74: me = r.choice(VL)
            elif u < .86: me = r.choice(OF)
            elif u < .95: me = PK[1] if u > .91 else r.choice(KP)
            else: me = MQ if u > .975 else r.choice(VL)
            put(me, 'b', c, pi/4+pi/2*r.randrange(4), (1, 1, r.uniform(.92, 1.08))); blocks += 1
            if d > 420 and r.random() < .035: put(r.choice(tw), 'tw', c, pi/4+pi/2*r.randrange(4), (1, 1, r.uniform(.8, 1.25)))
    print('BLOCKS', blocks)
    # street trees close to the camera
    TR = []
    for k in range(5):
        M = Mesh('ctree%d' % k); clump(M, 0, 0, 9+k, 7.5+.4*k, 2600); TR.append(M.data())
    for i in range(-9, 10):
        for j in range(-9, 10):
            for t in range(6):
                for f in (0, 1):
                    if r.random() < .45: continue
                    a, b = i*CELL-CELL/2+12+t*12.5, (j+.5)*CELL+r.choice((-1, 1))*5.3; p = ax(b, a) if f else ax(a, b)
                    if abs(p.x)+abs(p.y) < 118 or riv(p.x, p.y): continue
                    put(r.choice(TR), 'ct', p, r.uniform(0, 6), r.uniform(.6, 1.0))
    # traffic
    ML = lib(); bikes, rid, ang = traffic(ML)
    def drive(n, cnt=520, rad=9):
        for _ in range(cnt):
            f = r.random() < .5; ln = (r.randint(-rad, rad)+.5)*CELL; a = r.uniform(-rad, rad)*CELL; s = r.choice((-1, 1)); b = ln-s*2.2 if not f else ln+s*2.2; v = r.uniform(7, 11)
            p = ax(b, a) if f else ax(a, b); d = ax(0, s) if f else ax(s, 0)
            if abs(p.x)+abs(p.y) < 112: continue
            me = r.choice(ang) if r.random() < .6 else r.choice(bikes); o = put(me, 'car', (p.x, p.y, .02), math.atan2(-d.x, d.y), 1.08); move(o, d*v, n)
            if night:
                lg = put(glow, 'gl', (p.x, p.y, .02), math.atan2(-d.x, d.y)); move(lg, d*v, n)
    if night:
        hlm = mat('hlg', (1.0, .86, .62), .5, emit=26); tlm = mat('tlg', (1.0, .05, .02), .5, emit=14); lm = mat('lampg', (1.0, .58, .22), .5, emit=30); gm2 = mat('glowroad', (.9, .55, .25), .9)
        g = Mesh('glow')
        for s in (-1, 1): g.box(s*.6-.16, s*.6+.16, 1.95, 2.02, .55, .85, hlm); g.box(s*.6-.14, s*.6+.14, -1.98, -1.9, .65, .95, tlm)
        glow = g.data(); lp = Mesh('lampost'); lp.tube([(0, 0, 0), (0, 0, 7.5), (0, 1.6, 8)], .07, conc, 5, False); lp.ball((0, 1.7, 7.95), .30, lm, 8); lp = lp.data()
        for i in range(-13, 14):
            for j in range(-13, 14):
                for t in range(3):
                    for f in (0, 1):
                        a, b = i*CELL-CELL/2+14+t*28, (j+.5)*CELL+3.6; p = ax(b, a) if f else ax(a, b)
                        if abs(p.x)+abs(p.y) < 116 or riv(p.x, p.y): continue
                        put(lp, 'lp', p, pi/4*(1 if f else -1)+(0 if f else pi))
        for m in bpy.data.materials:
            if m.name.startswith(('winlit', 'lampg', 'hlg', 'tlg', 'headl', 'taill')): m.cycles.emission_sampling = 'NONE'
    return dict(drive=drive, ax=ax, roofs=roofs, conc=conc, gm=gm, r=r)

def ridge(name, m, y0, x0, x1, prof, depth=5000, nx=220, ny=26, seed=3.0, sc0=1/2600, rough=.30):
    """mountain range from a height profile prof(x), world +y is away from the camera; returns the object"""
    T = Mesh(name); P = {}
    for i in range(nx+1):
        for j in range(ny+1):
            x, v = x0+(x1-x0)*i/nx, j/ny; y = y0+depth*v; e = math.sin(pi*min(1, v*1.0)*.5)**.75 if v < .62 else math.cos((v-.62)/.38*pi/2)*.97+.03
            n = noise.fractal(Vector((x*sc0+seed, y*sc0, seed)), 1.0, 2.1, 7); g = abs(noise.fractal(Vector((x*sc0*2.6+seed, v*1.2, seed)), 1.0, 2.0, 5))
            P[i, j] = (x, y, prof(x)*e*(1-rough*.9*g*(1-v*.8))+prof(x)*rough*.35*n*e-6)
    for i in range(nx):
        for j in range(ny): T.face([P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]], m, smooth=True)
    return T.obj(True)

def bump(x, c, w, h): return h*math.exp(-((x-c)/w)**2)

def cloth(n, front, z=64.0, size=1500, amp=9.0, glowc=(1.0, .55, .16)):
    """batik sheet over the city. front: [(frame, radius)] radius of the opened hole; pattern burns away along a gold line"""
    img = bpy.data.images.load(os.path.join(HERE, 'batik.png')); 
    m = bpy.data.materials.new('batik'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; out = N['Material Output']
    tc = N.new('ShaderNodeUVMap'); tc.uv_map = 'uv'; ti = N.new('ShaderNodeTexImage'); ti.image = img; ti.interpolation = 'Cubic'; L.new(tc.outputs[0], ti.inputs[0]); L.new(ti.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .62; b.inputs['Sheen Weight'].default_value = .35; b.inputs['Specular IOR Level'].default_value = .25
    def math_(op, a, c=None, d=None):
        k = N.new('ShaderNodeMath'); k.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): k.inputs[i].default_value = v
            else: L.new(v, k.inputs[i])
        return k.outputs[0]
    # weave: two crossed thread waves
    mp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs[0], mp.inputs[0]); T = 2*pi*150
    wv = math_('ADD', math_('SINE', math_('MULTIPLY', mp.outputs[0], T)), math_('SINE', math_('MULTIPLY', mp.outputs[1], T))); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .5; L.new(wv, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    geo = N.new('ShaderNodeNewGeometry'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; fl = N.new('ShaderNodeVectorMath'); fl.operation = 'MULTIPLY'; fl.inputs[1].default_value = (1, 1, 0); L.new(geo.outputs['Position'], fl.inputs[0]); L.new(fl.outputs[0], ln.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .012; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .62; L.new(geo.outputs['Position'], nz.inputs[0])
    # wax lines (bright pixels) hold a little longer than the dyed ground
    bw = N.new('ShaderNodeRGBToBW'); L.new(ti.outputs[0], bw.inputs[0])
    rv = N.new('ShaderNodeValue'); rv.name = 'front'
    for f, x in front: rv.outputs[0].default_value = x; rv.outputs[0].keyframe_insert('default_value', frame=f)
    d = math_('SUBTRACT', math_('ADD', ln.outputs['Value'], math_('MULTIPLY', math_('SUBTRACT', nz.outputs[0], .5), 300)), rv.outputs[0]); d = math_('ADD', d, math_('MULTIPLY', bw.outputs[0], 46))
    keep = math_('GREATER_THAN', d, 0.0); edge = math_('EXPONENT', math_('MULTIPLY', math_('MAXIMUM', d, 0.0), -.16))
    on = N.new('ShaderNodeValue'); on.name = 'on'; on.outputs[0].default_value = 1
    b.inputs['Emission Color'].default_value = (*glowc, 1); L.new(math_('MULTIPLY', math_('MULTIPLY', edge, 5.0), on.outputs[0]), b.inputs['Emission Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); L.new(keep, ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(b.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
    k = 260; C = Mesh('cloth'); C.mats = [m]
    def fold(x, y, t): return z+amp*(math.sin(x*.021+y*.012+.5*math.sin(y*.017)+t*1.1)*.55+math.sin(x*-.013+y*.031+1.3+t*.8)*.38+noise.noise(Vector((x*.012, y*.012, t*.25)))*1.1)
    co = []; uv = []
    for i in range(k+1):
        for j in range(k+1): x, y = -size/2+size*i/k, -size/2+size*j/k; C.v.append((x, y, fold(x, y, 0)))
    for i in range(k):
        for j in range(k):
            a = i*(k+1)+j; f = (a, a+k+1, a+k+2, a+1); C.f.append(f); C.m.append(0); C.sm.append(True); C.uv += [(C.v[q][0]/TILE, C.v[q][1]/TILE) for q in f]
    o = C.obj(); xy = [(p[0], p[1]) for p in C.v]
    def tick(f):
        t = f/FPS; c = []
        for x, y in xy: c += (x, y, fold(x, y, t))
        o.data.vertices.foreach_set('co', c); o.data.update()
    return o, tick
