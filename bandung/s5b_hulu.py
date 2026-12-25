# scene 5b: Cikapundung upstream near the forest. clear water over boulders, bamboo, soft light through the canopy
from kampung import *
import air, numpy as np
N = 72; LOOK = dict(ev=.12); sc = reset()
kit.SUN = Vector((-.42, -.10, .90)).normalized(); FOG.update(dist=170, height=16, warm=(.92, 1.0, .74), cool=(.62, .82, .70), strength=.55)
r = random.Random(77); cell = .10; nx, ny = 104, 270; X = (np.arange(nx)-nx/2+.5)*cell; Y = -4+np.arange(ny)*cell; XX, YY = np.meshgrid(X, Y, indexing='ij'); rg = np.random.default_rng(9)
mid = .8*np.sin(YY*.28); bed = .045*np.sin(XX*3.1+YY*1.7)+.04*np.sin(YY*2.9-XX*2.0)+.9*np.clip(np.abs(XX-mid)-3.2, 0, 3)**1.2
for y0, hh in ((5.0, .26), (10.5, .32), (16.5, .38)): bed += hh/(1+np.exp(-(YY-y0-.7*np.sin(XX*1.1+y0))*6))
RKP = []
for i in range(85):
    y = rg.uniform(-3.5, 22); m = .8*math.sin(y*.28); x = m+rg.uniform(-4.6, 4.6); s = rg.uniform(.16, .48)*(1.6 if abs(x-m) > 2.6 else 1.0)
    if abs(x-m) < 1.1 and y < 2.5: s *= .6
    RKP.append((x, y, s)); bed += .9*s*np.exp(-(((XX-x)**2+(YY-y)**2)/(.62*s)**2)**1.6)
R = air.River(bed, cell, .30, .010); lv = sum(hh/(1+np.exp(-(YY-y0)*4)) for y0, hh in ((5.0, .26), (10.5, .32), (16.5, .38))); R.h = np.maximum(0, .30+lv+YY*.010-YY*0-R.b+0).astype(np.float32); R.in_h = R.h[:, -1].copy(); R.out_h = R.h[:, 0].copy(); R.vin = 1.0; dt = 1/FPS/4
wm = air.water_mat('jernih', N, rough=.02, clear=.93, rip=(3.6, .72), flow=(0, -1.3), foamc=(.86, .90, .90)); WS, co = air.sheet('air', nx, ny, X[0], Y[0], cell, wm); GREEN = np.zeros((nx, ny, 3), np.float32)+np.array((.09, .17, .13), np.float32)
for _ in range(int(45/dt)):
    R.step(dt)
    if _ % int(5/dt) == 0: print('STAT depth', round(_*dt), [round(float(R.h[40:64, a:a+20].mean()), 3) for a in range(20, 240, 40)])
state = dict(f=-24)
def tick(f):
    while state['f'] < f:
        state['f'] += 1
        for k in range(4): R.step(dt); R.foam = R.carry(R.foam, dt)*.97
        S = R.b+R.h; sp = np.hypot(R.u, R.v); gz = np.abs(np.gradient(S, cell, axis=1))+np.abs(np.gradient(S, cell, axis=0)); R.foam = np.clip(R.foam+.22*np.clip(gz*sp-.28, 0, 1), 0, 1)
    air.fill(WS, co, (R.b+np.where(R.h > .010, R.h, -.04)).astype(np.float32), GREEN, R.foam)
rk = mat('hrock', (.135, .142, .125), .9, var=.6, vscale=3.4, color2=(.045, .070, .018), bump=1, bscale=11); wetrk = mat('hwet', (.052, .056, .050), .5, var=.6, vscale=3.6, color2=(.105, .108, .092), bump=.7, bscale=9); gravel = mat('gravel', (.105, .082, .050), .75, var=.7, vscale=14, color2=(.034, .032, .020), bump=1, bscale=30)
BD, bc = air.sheet('dasar', nx, ny, X[0], Y[0], cell, gravel); air.fill(BD, bc, R.b-.03)
RK = [air.rock_mesh('rk%d' % i, rk if i < 4 else wetrk, i+20, 5, rough=.33) for i in range(8)]; PB = [air.rock_mesh('pb%d' % i, (wetrk, rk)[i % 2], i+50, 2, rough=.18) for i in range(4)]
at = lambda x, y: float(R.b[int(np.clip((x-X[0])/cell, 0, nx-1)), int(np.clip((y-Y[0])/cell, 0, ny-1))])
for i, (x, y, s) in enumerate(RKP): put(RK[i % 8], 'rk', (x, y, at(x, y)-.62*s), r.uniform(0, 6), s*r.uniform(1.0, 1.2))
for i in range(15000): x, y = r.uniform(-4.9, 4.9), -3.5+24.5*r.random()**1.5; put(PB[i % 4], 'pb', (x, y, at(x, y)-.01), r.uniform(0, 6), min(.16, .018+r.expovariate(30)))
# banks climbing into the forest
gm = mat('floor', (.040, .062, .014), .95, var=.5, vscale=1.4, color2=(.060, .042, .022), bump=1, bscale=14); lf = [mat('hl%d' % i, c, .45, trans=.45, rand=.25) for i, c in enumerate(((.045, .13, .018), (.085, .20, .025), (.13, .24, .035), (.03, .09, .018)))]; bark = mat('hbark', (.12, .10, .075), .95, var=.5, vscale=3, color2=(.06, .08, .03), bump=1, bscale=12); bam = mat('bambu', (.17, .23, .045), .4, var=.4, vscale=2); dry = mat('hdry', (.24, .16, .06), .8, trans=.25)
G = Mesh('tebing')
from mathutils import noise
def gh(x, y): m = .8*math.sin(y*.28); a = max(0, abs(x-m)-3.7); return .25+.85*a**.92+y*.045+.5*noise.noise(Vector((x*.3, y*.3, 0)))*min(1, a)-.35*(a < .01)
for s in (-1, 1):
    n = 34; V = [[(s*(3.9+i*1.0+(i*i)*.012), -8+j*1.0, gh(s*(3.9+i*1.0+i*i*.012), -8+j*1.0)) for j in range(70)] for i in range(n)]
    for i in range(n-1):
        for j in range(69): G.face([V[i][j], V[i+1][j], V[i+1][j+1], V[i][j+1]][::s], gm, smooth=True)
G.obj(True)
def semak(name, mats, n, R0, H, ls, seed):
    # loose undergrowth: real leaf outlines folded along the midrib, facing outwards from a lumpy dome
    q = random.Random(seed); M = Mesh(name); Z_ = Vector((0, 0, 1)); lob = [(q.uniform(0, 6.28), q.uniform(.1, .7)*R0, q.uniform(.45, 1)*H, q.uniform(.28, .5)) for _ in range(9)]
    for i in range(n):
        a0, d0, h0, k0 = lob[i % 9]; v = Vector((q.gauss(0, 1), q.gauss(0, 1), abs(q.gauss(.2, .9)))).normalized(); c = Vector((math.cos(a0)*d0, math.sin(a0)*d0, h0*.55))+v*k0*R0*1.25*q.uniform(.75, 1.05); c.z = max(.02, c.z)
        a = (v*.55+Vector((q.gauss(0, .55), q.gauss(0, .55), q.gauss(-.15, .35)))).normalized(); b = a.cross(Z_+v*.3).normalized(); u_ = b.cross(a).normalized(); L = ls*q.uniform(.6, 1.45); w = L*q.uniform(.22, .32); m1, m2, tp = c+a*L*.33-u_*L*.02, c+a*L*.68-u_*L*.05, c+a*L-u_*L*.16; up_ = u_*w*.30; mt = q.choice(mats)
        for sg in (-1, 1): e1, e2 = c+a*L*.30+b*w*sg+up_, c+a*L*.68+b*w*.72*sg+up_*.6-u_*L*.04; M.face([c, m1, e1][::sg], mt); M.face([m1, m2, e2, e1][::sg], mt); M.face([m2, tp, e2][::sg], mt)
    return M.data()
FN = [palm('pakis%d' % i, bark, lf[i % 3], dry, .16, 13, L=.95+.2*i, seed=i, trunk=.05) for i in range(3)]; TF = [tuft('tf%d' % i, lf[:3], 110, .55, .55, .016, i, .9) for i in range(3)]; BS = [semak('bs%d' % i, [lf[1], lf[0], lf[0], lf[3]], 2600, .75, .85, .085, 90+i) for i in range(3)]
for i in range(1500): s = r.choice((-1, 1)); y = r.uniform(-6, 40); x = .8*math.sin(y*.28)+s*(3.5+r.expovariate(.42)); put((FN+TF+TF+BS)[r.randrange(12)], 'ru', (x, y, gh(x, y)-.05), r.uniform(0, 6), r.uniform(.6, 1.5))
# bamboo clumps leaning over the stream
def bamboo(name, seed, n=26):
    q = random.Random(seed); M = Mesh(name)
    for i in range(n):
        a, h = q.uniform(0, 6.28), q.uniform(8, 13); b = Vector((math.cos(a), math.sin(a), 0)); p0 = b*q.uniform(.1, .75); ln = q.uniform(.7, 3.2); pt = [p0+b*ln*(t/12)**2.1+Vector((0, 0, h*(t/12)*(1-.09*(t/12)**2))) for t in range(13)]; M.tube(pt, [.05*(1-.07*t)*(1.12 if t % 2 else 1) for t in range(13)], bam if q.random() < .8 else dry, 7, False)
        for t in range(5, 13):
            for _ in range(11):
                d = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(-.35, .4))).normalized(); o = pt[t]+d*q.uniform(.1, .9); w = d.cross(Vector((0, 0, 1))).normalized()*.022; L = q.uniform(.18, .32); M.face([o, o+d*L*.35+w, o+d*L+Vector((0, 0, -.06)), o+d*L*.35-w], q.choice(lf))
    return M.data()
BB = [bamboo('bb%d' % i, i) for i in range(3)]
for i in range(26): s = r.choice((-1, 1)); y = r.uniform(3, 38); x = s*r.uniform(6.6, 14); put(BB[i % 3], 'bb', (x, y, gh(x, y)-.2), r.uniform(0, 6), r.uniform(.8, 1.15))
TR = [tree('htr%d' % i, bark, lf[(3, 0, 1)[i]], h, seed=130+i, spread=s, lsize=.21, leaves=30000) for i, (h, s) in enumerate(((17, 9), (14, 8), (20, 10)))]
for i in range(60): s = r.choice((-1, 1)); y = r.uniform(-4, 62); x = s*r.uniform(11, 32); put(TR[i % 3], 'ht', (x, y, gh(x, min(y, 60))-.4), r.uniform(0, 6), r.uniform(.8, 1.2))
for i in range(16): put(TR[i % 3], 'ht', (r.uniform(-20, 20), r.uniform(56, 84), 1.5), r.uniform(0, 6), 1.1)
for i in range(4): c = air.card(air.mist('sinar%d' % i, .20, (1, .95, .80), .16, .05, N, lo=.40, hi=.8, glow=.6), (r.uniform(-4, 4), 12+i*7, 0), 22, 10)
# two children wading, a parent on the bank
M = lib(); F = [person('an%d' % i, M['cloth'][(i*3+2) % 8], M['pants'][i % 3], M['skins'][i % 3], M['hair'], 'stand') for i in range(3)]
put(F[0], 'an', (-1.0, 9.4, at(-1.0, 9.4)-.05), 2.6, .72); put(F[1], 'an', (.3, 9.9, at(.3, 9.9)-.05), 3.6, .66); put(F[2], 'an', (-3.2, 10.2, gh(-3.2, 10.2)), -1.9, .97)
sky(sc, n=N, strength=.20, dust=1.0, cloud=.5, cc=(8, 8.2, 8), size=1.2)
camera(sc, [(0, (.5, -3.4, .95)), (1, (.15, .6, 1.35))], [(0, (.1, 6, .35)), (1, (-.2, 11, .75))], N, lens=25)
