import bpy, json, math, random, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
random.seed(7)
W_PX, H_PX = 1800, 2304
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W_PX, H_PX

def mat(name, color, rough=0.5, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m

def rbox(name, center, size, m, bevel=0.02, rot=(0,0,0), seg=4):
    sx, sy, sz = (s/2 for s in size)
    v = [(x,y,z) for x in (-sx,sx) for y in (-sy,sy) for z in (-sz,sz)]
    f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = center; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new('b','BEVEL'); md.width = bevel; md.segments = seg
        for p in me.polygons: p.use_smooth = True
    return o

alu = mat('alu', (0.05,0.05,0.052), 0.34, 0.85)
keym = mat('key', (0.008,0.008,0.008), 0.42)
well = mat('well', (0.005,0.005,0.005), 0.6)
glass = mat('glass', (0.003,0.003,0.003), 0.12)
pad = mat('pad', (0.04,0.04,0.041), 0.22, 0.7)
desk = mat('desk', (0.014,0.012,0.011), 0.28)

BW, BD, BH = 3.1, 2.16, 0.12
top = BH
rbox('base', (0,0,BH/2), (BW,BD,BH), alu, 0.045)
# lid, tilted 15 degrees back
tilt = math.radians(15)
LH = 2.04
up = Vector((0, math.sin(tilt), math.cos(tilt)))
nrm = Vector((0, -math.cos(tilt), math.sin(tilt)))
hinge = Vector((0, BD/2-0.04, BH+0.02))
rbox('lid', hinge + up*(LH/2), (BW, 0.07, LH), alu, 0.03, (-tilt,0,0))
def lid_pt(x, h, off=0.045): return hinge + up*h + nrm*off + Vector((x,0,0))
SX, S0, S1 = BW/2-0.07, 0.13, LH-0.07
rbox('screen', lid_pt(0,(S0+S1)/2,0.034), (SX*2+0.02, 0.006, S1-S0+0.02), glass, 0, (-tilt,0,0))
rbox('hingebar', (0, BD/2-0.04, BH+0.01), (BW*0.82, 0.09, 0.06), well, 0.025)

U = 2.86/14.5
rows = [
 (0.55, [('esc',1.5)]+[('F%d'%i,1) for i in range(1,13)]+[('pwr',1)]),
 (1, [(c,1) for c in '`1234567890-=']+[('bksp',1.5)]),
 (1, [('tab',1.5)]+[(c,1) for c in 'QWERTYUIOP[]']+[('\\',1)]),
 (1, [('caps',1.75)]+[(c,1) for c in "ASDFGHJKL;'"]+[('ENTER',1.75)]),
 (1, [('shiftL',2.25)]+[(c,1) for c in 'ZXCVBNM,./']+[('shiftR',2.25)]),
 (1, [('fn',1),('ctrl',1),('altL',1),('cmdL',1.25),('SPACE',5),('cmdR',1.25),('altR',1),('left',1),('updown',1),('right',1)]),
]
KX0, KY0 = -14.5*U/2, BD/2-0.17
KH = sum(r[0] for r in rows)
rbox('wellp', (0, KY0-KH*U/2, top+0.001), (14.5*U+0.04, KH*U+0.04, 0.004), well, 0)
keys=[]; y=0
for h, row in rows:
    x=0
    for lab, w in row:
        keys.append(dict(label=lab, x=x, y=y, w=w, h=h))
        rbox('k', (KX0+(x+w/2)*U, KY0-(y+h/2)*U, top+0.016), (w*U-0.028, h*U-0.028, 0.03), keym, 0.012, seg=3)
        x+=w
    y+=h
KTOP = top+0.032
rbox('pad', (0, -BD/2+0.45, top+0.002), (1.3, 0.72, 0.008), pad, 0.003)
rbox('notch', (0, -BD/2+0.02, top-0.005), (0.5, 0.05, 0.02), well, 0.01)

rbox('desk', (0, -1.0, -0.08), (14, 6.0, 0.14), desk, 0.03)
# city out of focus
ems = [mat('e%d'%i,(0,0,0),1,0,(1,1,1),st) for i,st in enumerate([7,4.5,10,2.5,3.5])]
def ico(p, r, m):
    me = bpy.data.meshes.new('i')
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); bm.to_mesh(me); bm.free()
    me.materials.append(m); o=bpy.data.objects.new('i',me); o.location=p; sc.collection.objects.link(o)
for _ in range(420):
    d = random.uniform(7,18)
    ico((random.uniform(-7,7), d, random.uniform(-6.5, 2.2)-d*0.05), random.uniform(0.012,0.038), random.choices(ems,[4,3,3,1,2])[0])
bld = mat('bld',(0.012,0.012,0.012),0.7)
for _ in range(34):
    d=random.uniform(12,20); h=random.uniform(3,8)
    rbox('b',(random.uniform(-9,9), d, -9+h/2),(random.uniform(0.7,1.8),0.5,h),bld,0)

wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes=True
bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.012,0.012,0.012,1); bg.inputs[1].default_value=1.0
def area(p, target, power, color, sx, sy):
    l = bpy.data.lights.new('a','AREA'); l.energy=power; l.color=color; l.shape='RECTANGLE'; l.size=sx; l.size_y=sy
    o = bpy.data.objects.new('a',l); o.location=p; sc.collection.objects.link(o)
    o.rotation_euler = (Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera = False
    return o
W=(1,1,1)
back=[area((2.6,2.6,2.6),(0,0,0.4),110,W,1.2,1.2), area((-3.0,2.2,2.0),(0,0,0.5),60,W,1.5,1.5), area((-0.6,-2.2,3.2),(0,0,0),14,W,2.0,2.0)]
scr=[area(tuple(lid_pt(0,1.1,0.12)),(0,-0.9,0.1),9,W,2.7,1.6)]
cam = bpy.data.cameras.new('c'); cam.lens=38; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
co = bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
pitch = math.radians(24)
co.rotation_euler=(math.radians(90)-pitch,0,0)
fwd = Vector((0, math.cos(pitch), -math.sin(pitch))); cup = Vector((0, math.sin(pitch), math.cos(pitch)))
T = Vector((0,0,0.6))
def px(p):
    bpy.context.view_layer.update()
    v = w2c(sc, co, Vector(p)); return [v.x*W_PX, (1-v.y)*H_PX]
def place(dist, off): co.location = T - fwd*dist + cup*off
dist, off = 8.0, 0.0
for _ in range(8):
    lo,hi=3.0,20.0
    for i in range(30):
        dist=(lo+hi)/2; place(dist,off)
        wpx = px((BW/2,-BD/2,BH))[0]-px((-BW/2,-BD/2,BH))[0]
        lo,hi = (dist,hi) if wpx>1060 else (lo,dist)
    lo,hi=-4.0,4.0
    for i in range(30):
        off=(lo+hi)/2; place(dist,off)
        y_=px(hinge+up*LH)[1]
        # camera up => picture moves down
        lo,hi = (off,hi) if y_<700 else (lo,off)
place(dist,off)
cam.dof.use_dof=True; 
cam.dof.focus_distance = (Vector((0,0.2,0.3))-co.location).dot(fwd)
# 1 unit = 10 cm: scale the aperture to the real world
cam.dof.aperture_fstop = 0.4   # = f/4: model is 10x real size

def quad(pts): return [px(p) for p in pts]
keyq = quad([(KX0,KY0,KTOP),(KX0+14.5*U,KY0,KTOP),(KX0+14.5*U,KY0-KH*U,KTOP),(KX0,KY0-KH*U,KTOP)])
for k in keys:
    cx,cy = KX0+(k['x']+k['w']/2)*U, KY0-(k['y']+k['h']/2)*U
    a=px((cx-k['w']*U/2,cy,KTOP)); b=px((cx+k['w']*U/2,cy,KTOP)); c=px((cx,cy+k['h']*U/2,KTOP)); d=px((cx,cy-k['h']*U/2,KTOP))
    k['px']=px((cx,cy,KTOP)); k['pw']=b[0]-a[0]; k['ph']=d[1]-c[1]
data = dict(size=[W_PX,H_PX], f=38/36*H_PX, kw=14.5, kh=KH, keys=keys, keyboard=keyq,
    screen=quad([lid_pt(-SX,S1,0.038), lid_pt(SX,S1,0.038), lid_pt(SX,S0,0.038), lid_pt(-SX,S0,0.038)]),
    lid=quad([lid_pt(-BW/2,LH,0.04), lid_pt(BW/2,LH,0.04), lid_pt(BW/2,0,0.04), lid_pt(-BW/2,0,0.04)]),
    base=quad([(-BW/2,BD/2,BH),(BW/2,BD/2,BH),(BW/2,-BD/2,BH),(BW/2,-BD/2,0),(-BW/2,-BD/2,0),(-BW/2,-BD/2,BH)]))
os.makedirs('laptop/out', exist_ok=True)
json.dump(data, open('laptop/out/room.json','w'))
sc.render.engine='CYCLES'; sc.cycles.samples=170; sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'
def show(city, b, sl):
    for e in ems: e.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e['st'] if city else 0
    bg.inputs[1].default_value = 1.0 if city else 0.0
    for o in back: o.hide_render = not b
    for o in scr: o.hide_render = not sl
for e in ems: e['st']=e.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
for name,flags in [('city',(1,0,0)),('back',(0,1,0)),('screen',(0,0,1))]:
    show(*flags)
    bpy.ops.render.render()
    r=bpy.data.images['Render Result']; st=sc.render.image_settings
    st.file_format='OPEN_EXR'; st.color_depth='16'; st.exr_codec='DWAA'; r.save_render(os.path.abspath('laptop/out/%s.exr'%name), scene=sc)
    st.file_format='PNG'; st.color_depth='8'; r.save_render(os.path.abspath('laptop/out/%s.png'%name), scene=sc)
