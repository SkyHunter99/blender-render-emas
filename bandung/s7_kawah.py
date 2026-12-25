# scene 7: Kawah Putih. one slow slide along the shore while the lake turns white, turquoise, green, blue with weather and sulphur
from anim import *
import air, numpy as np
from mathutils import noise
pi = math.pi; N = 192; LOOK = dict(ev=-.30); sc = reset(); r = random.Random(33)
kit.SUN = Vector((-.66, .10, .60)).normalized(); FOG.update(dist=60, height=60, cam=10, warm=(.95, .95, .92), cool=(.80, .86, .90), strength=1.05)
CX, CY = 0.0, 104.0
def shore(a): return 84+7*math.sin(2*a+.6)+5*math.sin(3*a-1.1)+3*math.sin(7*a+.4)+1.2*math.sin(17*a)+.6*math.sin(31*a+1)
def wall(a):   # how high the rim is in this direction; low on the viewer's side
    v = .5+.5*math.sin(a); return 13+68*v**.8*(1+.22*math.sin(3.1*a+.7)+.13*math.sin(8*a))
def ground(a, q):   # q = metres outside the shoreline
    w = wall(a); mud = 9+13*(.5-.5*math.sin(a))+4*math.sin(5*a); c = Vector((math.cos(a)*2.2, math.sin(a)*2.2, q*.03))
    lo = .045*q+.10*noise.noise(Vector((math.cos(a)*30, math.sin(a)*30, q*.35))); t = max(0, q-mud)
    n = noise.fractal(Vector((math.cos(a)*5, math.sin(a)*5, q*.045)), 1, 2.1, 6); sa_ = lambda v: math.sqrt(v*v+.010)-.05; gul = sa_(noise.noise(Vector((a*13, 0, q*.012))))+.5*sa_(noise.noise(Vector((a*31, 3, q*.03))))
    s = 1-math.exp(-(t/(16+30*(.5-.5*math.sin(a))))**1.35); return lo+w*s*(1+.20*n)-s*(1-s*.75)*w*.42*gul+max(0, t-60)*.10
# ---- crater mesh with painted zones
NA, NQ = 1800, 250; qs = [float(v) for v in np.concatenate([np.linspace(-3, 7, 40, endpoint=False), np.linspace(7, 82, 170, endpoint=False), np.geomspace(82, 227, 41)])]
A = np.linspace(0, 2*pi, NA, endpoint=False); SH = np.array([shore(a) for a in A]); P = np.zeros((NA, NQ+1, 3), np.float32)
for i, a in enumerate(A):
    ca, sa = math.cos(a), math.sin(a)
    for j, q in enumerate(qs): R_ = SH[i]+q; P[i, j] = (CX+R_*ca, CY+R_*sa, ground(a, q) if q > 0 else q*.14)
def norms(P):
    n_ = np.cross(np.roll(P, -1, 0)-np.roll(P, 1, 0), np.gradient(P, axis=1)); return n_/(np.linalg.norm(n_, axis=2, keepdims=True)+1e-9)
# broken rock relief on the steep faces: buttresses, ledges and small blocks, pushed out sideways
st = 1-np.clip((np.abs(norms(P)[..., 2])-.40)/.35, 0, 1); st = st*st*(3-2*st); RL = np.zeros((NA, NQ+1), np.float32); S_ = np.sin(A)
for i in range(NA):
    if S_[i] < -.25: continue
    ca, sa = math.cos(A[i]), math.sin(A[i])
    for j in range(40, NQ+1):
        if st[i, j] > .02:
            v = Vector(P[i, j].tolist()); d1 = noise.ridged_multi_fractal(Vector((v.x*.075, v.y*.075, v.z*.045)), 1.0, 2.1, 5, 1.0, 2.0); d2 = noise.noise(Vector((v.x*.05, v.y*.05, v.z*.42+3*noise.noise(v*.06)))); d3 = noise.fractal(v*.55, .9, 2.0, 3)
            RL[i, j] = (d1-1.1)*2.6+d2*1.5+d3*.75; k = float(st[i, j])*float(RL[i, j]); P[i, j] += (-ca*k, -sa*k, .15*k)
print('STAT relief', float(RL.min()), float(RL.max()), float(RL.std()))
dx = np.roll(P, -1, 0)-np.roll(P, 1, 0); dy = np.gradient(P, axis=1); nr = np.cross(dx, dy); nr /= np.linalg.norm(nr, axis=2, keepdims=True)+1e-9; up = np.abs(nr[..., 2]); Z = P[..., 2]; Q = np.array(qs)[None, :]
rg = np.random.default_rng(2)
def nz(sx, seed):
    g = rg.normal(size=(NA, NQ+1)); f = np.fft.fft2(g); ka, kq = np.fft.fftfreq(NA)*NA, np.fft.fftfreq(NQ+1)*(NQ+1); f *= np.exp(-((ka[:, None]/(sx*4))**2+(kq[None, :]/(sx*2.2))**2)); v = np.real(np.fft.ifft2(f)); return v/v.std()
c = lambda *v: np.array(v, np.float32); ss = lambda x, a, b: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1))
sulf, pale, ash, brown, moss = c(.42, .40, .13), c(.50, .49, .40), c(.27, .25, .215), c(.115, .092, .068), c(.040, .070, .020)
n1, n2 = nz(9, 1), nz(22, 2); C = np.zeros((NA, NQ+1, 3), np.float32)+pale; mix = lambda C, k, t: C*(1-t[..., None])+k*t[..., None]
C = mix(C, sulf, ss(n1, -.4, 1.1)*(1-ss(Q, 5, 26))*np.ones_like(n1)); C = mix(C, c(.24, .235, .10), (1-ss(Q, 0, 2.2))*np.ones_like(n1)*.85); C = mix(C, ash, ss(Z+n1*3, 6, 20)); C = mix(C, brown, ss(n2+(1-up)*1.4+n1*.5, .3, 1.6)*ss(Z, 5, 14)*.9); C = mix(C, c(.40, .385, .33), ss(n1-n2*.3, 1.0, 1.9)*ss(Z, 4, 12)*(1-ss(Z, 45, 62))*.7); C = mix(C, moss, ss(Z+n1*7+up*26-13, 42, 62)); C = mix(C, moss, ss(n2, .5, 1.3)*ss(Z, 14, 30)*ss(up, .45, .75)*.9)
crv = st*np.clip(RL/3.2, -1, 1); C = C*(1+.42*crv)[..., None]
me = bpy.data.meshes.new('kawah'); ix = lambda i, j: (i % NA)*(NQ+1)+j; f = [(ix(i, j), ix(i, j+1), ix(i+1, j+1), ix(i+1, j)) for i in range(NA) for j in range(NQ)]; me.from_pydata(P.reshape(-1, 3).tolist(), [], f)
at = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); cc = np.ones((NA*(NQ+1), 4), np.float32); cc[:, :3] = C.reshape(-1, 3); at.data.foreach_set('color', cc.ravel()); me.polygons.foreach_set('use_smooth', [True]*len(f)); me.uv_layers.new(name='uv')
cm = mat('crater', (.3, .3, .3), .88, bump=.9, bscale=1.6); X, L = cm.node_tree.nodes, cm.node_tree.links; bs = X['Principled BSDF']; ga = X.new('ShaderNodeAttribute'); ga.attribute_name = 'tint'; geo = X.new('ShaderNodeNewGeometry')
fn = X.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value = 1.7; fn.inputs['Detail'].default_value = 9; fn.inputs['Roughness'].default_value = .65; L.new(geo.outputs['Position'], fn.inputs[0]); mr = X.new('ShaderNodeMapRange'); L.new(fn.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .62; mr.inputs[4].default_value = 1.22
hs = X.new('ShaderNodeHueSaturation'); L.new(ga.outputs['Color'], hs.inputs['Color']); L.new(mr.outputs[0], hs.inputs['Value']); L.new(hs.outputs[0], bs.inputs['Base Color'])
# dried mud cracks near the water, coarse rock relief elsewhere
vo = X.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.15; L.new(geo.outputs['Position'], vo.inputs[0]); vr = X.new('ShaderNodeMapRange'); L.new(vo.outputs[0], vr.inputs[0]); vr.inputs[2].default_value = .055
b2 = X.new('ShaderNodeBump'); b2.inputs['Distance'].default_value = .07; b2.inputs['Strength'].default_value = .55; L.new(vr.outputs[0], b2.inputs['Height']); ob = [q for q in X if q.type == 'BUMP' and q != b2][0]; ob.inputs['Distance'].default_value = .35; L.new(ob.outputs[0], b2.inputs['Normal']); L.new(b2.outputs[0], bs.inputs['Normal'])
me.materials.append(cm); put(me, 'kawah')
def gz(x, y): a = math.atan2(y-CY, x-CX); return ground(a, math.hypot(x-CX, y-CY)-shore(a))
def qd(x, y): return math.hypot(x-CX, y-CY)-shore(math.atan2(y-CY, x-CX))
# ---- lake: colour front carried by a swirling 2-D flow
n = 300; cell = .72; wm = air.water_mat('danau', N, rough=.10, rip=(1.1, .16), flow=(.25, -.2), foamc=(.8, .85, .8), spec=.45); WS, co = air.sheet('danau', n, n, CX-n*cell/2, CY-n*cell/2, cell, wm, 0.0)
XX, YY = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); PX, PY = CX-n*cell/2+XX*cell, CY-n*cell/2+YY*cell; ang = np.arctan2(PY-CY, PX-CX); SHO = 84+7*np.sin(2*ang+.6)+5*np.sin(3*ang-1.1)+3*np.sin(7*ang+.4); depth = np.clip((SHO-np.hypot(PX-CX, PY-CY))/70, 0, 1)
KEYS = [(0, (.62, .70, .66)), (30, (.62, .70, .66)), (62, (.09, .50, .47)), (88, (.075, .47, .45)), (112, (.115, .37, .13)), (134, (.10, .34, .115)), (160, (.022, .20, .42)), (260, (.018, .185, .42))]
kt = np.array([k for k, _ in KEYS], float); kc = np.array([v for _, v in KEYS], np.float32); step = air.stir(n, N, seed=6)
g0 = np.random.default_rng(5).normal(size=(n, n)); fr = np.fft.fftfreq(n)*n; K2 = fr[:, None]**2+fr[None, :]**2; src = np.real(np.fft.ifft2(np.fft.fft2(g0)*np.exp(-K2/18.0))); src /= src.std(); q = src.copy(); milk = np.real(np.fft.ifft2(np.fft.fft2(g0[::-1])*np.exp(-K2/160.0))); milk /= milk.std(); state = dict(f=-60)
def tick(f):
    global q, milk
    while state['f'] < f:
        state['f'] += 1; ad = step(.62); q = ad(q); milk = ad(milk); q += (src-q)*.010; q /= max(1.0, q.std())
    t = np.clip(f+q*13-(1-depth)*8+4, 0, 259); D = np.stack([np.interp(t, kt, kc[:, k]) for k in range(3)], -1); w = np.clip((1-depth*7), 0, 1)[..., None]*.40; D = D*(1-w)+np.array((.60, .66, .46))*w; D = D*(1+.05*milk[..., None]); air.fill(WS, co, None, D.astype(np.float32), np.zeros((n, n)))
# ---- vegetation: dead and living cantigi on the shore, forest on the rim
dead = mat('mati', (.055, .045, .038), .9, var=.4, vscale=4, bump=.7, bscale=18); lv = [mat('ct%d' % i, c_, .5, trans=.3, rand=.25) for i, c_ in enumerate(((.045, .080, .020), (.20, .050, .020), (.070, .105, .030)))]
DT = [tree('mati%d' % i, dead, dead, 3.4+i*.5, 2.4, 0, .1, seed=300+i) for i in range(4)]; CT = [tree('cantigi%d' % i, dead, lv[(0, 2, 1)[i]], 2.6+i*.3, 3.0, 7000, .075, seed=310+i) for i in range(3)]
FT = [tree('rimba%d' % i, dead, lv[2*(i % 2)], 10+i*2, 7, 9000, .30, seed=320+i) for i in range(4)]
TREES = ((-9.5, 14.5, 0, 1.25), (-12.5, 11.0, 1, 1.0), (13.5, 13.0, 2, 1.15), (17, 17.5, 3, 1.0), (-19, 18, 2, 1.1), (22, 12.0, 0, 1.2))
for i, (x, y, k, s) in enumerate(TREES): put(DT[k], 'mati', (x, y, gz(x, y)-.05), i*1.7, s)
m_ = 0
while m_ < 1500:
    a = r.uniform(0, 2*pi); d = r.uniform(18, 215); x, y = CX+(shore(a)+d)*math.cos(a), CY+(shore(a)+d)*math.sin(a); z = ground(a, d); sl = abs(ground(a, d+2)-ground(a, d-2))/4
    if y < 14 and abs(x) < 34: m_ += 1; continue
    if z > 40+r.gauss(0, 9) and sl < 1.5: put(FT[r.randrange(4)], 'rimba', (x, y, z-.8), r.uniform(0, 6), r.uniform(.5, 1.05))
    elif z > 7 and sl < 1.4 and r.random() < .55: put(CT[r.randrange(3)], 'cantigi', (x, y, z-.2), r.uniform(0, 6), r.uniform(.7, 1.6))
    m_ += 1
for _ in range(90):
    s = r.choice((-1, 1)); x, y = s*r.uniform(9, 40), r.uniform(-8, 13)
    if qd(x, y) > 5: put(CT[r.randrange(3)], 'cantigi', (x, y, gz(x, y)-.1), r.uniform(0, 6), r.uniform(.45, 1.1))
rk = mat('batuk', (.30, .285, .22), .9, var=.45, vscale=2, color2=(.17, .15, .12), bump=.8, bscale=8); RK = [air.rock_mesh('bk%d' % i, rk, 70+i, 3) for i in range(5)]
for _ in range(900): a = r.uniform(0, 2*pi) if r.random() < .4 else -pi/2+r.gauss(0, .35); d = r.expovariate(.07)-.5; x, y = CX+(shore(a)+d)*math.cos(a), CY+(shore(a)+d)*math.sin(a); put(RK[r.randrange(5)], 'bk', (x, y, gz(x, y)-.03), r.uniform(0, 6), min(1.7, .07+r.expovariate(6))*(1+max(0, d)/40))
# ---- wooden walkway with visitors
M = lib(); wd = mat('papan', (.20, .145, .095), .75, var=.45, vscale=3, bump=.6, bscale=20); J = Mesh('dermaga'); q0, q1 = Vector((15.5, 16.0, 0)), Vector((8.5, 40.0, 0)); u = (q1-q0).normalized(); s_ = Vector((-u.y, u.x, 0)); LL = (q1-q0).length
for i in range(int(LL/.24)): p = q0+u*(i*.24); z = .95; J.face([p-s_*1.0+Vector((0, 0, z)), p-s_*1.0+u*.21+Vector((0, 0, z)), p+s_*1.0+u*.21+Vector((0, 0, z)), p+s_*1.0+Vector((0, 0, z))][::-1], wd); J.face([p-s_*1.0+Vector((0, 0, z)), p+s_*1.0+Vector((0, 0, z)), p+s_*1.0+Vector((0, 0, z-.06)), p-s_*1.0+Vector((0, 0, z-.06))][::-1], wd)
for sg in (-1, 1):
    a, b = q0+s_*sg*.98, q1+s_*sg*.98
    for z in (1.45, 1.95): J.tube([a+Vector((0, 0, z)), b+Vector((0, 0, z))], .04, wd, 7)
    J.tube([a+Vector((0, 0, .84)), b+Vector((0, 0, .84))], .07, wd, 7)
    for i in range(13): p = a.lerp(b, i/12); J.tube([p+Vector((0, 0, -1.5)), p+Vector((0, 0, 2.02))], .055, wd, 7)
J.obj(); ha = math.atan2(-u.x, u.y); F = folk(M, 8, 2); SD = [person('lihat%d' % i, M['cloth'][(i*3+2) % 8], M['pants'][i % 3], M['skins'][i % 3], M['hair'], 'stand', hijab=M['cloth'][(i+5) % 8] if i % 2 else None) for i in range(6)]
for i, t in enumerate((.12, .46, .70)): p = q0.lerp(q1, t); sg = 1 if i % 2 else -1; o = put(F[i], 'tamu', (p.x+s_.x*.4*sg, p.y+s_.y*.4*sg, .95), ha+(0 if sg > 0 else pi), .97); move(o, u*(1.0*sg), N, 96 if i else 20)
for i, (t, sg) in enumerate(((.88, 1), (.93, -1), (.96, 1), (.60, -1))): p = q0.lerp(q1, t)+s_*sg*.6; put(SD[i], 'tamu', (p.x, p.y, .95), ha+sg*-1.2, .97)
for i, (x, y, rz) in enumerate(((-3.6, 15.4, .2), (-4.5, 15.6, -.3), (-6.6, 17.0, .4), (4.4, 16.2, -.1), (5.2, 16.0, .3), (-15.5, 19.0, -.5), (-24, 24, -.8), (30, 22.5, .8), (31, 23.3, .6))):
    if qd(x, y) > .4: put(SD[i % 6], 'tamu', (x, y, gz(x, y)), rz, r.uniform(.93, 1.0))
for i, (x, y, hd, v) in enumerate(((-9, 12.2, -1.45, 1.0), (10, 11.2, 1.5, 1.1), (-22, 17.2, -1.2, .9))): o = put(F[3+i], 'tamu', (0, 0, 0), hd, .97); [(setattr(o, 'location', (x-math.sin(hd)*v*f_/FPS, y+math.cos(hd)*v*f_/FPS, gz(x-math.sin(hd)*v*f_/FPS, y+math.cos(hd)*v*f_/FPS))), o.keyframe_insert('location', frame=f_)) for f_ in range(0, N+13, 6)]; lin(o)
# ---- steam: a white-out at the start, vents on the far shore, thin vapour on the water
def dens(m, keys):
    s = m.node_tree.nodes['dens'].inputs[1]
    for f_, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=f_)
for i, (x, y, z, w, hh, k) in enumerate(((0, 22, -4, 70, 22, 1.0), (-14, 44, -5, 110, 30, 1.0), (18, 74, -6, 150, 44, .95))): m = air.mist('putih%d' % i, k, (.95, .97, .97), .05/(1+i*.4), .5, N, drift=(1.6+.5*i, 0), lo=.22, hi=.62, glow=.72); dens(m, [(0, k), (12, k*.92), (44, k*.22), (70, .0+.05*i), (100, .16), (128, .05), (N, .10)]); air.card(m, (x, y, z), w, hh)
for i, (x, y, w, hh) in enumerate(((-58, 128, 34, 46), (-46, 152, 26, 40), (52, 158, 28, 38), (8, 182, 40, 34))): air.card(air.mist('uap%d' % i, .62, (.96, .97, .96), .085, 2.4, N, drift=(.7, 0), lo=.40, hi=.66, glow=.55), (x, y, -1), w, hh)
fogkeys([(0, 60), (30, 150), (64, 1100), (96, 1500), (116, 620), (140, 1500), (N, 3200)])
w = sky(sc, n=N, drift=.42, strength=.13, dust=.9, cloud=.95, cc=(7.8, 7.9, 8.0), lo=.2, hi=.5); mr = [k for k in w.node_tree.nodes if k.type == 'MAP_RANGE'][0]
for f_, a, b in ((0, .12, .42), (34, .20, .52), (62, .50, .80), (90, .48, .78), (112, .30, .62), (134, .38, .68), (160, .56, .88), (N, .56, .88)): mr.inputs[1].default_value = a; mr.inputs[2].default_value = b; mr.inputs[1].keyframe_insert('default_value', frame=f_); mr.inputs[2].keyframe_insert('default_value', frame=f_)
g = lambda x, y, d: (x, y, max(gz(x, y), 0)+d)
print('STAT ground at camera', gz(-7, 1), gz(7, 2), 'shore q', qd(0, 18))
camera(sc, [(0, g(-7.5, 1, 4.6)), (.5, g(0, 1.5, 5.2)), (1, g(7.5, 2, 6.0))], [(0, (-3.5, 90, 5.5)), (.5, (0, 90, 5.5)), (1, (3.5, 90, 6.0))], N, lens=25)
