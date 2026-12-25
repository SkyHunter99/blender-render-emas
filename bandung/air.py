# water: shallow-water solver (virtual pipes) with dye carried by the flow, plus surface shaders
import numpy as np, math, bpy
from anim import *

class River:
    """height field flow over a bed. grid nx (across) by ny (along, flow towards -y). cell in metres"""
    def __init__(s, bed, cell, depth, slope, wet=None):
        s.b, s.c = bed.astype(np.float32), cell; s.nx, s.ny = bed.shape; y = np.arange(s.ny)*cell; s.b = s.b+(y*slope)[None, :].astype(np.float32); s.surf = (y*slope+depth)[None, :]
        s.h = np.maximum(0, s.surf-s.b).astype(np.float32); s.in_h = s.h[:, -1].copy(); s.out_h = s.h[:, 0].copy()
        s.fx = np.zeros((s.nx+1, s.ny), np.float32); s.fy = np.zeros((s.nx, s.ny+1), np.float32); s.dye = None; s.foam = np.zeros_like(s.h); s.t = 0
    def step(s, dt, damp=.9985, src=None):
        g = 9.81; H = s.b+s.h; dx = H[:-1]-H[1:]; dy = H[:, :-1]-H[:, 1:]
        hx = np.maximum(np.minimum(.5*(s.h[:-1]+s.h[1:]), 1.2), .015); hy = np.maximum(np.minimum(.5*(s.h[:, :-1]+s.h[:, 1:]), 1.2), .015)
        s.fx[1:-1] = s.fx[1:-1]*damp+dt*g*hx*dx; s.fy[:, 1:-1] = s.fy[:, 1:-1]*damp+dt*g*hy*dy
        # flux limited by the water that is really in the cell (h * cell^2 per second)
        up = np.where(s.fx[1:-1] > 0, s.h[:-1], s.h[1:]); lim = up*s.c*2.6; s.fx[1:-1] = np.clip(s.fx[1:-1], -lim, lim)
        up = np.where(s.fy[:, 1:-1] > 0, s.h[:, :-1], s.h[:, 1:]); lim = up*s.c*2.6; s.fy[:, 1:-1] = np.clip(s.fy[:, 1:-1], -lim, lim)
        s.fy[:, -1] = -s.h[:, -1]*s.c*s.vin; s.fy[:, 0] = np.minimum(0, s.fy[:, 1])
        out = np.maximum(s.fx[1:], 0)+np.maximum(-s.fx[:-1], 0)+np.maximum(s.fy[:, 1:], 0)+np.maximum(-s.fy[:, :-1], 0); A = s.c*s.c
        k = np.minimum(1, s.h*A/np.maximum(out*dt, 1e-9)); 
        kx = np.ones_like(s.fx); kx[1:-1] = np.where(s.fx[1:-1] > 0, k[:-1], k[1:]); s.fx *= kx; ky = np.ones_like(s.fy); ky[:, 1:-1] = np.where(s.fy[:, 1:-1] > 0, k[:, :-1], k[:, 1:]); s.fy[:, 1:-1] *= ky[:, 1:-1]
        s.h += dt*(s.fx[:-1]-s.fx[1:]+s.fy[:, :-1]-s.fy[:, 1:])/A; np.maximum(s.h, 0, out=s.h); s.h[:, -1] = s.in_h*(1+.05*math.sin(s.t*2.1)); s.h[:, 0] = np.minimum(s.h[:, 0], s.out_h*1.1)
        d = np.maximum(s.h, .06)*s.c; s.u = np.clip((s.fx[:-1]+s.fx[1:])*.5/d, -4, 4); s.v = np.clip((s.fy[:, :-1]+s.fy[:, 1:])*.5/d, -4, 4); s.t += dt
    def carry(s, q, dt):
        X, Y = np.meshgrid(np.arange(s.nx), np.arange(s.ny), indexing='ij'); x = np.clip(X-s.u*dt/s.c, 0, s.nx-1.001); y = np.clip(Y-s.v*dt/s.c, 0, s.ny-1.001); i, j = x.astype(int), y.astype(int); a, b = (x-i), (y-j)
        if q.ndim == 3: a, b = a[..., None], b[..., None]
        return (q[i, j]*(1-a)+q[i+1, j]*a)*(1-b)+(q[i, j+1]*(1-a)+q[i+1, j+1]*a)*b

def stir(n, frames, dt=1/24, seed=1, visc=.0, force=1.0):
    """2-D incompressible flow in a periodic box (FFT projection), returns a stepper giving velocity. used for the lake"""
    rg = np.random.default_rng(seed); k = np.fft.fftfreq(n)*n; KX, KY = np.meshgrid(k, k, indexing='ij'); K2 = KX**2+KY**2; K2[0, 0] = 1
    def noise(p=2.6, lo=2, hi=9):
        a = (rg.normal(size=(n, n))+1j*rg.normal(size=(n, n)))*((K2 > lo*lo) & (K2 < hi*hi))/K2**(p/2); return np.real(np.fft.ifft2(a))
    w = noise(); w /= np.abs(w).max()+1e-9
    X, Y = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
    def vel(w):
        ph = np.fft.fft2(w)/K2; return np.real(np.fft.ifft2(1j*KY*ph)), -np.real(np.fft.ifft2(1j*KX*ph))
    def adv(q, u, v, s):
        x, y = (X-u*s) % n, (Y-v*s) % n; i, j = x.astype(int), y.astype(int); a, b = x-i, y-j; i2, j2 = (i+1) % n, (j+1) % n
        if q.ndim == 3: a, b = a[..., None], b[..., None]
        return (q[i, j]*(1-a)+q[i2, j]*a)*(1-b)+(q[i, j2]*(1-a)+q[i2, j2]*a)*b
    st = dict(w=w)
    def step(s):
        u, v = vel(st['w']); m = max(np.abs(u).max(), np.abs(v).max(), 1e-9); u, v = u/m, v/m; st['w'] = adv(st['w'], u, v, s); return lambda q: adv(q, u, v, s)
    return step

def sheet(name, nx, ny, x0, y0, cell, mt, z=0.0):
    """grid mesh with a colour attribute 'dye' and scalar 'foam'"""
    me = bpy.data.meshes.new(name); i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); co = np.stack([x0+i*cell, y0+j*cell, np.full(i.shape, z, float)], -1).reshape(-1, 3)
    a = (i[:-1, :-1]*ny+j[:-1, :-1]).ravel(); f = np.stack([a, a+ny, a+ny+1, a+1], -1); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel().astype(np.float32)); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update()
    me.attributes.new('dye', 'FLOAT_COLOR', 'POINT'); me.attributes.new('foam', 'FLOAT', 'POINT'); me.materials.append(mt); o = put(me, name); o['co'] = 0; return o, co

def fill(o, co, z=None, dye=None, foam=None):
    me = o.data
    if z is not None: co[:, 2] = z.ravel(); me.vertices.foreach_set('co', co.ravel().astype(np.float32))
    if dye is not None: c = np.ones((dye.shape[0]*dye.shape[1], 4), np.float32); c[:, :3] = dye.reshape(-1, 3); me.attributes['dye'].data.foreach_set('color', c.ravel())
    if foam is not None: me.attributes['foam'].data.foreach_set('value', foam.ravel().astype(np.float32))
    me.update()

def water_mat(name, n, rough=.05, clear=0.0, rip=(3.5, .35), flow=(0, -1.6), foamc=(.80, .76, .68), spec=.5, swell=None):
    """opaque coloured water (turbid) or, with clear > 0, glass-like water that lets the bed show"""
    m = mat(name, (.3, .3, .3), rough, spec=spec); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'dye'; af = N.new('ShaderNodeAttribute'); af.attribute_name = 'foam'; geo = N.new('ShaderNodeNewGeometry')
    fn = N.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value = 9; fn.inputs['Detail'].default_value = 8; fn.inputs['Roughness'].default_value = .7
    def moving(speed, sc):
        mp = N.new('ShaderNodeMapping'); L.new(geo.outputs['Position'], mp.inputs[0]); mp.inputs['Scale'].default_value = sc
        for f in (0, n): mp.inputs['Location'].default_value = (-flow[0]*speed*sc[0]*f/FPS, -flow[1]*speed*sc[1]*f/FPS, .25*f/FPS); mp.inputs['Location'].keyframe_insert('default_value', frame=f)
        return mp.outputs[0]
    L.new(moving(1.0, (1, .55, 1)), fn.inputs[0]); fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY_ADD'; L.new(af.outputs['Fac'], fm.inputs[0]); fm.inputs[1].default_value = 1.5; 
    sb = N.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; L.new(fn.outputs[0], sb.inputs[0]); sb.inputs[1].default_value = .98; L.new(sb.outputs[0], fm.inputs[2]); fr = N.new('ShaderNodeMapRange'); L.new(fm.outputs[0], fr.inputs[0]); fr.inputs[1].default_value = 0; fr.inputs[2].default_value = .35
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(fr.outputs[0], mx.inputs['Factor']); L.new(at.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*foamc, 1); L.new(mx.outputs[2], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); L.new(fr.outputs[0], rr.inputs[0]); rr.inputs[3].default_value = rough; rr.inputs[4].default_value = .7; L.new(rr.outputs[0], b.inputs['Roughness'])
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = rip[0]; n1.inputs['Detail'].default_value = 4; n1.inputs['Distortion'].default_value = .4; L.new(moving(.85, (1, .7, 1)), n1.inputs[0])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = rip[0]*2.7; n2.inputs['Detail'].default_value = 3; L.new(moving(1.25, (1, .8, 1)), n2.inputs[0])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(n2.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .45; L.new(n1.outputs[0], ad.inputs[2]); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = rip[1]; bp.inputs['Distance'].default_value = .12; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    b.inputs['IOR'].default_value = 1.33
    if clear:   # fresnel mirror over a tinted see-through layer
        grp = [q for q in N if q.type == 'GROUP'][0]; tp = N.new('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value = (.80, .93, .88, 1); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough; L.new(bp.outputs[0], gl.inputs['Normal'])
        fz = N.new('ShaderNodeFresnel'); fz.inputs[0].default_value = 1.33; L.new(bp.outputs[0], fz.inputs['Normal']); s1 = N.new('ShaderNodeMixShader'); L.new(fz.outputs[0], s1.inputs[0]); L.new(tp.outputs[0], s1.inputs[1]); L.new(gl.outputs[0], s1.inputs[2])
        inv = N.new('ShaderNodeMath'); inv.operation = 'MAXIMUM'; L.new(fr.outputs[0], inv.inputs[0]); inv.inputs[1].default_value = 1-clear; s2 = N.new('ShaderNodeMixShader'); L.new(inv.outputs[0], s2.inputs[0]); L.new(s1.outputs[0], s2.inputs[1]); L.new(b.outputs[0], s2.inputs[2]); L.new(s2.outputs[0], grp.inputs[0])
    return m

def rock_mesh(name, mt, seed, sub=3, sq=(1, .8, .6), rough=.28):
    import bmesh
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        p = v.co.normalized(); d = 1+rough*noise.fractal(p*1.1+Vector((seed*3.7, 0, 0)), 1, 2, 4)+.5*rough*(abs(noise.noise(p*2.3+Vector((0, seed, 0))))-.3); d = max(.80, d); v.co = Vector((p.x*sq[0], p.y*sq[1], p.z*sq[2]))*d
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mt)
    for p in me.polygons: p.use_smooth = True
    me.uv_layers.new(name='uv'); return me

def mist(name, dens=.35, color=(.9, .92, .93), scale=.12, rise=.35, n=200, detail=5, drift=(.25, 0), lo=.42, hi=.72, glow=.55):
    """soft vapour for camera-facing cards; alpha from moving noise times a round falloff"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; out = N['Material Output']; N.remove(N['Principled BSDF'])
    tc = N.new('ShaderNodeUVMap'); tc.uv_map = 'uv'; sb = N.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (.5, .5, 0); L.new(tc.outputs[0], sb.inputs[0]); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sb.outputs[0], ln.inputs[0])
    fo = N.new('ShaderNodeMapRange'); fo.interpolation_type = 'SMOOTHERSTEP'; L.new(ln.outputs['Value'], fo.inputs[0]); fo.inputs[1].default_value = .5; fo.inputs[2].default_value = .08
    geo = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); L.new(geo.outputs['Position'], mp.inputs[0])
    for f in (0, n): mp.inputs['Location'].default_value = (-drift[0]*f/FPS, -drift[1]*f/FPS, -rise*f/FPS); mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail; nz.inputs['Roughness'].default_value = .58; nz.inputs['Distortion'].default_value = .35; L.new(mp.outputs[0], nz.inputs['Vector'])
    for f in (0, n): nz.inputs['W'].default_value = .10*f/FPS; nz.inputs['W'].keyframe_insert('default_value', frame=f)
    rg = N.new('ShaderNodeMapRange'); rg.interpolation_type = 'SMOOTHSTEP'; L.new(nz.outputs[0], rg.inputs[0]); rg.inputs[1].default_value = lo; rg.inputs[2].default_value = hi
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(rg.outputs[0], a.inputs[0]); L.new(fo.outputs[0], a.inputs[1]); a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; L.new(a.outputs[0], a2.inputs[0]); a2.name = 'dens'; a2.inputs[1].default_value = dens
    df = N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (*color, 1); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = glow; ad = N.new('ShaderNodeMixShader'); ad.inputs[0].default_value = .65; L.new(df.outputs[0], ad.inputs[1]); L.new(em.outputs[0], ad.inputs[2])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); L.new(a2.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(ad.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m

def card(mt, loc, w, h, rz=0.0, tilt=0.0):
    C = Mesh('card'); C.face([(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], mt, [(0, 0), (1, 0), (1, 1), (0, 1)]); o = put(C.data(), 'card', loc, rz); o.rotation_euler = (tilt, 0, rz); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o
