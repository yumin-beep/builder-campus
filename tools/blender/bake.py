"""geo: UV 펴기 + GLB·JSON 내보내기, .blend 저장 / lm: 라이트맵 굽기 / probe: 캐릭터용 조명 SH 굽기
blender -b --python bake.py -- geo|lm|probe [구역...]"""
import bpy, sys, os, math, json, time, numpy as np, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); a = sys.argv[sys.argv.index('--')+1:]; mode = a[0]; only = a[1:]
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); PUB = ROOT+'/app/public'; TMP = os.environ['BAKE_TMP']; os.makedirs(TMP, exist_ok=True)
SIZE = {'ground': 2048, 'club': 2048, 'arcade': 2048, 'plaza': 2048, 'work': 2048, 'office': 2048, 'hill': 1024, 'alley': 512, 'alley2': 512, 'street': 512}; MAXV = 3.0; SPP = int(os.environ.get('SPP', 512))
if mode == 'geo':
    bpy.ops.wm.read_factory_settings(use_empty=True); import world, scene
    W = world.W; M = scene.materials(); obs = W.build(M); scene.setup(W)
    for n, o in obs.items():
        t = time.time(); me = o.data; u2 = me.uv_layers.new(name='UV1', do_init=False); me.uv_layers.active = u2; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        em = [i for i, m in enumerate(me.materials) if m.name in ('glow', 'neon', 'glowlow', 'glass', 'wire')]; mi = np.zeros(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', mi); sel = ~np.isin(mi, em); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        me.polygons.foreach_set('select', sel); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=1.6/SIZE[n], margin_method='FRACTION', area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.zeros(len(me.loops)*2, 'f'); me.uv_layers['UV1'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); area = 0
        for p in list(me.polygons):
            if sel[p.index]:
                q = uv[list(p.loop_indices)]; area += abs(np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]))/2
        me.uv_layers.active = me.uv_layers['UV1']; me.uv_layers['UV0'].active_render = True; w3 = sum(p.area for p in me.polygons if sel[p.index]); print('UV', n, 'fill %.2f' % area, 'cm/texel %.2f' % (100*math.sqrt(w3/(max(area, 1e-6)*SIZE[n]**2))), '%.1fs' % (time.time()-t))
    bpy.ops.wm.save_as_mainfile(filepath=TMP+'/world.blend')
    json.dump(dict(quads=W.quads, solids=W.solids, anchors=W.anchors, maxv=MAXV, zones=list(obs)), open(PUB+'/world.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    # 내보낼 땐 이미지 없는 단순 재질로 바꿈
    for m in list(M.values()): m.node_tree.nodes.clear(); o_ = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0], o_.inputs[0]); vc = m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; m.node_tree.links.new(vc.outputs[0], b.inputs['Base Color'])
    # 재질별로 나눔 (한 메시에 재질이 여럿이면 점 색이 첫 재질에만 실림)
    parts = []
    for n, o in obs.items():
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
        for q in bpy.context.selected_objects: q.name = f'{n}_{q.data.materials[q.data.polygons[0].material_index].name if len(q.data.materials) > 1 else q.data.materials[0].name}'; parts.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in parts]
    bpy.ops.export_scene.gltf(filepath=PUB+'/world.glb', export_format='GLB', use_selection=True, export_animations=False, export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_normal_quantization=9, export_draco_texcoord_quantization=14, export_draco_color_quantization=8, export_yup=True)
    print('GLB', os.path.getsize(PUB+'/world.glb')//1024, 'KB')
else:
    bpy.ops.wm.open_mainfile(filepath=TMP+'/world.blend'); import scene; sc = bpy.context.scene; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.render.use_persistent_data = True; bk = sc.render.bake; bk.use_pass_color = False; bk.use_pass_direct = bk.use_pass_indirect = True; bk.margin = 4; bk.margin_type = 'EXTEND'
if mode == 'lm':
    os.makedirs(PUB+'/l', exist_ok=True)
    def denoise(img, n):
        t = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); i = t.nodes.new('CompositorNodeImage'); i.image = img; d = t.nodes.new('CompositorNodeDenoise'); o = t.nodes.new('NodeGroupOutput'); t.links.new(i.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0])
        s2 = bpy.data.scenes.new('c'); s2.compositing_node_group = t; s2.render.use_compositing = True; s2.render.resolution_x = s2.render.resolution_y = n; s2.render.resolution_percentage = 100; s2.render.image_settings.file_format = 'OPEN_EXR'; s2.render.image_settings.color_depth = '32'; s2.view_settings.view_transform = 'Raw'; s2.render.filepath = f'{TMP}/dn.exr'
        cam = bpy.data.objects.new('cc', bpy.data.cameras.new('cc')); s2.collection.objects.link(cam); s2.camera = cam; bpy.ops.render.render(write_still=True, scene=s2.name); r = bpy.data.images.load(f'{TMP}/dn.exr'); a = np.zeros(n*n*4, 'f'); r.pixels.foreach_get(a); bpy.data.scenes.remove(s2); return a.reshape(n, n, 4)
    for n in (only or list(SIZE)):
        t = time.time(); S = SIZE[n]; o = bpy.data.objects[n]; img = bpy.data.images.new('lm_'+n, S, S, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'
        for s in o.material_slots:
            nt = s.material.node_tree; nd = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); nd.name = 'BAKE'; nd.image = img; nt.nodes.active = nd
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers['UV1']
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=4, margin_type='EXTEND', use_clear=True); t1 = time.time()-t
        raw = np.zeros(S*S*4, 'f'); img.pixels.foreach_get(raw); raw = raw.reshape(S, S, 4)[..., :3]; img.filepath_raw = f'{TMP}/lm_{n}.exr'; img.file_format = 'OPEN_EXR'; img.save()
        try: d = denoise(img, S)[..., :3]; ok = abs(d.mean()-raw.mean()) < .25*raw.mean()+1e-4
        except Exception as e: print('DN ERR', repr(e)[:300]); ok = False
        px = d if ok else raw; q = np.clip(px/MAXV, 0, 1); q = np.where(q < .0031308, q*12.92, 1.055*q**(1/2.4)-.055); q = np.clip(q+(np.random.default_rng(1).random(q.shape)-.5)/255, 0, 1)
        out = bpy.data.images.new('o', S, S); f = np.ones((S, S, 4), 'f'); f[..., :3] = q; out.colorspace_settings.name = 'Non-Color'; out.pixels.foreach_set(f.ravel()); out.filepath_raw = f'{TMP}/lm_{n}.png'; out.file_format = 'PNG'; out.save()
        subprocess.run(['cwebp', '-quiet', '-q', '88', '-m', '6', '-sharp_yuv', f'{TMP}/lm_{n}.png', '-o', f'{PUB}/l/{n}.webp']); subprocess.run(['cwebp', '-quiet', '-q', '84', '-m', '6', '-sharp_yuv', '-resize', str(S//2), str(S//2), f'{TMP}/lm_{n}.png', '-o', f'{PUB}/l/{n}_s.webp'])
        print('LM', n, 'bake %.1fs total %.1fs' % (t1, time.time()-t), 'denoise', ok, 'mean %.3f p99 %.2f' % (raw.mean(), np.percentile(raw, 99)), os.path.getsize(f'{PUB}/l/{n}.webp')//1024, 'KB')
if mode == 'probe':
    W = json.load(open(PUB+'/world.json')); xs = np.arange(-26.25, 26.3, 1.25); ys = [-5.6, -3.6, -1.6, .2, 1.9, 3.2, 4.4, 5.4]; z = .95
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); ico = bpy.context.object; dirs = np.array([v.co[:] for v in ico.data.vertices]); faces = [tuple(p.vertices) for p in ico.data.polygons]; bpy.data.objects.remove(ico); V = []; F = []; k = len(dirs)
    for y in ys:
        for x in xs: b = len(V); V += [(x+d[0]*.04, y+d[1]*.04, z+d[2]*.04) for d in dirs]; F += [tuple(b+i for i in f) for f in faces]
    me = bpy.data.meshes.new('pr'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True]*len(F)); ca = me.color_attributes.new('P', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ca; m = bpy.data.materials.new('pr'); m.use_nodes = True; me.materials.append(m); o = bpy.data.objects.new('pr', me); bpy.context.scene.collection.objects.link(o)
    for at in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(o, at, False)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    c = np.zeros(len(V)*4, 'f'); me.color_attributes['P'].data.foreach_get('color', c); c = c.reshape(len(ys)*len(xs), k, 4)[..., :3]
    # three.js 좌표(x, z, -y)로 바꾼 방향에서 2차 SH 최소제곱
    dx, dy, dz = dirs[:, 0], dirs[:, 2], -dirs[:, 1]; B = np.stack([np.ones(k), dy, dz, dx, dx*dy, dy*dz, 3*dz*dz-1, dx*dz, dx*dx-dy*dy], 1); P = np.linalg.pinv(B); sh = np.einsum('ij,pjc->pic', P, c).reshape(len(ys), len(xs), 9, 3)
    bad = np.zeros((len(ys), len(xs)), bool)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs): bad[j, i] = any(s[0]-.03 < x < s[2]+.03 and s[1]-.03 < y < s[3]+.03 for s in W['solids'])
    lum = sh[..., 0, :].mean(-1)
    for j in range(len(ys)):
        for i in range(len(xs)):
            if bad[j, i]:
                b = min(((abs(i-q)+abs(j-r)*1.5, r, q) for r in range(len(ys)) for q in range(len(xs)) if not bad[r, q]), default=None); sh[j, i] = sh[b[1], b[2]]
    json.dump(dict(x0=float(xs[0]), dx=1.25, nx=len(xs), ys=ys, sh=[round(float(v), 3) for v in sh.ravel()]), open(PUB+'/probes.json', 'w'), separators=(',', ':')); print('PROBE', sh.shape, 'bad', int(bad.sum()), 'lum', lum.min(), lum.max(), os.path.getsize(PUB+'/probes.json')//1024, 'KB')
