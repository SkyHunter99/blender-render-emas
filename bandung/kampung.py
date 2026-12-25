# close-up hillside houses, used by the coloured village and the river banks
from anim import *
pi = math.pi
VIVID = ((.50, .022, .020), (.66, .17, .010), (.64, .38, .012), (.045, .24, .030), (.010, .20, .27), (.014, .060, .33), (.15, .028, .23), (.52, .055, .18), (.17, .33, .020), (.010, .26, .18), (.60, .58, .53), (.62, .23, .09))
PLAIN = ((.52, .48, .40), (.42, .30, .20), (.45, .50, .46), (.58, .55, .48), (.36, .40, .42), (.50, .38, .30))

class Kit:
    def __init__(k, vivid=True, seed=5):
        k.r = random.Random(seed); k.M = lib(); M = k.M
        k.w = [mat('hw%d' % i, c, .8, var=.22 if vivid else .4, vscale=1.1, bump=.15, bscale=16, streak=1) for i, c in enumerate(VIVID if vivid else PLAIN)]
        k.brick = mat('brick', (.33, .125, .07), .9, var=.35, vscale=.8, color2=(.40, .17, .10), brick=(.22, .075, .012), bump=.8); k.w2 = k.w if vivid else k.w+[k.brick, k.brick]
        k.tile = [mat('rt%d' % i, c, .85, var=.55, vscale=.7, brick=(.24, .28, .028), bump=1) for i, c in enumerate(((.28, .10, .055), (.21, .08, .05), (.33, .14, .08)))]
        def corr(n, c, c2): 
            m = mat(n, c, .55, .25, var=.5, vscale=.6, color2=c2); N, L = m.node_tree.nodes, m.node_tree.links; uv = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 2.1; wv.bands_direction = 'X'; L.new(uv.outputs['UV'], wv.inputs[0]); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .03; L.new(wv.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], N['Principled BSDF'].inputs['Normal']); return m
        k.zinc = [corr('zc0', (.34, .35, .36), (.24, .20, .17)), corr('zc1', (.27, .15, .09), (.36, .24, .16)), corr('zc2', (.06, .22, .32), (.10, .26, .32))]
        k.conc = mat('conc', (.33, .32, .30), .9, var=.4, vscale=.8, bump=.3, bscale=9, streak=1); k.stone = mat('kstone', (.20, .185, .16), .92, var=.45, vscale=1.6, color2=(.28, .26, .23), brick=(.42, .30, .035), bump=1.0)
        k.door = [mat('dr%d' % i, c, .55, var=.3, vscale=4) for i, c in enumerate(((.20, .09, .04), (.05, .16, .22), (.40, .36, .30)))]; k.win = M['glass']; k.fr = mat('frame', (.72, .70, .64), .6, var=.15)
        k.tank = [mat('tk0', (.62, .16, .03), .4), mat('tk1', (.03, .10, .32), .4), mat('tk2', (.42, .42, .42), .3, .6)]; k.soff = mat('ksoff', (.13, .10, .08), .85)
        k.pot = mat('kpot', (.36, .15, .08), .85); k.lf = [mat('klf%d' % i, c, .5, trans=.35, rand=.22) for i, c in enumerate(((.05, .12, .022), (.085, .17, .03), (.035, .09, .022)))]; k.bark = mat('kbark', (.16, .125, .095), .92, var=.45, vscale=3, bump=.8, bscale=12); k.dry = mat('kdry', (.26, .17, .075), .8, trans=.2)
        k.bush = [bush('kb%d' % i, [k.lf[0], k.lf[1], k.lf[1]], 900, .8, .8, .7, .12, i) for i in range(3)]; k.cl = [mat('jm%d' % i, c, .85, trans=.35) for i, c in enumerate(((.70, .68, .64), (.62, .06, .08), (.05, .16, .46), (.86, .56, .10), (.10, .40, .30), (.55, .22, .45), (.05, .05, .07), (.40, .58, .70)))]
    def laundry(k, a, b, sag=.18, n=None):
        a, b = Vector(a), Vector(b); r = k.r; L = Mesh('jemuran'); d = (b-a); W = d.length; u = d/W; q = lambda t: a+d*t-Vector((0, 0, sag*4*t*(1-t)))
        L.tube([q(i/10) for i in range(11)], .008, k.M['black'], 4, False); x = .2; nr = Vector((-u.y, u.x, 0))
        while x < W-.5:
            w, h = r.uniform(.32, .6), r.uniform(.5, .95); m = r.choice(k.cl); p, e = q(x/W), q(min(1, (x+w)/W)); g = [[p.lerp(e, i/3)-Vector((0, 0, h*j/4))+nr*(.05*math.sin(i*2+j+x)*j/4) for j in range(5)] for i in range(4)]
            for i in range(3):
                for j in range(4): L.face([g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]], m, smooth=True)
            x += w+r.uniform(.03, .2)
        return L.obj()
    def house(k, x, y, z, w, d, fl, face=-1, wm=None, roof=None, pitch=None, mural=0.0, rail=True, rz=0.0):
        """front looks towards -y (face=-1). z is the floor of the lowest storey; a stone base goes down 4 m"""
        r = k.r; A = Mesh('rumah'); h1 = 2.95; H = h1*fl; wm = wm or r.choice(k.w2); P = lambda u, zz, dd: (u, dd, zz); fm = r.choice(k.w+[k.fr, k.fr])
        n = max(2, int(w/1.9)); bay = w/n; dr = r.randrange(n)
        A.box(-w/2-.1, w/2+.1, -.12, d, -4.5, 0.0, k.stone if r.random() < .7 else k.conc)
        for f in range(fl):
            z0 = f*h1; w2 = wm if f == 0 or r.random() < .55 else r.choice(k.w2); ops = []; kinds = []
            for i in range(n):
                c = -w/2+bay*(i+.5); q = r.random()
                if i == dr: ops.append((c, .43, 0 if f == 0 or rail else 0, 2.05, False)); kinds.append('d')
                elif q < .82: ops.append((c, min(.62, bay*.36), .95, 2.1, False)); kinds.append('w')
            facade(A, lambda u, zz, dd: P(u, zz, dd), -w/2, w/2, z0, z0+h1, [(c, g, z0+a, z0+b, e) for c, g, a, b, e in ops], w2, .16)
            for (c, g, a, b, e), kd in zip(ops, kinds):
                if kd == 'd': A.box(c-g, c+g, .10, .13, z0+a, z0+b, r.choice(k.door)); A.box(c-g-.07, c+g+.07, -.03, .05, z0+b, z0+b+.08, fm)
                else:
                    A.box(c-g, c+g, .12, .14, z0+a, z0+b, k.win)
                    for t in (-1, 0, 1): A.box(c+t*(g-.03)-.03, c+t*(g-.03)+.03, .06, .13, z0+a, z0+b, fm)
                    for t in (a+.03, b-.03): A.box(c-g, c+g, .06, .13, z0+t-.03, z0+t+.03, fm)
                    A.box(c-g-.06, c+g+.06, -.09, .04, z0+a-.08, z0+a, fm)
                    if r.random() < .45: A.face([(c-g-.15, 0, z0+b+.42), (c+g+.15, 0, z0+b+.42), (c+g+.15, -.55, z0+b+.12), (c-g-.15, -.55, z0+b+.12)], r.choice(k.zinc+k.cl[1:4]), [(0, 0), (2, 0), (2, 1), (0, 1)])
            sw = w2; A.box(-w/2, -w/2+.02, .02, d, z0, z0+h1, sw); A.box(w/2-.02, w/2, .02, d, z0, z0+h1, sw); A.box(-w/2, w/2, d-.02, d, z0, z0+h1, sw)
            for s in (-1, 1):   # side windows
                if r.random() < .7: t = r.uniform(1.2, d-1.2); A.box(*sorted((s*w/2, s*(w/2+.02))), t-.45, t+.45, z0+1.0, z0+2.0, k.win); A.box(*sorted((s*w/2, s*(w/2+.05))), t-.52, t+.52, z0+2.0, z0+2.08, fm); A.box(*sorted((s*w/2, s*(w/2+.05))), t-.52, t+.52, z0+.92, z0+1.0, fm); A.box(*sorted((s*w/2, s*(w/2+.045))), t-.03, t+.03, z0+1, z0+2, fm)
            if f and rail and r.random() < .75:   # balcony
                e = r.uniform(.8, 1.15); A.box(-w/2, w/2, -e, 0, z0-.12, z0, k.conc); m = r.choice(k.w+[k.M['iron']]*4); A.box(-w/2, w/2, -e, -e+.05, z0+.92, z0+.98, m)
                for i in range(int(w/.16)): u = -w/2+.05+i*.16; A.box(u-.012, u+.012, -e+.012, -e+.036, z0, z0+.92, m)
                for s in (-1, 1): A.tube([(s*(w/2-.08), -e+.06, z0-h1 if f == 1 else z0-h1), (s*(w/2-.08), -e+.06, z0+h1-.1)], .045, fm, 6)
                if r.random() < .6: 
                    for i in range(r.randint(2, 5)): u = r.uniform(-w/2+.3, w/2-.3); A.tube([(u, -e+.2, z0), (u, -e+.2, z0+.22)], [.09, .13], k.pot, 9)
        if mural and r.random() < mural:   # painted triangles on the side walls
            for s in (-1, 1):
                u, v = max(2, int(d/1.3)), max(2, int(H/1.3)); X = s*(w/2+.012)
                for i in range(u):
                    for j in range(v):
                        a = [(X, d*i/u, H*j/v), (X, d*(i+1)/u, H*j/v), (X, d*(i+1)/u, H*(j+1)/v), (X, d*i/u, H*(j+1)/v)]
                        if (i+j) % 2: A.face([a[0], a[1], a[2]], r.choice(k.w)); A.face([a[0], a[2], a[3]], r.choice(k.w))
                        else: A.face([a[0], a[1], a[3]], r.choice(k.w)); A.face([a[1], a[2], a[3]], r.choice(k.w))
        kind = roof or r.choice(('tile', 'tile', 'tile', 'zinc', 'zinc', 'flat')); o = .55
        if kind == 'flat':
            A.box(-w/2-.1, w/2+.1, -.3, d+.1, H-.02, H+.14, k.conc); m = r.choice(k.w)
            for q in ((-w/2, w/2, -.3, -.18), (-w/2, w/2, d-.1, d), (-w/2, -w/2+.12, -.3, d), (w/2-.12, w/2, -.3, d)): A.box(*q, H+.14, H+.95, m)
            u = r.uniform(-w/4, w/4)
            for i in (-.5, .5):
                for j in (-.5, .5): A.box(u+i-.04, u+i+.04, d*.6+j-.04, d*.6+j+.04, H+.14, H+1.5, k.M['iron'])
            A.tube([(u, d*.6, H+1.5), (u, d*.6, H+2.5), (u, d*.6, H+2.7)], [.55, .55, .18], r.choice(k.tank), 14)
            A.obj_ = None
        else:
            m = r.choice(k.tile if kind == 'tile' else k.zinc); p = pitch or (.52 if kind == 'tile' else .26); 
            if kind == 'zinc' and r.random() < .6:
                rs = p*(d+2*o)*.8; A.face([(-w/2-o, -o-.3, H+.05), (w/2+o, -o-.3, H+.05), (w/2+o, d+o, H+rs), (-w/2-o, d+o, H+rs)], m, [(0, 0), (w+2*o, 0), (w+2*o, d+2*o), (0, d+2*o)])
                for s in (-1, 1): A.face([(s*w/2, 0, H-.05), (s*w/2, d, H-.05), (s*w/2, d, H+rs*.93)], wm)
                A.face([(-w/2, d, H-.05), (w/2, d, H-.05), (w/2, d, H+rs*.93), (-w/2, d, H+rs*.93)], wm)
            else:
                rs = p*(w/2+o) if w < d*1.1 else p*(d/2+o); th = Vector((0, 0, -.07))
                if w < d*1.1:   # gable to the front
                    f = [[(-w/2-o, -o-.2, H-.1), (0, -o-.2, H-.1+rs), (0, d+o, H-.1+rs), (-w/2-o, d+o, H-.1)], [(w/2+o, d+o, H-.1), (0, d+o, H-.1+rs), (0, -o-.2, H-.1+rs), (w/2+o, -o-.2, H-.1)]]; sl = math.hypot(w/2+o, rs); ln = d+2*o
                    for q in f: A.face([q[0], q[3], q[2], q[1]], m, [(0, 0), (ln, 0), (ln, sl), (0, sl)]); A.face([Vector(v)+th for v in q], k.soff)
                    A.face([(-w/2, 0, H-.02), (w/2, 0, H-.02), (0, 0, H-.02+rs*w/2/(w/2+o))], wm); A.face([(-w/2, d, H-.02), (w/2, d, H-.02), (0, d, H-.02+rs*w/2/(w/2+o))], wm); A.tube([(0, -o-.2, H-.06+rs), (0, d+o, H-.06+rs)], .09, m, 7)
                    for s in (-1, 1): A.box(*sorted((s*.0, s*.01)), 0, .01, 0, .01, fm); A.tube([(s*(w/2+o), -o-.2, H-.14), (0, -o-.2, H-.14+rs)], .06, fm, 4)
                else:
                    f = [[(-w/2-o, -o-.2, H-.1), (w/2+o, -o-.2, H-.1), (w/2+o, d/2, H-.1+rs), (-w/2-o, d/2, H-.1+rs)], [(w/2+o, d+o, H-.1), (-w/2-o, d+o, H-.1), (-w/2-o, d/2, H-.1+rs), (w/2+o, d/2, H-.1+rs)]]; sl = math.hypot(d/2+o, rs); ln = w+2*o
                    for q in f: A.face(q, m, [(0, 0), (ln, 0), (ln, sl), (0, sl)]); A.face([Vector(v)+th for v in q][::-1], k.soff)
                    for s in (-1, 1): A.face([(s*w/2, 0, H-.02), (s*w/2, d, H-.02), (s*w/2, d/2, H-.02+rs*.86)], wm)
                    A.tube([(-w/2-o, d/2, H-.05+rs), (w/2+o, d/2, H-.05+rs)], .09, m, 7)
                    A.box(-w/2-o, w/2+o, -o-.24, -o-.18, H-.24, H-.06, fm)
        if r.random() < .5: u = r.uniform(-w/3, w/3); A.tube([(u, d*.7, H), (u, d*.7, H+3.2)], .02, k.M['iron'], 5); [A.tube([(u-.5+.08*j, d*.7, H+2.5+.12*j), (u+.5-.08*j, d*.7, H+2.5+.12*j)], .01, k.M['iron'], 4) for j in range(5)]
        o = A.obj(); o.location = (x, y, z); o.rotation_euler = (0, 0, rz+(0 if face < 0 else pi)); return H

def banana(name, K, h=2.6, seed=0):
    """banana plant: thick pale stem and broad split leaves"""
    r = random.Random(seed); M = Mesh(name); st = bpy.data.materials.get('bstem') or mat('bstem', (.20, .22, .09), .6, var=.4, vscale=4); M.tube([(0, 0, h*i/6) for i in range(7)], [.15-.011*i for i in range(7)], st, 10)
    for i in range(9):
        a = i*2.4+r.uniform(-.3, .3); L = r.uniform(1.7, 2.5); e = r.uniform(.5, 1.25) if i > 1 else 1.45; d = Vector((math.cos(a), math.sin(a), 0)); s = d.cross(Vector((0, 0, 1))); p = Vector((0, 0, h-.05)); P = [p.copy()]
        for k in range(16): e -= .06+.09*k/16; p = p+(d*math.cos(e)+Vector((0, 0, math.sin(e))))*L/16; P.append(p.copy())
        M.tube(P, [.028*(1-k/18) for k in range(17)], st, 4, False); m = K.dry if i > 7 else r.choice(K.lf[:2])
        for k in range(2, 16):
            w = .34*math.sin(pi*min(1, (k-1)/14.5))**.55
            for sg in (-1, 1):
                g = r.uniform(0, .10) if r.random() < .35 else 0; q, t = P[k], P[k+1].lerp(P[k], g); dr = lambda f: Vector((0, 0, -(.18+g*2.4)*f*f*w*2)); M.face([q, q+s*sg*w*.5+dr(.5), t+s*sg*w*.5+dr(.5), t], m); M.face([q+s*sg*w*.5+dr(.5), q+s*sg*w+dr(1), t+s*sg*w+dr(1), t+s*sg*w*.5+dr(.5)], m)
    return M.data()
