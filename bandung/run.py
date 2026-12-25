# blender -b -P bandung/run.py -- <scene> <first> <last> <step> <scale> <samples>
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--')+1:]; name = a[0]; f0, f1, st, scale, smp = map(int, a[1:6])
if name == 'suara':
    import suara; os.makedirs('bandung/out', exist_ok=True); suara.main('bandung/out'); sys.exit(0)
import kit, anim, bpy
t = time.time(); m = importlib.import_module(name); sc = bpy.context.scene
anim.setup(sc, scale, smp, **getattr(m, 'LOOK', {})); sc.frame_start, sc.frame_end = 0, m.N-1
print('BUILD SECONDS %.0f' % (time.time()-t), name, 'POLYS', sum(len(x.polygons) for x in bpy.data.meshes), 'OBJ', len(bpy.data.objects), flush=True)
os.makedirs('bandung/out', exist_ok=True)
for f in (sorted({int((m.N-1)*k/(st-1)) for k in range(st)}) if f1 < 0 else range(f0, min(f1, m.N-1)+1, st)):
    t = time.time(); sc.frame_set(f)
    if hasattr(m, 'tick'): m.tick(f)
    sc.render.filepath = os.path.abspath('bandung/out/%s_%04d.jpg' % (name, f)); bpy.ops.render.render(write_still=True); print('RENDER SECONDS %.0f' % (time.time()-t), name, f, flush=True)
