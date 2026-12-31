"""백수냥 골목 디오라마. 구역별 메시·충돌·판·조명을 만듦."""
import bpy, math, sys, os, random
sys.path.insert(0, os.path.dirname(__file__))
from kit import World, lin, shade
W = World(); R = random.Random(11)
FLOOR = .16; SIDE = .12

# ---------- 공용 소품 ----------
WARM, COOL = '#ffcf8f', '#dfeaff'
def window(x, z, w, h, y, lit=None, frame='#e9e6df', bars=1, curtain=None, sill=True, grille=False):
    """벽면(y) 앞에 붙는 창"""
    f = .05
    W.box(x-w/2-f, y-.05, z-f, x+w/2+f, y+.02, z, frame); W.box(x-w/2-f, y-.05, z+h, x+w/2+f, y+.02, z+h+f, frame)
    W.box(x-w/2-f, y-.05, z, x-w/2, y+.02, z+h, frame); W.box(x+w/2, y-.05, z, x+w/2+f, y+.02, z+h, frame)
    for i in range(bars): u = x-w/2+w*(i+1)/(bars+1); W.box(u-.02, y-.04, z, u+.02, y+.01, z+h, frame, b=.004)
    if lit:
        W.box(x-w/2, y-.005, z, x+w/2, y+.01, z+h, lit, 'glow', b=0, hide='xXzZY')
        W.light('area', x, y-.12, z+h/2, lit, 5*w*h, w, h, (90, 0, 0))
        if curtain:
            for sg in (-1, 1): W.box(x+sg*w/2, y-.018, z, x+sg*(w/2-w*.24), y-.006, z+h, curtain, b=.003)
    else:
        W.box(x-w/2, y-.01, z, x+w/2, y+.01, z+h, '#1b2740', 'gloss', b=0, hide='xXzZY')
    if sill: W.box(x-w/2-.1, y-.12, z-f-.05, x+w/2+.1, y+.02, z-f, shade(frame, .8))
    if grille:
        for i in range(int(w/.12)+1): u = x-w/2+i*w/int(w/.12); W.box(u-.008, y-.11, z, u+.008, y-.095, z+h, '#c9ccd0', 'metal', b=0)
        for k in (0, .5, 1): W.box(x-w/2, y-.112, z+h*k-.01, x+w/2, y-.093, z+h*k+.01, '#c9ccd0', 'metal', b=0)

def ac(x, y, z):
    W.box(x-.4, y-.3, z, x+.4, y, z+.56, '#d9d7cf', 'satin', b=.02); W.cyl(x-.1, y-.315, z+.28, .22, .02, '#3a3d42', axis='y', seg=20)
    for k in range(3): W.cyl(x-.1, y-.32, z+.28, .07+.06*k, .006, '#8c8f94', 'metal', axis='y', seg=18)
    for i in range(6): W.box(x+.2, y-.306, z+.1+i*.07, x+.36, y-.3, z+.125+i*.07, '#8f8d86', b=0)
    W.box(x-.42, y-.28, z-.05, x-.36, y, z, '#777', 'metal'); W.box(x+.36, y-.28, z-.05, x+.42, y, z, '#777', 'metal')
    W.tube([(x+.38, y-.1, z+.1), (x+.46, y-.08, z), (x+.46, y-.04, z-.5)], .018, '#d8d2c0')

def pipe(pts, r=.022, col='#d8b13a', cls='satin'): W.tube(pts, r, col, cls, seg=7)
def gasline(x, y, z0, z1, dx=.0):
    pipe([(x, y-.06, z0), (x, y-.06, z1)])
    for k in range(int((z1-z0)/1.1)+1): W.box(x-.04, y-.06, z0+.3+k*1.1, x+.04, y, z0+.33+k*1.1, '#8d8f93', 'metal')
    W.box(x-.12, y-.16, z0+.75, x+.12, y-.01, z0+1.1, '#cfcac0', 'satin', b=.02); W.cyl(x, y-.17, z0+.98, .06, .02, '#22252b', 'gloss', axis='y')

def plant(x, y, z, h=.7, pot='#b5654a', leaf='#3f7a4c', n=16):
    W.lathe(x, y, z, [(.0, 0), (.11, 0), (.16, .24), (.17, .26), (.145, .26), (.14, .22), (0, .22)], pot, seg=14)
    for i in range(n):
        a = i*2.4; r = .1+.22*R.random(); hh = z+.22+h*(.35+.65*R.random()); tip = (x+math.cos(a)*r*1.5, y+math.sin(a)*r*1.5, hh-.06)
        mid = (x+math.cos(a)*r*.7, y+math.sin(a)*r*.7, z+.26+(hh-z-.2)*.8); px, py = -math.sin(a)*.055, math.cos(a)*.055; c = shade(leaf, .7+.6*R.random())
        W.add([(x, y, z+.22), (mid[0]+px, mid[1]+py, mid[2]), tip, (mid[0]-px, mid[1]-py, mid[2])], [(math.cos(a)*-.3, math.sin(a)*-.3, 1)]*4, [[0, 1, 2, 3]], 'leaf', c)

def bush(x, y, z, r, col='#40704a', n=26):
    for i in range(n):
        a, b = R.random()*6.28, math.acos(R.random()); p = (x+r*math.sin(b)*math.cos(a), y+r*math.sin(b)*math.sin(a), z+r*.8*math.cos(b)); s = r*.45*(.7+.6*R.random()); nn = (math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), math.cos(b)+.3)
        t = (-math.sin(a), math.cos(a), 0); u = (math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), -math.sin(b))
        W.add([tuple(p[k]+s*(t[k]*q+u[k]*w) for k in range(3)) for q, w in ((-1, 0), (0, -.6), (1, 0), (0, .6))], [nn]*4, [[0, 1, 2, 3]], 'leaf', shade(col, .6+.8*R.random()))

def stool(x, y, z, col='#c8443c'):
    W.cyl(x, y, z+.44, .17, .07, col, 'satin', seg=18, b=.02); W.cyl(x, y, z+.4, .175, .05, '#c9ccd0', 'metal', seg=18); W.cyl(x, y, z+.03, .025, .4, '#c9ccd0', 'metal', seg=8); W.cyl(x, y, z, .17, .03, '#2a2c31', seg=18, r2=.12)

def chair(x, y, z, rz=0, col='#2f3b52', leg='#b9bdc4', back=.46, pad=True):
    with W.push(x, y, z, rz=rz):
        W.box(-.22, -.22, .42, .22, .22, .47, col, 'satin', b=.02)
        W.box(-.21, .2, .56, .21, .235, .5+back, col, 'satin', b=.015)
        for sx in (-1, 1):
            W.tube([(sx*.2, -.2, 0), (sx*.2, -.2, .42)], .013, leg, 'metal', 5); W.tube([(sx*.2, .24, 0), (sx*.2, .19, .42), (sx*.2, .225, .5+back)], .013, leg, 'metal', 5)

def desk(x0, y0, z, x1, y1, h=.73, top='woodL', leg='#2b2e35'):
    W.box(x0, y0, z+h-.035, x1, y1, z+h, '#ffffff' if top in ('woodL', 'woodD') else top, top if top in ('woodL', 'woodD') else 'satin', b=.006)
    for x in (x0+.06, x1-.06):
        for y in (y0+.06, y1-.06): W.box(x-.02, y-.02, z, x+.02, y+.02, z+h-.035, leg, 'satin', b=.004)
    W.box(x0+.06, y1-.07, z+h-.12, x1-.06, y1-.05, z+h-.035, leg, 'satin', b=.003)

def monitor(name, x, y, z, w=.62, h=.36, rz=0, e=3, col='#7fa7ff', stand=True):
    with W.push(x, y, z, rz=rz):
        zb = .16 if stand else 0
        W.box(-w/2-.015, 0, zb-.015, w/2+.015, .035, zb+h+.015, '#16181d', 'satin', b=.006)
        W.quad(name, 0, -.003, zb+h/2, w, h, col, e)
        if stand: W.box(-.025, .03, .01, .025, .05, zb+.1, '#22252b', 'satin'); W.box(-.12, -.07, 0, .12, .1, .012, '#22252b', 'satin')

def laptop(name, x, y, z, rz=0, e=2.5, col='#cfe0ff'):
    with W.push(x, y, z, rz=rz):
        W.box(-.17, -.12, 0, .17, .12, .016, '#b9bdc6', 'satin', b=.005); W.box(-.145, -.02, .0165, .145, .1, .0175, '#2a2d34', b=0)
        with W.push(0, .115, .014, rx=-14):
            W.box(-.17, 0, 0, .17, .008, .225, '#b9bdc6', 'satin', b=.003); W.quad(name, 0, -.002, .115, .315, .197, col, e)

def keyboard(x, y, z, rz=0, col='#23262d', keys='#4b505b'):
    with W.push(x, y, z, rz=rz):
        W.box(-.2, -.06, 0, .2, .06, .016, col, 'satin', b=.005)
        for r in range(4):
            for c in range(13): W.box(-.186+c*.0288, -.05+r*.026, .016, -.186+c*.0288+.023, -.05+r*.026+.021, .023, keys if (r*c) % 7 else '#c96', b=0, hide='z')
        W.sph(.28, 0, .012, .032, col, 'satin', seg=10, sy=1.5, sz=.6)

def mug(x, y, z, col='#e8e4da'):
    W.cyl(x, y, z, .036, .085, col, 'satin', seg=14, caps='b'); W.cyl(x, y, z+.07, .033, .002, '#3b2417', seg=12); W.tube([(x+.034, y, z+.066), (x+.062, y, z+.055), (x+.06, y, z+.03), (x+.034, y, z+.02)], .007, col, 'satin', 5)

def books(x, y, z, w, d=.16, h=.23, vert=True):
    cols = ['#c14b3a', '#2d5f8b', '#e4b84c', '#3f7f61', '#efe9dc', '#5b4a7d', '#d97f43', '#26324a', '#9fb7c4']; u = x
    while u < x+w-.02:
        t = .018+.03*R.random(); hh = h*(.72+.28*R.random()); W.box(u, y-d*(.8+.2*R.random()), z, min(u+t, x+w), y, z+hh, R.choice(cols), 'satin', b=.002, hide='z'); u += t+.001

def shelf(x0, y0, z0, x1, y1, z1, rows=3, col='#6d4a30', fill=True):
    t = .025; c = '#ffffff'
    for z in [z0+(z1-z0-t)*i/rows for i in range(rows+1)]: W.box(x0, y0, z, x1, y1, z+t, c, 'woodD', b=.003)
    for x in (x0, x1-t): W.box(x, y0, z0, x+t, y1, z1, c, 'woodD', b=.003)
    W.box(x0, y1-.01, z0, x1, y1, z1, c, 'woodD', b=0)
    if fill:
        rh = (z1-z0-t)/rows
        for i in range(rows):
            zz = z0+rh*i+t; u = x0+.05
            while u < x1-.15:
                k = R.random()
                if k < .62: ww = min(.2+.3*R.random(), x1-.05-u); books(u, y1-.03, zz, ww, h=min(.25, rh*.85)); u += ww+.05
                elif k < .8: W.lathe(u+.08, (y0+y1)/2, zz, [(0, 0), (.05, 0), (.07, .08), (.03, .16), (.04, .2), (.03, .2)], R.choice(['#d9d2c3', '#33556b', '#a8553f']), 'satin', 12); u += .2
                else: W.box(u, y0+.04, zz, u+.2, y1-.04, zz+min(.17, rh*.7), R.choice(['#c9a26d', '#dcd6c8', '#4b6f7f']), b=.006); u += .26

def lamp_pendant(x, y, ztop, drop=.9, col='#22252b', warm='#ffd9a0', p=38):
    W.tube([(x, y, ztop), (x, y, ztop-drop)], .006, '#15171b', seg=5); z = ztop-drop
    W.lathe(x, y, z-.2, [(.19, 0), (.18, .03), (.09, .14), (.035, .19), (.03, .23), (0, .23)], col, 'satin', 20); W.lathe(x, y, z-.2, [(.185, .004), (.17, .03), (.08, .135), (0, .15)], '#e8d9bd', 'matte', 20)
    W.sph(x, y, z-.15, .045, warm, 'neon', 10); W.light('point', x, y, z-.2, warm, p, .05)

def tubelight(x, y, z, L=1.2, col='#f1f6ff', p=45, rz=0):
    with W.push(x, y, z, rz=rz):
        W.box(-L/2, -.09, -.05, L/2, .09, 0, '#e6e6e2', b=.006)
        for s in (-1, 1): W.box(-L/2+.03, s*.045-.014, -.078, L/2-.03, s*.045+.014, -.05, col, 'neon', b=.008)
        W.light('area', 0, 0, -.1, col, p, L, .15, (0, 0, 0))

def neon(pts, col, r=.014, p=10, close=False):
    W.tube(pts, r, col, 'neon', seg=6)
    a, b = pts[0], pts[-1]; L = math.dist(a, b)
    if p and L > .1:
        n = max(1, int(L/1.2))
        for i in range(n):
            t = (i+.5)/n; W.light('point', *(a[k]+(b[k]-a[k])*t for k in range(3)), col, p*L/n, .12)

def signbox(name, x, y, z, w, h, col='#fff1d0', e=6, d=.16, body='#2a2d33', rz=0, two=False):
    """불 켜진 간판 상자. 정면은 웹에서 글자를 그림"""
    with W.push(x, y, z, rz=rz):
        W.box(-w/2-.03, .0, -h/2-.03, w/2+.03, d, h/2+.03, body, 'satin', b=.012); W.quad(name, 0, -.004, 0, w, h, col, e)
        if two: W.quad(name+'~', 0, d+.004, 0, w, h, col, e, rz=180)

def cardboard(x, y, z, w=.4, d=.3, h=.28, rz=0):
    with W.push(x, y, z, rz=rz): W.box(-w/2, -d/2, 0, w/2, d/2, h, '#b98a58', b=.004); W.box(-.03, -d/2-.001, 0, .03, d/2+.001, h+.001, '#d9b98a', b=0)

def trashbag(x, y, z, r=.22, col='#f2f0ea'):
    W.sph(x, y, z+r*.75, r, col, 'satin', 12, sz=.85, jit=.16); W.cyl(x, y, z+r*1.45, .035, .1, col, 'satin', 8, r2=.07)

# ---------- 게임에서 만든 소품 가져오기 ----------
KIT = os.path.expanduser('~/Documents/Unreal Projects/BaeksuCat/SourceArt/World/Home/Home.blend'); _kit = {}
SC = {'Black': '#1b1c20', 'Chrome': '#c5c9ce', 'Steel': '#a9adb3', 'Brass': '#b08a45', 'Alu': '#b7bbc0', 'Grey': '#8b8d90', 'DarkGrey': '#3b3e44', 'Cement': '#8f8c86', 'White': '#ece9e2', 'Ivory': '#e9dfc8', 'Paper': '#f0ece2',
      'Onggi': '#4a2a1c', 'OnggiRim': '#5d3624', 'Rubber': '#7b2f28', 'RubberRed': '#b13a2c', 'Leaf': '#3e7a3c', 'Pepper': '#cf2f22', 'Egg': '#efe3bd', 'Styro': '#e8ecec', 'Onion': '#4d8a45', 'TankBlue': '#2a6fb0', 'ToyBlue': '#3e78b8', 'Red': '#c23a2e',
      'Mint': '#8fc6b2', 'Cup': '#d9d5ca', 'Vinyl': '#7a4b3a', 'Tangerine': '#f08a24', 'Basket': '#c79a5a', 'RamenRed': '#d4382c', 'Bowl': '#e4e1d8', 'Placemat': '#6b8a78', 'Rice': '#f5f1e6', 'Soup': '#a8652c', 'Kimchi': '#c5432a', 'Namul': '#5d8a3c', 'Fridge': '#dfe5e2'}
FC = {'White': '#e8e5dd', 'Blue': '#5f86b5', 'Navy': '#2b3a5c', 'Grey': '#8f939a', 'Pink': '#e0a6ae', 'Yellow': '#e0bd5a', 'Beige': '#d3c3a3', 'Sofa': '#6d7f5a'}
def kit_load():
    with bpy.data.libraries.load(KIT, link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith('SM_Home_') and n != 'SM_Home_Shell']
    for o in b.objects:
        if o and o.type == 'MESH': _kit[o.name[8:]] = o.data
def kit(name, x, y, z, rz=0, sc=1, tint=None):
    me = _kit[name]; info = []
    for m in me.materials:
        n = m.name.replace('Home_', '') if m else ''
        if n.startswith('S_'): info.append(('metal' if n[2:] in ('Chrome', 'Steel', 'Brass', 'Alu') else 'satin' if n[2:] in ('Onggi', 'OnggiRim', 'TankBlue', 'Fridge') else 'matte', SC.get(n[2:], '#a09a90')))
        elif n.startswith('Fabric_'): info.append(('matte', tint or FC.get(n[7:], '#999')))
        elif n == 'Prints': info.append(('prints', '#ffffff'))
        elif n in ('WoodLight',): info.append(('woodL', '#ffffff'))
        elif n in ('WoodDark', 'WoodGrey'): info.append(('woodD', '#ffffff' if n == 'WoodDark' else '#d8d8d8'))
        elif n == 'FabricFloral': info.append(('matte', '#dba3ac'))
        elif n == 'FabricPeony': info.append(('matte', '#b3242f'))
        elif n == 'FabricCheck': info.append(('matte', '#33456b'))
        elif n == 'Lamp': info.append(('neon', '#fff0d8'))
        elif n == 'Tower_Metal': info.append(('metal', '#8d9298'))
        else: info.append(('matte', '#b4aea2'))
    uv = me.uv_layers['UV0'].data
    with W.push(x, y, z, rz=rz, sc=sc):
        for mi, (cls, col) in enumerate(info):
            V = []; Nn = []; F = []; U = []; idx = {}
            for p in me.polygons:
                if p.material_index != mi: continue
                f = []; u = []
                for li in p.loop_indices:
                    vi = me.loops[li].vertex_index; n = me.corner_normals[li].vector; k = (vi, round(n.x, 2), round(n.y, 2), round(n.z, 2))
                    if k not in idx: idx[k] = len(V); V.append(tuple(me.vertices[vi].co)); Nn.append(tuple(n))
                    f.append(idx[k]); u.append(tuple(uv[li].uv))
                F.append(f); U.append(u)
            if F: W.add(V, Nn, F, cls, col, U if cls in ('prints', 'woodL', 'woodD') else None)

# ---------- 건물 틀 ----------
def room(x0, x1, H, wall, floor, ext, y0=1.2, y1=6.4, wains=None, ceil='#3a3c42', wallcls='matte', sidecut=None, floorcol='#ffffff'):
    t = .22; cut = sidecut or '#d9d4c8'
    W.box(x0+t, y0, 0, x1-t, y1, FLOOR, floorcol, floor, b=0, hide='xXzY')
    W.box(x0+t, y0-.04, SIDE, x1-t, y0, FLOOR, '#77736b', 'satin', b=.004)
    for xa, xb, inner in ((x0, x0+t, x0+t), (x1-t, x1, x1-t)):
        W.box(xa, y0, 0, xb, y1+t, H, '#ffffff', ext, b=0, hide='yzZ'); W.box(xa, y0-.012, 0, xb, y0+.0, H, cut, b=.004, hide='Yz')
        d = .012 if inner == x0+t else -.012; W.box(inner, y0, FLOOR, inner+d, y1, H, wall, wallcls, b=0, hide='zZ')
        if wains: W.box(inner, y0, FLOOR, inner+d*2, y1, FLOOR+1.05, wains, 'satin', b=.004, hide='z')
    W.box(x0, y1, 0, x1, y1+t, H, '#ffffff', ext, b=0, hide='zZ'); W.box(x0+t, y1-.012, FLOOR, x1-t, y1, H, wall, wallcls, b=0, hide='zZxXY')
    if wains: W.box(x0+t, y1-.024, FLOOR, x1-t, y1-.012, FLOOR+1.05, wains, 'satin', b=.004, hide='zxXY')
    W.box(x0+t, y0, H-.02, x1-t, y1, H, ceil, b=0, hide='xXyYZ'); W.box(x0, y0-.012, H, x1, y1+t, H+.22, '#8c887f', b=.01)
    W.solid(x0, y0-.1, x0+t, y1+t); W.solid(x1-t, y0-.1, x1, y1+t); W.solid(x0, y1, x1, y1+t)

def roof(x0, x1, y0, y1, z, par='#b9b2a4', cls='matte', surf='roof', h=.75):
    W.box(x0, y0, z, x1, y1, z+.06, '#ffffff', surf, b=0, hide='zxXyY')
    for a in ((x0, y0, x1, y0+.14), (x0, y1-.14, x1, y1), (x0, y0, x0+.14, y1), (x1-.14, y0, x1, y1)):
        W.box(a[0], a[1], z, a[2], a[3], z+h, '#ffffff' if cls != 'matte' else par, cls, b=0); W.box(a[0]-.03, a[1]-.03, z+h, a[2]+.03, a[3]+.03, z+h+.06, '#a9a397', b=.01)

# ================= 바닥 =================
W.zone('ground')
X0, X1, Y0, Y1 = -27, 27, -7, 13
W.poly([(X0, Y0, 0), (X1, Y0, 0), (X1, -1, 0), (X0, -1, 0)], '#ffffff', 'asph')
W.box(X0, -1, -.05, X1, -.84, .13, '#a7a39a', b=.012, hide='z')
for i in range(27): W.box(X0+i*2, -1.003, -.02, X0+i*2+.012, -.838, .132, '#55524c', b=0)
W.box(X0, -.84, -.05, X1, 1.2, SIDE, '#ffffff', 'paver', b=0, hide='zxXY')
W.box(X0, 6.6, 0, X1, Y1, SIDE, '#8b877e', b=0, hide='zxXY')
for x0, x1 in ((-17.5, -15.5), (14.5, 16)): W.box(x0, 1.2, 0, x1, 6.62, SIDE, '#8b877e', b=0, hide='zxXY')
W.box(X0, 1.2, 0, -25.5, 6.62, SIDE, '#8b877e', b=0, hide='zxXY'); W.box(26, 1.2, 0, X1, 6.62, SIDE, '#8b877e', b=0, hide='zxXY')
W.box(-4, 1.2, 0, 4, 6.62, SIDE+.001, '#ffffff', 'stone', b=0, hide='zxXY')
# 차선·횡단보도·맨홀·빗물받이
for i in range(14):
    x = -26+i*4
    if not -5 < x+1 < 5: W.box(x, -3.82, 0, x+2, -3.7, .004, '#c9b24a', b=0, hide='z')
for i in range(8): W.box(-3+i*.8, -6.4, 0, -3+i*.8+.45, -1.35, .004, '#d6d4cc', b=0, hide='z')
W.box(X0, -1.5, 0, X1, -1.42, .003, '#d6d4cc', b=0, hide='z')
for x, y in ((-11, -4.8), (9.5, -2.6), (20, -5)):
    W.cyl(x, y, 0, .36, .006, '#3b3d41', 'metal', 28, b=.002); W.cyl(x, y, .004, .3, .005, '#2a2c30', 'metal', 28, b=.002)
    for a in range(8): W.box(x+math.cos(a*.785)*.18-.03, y+math.sin(a*.785)*.18-.03, .008, x+math.cos(a*.785)*.18+.03, y+math.sin(a*.785)*.18+.03, .012, '#55585e', 'metal', b=0)
for x in (-20, -7, 6.5, 17.5):
    W.box(x, -1.36, .002, x+.7, -1.04, .008, '#2a2c30', 'metal', b=0)
    for i in range(11): W.box(x+.03+i*.06, -1.34, .008, x+.055+i*.06, -1.06, .014, '#6d7178', 'metal', b=0)
# 단면(흙층)
def strata(a, c, axis):
    zz = [(0, -.1, '#2c2d31'), (-.1, -.3, '#77716a'), (-.3, -.75, '#6b4a35'), (-.75, -1.25, '#523626'), (-1.25, -1.7, '#3c2a20')]
    for z1, z0, col in zz:
        if axis == 'x': W.box(X0, a, z0, X1, c, z1, col, b=.0, hide='zZ')
        else: W.box(a, Y0, z0, c, Y1, z1, col, b=0, hide='zZ')
strata(Y0, Y0+.05, 'x'); strata(X0, X0+.05, 'y'); strata(X1-.05, X1, 'y'); W.box(X0, Y0, -1.7, X1, Y0+.05, -1.65, '#22181a', b=0)
for i in range(150):
    x = X0+R.random()*54; z = -.35-R.random()*1.25; r = .04+.09*R.random(); W.sph(x, Y0+.01, z, r, R.choice(['#8d8073', '#a39482', '#5f5148', '#75695d']), seg=7, sy=.5, sz=.7, jit=.2)
for x0, x1, z, r, c in ((X0, -6, -.72, .13, '#8c8f93'), (-6, 11, -.86, .13, '#8c8f93'), (11, X1, -.72, .13, '#8c8f93'), (X0, X1, -.45, .05, '#d8b13a'), (-14, 20, -1.2, .07, '#3a6ea8')):
    W.cyl(x0, Y0-.03, z, r, x1-x0, c, 'satin', 12, axis='x')
    for k in range(int((x1-x0)/3)): W.cyl(x0+1+k*3, Y0-.03, z, r*1.25, .12, shade(c, .8), 'satin', 12, axis='x')
for x in (-6, 11): W.tube([(x, Y0-.03, -.72), (x, Y0-.03, -.86)], .13, '#8c8f93', 'satin', 12)
# 앞쪽 난간 볼라드·풀
for i in range(10):
    x = -25+i*5.55; W.cyl(x, -6.75, 0, .06, .55, '#d9a72c', 'satin', 14, b=.02); W.cyl(x, -6.75, .34, .062, .1, '#1c1d21', 'satin', 14)
for i in range(60):
    x = X0+R.random()*54; bush(x, -6.88, 0, .07+.06*R.random(), '#5a7a45', 5)

# ================= 1. LEVEL 0 동아리방 =================
W.zone('club'); cx0, cx1, H = -25.5, -17.5, 3.3
room(cx0, cx1, H, '#e4ddcd', 'vinyl', 'brick', wains='#5f8f86')
kit_load()
# 뒷벽: 활동 사진판 + 네온 이름 + 창
W.box(-24.4, 6.3, 1.35, -20.5, 6.385, 2.95, '#c9a26d', 'matte', b=.01); W.box(-24.46, 6.28, 1.29, -20.44, 6.36, 1.35, '#ffffff', 'woodL'); W.box(-24.46, 6.28, 2.95, -20.44, 6.36, 3.01, '#ffffff', 'woodL')
W.box(-24.46, 6.28, 1.29, -24.4, 6.36, 3.01, '#ffffff', 'woodL'); W.box(-20.5, 6.28, 1.29, -20.44, 6.36, 3.01, '#ffffff', 'woodL')
for n, x, z, w, h, a in (('PHO_club1', -23.75, 2.5, 1.05, .7, -2), ('PHO_club2', -22.45, 2.52, 1.1, .74, 1.5), ('PHO_club3', -21.15, 2.48, 1.05, .7, -1), ('PHO_club4', -23.8, 1.73, .95, .63, 2), ('PHO_club5', -22.55, 1.72, 1.0, .66, -1.5), ('PHO_club6', -21.2, 1.71, .95, .63, 1)):
    W.stack.append(W.T.copy()); from mathutils import Matrix; W.T = W.T @ Matrix.Translation((x, 6.285, z)) @ Matrix.Rotation(math.radians(a), 4, 'Y')
    W.box(-w/2-.03, .0, -h/2-.03, w/2+.03, .008, h/2+.03, '#f6f4ee', b=0); W.quad(n, 0, -.004, 0, w, h, '#a89888', 0); W.sph(0, -.015, h/2, .018, R.choice(['#d8322a', '#2f6fb5', '#e8b93a']), 'satin', 8); W.pop()
W.quad('SGN_level0', -19.15, 6.36, 2.55, 2.0, .62, '#ff8a4a', 5)
window(-19.15, 1.35, 1.5, .72, 6.38, None, bars=1)
# 형광등·만국기
for x in (-23.6, -19.6): tubelight(x, 3.6, 3.27, 1.3, '#fff3dc', 62)
for k, (a, c) in enumerate((((-25.2, 1.6, 3.15), (-21.5, 2.2, 3.1)), ((-21.5, 2.2, 3.1), (-17.8, 1.6, 3.15)))):
    W.wire(a, c, .28, .006, '#e9e3d2')
    for i in range(9):
        t = (i+.5)/9; x = a[0]+(c[0]-a[0])*t; y = a[1]+(c[1]-a[1])*t; z = a[2]+(c[2]-a[2])*t-.28*4*t*(1-t); col = ['#e4573d', '#f0b63f', '#3f8f7d', '#3d6ea5', '#efe7d6'][i % 5]
        W.add([(x-.1, y, z), (x+.1, y, z), (x, y, z-.2)], [(0, -1, .2)]*3, [[0, 1, 2]], 'leaf', col)
# 사물함
for i in range(5):
    x = -20.42+.0+i*.42+.12; c = ['#d9694a', '#e6b04a', '#4c9488', '#41699c', '#c9c2b2'][i]
    if x > -18.2: break
# 왼쪽 벽: 사물함
for i in range(4):
    y = 2.3+i*.5; c = ['#d9694a', '#e6b04a', '#4c9488', '#41699c'][i]
    for k in range(2):
        W.box(-25.27, y, FLOOR+.05+k*.92, -24.8, y+.48, FLOOR+.05+k*.92+.9, c, 'satin', b=.012)
        for q in range(4): W.box(-24.8, y+.12, FLOOR+.72+k*.92+q*.035, -24.797, y+.36, FLOOR+.735+k*.92+q*.035, shade(c, .4), b=0)
        W.box(-24.8, y+.06, FLOOR+.45+k*.92, -24.775, y+.09, FLOOR+.56+k*.92, '#c9ccd0', 'metal', b=.004)
W.solid(-25.3, 2.2, -24.75, 4.35)
cardboard(-25.02, 2.6, FLOOR+1.9, .38, .36, .26, 8); cardboard(-25.02, 3.5, FLOOR+1.9, .4, .3, .2, -5); W.lathe(-25.0, 4.02, FLOOR+1.9, [(0, 0), (.08, 0), (.08, .03), (.02, .06), (.02, .13), (.09, .2), (.1, .32), (.09, .32), (0, .22)], '#d9a93c', 'metal', 18)
# 긴 작업 테이블
with W.push(-22.4, 3.85, FLOOR):
    desk(-1.3, -.5, 0, 1.3, .5)
    laptop('SCR_club', -.72, -.05, .73, rz=8); laptop('SCR_club2', .5, .12, .73, rz=-14, col='#ffd9b0'); keyboard(.02, -.22, .73, 5); mug(-.32, .26, .73, '#e0573f'); mug(1.05, -.2, .73, '#e8e4da'); mug(.2, .3, .73, '#3f7f8f')
    W.box(-1.18, -.36, .73, -.96, -.06, .748, '#f3efe6', b=.002); W.box(.86, .1, .73, 1.12, .4, .79, '#e8b43c', b=.006); W.box(.88, .12, .79, 1.1, .36, .83, '#c8443c', b=.006)
    for i in range(7): W.cyl(.62+R.random()*.3, -.3+R.random()*.14, .73, .022, .006, R.choice(['#e8b93a', '#c8443c', '#3f8f7d']), 'satin', 10)
    W.solid(-1.3, -.5, 1.3, .5)
chair(-23.2, 3.0, FLOOR, 182, '#c8553f'); chair(-22.1, 2.98, FLOOR, 172, '#3f8f7d'); chair(-21.55, 4.75, FLOOR, 8, '#e0a63f'); chair(-23.0, 4.78, FLOOR, -6, '#41699c')
# 소파·냉장고·선반
kit('Sofa', -18.35, 3.1, FLOOR, 90, 1, '#d08a4a'); W.solid(-18.8, 2.1, -17.7, 4.1)
kit('Fridge', -18.15, 5.85, FLOOR, 0, .9); W.solid(-18.6, 5.4, -17.7, 6.4)
shelf(-20.35, 6.02, FLOOR, -18.75, 6.36, FLOOR+1.05, 2); W.solid(-20.35, 5.95, -18.75, 6.4)
W.lathe(-19.9, 6.18, FLOOR+1.05, [(0, 0), (.07, 0), (.07, .02), (.015, .05), (.015, .1), (.07, .16), (.08, .26), (.07, .26), (0, .18)], '#d9a93c', 'metal', 18); W.box(-19.55, 6.1, FLOOR+1.05, -19.15, 6.24, FLOOR+1.12, '#2a2d34', 'satin'); plant(-18.95, 6.16, FLOOR+1.05, .35)
W.quad('PHO_poster', -17.735, 4.75, 2.15, .8, 1.13, '#7aa08c', 0, rz=-90); W.quad('PHO_poster2', -25.262, 5.45, 1.9, .9, .6, '#c0b0a0', 0, rz=90)
W.sph(-20.4, 2.5, FLOOR+.24, .38, '#4a5f8f', 'matte', 16, sz=.68); W.solid(-20.7, 2.2, -20.1, 2.8)
kit('Rug', -20.6, 4.9, FLOOR, 0, .7); W.box(-24.9, 5.2, FLOOR, -24.5, 5.6, FLOOR+.42, '#d8322a', 'satin', b=.02); W.solid(-24.95, 5.15, -24.45, 5.65)
plant(-24.65, 6.0, FLOOR, 1.0, '#d9d4c8'); W.solid(-24.9, 5.75, -24.4, 6.4)
# 윗층: 붉은 벽돌 빌라
def villa(x0, x1, z0, z1, y0=1.2, y1=6.62, floors=1, lit=(1, 0, 1), cls='brick', acs=(1,), n=3):
    W.box(x0, y0, z0, x1, y1, z1, '#ffffff', cls, b=0, hide='zZ'); fh = (z1-z0)/floors
    for f in range(floors):
        z = z0+fh*f; W.box(x0-.03, y0-.03, z, x1+.03, y1+.03, z+.14, '#cfc8b8', b=.012)
        for i in range(n):
            x = x0+(x1-x0)*(i+.5)/n; L = lit[(f*n+i) % len(lit)]
            window(x, z+.95, 1.35, 1.25, y0, ['#ffc97f', '#ffe2b0', '#cfe0ff'][(i+f) % 3] if L else None, curtain='#e7c9a8' if L else None, grille=(i+f) % 2 == 0)
            if i in acs: ac(x+.95, y0, z+.55)
villa(cx0, cx1, 3.52, 6.6)
gasline(-21.02+.0, 1.2, 3.7, 6.4); W.tube([(-17.7, 1.12, .12), (-17.7, 1.12, 6.6)], .045, '#b9b4a8', 'satin', 8)
signbox('SGN_club', -23.6, .98, 3.62, 3.0, .5, '#fff4dc', 7)
W.light('area', -23.6, .7, 3.55, '#ffeccb', 16, 2.8, .3, (60, 0, 0))
roof(cx0, cx1, 1.2, 6.62, 6.6, cls='brick')
# 옥탑방
W.box(-20.6, 3.4, 6.66, -17.8, 6.5, 8.9, '#d8cdb6', b=.01, hide='z'); W.box(-20.8, 3.2, 8.9, -17.6, 6.62, 9.04, '#8b4a3a', b=.02); window(-18.7, 7.4, .9, .8, 3.4, '#ffd08a', curtain='#c98a7a'); W.box(-20.3, 3.36, 6.66, -19.55, 3.42, 8.55, '#3f6f63', 'satin', b=.01); W.sph(-19.62, 3.33, 7.6, .03, '#d9b25a', 'metal', 8)
kit('WaterTank', -24.6, 5.4, 6.66); kit('Clothesline', -22.6, 2.6, 6.66, 0, .95); kit('StyroGarden', -21.6, 5.9, 6.66); kit('Pyeongsang', -22.4, 4.4, 6.66)
W.tube([(-17.9, 6.2, 9.0), (-17.9, 6.2, 10.4)], .02, '#8d9298', 'metal', 6); [W.tube([(-18.2+.0, 6.2, 9.7+i*.18), (-17.6, 6.2, 9.7+i*.18)], .008, '#8d9298', 'metal', 5) for i in range(4)]

# ================= 골목 틈 1 (계단) =================
W.zone('alley')
for i in range(9): W.box(-17.45, 2.6+i*.34, .1, -15.55, 2.6+(i+1)*.34+.02, .12+(i+1)*.19, '#9a958a' if i % 2 else '#928d83', b=.012, hide='z')
W.box(-17.45, 5.66, .1, -15.55, 13, 1.83, '#8b877e', b=0, hide='z'); W.solid(-17.5, 2.5, -15.5, 7)
W.tube([(-16.5, 2.5, .15), (-16.5, 2.5, 1.0), (-16.5, 5.7, 2.75), (-16.5, 8, 2.75)], .025, '#4f7f6f', 'satin', 7)
for i in range(4): W.tube([(-16.5, 3.3+i*.8, .5+i*.45), (-16.5, 3.3+i*.8, 1.42+i*.44)], .018, '#4f7f6f', 'satin', 6)
trashbag(-17.05, 1.75, SIDE); trashbag(-16.65, 2.1, SIDE, .2, '#e9c9cf'); trashbag(-17.1, 2.2, SIDE, .19, '#dfe6ea'); cardboard(-16.0, 2.1, SIDE, .5, .4, .35, 12); cardboard(-15.95, 2.05, SIDE+.35, .36, .3, .22, -14); W.solid(-17.5, 1.5, -15.5, 2.5)
W.quad('SGN_trash', -17.262, 1.95, 1.55, .62, .44, '#f4e06a', 0, rz=90)
# 벽등
W.box(-15.62, 2.6, 2.7, -15.5, 2.8, 2.82, '#3a3d42', 'satin'); W.sph(-15.72, 2.7, 2.68, .07, '#ffd9a0', 'neon', 10); W.light('point', -15.85, 2.7, 2.62, '#ffc47a', 40, .07)

# ================= 2. 오락실 =================
W.zone('arcade'); ax0, ax1, H = -15.5, -4.2, 3.4
room(ax0, ax1, H, '#2a2350', 'check', 'block', ceil='#15131f', sidecut='#4a3f78', wallcls='matte')
W.box(ax0+.22, 6.3, FLOOR, ax1-.22, 6.39, FLOOR+.9, '#1b1838', 'satin', b=.01, hide='z')
CAB = [('cut', '#e8e6df', '#17181c', '#ffffff', 1.12), ('survive', '#c8322b', '#1c1416', '#ff5a4a', 1.12), ('orc', '#7d9a45', '#1a1c10', '#ffc83d', .84), ('standoff', '#2c3f5e', '#10151f', '#6fb0ff', .84), ('purify', '#5a1f28', '#160b0e', '#ff4a4a', .84),
       ('cook', '#e89a34', '#241a10', '#ffc04a', .84), ('fate', '#6a2a1c', '#180d0a', '#ff7a3a', .84), ('derby', '#3f8f5f', '#0f1c15', '#8affb0', .84), ('3c', '#8a6a3a', '#1c150b', '#ffd98a', .84)]
def cabinet(key, x, y, col, dark, glow, w):
    with W.push(x, y, FLOOR, rz=90):
        big = w > 1; k = 1.06 if big else 1
        body = [(-.3, .06), (.4, .06), (.4, 1.92*k), (-.16, 1.92*k), (-.24, 1.86*k), (-.2, 1.6*k), (.06, 1.52*k), (-.1, 1.0), (-.44, .9), (-.44, .8), (-.3, .72)]
        side = [(-.36, 0), (.42, 0), (.42, 1.96*k), (-.2, 1.96*k), (-.3, 1.88*k), (-.25, 1.56*k), (.0, 1.46*k), (-.14, 1.06), (-.5, .95), (-.5, .77), (-.36, .69)]
        W.prism(body, -w/2+.03, w/2-.03, dark, 'satin'); W.prism(side, -w/2, -w/2+.035, col, 'satin'); W.prism(side, w/2-.035, w/2, col, 'satin')
    with W.push(x, y, FLOOR):
        # T몰딩
        for sx in (-1, 1): W.tube([(sx*(w/2-.017), a, b) for a, b in side[2:]], .012, glow if big else '#d9d6cf', 'neon' if big else 'satin', 5)
        ang = math.degrees(math.atan2(.16, .52*k)); sw = w-.13; sh = sw*9/16; mid = ((.06-.1)/2, (1.52*k+1.0)/2)
        W.quad('SCR_'+key, 0, mid[0]-.012, mid[1], sw, sh, glow, 4.2, rx=-ang)
        W.quad('SGN_cab_'+key, 0, -.226*1, 1.745*k, w-.09, .2*k, glow, 7, rx=8)
        # 조작부
        with W.push(0, -.27, .955, rx=16.4):
            W.box(-w/2+.04, -.17, 0, w/2-.04, .17, .012, shade(dark, 1.6), 'gloss', b=.003)
            for px in ((-.27, .1) if big else (-.2,)):
                W.cyl(px, -.01, .012, .035, .008, '#111', 'satin', 12); W.cyl(px, -.01, .015, .009, .085, '#c9ccd0', 'metal', 8); W.sph(px, -.01, .115, .03, '#d8322a' if px < 0 else '#2f6fb5', 'gloss', 12)
                for i in range(6 if not big else 4): W.cyl(px+.13+(i % 3)*.066, .03-(i//3)*.07-(i % 3)*.008, .012, .023, .014, ['#ffd23f', '#e4453a', '#3fa7ff', '#4bd08b', '#ffffff', '#c77dff'][i], 'glowlow', 12, b=.004)
        W.box(-.16, -.312, .2, .16, -.3, .62, '#2b2e35', 'metal', b=.004)
        for sx in (-.07, .07): W.box(sx-.028, -.318, .44, sx+.028, -.31, .54, '#e4453a', 'glowlow', b=.003)
        W.box(-w/2+.05, -.33, .02, w/2-.05, -.3, .05, glow, 'neon', b=.004)
        W.light('area', 0, -.7, 1.3, glow, 7 if big else 5, w*.7, .5, (68, 0, 0)); W.light('point', 0, -.5, .1, glow, 2.2, .1)
        W.solid(-w/2, -.45, w/2, .45)
xs = []; u = ax0+1.1
for i, c in enumerate(CAB):
    w = c[4]; u += w/2; xs.append(u); cabinet(c[0], u, 5.72, *c[1:4], w); W.anchor('cab_'+c[0], u, 4.75, FLOOR, 0); u += w/2+.19
    if i not in (1,): stool(xs[-1]+.0, 4.92, FLOOR, ['#c8443c', '#e8b43c', '#3f8f9f', '#7a5fc0'][i % 4]) if i in (4, 6) else None
W.zone('arcade')
# 네온 라인
P, C2 = '#ff3f9a', '#36d6ff'
neon([(ax0+.3, 6.33, 3.12), (ax1-.3, 6.33, 3.12)], P, .02, 9); neon([(ax0+.3, 6.33, 2.96), (ax1-.3, 6.33, 2.96)], C2, .014, 5)
neon([(ax0+.27, 1.5, 3.12), (ax0+.27, 6.3, 3.12)], C2, .018, 7); neon([(ax1-.27, 1.5, 3.12), (ax1-.27, 6.3, 3.12)], C2, .018, 7)
W.quad('SGN_insert', -9.9, 6.37, 2.62, 3.4, .5, '#ffd23f', 3)
for x in (-13, -9.85, -6.7): W.light('area', x, 3.6, 3.35, '#8a6cff', 34, 1.6, 1.6)
for i in range(7):
    x = -14.6+i*1.58; W.box(x-.5, 2.2, 3.28, x+.5, 2.26, 3.34, '#c77dff' if i % 2 else '#ff7ac0', 'neon', b=.006)
# 뽑기 기계
with W.push(-4.92, 2.35, FLOOR, rz=-90):
    W.box(-.45, -.42, 0, .45, .42, .85, '#ff6fae', 'satin', b=.03); W.box(-.45, -.42, 1.75, .45, .42, 2.05, '#ff6fae', 'satin', b=.03)
    for sx in (-1, 1):
        for sy in (-1, 1): W.box(sx*.43-.02, sy*.4-.02, .85, sx*.43+.02, sy*.4+.02, 1.75, '#f4f0ea', 'satin', b=.004)
    W.box(-.43, .385, .85, .43, .4, 1.75, '#ffd6e8', b=0); W.box(-.41, -.41, .85, .41, -.405, 1.75, '#dff2ff', 'glass', b=0, hide='xXzZY')
    for i in range(30): W.sph(-.34+.68*R.random(), -.3+.62*R.random(), .92+.1*R.random(), .075, R.choice(['#f2c14e', '#8ecae6', '#f28482', '#b8e0a5', '#ffffff', '#cdb4db']), 'matte', 9)
    W.tube([(0, 0, 1.75), (0, 0, 1.35)], .01, '#c9ccd0', 'metal', 5); W.cyl(0, 0, 1.28, .05, .08, '#c9ccd0', 'metal', 10)
    for a in range(3): W.tube([(0, 0, 1.3), (.08*math.cos(a*2.1), .08*math.sin(a*2.1), 1.22), (.04*math.cos(a*2.1), .04*math.sin(a*2.1), 1.13)], .008, '#c9ccd0', 'metal', 5)
    W.box(-.36, -.55, .78, .12, -.4, .84, '#fff', 'satin', b=.01); W.sph(-.24, -.48, .93, .03, '#e4453a', 'gloss', 10); W.tube([(-.24, -.48, .84), (-.24, -.48, .92)], .008, '#c9ccd0', 'metal'); W.cyl(-.02, -.48, .84, .03, .015, '#ffd23f', 'glowlow', 12)
    W.box(.14, -.43, .25, .4, -.415, .6, '#2b1f30', b=.004); W.quad('SGN_claw', 0, -.424, 1.9, .82, .22, '#fff0a8', 6); W.light('area', 0, 0, 1.73, '#fff2ff', 14, .6, .6); W.solid(-.5, -.6, .5, .45)
# 카운터
W.box(-15.2, 2.1, FLOOR, -14.55, 3.7, FLOOR+1.0, '#3a2f66', 'satin', b=.02); W.box(-15.26, 2.05, FLOOR+1.0, -14.48, 3.76, FLOOR+1.05, '#ffffff', 'woodL', b=.01); W.box(-14.545, 2.2, FLOOR+.2, -14.53, 3.6, FLOOR+.24, C2, 'neon', b=.004); W.light('point', -14.4, 2.9, FLOOR+.22, C2, 6, .1); W.solid(-15.3, 2.0, -14.45, 3.8)
monitor('SCR_counter', -14.85, 3.35, FLOOR+1.05, .42, .26, rz=60, col='#ffd0a0'); W.lathe(-14.8, 2.4, FLOOR+1.05, [(0, 0), (.09, 0), (.1, .02), (.11, .2), (.07, .24), (.07, .27), (0, .27)], '#cfe8f2', 'gloss', 16)
for i in range(16): W.sph(-14.8+.14*(R.random()-.5), 2.4+.14*(R.random()-.5), FLOOR+1.08+.13*R.random(), .02, R.choice(['#e4453a', '#ffd23f', '#4bd08b']), 'gloss', 7)
# 동전교환기, 포스터
W.box(-15.22, 4.1, FLOOR, -14.75, 4.75, FLOOR+1.55, '#d9a72c', 'satin', b=.02); W.quad('SGN_coin', -14.745, 4.425, FLOOR+1.25, .5, .32, '#fff6d0', 5, rz=90); W.box(-14.755, 4.3, FLOOR+.55, -14.735, 4.55, FLOOR+.75, '#1c1d21', 'metal'); W.solid(-15.3, 4.05, -14.7, 4.8)
for n, y in (('PHO_arc1', 4.75), ('PHO_arc2', 3.95)): W.quad(n, ax1-.236, y, 2.0, .62, .88, '#9a6a9a', 0, rz=-90)
# 상점 정면 간판 + 2층 만화방
signbox('SGN_arcade', -9.85, .86, 3.86, 7.6, .82, '#ff6fb5', 9, .3, '#1a1530')
neon([(-13.75, .84, 3.38), (-5.95, .84, 3.38)], C2, .018, 12); neon([(-13.75, .84, 4.34), (-5.95, .84, 4.34)], P, .018, 12)
W.box(ax0, 1.2, 3.62, ax1, 6.62, 7.0, '#ffffff', 'block', b=0, hide='zZ'); W.box(ax0-.03, 1.15, 4.4, ax1+.03, 1.25, 4.5, '#8c887f', b=.01)
for i in range(4):
    x = ax0+1.6+i*2.7; window(x, 5.0, 2.2, 1.35, 1.2, ['#ffd08a', None, '#9fc4ff', '#ffb0a0'][i], frame='#3a3d44', bars=3)
W.quad('SGN_comic', -13.9, 1.12, 5.62, 1.9, .5, '#e23a3a', 2); W.quad('SGN_pc', -8.5, 1.12, 5.62, 1.9, .5, '#4a7dff', 2)
ac(-10.2, 1.2, 4.6); ac(-7.0, 1.2, 4.6)
W.box(ax0-.03, 1.17, 7.0, ax1+.03, 6.65, 7.12, '#8c887f', b=.012); roof(ax0, ax1, 1.2, 6.62, 7.0, cls='block')
# 세로 돌출 간판 (오른쪽 모서리)
with W.push(ax1-.25, .62, 5.5):
    W.box(-.17, -.5, -1.35, .17, .45, 1.35, '#1a1530', 'satin', b=.02); W.quad('SGN_vert', 0, -.505, 0, .3, 2.6, '#36d6ff', 5); W.quad('SGN_vertR', .176, -.02, 0, .86, 2.6, '#ff6fb5', 5, rz=90); W.quad('SGN_vertL', -.176, -.02, 0, .86, 2.6, '#ff6fb5', 5, rz=-90)
    W.box(-.03, .45, .8, .03, .6, .86, '#777', 'metal'); W.box(-.03, .45, -.86, .03, .6, -.8, '#777', 'metal')
# 옥상 광고판
with W.push(-9.6, 3.0, 7.1):
    for x in (-2.4, -.8, .8, 2.4): W.tube([(x, 0, 0), (x, 0, 3.9)], .05, '#5b5f66', 'metal', 7); W.tube([(x, 1.5, 0), (x, .05, 2.6)], .035, '#5b5f66', 'metal', 6)
    W.box(-2.95, -.12, .95, 2.95, .02, 4.25, '#22242a', 'satin', b=.02); W.quad('SCR_billboard', 0, -.13, 2.6, 5.6, 3.15, '#ff8a6a', 1.6); W.box(-3.0, -.6, .75, 3.0, -.05, .8, '#5b5f66', 'metal')
    for x in (-2, 0, 2): W.tube([(x, -.1, 4.25), (x, -.6, 4.5)], .015, '#5b5f66', 'metal', 5); W.sph(x, -.62, 4.46, .06, '#fff0d0', 'neon', 8)
kit('WaterTank', -14.4, 5.4, 7.06); kit('OnggiSet', -5.6, 5.6, 7.06)

# ================= 3. 게시판 광장 =================
W.zone('plaza')
W.box(-4.2, 6.6, 0, 2.0, 6.95, 2.6, '#ffffff', 'block', b=0, hide='z'); W.box(-4.25, 6.55, 2.6, 2.05, 7.0, 2.72, '#a7a39a', b=.012); W.solid(-4.2, 6.5, 4.2, 7)
for i in range(12): W.box(2.05, 5.2+i*.3, 0, 4.0, 5.2+(i+1)*.3+.02, .12+(i+1)*.215, '#a19c91' if i % 2 else '#99948a', b=.012, hide='z')
W.solid(2.05, 5.1, 4.0, 8); W.tube([(2.12, 5.1, .12), (2.12, 5.1, 1.1), (2.12, 8.8, 3.75)], .025, '#4f7f6f', 'satin', 7)
# 게시판 (수상·활동)
with W.push(-1.2, 5.6, SIDE):
    for x in (-1.95, 1.95): W.box(x-.06, -.06, 0, x+.06, .06, 2.75, '#ffffff', 'woodD', b=.012); W.box(x-.14, -.14, 0, x+.14, .14, .1, '#8f8c86', b=.012)
    W.box(-1.9, -.03, .85, 1.9, .05, 2.45, '#3f6a55', 'matte', b=.01); W.box(-1.95, -.07, .78, 1.95, .07, .86, '#ffffff', 'woodD'); W.box(-1.95, -.07, 2.45, 1.95, .07, 2.53, '#ffffff', 'woodD')
    W.prism([(-2.25, 2.72), (2.25, 2.72), (2.1, 2.98), (-2.1, 2.98)], -.42, .3, '#8b4a3a'); W.box(-1.7, -.3, 2.66, 1.7, -.24, 2.7, '#ffe6b8', 'neon', b=.006); W.light('area', 0, -.3, 2.64, '#ffdca6', 46, 3.2, .1, (18, 0, 0))
    W.quad('SGN_board', 0, -.075, 2.36-.03, 1.7, .2, '#efe6cf', 0)
    for n, x, z, w, h in (('PHO_aw1', -1.3, 1.78, .96, .64), ('PHO_aw2', -.22, 1.8, .92, .62), ('PHO_aw3', .84, 1.78, .92, .62), ('PHO_aw4', -.76, 1.14, .74, .5), ('PHO_aw5', .1, 1.14, .74, .5)):
        W.box(x-w/2-.025, -.042, z-h/2-.025, x+w/2+.025, -.036, z+h/2+.025, '#f6f4ee', b=0); W.quad(n, x, -.046, z, w, h, '#a89a80', 0)
        for sx in (-1, 1): W.sph(x+sx*w*.44, -.055, z+h*.46, .016, R.choice(['#d8322a', '#e8b93a', '#2f6fb5']), 'satin', 7)
    W.quad('SGN_memo1', 1.05, -.046, 1.16, .56, .48, '#fff6d8', 0); W.quad('SGN_memo2', 1.6, -.046, 1.66, .3, .4, '#ffe0dc', 0); W.quad('SGN_memo3', -1.52, -.046, 1.12, .42, .52, '#e4f0ff', 0)
    W.solid(-2.1, -.2, 2.1, .2)
W.anchor('awards', -1.2, 4.75, SIDE, 0)
# 평상, 장독대, 화분
kit('Pyeongsang', 2.1, 3.1, SIDE, 0, 1.1); W.solid(1.0, 2.45, 3.2, 3.75); kit('LowTable', 2.45, 3.25, SIDE+.5, 0, .5)
kit('Jangdok', -3.0, 6.0, SIDE, 0, .62); W.solid(-3.75, 5.4, -2.35, 6.5); kit('PepperPots', 3.3, 1.7, SIDE, 90, .8); W.solid(3.05, 1.1, 3.6, 2.4)
# 감나무
with W.push(-3.55, 4.1, SIDE):
    W.tube([(0, 0, 0), (.05, .05, .9), (-.05, .1, 1.7), (.1, .1, 2.5)], .11, '#4b3a2e', seg=9); W.cyl(0, 0, 0, .5, .06, '#5a4a3a', seg=18)
    br = [((-.05, .1, 1.7), (-.7, -.1, 2.6), (-1.1, -.2, 3.1)), ((.1, .1, 2.4), (.6, -.2, 3.0), (1.1, -.3, 3.6)), ((.1, .1, 2.5), (0, .3, 3.3), (-.2, .4, 4.1)), ((.05, .05, 1.9), (.5, .5, 2.5), (.9, .8, 3.0)), ((-.4, 0, 2.2), (-.5, -.6, 2.8), (-.4, -.9, 3.2)), ((.6, -.2, 3.0), (.7, -.7, 3.4), (.6, -1.0, 3.9))]
    for b_ in br:
        W.tube(b_, .045, '#4b3a2e', seg=6)
        for k in range(7):
            t = R.random(); p = [b_[1][q]+(b_[2][q]-b_[1][q])*t+(R.random()-.5)*.6 for q in range(3)]
            W.sph(*p, .062, '#f0761f', 'satin', 9, sz=.85); W.tube([p, (p[0], p[1], p[2]+.12)], .008, '#4b3a2e', seg=4)
        for k in range(8):
            t = R.random(); p = [b_[1][q]+(b_[2][q]-b_[1][q])*t+(R.random()-.5)*.7 for q in range(3)]; a = R.random()*6
            W.add([(p[0], p[1], p[2]), (p[0]+.1*math.cos(a), p[1]+.1*math.sin(a), p[2]+.03), (p[0]+.17*math.cos(a+.4), p[1]+.17*math.sin(a+.4), p[2]-.03), (p[0]+.08*math.cos(a+.9), p[1]+.08*math.sin(a+.9), p[2])], [(0, -.5, .8)]*4, [[0, 1, 2, 3]], 'leaf', R.choice(['#b8632a', '#8a5a2a', '#c98a3a']))
    W.solid(-.3, -.3, .3, .3)
# 우체통 (연락처)
with W.push(3.35, -.25, SIDE):
    W.box(-.24, -.18, .0, .24, .2, .1, '#2a2d33', 'satin', b=.01); W.box(-.26, -.2, .1, .26, .22, 1.12, '#c8322b', 'satin', b=.03); W.prism([(-.28, 1.12), (.28, 1.12), (.22, 1.26), (0, 1.31), (-.22, 1.26)], -.22, .24, '#c8322b', 'satin'); W.box(-.17, -.212, .9, .17, -.2, .945, '#141518', b=.003); W.quad('SGN_post', 0, -.204, .62, .34, .3, '#ffffff', 0); W.solid(-.3, -.25, .3, .28)
W.anchor('contact', 2.75, -.35, SIDE, 40)
# 붕어빵 수레
with W.push(-3.0, .1, SIDE):
    W.box(-.75, -.4, .35, .75, .4, .9, '#d8573a', 'satin', b=.02); W.box(-.82, -.48, .9, .82, .48, .95, '#c9ccd0', 'metal', b=.008)
    for sx in (-.5, .5): W.cyl(sx, -.43, .2, .2, .05, '#23252a', 'satin', 18, axis='y'); W.cyl(sx, -.44, .2, .12, .03, '#c9ccd0', 'metal', 14, axis='y')
    for sx in (-1, 1):
        for sy in (-1, 1): W.tube([(sx*.76, sy*.42, .95), (sx*.76, sy*.42, 2.0)], .016, '#c9ccd0', 'metal', 6)
    for i in range(8): x = -.92+i*.23; W.prism([(x, 1.98), (x+.23, 1.98), (x+.23, 2.02), (x, 2.02)], -.62, .52, '#e8e2d4' if i % 2 else '#d8322a'); W.box(x, -.625, 1.84, x+.23, -.615, 2.0, '#e8e2d4' if i % 2 else '#d8322a', b=0)
    W.box(-.62, -.3, .95, .05, .25, 1.0, '#2a2c30', 'metal', b=.006)
    for i in range(4):
        for k in range(2): W.sph(-.52+i*.16, -.18+k*.24, 1.02, .065, '#c98a3f', 'satin', 10, sx=1.2, sy=.7, sz=.45)
    W.box(.15, -.3, .95, .65, .2, 1.12, '#e8e2d4', b=.01)
    for i in range(6): W.sph(.24+(i % 3)*.15, -.2+(i//3)*.2, 1.15, .06, '#b87632', 'satin', 10, sx=1.2, sy=.7, sz=.5)
    W.quad('SGN_bung', 0, -.408, .64, 1.2, .32, '#fff2d0', 0); W.sph(0, 0, 1.82, .055, '#ffd9a0', 'neon', 10); W.light('point', 0, -.05, 1.75, '#ffc070', 36, .06); W.solid(-.85, -.5, .85, .5)
# 전봇대 + 전선
def pole(x, y, h=8.2, lamp=True, tr=True):
    W.cyl(x, y, 0, .15, h, '#8f8c86', seg=14, r2=.1); W.cyl(x, y, .5, .155, .7, '#d9a72c', 'satin', 14, r2=.152)
    for i in range(3): W.box(x-.156, y-.156, .55+i*.22, x+.156, y+.156, .62+i*.22, '#1c1d21', b=.05)
    for z in (h-.5, h-1.2): W.box(x-.85, y-.05, z, x+.85, y+.05, z+.09, '#5e6268', 'metal'); [W.cyl(x+q, y, z+.09, .03, .1, '#8b4a3a', 'satin', 8) for q in (-.75, -.35, .35, .75)]
    if tr: W.cyl(x+.34, y, h-2.6, .22, .75, '#8d9298', 'satin', 16, b=.03); W.box(x-.3, y-.22, h-3.6, x-.12, y+.12, h-3.0, '#a9adb3', 'satin', b=.015)
    if lamp:
        W.tube([(x, y, 5.0), (x, y-.8, 5.35), (x, y-1.3, 5.3)], .03, '#5e6268', 'metal', 7); W.box(x-.12, y-1.65, 5.2, x+.12, y-1.2, 5.3, '#5e6268', 'satin', b=.02); W.box(x-.09, y-1.6, 5.18, x+.09, y-1.25, 5.2, '#ffd9a0', 'neon', b=0); W.light('spot', x, y-1.42, 5.15, '#ffc98a', 420, .12)
    W.solid(x-.2, y-.2, x+.2, y+.2)
PO = [(-16.45, -.45), (4.1, -.5), (15.3, -.45)]
for i, (x, y) in enumerate(PO): pole(x, y, 8.2, tr=i != 1)
for (a, c) in ((PO[0], PO[1]), (PO[1], PO[2]), ((X0, -.45), PO[0]), (PO[2], (X1, -.45))):
    for q, z in ((-.75, 7.86), (-.35, 7.86), (.35, 7.86), (.75, 7.86), (-.6, 7.16), (.6, 7.16)): W.wire((a[0], a[1]+q*.3, z), (c[0], c[1]+q*.3, z), .45+.12*R.random())
for a, c in (((-16.45, -.45, 6.4), (-20, 1.15, 6.5)), ((-16.45, -.45, 6.2), (-13, 1.15, 6.9)), ((4.1, -.5, 6.4), (-4.4, 1.6, 6.9)), ((4.1, -.5, 6.2), (8, 1.15, 6.8)), ((4.1, -.5, 6.0), (1, 9, 6)), ((15.3, -.45, 6.3), (13, 1.15, 6.8)), ((15.3, -.45, 6.1), (17, 1.1, 8))): W.wire(a, c, .3, .01)
# 전구줄
import itertools
for a, c in (((-4.1, 1.2, 3.7), (.2, 6.5, 3.35)), ((.2, 6.5, 3.35), (4.0, 1.25, 3.7))):
    W.wire(a, c, .35, .007, '#1a1b20')
    for i in range(9): t = (i+.5)/9; p = [a[k]+(c[k]-a[k])*t for k in range(3)]; p[2] -= .35*4*t*(1-t)+.07; W.sph(*p, .04, '#ffd08a', 'neon', 8); W.light('point', *p, '#ffbf73', 5, .04) if i % 2 == 0 else None

# ================= 언덕 집들 =================
W.zone('hill')
def house(x, y, z, w, d, h, wall, rf, lits=(1,), flat=False):
    W.box(x-w/2, y-d/2, z-1.5, x+w/2, y+d/2, z+h, wall, b=.0, hide='z')
    if flat: roof(x-w/2-.05, x+w/2+.05, y-d/2-.05, y+d/2+.05, z+h, h=.35)
    else:
        e = .22; k = .28*d
        W.add([(x-w/2-e, y-d/2-e, z+h-.05), (x+w/2+e, y-d/2-e, z+h-.05), (x+w/2+e, y, z+h+k), (x-w/2-e, y, z+h+k)], [(0, -.6, 1)]*4, [[0, 1, 2, 3]], 'matte', rf); W.add([(x-w/2-e, y+d/2+e, z+h-.05), (x+w/2+e, y+d/2+e, z+h-.05), (x+w/2+e, y, z+h+k), (x-w/2-e, y, z+h+k)], [(0, .6, 1)]*4, [[0, 1, 2, 3]], 'matte', shade(rf, .8))
        for sx in (-1, 1): W.add([(x+sx*w/2, y-d/2, z+h-.05), (x+sx*w/2, y+d/2, z+h-.05), (x+sx*w/2, y, z+h+k-.05)], [(sx, 0, 0)]*3, [[0, 1, 2]], 'matte', wall)
        for i in range(int(w/.35)): u = x-w/2-e+.1+i*.35; W.tube([(u, y-d/2-e, z+h-.02), (u, y, z+h+k+.03)], .028, shade(rf, 1.15), seg=5)
    n = max(1, int(w/1.7))
    for i in range(n): window(x-w/2+w*(i+.5)/n, z+.75, .8, .75, y-d/2, ['#ffc97f', '#ffdfa8', '#ffb868'][i % 3] if lits[i % len(lits)] else None, bars=1, sill=False)
for x0, x1, y, z in ((-27, 27, 8.4, 2.6), (-27, 27, 10.6, 4.6)):
    for i in range(27): W.box(x0+i*2, y, SIDE, x0+i*2+2, y+.3, z+.12*((i*7) % 3), '#ffffff', 'block', b=0, hide='zxX')
    W.box(x0, y+.3, SIDE, x1, Y1, z, '#5f6b4c', b=0, hide='zxXY')
HS = [(-24.5, 9.6, 2.6, 3.4, 1.9, 2.3, '#cfc4ae', '#a34a37', (1, 0)), (-20.4, 9.6, 2.6, 3.2, 1.9, 2.5, '#b9c4bd', '#3f6f8f', (0, 1)), (-16.6, 9.7, 2.6, 2.8, 1.9, 2.2, '#d9c0a4', '#3c5a4a', (1,)), (-12.8, 9.6, 2.6, 3.4, 1.9, 2.6, '#c7bfb2', '#a34a37', (1, 0)),
      (-8.8, 9.6, 2.6, 3.4, 1.9, 2.3, '#d6cdb9', '#4a5568', (0, 1)), (-4.6, 9.7, 2.6, 3.2, 1.9, 2.5, '#c2cdc6', '#a34a37', (1, 1)), (-.6, 9.6, 2.6, 3.4, 1.9, 2.2, '#dcc7a8', '#3f6f8f', (1, 0)), (3.5, 10.2, 2.6, 2.2, 1.2, 2.4, '#cfc4ae', '#8b4a3a', (1,)), (7.4, 9.6, 2.6, 3.4, 1.9, 2.4, '#c7bfb2', '#3c5a4a', (0, 1)), (11.6, 9.6, 2.6, 3.4, 1.9, 2.3, '#d9c0a4', '#a34a37', (1, 0)), (15.6, 9.6, 2.6, 2.8, 1.9, 2.5, '#b9c4bd', '#4a5568', (1,)),
      (-22.6, 11.9, 4.6, 3.6, 1.9, 2.4, '#d6cdb9', '#3f6f8f', (1, 0)), (-18.2, 11.9, 4.6, 3.2, 1.9, 2.8, '#cfc4ae', '#a34a37', (0, 1)), (-14.2, 11.9, 4.6, 3.4, 1.9, 2.3, '#c2cdc6', '#8b4a3a', (1, 1)), (-10, 11.9, 4.6, 3.6, 1.9, 2.9, '#dcc7a8', '#3c5a4a', (1, 0)), (-6, 11.9, 4.6, 3.2, 1.9, 2.3, '#c7bfb2', '#a34a37', (1,)), (-2.2, 11.9, 4.6, 3.4, 1.9, 2.7, '#d6cdb9', '#4a5568', (0, 1)), (2, 11.9, 4.6, 3.4, 1.9, 2.4, '#d9c0a4', '#3f6f8f', (1, 0)), (6.4, 11.9, 4.6, 3.6, 1.9, 2.8, '#b9c4bd', '#a34a37', (1, 1)), (10.8, 11.9, 4.6, 3.4, 1.9, 2.3, '#cfc4ae', '#8b4a3a', (0, 1)), (14.6, 11.9, 4.6, 3.0, 1.9, 2.7, '#dcc7a8', '#3c5a4a', (1,))]
for i, h in enumerate(HS): house(*h, flat=i % 5 == 3)
for i in range(16): x = -25+i*2.9; bush(x+R.random(), 8.75, 2.6, .3+.2*R.random(), '#4c6b45', 22)
kit('WaterTank', 1.4, 9.4, 2.6, 0, .8); kit('Clothesline', -2.6, 8.75, 2.6, 0, .75)

# ================= 4. 작업실 =================
W.zone('work'); wx0, wx1, H = 4.2, 14.5, 3.4
room(wx0, wx1, H, '#e6dcc8', 'plank', 'block', ceil='#4a4038', sidecut='#cdbb9c')
W.box(wx0+.22, 6.36, FLOOR, wx1-.22, 6.388, H, '#ffffff', 'brick', b=0, hide='zZxXY')
for i in range(6): W.box(wx0+.22, 1.6+i*.95, H-.2, wx1-.22, 1.75+i*.95, H-.02, '#ffffff', 'woodD', b=.006, hide='xX')
def station(id, x, y): W.anchor(id, x, y, FLOOR, 0)
# (1) 데스크바스
with W.push(5.55, 5.72, FLOOR):
    desk(-.85, -.42, 0, .85, .42, top='woodL'); monitor('SCR_widget', 0, .12, .73, 1.2, .56, e=3.2, col='#a8c8ff'); keyboard(-.12, -.2, .73, 0, '#e8e4da', '#b9c4cf'); mug(.62, -.12, .73, '#41699c'); plant(-.72, .2, .73, .22, '#e8e4da', n=9)
    W.box(-.84, .4, .60, .84, .41, .68, '#6aa8ff', 'neon', b=.003); W.box(.42, -.36, .02, .7, .3, .5, '#23262d', 'satin', b=.015); W.solid(-.9, -.45, .9, .5)
kit('OfficeChair', 5.55, 4.78, FLOOR, 180+15); station('widget', 5.9, 4.55)
W.quad('SGN_st_widget', 5.55, 6.33, 2.52, 1.5, .3, '#fff2d8', 2.2)
# (2) 온글
with W.push(7.55, 5.72, FLOOR):
    desk(-.8, -.42, 0, .8, .42, top='woodD'); laptop('SCR_ongeul', .12, .02, .73, rz=-6)
    W.cyl(-.42, -.02, .73, .06, .02, '#23262d', 'satin', 14); W.tube([(-.42, -.02, .75), (-.42, -.02, .95)], .008, '#c9ccd0', 'metal', 5); W.cyl(-.42, -.02, .95, .035, .1, '#3a3d44', 'metal', 14, b=.02)
    for i in range(6): W.box(.42+R.random()*.02, -.28+R.random()*.02, .73+i*.006, .66+R.random()*.02, .06+R.random()*.02, .735+i*.006, '#f5f2ea', b=0)
    W.box(-.72, -.3, .73, -.5, -.02, .75, '#c98a3f', 'matte', b=.003); W.solid(-.85, -.45, .85, .5)
chair(7.5, 4.82, FLOOR, 176, '#5f7f6a'); station('ongeul', 7.85, 4.55); W.quad('SGN_st_ongeul', 7.55, 6.33, 2.52, 1.5, .3, '#fff2d8', 2.2)
# (3) 밥상머리
with W.push(9.5, 5.75, FLOOR):
    W.box(-.85, -.38, 0, .85, .42, .84, '#3f6a60', 'satin', b=.015); W.box(-.9, -.43, .84, .9, .45, .89, '#ffffff', 'terr', b=.006)
    for x in (-.55, 0, .55): W.box(x-.24, -.395, .1, x+.24, -.38, .72, shade('#3f6a60', 1.25), 'satin', b=.006); W.box(x-.05, -.41, .64, x+.05, -.395, .66, '#c9a25a', 'metal', b=.003)
    W.lathe(-.46, -.05, .93, [(0, 0), (.15, 0), (.17, .1), (.18, .1), (.165, .015), (0, .015)], '#2a2624', 'satin', 22); W.cyl(-.46, -.05, 1.0, .162, .006, '#c5432a', 'gloss', 22); W.cyl(-.46, -.05, .89, .19, .04, '#a87440', seg=18)
    for i in range(7): W.box(-.56+.17*R.random(), -.14+.17*R.random(), 1.0, -.52+.17*R.random(), -.1+.17*R.random(), 1.022, R.choice(['#f3efe0', '#e8d9b0', '#5d8a3c', '#d86a3a']), b=.004)
    monitor('SCR_babsang', .38, .12, .89, .6, .4, e=3, col='#ffd9b0'); W.box(-.12, -.2, .89, .06, .02, .915, '#e8e4da', 'satin', b=.006); W.box(-.11, -.235, .895, .05, -.2, .91, '#23262d', 'gloss', b=.002)
    for i in range(3): W.cyl(.72, -.25+i*.0, .89+i*.05, .05-.004*i, .045, '#e4e1d8', 'satin', 14)
    W.solid(-.95, -.45, .95, .5)
shelf(8.75, 6.1, 1.95, 10.25, 6.36, 2.25, 1, fill=False)
for i in range(9): W.lathe(8.88+i*.155, 6.23, 1.975, [(0, 0), (.045, 0), (.05, .03), (.05, .12), (.03, .16), (.034, .19), (0, .19)], ['#c5432a', '#e0bd5a', '#5d8a3c', '#8a5a36', '#e8e4da'][i % 5], 'gloss', 12)
station('babsang', 9.35, 4.7); W.quad('SGN_st_babsang', 9.5, 6.33, 2.52, 1.5, .3, '#fff2d8', 2.2)
# (4) Stayfinder: 풀빌라 미니어처
with W.push(11.45, 5.6, FLOOR):
    W.box(-.7, -.5, 0, .7, .5, .78, '#ffffff', 'woodD', b=.012); W.box(-.66, -.46, .78, .66, .46, .84, '#6f9a55', b=.01)
    W.box(-.58, .0, .84, .2, .38, 1.1, '#f2efe8', 'satin', b=.004); W.box(-.5, .02, 1.1, .02, .36, 1.3, '#e8e2d4', 'satin', b=.004); W.box(-.64, -.06, 1.1, .26, .42, 1.115, '#5b4a3c', b=.003); W.box(-.54, -.03, 1.3, .06, .4, 1.315, '#5b4a3c', b=.003)
    for x in (-.45, -.22, .02): W.box(x-.08, -.004, .88, x+.08, .002, 1.05, '#ffd08a', 'glow', b=0); 
    for x in (-.36, -.12): W.box(x-.08, .014, 1.14, x+.08, .022, 1.26, '#ffd08a', 'glow', b=0)
    W.box(-.5, -.38, .842, .32, -.12, .852, '#3fd0e8', 'glow', b=0); W.box(-.54, -.42, .84, .36, -.38, .858, '#e9e6df', b=.002); W.box(-.54, -.12, .84, .36, -.08, .858, '#e9e6df', b=.002); W.box(-.54, -.42, .84, -.5, -.08, .858, '#e9e6df', b=.002); W.box(.32, -.42, .84, .36, -.08, .858, '#e9e6df', b=.002); W.light('point', -.1, -.25, .95, '#5fe0ff', 1.6, .05)
    for x, y in ((.5, .3), (.56, .02), (.48, -.3), (-.6, -.3)): W.cyl(x, y, .84, .012, .1, '#6b4a30', seg=6); W.sph(x, y, 1.0, .08, '#3f7a4c', 'matte', 9, jit=.15, sz=1.2)
    for x in (-.35, -.05): W.box(x-.06, -.06, .85, x+.06, .0, .88, '#d8573a', b=.003)
    W.solid(-.75, -.55, .75, .6)
W.box(10.95, 6.3, 1.5, 11.95, 6.36, 2.1, '#16181d', 'satin'); W.quad('SCR_stay', 11.45, 6.292, 1.8, .92, .52, '#9fb8ff', 2.6); station('stay', 11.45, 4.6); W.quad('SGN_st_stay', 11.45, 6.33, 2.52, 1.5, .3, '#fff2d8', 2.2)
# (5) NCP 서버랙
for r in range(2):
    with W.push(12.95+r*.72, 5.85, FLOOR):
        W.box(-.33, -.42, 0, .33, .45, 2.05, '#1b1e25', 'satin', b=.012); W.box(-.28, -.43, .12, .28, -.42, 1.95, '#0d0f13', b=0)
        for i in range(12):
            z = .16+i*.148; W.box(-.27, -.445, z, .27, -.42, z+.12, '#2b303a' if i % 4 else '#3a4150', 'satin', b=.004)
            for k in range(6): W.box(-.24+k*.03, -.45, z+.05, -.228+k*.03, -.444, z+.065, ['#4bff9a', '#4bff9a', '#36c6ff', '#ffb43f', '#4bff9a', '#36c6ff'][(i*3+k+r) % 6], 'neon', b=0)
            for k in range(7): W.box(.0+k*.034, -.448, z+.03, .022+k*.034, -.444, z+.09, '#14161b', b=0)
        W.solid(-.36, -.5, .36, .5)
W.box(12.62, 6.28, 2.12, 14.02, 6.36, 2.36, '#16181d', 'satin')
for i in range(5): W.tube([(12.8+i*.28, 5.9, FLOOR+2.05), (12.85+i*.26, 6.1, FLOOR+2.3+.06*i), (13.3, 6.3, FLOOR+2.9), (13.3, 6.3, 3.35)], .012, ['#3a6ea8', '#d8b13a', '#c8443c', '#3f8f7d', '#8d9298'][i], 'satin', 5)
with W.push(12.35, 5.2, FLOOR): pass
W.box(12.6, 5.28, FLOOR+.98, 13.35, 5.34, FLOOR+1.44, '#16181d', 'satin') if False else None
monitor('SCR_ncp', 13.3, 5.36, FLOOR+1.0, .66, .4, e=3.2, col='#8affc8', stand=False); W.light('point', 13.3, 5.1, 1.1, '#4bffb0', 5, .1); station('ncp', 13.3, 4.6); W.quad('SGN_st_ncp', 13.3, 6.27, 2.62, 1.3, .26, '#fff2d8', 2.2)
# 커피바 (왼쪽 앞), 큰 테이블
with W.push(4.95, 2.75, FLOOR):
    W.box(-.5, -.75, 0, .22, .95, .95, '#ffffff', 'woodD', b=.012); W.box(-.53, -.8, .95, .28, 1.0, 1.0, '#e8e2d4', 'gloss', b=.008)
    W.box(-.4, -.1, 1.0, .1, .45, 1.42, '#c23a2e', 'gloss', b=.03); W.box(-.3, -.02, 1.05, .16, .37, 1.12, '#c9ccd0', 'metal', b=.006); W.cyl(.05, .1, 1.24, .03, .06, '#c9ccd0', 'metal', 10); W.cyl(.05, .28, 1.24, .03, .06, '#c9ccd0', 'metal', 10); W.lathe(-.15, .62, 1.0, [(0, 0), (.08, 0), (.05, .16), (.1, .3), (0, .3)], '#3a2417', 'gloss', 14)
    mug(.12, -.45, 1.0); mug(0, -.55, 1.0, '#d8322a'); mug(.14, -.62, 1.0, '#41699c'); W.solid(-.6, -.85, .3, 1.05)
for x, y in ((6.7, 2.9), (9.4, 2.9), (12.1, 2.9)): lamp_pendant(x, y, H-.02, .85, p=62)
for x in (5.55, 7.55, 9.5, 11.45): lamp_pendant(x, 5.35, H-.02, .62, '#a8553f', p=26)
with W.push(8.6, 2.75, FLOOR):
    W.box(-1.2, -.42, .7, 1.2, .42, .75, '#ffffff', 'woodL', b=.012); [W.box(sx*1.0-.04, -.34, 0, sx*1.0+.04, .34, .7, '#2b2e35', 'satin') for sx in (-1, 1)]
    laptop('SCR_work', -.6, .06, .75, 12); mug(-.15, -.1, .75, '#e8b43c'); W.box(.3, -.2, .75, .7, .12, .765, '#e9e4d6', b=.002); W.box(.34, -.16, .765, .5, .06, .768, '#8fb7d0', b=0); books(.8, .25, .75, .25, h=.2); W.solid(-1.25, -.45, 1.25, .45)
chair(8.0, 3.55, FLOOR, 5, '#b5654a'); chair(9.0, 3.55, FLOOR, -4, '#3f6a60'); chair(8.5, 1.95, FLOOR, 180, '#e0a63f')
plant(14.0, 2.1, FLOOR, 1.25, '#e8e4da', '#3f7f52', 26); W.solid(13.7, 1.8, 14.3, 2.4); plant(4.75, 4.5, FLOOR, .95, '#5b6a78', n=20); W.solid(4.5, 4.25, 5.0, 4.75)
kit('Rug', 11.9, 3.0, FLOOR, 0, .85); kit('Sofa', 13.2, 3.35, FLOOR, -90+0, .9, '#5a7f8f') if False else None
W.quad('PHO_work1', wx1-.236, 3.5, 2.05, 1.1, .74, '#b0a890', 0, rz=-90); W.box(wx1-.25, 2.92, 1.65, wx1-.232, 4.08, 2.45, '#2b2e35', 'satin', b=.004)
# 외벽 2·3층
signbox('SGN_work', 9.35, .92, 3.78, 5.6, .62, '#ffe2ae', 8, .22, '#3a2e24')
for x in (7.2, 9.35, 11.5): W.tube([(x, 1.1, 4.45), (x, .7, 4.62), (x, .6, 4.5)], .014, '#22252b', 'metal', 5); W.lathe(x, .6, 4.34, [(.11, 0), (.05, .1), (.02, .16), (0, .16)], '#22252b', 'satin', 14); W.light('spotd', x, .6, 4.36, '#ffd9a0', 40, .06)
villa(wx0, wx1, 3.62, 9.6, floors=2, lit=(1, 0, 1, 0, 1, 1, 0), cls='block', acs=(0, 2), n=4)
for i, (n, z, c) in enumerate((('SGN_s1', 4.95, '#fff'), ('SGN_s2', 5.65, '#ffe'), ('SGN_s3', 8.0, '#eff'))): pass
with W.push(wx0+.3, .68, 6.6):
    for i, n in enumerate(('SGN_v1', 'SGN_v2', 'SGN_v3')): W.box(-.1, -.44, 1.2-i*.95, .1, .42, 2.05-i*.95, '#e8e4da', 'satin', b=.012); W.quad(n, .106, 0, 1.625-i*.95, .8, .78, '#fff4e0', 3.5, rz=90); W.quad(n+'L', -.106, 0, 1.625-i*.95, .8, .78, '#fff4e0', 3.5, rz=-90)
roof(wx0, wx1, 1.2, 6.62, 9.6, cls='block'); kit('WaterTank', 5.6, 5.2, 9.66); kit('Jangdok', 9.5, 5.4, 9.66, 0, .8); W.box(11.6, 3.6, 9.66, 14.2, 6.3, 11.8, '#c7bfb2', b=.01, hide='z'); W.box(11.4, 3.4, 11.8, 14.4, 6.5, 11.92, '#3f6a55', b=.02); window(12.6, 10.4, .9, .8, 3.6, '#ffd08a', curtain='#b5c4a8')

# ================= 골목 틈 2 =================
W.zone('alley2')
W.box(14.5, 6.0, 0, 16, 6.6, 3.0, '#ffffff', 'block', b=0, hide='z'); W.solid(14.5, 1.9, 16, 6.6)
with W.push(15.25, 2.35, SIDE):
    W.box(-.5, -.4, .06, .5, .4, 1.92, '#d8322a', 'satin', b=.025); W.box(-.45, -.415, .75, .28, -.4, 1.8, '#0f1522', b=.0)
    for r in range(3):
        for c in range(6): W.cyl(-.39+c*.115, -.43, .82+r*.33, .036, .15, ['#e4453a', '#3fa7ff', '#ffd23f', '#4bd08b', '#ffffff', '#ff8a3a'][(r*2+c) % 6], 'glowlow', 10); W.box(-.43+c*.115, -.43, .79+r*.33, -.35+c*.115, -.42, .81+r*.33, '#fff', 'glow', b=0)
    W.quad('SGN_vend', -.085, -.42, 1.86-.0, .7, .1, '#ffffff', 5); W.box(.32, -.415, 1.0, .46, -.4, 1.6, '#e8e4da', 'satin', b=.004); W.box(-.4, -.42, .25, .25, -.4, .5, '#141518', b=.004); W.light('area', 0, -.6, 1.3, '#eaf2ff', 18, .7, 1.0, (90, 0, 0))
# 스쿠터
with W.push(16.4, .1, SIDE, rz=-78):
    for y in (-.55, .55): W.cyl(-.05, y, .2, .2, .1, '#1b1c20', 'satin', 18, axis='x'); W.cyl(-.06, y, .2, .1, .12, '#c9ccd0', 'metal', 12, axis='x')
    W.box(-.16, -.35, .22, .16, .3, .32, '#2b2e35', 'satin', b=.02); W.box(-.17, .15, .3, .17, .75, .68, '#2a6fb0', 'gloss', b=.06); W.box(-.15, .1, .68, .15, .72, .78, '#1b1c20', 'satin', b=.04); W.box(-.17, -.52, .3, .17, -.36, .85, '#2a6fb0', 'gloss', b=.05); W.tube([(0, -.45, .8), (0, -.4, 1.05)], .02, '#1b1c20', 'satin', 6); W.tube([(-.3, -.36, 1.08), (0, -.42, 1.04), (.3, -.36, 1.08)], .018, '#1b1c20', 'satin', 6); W.sph(0, -.52, .92, .07, '#fff2d0', 'glowlow', 10); W.box(-.24, .45, .8, .24, .95, 1.25, '#d8322a', 'satin', b=.03); W.quad('SGN_deliv', .245, .7, 1.03, .42, .3, '#fff', 0, rz=90); W.solid(-.3, -.8, .3, .98)

# ================= 5. 면접장 =================
W.zone('office'); ox0, ox1, H = 16, 26, 3.6
room(ox0, ox1, H, '#22335c', 'terr', 'matte', ceil='#d9dde4', sidecut='#c5cbd6', floorcol='#ffffff')
# 외피 (벽이 흰색이라 색판을 덧댐)
W.box(ox0-.02, 1.2, 0, ox0, 6.64, 3.6, '#39465f', b=0, hide='X'); W.box(ox1, 1.2, 0, ox1+.02, 6.64, 3.6, '#39465f', b=0)
for i in range(40): x = ox0+.4+i*.235; W.box(x, 6.33, FLOOR, x+.09, 6.39, H, '#2d4275', 'satin', b=.01, hide='zZY')
W.box(18.35, 3.1, FLOOR, 18.45, 6.4, 2.7, '#c5cbd6', 'satin', b=.006); W.solid(18.3, 3.05, 18.5, 6.4)
W.quad('SGN_part', 18.456, 4.35, 1.95, 2.3, .78, '#1b2a4a', 0, rz=90); W.quad('SGN_wait', 18.346, 4.6, 2.2, 1.3, .34, '#eef3ff', 1.5, rz=-90); W.quad('SGN_wall', 21.4, 6.3, 2.55, 3.6, .72, '#dfe9ff', 5); W.quad('SGN_notice', 17.35, 6.3, 2.0, 1.1, 1.4, '#ffffff', .6)
# 대기석
for i in range(3): chair(16.62, 3.0+i*.78, FLOOR, 90, '#4a5f8f'); 
W.solid(16.2, 2.6, 16.9, 5.0); plant(17.0, 5.85, FLOOR, 1.1, '#e8e4da', n=22); W.solid(16.7, 5.5, 17.3, 6.4); kit('WallClock', 17.9, 6.31, 2.85, 0, 1.2) if False else None
# 면접 책상 (오른쪽, 왼쪽을 봄)
with W.push(23.75, 3.85, FLOOR):
    W.box(-.32, -1.95, .02, -.26, 1.95, .72, '#3a4a6e', 'satin', b=.008); W.box(-.38, -2.0, .72, .42, 2.0, .77, '#ffffff', 'woodD', b=.01); [W.box(-.3, y-.03, 0, .36, y+.03, .72, '#2b3550', 'satin') for y in (-1.9, 1.9)]
    for i, y in enumerate((-1.25, 0, 1.25)):
        with W.push(-.2, y+.34, .77, rz=-90): W.box(-.16, -.03, 0, .16, .03, .012, '#c9ccd0', 'metal'); W.quad('SGN_np%d' % i, 0, -.01, .055, .32, .09, '#ffffff', .4, rx=-14)
        W.box(-.05, y-.18, .77, .2, y+.1, .782, '#f5f2ea', b=.001); W.box(-.02, y-.16, .782, .17, y+.08, .784, '#ffffff', b=0); mug(-.12, y-.3, .77, '#e8e4da'); W.cyl(.24, y+.18, .77, .03, .2, '#bfe0f0', 'gloss', 10)
    W.solid(-.45, -2.05, .45, 2.05)
for y in (2.6, 3.85, 5.1): kit('OfficeChair', 24.75, y, FLOOR, 90, 1.05); W.solid(24.4, y-.35, 25.1, y+.35)
chair(20.6, 3.85, FLOOR, 90, '#8f949c', '#c9ccd0'); W.anchor('seat', 20.6, 3.85, FLOOR, 90); W.anchor('interview', 20.6, 2.75, FLOOR, 0)
W.box(19.7, 2.9, FLOOR, 21.6, 4.8, FLOOR+.006, '#35466f', b=0, hide='z')
for x in (20.2, 22.6, 24.7): W.box(x-.55, 2.0, H-.06, x+.55, 5.4, H-.02, '#f3f7ff', 'neon', b=.0) if False else None
for x in (17.4, 20.6, 23.9):
    for y in (2.5, 4.6): W.box(x-.6, y-.3, H-.035, x+.6, y+.3, H-.02, '#eef4ff', 'neon', b=0); W.light('area', x, y, H-.08, '#e6eeff', 44, 1.2, .6)
W.light('spotd', 20.6, 3.85, H-.1, '#ffffff', 110, .1)
W.quad('SCR_office', 25.76, 3.85, 2.1, 1.9, 1.07, '#9fc0ff', 1.6, rz=-90); W.box(25.768, 2.86, 1.52, 25.785, 4.84, 2.68, '#16181d', 'satin')
plant(25.3, 5.95, FLOOR, 1.2, '#e8e4da', n=22); plant(19.0, 5.9, FLOOR, 1.0, '#e8e4da', n=20); W.solid(18.7, 5.6, 19.3, 6.4)
# 유리 타워
W.box(ox0, 1.2, 3.82, ox1, 6.62, 13.4, '#24314c', 'gloss', b=0, hide='zZ')
for f in range(5):
    z = 3.82+f*1.92; W.box(ox0-.03, 1.16, z, ox1+.03, 6.66, z+.2, '#4a5a7c', 'satin', b=.008)
    for i in range(10):
        x = ox0+.5+i; L = R.random() < (.62 if f else .8); c = R.choice(['#cfe0ff', '#eaf2ff', '#ffe6bf', '#bcd4ff'])
        W.box(x-.46, 1.185, z+.24, x+.46, 1.2, z+1.88, c if L else '#1b2740', 'glowlow' if L else 'gloss', b=0, hide='xXzZY')
        if L:
            W.light('area', x, 1.05, z+1.05, c, 3.2, .9, 1.5, (90, 0, 0))
            if R.random() < .7: W.box(x-.4+.3*R.random(), 1.178, z+.24, x-.05+.3*R.random(), 1.184, z+.24+.35+.5*R.random(), '#3a4a6e', b=0)
        W.box(x+.47, 1.1, z+.2, x+.53, 1.2, z+1.92, '#5d6d90', 'satin', b=.004)
for f in range(5):
    z = 3.82+f*1.92
    for i in range(5):
        y = 1.75+i*1.07
        if R.random() < .5: W.box(ox0-.012, y-.45, z+.24, ox0-.004, y+.45, z+1.88, R.choice(['#cfe0ff', '#ffe6bf']), 'glowlow', b=0, hide='XyYzZ')
W.box(ox0-.05, 1.12, 13.4, ox1+.05, 6.7, 13.62, '#4a5a7c', 'satin', b=.02); roof(ox0, ox1, 1.2, 6.62, 13.4, h=.5, surf='matte')
signbox('SGN_office', 21, .82, 4.0, 5.2, .74, '#eaf1ff', 9, .3, '#1b2a4a'); W.quad('SGN_tower', 21, 1.02, 12.55, 6.2, 1.1, '#dbe8ff', 6); W.box(17.8, 1.03, 11.95, 24.2, 1.12, 13.15, '#1b2a4a', 'satin', b=.02)
W.box(16.2, -.1, 3.64, 25.8, 1.2, 3.74, '#39465f', 'satin', b=.015); [W.box(x-.15, .2, 3.62, x+.15, .5, 3.645, '#f3f7ff', 'neon', b=0) or W.light('area', x, .35, 3.6, '#e6eeff', 16, .3, .3) for x in (17.5, 19.8, 22.2, 24.5)]
# 입구 화환·배너 스탠드
with W.push(25.45, .75, SIDE): W.box(-.3, -.12, 0, .3, .12, .05, '#8d9298', 'metal', b=.008); W.quad('SGN_banner', 0, -.03, 1.0, .6, 1.8, '#dfe9ff', 0); W.box(-.3, -.025, .08, .3, -.015, 1.92, '#e8e4da', b=0); W.solid(-.32, -.15, .32, .15)

# ================= 거리 소품 =================
W.zone('street')
# 의류수거함, 쓰레기, 화분, 라바콘, 자전거
with W.push(-26.25, .75, SIDE): W.box(-.38, -.35, 0, .38, .35, 1.5, '#3f7a5c', 'satin', b=.03); W.box(-.25, -.36, 1.05, .25, -.345, 1.3, '#1d3a2c', b=.004); W.quad('SGN_cloth', 0, -.355, .68, .6, .42, '#e8f2ea', 0); W.solid(-.4, -.4, .4, .4)
kit('StyroGarden', -24.5, .72, SIDE, 0, .7); W.solid(-25.3, .5, -23.7, 1.0)
for x, y in ((14.0, -1.9), (14.55, -2.25)):
    W.box(x-.17, y-.17, 0, x+.17, y+.17, .03, '#1c1d21', b=.004); W.cyl(x, y, .03, .12, .5, '#ff5a1f', 'satin', 14, r2=.03); W.cyl(x, y, .2, .094, .1, '#f4f2ec', 'satin', 14, r2=.076)
with W.push(13.15, .74, SIDE, rz=4):
    for x in (-.52, .52): W.tube([(x+.31*math.cos(a*.3927), 0, .32+.31*math.sin(a*.3927)) for a in range(17)], .018, '#1b1c20', 'satin', 5); [W.tube([(x, 0, .32), (x+.3*math.cos(a*.785), 0, .32+.3*math.sin(a*.785))], .003, '#c9ccd0', 'metal', 3) for a in range(8)]
    for p in ([(-.52, 0, .32), (-.15, 0, .82), (.38, 0, .86), (0, 0, .34), (-.15, 0, .82)], [(-.52, 0, .32), (0, 0, .34)], [(.52, 0, .32), (.38, 0, .86), (.36, 0, 1.02)]): W.tube(p, .016, '#e0573f', 'satin', 6)
    W.box(-.28, -.05, .9, -.05, .05, .95, '#1b1c20', 'satin', b=.015); W.tube([(-.15, 0, .82), (-.17, 0, .92)], .012, '#c9ccd0', 'metal'); W.tube([(.3, -.24, 1.05), (.36, 0, 1.02), (.3, .24, 1.05)], .012, '#c9ccd0', 'metal'); W.box(.42, -.15, .78, .72, .15, 1.0, '#a87440', b=.006); W.solid(-.85, -.15, .85, .15)
for x, y in ((26.5, .6),): plant(x, y, SIDE, .9, '#8f8c86', n=20)
kit('OnggiSet', -26.3, 2.6, SIDE, 90)
# 종이(이력서) 흩날림 자리
kit('ResumePile', 1.55, -.35, SIDE, 25, .7)

# 구역·NPC 위치 (웹에서 사용)
W.anchor('spawn', 0.4, -1.9, 0, 0)
W.anchor('npc_sister', .95, 4.7, SIDE, -25); W.anchor('npc_student', -23.95, 3.0, FLOOR, 30); W.anchor('npc_redpanda', -13.95, 2.9, FLOOR, 60); W.anchor('npc_rat', xs[5]+.05, 4.86, FLOOR, 180)
W.anchor('npc_cafe', 6.05, 2.6, FLOOR, 40); W.anchor('npc_grand', 1.55, 2.72, SIDE, 0, sit=.6); W.anchor('npc_post', 1.75, .85, SIDE, 15); W.anchor('npc_wait', 16.62, 3.78, FLOOR, 90, sit=.47)
W.anchor('npc_i0', 24.72, 2.6, FLOOR, -90, sit=.5); W.anchor('npc_i1', 24.72, 3.85, FLOOR, -90, sit=.5); W.anchor('npc_i2', 24.72, 5.1, FLOOR, -90, sit=.5); W.anchor('club', -22.45, 5.35, FLOOR, 0); W.anchor('game_door', -9.9, .3, SIDE, 0)
