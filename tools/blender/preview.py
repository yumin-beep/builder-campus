import bpy, sys, os, math
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world, scene
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; out = a[0]; views = a[1:]
W = world.W; M = scene.materials(); W.build(M); scene.setup(W, True); sc = bpy.context.scene
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x = 1280; sc.render.resolution_y = 720; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6
V = {'wide': ((-6, -46, 17), (0, 3, 3.2), 24), 'club': ((-21.5, -10, 3.6), (-21.5, 3, 1.7), 34), 'arcade': ((-9.8, -11, 3.6), (-9.8, 3, 1.8), 34), 'plaza': ((0, -11, 3.8), (0, 3, 1.9), 34), 'work': ((9.4, -10.5, 3.6), (9.4, 3, 1.7), 34), 'office': ((21, -10.5, 3.6), (21, 3, 1.8), 34), 'inter': ((25.35, 3.4, 1.95), (20.5, 3.85, 1.15), 40)}
for v in views:
    p, t, f = V[v]; co.location = p; co.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(f*1.6); sc.render.filepath = f'{out}/pv_{v}.png'; bpy.ops.render.render(write_still=True); print('DONE', v)
