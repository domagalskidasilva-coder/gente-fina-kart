"""Abre um GLB de carro, mede e tira 3 fotos rapidas. Uso: blender -b --python ver_carro.py -- arq.glb saida.png [so_medidas]"""
import bpy, sys, math
from mathutils import Vector
A, S = sys.argv[sys.argv.index('--')+1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A); sc = bpy.context.scene; bpy.context.view_layer.update()
ms = [o for o in sc.objects if o.type == 'MESH']; T = [[9e9]*3, [-9e9]*3]
for o in ms:
    P = [o.matrix_world @ Vector(b) for b in o.bound_box]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; T[0] = [min(a, b) for a, b in zip(T[0], lo)]; T[1] = [max(a, b) for a, b in zip(T[1], hi)]
    print('P', o.name[:34], '|', (o.data.materials[0].name if o.data.materials and o.data.materials[0] else '-')[:22], '|', len(o.data.polygons), [round((a+b)/2, 2) for a, b in zip(lo, hi)], [round(b-a, 2) for a, b in zip(lo, hi)])
print('TOTAL', [round(v, 2) for v in T[0]], [round(v, 2) for v in T[1]]); c = Vector([(a+b)/2 for a, b in zip(*T)]); R = max(b-a for a, b in zip(*T))
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.show_cavity = True; sc.render.resolution_x = 640; sc.render.resolution_y = 400; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = R*1.12; cam.data.clip_end = 1000*R; sc.collection.objects.link(cam); sc.camera = cam; sc.world = bpy.data.worlds.new('w')
for i, d in enumerate([(1, -1.1, .6), (-1, 1.1, .6), (1, 0, 0), (0, 0, 1)]):
    d = Vector(d).normalized(); cam.location = c+d*R*3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = S.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True)
