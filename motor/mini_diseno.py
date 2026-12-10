#!/usr/bin/env python3
"""Diseño de miniatura para Shorts, al estilo de los Shorts de GTA que más pegan (investigado 10-dic-2026):
un cuadro fuerte del video + titular corto MUY grande con contorno (1 palabra resaltada en amarillo)
+ flecha/círculo rojo opcional + más contraste y color. Vertical 1080x1920.
Todo lo importante va en la zona central 4:5 (y 285-1635), porque las parrillas y los estantes recortan arriba y abajo.

Uso:  python3 motor/mini_diseno.py cuadro.jpg salida.jpg "LO DEJARON *SOLO*" "zoom=1.15,cy=0.45,flecha=0.62:0.62"
Opciones (todas opcionales, coordenadas de 0 a 1 sobre la imagen final):
  zoom=1.2  cx=0.5 cy=0.5   acercar al sujeto
  flecha=x:y                 flecha roja que apunta a (x, y)
  circulo=x:y:r              círculo rojo (r en fracción del ancho)
  pos=arriba|abajo           dónde va el titular (por defecto arriba de la zona segura)
  luz=1.12                   brillo extra (cuadros oscuros: 1.3)
Usa un cuadro LIMPIO (de la toma original, sin los subtítulos del Short).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

W, H = 1080, 1920
SEG_TOP, SEG_BOT = 285, 1635          # zona que siempre se ve (4:5 al centro)
AMARILLO, ROJO = (255, 230, 0), (235, 20, 20)
FUENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Anton-Regular.ttf")


def opciones(s):
    o = {}
    for p in filter(None, (s or "").split(",")):
        k, _, v = p.partition("=")
        o[k.strip()] = v.strip()
    return o


def base(img, o):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    z = float(o.get("zoom", 1))
    if z > 1:
        cx, cy = float(o.get("cx", 0.5)), float(o.get("cy", 0.5))
        w, h = W / z, H / z
        x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
        img = img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Brightness(img).enhance(float(o.get("luz", 1.12)))
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = ImageEnhance.Color(img).enhance(1.3)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
    # viñeta suave: oscurece bordes para que el sujeto y el texto resalten
    v = Image.radial_gradient("L").resize((W, H)).point(lambda p: int(min(255, p * 1.15)))
    oscuro = ImageEnhance.Brightness(img).enhance(0.7)
    return Image.composite(oscuro, img, v)


def partir(titulo, fuente, ancho):
    palabras, lineas, actual = titulo.split(), [], []
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for p in palabras:
        prueba = " ".join(actual + [p]).replace("*", "")
        if actual and d.textlength(prueba, font=fuente) > ancho:
            lineas.append(actual); actual = [p]
        else:
            actual.append(p)
    if actual: lineas.append(actual)
    return lineas


def titular(img, titulo, o):
    d = ImageDraw.Draw(img)
    tam = 190
    while True:
        f = ImageFont.truetype(FUENTE, tam)
        lineas = partir(titulo.upper(), f, W - 120)
        if len(lineas) <= 2 or tam <= 120: break
        tam -= 10
    alto = int(tam * 1.08)
    y = SEG_TOP + 30 if o.get("pos", "arriba") == "arriba" else SEG_BOT - 40 - alto * len(lineas)
    borde = max(10, tam // 13)
    marca = [False]   # *varias palabras* resaltadas
    for ln in lineas:
        txt = " ".join(w.replace("*", "") for w in ln)
        x = (W - d.textlength(txt, font=f)) / 2
        for w in ln:
            if w.startswith("*"): marca[0] = True
            color = AMARILLO if marca[0] else (255, 255, 255)
            if w.endswith("*"): marca[0] = False
            pal = w.replace("*", "")
            # sombra + contorno negro grueso, como los Shorts grandes
            d.text((x + 8, y + 10), pal, font=f, fill=(0, 0, 0))
            d.text((x, y), pal, font=f, fill=color, stroke_width=borde, stroke_fill=(0, 0, 0))
            x += d.textlength(pal + " ", font=f)
        y += alto


def flecha(img, x, y):
    d = ImageDraw.Draw(img)
    px, py = x * W, y * H
    sx, sy = px - 0.22 * W, py - 0.12 * H          # sale de arriba a la izquierda del objetivo
    import math
    a = math.atan2(py - sy, px - sx); L = 70
    p1 = (px - L * math.cos(a - 0.5), py - L * math.sin(a - 0.5)); p2 = (px - L * math.cos(a + 0.5), py - L * math.sin(a + 0.5))
    for wd, col in ((34, (0, 0, 0)), (22, ROJO)):
        d.line([(sx, sy), (px - 30 * math.cos(a), py - 30 * math.sin(a))], fill=col, width=wd)
    d.polygon([(px, py), p1, p2], fill=ROJO, outline=(0, 0, 0))


def circulo(img, x, y, r):
    d = ImageDraw.Draw(img); r *= W
    for wd, col in ((22, (0, 0, 0)), (14, ROJO)):
        d.ellipse([x * W - r, y * H - r, x * W + r, y * H + r], outline=col, width=wd)


def disenar(cuadro, salida, titulo="", ops=""):
    o = opciones(ops)
    img = base(Image.open(cuadro), o)
    if "circulo" in o:
        x, y, r = map(float, o["circulo"].split(":")); circulo(img, x, y, r)
    if "flecha" in o:
        x, y = map(float, o["flecha"].split(":")); flecha(img, x, y)
    if titulo: titular(img, titulo, o)
    img.save(salida, "JPEG", quality=90, optimize=True)
    # YouTube pide < 2 MB
    q = 85
    while os.path.getsize(salida) > 1_900_000 and q > 50:
        img.save(salida, "JPEG", quality=q, optimize=True); q -= 10


if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    disenar(a[0], a[1], a[2], a[3])
    print("ok", a[1])
