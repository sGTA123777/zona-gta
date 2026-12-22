# Composición 2D de Zona Historia: borde blanco tipo calcomanía, fondos pintados, brillo y subtítulos.
import cv2, os, numpy as np
BLANCO = int(os.environ.get('BLANCO', 0 if int(os.environ.get('ESTILO', 3)) == 2 else 1))   # 1 = orilla blanca de calcomanía (video 1), 0 = halo suave
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def pegar(f, p, borde=4, dx=0, dy=0, tinte=None, blanco=(255, 255, 255)):
    p = cv2.imread(p, -1) if isinstance(p, str) else p; H, W = f.shape[:2]
    if dx or dy: p = cv2.warpAffine(p, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
    a = p[..., 3]; rgb = p[..., :3].astype(np.float32); al = np.maximum(a, 1)[..., None] / 255.; rgb = np.clip(rgb, 0, 255)
    if tinte is not None: rgb = rgb * np.float32(tinte)
    if borde and not BLANCO:   # separa la figura del fondo con un resplandor frío, sin recortarla
        q = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), borde * .75).astype(np.float32); q = cv2.resize(q, (W, H))[..., None] / 255.; f += q * np.float32((86, 58, 40)) * .8 * np.clip(1 - f.mean(2, keepdims=True) / 110., 0, 1)   # solo sobre fondo oscuro
    elif borde:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * borde + 1,) * 2); b = cv2.GaussianBlur(cv2.dilate(a, k), (0, 0), .8)[..., None] / 255.; f[:] = f * (1 - b) + np.float32(blanco) * b
    A = a[..., None] / 255.; f[:] = f * (1 - A) + rgb * A; return f
def degradado(W, H, pts):
    y = np.linspace(0, 1, H); c = np.stack([np.interp(y, [p[0] for p in pts], [p[1][k] for p in pts]) for k in (2, 1, 0)], -1); return np.repeat(c[:, None], W, 1).astype(np.float32)
def estrellas(f, n, y1, s=1):
    r = np.random.default_rng(s); H, W = f.shape[:2]; g = np.zeros_like(f)
    for _ in range(n): cv2.circle(g, (int(r.integers(W)), int(r.integers(int(H * y1)))), int(r.choice([1, 1, 2, 2, 3])), tuple(float(x) for x in np.array([255, 240, 220]) * r.uniform(.35, 1)), -1, cv2.LINE_AA)
    f += g * .85 + cv2.GaussianBlur(g, (0, 0), 6) * .8; return f
def ola(f, y, amp, lon, col, fase=0, filo=None):
    H, W = f.shape[:2]; x = np.arange(0, W + 8, 8); yy = y + amp * np.abs(np.sin(x / lon + fase)) ** .7 * -1 + amp * .35 * np.sin(x / (lon * 2.7) + fase * 2)
    p = np.int32(np.column_stack([x, yy])); m = np.vstack([p, [[W + 8, H], [0, H]]]); cv2.fillPoly(f, [m], tuple(float(c) for c in col[::-1]), cv2.LINE_AA)
    if filo: cv2.polylines(f, [p], False, tuple(float(c) for c in filo[::-1]), 5, cv2.LINE_AA)
    return f
def halo(f, c, r, col, k=1.):
    g = np.zeros_like(f); cv2.circle(g, c, r, tuple(float(x) for x in col[::-1]), -1); f += cv2.GaussianBlur(g, (0, 0), r * .6) * k; return f
def vineta(f, k=.45):
    H, W = f.shape[:2]; y, x = np.mgrid[0:H, 0:W]; d = ((x / W - .5) ** 2 * 1.6 + (y / H - .5) ** 2 * 1.5); f *= (1 - k * np.clip(d * 2, 0, 1))[..., None].astype(np.float32); return f
def texto(f, t, y, tam=64, col=(255, 255, 255), base=(196, 32, 40)):
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[..., ::-1]); cap = Image.new("RGBA", im.size); d = ImageDraw.Draw(cap); ft = ImageFont.truetype(F, tam); w = d.textlength(t, font=ft); x = (im.width - w) / 2
    d.text((x + 3, y + 5), t, font=ft, fill=base, stroke_width=7, stroke_fill=(12, 8, 14)); d.text((x, y), t, font=ft, fill=col, stroke_width=3, stroke_fill=(12, 8, 14))
    cap = cap.transform(cap.size, Image.AFFINE, (1, .14, -.14 * (y + tam / 2), 0, 1, 0), Image.BICUBIC); im.paste(cap, (0, 0), cap); return np.array(im)[..., ::-1].astype(np.float32)
