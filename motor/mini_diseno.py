#!/usr/bin/env python3
"""Miniaturas DISEÑADAS para Shorts, copiando cómo las hacen los Shorts de GTA 6 en español que más pegan
(revisadas el 10-dic-2026 en YouTube > "gta 6" > Shorts: "5 DETALLES ALUCINANTES", "NUNCA ELIMINES A UN
COCODRILO", "50 DETALLES… PARTE 1", "67 DÍAS", "BUGS", "CHOQUES", "MI NOVIA ME ENCONTRÓ EN EL TACÓN…"):
  - Titular ARRIBA en bloque: cada renglón llena el ancho, letra condensada enorme con contorno negro grueso
    y sombra; un renglón blanco + uno amarillo (el importante, más grande) + subtítulo chico.
  - Cara o sujeto en primer plano, con zoom; colores saturados y mucho contraste.
  - Flecha roja GRUESA y curva (con borde blanco) o círculo rojo señalando el detalle.
  - A veces: una palabra grande abajo ("BUGS"), una etiqueta roja ("PARTE 1"), una caja roja con texto
    blanco, o imagen partida arriba/abajo con un número grande al centro ("67 DÍAS").
Vertical 1080x1920; lo importante va entre y=285 y y=1635 (las parrillas recortan arriba y abajo).

Y de los Shorts de GTA MÁS VISTOS de todo YouTube (25M-206M vistas, motor/mini_refs.py, 10-dic): casi todos son
UN cuadro muy fuerte (cara grande con emoción, boca abierta, ojos abiertos) casi sin texto (0-4 palabras),
colores muy saturados y un solo sujeto al centro; o un pie de foto tipo meme arriba ("CUANDO VAS AL TACÓN DE
GTA 6:"); o comparación en 3 paneles con años (2008 / 2013 / 2026). Estudios 2026: cara con emoción + alto
contraste + 3-5 palabras como máximo, que el texto NO repita el título y 1-2 señales (flecha/círculo) como mucho.
ESCOGER ESTILO según el Short:  emoción/personaje -> impacto;  detalles/curiosidad -> bloque;
  situación chistosa -> meme;  comparación entre juegos -> paneles.

Uso:  python3 motor/mini_diseno.py cuadro.jpg salida.jpg "TITULAR" "opciones"
TITULAR: renglones separados por "/"; un renglón entre *asteriscos* sale amarillo y más grande.
         Ej: "13 AÑOS/*Y LO DEJARON*"  ("*palabra*" suelta dentro de un renglón también funciona).
Opciones (separadas por coma; coordenadas 0-1 sobre la imagen final):
  estilo=bloque|caja|abajo|impacto|meme|paneles
                             bloque = titular arriba llenando el ancho (por defecto); caja = caja roja con texto
                             blanco; abajo = titular abajo; impacto = cara/sujeto enorme (usa zoom+cx+cy) y 1-3
                             palabras gigantes abajo; meme = pie de foto arriba en una o dos líneas (frase normal);
                             paneles = 3 cuadros apilados (cuadro, cuadro2, cuadro3) con años=2008:2013:2026
  cuadro3=ruta.jpg  anios=A:B:C   (para paneles)
  sub=TEXTO                  subtítulo chico bajo el titular (ej. GRAND THEFT AUTO VI)
  palabra=TEXTO              una palabra grande abajo al centro (estilo "BUGS")
  etiqueta=TEXTO             etiqueta roja chica (estilo "PARTE 1")
  tilt=-4                    inclina el titular (grados)
  zoom=1.2  cx=0.5 cy=0.5    acercar al sujeto;  luz=1.12 brillo extra (oscuros: 1.3)
  flecha=x:y[:izq|der]       flecha curva hacia (x,y), saliendo del lado indicado (der por defecto)
  circulo=x:y:r              círculo rojo (r en fracción del ancho)
  cuadro2=ruta.jpg           imagen partida: cuadro arriba, cuadro2 abajo, con línea blanca
  numero=TEXTO               número/frase grande amarilla sobre el corte (estilo "67 DÍAS")
  bajar=0.22                 baja la imagen (fracción del alto) para que el titular no tape la cara
Usa un cuadro LIMPIO (la toma original, sin los subtítulos del Short).
"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

W, H = 1080, 1920
SEG_TOP, SEG_BOT = 285, 1635
AMARILLO, ROJO, BLANCO, NEGRO = (255, 222, 0), (230, 20, 25), (255, 255, 255), (0, 0, 0)
FUENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Anton-Regular.ttf")


def opciones(s):
    o = {}
    for p in filter(None, (s or "").split(",")):
        k, _, v = p.partition("=")
        o[k.strip()] = v.strip()
    return o


def preparar(img, o, w=W, h=H):
    img = img.convert("RGB")
    z = float(o.get("zoom", 1)); cx, cy = float(o.get("cx", 0.5)), float(o.get("cy", 0.5))
    cw, ch = img.width / z, img.height / z
    if cw / ch > w / h: cw = ch * w / h
    else: ch = cw * h / w
    x0 = min(max(cx * img.width - cw / 2, 0), img.width - cw); y0 = min(max(cy * img.height - ch / 2, 0), img.height - ch)
    img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    img = ImageEnhance.Brightness(img).enhance(float(o.get("luz", 1.12)))
    img = ImageEnhance.Contrast(img).enhance(1.2)
    img = ImageEnhance.Color(img).enhance(1.35)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=100, threshold=2))


def vineta(img, fuerza=0.72):
    v = Image.radial_gradient("L").resize(img.size).point(lambda p: int(min(255, p * 1.1)))
    return Image.composite(ImageEnhance.Brightness(img).enhance(fuerza), img, v)


def fuente_para(txt, ancho, maxi, mini=60):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); t = maxi
    while t > mini:
        f = ImageFont.truetype(FUENTE, t)
        if d.textlength(txt, font=f) <= ancho: return f
        t -= 4
    return ImageFont.truetype(FUENTE, mini)


def texto(d, xy, txt, f, color, borde=None, sombra=True):
    borde = max(8, f.size // 11) if borde is None else borde
    if sombra:
        d.text((xy[0] + f.size // 22 + 3, xy[1] + f.size // 16 + 4), txt, font=f, fill=NEGRO, stroke_width=borde, stroke_fill=NEGRO)
    d.text(xy, txt, font=f, fill=color, stroke_width=borde, stroke_fill=NEGRO)


def renglon(d, y, r, f, color_base):
    """Dibuja un renglón centrado; *palabras* sueltas salen en amarillo."""
    limpio = r.replace("*", "")
    x = (W - d.textlength(limpio, font=f)) / 2; marca = False
    for w in r.split():
        if w.startswith("*"): marca = True
        p = w.replace("*", "")
        texto(d, (x, y), p, f, AMARILLO if marca else color_base)
        if w.endswith("*"): marca = False
        x += d.textlength(p + " ", font=f)


def capa_titular(titulo, o):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    estilo = o.get("estilo", "bloque")
    if estilo == "meme":     # pie de foto arriba, frase normal, letra media con contorno
        f = ImageFont.truetype(FUENTE, int(o.get("tam", 118))); palabras = titulo.replace("/", " ").split(); lineas, act = [], ""
        for w in palabras:
            prueba = (act + " " + w).strip()
            if d.textlength(prueba.replace("*", ""), font=f) > W - 110 and act: lineas.append(act); act = w
            else: act = prueba
        lineas.append(act); y = SEG_TOP + 10
        for ln in lineas:
            renglon(d, y, ln.upper(), f, BLANCO); y += int(f.size * 1.12)
        return capa
    if estilo == "impacto":  # 1-3 palabras gigantes abajo, sobre la cara/sujeto
        t = titulo.replace("/", " ").upper(); entero = t.startswith("*") and t.endswith("*")
        f = fuente_para(t.replace("*", ""), W - 70, 330)
        y = SEG_BOT - f.size - 40
        if entero: texto(d, ((W - d.textlength(t.replace("*", ""), font=f)) / 2, y), t.replace("*", ""), f, AMARILLO, borde=max(12, f.size // 10))
        else: renglon(d, y, t, f, BLANCO)
        return capa
    filas = []
    for r in [r.strip() for r in titulo.upper().split("/") if r.strip()]:
        entero = r.startswith("*") and r.endswith("*") and r.count("*") == 2
        limpio = r.replace("*", "")
        maxi = 150 if estilo == "caja" else ((190 if entero else 150) if o.get("cuadro2") else (250 if entero else 205))   # el renglón amarillo va más grande
        f = fuente_para(limpio, W - 90, maxi)
        filas.append((r if not entero else limpio, f, AMARILLO if entero else BLANCO))
    alto = sum(int(f.size * 1.02) for _, f, _ in filas)
    y = SEG_TOP + 20 if estilo != "abajo" else SEG_BOT - 60 - alto - (90 if o.get("sub") else 0)
    if estilo == "caja":
        pad = 34; y = SEG_TOP + 40
        ancho = max(d.textlength(t.replace("*", ""), font=f) for t, f, _ in filas) + 2 * pad
        d.rounded_rectangle([(W - ancho) / 2, y - pad / 2, (W + ancho) / 2, y + alto + pad], 22, fill=ROJO + (255,), outline=NEGRO, width=8)
        for t, f, _ in filas:
            t = t.replace("*", ""); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=BLANCO); y += int(f.size * 1.08)
    else:
        for t, f, c in filas:
            renglon(d, y, t, f, c); y += int(f.size * 1.02)
    if o.get("sub"):
        s = o["sub"].upper(); f = fuente_para(s, W - 260, 96, 50)
        texto(d, ((W - d.textlength(s, font=f)) / 2, y + 18), s, f, BLANCO, borde=7)
    if o.get("tilt"):
        capa = capa.rotate(float(o["tilt"]), resample=Image.BICUBIC, center=(W / 2, SEG_TOP + alto / 2))
    return capa


def flecha(img, x, y, desde="der"):
    """Flecha roja gruesa y curva con borde blanco y sombra."""
    d = ImageDraw.Draw(img); px, py = x * W, y * H; s = -1 if desde == "izq" else 1
    sx, sy = px + s * 0.25 * W, py - 0.19 * H
    c1 = (px + s * 0.3 * W, py - 0.04 * H)
    pts = []
    for i in range(41):
        t = i / 40 * 0.8
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        pts.append((a * sx + b * c1[0] + c * px, a * sy + b * c1[1] + c * py))
    ex, ey = pts[-1]; ang = math.atan2(py - ey, px - ex); Lp = 115
    base = [(ex + 0.62 * Lp * math.cos(ang + math.pi / 2), ey + 0.62 * Lp * math.sin(ang + math.pi / 2)),
            (ex - 0.62 * Lp * math.cos(ang + math.pi / 2), ey - 0.62 * Lp * math.sin(ang + math.pi / 2))]
    tip = (ex + Lp * math.cos(ang), ey + Lp * math.sin(ang))
    for wd, col, off, k in ((66, NEGRO, 9, 1.18), (58, BLANCO, 0, 1.12), (40, ROJO, 0, 1.0)):
        d.line([(a + off, b + off) for a, b in pts], fill=col, width=wd, joint="curve")
        tri = [tip] + [(ex + (bx - ex) * k, ey + (by - ey) * k) for bx, by in base]
        tri = [((tx - ex) * (k if i == 0 else 1) + ex + off, (ty - ey) * (k if i == 0 else 1) + ey + off) for i, (tx, ty) in enumerate(tri)]
        d.polygon(tri, fill=col)


def circulo(img, x, y, r):
    d = ImageDraw.Draw(img); r *= W
    for wd, col, off in ((30, NEGRO, 6), (26, BLANCO, 0), (16, ROJO, 0)):
        d.ellipse([x * W - r + off, y * H - r + off, x * W + r + off, y * H + r + off], outline=col, width=wd)


def disenar(cuadro, salida, titulo="", ops=""):
    o = opciones(ops)
    if o.get("estilo") == "paneles":   # 3 paneles apilados con años
        fotos = [cuadro, o.get("cuadro2", cuadro), o.get("cuadro3", cuadro)]; anios = (o.get("anios", "") + "::").split(":")
        img = Image.new("RGB", (W, H), (0, 0, 0)); ph = (SEG_BOT - SEG_TOP) // 3
        o2 = {k: v for k, v in o.items() if k not in ("zoom", "cx", "cy")}
        for i, fp in enumerate(fotos):
            pan = preparar(Image.open(fp), o2, W, ph - 8); img.paste(pan, (0, SEG_TOP + i * ph))
            if anios[i]:
                dd = ImageDraw.Draw(img); f = ImageFont.truetype(FUENTE, 120)
                texto(dd, (40, SEG_TOP + i * ph + ph - 175), anios[i], f, AMARILLO if i == 2 else BLANCO, borde=10)
        arriba = preparar(Image.open(cuadro), o2, W, SEG_TOP).filter(ImageFilter.GaussianBlur(20))
        img.paste(ImageEnhance.Brightness(arriba).enhance(0.4), (0, 0)); img.paste(ImageEnhance.Brightness(arriba).enhance(0.4), (0, SEG_BOT))
    elif o.get("cuadro2"):
        arriba = preparar(Image.open(cuadro), o, W, H // 2)
        o2 = {k: v for k, v in o.items() if k not in ("zoom", "cx", "cy")}
        abajo = preparar(Image.open(o["cuadro2"]), o2, W, H // 2)
        img = Image.new("RGB", (W, H)); img.paste(arriba, (0, 0)); img.paste(abajo, (0, H // 2))
        ImageDraw.Draw(img).rectangle([0, H // 2 - 6, W, H // 2 + 6], fill=BLANCO)
    else:
        img = preparar(Image.open(cuadro), o)
        b = float(o.get("bajar", 0))
        if b > 0:
            fondo = img.resize((int(W * 1.3), int(H * 1.3))).crop((int(W * .15), 0, int(W * 1.15), H)).filter(ImageFilter.GaussianBlur(28))
            fondo = ImageEnhance.Brightness(fondo).enhance(0.55)
            dy = int(b * H)
            # borde suave entre fondo e imagen
            fondo.paste(img.crop((0, 0, W, H - dy)), (0, dy))
            # transición suave de 320 px: arriba se ve el fondo desenfocado, abajo la imagen nítida
            T = 320; fondo2 = fondo.copy()
            fondo2.paste(ImageEnhance.Brightness(img.resize((int(W * 1.3), int(H * 1.3))).crop((int(W * .15), 0, int(W * 1.15), H)).filter(ImageFilter.GaussianBlur(28))).enhance(0.55).crop((0, dy, W, dy + T)), (0, dy))
            m = Image.linear_gradient("L").resize((W, T))
            parte = Image.composite(fondo.crop((0, dy, W, dy + T)), fondo2.crop((0, dy, W, dy + T)), m)
            fondo.paste(parte, (0, dy)); img = fondo
    img = vineta(img, 0.55 if o.get("estilo") == "impacto" else 0.72)
    if "circulo" in o:
        x, y, r = map(float, o["circulo"].split(":")); circulo(img, x, y, r)
    if "flecha" in o:
        p = o["flecha"].split(":"); flecha(img, float(p[0]), float(p[1]), p[2] if len(p) > 2 else "der")
    img = img.convert("RGBA")
    if titulo: img.alpha_composite(capa_titular(titulo, o))
    d = ImageDraw.Draw(img)
    if o.get("numero"):
        t = o["numero"].upper(); f = fuente_para(t, W - 160, 230)
        texto(d, ((W - d.textlength(t, font=f)) / 2, H // 2 - f.size * 0.62), t, f, AMARILLO, borde=14)
    if o.get("palabra"):
        t = o["palabra"].upper(); f = fuente_para(t, W - 260, 190)
        texto(d, ((W - d.textlength(t, font=f)) / 2, SEG_BOT - f.size - 70), t, f, BLANCO)
    if o.get("etiqueta"):
        t = o["etiqueta"].upper(); f = ImageFont.truetype(FUENTE, 78); w = d.textlength(t, font=f)
        x0, y0 = W - w - 110, SEG_TOP + 470
        d.rounded_rectangle([x0 - 26, y0 - 8, x0 + w + 26, y0 + 102], 16, fill=ROJO, outline=NEGRO, width=6)
        d.text((x0, y0), t, font=f, fill=BLANCO)
    img = img.convert("RGB"); q = 92
    img.resize((140, 249), Image.LANCZOS).save(os.path.splitext(salida)[0] + "_chica.png")   # así se ve en la parrilla del celular
    img.save(salida, "JPEG", quality=q, optimize=True)
    while os.path.getsize(salida) > 1_900_000 and q > 50:      # YouTube pide < 2 MB
        q -= 8; img.save(salida, "JPEG", quality=q, optimize=True)


if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    disenar(a[0], a[1], a[2], a[3])
    print("ok", a[1])
