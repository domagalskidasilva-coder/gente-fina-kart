"""Tira fotos de conferencia. Uso: blender --background --python boneco.py --python fotos.py -- --saida pasta [--vistas rosto,frente]"""
import bpy, sys, math, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; OUT = A[A.index('--saida')+1]; V = A[A.index('--vistas')+1].split(',') if '--vistas' in A else ['rosto', 'frente', 'lado', 'costas']
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 640; sc.render.resolution_y = 800
try: sc.eevee.taa_render_samples = 24
except Exception: pass
sc.view_settings.view_transform = 'Khronos PBR Neutral' if 'Khronos PBR Neutral' in [i.name for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .47, .56, 1); bg.inputs[1].default_value = .75
def luz(p, alvo, e, t, c=(1, 1, 1)):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = t; d.color = c; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(alvo)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
luz((-1.6, -2.4, 2.6), (0, 0, 1), 95, 1.4, (1, .96, .9)); luz((2.4, -1.6, 1.4), (0, 0, .9), 30, 2, (.8, .88, 1)); luz((.8, 2.4, 2.4), (0, 0, 1.1), 110, 1.2, (1, .8, .75)); luz((-2, 2, 1.6), (0, 0, 1), 50, 1.2, (.7, .8, 1))
bpy.ops.mesh.primitive_plane_add(size=20); m = bpy.data.materials.new('chao'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.30, .34, .42, 1); bpy.context.object.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
VS = {'kart': ((2.2, -3.0, 1.9), (0, -.05, .62), 50), 'kart_tras': ((-1.7, 3.2, 2.0), (0, 0, .62), 50), 'kart_lado': ((3.8, -.2, 1.0), (0, 0, .62), 50), 'costas_rosto': ((1.1, 1.8, 1.5), (0, 0, 1.2), 55), 'rosto': ((.55, -1.9, 1.38), (0, 0, 1.26), 62), 'rosto_frente': ((0, -2, 1.28), (0, 0, 1.26), 62), 'frente': ((.9, -3.6, 1.35), (0, 0, .82), 58), 'lado': ((-3.6, -.6, 1.2), (0, 0, .82), 58), 'costas': ((1.4, 3.3, 1.5), (0, 0, .82), 58)}
if '--retrato' in A:                      # rosto recortado, para as telas do jogo
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 384; sc.render.image_settings.color_mode = 'RGBA'
    for o in list(bpy.data.objects):
        if o.name.startswith('Plan'): o.hide_render = True
    V = ['retrato']
VS.update({'retrato': ((.62, -2.0, 1.32), (0, 0, 1.20), 74)})
VS.update({'correr': ((-2.6, -2.4, 1.1), (0, 0, .82), 58), 'comemorar': ((.9, -3.6, 1.2), (0, 0, .95), 50)})
PRE = A[A.index('--prefixo')+1] if '--prefixo' in A else ''
for n in V:
    if n in ('correr', 'comemorar'): bpy.data.objects['boneco'].animation_data.action = bpy.data.actions[n]; sc.frame_set({'correr': 4, 'comemorar': 9}[n])
    p, a, f = VS[n]; co.location = p; co.rotation_euler = (Vector(a)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = f
    sc.render.filepath = os.path.join(OUT, PRE+n+'.png'); bpy.ops.render.render(write_still=True)
print('TRIS', sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Plan') for p in o.data.polygons))
