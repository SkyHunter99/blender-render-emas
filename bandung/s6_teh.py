# scene 6: tea gardens near Lembang. dense fog lifts, pickers at work, wooden Sundanese stilt houses, Tangkuban Parahu behind
from anim import *
import kota
from kota import bump as B
from mathutils import noise
pi = math.pi; N = 168; LOOK = dict(ev=.15); sc = reset(); r = random.Random(21)
kit.SUN = Vector((-.74, .34, .40)).normalized(); FOG.update(dist=30, height=26, cam=8, warm=(.90, .84, .74), cool=(.60, .71, .84), strength=.74)
def h(x, y): return .050*y+3.6*math.sin(x*.026+y*.012+.4)+2.4*math.sin(y*.034-x*.019)+7*B(x, 62, 30, 1)*B(y, 95, 60, 1)+5*B(x, -70, 34, 1)*B(y, 120, 60, 1)+.25*math.sin(x*.21+y*.13)
# ---- ground
soil = mat('soil', (.115, .062, .034), .95, var=.45, vscale=1.3, color2=(.065, .070, .022), bump=1, bscale=9); far = mat('fargreen', (.050, .105, .020), .9, var=.5, vscale=.03, color2=(.085, .13, .030), bump=1, bscale=.5)
G = Mesh('tanah'); st = 3.0; V = {(i, j): (i*st, -18+j*st, h(i*st, -18+j*st)) for i in range(-75, 76) for j in range(130)}
for i in range(-75, 75):
    for j in range(129): G.face([V[i, j], V[i+1, j], V[i+1, j+1], V[i, j+1]], soil, smooth=True)
G.obj(True)
# ---- tea
tl = [mat('tea%d' % i, c, .38, trans=.38, rand=.20) for i, c in enumerate(((.050, .135, .012), (.095, .215, .018), (.165, .290, .030), (.030, .085, .012)))]; core = mat('teacore', (.018, .042, .008), .9, bump=1, bscale=20); stemm = mat('teastem', (.13, .10, .07), .9)
def teab(name, n, ls, seed, k=1, L=1.18):
    q = random.Random(seed); M = Mesh(name)
    for b in range(k):
        cx = (b-(k-1)/2)*L; M.ball((cx, 0, .36), .55, core, 12, (1.02, .90, .66)); M.tube([(cx, 0, 0), (cx, 0, .4)], [.07, .05], stemm, 5, False)
        for _ in range(n):
            a = q.uniform(0, 6.283); u = q.random()**.5; z = .80-.30*u**5+q.gauss(0, .020); R0 = .63*u; x, y = cx+R0*math.cos(a)*1.03, R0*math.sin(a)*.93
            if q.random() < .34: e = q.uniform(.12, .72); x, y, z = cx+.63*math.cos(a)*(.82+.2*math.sin(e*3)), .57*math.sin(a)*(.82+.2*math.sin(e*3)), e
            c = Vector((x, y, z)); d = Vector((math.cos(a)*.6+q.gauss(0, .7), math.sin(a)*.6+q.gauss(0, .7), q.uniform(.25, 1.3))).normalized(); s = d.orthogonal().normalized()*math.cos(q.uniform(0, 6))+d.cross(d.orthogonal()).normalized()*math.sin(q.uniform(0, 6)); s.normalize(); l = ls*q.uniform(.7, 1.35)
            M.face([c, c+d*l*.5+s*l*.24, c+d*l, c+d*l*.5-s*l*.24], tl[q.choice((0, 0, 1, 1, 2, 3)) if z < .74 else q.choice((1, 1, 2, 2, 0))])
    return M.data()
NEAR = [teab('teaN%d' % i, 3000, .085, i) for i in range(4)]; MID = [teab('teaM%d' % i, 900, .13, 10+i) for i in range(4)]; FAR = [teab('teaF%d' % i, 330, .20, 20+i, 4) for i in range(5)]
HOUSES = ((-17, 47, .30), (-28, 56, .12), (-13, 63, -.15)); path = lambda y: 2.2+3.0*math.sin(y*.055)+1.2*math.sin(y*.13)
def clear(x, y): return abs(x-path(y)) < 1.05+.3*math.sin(y) or any(abs(x-a) < 7.6 and abs(y-b) < 6.6 for a, b, _ in HOUSES)
cnt = 0
for j in range(150):
    v = -7+j*1.52
    if j % 13 == 6: continue      # cross path
    x = -108.0+(j % 2)*.5
    while x < 108:
        y = v+3.2*math.sin(x*.045)+1.6*math.sin(x*.11+1); sec = (x+22*math.sin(v*.03)) % 27 < 1.3; dd = math.hypot(x, y+6)
        if y < 34 and abs(x) < 34:
            if not clear(x, y) and not sec: put(NEAR[r.randrange(4)] if dd < 17 else MID[r.randrange(4)], 'teh', (x, y+r.gauss(0, .05), h(x, y)-.04), r.uniform(0, 6.28), r.uniform(.92, 1.10)); cnt += 1
            x += 1.14
        elif y < 60 and abs(x) < 40:
            if not clear(x, y) and not sec: put(MID[r.randrange(4)], 'teh', (x, y, h(x, y)-.04), r.uniform(0, 6.28), r.uniform(.92, 1.12)); cnt += 1
            x += 1.16
        else:
            if not clear(x+1.8, y) and not (sec and r.random() < .8): s = (h(x+2.3, y)-h(x-2.3, y))/4.6; o = put(FAR[r.randrange(5)], 'teh', (x+1.8, y, h(x+1.8, y)-.05), math.atan(3.2*.045*math.cos(x*.045)), r.uniform(.97, 1.08)); o.rotation_euler[1] = -math.atan(s); cnt += 1
            x += 4.7
print('STAT tea', cnt)
# grass on the path edge
GR = [tuft('rp%d' % i, [tl[1], tl[0], tl[2]], 130, .5, .22, .010, i, 1.0) for i in range(3)]
for _ in range(700): y = r.uniform(-8, 55); put(GR[r.randrange(3)], 'rp', (path(y)+r.choice((-1, 1))*r.uniform(.45, 1.1), y, h(path(y), y)), r.uniform(0, 6), r.uniform(.6, 1.3))
# ---- shade trees, forest edge, far hills
bark = mat('bark', (.20, .175, .145), .9, var=.4, vscale=3, bump=.7, bscale=12); lf = [mat('dl%d' % i, c, .6, trans=.3, rand=.25) for i, c in enumerate(((.050, .095, .028), (.070, .125, .030), (.035, .075, .022)))]
ST = [tree('silver%d' % i, bark, lf[i], 13+i*2, 4.6, 15000, .19, seed=200+i) for i in range(3)]; FT = [tree('hutan%d' % i, bark, lf[i % 3], 15+i*2, 8, 14000, .30, seed=210+i) for i in range(4)]
for _ in range(64):
    x, y = r.uniform(-105, 105), r.uniform(20, 215)
    if abs(x-path(y)) < 5 or (abs(x) < 12 and y < 70) or any(math.hypot(x-a, y-b) < 9 for a, b, _ in HOUSES): continue
    put(ST[r.randrange(3)], 'silver', (x, y, h(x, y)-.1), r.uniform(0, 6), r.uniform(.8, 1.2))
for _ in range(900): x = r.uniform(-215, 215); y = 226+130*r.random()**1.4; put(FT[r.randrange(4)], 'hutan', (x, y, h(x, min(y, 360))-1), r.uniform(0, 6), r.uniform(.75, 1.25))
F2 = Mesh('dataran'); F2.face([(-9000, 330, 4), (9000, 330, 4), (9000, 9000, 60), (-9000, 9000, 60)], far); F2.obj()
mm = mat('mount', (.022, .066, .020), .95, var=.45, vscale=.006, color2=(.040, .090, .026), bump=1, bscale=.05)
def boat(x, c, w, hh): u = abs(x-c)/w; return hh*(1 if u < .52 else max(0, 1-((u-.52)/1.30))**1.45)*(1+.03*math.sin((x-c)/210.0)+.02*math.sin((x-c)/87.0))
kota.ridge('bukit', mm, 900, -5000, 5000, lambda x: 40+B(x, -900, 500, 70)+B(x, 1100, 700, 95)+B(x, -2600, 900, 160), depth=1500, seed=1.3, sc0=1/900)
kota.ridge('tangkuban', mm, 4300, -15000, 15000, lambda x: 170+boat(x, 350, 1850, 1080)+B(x, -5200, 1500, 720)+B(x, 5600, 2200, 420), seed=6.1, sc0=1/3000, rough=.24, nx=800, ny=70)
# ---- Sundanese stilt houses: river stone feet, plaited bamboo walls, steep dark palm-fibre roof with crossed ridge ends
ijuk = mat('ijuk', (.022, .019, .016), .95, var=.55, vscale=2.0, color2=(.060, .050, .038), streak=1, bump=1.2, bscale=24); bilik = mat('bilik', (.60, .53, .40), .8, var=.30, vscale=.9, color2=(.46, .37, .24), brick=(.16, .055, .004), bump=.9); kayu = mat('kayu', (.105, .050, .024), .7, var=.45, vscale=4, bump=.5, bscale=20); batu = mat('batu', (.23, .22, .20), .9, var=.4, vscale=3, bump=.6, bscale=10); gelap = mat('gelap', (.010, .009, .008), .9)
import air
BT = [air.rock_mesh('umpak%d' % i, batu, 60+i, 2, (1, 1, .7)) for i in range(3)]
def panggung(x, y, rz, w=8.4, d=5.8):
    M = Mesh('panggung'); f = .72; H = f+2.45; z0 = h(x, y)+.15
    M.box(-w/2-2, w/2+2, -d/2-3, d/2+1.5, -1.6, .0, soil)
    for i in range(5):
        for j in range(4): px, py = -w/2+.12+i*(w-.24)/4, -d/2+.12+j*(d-.24)/3; M.box(px-.08, px+.08, py-.08, py+.08, .18, H, kayu)
    M.box(-w/2-.1, w/2+.1, -d/2-.1, d/2+.1, f-.16, f, kayu)
    for a, b, c, e, ax in ((-w/2, w/2, -d/2+1.35, 0, 0), (-w/2, w/2, d/2, 1, 0), (-d/2+1.35, d/2, -w/2, 0, 1), (-d/2+1.35, d/2, w/2, 1, 1)):
        for k in range(1):
            P = [(a, f), (b, f), (b, H), (a, H)]; q = [(u, c, z) if ax == 0 else (c, u, z) for u, z in P]; M.face(q if (e == 0) ^ (ax == 1) else q[::-1], bilik, [(u-a, z) for u, z in (P if (e == 0) ^ (ax == 1) else P[::-1])])
        for u in [a+(b-a)*t/4 for t in range(5)]: g = (u-.05, u+.05, c-.05, c+.05) if ax == 0 else (c-.05, c+.05, u-.05, u+.05); M.box(*g, f, H, kayu)
        for z in (f+.02, f+1.0, H-.1): g = (a, b, c-.035, c+.035) if ax == 0 else (c-.035, c+.035, a, b); M.box(*g, z, z+.08, kayu)
    fy = -d/2+1.35
    M.box(-.45, .45, fy-.05, fy-.01, f, f+1.95, kayu); M.box(-.36, .36, fy-.07, fy-.04, f+.1, f+1.85, gelap if rz > .2 else kayu)
    for c in (-2.6, 2.6):
        M.box(c-.62, c+.62, fy-.05, fy-.01, f+.95, f+2.0, gelap)
        for i in range(8): M.box(c-.58+i*.165, c-.545+i*.165, fy-.08, fy-.05, f+.95, f+2.0, kayu)
        for z in (f+.9, f+2.0): M.box(c-.7, c+.7, fy-.10, fy-.01, z, z+.07, kayu)
    for i in range(int(w/.35)): u = -w/2+.1+i*.35; (abs(u) > .75) and M.box(u-.02, u+.02, -d/2+.05, -d/2+.09, f, f+.62, kayu)
    for s in (-1, 1): M.box(*sorted((s*.75, s*w/2)), -d/2+.03, -d/2+.11, f+.60, f+.68, kayu)
    for k in range(3): M.box(-.8, .8, -d/2-.95+k*.3, -d/2-.62+k*.3, 0, .2+k*.2, kayu)
    # roof: ridge along x, steep upper part and a shallower eave
    o = 1.0; e0 = d/2+1.25; e1 = d/2*.62; zr = H+3.0; zk = H+1.15; ze = H-.18; th = .20
    pr = [(-e0, ze), (-e1, zk), (0, zr), (e1, zk), (e0, ze)]; X0, X1 = -w/2-o, w/2+o
    for (a, za), (b, zb) in zip(pr, pr[1:]):
        l = math.hypot(b-a, zb-za); n = Vector((0, -(zb-za), b-a)).normalized()*th; q = [(X0, a, za), (X1, a, za), (X1, b, zb), (X0, b, zb)]
        nn = 10; 
        for i in range(nn): xa, xb = X0+(X1-X0)*i/nn, X0+(X1-X0)*(i+1)/nn; M.face([Vector((xa, a, za))+n, Vector((xb, a, za))+n, Vector((xb, b, zb))+n, Vector((xa, b, zb))+n], ijuk)
        M.face([Vector(v) for v in q[::-1]], kayu)
        for x_, flip in ((X0, 0), (X1, 1)): v = [Vector((x_, a, za)), Vector((x_, b, zb)), Vector((x_, b, zb))+n, Vector((x_, a, za))+n]; M.face(v if flip else v[::-1], ijuk)
    for sg in (-1, 1): M.face([(X0, sg*e0, ze), (X1, sg*e0, ze), Vector((X1, sg*e0, ze))+Vector((0, sg*.08, th)), Vector((X0, sg*e0, ze))+Vector((0, sg*.08, th))][::sg*-1], ijuk)
    for x_ in (X0+.9, X1-.9): M.face([(x_, -e1, zk), (x_, e1, zk), (x_, 0, zr-.05)] if x_ > 0 else [(x_, e1, zk), (x_, -e1, zk), (x_, 0, zr-.05)], bilik, [(0, 0), (2*e1, 0), (e1, 1.8)]); M.box(x_-.05, x_+.05, -e0+.3, e0-.3, zk-.12, zk, kayu)
    M.tube([(X0-.05, 0, zr+.16), (X1+.05, 0, zr+.16)], .20, ijuk, 9)
    for x_ in (X0+.1, X1-.1):
        for s in (-1, 1): M.tube([(x_, -s*.42, zr-.35), (x_, 0, zr+.18), (x_, s*.62, zr+1.05)], [.085, .08, .05], ijuk, 7)
    ob = M.obj(); ob.location = (x, y, z0); ob.rotation_euler = (0, 0, rz)
    c, s = math.cos(rz), math.sin(rz)
    for i in range(5):
        for j in range(4): px, py = -w/2+.12+i*(w-.24)/4, -d/2+.12+j*(d-.24)/3; put(BT[(i+j) % 3], 'umpak', (x+px*c-py*s, y+px*s+py*c, z0+.07), r.uniform(0, 6), .20)
for x, y, rz in HOUSES: panggung(x, y, rz)
SM = air.mist('asap', .42, (.80, .84, .90), .5, .8, N, lo=.36, hi=.7, glow=.35); a = HOUSES[0]; air.card(SM, (a[0]+1.5, a[1]+.5, h(a[0], a[1])+5.2), 4.2, 8)
import kampung
K = kampung.Kit(False, 3); BN = [kampung.banana('pis%d' % i, K, 2.5+i*.4, i) for i in range(2)]
for i in range(15): a = HOUSES[i % 3]; t = r.uniform(.2, 2.9); put(BN[i % 2], 'pis', (a[0]+7.2*math.cos(t), a[1]+6.6*math.sin(t), h(a[0]+7.2*math.cos(t), a[1]+6.6*math.sin(t))), r.uniform(0, 6), r.uniform(.9, 1.2))
# ---- pickers
L = lib(); hat = mat('caping', (.56, .42, .20), .75, var=.35, vscale=9, bump=.8, bscale=40); rot = mat('rotan', (.34, .20, .085), .8, var=.4, vscale=14, brick=(.07, .035, .004), bump=1)
CP = Mesh('caping'); CP.tube([(0, 0, 1.58), (0, 0, 1.62), (0, 0, 1.86)], [.31, .30, .015], hat, 22, False); CP = CP.data()
KR = Mesh('keranjang'); KR.tube([(0, -.30, .86), (0, -.30, 1.28)], [.155, .215], rot, 18); KR.ball((0, -.30, 1.29), .19, tl[2], 12, (1, 1, .42)); KR = KR.data()
PK = [person('petik%d' % i, L['cloth'][c], L['pants'][i % 3], L['skins'][i % 3], L['hair'], 'walk', hijab=L['cloth'][k], phase=.6+i) for i, (c, k) in enumerate(((2, 4), (7, 0), (3, 2), (4, 7), (6, 1)))]
for i, (x, y, rz) in enumerate(((-3.4, 9.6, .5), (-5.4, 11.3, -.4), (6.9, 13.2, .9), (8.8, 16.6, -.5), (-7.2, 20.2, .2), (5.2, 24.5, 2.6), (-2.2, 27.0, -.9), (11.4, 27.5, .3))):
    z = h(x, y)-.02
    for me in (PK[i % 5], CP, KR): o = put(me, 'petik', (x, y, z), rz, .95); swing(o, N, 0, .055, 1.9+.13*i, i*1.3); swing(o, N, 2, .10, 3.1+.2*i, i)
W = folk(L, 3, 4)
for i, y in enumerate((17.0, 19.3)):
    o = put(W[i], 'jalan', (0, 0, 0), 0); c = put(CP, 'jc', (0, 0, 0), 0); k = put(KR, 'jk', (0, 0, 0), 0)
    for f in range(0, N+13, 6):
        yy = y+1.0*f/FPS; xx = path(yy)+.2*(-1)**i
        for q in (o, c, k): q.location = (xx, yy, h(xx, yy)+.02); q.rotation_euler[2] = -(path(yy+.5)-path(yy-.5)); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
# ---- drifting fog banks
for i, (x, y, w, hh, ds) in enumerate(((-18, 38, 60, 8, .26), (22, 60, 80, 13, .60), (-30, 95, 120, 20, .6), (30, 150, 180, 26, .7), (0, 260, 420, 44, .65))):
    m = air.mist('kabut%d' % i, ds, (.90, .93, .97), .045/(1+i*.5), .10, N, drift=(.9+.4*i, 0), lo=.38, hi=.70, glow=.62); air.card(m, (x, y, h(x, y)-1), w, hh)
fogkeys([(0, 24), (26, 40), (70, 220), (120, 1100), (N, 2600)])
sky(sc, n=N, drift=.05, strength=.12, dust=1.5, cloud=.8, cc=(8.2, 7.7, 7.2), lo=.44, hi=.76)
Z = lambda x, y, d: (x, y, h(x, y)+d)
camera(sc, [(0, Z(.6, -4.5, 1.75)), (.35, Z(2.2, 0, 2.3)), (.70, Z(4.0, 5.0, 5.2)), (1, Z(5.0, 9.0, 9.5))], [(0, Z(-1.0, 13, .9)), (.35, Z(-2.6, 24, 1.6)), (.70, Z(-6, 50, 5)), (1, (-4, 90, 14.0))], N, lens=27)
