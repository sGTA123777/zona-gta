# Dibuja las flechas planas encima de los cuadros (estilo gráfico, nunca chocan con el 3D).
# Lee frames/fl_*.json que deja escena_elev.py: {cuadro: [x, y, dx, dy, edad]} con x, y de 0 a 1.
# Uso: python flechas2d.py frames
import glob, json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]; FL = {}
for p in glob.glob(os.path.join(D, "fl_*.json")): FL.update({int(k): v for k, v in json.load(open(p)).items()})
def e_back(t):
    t = max(0.0, min(1.0, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
SS = 3
for f, (x, y, dx, dy, edad) in sorted(FL.items()):
    ruta = os.path.join(D, f"f_{f:04d}.jpg")
    if not os.path.exists(ruta): continue
    im = Image.open(ruta).convert("RGB"); W, H = im.size
    n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    s = e_back(edad / 0.3)                       # entra con un pequeño rebote
    gap, L = 0.018 * W, 0.24 * W * s
    tip = (x * W + ux * gap, y * H + uy * gap); tail = (tip[0] + ux * L, tip[1] + uy * L)
    ancho, cab_l, cab_a = 0.04 * W, 0.09 * W, 0.1 * W
    px, py = -uy, ux                              # perpendicular
    base = (tip[0] + ux * cab_l, tip[1] + uy * cab_l)
    poly = [(tail[0] + px * ancho / 2, tail[1] + py * ancho / 2), (base[0] + px * ancho / 2, base[1] + py * ancho / 2),
            (base[0] + px * cab_a / 2, base[1] + py * cab_a / 2), tip,
            (base[0] - px * cab_a / 2, base[1] - py * cab_a / 2), (base[0] - px * ancho / 2, base[1] - py * ancho / 2),
            (tail[0] - px * ancho / 2, tail[1] - py * ancho / 2)]
    big = [(a * SS, b * SS) for a, b in poly]
    capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    sombra = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    ds.polygon([(a + 0.008 * W * SS, b + 0.011 * W * SS) for a, b in big], fill=(0, 0, 0, 110))
    d.polygon(big, fill=(110, 225, 80, 255), outline=(15, 35, 15, 255), width=max(2, round(0.006 * W)) * SS)
    capa = Image.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(5 * SS)), capa).resize((W, H), Image.LANCZOS)
    im.paste(capa, (0, 0), capa); im.save(ruta, quality=92)
print("flechas dibujadas en", len(FL), "cuadros")
