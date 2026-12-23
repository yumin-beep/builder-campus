"""게임 원본 리그(.blend)를 웹용 GLB로 줄여 내보냄. 사용: blender -b --python chars.py -- <원본폴더> <출력폴더> [이름...]"""
import bpy, sys, os, mathutils
a = sys.argv[sys.argv.index('--')+1:]
SRC, OUT, only = a[0], a[1], a[2:]
CH = {'Hero': (17000, 1024), 'HeroSister': (6500, 512), 'Student': (6500, 512), 'CafeOwner': (6500, 512), 'RedPandaOwner': (6500, 512),
      'RatRapper': (6500, 512), 'CorpInterviewer': (7500, 768), 'ShadyCEO': (7500, 768), 'BearBoss': (7500, 768),
      'Grandmother': (6500, 512), 'DogPostman': (6500, 512), 'OfficeWorker': (6500, 512)}
os.makedirs(OUT, exist_ok=True)
for name, (tris, tex) in CH.items():
    if only and name not in only: continue
    f = f'{SRC}/BaeksuCat_Hero_v3_rig.blend' if name == 'Hero' else f'{SRC}/NPC/{name}/NPC_{name}_rig.blend'
    if not os.path.exists(f): print('MISSING', name); continue
    bpy.ops.wm.open_mainfile(filepath=f)
    mesh = max([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('SK_')], key=lambda o: len(o.data.polygons))
    arm = mesh.find_armature() or next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for o in list(bpy.data.objects):
        if o not in (mesh, arm): bpy.data.objects.remove(o, do_unlink=True)
    for x in list(bpy.data.actions): bpy.data.actions.remove(x)
    if arm.animation_data: arm.animation_data_clear()
    for pb in arm.pose.bones: pb.matrix_basis = mathutils.Matrix()
    for o in (mesh, arm): o.hide_viewport = o.hide_render = False; o.hide_set(False)
    bpy.context.view_layer.objects.active = mesh; mesh.select_set(True)
    if mesh.data.shape_keys: mesh.shape_key_clear()
    n = sum(len(p.vertices)-2 for p in mesh.data.polygons)
    d = mesh.modifiers.new('dec', 'DECIMATE'); d.ratio = min(1, tris/n); d.use_collapse_triangulate = True
    while mesh.modifiers.find('dec') > 0: bpy.ops.object.modifier_move_up(modifier='dec')
    bpy.ops.object.modifier_apply(modifier='dec')
    for m in mesh.data.materials:
        nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
        img = None
        def walk(node, depth=0):
            global img
            if node.type == 'TEX_IMAGE' and node.image: return node.image
            for i in node.inputs:
                for l in i.links:
                    r = walk(l.from_node, depth+1)
                    if r: return r
        if b.inputs['Base Color'].links: img = walk(b.inputs['Base Color'].links[0].from_node)
        if not img: img = next(x.image for x in nt.nodes if x.type == 'TEX_IMAGE' and x.image and x.image.colorspace_settings.name == 'sRGB')
        img = img.copy(); img.scale(tex, tex); img.pack()
        nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
        b.inputs['Roughness'].default_value = .8
        nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], o.inputs[0])
    # 가장 긴 UV만 남김
    act = mesh.data.uv_layers.active or mesh.data.uv_layers[0]
    for u in [u.name for u in mesh.data.uv_layers if u.name != act.name]: mesh.data.uv_layers.remove(mesh.data.uv_layers[u])
    for c in [c.name for c in mesh.data.color_attributes]: mesh.data.color_attributes.remove(mesh.data.color_attributes[c])
    arm.select_set(True)
    out = f'{OUT}/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_image_format='WEBP', export_image_quality=82,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=13, export_draco_normal_quantization=9, export_draco_texcoord_quantization=12, export_draco_generic_quantization=10, export_yup=True, export_tangents=False)
    hd = arm.data.bones['head'].tail_local if 'head' in arm.data.bones else None
    print('OK', name, 'tris', sum(len(p.vertices)-2 for p in mesh.data.polygons), 'dim', tuple(round(x, 2) for x in mesh.dimensions), 'armscale', tuple(arm.scale), 'rot', tuple(round(x,2) for x in arm.rotation_euler), os.path.getsize(out)//1024, 'KB', 'bones', len(arm.data.bones))
