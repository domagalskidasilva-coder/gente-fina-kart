# tira so a taca do cenario antigo: blender --background --python separa_taca.py -- cenario_antigo.glb saida.glb
import bpy, sys
a, b = sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a); t = [o for o in bpy.data.objects if o.name == 'taca']; print('ACHOU', [o.name for o in t]); bpy.ops.object.select_all(action='DESELECT')
for o in t: o.select_set(True); [c.select_set(True) for c in o.children_recursive]
for m in bpy.data.materials:
    if m.name.startswith('ouro') and m.use_nodes: n = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); n.inputs['Metallic'].default_value = 1; n.inputs['Roughness'].default_value = .2
bpy.ops.export_scene.gltf(filepath=b, use_selection=True, export_yup=True)
