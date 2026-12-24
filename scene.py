"""Tombol keyboard aus (keycap) satu objek, satu frame diam. Dibuat untuk cl-keycap-v16.
Menerima argumen yang sama dengan workflow: --t --hdri --out --samples (opsional: --size).
Tidak mengunduh apa pun. Lampu buatan sendiri, latar transparan, keluaran RGBA.
usage: blender -b -noaudio --python-exit-code 1 -P scene.py -- --t 1 --hdri studio --out out/t1-studio.png --samples 32"""
import bpy, sys, os, argparse
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument('--t', type=float, default=1.0)       # diterima, tidak dipakai (satu frame diam)
ap.add_argument('--hdri', default='studio')            # diterima, tidak dipakai (lampu buatan)
ap.add_argument('--out', default='out/frame.png')
ap.add_argument('--samples', type=int, default=128)
ap.add_argument('--size', type=int, default=2000)
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexcol(h):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), 1.0)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = a.samples
try:
    scn.cycles.use_denoising = True
    scn.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
scn.render.resolution_x = a.size
scn.render.resolution_y = a.size
scn.render.resolution_percentage = 100
scn.render.film_transparent = True
scn.render.image_settings.file_format = 'PNG'
scn.render.image_settings.color_mode = 'RGBA'
os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
scn.render.filepath = a.out

def mat_plain(name, hexv, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexcol(hexv)
    b.inputs['Roughness'].default_value = rough
    return m

def mat_gold_worn():
    # emas yang memudar karena aus: noise mencampur emas dengan emas pucat
    m = bpy.data.materials.new('GoldWorn')
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes
    l = nt.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.28
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 9.0
    noise.inputs['Detail'].default_value = 6.0
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[1].position = 0.62
    mix = n.new('ShaderNodeMixRGB')
    mix.inputs['Color1'].default_value = hexcol('#E9B522')
    mix.inputs['Color2'].default_value = hexcol('#F4DC8C')
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], mix.inputs['Fac'])
    l.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    return m

def mat_navy_worn():
    m = bpy.data.materials.new('NavyWorn')
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes
    l = nt.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = hexcol('#101B45')
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 14.0
    noise.inputs['Detail'].default_value = 8.0
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.52
    ramp.color_ramp.elements[1].position = 0.80
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
    return m

navy = mat_navy_worn()
gold = mat_gold_worn()

# Badan tombol: kubus dengan tepi terkikis (bevel lebar, banyak segmen)
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0, 0, 0))
key = bpy.context.active_object
key.name = 'Keycap'
key.scale = (1.0, 1.0, 0.45)
bpy.ops.object.transform_apply(scale=True)
key.data.materials.append(navy)
bev = key.modifiers.new('Bevel', 'BEVEL')
bev.width = 0.30
bev.segments = 12
bpy.ops.object.shade_smooth()
bpy.context.view_layer.objects.active = key
bpy.ops.object.modifier_apply(modifier='Bevel')


# Permukaan cekung karena ditekan berulang: bola besar yang sedikit masuk ke bagian atas
TOP = 0.45
DEPTH = 0.12
R = 5.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=96, ring_count=64,
                                     location=(0, 0, TOP + R - DEPTH))
dish = bpy.context.active_object
bm = key.modifiers.new('Aus', 'BOOLEAN')
bm.operation = 'DIFFERENCE'
bm.object = dish
bpy.context.view_layer.objects.active = key
bpy.ops.object.modifier_apply(modifier='Aus')
bpy.data.objects.remove(dish, do_unlink=True)

# Tanda "/" emas, duduk di dasar cekungan
bpy.ops.object.text_add(location=(-0.62, -0.62, 0.22))
txt = bpy.context.active_object
txt.name = 'Slash'
txt.data.body = '/'
txt.data.size = 1.8
txt.data.extrude = 0.14
txt.data.materials.append(gold)
bpy.ops.object.convert(target='MESH')
txt = bpy.context.active_object
bpy.ops.object.shade_smooth()

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# Kamera: tiga perempat dari bawah, dramatis
cam_data = bpy.data.cameras.new('Cam')
cam_data.lens = 60
cam = bpy.data.objects.new('Cam', cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (2.6, -4.0, 3.6)
look_at(cam, (0, 0, 0.15))
scn.camera = cam

# Cahaya keras: lampu kunci spot dari depan-kanan atas, lampu tepi dari belakang
def spot(name, loc, energy, size):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = energy
    ld.spot_size = size
    ld.spot_blend = 0.25
    ld.shadow_soft_size = 0.15
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, (0, 0, 0.2))
    return ob

spot('Key', (4.5, -4.0, 5.5), 2600, 0.9)
spot('Rim', (-3.5, 4.0, 3.5), 900, 0.9)
bg = bpy.data.lights.new('Fill', 'AREA')
bg.energy = 60
bg.size = 6
fill = bpy.data.objects.new('Fill', bg)
bpy.context.collection.objects.link(fill)
fill.location = (0, -6, 4)
look_at(fill, (0, 0, 0))

bpy.ops.render.render(write_still=True)
print('SELESAI', a.out, 'samples', a.samples, 'size', a.size)
