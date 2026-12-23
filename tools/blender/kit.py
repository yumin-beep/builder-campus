"""골목 디오라마용 모델링 도구. 정점·면을 구역별 버킷에 쌓고 한 번에 메시로 만듦. 단위 m, 정면은 -Y."""
import bpy, math, numpy as np, random
from mathutils import Matrix, Vector

def lin(h):
    if not isinstance(h, str): return tuple(h)
    h = h.lstrip('#'); h = ''.join(x*2 for x in h) if len(h) == 3 else h; c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)

def shade(col, k):
    return tuple(min(1, max(0, x*k)) for x in lin(col))

TEX = {'brick': 1.6, 'block': .8, 'jang': 1.8, 'roof': 3.0, 'terr': .6, 'woodD': .8, 'woodL': .8, 'prints': 1, 'floral': .53,
       'paver': 1.2, 'vinyl': .9, 'check': 1.2, 'plank': 2.0, 'asph': 3.0, 'stone': 1.6}

class Zone:
    def __init__(s, name): s.name = name; s.v = []; s.n = []; s.c = []; s.f = []; s.m = []; s.uv = []; s.nolm = []
class World:
    def __init__(s):
        s.zones = {}; s.z = None; s.T = Matrix(); s.stack = []; s.solids = []; s.quads = []; s.anchors = {}; s.lights = []; s.rng = random.Random(7)
    def zone(s, n):
        s.z = s.zones.setdefault(n, Zone(n)); return s
    def push(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, sc=1):
        s.stack.append(s.T.copy()); s.T = s.T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Scale(sc, 4); return s
    def pop(s): s.T = s.stack.pop()
    def __enter__(s): return s
    def __exit__(s, *a): s.pop()

    def add(s, verts, norms, faces, cls, col, uvs=None, nolm=False):
        z = s.z; b = len(z.v); T = s.T; N = T.to_3x3()
        cols = None
        if isinstance(col, list): cols = [lin(c) for c in col]
        else: c = lin(col)
        for i, p in enumerate(verts):
            z.v.append(tuple(T @ Vector(p))); n = N @ Vector(norms[i]); n.normalize(); z.n.append(tuple(n)); z.c.append(cols[i] if cols else c)
        for k, f in enumerate(faces):
            q = [Vector(verts[i]) for i in f]; g = Vector((0, 0, 0))
            for i in range(1, len(q)-1): g += (q[i]-q[0]).cross(q[i+1]-q[0])
            if g.dot(sum((Vector(norms[i]) for i in f), Vector((0, 0, 0)))) < 0:
                f = f[::-1]
                if uvs: uvs[k] = uvs[k][::-1]
            z.f.append([b+i for i in f]); z.m.append(cls); z.nolm.append(nolm)
            if uvs: z.uv.append([tuple(q) for q in uvs[k]])
            elif cls in TEX and cls != 'prints':
                t = TEX[cls]; pts = [Vector(verts[i]) for i in f]; nn = (pts[1]-pts[0]).cross(pts[2]-pts[0]); a = [abs(x) for x in nn]
                ps = [T @ p for p in pts]; nw = N @ nn; a = [abs(x) for x in nw]
                if a[2] >= a[0] and a[2] >= a[1]: z.uv.append([(p.x/t, p.y/t) for p in ps])
                elif a[1] >= a[0]: z.uv.append([(p.x/t, p.z/t) for p in ps])
                else: z.uv.append([(p.y/t, p.z/t) for p in ps])
            else: z.uv.append([(0, 0)]*len(f))

    def box(s, x0, y0, z0, x1, y1, z1, col, cls='matte', b=.008, hide='', solid=False):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        b = min(b, (x1-x0)*.45, (y1-y0)*.45, (z1-z0)*.45)
        X, Y, Z = (x0, x1), (y0, y1), (z0, z1); V = []; Nn = []; F = []; idx = {}
        for ix in (0, 1):
            for iy in (0, 1):
                for iz in (0, 1):
                    sx, sy, sz = (1-2*ix), (1-2*iy), (1-2*iz); p = (X[ix], Y[iy], Z[iz])
                    for a in range(3):
                        q = [p[0]+sx*b, p[1]+sy*b, p[2]+sz*b]; q[a] = p[a]; n = [0, 0, 0]; n[a] = -(sx, sy, sz)[a]
                        idx[(ix, iy, iz, a)] = len(V); V.append(q); Nn.append(n)
        def face(a, side):
            o = [(0, 0), (1, 0), (1, 1), (0, 1)]; r = []
            for u, w in o:
                k = [0, 0, 0]; k[a] = side; k[(a+1) % 3] = u; k[(a+2) % 3] = w; r.append(idx[(*k, a)])
            return r if side else r[::-1]
        for a in range(3):
            for side in (0, 1):
                if 'xyzXYZ'[a+3*side] in hide: continue
                F.append(face(a, side))
        if b > .0015:
            for a in range(3):
                a1, a2 = (a+1) % 3, (a+2) % 3
                for u in (0, 1):
                    for w in (0, 1):
                        if 'xyzXYZ'[a1+3*u] in hide or 'xyzXYZ'[a2+3*w] in hide: continue
                        k0 = [0]*3; k0[a1] = u; k0[a2] = w; k1 = k0[:]; k1[a] = 1
                        q = [idx[(*k0, a1)], idx[(*k1, a1)], idx[(*k1, a2)], idx[(*k0, a2)]]
                        F.append(q if (u ^ w) else q[::-1])
            for ix in (0, 1):
                for iy in (0, 1):
                    for iz in (0, 1):
                        if any(h in hide for h in ('xX'[ix], 'yY'[iy], 'zZ'[iz])): continue
                        t = [idx[(ix, iy, iz, a)] for a in range(3)]; F.append(t if (ix ^ iy ^ iz) else t[::-1])
        s.add(V, Nn, F, cls, col)
        if solid: s.solid(x0, y0, x1, y1)

    def cbox(s, cx, cy, z0, w, d, h, col, cls='matte', b=.008, hide='', solid=False): s.box(cx-w/2, cy-d/2, z0, cx+w/2, cy+d/2, z0+h, col, cls, b, hide, solid)

    def cyl(s, x, y, z, r, h, col, cls='matte', seg=16, axis='z', r2=None, b=.006, caps='bt'):
        r2 = r if r2 is None else r2; b = min(b, h*.4, r*.5); prof = []
        if 'b' in caps: prof += [(0, 0, 'c')]
        prof += [(r, 0, 's'), (r2, h, 's')]
        if 't' in caps: prof += [(0, h, 'c')]
        V = []; Nn = []; F = []; ang = [2*math.pi*i/seg for i in range(seg)]
        def m(px, py, pz):
            return (px, py, pz) if axis == 'z' else (pz, px, py) if axis == 'x' else (py, pz, px)
        def ring(rr, zz, nr, nz):
            i0 = len(V)
            for a in ang: V.append(m(rr*math.cos(a), rr*math.sin(a), zz)); Nn.append(m(nr*math.cos(a), nr*math.sin(a), nz))
            return i0
        def join(a, c):
            for i in range(seg): j = (i+1) % seg; F.append([a+i, a+j, c+j, c+i])
        sl = (r-r2)/h if h else 0
        if 'b' in caps:
            a = ring(r-b, 0, 0, -1); F.append([a+i for i in range(seg)][::-1]); q = ring(r, b, 1, sl); join(a, q)
        else: q = ring(r, 0, 1, sl)
        if 't' in caps:
            w = ring(r2, h-b, 1, sl); join(q, w); t = ring(r2-b, h, 0, 1); join(w, t); F.append([t+i for i in range(seg)])
        else: w = ring(r2, h, 1, sl); join(q, w)
        with s.push(x, y, z): s.add(V, Nn, F, cls, col)

    def lathe(s, x, y, z, prof, col, cls='matte', seg=20):
        V = []; Nn = []; F = []; k = len(prof)
        for i, (r, h) in enumerate(prof):
            a = prof[max(0, i-1)]; c = prof[min(k-1, i+1)]; dr, dz = c[0]-a[0], c[1]-a[1]; L = math.hypot(dr, dz) or 1
            for j in range(seg):
                t = 2*math.pi*j/seg; V.append((r*math.cos(t), r*math.sin(t), h)); Nn.append((dz/L*math.cos(t), dz/L*math.sin(t), -dr/L))
        for i in range(k-1):
            for j in range(seg):
                q = (j+1) % seg; F.append([i*seg+j, i*seg+q, (i+1)*seg+q, (i+1)*seg+j])
        with s.push(x, y, z): s.add(V, Nn, F, cls, col)

    def sph(s, x, y, z, r, col, cls='matte', seg=12, sx=1, sy=1, sz=1, jit=0):
        V = []; Nn = []; F = []; rows = max(4, seg//2)
        for i in range(rows+1):
            p = math.pi*i/rows
            for j in range(seg):
                t = 2*math.pi*j/seg; n = (math.sin(p)*math.cos(t), math.sin(p)*math.sin(t), -math.cos(p)); k = r*(1+(s.rng.random()-.5)*jit)
                V.append((n[0]*k*sx, n[1]*k*sy, n[2]*k*sz)); Nn.append((n[0]/sx, n[1]/sy, n[2]/sz))
        for i in range(rows):
            for j in range(seg):
                q = (j+1) % seg; f = [i*seg+j, i*seg+q, (i+1)*seg+q, (i+1)*seg+j]
                F.append(f[:1]+f[2:] if i == 0 else f[:3] if i == rows-1 else f)
        with s.push(x, y, z): s.add(V, Nn, F, cls, col)

    def tube(s, pts, r, col, cls='matte', seg=6, close=False):
        P = [Vector(p) for p in pts]; V = []; Nn = []; F = []; up = Vector((0, 0, 1)); n0 = None
        for i, p in enumerate(P):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized()
            if n0 is None: n0 = d.cross(up) if abs(d.z) < .95 else d.cross(Vector((1, 0, 0)))
            n0 = (n0-d*n0.dot(d)).normalized(); bn = d.cross(n0)
            for j in range(seg):
                t = 2*math.pi*j/seg; n = n0*math.cos(t)+bn*math.sin(t); V.append(p+n*r); Nn.append(n)
        for i in range(len(P)-1):
            for j in range(seg):
                q = (j+1) % seg; F.append([i*seg+j, i*seg+q, (i+1)*seg+q, (i+1)*seg+j])
        s.add(V, Nn, F, cls, col)

    def wire(s, a, c, sag=.3, r=.012, col='#15171c', n=10):
        s.tube([(a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t, a[2]+(c[2]-a[2])*t-sag*4*t*(1-t)) for t in [i/n for i in range(n+1)]], r, col, 'wire', seg=4)

    def poly(s, pts, col, cls='matte', uv=None):
        P = [Vector(p) for p in pts]; n = (P[1]-P[0]).cross(P[2]-P[0]).normalized(); s.add(pts, [n]*len(pts), [list(range(len(pts)))], cls, col, [uv] if uv else None)

    def prism(s, pts, y0, y1, col, cls='matte'):
        """XZ 평면 다각형(반시계, 정면에서 봄)을 Y로 밀어냄"""
        n = len(pts)
        if sum(pts[i][0]*pts[(i+1) % n][1]-pts[(i+1) % n][0]*pts[i][1] for i in range(n)) < 0: pts = pts[::-1]
        s.poly([(x, y0, z) for x, z in pts], col, cls); s.poly([(x, y1, z) for x, z in pts][::-1], col, cls)
        for i in range(n):
            a, c = pts[i], pts[(i+1) % n]; s.poly([(a[0], y1, a[1]), (c[0], y1, c[1]), (c[0], y0, c[1]), (a[0], y0, a[1])], col, cls)

    # --- 웹에서 그리는 판 (간판·화면·사진) ---
    def quad(s, name, x, y, z, w, h, col='#8899aa', e=0, rz=0, rx=0, back=True):
        """정면이 -Y인 판. rz: 좌우 회전, rx: 뒤로 눕힘. e: 굽기용 발광 세기"""
        with s.push(x, y, z, rz=rz, rx=rx):
            T = s.T.copy(); q = T.to_quaternion(); p = T.translation; sc = T.to_scale().x
            s.quads.append(dict(n=name, p=[round(v, 4) for v in p], q=[round(v, 5) for v in (q.x, q.y, q.z, q.w)], w=round(w*sc, 4), h=round(h*sc, 4), e=e))
            m = T; s.lights.append(('quad', [tuple(m @ Vector(v)) for v in ((-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2))], lin(col), e))
    def light(s, kind, x, y, z, col, power, size=.2, sy=None, rot=(0, 0, 0)):
        p = s.T @ Vector((x, y, z)); s.lights.append((kind, tuple(p), lin(col), power, size, sy, rot))
    def solid(s, x0, y0, x1, y1):
        P = [s.T @ Vector((x, y, 0)) for x in (x0, x1) for y in (y0, y1)]
        s.solids.append([round(v, 3) for v in (min(p.x for p in P), min(p.y for p in P), max(p.x for p in P), max(p.y for p in P))])
    def anchor(s, id, x, y, z=0, rz=0, **k):
        p = s.T @ Vector((x, y, z)); s.anchors[id] = dict(p=[round(v, 3) for v in p], r=rz, **k)

    # --- 빌드 ---
    def build(s, mats):
        out = {}
        for name, z in s.zones.items():
            if not z.f: continue
            me = bpy.data.meshes.new(name); me.from_pydata(z.v, [], z.f)
            order = sorted(set(z.m)); [me.materials.append(mats[c]) for c in order]; ix = {c: i for i, c in enumerate(order)}
            me.polygons.foreach_set('material_index', [ix[c] for c in z.m]); me.polygons.foreach_set('use_smooth', [True]*len(z.f))
            u = me.uv_layers.new(name='UV0'); loops = [q for p in me.polygons for q in p.loop_indices]; flat = [t for f in z.uv for t in f]
            arr = np.zeros(len(me.loops)*2, 'f'); arr[0::2] = [t[0] for t in flat]; arr[1::2] = [t[1] for t in flat]; u.data.foreach_set('uv', arr)
            ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array([(*c, 1) for c in z.c], 'f').ravel()); me.color_attributes.active_color = ca
            me.validate(clean_customdata=False); me.normals_split_custom_set_from_vertices(z.n)
            o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); out[name] = o
            print('ZONE', name, 'verts', len(z.v), 'tris', sum(len(f)-2 for f in z.f), order)
        return out
