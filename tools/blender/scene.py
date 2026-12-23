"""world.py로 만든 구역에 재질·조명을 붙임 (미리보기·굽기 공용)"""
import bpy, math, os
from mathutils import Matrix, Vector
from kit import TEX
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../app/public/t')
EM = {'glow': 1.6, 'neon': 9.0, 'glowlow': .8, 'wire': .3}
def materials():
    M = {}
    def new(n):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); return m, nt, o
    for n, r, me in (('matte', .85, 0), ('satin', .42, 0), ('gloss', .12, 0), ('metal', .34, 1), ('leaf', .7, 0)):
        m, nt, o = new(n); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'
        b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me*.0; nt.links.new(c.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], o.inputs[0]); M[n] = m
    for n, k in EM.items():
        m, nt, o = new(n); e = nt.nodes.new('ShaderNodeEmission'); c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; e.inputs[1].default_value = k; nt.links.new(c.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); M[n] = m
    m, nt, o = new('glass'); b = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(b.outputs[0], o.inputs[0]); M['glass'] = m
    for n in TEX:
        m, nt, o = new(n); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{T}/{n}.webp', check_existing=True); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UV0'
        c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(c.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .3 if n == 'asph' else .75; nt.links.new(b.outputs[0], o.inputs[0]); M[n] = m
    return M
def setup(W, preview=False):
    sc = bpy.context.scene; col = sc.collection; qobjs = []
    for i, L in enumerate(W.lights):
        k = L[0]
        if k == 'quad':
            _, pts, c, e = L; me = bpy.data.meshes.new('q'); me.from_pydata(pts, [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('q'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial')
            if e: s = nt.nodes.new('ShaderNodeEmission'); s.inputs[0].default_value = (*c, 1); s.inputs[1].default_value = e*.55
            else: s = nt.nodes.new('ShaderNodeBsdfDiffuse'); s.inputs[0].default_value = (*c, 1)
            nt.links.new(s.outputs[0], o.inputs[0]); me.materials.append(m); ob = bpy.data.objects.new('q', me); col.objects.link(ob); qobjs.append(ob); continue
        _, p, c, pw, size, sy, rot = L; t = {'point': 'POINT', 'area': 'AREA', 'spot': 'SPOT', 'spotd': 'SPOT'}[k]; d = bpy.data.lights.new('l', t); d.color = c; d.energy = pw
        if t == 'AREA': d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy or size
        else: d.shadow_soft_size = size
        if t == 'SPOT': d.spot_size = math.radians(118 if k == 'spot' else 62); d.spot_blend = .7
        ob = bpy.data.objects.new('l', d); ob.location = p; ob.rotation_euler = [math.radians(a) for a in rot]; col.objects.link(ob)
    s = bpy.data.lights.new('moon', 'SUN'); s.color = (.5, .64, 1); s.energy = .55; s.angle = math.radians(14); o = bpy.data.objects.new('moon', s); o.rotation_euler = (math.radians(48), 0, math.radians(-32)); col.objects.link(o)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); b = nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.012, .016, .035, 1); e[1].position = 1; e[1].color = (.05, .1, .27, 1); x = e.new(.5); x.color = (.17, .13, .22, 1); x = e.new(.62); x.color = (.075, .12, .28, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    for a, c in ((tc.outputs['Generated'], sx.inputs[0]), (sx.outputs[2], mr.inputs[0]), (mr.outputs[0], r.inputs[0]), (r.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])): nt.links.new(a, c)
    b.inputs[1].default_value = 1.0
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'; sc.cycles.use_light_tree = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 6; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    return qobjs
