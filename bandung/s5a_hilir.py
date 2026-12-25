# scene 5a: Cikapundung downstream. dense brick kampung behind tall stone walls, water dyed by factory waste: red, green, then murky brown
from kampung import *
import air, numpy as np
N = 120; LOOK = dict(ev=.3); sc = reset()
kit.SUN = Vector((-.42, -.38, .80)).normalized(); FOG.update(dist=260, height=25, warm=(1.0, .88, .70), cool=(.66, .73, .80), strength=.85)
K = Kit(False, 15); r = K.r; M = K.M; W = 5.2   # half width of the channel
# ---- water: solver over a bed with boulders and a low weir
cell = .14; nx, ny = int(2*W/cell), 330; X = (np.arange(nx)-nx/2+.5)*cell; Y = -6+np.arange(ny)*cell; XX, YY = np.meshgrid(X, Y, indexing='ij'); rg = np.random.default_rng(4)
bed = .10*np.cos(XX*1.1)*0+.05*np.sin(XX*2.1+YY*.7)+.05*np.sin(YY*1.7-XX*.9)+.32*np.clip(np.abs(XX)/W-.72, 0, 1)*3.0
RKP = []
for i in range(64):
    x, y = rg.uniform(-W+.3, W-.3), rg.uniform(-5, 39); s = rg.uniform(.22, .62)*(1.25 if abs(x) > 3.3 else .85); RKP.append((x, y, s)); bed += .95*s*np.exp(-(((XX-x)**2+(YY-y)**2)/(.62*s)**2)**1.6)
weir = .42*(1/(1+np.exp(-(YY-17.5)*5))); bed += weir
R = air.River(bed, cell, .42, .006); R.h = np.maximum(0, R.b*0+np.maximum(R.surf, 0)+weir-R.b).astype(np.float32); R.in_h = R.h[:, -1].copy(); R.out_h = R.h[:, 0].copy(); R.vin = .95; dt = .5*cell/math.sqrt(9.81*1.1); dt = 1/FPS/max(3, math.ceil(1/FPS/dt)); sub = round(1/FPS/dt)
def lini(*c): return np.array(c, np.float32)
RED, GRN, BRN, MUD = lini(.34, .012, .016), lini(.012, .20, .050), lini(.115, .068, .030), lini(.15, .098, .050)
def inflow(f):
    """colour of the water coming from the factories upstream, by frame; two outfalls mix unevenly"""
    e = lambda a, b: ease((f-a)/(b-a)); c = RED*(1-e(8, 34))+GRN*e(8, 34); return c*(1-e(52, 84))+BRN*e(52, 84)
z0 = -3.25; wm = air.water_mat('waste', N, rough=.07, rip=(2.6, .5), flow=(0, -1.5), foamc=(.62, .55, .44)); WS, co = air.sheet('sungai', nx, ny, X[0], Y[0], cell, wm, z0)
for _ in range(int(40/dt)):
    R.step(dt)
    if _ % int(5/dt) == 0: print('STAT depth', round(_*dt), [round(float(R.h[:, a:a+20].mean()), 3) for a in range(10, ny-20, 40)])      # let the current settle first
TB = np.stack([inflow(q) for q in range(-60, 200)]); dye = np.zeros((nx, ny, 3), np.float32)+RED; cache = []
def frame(f):
    global dye
    for k in range(sub):
        R.step(dt); dye = R.carry(dye, dt); R.foam = R.carry(R.foam, dt)*.985
    sp = np.hypot(R.u, R.v); gz = np.abs(np.gradient(R.b+R.h, cell, axis=1))+np.abs(np.gradient(R.b+R.h, cell, axis=0)); R.foam = np.clip(R.foam+.10*np.clip(gz*sp-.42, 0, 1), 0, 1)
    # the whole reach shifts with the factory release, stronger upstream and along the outfall side
    tgt = np.stack([np.interp(f-10+YY*.8+5*np.sin(XX*.8+YY*.3), np.arange(-60, 200), TB[:, c]) for c in range(3)], -1)
    dye += (tgt-dye)*.10; mud = np.clip(.18+.22*np.sin(XX*1.3+YY*.5+R.v), 0, .45)[..., None]; return (R.b+np.where(R.h > .012, R.h, -.05)+z0).astype(np.float32), (dye*(.70, .66, .80)*(1-mud*.6)+MUD*mud*.6).astype(np.float32), R.foam.copy()
state = dict(f=-30)
def tick(f):
    while state['f'] < f: state['f'] += 1; state['q'] = frame(state['f'])
    z, d, fo = state['q']; air.fill(WS, co, z, d, fo)
# ---- bed, rocks, banks
rk = mat('krock', (.13, .115, .095), .75, var=.45, vscale=2.2, bump=.7, bscale=7, wet=None); silt = mat('silt', (.075, .058, .038), .55, var=.4, vscale=1.2, bump=.5, bscale=6)
BD, bc = air.sheet('dasar', nx, ny, X[0], Y[0], cell, silt, z0); air.fill(BD, bc, R.b+z0-.03)
RK = [air.rock_mesh('rk%d' % i, rk, i, 4) for i in range(6)]
for i, (x, y, s) in enumerate(RKP):
    j = int(np.clip((y-Y[0])/cell, 0, ny-1)); put(RK[i % 6], 'rk', (x, y, z0+R.b[int(np.clip((x-X[0])/cell, 0, nx-1)), j]-.62*s), r.uniform(0, 6), s*r.uniform(.95, 1.15))
far = Mesh('far'); mudw = mat('mudw', (.13, .083, .042), .12, bump=.4, bscale=2); far.face([(-W, 40.0, z0+1.02), (W, 40.0, z0+1.02), (W, 140, z0+1.5), (-W, 140, z0+1.5)], mudw); far.obj()
K.stone = stones('batukali', (.19, .175, .15), (.30, .275, .235), (.23, .225, .21), 2.3)
moss = mat('moss', (.055, .095, .022), .95, var=.5, vscale=2, bump=.8, bscale=25); stain = mat('stain', (.06, .055, .045), .8, var=.5, vscale=1.5)
B = Mesh('bank'); L0, L1 = -9, 140
for s in (-1, 1):
    a = s*W; b = s*(W+.45); B.face([(a, L0, z0-1), (a, L1, z0-1), (b, L1, .55), (b, L0, .55)][::s], K.stone, [(0, 0), (L1-L0, 0), (L1-L0, 4.8), (0, 4.8)]); B.box(*sorted((s*(W+.38), s*(W+.85))), L0, L1, .50, .72, K.conc); B.box(*sorted((s*(W+.8), s*(W+60))), L0, L1, -.5, .38, K.conc)
    for i in range(48): y = L0+i*3.0; B.box(*sorted((s*(W+.52), s*(W+.62))), y, y+.09, .72, 1.62, M['iron'])
    for z in (1.18, 1.60): B.tube([(s*(W+.57), L0, z), (s*(W+.57), L1, z)], .025, M['iron'], 6)
    for i in range(16):   # drain pipes with a dark stain under them
        y = r.uniform(-4, 60); z = r.uniform(-1.6, -.5); t = (z-z0+1)/(4.8); xx = s*(W+.45*t); B.tube([(xx+s*.3, y, z), (xx-s*.35, y, z-.03)], .09, K.tank[2] if i % 2 else K.w[3], 10); B.face([(xx-s*.012, y-.12, z-.05), (xx-s*.012, y+.12, z-.05), (s*W-s*.0, y+.3, z0+.2), (s*W, y-.3, z0+.2)], stain)
B.obj()
# big outfall on the left bank that pours dye
O = Mesh('outfall'); O.tube([(-W-.9, 11, -1.35), (-W+.55, 11, -1.42)], .46, K.conc, 22, False); O.tube([(-W-.9, 11, -1.35), (-W+.54, 11, -1.42)], .38, M['dark'], 22); O.obj()
pour = mat('pour', (.30, .012, .016), .06, spec=.7, bump=.7, bscale=5); pb = pour.node_tree.nodes['Principled BSDF'].inputs['Base Color']
for l in list(pour.node_tree.links):
    if l.to_socket == pb: pour.node_tree.links.remove(l)
for f in range(0, N+1, 4): c = inflow(f+2); pb.default_value = (*[float(v) for v in c], 1); pb.keyframe_insert('default_value', frame=f)
P = Mesh('jet'); prev = None
for i in range(15):
    t = i/14*.60; cx, cz = -W+.5+1.15*t, -1.66-4.9*t*t; wd = .30-.06*i/14; ring = [(cx+.10*math.sin(q)*(1-.3*i/14), 11+wd*math.cos(q)*(1+.10*math.sin(q*5+i)), cz+.10*math.cos(q*3)*.3) for q in [2*pi*k/18 for k in range(18)]]
    if prev:
        for k in range(18): P.face([prev[k], prev[(k+1) % 18], ring[(k+1) % 18], ring[k]], pour, smooth=True)
    prev = ring
P.obj(True)
# weeds in the wall and on the silt
WD = [bush('weed%d' % i, [K.lf[0], K.lf[1], K.lf[1]], 700, .6, .6, .5, .10, 40+i) for i in range(3)]; GR = [tuft('gr%d' % i, [K.lf[1], K.lf[0], K.dry], 120, .5, .7, .018, i, .8) for i in range(3)]
for _ in range(150): s = r.choice((-1, 1)); y = r.uniform(-6, 70); z = r.uniform(z0+.3, .4) if r.random() < .6 else z0+.45; put(r.choice(WD+GR), 'wd', (s*(W+.08+.45*(z-z0+1)/4.8-.1), y, z), r.uniform(0, 6), r.uniform(.3, .95))
for _ in range(110): s = r.choice((-1, 1)); put(r.choice(GR), 'gr', (s*r.uniform(4.2, 5.1), r.uniform(-5, 38), z0+.42), r.uniform(0, 6), r.uniform(.5, 1.2))
# ---- houses, both banks, two rows
for s in (-1, 1):
    y = -8.0
    while y < 118:
        w = r.uniform(3.8, 6.4); K.house(s*(W+2.05), y+w/2, .38, w-.05, r.uniform(5, 7), r.choice((1, 2, 2, 2, 3)), rz=-s*pi/2 if s < 0 else pi/2, rail=True); y += w+(r.uniform(.8, 1.3) if r.random() < .2 else 0)
    for i in range(20): K.house(s*(W+10.5+r.uniform(0, 2)), -6+i*6.4, .38, 6.1, 6.5, r.choice((2, 2, 3, 3)), rz=pi/2*s)
for o in bpy.data.objects:
    if o.name.startswith('rumah') and abs(o.location.x) < W+3: o.rotation_euler[2] = -pi/2 if o.location.x > 0 else pi/2   # fronts look at the river
for o in bpy.data.objects:
    if o.name.startswith('rumah') and abs(o.location.x) >= W+3: o.rotation_euler[2] = -pi/2 if o.location.x > 0 else pi/2
# laundry over the wall railing, people on both walkways
for i in range(26): s = -1 if i % 2 else 1; y = -4+i*2.6; L = r.uniform(2.2, 3.4); K.laundry((s*(W+(.95 if i % 3 else .72)), y, 2.35), (s*(W+(.95 if i % 3 else .72)), y+L, 2.35))
F = folk(M, 9, 3)
for i in range(12): s = r.choice((-1, 1)); h = r.choice((0, pi)); walk(F[i % 9], s*(W+1.35+r.uniform(-.2, .3)), r.uniform(2, 60), .38, h, N, r.uniform(.8, 1.25), 0, r.uniform(.92, 1))
ST = [person('stand%d' % i, M['cloth'][(i*3+1) % 8], M['pants'][i % 3], M['skins'][i % 3], M['hair'], 'stand', hijab=M['cloth'][(i+4) % 8] if i % 2 else None) for i in range(4)]
for i, (s, y) in enumerate(((-1, 9), (-1, 9.7), (1, 15), (1, 24), (-1, 27))): put(ST[i % 4], 'st', (s*(W+.92), y, .38), -pi/2*s*-1, .97)
# footbridge with traffic
J = Mesh('jembatan'); yb = 33.0
J.box(-W-1, W+1, yb-1.1, yb+1.1, .72, 1.0, K.conc)
for q in (-1, 1):
    J.box(-W-1, W+1, yb+q*.9-.12, yb+q*.9+.12, .30, .72, K.conc)
    for z in (1.5, 2.0): J.tube([(-W-1, yb+q*1.03, z), (W+1, yb+q*1.03, z)], .032, K.w[0], 8)
    for i in range(12): x = -W-.9+i*(2*W+1.8)/11; J.tube([(x, yb+q*1.03, 1.0), (x, yb+q*1.03, 2.03)], .028, K.w[0], 8)
J.obj()
for i in range(4): h = 1 if i % 2 else -1; walk(F[(i*2+1) % 9], -4+i*2.4, yb+.3*h, 1.0, -pi/2*h, N, 1.1, 60)
bk, rd, _ = traffic(M); q0 = put(bk[1], 'b', (-5.5, yb-.35, 1.0), -pi/2, 1); q1 = put(rd[2], 'r', (-5.5, yb-.35, 1.0), -pi/2, 1)
for o in (q0, q1): move(o, (2.6, 0, 0), N, 0)
# floating rubbish: bottles, bags and foam plastic
G = [Mesh('trash%d' % i) for i in range(4)]; G[0].tube([(0, -.11, 0), (0, .07, 0), (0, .10, 0), (0, .13, 0)], [.035, .035, .014, .014], mat('pet', (.55, .68, .70), .12, trans=.4), 10); G[1].ball((0, 0, 0), .10, mat('bagw', (.62, .62, .60), .35, trans=.4, bump=.9, bscale=12), 12, (1.3, 1, .45)); G[2].box(-.12, .12, -.09, .09, -.03, .05, mat('foamb', (.72, .70, .64), .7)); G[3].ball((0, 0, 0), .09, mat('bagr', (.55, .05, .06), .35, trans=.3, bump=.9, bscale=12), 12, (1.4, .9, .4)); G = [g.data() for g in G]
for i in range(26): x, y = r.uniform(-3.8, 3.8), r.uniform(0, 40); o = put(G[i % 4], 'tr', (x, y, z0+.44+(.42 if y > 17.5 else 0)), r.uniform(0, 6), r.uniform(.8, 1.3)); move(o, (0, -r.uniform(.5, .9) if y < 14 or y > 24 else 0, 0), N); swing(o, N, 0, .16, 1.3, i); swing(o, N, 1, .12, 1.7, i)
for i in range(26): s = r.choice((-1, 1)); put(G[r.randrange(4)], 'tr', (s*r.uniform(4.3, 5.0), r.uniform(-3, 36), z0+.52), r.uniform(0, 6), 1.2)
# overhead wires and trees behind the roofs
C = Mesh('kabel')
for i in range(6):
    y = 6+i*15
    for q in range(3): a, b = Vector((-W-2, y+q*.3, 6.2+q*.2)), Vector((W+2, y+3+q*.2, 6.6+q*.15)); C.tube([a.lerp(b, t/12)-Vector((0, 0, 1.6*t/12*(1-t/12))) for t in range(13)], .012, M['black'], 4, False)
C.obj()
TR = [tree('ktr%d' % i, K.bark, K.lf[i % 3], h, seed=80+i, spread=s, lsize=.2, leaves=24000) for i, (h, s) in enumerate(((13, 8), (11, 7)))]
for _ in range(34): s = r.choice((-1, 1)); put(r.choice(TR), 'kt', (s*r.uniform(W+15, W+42), r.uniform(4, 130), .3), r.uniform(0, 6), r.uniform(.8, 1.15))
for i in range(5): put(TR[i % 2], 'kt', (r.uniform(-9, 9), 134+i*3, 0), i, 1.2)
sky(sc, n=N, drift=.02, strength=.12, dust=2.2, cloud=.9, cc=(8.2, 7.9, 7.4), lo=.38, hi=.70)
camera(sc, [(0, (.6, -4.6, -.9)), (.5, (.2, -.6, -.25)), (1, (-.3, 3.2, .75))], [(0, (-.7, 10, -2.55)), (.5, (-.5, 15, -2.35)), (1, (0, 21, -2.0))], N, lens=24)
