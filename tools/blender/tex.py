"""바닥 타일 텍스처를 코드로 그림 + 게임 소품 텍스처 축소. blender -b --python tex.py -- <Home/Textures> <출력>"""
import bpy, sys, os, numpy as np, subprocess
SRC, OUT = sys.argv[sys.argv.index('--')+1:][:2]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(3)
def noise(n, f, oct=4):
    r = np.zeros((n, n))
    for o in range(oct):
        k = f*2**o; g = rng.random((k, k)); g = np.pad(g, (0, 1), mode='wrap'); t = np.arange(n)/n*k; i = t.astype(int); u = t-i; u = u*u*(3-2*u)
        a = g[i][:, i]; b = g[i][:, i+1]; c = g[i+1][:, i]; d = g[i+1][:, i+1]; U, V = u[None, :], u[:, None]
        r += ((a*(1-U)+b*U)*(1-V)+(c*(1-U)+d*U)*V)/2**o
    return (r-r.min())/(r.max()-r.min())
def save(name, a, q=82):
    n = a.shape[0]; im = bpy.data.images.new(name, n, n); px = np.ones((n, n, 4), 'f'); px[..., :3] = np.clip(a, 0, 1); im.pixels.foreach_set(px[::-1].ravel()); p = f'/tmp/_{name}.png'
    im.filepath_raw = p; im.file_format = 'PNG'; im.save(); subprocess.run(['cwebp', '-quiet', '-q', str(q), p, '-o', f'{OUT}/{name}.webp']); os.remove(p)
def C(*h): return np.array([[int(x[i:i+2], 16)/255 for i in (0, 2, 4)] for x in h])
N = 1024; Y, X = np.mgrid[0:N, 0:N]
# 보도블록: 20x10cm 어긋쌓기, 붉은·회색 섞임 (타일 1.2m)
r = Y*12//N; off = (r % 2)*.5; u = X/N*6+off; c = np.floor(u).astype(int) % 6; fu, fv = u % 1, (Y/N*12) % 1
pal = C('9a5a48', 'a5654f', '8c5244', '8f8a84', '9b958d', 'a96f58'); pick = rng.integers(0, 6, (12, 6))[r, c]
g = (np.minimum(fu, 1-fu)*.2 < .006) | (np.minimum(fv, 1-fv)*.1 < .006); n = noise(N, 8, 6)[..., None]
save('paver', np.where(g[..., None], .22+.08*n, pal[pick]*(.78+.34*n)))
# 동아리방 비닐 타일 45cm
c = ((X*2//N)+(Y*2//N)) % 2; fu, fv = (X/N*2) % 1, (Y/N*2) % 1; e = np.minimum(np.minimum(fu, 1-fu), np.minimum(fv, 1-fv)); n = noise(N, 6, 7)[..., None]
save('vinyl', C('b9b6ae', '9ca39f')[c]*(.86+.2*n)*np.where(e[..., None] < .004, .55, 1))
# 오락실 바닥 30cm 체크
c = ((X*4//N)+(Y*4//N)) % 2; fu, fv = (X/N*4) % 1, (Y/N*4) % 1; e = np.minimum(np.minimum(fu, 1-fu), np.minimum(fv, 1-fv)); n = noise(N, 5, 6)[..., None]
save('check', C('17162a', '6c6785')[c]*(.85+.25*n)*np.where(e[..., None] < .008, .5, 1))
# 마루 (타일 2m, 폭 12.5cm)
r = Y*16//N; off = (rng.random(16))[r]; u = (X/N*1.0+off); seg = np.floor(u*2).astype(int) % 2; tone = rng.random((16, 2))[r, seg]; fv = (Y/N*16) % 1; fu = (u*2) % 1
st = noise(N, 4, 3); gr = np.zeros((N, N)); t = rng.random((N, 32)); xs = np.arange(N)/N*32; i = xs.astype(int); k = xs-i; t = np.concatenate([t, t[:, :1]], 1); gr = t[:, i]*(1-k)+t[:, i+1]*k
b = C('8a5a36')[0]*(.72+.5*tone[..., None]); g = (np.minimum(fv, 1-fv) < .025) | (np.minimum(fu, 1-fu) < .003)
save('plank', b*(.82+.2*gr[..., None]+.12*st[..., None])*np.where(g[..., None], .4, 1))
# 아스팔트 (3m) - 밝기에 골재, 얼룩
n = noise(N, 4, 5); a = rng.random((N, N)); a = (a+np.roll(a, 1, 0)+np.roll(a, 1, 1)+np.roll(a, 1, (0, 1)))/4
save('asph', (.115+.05*n+.16*np.clip(a-.62, 0, 1)*2+.05*(a-.5))[..., None]*np.array([.98, 1, 1.05]), 78)
# 광장 판석 40cm
fu, fv = (X/N*4) % 1, (Y/N*4) % 1; i, j = X*4//N, Y*4//N; tone = rng.random((4, 4))[j, i]; e = np.minimum(np.minimum(fu, 1-fu), np.minimum(fv, 1-fv)); n = noise(N, 7, 6)[..., None]; sp = rng.random((N, N))[..., None]
save('stone', C('8e8b86')[0]*(.8+.18*tone[..., None]+.2*n+.12*(sp-.5))*np.where(e[..., None] < .012, .45, 1))
for s, d, k in [('Brick', 'brick', 1024), ('Block', 'block', 512), ('Jangpan', 'jang', 512), ('RoofPaint2', 'roof', 1024), ('Terrazzo', 'terr', 512), ('WoodDark', 'woodD', 512), ('WoodLight', 'woodL', 512), ('Prints', 'prints', 1024), ('WallFloral', 'floral', 512)]:
    subprocess.run(['cwebp', '-quiet', '-q', '80', '-resize', str(k), str(k), f'{SRC}/T_Home_{s}_A.png', '-o', f'{OUT}/{d}.webp'])
