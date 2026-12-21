# Compone las 4 muestras (mar en calma, sin luna, cielo lleno de estrellas: así lo describen los sobrevivientes)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_zh import *
W, H = 1080, 1920
def mar(f, y0, a, b):
    y = np.linspace(0, 1, H - y0)[:, None]; f[y0:] = (np.float32(a[::-1]) * (1 - y) + np.float32(b[::-1]) * y)[:, None]; return f
def brillos(f, y0, n, s, col=(120, 160, 215)):
    r = np.random.default_rng(s)
    for _ in range(n):
        q = r.random() ** 1.6; y = int(y0 + 12 + q * (H - y0 - 20)); l = int(18 + q * 150); x = int(r.integers(-40, W)); cv2.line(f, (x, y), (x + l, y), tuple(float(c) * (.5 + .5 * q) for c in col[::-1]), 2 + int(q * 3), cv2.LINE_AA)
    return f
def noche(y0, s):
    f = degradado(W, H, [(0, (5, 7, 24)), (y0 / H * .6, (15, 21, 58)), (y0 / H, (44, 58, 108)), (1, (44, 58, 108))]); return estrellas(f, 330, y0 / H * .97, s)
def reflejo(f, p, y0, k=.42):
    y0 = int(y0)
    r = cv2.warpAffine(p, np.float32([[1, 0, 0], [0, -1, 2 * y0]]), (W, H)); r[:y0] = 0; r = cv2.blur(r, (3, 41)); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = cv2.remap(r, x + 7 * np.sin(y / 9) * np.clip((y - y0) / 200, .2, 1.3), y, cv2.INTER_LINEAR)
    a = r[..., 3:] / 255. * k; f[:] = f * (1 - a) + r[..., :3] * a; return f
def fin(f, l, n, v=.4):
    vineta(f, v)
    for t, y, tam, c in l: f = texto(f, t, y, tam, c)
    cv2.imwrite(n, np.clip(f, 0, 255), [1, 93])
AM, AZ, BL = (255, 205, 70), (120, 215, 255), (255, 255, 255); im = lambda n: cv2.imread(n, -1)
f = brillos(mar(noche(1010, 1), 1010, (30, 44, 92), (10, 18, 48)), 1010, 60, 1); pegar(f, im('s0.png'), 0, tinte=(.9, .93, 1.0)); s = np.zeros_like(f); cv2.ellipse(s, (470, 1735), (250, 34), 0, 0, 360, (1, 1, 1), -1); f *= 1 - .5 * cv2.GaussianBlur(s, (0, 0), 12)
pegar(f, im('s1.png'), 5); fin(f, [("LANZÓ UNAS", 110, 74, BL), ("50 SILLAS AL MAR", 200, 84, AM)], 'm1.jpg')
wl = 1130; f = noche(wl, 3); b = im('s2.png'); halo(f, (430, 960), 260, (255, 190, 100), .16); pegar(f, b, 2); f = brillos(reflejo(mar(f, wl, (34, 48, 98), (8, 14, 40)), b, wl), wl, 130, 4); cv2.line(f, (0, wl), (W, wl), (150, 120, 90), 2); fin(f, [("2:17 A. M.", 130, 92, AM), ("LA POPA SE LEVANTA", 238, 72, BL)], 'm2.jpg')
wl = 880; f = brillos(mar(noche(wl, 5), wl, (34, 50, 102), (8, 15, 42)), wl, 110, 6); p = im('s3.png'); A = 1165; p[A + 14:, :, 3] = (p[A + 14:, :, 3] * .0).astype('uint8'); pegar(f, p, 5, tinte=(1.0, .93, .86)); g = f.copy(); mar(g, wl, (34, 50, 102), (8, 15, 42)); brillos(g, wl, 110, 6); reflejo(g, p, A, .5)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); m = cv2.GaussianBlur(np.clip((y - A - 9 * np.sin(x / 70) - 5 * np.sin(x / 27)) / 5, 0, 1), (0, 0), 1.2)[..., None]; bajo = f * .3 + g * .7; f = f * (1 - m) + bajo * m
al = p[A - 6:A + 6, :, 3].max(0) > 128; xs = np.where(al)[0]
for k, w in ((0, 5), (34, 3), (74, 2)): cv2.ellipse(f, (int((xs[0] + xs[-1]) / 2), A + 4), (int((xs[-1] - xs[0]) / 2) + 14 + k, 26 + k // 3), 0, 0, 360, (235, 205, 165), w, cv2.LINE_AA)
fin(f, [("MÁS DE 2 HORAS", 110, 82, AZ), ("EN EL AGUA, SEGÚN ÉL", 206, 66, BL)], 'm3.jpg')
wl = 1010; f = degradado(W, H, [(0, (22, 30, 74)), (.3, (66, 78, 134)), (wl / H, (222, 160, 132)), (1, (222, 160, 132))]); estrellas(f, 90, .28, 8); b = im('s4.png'); ys = np.where(b[..., 3].max(1) > 128)[0]; W2 = ys[-1] - 40; f = mar(f, wl, (150, 124, 140), (26, 38, 82)); brillos(f, wl, 100, 9, (250, 200, 180)); pegar(f, b, 4); q = f.copy(); mar(q, wl, (150, 124, 140), (26, 38, 82)); brillos(q, wl, 100, 9, (250, 200, 180)); f[W2:] = q[W2:]; reflejo(f, b, W2, .5); fin(f, [("EL BOTE", 110, 84, BL), ("VOLTEADO", 206, 92, AM)], 'm4.jpg')
cv2.imwrite('mm.jpg', np.hstack([cv2.resize(cv2.imread(f'm{i}.jpg'), (500, 889), interpolation=cv2.INTER_AREA) for i in (1, 2, 3, 4)]))
