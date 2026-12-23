# Zona Historia, video 1: el panadero del Titanic. 21 tomas. Uso: A=0 B=99 OUT=frames python escena_zh.py   (lee out/tiempos.json)
#   PRUEBA="0:.5,3:.2" saca solo esos momentos (toma:fracción) en OUT.
import os, sys, json, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from humano import *; import bmesh; import revisor; from barco_real import titanic, malla, palo; from estilo_zh import *; import joughin as J; import movreal as MR
AQUI = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 24; MU = int(os.environ.get("TAA", 8)); OUT = os.environ.get("OUT", "frames"); os.makedirs(OUT, exist_ok=True)
AM, AZ, BL, RO = (255, 205, 70), (120, 215, 255), (255, 255, 255), (255, 92, 80)
FA = os.path.join(AQUI, "../fonts/Anton-Regular.ttf"); FA = FA if os.path.exists(FA) else F
# ---------- utilidades
def ss(u, a=0., b=1.): u = max(0., min(1., (u - a) / (b - a))); return u * u * (3 - 2 * u)
def K(u, *p):
    if u <= p[0][0]: return p[0][1]
    for (a, x), (b, y) in zip(p, p[1:]):
        if u <= b: k = ss(u, a, b); return tuple(i + (j - i) * k for i, j in zip(x, y)) if hasattr(x, '__len__') else x + (y - x) * k
    return p[-1][1]
def nodo(loc=(0, 0, 0), rot=(0, 0, 0), padre=None):
    o = bpy.data.objects.new("n", None); bpy.context.scene.collection.objects.link(o); o.location = loc; giro(o, rot); o.parent = padre; return o
def giro(o, r): o.rotation_euler = [math.radians(a) for a in r]
def raiz(o):
    while o.parent: o = o.parent
    return o
REV = bool(os.environ.get("REVISA")); ACT = {}; OTR = {}; PERM = {}; DIN = []
def ren(*n):
    """Dibuja solo lo que cuelga de los nodos n (con transparencia)."""
    if REV: return np.zeros((H, W, 4), np.uint8)
    s = bpy.context.scene; R = set(x.name for x in n)
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT'): v = raiz(o).name not in R or 'no' in o; o.hide_render = v if o.hide_render != v else v
    p = f"/tmp/zh_{os.getpid()}.png"; s.render.filepath = p; s.render.image_settings.compression = 5; s.render.image_settings.color_depth = '8'; bpy.ops.render.render(write_still=True); return cv2.imread(p, -1)
def vigila(personas, otros=None, perm=None):
    """Qué debe vigilar el revisor en esta toma: personas {nombre: P} y cosas {nombre: nodo}. perm = tolerancias en metros."""
    ACT.clear(); ACT.update(personas); OTR.clear(); OTR.update(otros or {}); PERM.clear(); PERM.update(perm or {}); revisor.CACHE.clear()
def choques():
    def bajo(o, n):
        while o: 
            if o.name == n.name: return True
            o = o.parent
    L = lambda n: [o for o in bpy.data.objects if o.type == 'MESH' and bajo(o, n) and 'no' not in o]
    return revisor.revisa({k: p for k, p in ACT.items() if abs(p.n.location.y) < 40}, {k: L(n) for k, n in OTR.items() if abs(n.location.y) < 40}, PERM)
def px(p):
    from bpy_extras.object_utils import world_to_camera_view as f; bpy.context.view_layer.update(); q = f(bpy.context.scene, bpy.context.scene.camera, V(p)); return q.x * W, (1 - q.y) * H
# Cortes dentro de una toma: {toma: [(desde qué fracción, acercamiento, centro x, centro y)]}. La acción sigue corriendo; solo cambia el encuadre (se redibuja en 3D, no se amplía la imagen).
CORTES = {0: [(0, 1, .5, .5), (.40, 1.75, .50, .36), (.72, 1, .5, .5)], 1: [(0, 1, .5, .5), (.5, 1.5, .5, .50)], 3: [(0, 1, .5, .5), (.5, 1.45, .37, .48)], 4: [(0, 1, .58, .5), (.5, 1.25, .64, .48)], 5: [(0, 1, .55, .5), (.5, 1.7, .32, .42)],
          6: [(0, 1, .5, .5), (.58, 1.7, .5, .36)], 7: [(0, 1, .5, .5), (.55, 1.7, .42, .42)], 8: [(0, 1, .5, .5), (.52, 1.35, .45, .42)], 10: [(0, .84, .58, .5), (.60, 1.1, .52, .5)], 12: [(0, 1, .5, .5), (.42, 1.8, .52, .45)],
          13: [(0, 1, .5, .5), (.60, 1.6, .5, .40)], 14: [(0, 1, .5, .5), (.36, 1.45, .5, .50), (.70, 1, .5, .5)], 16: [(0, 1, .5, .5), (.5, 2.0, .5, .45)], 17: [(0, 1.15, .47, .5), (.40, 1.75, .47, .52)], 18: [(0, 1, .5, .5), (.42, 1.6, .42, .46)], 20: [(0, 1.75, .5, .34), (.48, 1, .5, .5)]}
KC = [0]   # número de corte de cámara que se está armando (una toma puede cambiar de escenario entre cortes)
ENC = (1., .5, .5); from comic3d import camara as camara_
def camara(s, pos, mira, lente=50, giro=0):
    c = camara_(s, pos, mira, lente * ENC[0], giro); c.data.shift_x = (ENC[1] - .5) * ENC[0] * W / H; c.data.shift_y = (.5 - ENC[2]) * ENC[0]; return c
def yz(y): return (y / H - ENC[2]) * ENC[0] * H + H / 2   # altura en píxeles del encuadre completo -> encuadre actual
def arma_toma(i, u, esc):
    """Construye la toma i con el encuadre que toca en u. Devuelve (función, clave del encuadre)."""
    global ENC
    vigila({})
    k = max(j for j, q in enumerate(CORTES.get(i, [(0, 1, .5, .5)])) if q[0] <= u + 1e-6); KC[0] = k; ENC = tuple(CORTES[i][k][1:]) if i in CORTES else (1., .5, .5); escena(W, H, esc); return TOMAS[i]()
def corte(i, u): return max(j for j, q in enumerate(CORTES.get(i, [(0, 1, .5, .5)])) if q[0] <= u + 1e-6)
def horizonte(): c = bpy.context.scene.camera; bpy.context.view_layer.update(); d = c.matrix_world.to_quaternion() @ V((0, 0, -1)); return int(px((c.location.x + d.x * 900, c.location.y + d.y * 900, 0))[1])
def cam2d(f, z=1., dx=0., dy=0., g=0., c=(540, 860)):
    if abs(z - 1) < 1e-4 and not dx and not dy and not g: return f
    for _ in range(60):   # el encuadre nunca se sale de la imagen (si no, se vería un reflejo de espejo en la orilla)
        M = cv2.getRotationMatrix2D(c, g, z); M[:, 2] += (dx, dy); q = np.float32([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]]) @ cv2.invertAffineTransform(M).T
        if q.min() >= -1 and q[:, 0].max() <= W + 1 and q[:, 1].max() <= H + 1: break
        z *= 1.012
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def temblor(t, k): return k * math.sin(t * 61) * math.cos(t * 23), k * math.sin(t * 47 + 1)
def letra(f, t, y, tam, col=BL, u=1., x=None):
    """Texto grande del dato: entra con un golpe de tamaño."""
    if u <= 0: return f
    z = 1 + .35 * (1 - ss(u)) ; im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[..., ::-1]); c = Image.new("RGBA", im.size); d = ImageDraw.Draw(c); ft = ImageFont.truetype(FA, int(tam * z)); w = d.textlength(t, font=ft); x0 = (x or W / 2) - w / 2; e = int(tam * .09)
    d.text((x0 + 4, y + 6), t, font=ft, fill=(196, 32, 40), stroke_width=e, stroke_fill=(12, 8, 14)); d.text((x0, y), t, font=ft, fill=col, stroke_width=max(2, e // 2), stroke_fill=(12, 8, 14))
    c = c.transform(c.size, Image.AFFINE, (1, .12, -.12 * (y + tam / 2), 0, 1, 0), Image.BICUBIC)
    if u < .5: c.putalpha(c.getchannel("A").point(lambda q: int(q * u * 2)))
    im.paste(c, (0, 0), c); return np.array(im)[..., ::-1].astype(np.float32)
def mar(f, y0, a, b):
    y0 = max(0, int(y0))
    if y0 < H: y = np.linspace(0, 1, H - y0)[:, None]; f[y0:] = (np.float32(a[::-1]) * (1 - y) + np.float32(b[::-1]) * y)[:, None]
    return f
def brillos(f, y0, n, s, col=(120, 160, 215), t=0.):
    r = np.random.default_rng(s)
    for _ in range(n):
        q = r.random() ** 1.6; y = int(y0 + 12 + q * (H - y0 - 20)); l = 18 + q * 150; x = r.integers(-40, W); v = r.uniform(.4, 1); fa = r.uniform(0, 6.3); l = int(l * (.65 + .35 * math.sin(t * 1.6 + fa))); x = int(x + 12 * v * math.sin(t * .8 + fa)); cv2.line(f, (x, y), (x + l, y), tuple(float(c) * (.5 + .5 * q) for c in col[::-1]), 2 + int(q * 3), cv2.LINE_AA)
    return f
def noche(y0, s): f = degradado(W, H, [(0, (5, 7, 24)), (max(.02, y0 / H * .6), (15, 21, 58)), (max(.03, y0 / H), (44, 58, 108)), (1, (44, 58, 108))]); return estrellas(f, 330, max(.05, min(.97, y0 / H * .97)), s)
MA, MB = (34, 50, 102), (8, 15, 42)
def reflejo(f, p, y0, k=.42, t=0.):
    y0 = int(y0); r = cv2.warpAffine(p, np.float32([[1, 0, 0], [0, -1, 2 * y0]]), (W, H)); r[:max(0, y0)] = 0; r = cv2.blur(r, (3, 41)); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = cv2.remap(r, x + (7 * np.sin(y / 9 + t * 3) * np.clip((y - y0) / 200, .2, 1.3)).astype(np.float32), y, cv2.INTER_LINEAR); a = r[..., 3:] / 255. * k; f[:] = f * (1 - a) + r[..., :3] * a; return f
def sombra(f, c, r, k=.5): s = np.zeros((H, W), np.float32); cv2.ellipse(s, (int(c[0]), int(c[1])), (int(r), int(r * .15)), 0, 0, 360, 1, -1); f *= (1 - k * cv2.GaussianBlur(s, (0, 0), 12))[..., None]; return f
def flota(f, p, A, t, wl, ca=MA, cb=MB, s=6, borde=5, tinte=None, ondas=True, cola=(120, 160, 215)):
    """p = figura; A = fila de la línea de agua: debajo solo hay reflejo."""
    A = int(A); q = p.copy(); y = np.arange(H)[:, None]; x = np.arange(W)[None]; m = np.clip((A + 7 * np.sin(x / 70 + t * 2) + 4 * np.sin(x / 27 - t * 3) - y) / 4 + .5, 0, 1); q[..., 3] = (q[..., 3] * m).astype(np.uint8); reflejo(f, p, A, .45, t); pegar(f, q, borde, tinte=tinte)
    X = np.where(p[max(0, A - 6):A + 6, :, 3].max(0) > 128)[0] if 0 < A < H else []
    if ondas and len(X):
        for k in range(3): e = ((t * .5 + k / 3) % 1); cv2.ellipse(f, (int((X[0] + X[-1]) / 2), A + 4), (int((X[-1] - X[0]) / 2 + 8 + 90 * e), int(18 + 24 * e)), 0, 0, 360, tuple(float(c) * (1 - e) + float(d) * e for c, d in zip((235, 205, 165), f[min(H - 1, A + 60), 20])), 4, cv2.LINE_AA)
    return f
def cel(rot=(52, 0, -32), e=3.0): luz(rot, e)
def tablas(n, x0, x1, y0, y1, z=0., cols=(("a8794e", "8f6442", "4e3630"), ("9c6e46", "835b3c", "4e3630")), a=.125):
    i = 0; x = x0
    while x < x1: J.bloque((x, (y0 + y1) / 2, z - .03), (a * .47, (y1 - y0) / 2, .03), tono(*cols[i % 3 == 0]), n, 0, bis=.004); x += a; i += 1
BLC, MAD, NEG, CAL = ("dcd8d0", "b5b5c2", "6d7290"), ("a8794e", "8a6040", "4e3630"), ("2f364e", "1d2136", "0f111d"), "ffcf7d"
JR = {"d-head-round": .25, "d-nose-scale-vert-incr": .35, "d-chin-width-decr": .3, "d-l-cheek-volume-decr": .5, "d-r-cheek-volume-decr": .5}
def J1(**k): return Persona(**{**dict(estilo="chef", chaleco=True, peso=-.35, rasgos=JR, edad=.12), **k})
RAS = [{"d-head-square": .8, "d-nose-scale-vert-incr": .6}, {"d-head-round": .7, "d-nose-width3-incr": .6}, {"d-head-rectangular": .7, "d-chin-height-incr": .5}, {"d-head-oval": .8, "d-nose-scale-horiz-incr": .5}, {"d-head-fat-incr": .5, "d-chin-width-incr": .5}, {"d-nose-hump-incr": .8, "d-l-cheek-bones-incr": .7, "d-r-cheek-bones-incr": .7}]
def extra(i, **k):
    r = random.Random(i * 7 + 3); mujer = i % 2 == 0; pel = r.choice([PELO, ("6a4a30", "4a3222", "2a1c16"), ("8a6a3c", "684c2c", "3a2a1c")]); piel = r.choice([PIEL, ("f6c6a4", "d99f7e", "9a6250"), ("e6aa84", "c5835f", "86503f")])
    c = [("6a4a62", "4a3048", "251828"), ("4f6a72", "36494f", "1b2629"), ("7a5a44", "573e30", "2c1f1a"), ("56607e", "3c435c", "1e2132")][i // 2 % 4] if mujer else [("3b435f", "282e45", "171a29"), ("4b4038", "332b28", "1c1719"), ("5a4a3a", "3f3329", "221b1a")][i // 2 % 3]
    return Persona(**{**dict(sexo="female" if mujer else "male", edad=r.choice([.1, .35, .6]), peso=r.choice([-.3, 0, .35]), saco=c, pan=c if mujer else r.choice([("39405a", "272c42", "161928"), ("3a3632", "272422", "131112")]), piel=piel, pelo=pel, estilo="vestido" if mujer else r.choice(["traje", "abrigo"]) if not k.get("chaleco") else "traje", falda=mujer, bigote=(not mujer) and [True, False, "b"][i % 3], gorro="dama" if mujer else ("bombin" if i % 4 == 1 else "gorra"), sombrero=[("7a4a6a", "573450", "2f1d33"), ("35566a", "263e50", "14212e"), ("8a5a34", "664126", "372318"), ("7c3a3e", "592a31", "30171f")][i // 2 % 4], rasgos=RAS[i % 6], det=0), **{**k, **(dict(abrigo=False) if "abrigo" not in k else {})}})
PALMA = .098
def agarre(L, C, d, th, r=.0):
    """Muñeca para que el centro del puño quede en C, con dedos hacia d y pulgar hacia th (r = separación extra de la palma)."""
    d, th = V(d).normalized(), V(th); th = (th - d * th.dot(d)).normalized(); q = 1 if L == "d" else -1; pal = d.cross(th) * q; return tuple(V(C) - d * PALMA - pal * (.022 + r)), (tuple(d), tuple(th))
def corre(p, t, v=2.6, amp=.34, fase=0., **k):
    a = t * v * 2 * math.pi + fase; s, c = math.sin(a), math.cos(a); zt = p.J["foot_l.head"].z; p.pose(**{**dict(pi=(-.10, -amp * s, zt + .22 * max(0, c)), pd=(.10, amp * s, zt + .22 * max(0, -c)), cad=(0, 0, -.06 + .035 * abs(c)), tr=(12, 0, 0), mi=(-.31, -.14 + .26 * s, 1.08 + .12 * s), md=(.31, -.14 - .26 * s, 1.08 - .12 * s), ci=(-.6, .8, -.3), cd=(.6, .8, -.3), pie=(-28 * max(0, c), -28 * max(0, -c)), puno=(.75, .75)), **k})
def vaso(n):
    solo([cap((0, 0, -.045), (0, 0, .055), .034, .04)[0]], tono("cfe6f2", "a8c6da", "7590ac"), .003, n); solo([cap((0, 0, -.043), (0, 0, .01), .036, .039)[0]], tono("d98a2b", "b2641f", "7c3f1c"), 0, n)
def sin_piernas(p, si=True):
    for q in p.partes:
        if q['t'][:3] in ('pan', 'fal', 'zap'):
            if si: q['o']['no'] = 1
            elif 'no' in q['o']: del q['o']['no']
def limpia(n=None):
    for o in list(bpy.data.objects):
        if o.parent is None and o.type == 'MESH': bpy.data.objects.remove(o)
# ---------- sets
def set_popa(tilt):
    """Barandal de estribor visto desde fuera; el casco queda abajo con el nombre del barco."""
    n = nodo((0, 0, 0), (0, tilt, 0)); neg, bl = tono(*NEG), tono("eee6d6", "b9bccb", "707794"); J.bloque((0, 1.2, -2.6), (9, 1.35, 2.55), neg, n, .012, bis=.02); J.bloque((0, -.12, -.075), (9, .05, .035), plano("dcae5a"), n, 0, bis=.004); tablas_x(n)
    for i in range(-8, 9): J.bloque((i * 1.05 + .5, .08, .52), (.022, .022, .53), bl, n, .005, bis=.006)
    for z, r in ((.28, .014), (.54, .014), (.8, .014)): solo([cap((-9, .08, z), (9, .08, z), r)[0]], bl, .004, n)
    solo([cap((-9, .08, 1.07), (9, .08, 1.07), .034)[0]], tono(*MAD), .005, n)
    for i in range(-7, 8):
        if i % 2: solo(eli((i * 1.2 + .3, -.155, -1.9), (.13, .02, .13)), plano("ffd58a"), .01, n)
    bpy.ops.object.text_add(location=(.62, -.165, -.98), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.data.body = "TITANIC"; o.data.size = .62; o.data.align_x = 'CENTER'; o.data.extrude = .01; o.data.space_character = 1.25; o.data.materials.append(plano("e8bd62")); o.parent = n
    limpia(); return n
def tablas_x(n):
    for i in range(16): J.bloque((0, -.08 + i * .13, -.02), (9, .061, .02), tono("a8794e", "8f6442", "4e3630"), n, 0, bis=.004)
def set_cabina():
    n = nodo(); bl, ma = tono("e6dfd0", "c0b9b4", "7f7c92"), tono(*MAD); J.bloque((0, 1.5, 2.4), (3, .05, 2.6), bl, n, .008); J.bloque((0, 0, 3.0), (3, 2, .05), bl, n, .008).visible_shadow = False; J.bloque((0, 1.44, .5), (3, .03, .04), ma, n, .005); J.bloque((-2.0, 0, 1.4), (.05, 2, 1.6), bl, n, .008)
    for i in range(9): J.bloque((-2.0 + i * .5, 1.44, 1.4), (.012, .02, 1.5), tono("cfc8bc", "aca6a6", "716f86"), n, 0)
    J.bloque((1.15, 1.05, .62), (.85, .42, .07), ma, n, .008); J.bloque((1.15, 1.0, .73), (.82, .4, .06), tono("f4f1ea", "cfd2df", "8d93b0"), n, .006, bis=.04); J.bloque((.45, .98, .81), (.17, .28, .06), tono("ffffff", "dcdfe9", "9aa0bb"), n, .006, bis=.05); J.bloque((1.4, .98, .78), (.6, .41, .05), tono("8a3b38", "672b30", "3a1a22"), n, .006, bis=.03)
    J.bloque((1.15, 1.05, 1.72), (.85, .42, .06), ma, n, .008); J.bloque((1.15, 1.0, 1.8), (.82, .4, .05), tono("f4f1ea", "cfd2df", "8d93b0"), n, .006, bis=.04)
    for x in (.32, 1.98): J.bloque((x, .64, 1.0), (.03, .03, 1.0), ma, n, .006)
    solo(eli((-.75, 1.44, 1.85), (.2, .03, .2)), tono("c99a4e", "9a7038", "5a3f26"), .008, n); solo(eli((-.75, 1.41, 1.85), (.155, .03, .155)), plano("0d1638"), .005, n); J.bloque((-.95, 1.2, 1.12), (.42, .24, .025), ma, n, .006); solo(eli((-.1, 1.3, 2.3), (.09, .09, .11)), plano("fff0c0"), .008, n); limpia(); return n
def set_panaderia():
    n = nodo(); az = [tono("eceae4", "c6c9d6", "878ca8"), tono("dcdcdc", "b8bccb", "7c819f")]
    J.bloque((0, 2.0, 1.4), (3, .05, 1.9), az[0], n, .0)
    for i in range(20): J.bloque((-2.9 + i * .3, 1.94, 1.4), (.006, .01, 1.9), az[1], n, 0); 
    for i in range(12): J.bloque((0, 1.94, .0 + i * .3), (3, .01, .006), az[1], n, 0)
    J.bloque((-1.05, 1.7, .95), (.62, .3, .95), tono("4a4f60", "33374a", "1a1c2b"), n, .012, bis=.03); J.bloque((-1.05, 1.39, 1.12), (.42, .03, .22), plano("ff9a3c"), n, .008); J.bloque((-1.05, 1.36, 1.12), (.42, .02, .015), tono(*NEG), n, 0); J.bloque((-1.05, 1.39, .5), (.42, .03, .22), tono("5b6176", "404559", "222536"), n, .008)
    for z in (1.35, 1.8): J.bloque((1.05, 1.75, z), (.75, .2, .025), tono(*MAD), n, .006); [pan((.5 + i * .27, 1.68, z + .1), n) for i in range(5)]
    m = nodo(); J.bloque((0, -.55, .86), (1.9, .32, .045), tono("c9a06a", "a57d50", "61463a"), m, .008); J.bloque((0, -.5, .4), (1.7, .22, .42), tono(*BLC), m, .008); [pan((x, -.62 + .1 * (i % 2), .98), m) for i, x in enumerate((-.95, -.68, .62, .9, 1.17))]; limpia(); return n, m
def pan(c, n): fundir([eli(c, (.12, .085, .07)), eli((c[0], c[1], c[2] + .05), (.085, .065, .045))], tono("d9964a", "b57134", "74452a"), vox=.012, suave=3, g=.005, padre=n)
def set_botes(bote=True, bx=1.45):
    """Corte de la cubierta: suelo a la izquierda, hueco, bote 10 colgado a la derecha."""
    n = nodo(); bl = tono(*BLC); tablas_c(n); J.bloque((-3.0, 1.5, -2.55), (3.35, 6, 2.45), tono(*NEG), n, .014); J.bloque((.36, 1.5, -.06), (.03, 6, .06), bl, n, .006)
    J.bloque((-2.9, 4.4, 1.3), (2.1, .1, 1.4), bl, n, .01)
    for x in (-3.6, -2.7, -1.8): J.bloque((x, 4.27, 1.5), (.27, .03, .36), plano(CAL), n, .008); J.bloque((x, 4.24, 1.5), (.012, .012, .36), tono(*MAD), n, 0)
    solo([cap((-2.6, 6.5, 0), (-2.8, 6.5, 7.5), 1.0)[0]], tono("d99a4e", "ad6d33", "643a2c"), .02, n)
    for y in (3.4,): fundir([tubo([(.15, y, 0), (.15, y, 1.55), (.42, y, 2.15), (.95, y, 2.42), (bx, y, 2.38)], [.06, .06, .055, .05, .045])], tono("eee6d6", "b9bccb", "707794"), vox=.02, suave=2, g=.008, padre=n)
    limpia(); return n
def tablas_c(n):
    for i in range(40): J.bloque((-2.9, -2.6 + i * .19, -.03), (3.24, .088, .03), tono("a8794e", "8f6442", "4e3630") if i % 3 else tono("9c6e46", "835b3c", "4e3630"), n, 0, bis=.004)
def lancha(n, L=2.6, B=.95, Hh=.66, bancas=()):
    for y in bancas: w = max(.05, 1 - (abs(y / L) + .04) ** 2.6) * B * .84; J.bloque((0, y, -.12), (w, .13, .022), tono('a87a4c', '7f5736', '4a3024'), n, .003, bis=.004)
    def sup(k, e=0., N=56, M=14):   # casco de tingladillo (tablas montadas una sobre otra, como los botes reales del Titanic)
        P, Q = [], []
        for j in range(M):
            sm = 1 if j < M / 2 else -1; c0 = len(P)
            for q in range(3):
                a = math.pi * (j + q / 2) / M; f = (q / 2 if sm > 0 else 1 - q / 2); kk = k + e * f
                for i in range(N + 1): u = -1 + 2 * i / N; w = max(.02, (1 - abs(u) ** 2.6)) * B * kk; P.append((-w * math.cos(a), u * L * (.98 if k < 1 else 1), -Hh * kk * math.sin(a) ** .8 * (1 - .45 * abs(u) ** 3) + .16 * u * u))
            Q += [(c0 + q * (N + 1) + i, c0 + (q + 1) * (N + 1) + i, c0 + (q + 1) * (N + 1) + i + 1, c0 + q * (N + 1) + i + 1) for q in range(2) for i in range(N)]
        return P, Q
    def pon(k, e, m, g): o = malla(*sup(k, e), m, g, n); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
    pon(1., .022, tono("f4efe2", "c3c6d4", "7f86a4"), .006); pon(.93, -.012, tono("b98a58", "946a44", "56403a"), 0)
    for s in (-1, 1): fundir([tubo([(s * max(.02, 1 - abs(u) ** 2.6) * B * 1.02, u * L, .16 * u * u + .01) for u in [-1 + i / 18 for i in range(37)]], [.034] * 37)], tono(*MAD), vox=.02, suave=1, g=.006, padre=n)
def partir(n):
    """Parte el barco entre la 3a y la 4a chimenea: devuelve (popa, proa) con el corte tapado."""
    bpy.context.view_layer.update(); A, B = nodo(), nodo(); dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.parent == n]:
        if max(o.dimensions) > 12 and sorted(o.dimensions)[1] < .1: bpy.data.objects.remove(o); continue   # la antena se revienta
        g = next((m.thickness for m in o.modifiers if m.type == 'SOLIDIFY'), 0)
        for h, sgn in ((A, 1), (B, -1)):
            me = o.data.copy(); me.transform(o.matrix_basis); b = bmesh.new(); b.from_mesh(me); r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(-.35, 0, 0), plane_no=(1, 0, .22), clear_outer=sgn > 0, clear_inner=sgn < 0)
            if not b.verts: b.free(); continue
            ed = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if len(ed) > 5 and len(b.verts) > 60 and o.dimensions.x > 3:
                k = len(me.materials); me.materials.append(plano("1a1016")); x = bmesh.ops.triangle_fill(b, edges=ed, use_beauty=True)
                for f_ in x["geom"]:
                    if isinstance(f_, bmesh.types.BMFace): f_.material_index = k
            b.to_mesh(me); b.free(); q = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(q); q.parent = h
            if g: m = q.modifiers.new("l", 'SOLIDIFY'); m.thickness = g * o.scale.x if o.scale.x < .9 else g; m.offset = 1; m.use_flip_normals = True; m.use_rim = False; m.material_offset = 1
        bpy.data.objects.remove(o)
    return A, B
def luces(k):
    m = next((m for m in bpy.data.materials if m.name == "pffd58a"), None)
    if m: e = next(x for x in m.node_tree.nodes if x.type == 'EMISSION'); a, b = lin(hx("ffd58a")), lin(hx("20263c")); e.inputs[0].default_value = (*[y + (x - y) * k for x, y in zip(a, b)], 1)
def tinte_noche(p, k=(1.0, .93, .86)): p = p.copy(); p[..., :3] = np.clip(p[..., :3] * np.float32(k), 0, 255); return p
def foto():
    p = os.path.join(AQUI, "refs_zh/joughin.jpg"); return cv2.imread(p)
def tarjeta(f, im, c, ancho, g, u):
    if u <= 0: return f
    h = int(ancho * im.shape[0] / im.shape[1]); im = cv2.resize(im, (ancho, h), interpolation=cv2.INTER_CUBIC); b = 26; q = np.full((h + 2 * b + 60, ancho + 2 * b, 4), (228, 240, 246, 255), np.uint8); q[b:b + h, b:b + ancho, :3] = im; z = .6 + .4 * ss(u); M = cv2.getRotationMatrix2D((q.shape[1] / 2, q.shape[0] / 2), g + 14 * (1 - ss(u)), z); M[:, 2] += (c[0] - q.shape[1] / 2, c[1] - q.shape[0] / 2)
    p = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_AREA); s = cv2.GaussianBlur(p[..., 3], (0, 0), 18)[..., None] / 255. * .55; f *= 1 - s; p[..., 3] = (p[..., 3] * min(1, u * 3)).astype(np.uint8); return pegar(f, p, 0)
# ---------- tomas: cada función arma la toma y devuelve cuadro(u, t, D)
def lo(pos, yaw, P): return tuple(Mx.Rotation(math.radians(-yaw), 3, 'Z') @ (V(P) - V(pos)))
def ld(yaw, d): return tuple(Mx.Rotation(math.radians(-yaw), 3, 'Z') @ V(d))
def parpadea(t, c=2.6, f=0.): return 1. if ((t + f) % c) < .11 else 0.
def liga(o, a, b): a, b = V(a), V(b); d = b - a; o.matrix_world = Mx.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Mx.Diagonal((1, 1, d.length, 1))
def cuerda(r=.012, pal=("d8c49a", "a8946e", "6a5c48")): n = nodo(); solo([cap((0, 0, 0), (0, 0, 1), r)[0]], tono(*pal), .0, n); limpia(); return n
GD = eval(os.environ.get('GD', '(.6, .8, .026)'))   # agarre del barandal: hacia dónde van los nudillos y separación
CZ = eval(os.environ.get('CZ', '(1.75, 1.7)'))   # altura de la cámara
def popa(modo):
    tilt = 20; n = set_popa(tilt); p = J1(); cel((52, 0, -62)); cer = modo == "chaleco"; sl = math.tan(math.radians(tilt)); co_ = math.cos(math.radians(tilt)); cin = cuerda(.0062, ("f3ead2", "d8c8a0", "94805f")) if cer else None
    camara(bpy.context.scene, (-2.35, -1.75, CZ[1]) if cer else (-3.0, -2.55, CZ[0]), (.02, -.2, 1.12) if cer else (.12, -.12, .78), 40 if cer else 37, 0); hz = horizonte(); fijo = ren(n); base = noche(min(1500, max(700, hz)), 2); vigila(dict(joughin=p), dict(barandal=n), {("joughin", "barandal"): .017})
    rail = lambda x: V((x, .08, 1.07 / co_ - x * sl)); yw = 180
    def cuadro(u, t, D):
        f = base.copy(); r = math.sin(t * 2.2); sr = K(u, (.03, 0.), (.11, 1.), (.34, 1.), (.52, 0.)) if modo == "gancho" else 0.; pat = math.sin(t * 15) * sr; ro = (.02 * sr, -.50 - .02 * sr, -.02); z0 = p.J["foot_l.head"].z
        kw = {}
        for L, x, th in (("i", .23, (-1, 0, 0)), ("d", -.23, (1, 0, 0))):
            q = rail(x); w, d_ = agarre(L, lo(ro, yw, q), ld(yw, (0, GD[0], GD[1])), ld(yw, (th[0], 0, -th[0] * sl)), GD[2]); kw["m" + L], kw["d" + L] = w, d_
        pies = {}
        for L, x in (("i", .13), ("d", -.13)):
            s_ = 1 if L == "i" else -1; a = V((x, -.155, -x * sl + z0 + .004)); b = V((x * .9, -.40 + .12 * pat * s_, -x * sl * .5 + z0 - .27 + .04 * pat * s_)); pies["p" + L] = lo(ro, yw, a + (b - a) * sr)
        cab = (-6 + 10 * sr, 0, K(u, (0, 54), (.1, 66), (1, 60)) + 3 * r) if not cer else (12, 0, 38 + 3 * r); puno = [.86, .86]; ex = {}
        if cer:   # se aprieta la cinta del chaleco con la mano que da a la cámara
            k = .5 + .5 * math.sin(t * 7); h = V((.255 + .02 * k, -.13 + .12 * k, 1.12)); g, d_ = agarre("d", h, (-.35, -1, .1), (0, .1, 1), 0.); q = K(u, (.1, 0.), (.3, 1.)); kw["md"] = tuple(V(kw["md"]) * (1 - q) + V(g) * q + V((.16, 0, .05)) * (4 * q * (1 - q))); kw["dd"] = d_ if q > .5 else kw["dd"]; kw["cd"] = (.6 - .25 * q, .5 + .5 * q, -.6 + .55 * q); puno[1] = .9 if q > .9 or q < .1 else .4
        p.pose(pos=ro, yaw=yw, cad=(0, .0, -.10 - .19 * sr + .008 * r), tr=(16 + 4 * sr, -5 * sr, 14), cab=cab, cejas=.75 + .35 * sr, boca=.15 + .75 * sr, ojos=(K(u, (0, .5), (.5, .2), (.8, .7)), -.35), parp=parpadea(t, 2.6, 1.2), puno=puno, pie=(12 * sr + 12 * pat, 12 * sr - 12 * pat), **{**dict(ci=(-.6, .5, -.6), cd=(.6, .5, -.6)), **kw, **pies})
        if cer:
            if u > .3: bpy.context.view_layer.update(); liga(cin, p.n.matrix_world @ V((.172, .0, 1.165)), p.n.matrix_world @ p.mano("d").translation)
            else: cin.location = (0, 90, 0)
        q = ren(p.n, *([cin] if cer else [])); pegar(f, fijo, 0); pegar(f, q, 5); z, dx, dy = 1.02, 0, 0
        if modo == "gancho": sube = K(u, (0, 1790), (.12, 1640), (1, 1330)); z = K(u, (0, 1.30), (.10, 1.06), (.2, 1.20), (.36, 1.20), (.55, 1.02), (1, 1.10)); dx, dy = temblor(t, 6 + 14 * ss(u, .02, .08) * (1 - ss(u, .14, .34)))
        elif modo == "hunde": sube = K(u, (0, 1560), (.5, 1110), (.82, 860), (1, 815)); dx, dy = temblor(t, 7 * (1 - ss(u, .5, .8))); z = 1.06
        elif modo == "loop": sube = 1790; z = K(u, (0, 1.0), (1, 1.30)); dx, dy = temblor(t, 5)
        else: sube = 1860; z = K(u, (0, 1.02), (1, 1.12)); dx, dy = temblor(t, 3)
        sube = yz(sube)
        if sube < 1850:
            g = f.copy(); mar(g, sube - 10, (38, 58, 116), MB); m = np.clip((np.arange(H)[:, None] - sube - 13 * np.sin(np.arange(W)[None] / 60 + t * 4) - 7 * np.sin(np.arange(W)[None] / 23 - t * 5)) / 4, 0, 1)[..., None].astype(np.float32); f = f * (1 - m * .9) + g * m * .9; brillos(f, sube + 30, 40, 5, (170, 205, 245), t)
            xs = np.arange(0, W + 10, 10); ys = sube + 13 * np.sin(xs / 60 + t * 4) + 7 * np.sin(xs / 23 - t * 5); cv2.polylines(f, [np.int32(np.c_[xs, ys])], False, (245, 225, 195), 7, cv2.LINE_AA)
        f = cam2d(f, z, dx, dy, c=(540, 760)); vineta(f, .4)
        if modo == "gancho": f = letra(f, "TITANIC · 1912", 130, 88, AM, u * 9)
        if modo == "hunde": f = letra(f, "2:20 A. M.", 130, 110, AM, u * 6)
        return f
    return cuadro
def labio(p):
    """Punto donde el vaso toca la boca, siguiendo la cabeza."""
    h = p.bvc.ray_cast(V((0, -1, p.zb)), V((0, 1, 0)))[0]; return p.M["head"] @ V((0, h.y, p.zb))
def cabina(modo):
    n = set_cabina(); p = J1(chaleco=False); g = nodo(); vaso(g); b = nodo(); solo([cap((0, 0, -.1), (0, 0, .06), .042)[0], cap((0, 0, .06), (0, 0, .11), .04, .016)[0], cap((0, 0, .11), (0, 0, .17), .016)[0]], tono("5b7a3a", "3f5a2c", "22341f"), .004, b); solo([cap((0, 0, -.07), (0, 0, .02), .0435)[0]], tono("e9d9b4", "c9b081", "866f58"), 0, b); limpia(); cel((48, 0, -38)); cer = modo == "cerca"
    camara(bpy.context.scene, (.1, -2.35, 1.58) if cer else (.15, -3.9, 1.35), (0, 0, 1.5) if cer else (.1, 0, 1.15), 42 if cer else 39, 4); fijo = ren(n); Z = .16; yag = px((0, 0, Z))[1]; vigila(dict(joughin=p), dict(vaso=g, cuarto=n, **({} if cer else dict(botella=b))), {("joughin", "vaso"): .02, ("joughin", "botella"): .02, ("vaso", "cuarto"): 1})
    def bebe(L, q, base, inc):
        """Lleva el vaso de 'base' a la boca (q 0-1) e inclinado 'inc' grados; devuelve la mano."""
        a = math.radians(inc); u_ = V((0, math.sin(a), math.cos(a))); w_ = V((0, math.cos(a), -math.sin(a))); C = V(base) * (1 - q) + (labio(p) + V((0, -.006, 0)) - u_ * .055 - w_ * .040) * q; q_ = 1 if L == "d" else -1; m, d_ = agarre(L, C, (-.3 * q_, -1, 0), tuple(u_), .029); return C, a, m, d_
    def cuadro(u, t, D):
        f = np.full((H, W, 3), (70, 62, 60), np.float32); pr = parpadea(t, 2.3)
        if cer:
            k = K(u, (0, 0.), (.3, 1.), (.62, 1.), (.85, 0.)); c_ = dict(yaw=6, cab=(-13 * k, 0, 4 * (1 - k)), cejas=.25 + .3 * k, parp=max(pr, .55 * k), ojos=(.5 * (1 - k), 0), boca=.12 * k); p.pose(**c_); C, a, m, d_ = bebe("d", k, (.20, -.36, 1.17), 52 * k); p.pose(md=m, dd=d_, cd=(.8, .15, -.55), puno=(.35, .62), **c_); g.matrix_world = p.n.matrix_world @ Mx.Translation(C) @ Mx.Rotation(-a, 4, 'X'); b.location = (9, 90, 9)
        else:
            k = K(u, (0, 0.), (.22, 1.), (.5, 1.), (.6, 0.)); q = K(u, (.62, 0.), (.76, 1.), (.95, 1.)); c_ = dict(yaw=4, cab=(10 * k * (1 - q) - 13 * q, 0, -6 * k), ojos=(0, -.7 * k), cejas=.35, parp=max(pr, .5 * q), boca=.12 * q); p.pose(**c_); C, a, m, d_ = bebe("i", q, (-.12, -.40, 1.13), 52 * q); ph = math.radians(112 * k); ub = V((-math.sin(ph), 0, math.cos(ph))); B1 = V((.24, -.36, 1.08)); B2 = C + V((.012, 0, .115)) - ub * .17; Cb = B1 * (1 - k) + B2 * k + V((.06, 0, .07)) * (4 * k * (1 - k)); m2, d2 = agarre("d", Cb, (0, -1, 0), tuple(ub), .036)
            p.pose(mi=m, di=d_, md=m2, dd=d2, ci=(-.8, .15, -.55), cd=(.9, .2, -.3), puno=(.62, .6), **c_); g.matrix_world = p.n.matrix_world @ Mx.Translation(C) @ Mx.Rotation(-a, 4, 'X'); b.matrix_world = p.n.matrix_world @ Mx.Translation(Cb) @ Mx.Rotation(-ph, 4, 'Y')
        q_ = ren(p.n, g, b); pegar(f, fijo, 0)
        if not cer:
            y0 = int(px((0, 1.45, Z))[1]); a = f.copy(); pegar(a, q_, 5); f2 = a.copy(); mar(f2, y0, (74, 120, 156), (28, 62, 100)); m = np.clip((np.arange(H)[:, None] - y0) / 4., 0, 1)[..., None] * .8; rf = (f * (1 - m) + f2 * m).astype(np.float32); reflejo(rf, q_, yag, .3, t); brillos(rf, y0 + 10, 60, 8, (190, 225, 245), t); cu = q_.copy(); cu[int(yag):, :, 3] = 0; pegar(rf, cu, 5); f = rf
            for x in (-.12, .12): X, Y = px((x, 0, Z)); e = (t * .7 + (x > 0) * .4) % 1; cv2.ellipse(f, (int(X), int(Y)), (int(60 + 60 * e), int(13 + 12 * e)), 0, 0, 360, (235, 220, 200), 3, cv2.LINE_AA)
            if .2 < u < .5: X, Y = px(p.n.matrix_world @ (C + V((.012, 0, .10)))); X2, Y2 = px(p.n.matrix_world @ (C + V((.0, 0, .0)))); cv2.line(f, (int(X), int(Y)), (int(X2), int(Y2)), (60, 140, 225), 9, cv2.LINE_AA)
        else: pegar(f, q_, 5)
        f *= np.float32((.88, .95, 1.0)); f = cam2d(f, K(u, (0, 1.05), (1, 1.16 if cer else 1.12)), g=3 + 1.2 * math.sin(t * 1.1)); vineta(f, .5)
        return letra(f, "¿BORRACHO?", 130, 120, AM, (u - .12) * 7) if cer else letra(f, "MEDIO VASO DE LICOR", 130, 96, AM, (u - .5) * 6)
    return cuadro
def presenta():
    n, m = set_panaderia(); p = J1(chaleco=False, mandil=True); c = nodo(); fundir([eli((0, 0, 0), (.15, .11, .055))], tono("f3dcae", "d2b482", "94785a"), vox=.012, g=.005, padre=c); limpia(); cel((50, 0, -30)); camara(bpy.context.scene, (0, -3.7, 1.55), (.0, 0, 1.33), 40, 0); A = ren(n); im = foto(); vigila(dict(joughin=p), dict(mesa=m, masa=c, cocina=n), {("joughin", "masa"): .035, ("masa", "mesa"): 1})
    def cuadro(u, t, D):
        f = np.full((H, W, 3), 200, np.float32); a = math.sin(t * 7); X = .40; c.location = (X, -.52, .945); c.scale = (1 + .10 * a, 1 + .05 * a, 1 - .14 * a); top = .945 + .055 * (1 - .14 * a); o = (X, .10, 0); kw = {}
        for L, s_ in (("i", -1), ("d", 1)): w, d_ = agarre(L, (s_ * .075, -.62 + .02 * a, top - .006 + .008), (-.18 * s_, -1, -.42), (-s_, 0, 0), -.004); kw["m" + L], kw["d" + L] = w, d_
        p.pose(pos=o, tr=(20 + 4 * a, 0, 0), cab=(K(u, (.3, 6), (.45, -14)), 0, K(u, (.3, 0), (.45, -14))), cejas=.1, ojos=(0, K(u, (.3, -.9), (.45, 0))), parp=parpadea(t, 2.1), puno=(.12, .12), ci=(-.8, .4, -.2), cd=(.8, .4, -.2), **kw)
        pegar(f, A, 0); f = cv2.GaussianBlur(f, (0, 0), 2.5); pegar(f, ren(p.n, c, m), 4); f = cam2d(f, K(u, (0, 1.12), (1, 1.02))); vineta(f, .4)
        f = tarjeta(f, im, (300, 720), 360, 6, (u - .08) * 6); f = letra(f, "FOTO REAL", 975, 60, BL, (u - .18) * 7, 300); return letra(letra(f, "CHARLES JOUGHIN", 120, 104, AM, (u - .1) * 7), "33 AÑOS", 250, 78, BL, (u - .3) * 7)
    return cuadro
def charola():
    n = nodo(); m = tono("b9793f", "935a2c", "54301f"); J.bloque((0, 0, 0), (.27, .19, .010), m, n, .004)
    for a in (-1, 1): J.bloque((0, a * .182, .022), (.27, .009, .014), m, n, .003); J.bloque((a * .262, 0, .022), (.009, .175, .014), m, n, .003)
    for x, y in ((-.13, -.075), (.13, -.075), (-.13, .085), (.13, .085)): fundir([eli((x, y, .062), (.108, .068, .052)), eli((x, y, .088), (.075, .05, .036))], tono("d9964a", "b57134", "74452a"), vox=.012, suave=3, g=.004, padre=n)
    return n
def panaderos():
    n = nodo(); bl = tono(*BLC); tablas(n, -2.4, 2.4, -3, 14); J.bloque((-1.75, 6, 1.4), (.08, 9, 1.5), bl, n, .008); J.bloque((1.75, 6, 1.4), (.08, 9, 1.5), bl, n, .008); J.bloque((0, 15, 1.4), (2, .1, 1.5), bl, n, .008); J.bloque((0, 6, 2.85), (1.9, 9, .05), bl, n, .008).visible_shadow = False
    for i in range(9): solo(eli((0, -1 + i * 1.7, 2.72), (.12, .12, .07)), plano("fff0c0"), .008, n); [J.bloque((s * 1.66, .6 + i * 1.7, 1.05), (.02, .4, 1.02), tono(*MAD), n, .008) for s in (-1, 1)]
    P = [Persona(estilo="chef", mandil=True, gorro="chef", bigote=[True, "b", False, True, "b"][i], edad=[.45, .15, .6, .3, .1][i], peso=[.4, -.3, .2, -.2, .3][i], rasgos=RAS[i], pelo=[PELO, ("6a4a30", "4a3222", "2a1c16"), ("9a7440", "71532f", "3d2c1e")][i % 3], piel=[PIEL, ("f6c6a4", "d99f7e", "9a6250")][i % 2], det=1 if i < 2 else 0) for i in range(5)]; B = [charola() for _ in P]
    limpia(); cel((45, 0, -25)); camara(bpy.context.scene, (.35, -3.6, 1.45), (0, 0, 1.22), 34, -4); fijo = ren(n); vigila({f"panadero{i}": p for i, p in enumerate(P)}, {"pasillo": n, **{f"charola{i}": b for i, b in enumerate(B)}}, {(f"panadero{i}", f"charola{i}"): .02 for i in range(5)})
    PERM.update({(f'panadero{i}', f'charola{i}'): .026 for i in range(5)})
    def cuadro(u, t, D):
        f = np.full((H, W, 3), 90, np.float32); pegar(f, fijo, 0); v = []
        for i in range(5):
            y = 1.9 + i * 1.75 - t * 1.75
            if y <= -2.3: B[i].location = P[i].n.location = (9, 90, 0); continue
            x = .5 * (-1) ** i; cl = ('caminar1', 'caminar2', 'caminar3')[i % 3]; Q_ = MR.cuerpo(P[i], cl, t, i * .23, 1.75 / MR.vel(cl, P[i])); a = t * 4 + i; C = V((Q_['cad'][0], -.515, 1.10 + .5 * Q_['cad'][2])); kw = {}
            for L, s_ in (("i", -1), ("d", 1)): w, d_ = agarre(L, C + V((s_ * .20, .03, -.012)), (0, -1, 0), (s_, 0, 0), -.004); kw["m" + L], kw["d" + L] = w, d_
            P[i].pose(**{**Q_, **dict(pos=(x, y, 0), cad=(Q_['cad'][0], .0, Q_['cad'][2]), tr=(Q_['tr'][0] * .15 - 3, Q_['tr'][1] * .4, 0), cejas=.5, cab=(3, 0, 5 * math.sin(a / 2)), parp=parpadea(t, 2.7, i), ci=(-.5, .7, -.7), cd=(.5, .7, -.7), puno=(.18, .18)), **kw}); B[i].location = V((x, y, 0)) + C; v += [P[i].n, B[i]]
        pegar(f, ren(*v), 4); f = cam2d(f, 1.05 + .05 * u, 0, 6 * math.sin(t * 9), g=1.5); vineta(f, .4); return letra(f, "13 PANADEROS", 130, 116, AM, (u - .3) * 7)
    return cuadro
def botes(modo):
    n = set_botes(); s = bpy.context.scene; LX, LY, LZ = 1.52, 1.15, .28; L = nodo((LX, LY, LZ)); lancha(L); limpia(); p = J1(); cel((50, 0, -35)); G = []; va = modo == "vacio"
    if not va:
        for i, (x, y, k) in enumerate(((-.33, .98, 0), (.33, 1.12, 3), (-.31, 1.95, 4), (.31, 2.1, 6), (0, 2.75, 5))): e = extra(k, chaleco=True); e.off = (x, y); G.append(e)
    AS = .09; DM = [extra(k, chaleco=False) for k in ((2, 6) if modo in ("avienta", "sin_el") else ())]; of = extra(1, chaleco=False, gorro="gorra", saco=("2f3a5e", "20284a", "111630"), bigote=True, estilo="traje") if modo == "avienta" else None; C2 = [cuerda(.016), cuerda(.016)]
    cl = (.15, -4.8, 1.75) if not va else (-1.0, -4.7, 1.7); camara(s, cl, (.50, 0, 1.14) if not va else (.0, 0, 1.12), 33 if not va else 36, -2); hz = horizonte(); fijo = ren(n); base = mar(noche(hz, 4), hz, MA, MB)
    vigila({"joughin": p, **{f"pasajero{i}": e for i, e in enumerate(G)}, **{f"dama{i}": e for i, e in enumerate(DM)}, **({"oficial": of} if of else {})}, {"cubierta": n, **({} if va else {"bote": L})}, {("joughin", "dama0"): .02, ("joughin", "dama1"): .02, ("oficial", "dama0"): .02, ("oficial", "dama1"): .02})
    zt = p.J["foot_l.head"].z
    def sienta(e, x, y, dz, t, f=0., **k): e.pose(**{**dict(pos=(x, y, -.13 + dz), cad=(0, .05, -.50), pi=(-.07, -.34, zt), pd=(.07, -.34, zt), ri=(-.2, -1, .5), rd=(.2, -1, .5), mi=(-.15, -.36, .73), md=(.15, -.36, .73), cab=(0, 0, 10 * math.sin(t * .8 + f)), cejas=.9, parp=parpadea(t, 2.9, f)), **k})
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, hz, 50, 3, t=t); pr = parpadea(t, 2.4); baja = 0; vis = [p.n]
        if modo == "avienta":
            T = D / 2; j = min(1, int(t / T)); c = (t - j * T) / T; m, o_ = DM[j], DM[1 - j]; k = ss(c, .16, .36); v = max(0., min(1., (c - .36) / .30)); X0 = -.60; zl = .47 * k; mx = .02 + .20 * k
            mz = .008 + zl + 2.0 * v * (1 - v) * .55 - .60 * v ** 3; mx = mx + (LX + (-.27 if j else .28) - .22) * v; rl = 10 * k + 10 * math.sin(v * math.pi); su = math.sin(t * 13)
            XL = LX + (-.27 if j else .28); yl = .10 + AS * ss(v, .1, .9)
            if v < 1: w_ = t * 15; hv = math.sin(v * math.pi); m.pose(pos=(mx, yl, mz), rot=(0, rl + 8 * hv, 8 + 10 * hv), tr=(6 * k + 12 * hv, 5 * math.sin(w_ * .5) * k, 8 * math.sin(w_ * .5) * k), mi=(-.36 - .08 * math.cos(w_) * k, -.32 - .06 * math.sin(w_), 1.49 + .13 * math.sin(w_) * k), md=(.38 + .08 * math.sin(w_ + 1) * k, -.30 - .06 * math.cos(w_), 1.50 - .13 * math.sin(w_ + .6) * k), ci=(-.7, .3, -.6), cd=(.7, .3, -.6), puno=(.12, .12), pi=(-.09, -.05 * k + .16 * math.sin(w_) * k, zt + (.05 + .08 * max(0, math.cos(w_))) * k), pd=(.09, .05 * k - .16 * math.sin(w_) * k, zt + (.05 + .08 * max(0, -math.cos(w_))) * k), pie=(25 * k, 25 * k), cejas=1.1, boca=.55 + .5 * k, cab=(-8 - 6 * hv, 0, -14))
            else: q = ss(c, .66, .80); m.pose(pos=(XL, yl, -.13 - .02 * math.exp(-9 * (c - .66)) * math.sin(50 * (c - .66))), cad=(0, .05 * q, -.50 * q), pi=(-.07, -.34 * q, zt), pd=(.07, -.34 * q, zt), ri=(-.2, -1, .5), rd=(.2, -1, .5), mi=(-.34 + .19 * q, -.36, 1.5 - .77 * q), md=(.34 - .19 * q, -.36, 1.5 - .77 * q), cejas=1, boca=.3)
            baja = -.05 * math.exp(-7 * max(0, c - .66)) * (c > .66)
            if j == 1: sienta(o_, LX + .28, .10 + AS, baja, t)
            else: o_.n.location = (0, 90, 0)
            # manos en la cintura de ella hasta que la suelta
            hx, hz_ = (mx - .135, 1.10 + zl) if v <= 0 else (.10 + .05 * ss(c, .36, .5), 1.57); yw = 90; o = (X0 + .06 * k, .10, 0); kw = {}
            for S, s_ in (("i", -1), ("d", 1)):
                yy = .10 + s_ * (.085 if v <= 0 else .14); w, d_ = agarre(S, lo(o, yw, (hx + .05, yy + s_ * .045, hz_)), ld(yw, (1, 0, .1)), ld(yw, (0, -.2 * s_, 1)), .0); kw["m" + S], kw["d" + S] = w, d_
            p.pose(pos=o, yaw=yw, cad=(0, 0, -.05 * (1 - k)), tr=(9 + 5 * v, 0, 0), pi=(-.11, -.12, zt), pd=(.11, .22, zt), cejas=.15, boca=.35 * k, cab=(-6 - 8 * k, 0, -14), puno=(.12, .12), parp=pr, ci=(-.7, .4, -.6), cd=(.7, .4, -.6), **kw)
            of.pose(pos=(-.62, 1.35, 0), yaw=55, mi=(-.30, -.42, 1.50 + .04 * math.sin(t * 8)), di=((.1, -1, .4), (.6, 0, .6)), md=(.27, -.1, .93), cejas=.6, boca=.3 + .3 * abs(su), puno=(.15, .5), parp=pr); vis += [m.n, of.n] + ([o_.n] if o_.n.location.y < 50 else [])
        elif modo == "sin_el":
            baja = -2.6 * ss(u, .3, 1.15); sienta(DM[0], LX + .28, .10 + AS, baja, t); sienta(DM[1], LX - .27, .10 + AS, baja, t, 2); vis += [DM[0].n, DM[1].n]; h = K(u, (.45, 0.), (.6, 1.), (.82, 1.), (.95, 0.)); p.pose(pos=(-.28, .0, 0), yaw=55, cab=(K(u, (.2, 2), (.8, 22)), 0, 6), ojos=(0, -.7), cejas=K(u, (.3, .2), (.6, .9)), mi=tuple(V((-.28, -.05, .90)) * (1 - h) + V((-.50, -.22, 1.62 + .03 * math.sin(t * 9))) * h), di=((-.1, -.35, 1), (1, .2, 0)) if h > .5 else None, puno=(.12, .35), parp=pr)
        else:
            x = K(u, (0, -1.55), (.45, -.62))
            if u < .45: MR.aplica(p, 'correr2', t, .0, (.93 / (.45 * D)) / MR.vel('correr2', p) * 1.0, pos=(x, 0, 0), yaw=88, cejas=.7, boca=.3)
            else:
                yw = K(u, (.45, 88), (.6, 42), (.8, 12)); h = K(u, (.55, 0.), (.72, 1.)); c_ = dict(pos=(x, 0, 0), yaw=yw, cab=(4 * h, 0, K(u, (.5, 0), (.62, 26), (.8, -8))), cejas=1, boca=.35 + .15 * math.sin(t * 5), parp=pr); p.pose(**c_); kw = {}
                for S, s_ in (("i", -1), ("d", 1)): Hc = p.M["head"] @ V((s_ * .098, .005, 1.665)); w, d_ = agarre(S, Hc, (-.25 * s_, .12, 1), (0, 1, -.1), .004); r0 = V((s_ * .28, -.05, .90)); kw["m" + S] = tuple(r0 * (1 - h) + V(w) * h + V((s_ * .10, -.22, 0)) * (4 * h * (1 - h))); kw["d" + S] = d_ if h > .55 else None
                p.pose(puno=(.14, .14), ci=(-1, -.1, -.1), cd=(1, -.1, -.1), **kw, **c_)
        for i, e in enumerate(G): sienta(e, LX + e.off[0], e.off[1], baja, t, i * 1.7, **(dict(cab=(-14, 0, -24)) if modo == "sin_el" else {}))
        L.location.z = LZ + baja - (0 if not va else 90); vis += [e.n for e in G] + ([] if va else [L]); zr = LZ + baja + .12
        for q_, (y, z2) in zip(C2, ((LY - 2.35, 6.5), (3.4, 2.37))): liga(q_, (LX if not va else 1.42, y, zr if not va else .6 + .05 * math.sin(t * 2)), (1.42, y, z2)); vis += [q_] if y > 0 else []   # la cuerda de adelante queda fuera de cuadro
        pegar(f, fijo, 0); pegar(f, ren(*vis), 4)
        if modo == "avienta": f = cam2d(f, 1.04 + .05 * u, *temblor(t, 3)); vineta(f, .4); f = letra(f, "¡LAS AVENTARON!", 130, 110, AM, (u - .45) * 8)
        elif modo == "sin_el": f = cam2d(f, K(u, (0, 1.02), (1, 1.2)), c=(400, 760)); vineta(f, .4); f = letra(f, "BOTE 10", 130, 116, AM, (u - .05) * 8); f = letra(f, "SIN ÉL", 265, 92, RO, (u - .62) * 8)
        else: f = cam2d(f, K(u, (0, 1.12), (1, 1.0))); vineta(f, .45); f = letra(f, "0 BOTES", 130, 140, RO, (u - .5) * 8)
        return f
    return cuadro
def sillas():
    n = nodo(); bl, ma = tono(*BLC), tono(*MAD); tablas(n, -2.3, 1.9, -5, 20); J.bloque((-2.2, 6, 1.35), (.08, 14, 1.4), bl, n, .008); J.bloque((0, 6, 2.86), (2.3, 14, .05), bl, n, .008)
    for i in range(12): J.bloque((0, -2 + i * 1.5, 2.76), (2.2, .05, .07), bl, n, .008)
    J.bloque((1.75, 6, .42), (.06, 14, .42), bl, n, .008); J.bloque((1.72, 6, .86), (.1, 14, .03), ma, n, .008); J.bloque((1.75, 6, 2.6), (.06, 14, .25), bl, n, .008)
    for i in range(10): J.bloque((1.75, -2.6 + i * 1.9, 1.6), (.07, .12, .8), bl, n, .008); solo(eli((-.2, .1 + i * 1.9, 2.66), (.1, .1, .06)), plano("fff0c0"), .008, n)
    for i in range(8): y = -.8 + i * 1.9; J.bloque((-2.1, y, 1.55), (.03, .42, .48), ma, n, .008); J.bloque((-2.075, y, 1.55), (.02, .36, .42), plano(CAL), n, .006)
    for y in (2.4, 3.8, 5.2): c = nodo((-1.5, y, .3), (0, 0, 90), n); J.silla(c)
    p = J1(); c = nodo(); J.silla(c); limpia(); cel((50, 0, -40), 3.2); camara(bpy.context.scene, (-.9, -4.4, 1.5), (.30, 0, 1.3), 41, 3); so = next(o for o in bpy.data.objects if o.type == 'LIGHT'); so.data.use_shadow = False; fijo = ren(n); so.data.use_shadow = True; hz = horizonte(); base = mar(noche(hz, 1), hz, MA, MB); vigila(dict(joughin=p), dict(silla=c, cubierta=n), {("joughin", "silla"): .045}); zt = p.J["foot_l.head"].z; Y = .25
    def cuadro(u, t, D):
        T = 1.35; i = int(t / T); c_ = (t % T) / T; f = base.copy(); brillos(f, hz, 50, 1, t=t); pegar(f, fijo, 0, tinte=(.9, .93, 1.0)); o = (-.30 + .10 * ss(c_, .3, .5) * (1 - ss(c_, .75, 1)), Y, 0); yw = 90
        z = K(c_, (0, 1.05), (.28, 1.52), (.36, 1.52), (.48, 1.50)); fy = K(c_, (0, -.96), (.28, -.95), (.36, -.95), (.48, -1.03)); an = K(c_, (0, -10), (.28, 6), (.48, 2)); v = max(0., (c_ - .48) / .52)
        Mc = Mx.Translation((0, fy, z)) @ Mx.Rotation(math.radians(an), 4, 'X') @ Mx.Rotation(math.pi, 4, 'Z'); kw = {}
        for L, s_ in (("i", -1), ("d", 1)):
            G = Mc @ V((-s_ * .25, -.36, 0)); d_ = (Mc.to_3x3() @ V((0, 1, 0))); th = (Mc.to_3x3() @ V((0, 0, 1))); w, dd_ = agarre(L, G, tuple(d_), tuple(th), .010); q = ss(c_, .5, .72) * (1 - ss(c_, .80, 1)); kw["m" + L] = tuple(V(w) * (1 - q) + V((s_ * .30, -.36, 1.12)) * q); kw["d" + L] = dd_
        p.pose(pos=o, yaw=yw, tr=(K(c_, (0, 25), (.28, 3), (.48, 20), (1, 25)), 0, 0), pi=(-.12, -.24, zt), pd=(.12, .20, zt), pie=(0, -10), cejas=-.25, boca=.25 + .35 * (.3 < c_ < .6), cab=(-4, 0, -10), puno=(.75, .75) if v <= 0 else (.25, .25), ci=(-.8, .5, -.4), cd=(.8, .5, -.4), parp=parpadea(t), **kw)
        bpy.context.view_layer.update(); M = p.n.matrix_world.copy()
        if v <= 0: c.matrix_world = M @ Mc
        else: x = o[0] + 1.0 + 3.6 * v; c.matrix_world = Mx.Translation((x, Y, 1.50 + .55 * v - 3.0 * v * v)) @ Mx.Rotation(math.radians(90), 4, 'Z') @ Mx.Rotation(math.radians(2 - 200 * max(0, v - .42)), 4, 'X') @ Mx.Rotation(math.pi, 4, 'Z')
        q = ren(p.n, c) if v < .24 else ren(p.n); sombra(f, px((o[0], Y, 0)), 190)
        if v >= .24:   # ya pasó la ventana: va detrás de las columnas
            fd = f.copy(); a_ = base.copy(); brillos(a_, hz, 50, 1, t=t); pegar(a_, ren(c), 3); al = fijo[..., 3:] / 255. * 1.; f = f if REV else a_ * (1 - al) + fd * al
        pegar(f, q, 5); f = cam2d(f, 1.03 + .06 * u, *temblor(t, 3 * (v > 0) * (1 - min(1, v * 3)))); vineta(f, .4)
        nu = max(1, min(50, int(50 * min(1, max(0, (u - .28) / .55)) ** 1.3))); return letra(f, f"{nu} SILLA" + "S" * (nu > 1), 130, 130, AM, (u - .28) * 8)
    return cuadro
def caen():
    n = nodo(); neg, bl = tono(*NEG), tono(*BLC); J.bloque((-3.3, 40, 1.0), (1.6, 48, 3.1), neg, n, .014); J.bloque((-3.25, 40, 5.4), (1.6, 48, 1.4), bl, n, .014); J.bloque((-1.68, 40, 4.08), (.03, 48, .05), plano("dcae5a"), n, 0)
    for i in range(45): J.bloque((-1.64, -3 + i * 1.1, 5.35), (.03, .36, .42), plano(CAL), n, .01)
    for i in range(60):
        for z in (2.9, 1.9): solo(eli((-1.7, -3 + i * .9, z), (.03, .13, .13)), plano("ffd58a"), .01, n)
    Z = [(-.55, -2.3, 30, -.5), (.95, -1.5, 200, -.15), (-.45, .1, 120, .2), (1.35, 1.0, 310, .55), (-.2, 2.3, 75, .9), (1.6, 3.2, 160, 1.25)]
    C = [nodo() for _ in Z]; [J.silla(c) for c in C]; limpia(); cel((50, 0, -40), 3.2); camara(bpy.context.scene, (.55, -6.5, 1.5), (-.1, 0, 2.0), 32, 0); hz = horizonte(); fijo = ren(n); base = mar(noche(hz, 9), hz, MA, MB); vigila({}, {})
    def cuadro(u, t, D):
        f = base.copy(); wl = px((0, 4, 0))[1]; fj = fijo.copy(); fj[int(wl):, :, 3] = 0; reflejo(f, fijo, wl, .3, t); pegar(f, fj, 0); brillos(f, hz, 90, 4, t=t); A = []; Bf = []
        for c, (x, y, g, t0) in zip(C, Z):
            d = t - t0; h = 5.2 - 4.9 * d * d
            if d < 0: c.location = (0, 90, 0); continue
            if h > 0: c.location = (max(x, -.55), y, h); giro(c, (g + 210 * d, 40 * d, g)); A.append(c)
            else: e = d - (5.2 / 4.9) ** .5; c.location = (x, y, -.02 + .06 * math.sin(3 * t + g)); giro(c, (6 * math.sin(2 * t + g), 8 * math.sin(1.7 * t), g + 9 * t)); Bf.append((c, e, x, y))
        for c, e, x, y in sorted(Bf, key=lambda b: -b[3]):
            X, Y = px((x, y, 0)); esc = 5.5 / (y + 6.5); q = ren(c); q[int(Y + 40 * esc):, :, 3] = 0; pegar(f, q, 3)
            for k in range(3):
                w = (e * .8 + k * .3) % 1; cv2.ellipse(f, (int(X), int(Y) + 6), (int((130 + 130 * w) * esc), int((26 + 30 * w) * esc)), 0, 0, 360, (235, 205, 165), 3, cv2.LINE_AA)
            if e < .45:
                for k in range(16): a = k / 16 * math.pi; r = 330 * esc * e ** .6 * (.5 + .5 * ((k * 37) % 10) / 10); cv2.circle(f, (int(X + math.cos(a) * r), int(Y - math.sin(a) * r * 1.2 + 900 * e * e)), int(11 * esc * (1 - e)), (255, 240, 220), -1, cv2.LINE_AA)
        if A: pegar(f, ren(*A), 4)
        f = cam2d(f, 1.03, 0, -30 * u); vineta(f, .4); return f
    return cuadro
def rompe():
    n = nodo(); titanic(n); limpia(); A, B = partir(n); m = nodo(); A.parent = B.parent = m; giro(m, (0, 0, -38)); m.location = (0, 0, -.6); cel((52, 0, -32)); camara(bpy.context.scene, (-7, -30, 1.4), (-1.5, 0, 2.2), 50); wl = int(px((0, 0, 0))[1]); base = noche(wl, 3)
    def cuadro(u, t, D):
        g = 21; q = ss(u, .36, .62); r = ss(u, .74, 1.05); P = (-.35, 0, .4); luces(1. if u < .36 else (1. if int(t * 14) % 3 == 0 and u < .5 else 0.))
        def gira(o, ang, dz, dx=0): R = Mx.Rotation(math.radians(ang), 4, 'Y'); R0 = Mx.Rotation(math.radians(g), 4, 'Y'); c = R0 @ V(P); o.matrix_basis = Mx.Translation(c + V((dx, 0, dz))) @ R @ Mx.Translation(-V(P))
        gira(A, g - 13 * q + 30 * r, -.35 * q - .5 * r, -.12 * q); gira(B, g + 17 * q + 12 * r, -1.0 * q - 3.2 * r, .55 * q); p = ren(m); f = base.copy(); halo(f, (430, 900), 260, (255, 190, 100), .16 if u < .36 else .03); pp = p.copy(); pp[wl:, :, 3] = 0; pegar(f, pp, 2); brillos(reflejo(mar(f, wl, (34, 48, 98), (8, 14, 40)), p, wl, .42, t), wl, 120, 4, t=t)
        if .36 < u < .8:
            X, Y = px(m.matrix_world @ (Mx.Rotation(math.radians(g), 4, 'Y') @ V((-.3, 0, 1.2)))); R = random.Random(int(t * 12)); k = 1 - ss(u, .5, .8)
            for _ in range(int(34 * k)): a = R.uniform(-math.pi, 0); d = R.uniform(10, 170); cv2.line(f, (int(X + math.cos(a) * d), int(Y + math.sin(a) * d)), (int(X + math.cos(a) * d * 1.2), int(Y + math.sin(a) * d * 1.2)), (90, 190, 255), 4, cv2.LINE_AA)
            halo(f, (int(X), int(Y)), 60, (255, 150, 60), .5 * k)
        if .36 < u < .385: f = f * .35 + 165
        f = cam2d(f, K(u, (0, 1.05), (.36, 1.2), (.42, 1.12), (1, 1.0)), *temblor(t, 16 * ss(u, .33, .37) * (1 - ss(u, .45, .7)) + 3)); vineta(f, .4); return letra(f, "SE PARTE EN DOS", 130, 112, RO, (u - .5) * 8)
    return cuadro
def gente():
    n = nodo(); tablas(n, -4.5, 4.5, -4, 16); bl = tono(*BLC); J.bloque((-2.7, 6, 1.3), (.1, 9, 1.35), bl, n, .01)
    for i in range(8): J.bloque((-2.58, -1 + i * 1.8, 1.5), (.03, .4, .4), plano(CAL), n, .008)
    for z in (.4, .75, 1.07): solo([cap((2.7, -4, z), (2.7, 15, z), .02 + .015 * (z > 1))[0]], bl, .004, n)
    for i in range(12): J.bloque((2.7, -3 + i * 1.5, .53), (.022, .022, .54), bl, n, .005)
    solo([cap((-1.2, 13, 0), (-1.2, 14, 8), 1.1)[0]], tono("d99a4e", "ad6d33", "643a2c"), .02, n); P = [extra(i, chaleco=i % 3 != 0) for i in (2, 1, 4, 3, 6, 5, 8, 7)]; limpia(); cel((48, 0, -30)); camara(bpy.context.scene, (0, -4.4, 1.6), (0, 0, 1.2), 30); fijo = ren(n); hz = horizonte(); base = mar(noche(hz, 12), hz, MA, MB); vigila({f"pasajero{i}": p for i, p in enumerate(P)}, dict(cubierta=n)); X = [-.15, -1.2, .85]; Q = [(X[i % 3], 1.0 + (i // 3) * 1.75 + (0, .85, .45)[i % 3], i * 1.9) for i in range(8)]
    CL = ["correr1", "correr4", "correr6", "correr2", "correr3", "correr5", "correr4", "correr1"]; V0 = 3.0
    def cuadro(u, t, D):
        t1 = .56 * D; k = ss(t, t1, t1 + .55); f = base.copy(); pegar(f, fijo, 0)
        for i, p in enumerate(P):   # corren con movimiento real (3 m/s); el barco se inclina y salen disparados de lado, cada quien a su tiempo
            x, y, fa = Q[i]; ti = t1 + (.0, .07, .13)[i % 3]; q = min(max(0., t - ti), .45); y2 = y + V0 * (t1 - 0) - 2.55 - V0 * (min(t, ti) + q - q * q / .9); d = max(0., t - ti); kk = ss(d, 0, .30); c = CL[i]; rt = V0 / MR.vel(c, p); zt = p.J["foot_l.head"].z; e = dict(cejas=1.1, boca=.45 + .25 * abs(math.sin(t * 5 + i)) + .3 * kk, parp=parpadea(t, 2.7, i))
            A = MR.cuerpo(p, c, min(t, ti + .12) , fa / 6.28 % 1, rt); W_ = 11 * d + fa; am = math.exp(-1.1 * d); lz = 17 * k; s_ = 1 if i % 2 else -1
            B = dict(cad=(-.05 * am * math.sin(W_ * .5), 0, -.13 - .03 * math.sin(W_)), tr=(14 + 5 * math.sin(W_ * .6), -13 * am + 4, 10 * s_ * am), cab=(-4, -8, 14 * s_ * am), mi=(-.43 - .05 * math.sin(W_), -.24 + .08 * math.cos(W_), 1.26 + .16 * math.sin(W_)), md=(.44 + .05 * math.cos(W_), -.28 - .08 * math.sin(W_), 1.18 + .18 * math.cos(W_ + 1)), ci=(-.4, .5, -.7), cd=(.4, .5, -.7), pi=(-.20, .06 - .05 * am * math.sin(W_), zt - .20 * .305 + .02), pd=(.24, -.13, zt + .24 * .305 + .012 + .10 * am * max(0, math.sin(W_ * .7))), ri=(-.15, -1, 0), rd=(.2, -1, 0), pie=(0, 0), puno=(.1, .1))
            p.pose(pos=(x + .72 * ss(d, 0, .55), y2, 0), rot=(0, lz * min(1, kk * 1.5), 0), **{**MR.mezcla(A, B, kk), **e})
        pegar(f, ren(*[p.n for p in P]), 4); q_ = temblor(t, 5 + 8 * k * (1 - ss(u, .8, 1))); f = cam2d(f, K(u, (0, 1.42), (.42, 1.08)) + .10 * k, q_[0] - 40 * k, q_[1], g=-2 - 6 * k, c=(540, 800)); vineta(f, .45); return f
    return cuadro
def agua(modo):
    q0 = np.random.default_rng(3); HIELO = sum(cv2.resize(q0.random((a * 2, a)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) * b for a, b in ((14, .16), (40, .1), (120, .06)))
    p = J1(); limpia(); cel((58, 0, 45)); camara(bpy.context.scene, (0, -2.75, 1.62) if modo == "frio" else (0, -4.6, 1.7), (0, 0, 1.45) if modo == "frio" else (0, 0, 1.38), 48, 0); vigila(dict(joughin=p)); wl = int(yz(860 if modo == "frio" else 900)); N = noche(wl, 5); est = estrellas(np.zeros((H, W, 3), np.float32), 420, .5, 8)
    def cuadro(u, t, D):
        s = math.sin(t * 5.2); tr = math.sin(t * 46) * .5; bob = .03 * math.sin(t * 2.1); al = K(u, (.15, 0), (1, 1)) if modo == "horas" else 0
        kw = {}
        for L, s_ in (("i", -1), ("d", 1)): kw["m" + L] = (s_ * (.45 + .05 * s), -.30 - .06 * math.cos(t * 5.2), 1.24); kw["d" + L] = ((.55 * s_, -.85, 0), (-.85 * s_, -.55, 0))
        p.pose(pos=(0, 0, bob), yaw=8 + 4 * math.sin(t * .9), ci=(-.8, .5, -.4), cd=(.8, .5, -.4), puno=(.12, .12), cab=(-6 + tr, tr, 12 * math.sin(t * .7)), cejas=.85, boca=.18 + .16 * (int(t * 12) % 2), parp=1. if (t % 1.9) < .12 else (.4 if modo == "horas" else .1), ojos=(math.sin(t * .8), 0), **kw)
        ca = tuple(a + (b - a) * al for a, b in zip(MA, (150, 124, 140))); cb = tuple(a + (b - a) * al for a, b in zip(MB, (26, 38, 82)))
        if modo == "frio": f = N.copy()
        else:
            f = degradado(W, H, [(0, tuple(a + (b - a) * al for a, b in zip((5, 7, 24), (40, 52, 108)))), (.25, tuple(a + (b - a) * al for a, b in zip((15, 21, 58), (92, 92, 142)))), (wl / H, tuple(a + (b - a) * al for a, b in zip((44, 58, 108), (228, 164, 134)))), (1, (0, 0, 0))]); f += cam2d(est, 1.5, g=-46 * u, c=(540, 860)) * (1 - al)
        mar(f, wl, ca, cb); brillos(f, wl, 110, 6, tuple(a + (b - a) * al for a, b in zip((120, 160, 215), (250, 200, 180))), t); 
        if modo == "frio":
            X, Y = px((0, -.14, p.zb + bob)); e = (t % 1.5) / 1.5
            for k in range(5): c_ = np.zeros((H, W, 3), np.float32); cv2.circle(c_, (int(X + 75 + 120 * e + 26 * k * e), int(Y - 60 * e - 13 * k)), int(16 + 38 * e), (90, 84, 76), -1); f += cv2.GaussianBlur(c_, (0, 0), 14) * (1 - e) * .8
        q = ren(p.n); A = px((0, 0, 1.21))[1]; ti = (1.0 + .06 * (1 - al), .94, .86 + .1 * al); f = flota(f, q, A, t, wl, tinte=ti)
        cer = modo == "frio" and u > .5
        f = cam2d(f, (1.0 + .16 * u if not cer else 1.75 + .25 * (u - .5)) if modo == "frio" else 1.02 + .1 * u, 0, 40 if cer else 0, c=(540, 780)); vineta(f, .45)
        if cer: e = ss(u, .5, 1.); y_, x_ = np.mgrid[0:H, 0:W].astype(np.float32); d_ = np.maximum(np.abs(x_ / W - .5) * 2, np.abs(y_ / H - .5) * 2) + HIELO; m_ = (np.clip((d_ - 1.12 + .3 * e) / .16, 0, 1) * .85)[..., None]; f = f * (1 - m_) + np.float32((255, 240, 222)) * m_
        if modo == "frio": f = letra(f, "-2 °C", 130, 170, AZ, (u - .1) * 8) if u < .5 else letra(f, "30 MINUTOS", 130, 136, RO, (u - .62) * 8)
        else: mi = int(130 * ss(u, .08, .92)); f = letra(f, f"{mi // 60}:{mi % 60:02d} h", 130, 170, AZ, 1); f = letra(f, "SEGÚN ÉL", 330, 70, BL, (u - .35) * 7)
        return f
    return cuadro
def volteado(n):
    ma = tono("d8d2c2", "a9a8ac", "5f6278"); fundir([eli((0, 0, -.12), (4.1, 1.15, .5))], ma, .06, 4, .02, n)
    for q in (-.8, -.45, 0, .45, .8): fundir([tubo([(x, q * (1 - (x / 4.1) ** 2) ** .5 * 1.1, -.12 + .5 * max(0, 1 - (x / 4.1) ** 2 - (q * .92) ** 2 * (1 - (x / 4.1) ** 2)) ** .5) for x in [-3.8 + i * .4 for i in range(20)]], [.025] * 20)], ma, .02, 1, .008, n)
ALBA = [(0, (22, 30, 74)), (.24, (66, 78, 134)), (.5, (222, 160, 132)), (1, (222, 160, 132))]; MC, MD, BR = (150, 124, 140), (26, 38, 82), (250, 200, 180)
def hombres(n, k, i0=0): return [extra(2 * (i + i0) + 1, chaleco=i % 3 > 0, estilo="traje", gorro=[None, "gorra", None, "bombin"][i % 4]) for i in range(k)]
def lomo(n):
    """Altura del casco volteado en (x, y) del mundo."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P, F, k = [], [], 0
    for o in [o for o in bpy.data.objects if o.parent == n and o.type == 'MESH']: a, b = revisor._sol(o, dg); P += a.tolist(); F += [[v + k for v in f] for f in b]; k += len(a)
    B = revisor.BVHTree.FromPolygons(P, F); return lambda x, y: (B.ray_cast(V((x, y, 5)), V((0, 0, -1)))[0] or V((0, 0, 0))).z
def bote_lejos():
    n = nodo(); volteado(n); P = hombres(n, 9); limpia(); cel((60, 0, 55)); camara(bpy.context.scene, (0, -13, 1.45), (0, 0, 1.3), 44); p = J1(); hz = horizonte(); base = degradado(W, H, [(yz(a * H) / H if a < .5 else hz / H if a < 1 else 1, c) for a, c in ALBA]); estrellas(base, 60, .2, 8); R = random.Random(5); Q = [(-2.9 + i * .74, R.uniform(-.12, .15), R.uniform(-22, 22), R.uniform(0, 6)) for i in range(9)]; hh = lomo(n); vigila({"joughin": p, **{f"hombre{i}": q for i, q in enumerate(P)}}, dict(bote=n)); zt = p.J["foot_l.head"].z
    def cuadro(u, t, D):
        f = base.copy(); mar(f, hz, MC, MD); brillos(f, hz, 100, 9, BR, t); m = math.radians(1.3 * math.sin(t * 1.4)); n.rotation_euler = (0, m, 0)
        for q, (x, y, g, a) in zip(P, Q):
            z = min(hh(x + dx, y + dy) for dx in (-.12, .12) for dy in (-.15, .1)) - x * math.tan(m); pp = {}
            for L, s_ in (("i", -1), ("d", 1)): w = Mx.Rotation(math.radians(g), 3, 'Z') @ V((s_ * .11, 0, 0)); pp["p" + L] = (s_ * .11, 0, zt + max(hh(x + w.x + e, y + w.y + e2) for e in (0,) for e2 in (-.1, .05)) - (x + w.x) * math.tan(m) - z + .004)
            q.pose(pos=(x, y, z), yaw=g, tr=(2 + 2 * math.sin(t * 1.1 + a), 2.5 * math.sin(t * 1.4 + a), 0), cejas=.8, mi=(-.13, -.37, 1.12), md=(.13, -.37, 1.16), di=((.8, -.3, 0), (0, 0, 1)), dd=((-.8, -.3, 0), (0, 0, 1)), puno=(.4, .4), parp=parpadea(t, 3, a), cab=(0, 0, 8 * math.sin(t * .7 + a)), **pp)
        A = px((0, -1, -.05))[1]; q = ren(n, *[x.n for x in P]); f = flota(f, q, A, t, hz, borde=4, ondas=False); o = (.1, -9.6 + .5 * u, -1.12 + .02 * math.sin(t * 2)); s = math.sin(t * 5)
        p.pose(pos=o, yaw=176, mi=(-.45, -.32, 1.30 + .05 * s), md=(.45, -.32, 1.30 - .05 * s), di=((-.5, -.85, 0), (.85, -.5, 0)), dd=((.5, -.85, 0), (-.85, -.5, 0)), puno=(.12, .12), ci=(-.8, .5, -.4), cd=(.8, .5, -.4)); q = ren(p.n); Aq = px((.1, o[1], .08))[1]; f = flota(f, q, Aq, t, hz); f = cam2d(f, K(u, (0, 1.0), (1, 1.12)), c=(540, 760)); vineta(f, .4); return letra(f, "AMANECE", 130, 120, AM, (u - .05) * 8)
    return cuadro
def bote_cerca(modo):
    n = nodo((4.12, .30, .18)); volteado(n); emp = modo == "empuja"; P = hombres(n, 3); co = Persona(estilo="camisa", chaleco=True, pelo=("6a4a30", "4a3222", "2a1c16"), piel=("f6c6a4", "d99f7e", "9a6250"), bigote=False, rasgos=RAS[1], edad=.2) if not emp else extra(9, chaleco=False, estilo="traje", gorro=None, bigote=True); p = J1(); limpia(); cel((58, 0, 40)); camara(bpy.context.scene, (-.35, -5.2, 1.55), (.02, 0, .98) if emp else (.10, 0, .98), 44 if emp else 47); hz = horizonte(); base = degradado(W, H, [(yz(a * H) / H if a < .5 else hz / H if a < 1 else 1, c) for a, c in ALBA]); mar(base, hz, MC, MD); hh = lomo(n); vigila({"joughin": p, "otro": co, **{f"hombre{i}": q for i, q in enumerate(P)}}, dict(bote=n), {("joughin", "otro"): .022, ("joughin", "bote"): .02}); zt = p.J["foot_l.head"].z
    def para(q, x, y, g, **k):
        z = min(hh(x + dx, y + dy) for dx in (-.14, .14) for dy in (-.15, .12)); pp = {}
        for L, s_ in (("i", -1), ("d", 1)): w = Mx.Rotation(math.radians(g), 3, 'Z') @ V((s_ * .12, 0, 0)); pp["p" + L] = (s_ * .12, 0, zt + max(hh(x + w.x + ex, y + w.y + e2) for ex in (-.05, .05) for e2 in (-.12, .05)) - z + .004)
        q.pose(**{**dict(pos=(x, y, z), yaw=g), **pp, **k}); return z
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, hz, 100, 9, BR, t); s = math.sin(t * 5) * .015
        for i, q in enumerate(P): para(q, 1.62 + .80 * i, .34 + .10 * (i % 2), -28 + 14 * i, cejas=.7, mi=(-.13, -.37, 1.12), md=(.13, -.37, 1.16), di=((.8, -.3, 0), (0, 0, 1)), dd=((-.8, -.3, 0), (0, 0, 1)), tr=(2 * math.sin(t + i), 0, 0), parp=parpadea(t, 3, i), cab=(8, 0, -14))
        yj, yc = 66, -64; cx, cy = (.74 if emp else .63), .24; zc_ = min(hh(cx + a, cy + b) for a in (-.14, .14) for b in (-.15, .12)); ag = dict(cad=(0, .10, -.50), pi=(-.15, -.10, zt + .03), pd=(.15, .10, zt + .05), pie=(0, -22), ri=(-.5, -1, .1), rd=(.5, -1, .1))
        if emp:
            sube = K(u, (0, 0.), (.33, 1.), (.46, 1.)); cae = ss(u, .47, .70); k = K(u, (.32, 0.), (.45, 1.), (.52, 1.), (.68, 0.)); o = V((-.18 + .13 * sube - .27 * cae, -.14 - .05 * cae, -1.14 + .42 * sube - .56 * ss(u, .47, .60) + .16 * ss(u, .70, .95))); kw = {}
            for L, wx, wy in (("i", .13, -.30), ("d", .34, -.02)): zz = hh(wx, wy); w, d_ = agarre(L, lo(o, yj, (wx, wy, zz + .004)), ld(yj, (.95, -.15, -.12)), ld(yj, (0, 1 if L == "i" else -1, 0)), -.004); q = ss(u, .20, .38) * (1 - ss(u, .47, .56)); fl = V(((-.42, .42)[L == "d"], -.34, 1.30 + .06 * math.sin(t * 9 + (L == "d") * 3))); kw["m" + L] = tuple(fl * (1 - q) + V(w) * q); kw["d" + L] = d_
            p.pose(pos=tuple(o), rot=(0, 0, yj), tr=(10 * sube - 26 * cae * (1 - ss(u, .75, .95)), 0, 0), cab=(-14 * sube + 6 * cae, 0, 0), cejas=.9, boca=.3 + .6 * cae * (1 - ss(u, .8, 1)), puno=(.15, .15), ci=(-.7, .4, -.4), cd=(.7, .4, -.4), **kw)
            kc = {}; oc = (cx, cy, zc_)
            for L, s_ in (("i", -1), ("d", 1)):   # palmas en los hombros de él
                hj = V((-s_ * .145, -.06, 1.47)); tq = Mx.Translation(V((-.05, -.14, -.73))) @ Mx.Rotation(math.radians(yj), 4, 'Z') @ V((-s_ * .15, -.13, 1.455)); fr = V((.30, -.05 - s_ * .15, .78)); w, d_ = agarre(L, lo(oc, yc, tq), ld(yc, (-.80, -.25, -.55)), (-s_, 0, .1), -.004); w2 = V((s_ * .24, -.50, .58)); kc["m" + L] = tuple(w2 * (1 - k) + V(w) * k); kc["d" + L] = d_ if k > .3 else None
            co.pose(pos=oc, yaw=yc, tr=(30 + 30 * k, 0, 0), cejas=-.9, boca=.6, cab=(-12 - 22 * k, 0, 0), puno=(.12, .12), ci=(-.7, .3, -.4), cd=(.7, .3, -.4), **ag, **kc)
        else:
            k = ss(u, .26, .50); o = V((-.36, -.15, -1.10 + s)); oc = (cx, cy, zc_); M_ = V((.115, -.125, .64 + s)); U = V((.80, .22, .55)).normalized(); w, dj = agarre("i", lo(o, yj, M_), ld(yj, U), ld(yj, (-.5, 0, .8)), -.002); w2, dc = agarre("i", lo(oc, yc, M_), ld(yc, -U), ld(yc, (-.5, 0, .8)), -.002)
            p.pose(pos=tuple(o), yaw=yj, tr=(4, 0, 0), mi=tuple(V((-.40, -.30, 1.32)) * (1 - k) + V(w) * k), di=dj if k > .4 else None, md=(.44, -.28, 1.26 + s), dd=((.5, -.85, 0), (-.85, -.5, 0)), ci=(-.7, .5, -.5), cd=(.8, .5, -.4), puno=(.42 * k + .12, .12), cejas=.8 - .3 * k, boca=.25, cab=(-16, 0, 0), parp=parpadea(t, 2.8))
            co.pose(pos=oc, yaw=yc, tr=(57, 0, 0), mi=tuple(V((-.25, -.50, .52)) * (1 - k) + V(w2) * k), di=dc if k > .4 else None, md=(.22, -.34, .60), dd=((0, -.8, -.6), (-1, 0, 0)), ci=(-.6, .4, -.5), cd=(.7, .3, -.3), puno=(.42 * k + .12, .35), cejas=.5, boca=.3, cab=(-36, 0, 0), parp=parpadea(t, 2.5, 1), **ag)
        q = ren(n, co.n, *[x.n for x in P]); A = px((0, -.2, .1))[1]; f = flota(f, q, A, t, hz, borde=4, ondas=False); Aq = px((-.2, -.2, .1))[1]; f = flota(f, ren(p.n), Aq, t, hz)
        if emp and .5 < u < .85:
            e = (u - .5) * D; X, Y = px((p.n.location.x, -.14, .1))
            for kk in range(22): a = kk / 22 * math.pi; r = 70 + 620 * e ** .5 * (.45 + .55 * ((kk * 37) % 10) / 10); cv2.circle(f, (int(X + math.cos(a) * r), int(Y - math.sin(a) * r + 900 * e * e)), max(1, int((13 + (kk * 7) % 12) * (1 - e))), (255, 240, 225), -1, cv2.LINE_AA)
        f = cam2d(f, 1.04 + (.1 * u if emp else .22 * ss(u, .3, 1)), *temblor(t, 9 * emp * ss(u, .46, .50) * (1 - ss(u, .6, .8))), c=(540, 850)); vineta(f, .4); return letra(f, "¡LO EMPUJARON!", 130, 112, RO, (u - .5) * 8) if emp else letra(f, "ISAAC MAYNARD", 130, 104, AM, (u - .3) * 8)
    return cuadro
def ciencia():
    p = J1(chaleco=False); g = nodo(); vaso(g); limpia(); cel((55, 0, -35)); camara(bpy.context.scene, (0, -2.6, 1.48), (0, 0, 1.33), 44); vigila(dict(joughin=p), dict(vaso=g), {("joughin", "vaso"): .02})
    def cuadro(u, t, D):
        k = ss(u, .28, .75); f = degradado(W, H, [(0, (16, 22, 60)), (.6, (30, 44, 104)), (1, (10, 16, 48))]); C = V((.21, -.37, 1.16)); w, d_ = agarre("d", C, (-.3, -1, 0), (0, 0, 1), .029); p.pose(yaw=4, md=w, dd=d_, cd=(.8, .15, -.55), puno=(.35, .62), cab=(math.sin(t * 40) * .8 * k, 0, 5), cejas=.1 + .75 * k, boca=.1 + .16 * k * (int(t * 12) % 2), parp=parpadea(t, 2.2))
        bpy.context.view_layer.update(); g.matrix_world = p.n.matrix_world @ Mx.Translation(C); q = ren(p.n, g); a = q[..., 3]; bo = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4)), (0, 0), 16), (W, H)).astype(np.float32)[..., None] / 255.; f += bo * np.float32((40, 110, 255)) * (1.15 - .95 * k)
        y = np.arange(H)[:, None]; fr = np.clip((y - (1500 - 1300 * k)) / 260, 0, 1); lu = cv2.cvtColor(q[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.; ca = np.stack([40 + 60 * lu, 70 + 140 * lu, 190 + 65 * lu], -1); hi = np.stack([150 + 105 * lu, 70 + 165 * lu, 25 + 150 * lu], -1); c = ca * (1 - fr[..., None]) + hi * fr[..., None]; w = ss(u, .12, .3); q[..., :3] = np.clip(q[..., :3] * (1 - w * .8) + c * w * .8, 0, 255)
        R = random.Random(3)
        for i in range(26):
            e = (t * .55 + R.random()) % 1; s = R.choice((-1, 1)); X = 540 + s * (150 + 330 * e); Y = R.uniform(600, 1300) - 170 * e; b_ = (1 - e) * w
            if b_ < .1: continue
            cv2.circle(f, (int(X), int(Y)), int(6 + 15 * (1 - e)), (60 * b_ + 60 * (1 - b_), 150 * b_ + 40 * (1 - b_), 255 * b_ + 30 * (1 - b_)), -1, cv2.LINE_AA)
        pegar(f, q, 5); f = cam2d(f, 1.0 + .1 * u); vineta(f, .4); f = letra(f, "EL ALCOHOL", 120, 96, BL, (u - .02) * 8); return letra(f, "ENFRÍA MÁS RÁPIDO", 235, 96, AZ, (u - .45) * 8) if u > .45 else letra(f, "¿LO SALVÓ?", 235, 96, AM, (u - .06) * 8)
    return cuadro
TOMAS = [lambda: popa("gancho"), lambda: cabina("cerca"), presenta, panaderos, lambda: botes("avienta"), lambda: botes("sin_el"), lambda: cabina("lejos"), lambda: botes("vacio"), sillas, caen, rompe, gente, lambda: popa("chaleco"), lambda: popa("hunde"), lambda: agua("frio"), lambda: agua("horas"), bote_lejos, lambda: bote_cerca("empuja"), lambda: bote_cerca("mano"), ciencia, lambda: popa("loop")]
def principal():
    import humano
    if REV:   # REVISA="todas" o "0,4,17": recorre cada toma y reporta choques en milímetros
        T = json.load(open("out/tiempos.json")); I = T["inicios"] + [T["total"]]; tot = 0; paso = float(os.environ.get("PASO", .16))
        for i in (range(len(TOMAS)) if os.environ["REVISA"] == "todas" else [int(x) for x in os.environ["REVISA"].split(",")]):
            D = I[i + 1] - I[i]; peor = {}; k = 0; kc = None
            while k * paso < D:
                t = k * paso; k += 1
                if corte(i, min(1, t / D)) != kc: kc = corte(i, min(1, t / D)); fn = arma_toma(i, min(1, t / D), 1)
                humano.RELOJ[0] = I[i] + t; fn(min(1, t / D), t, D)
                for d, a, b, w in choques():
                    if d > peor.get((a, b), (0,))[0]: peor[(a, b)] = (d, round(t / D, 2), w)
            tot += len(peor); print(f"TOMA {i}: " + ("LIMPIA" if not peor else ""), flush=True)
            for (a, b), (d, u, w) in sorted(peor.items(), key=lambda x: -x[1][0])[:12]: print(f"   {d} mm  {a} x {b}  en u={u} {w}", flush=True)
        print("CHOQUES", tot); sys.exit(0)
    PR = os.environ.get("PRUEBA")
    if PR:
        ant = None
        for x in PR.split(","):
            i, u = x.split(":"); i, u = int(i), float(u)
            if (i, corte(i, u)) != ant: fn = arma_toma(i, u, MU); ant = (i, corte(i, u))
            import time; t0 = time.time(); I = json.load(open("out/tiempos.json")); I = I["inicios"] + [I["total"]]; D = I[i + 1] - I[i]; humano.RELOJ[0] = I[i] + u * D; f = fn(u, u * D, D); cv2.imwrite(f"{OUT}/p{i:02d}_{int(u * 100):02d}.jpg", np.clip(f, 0, 255).astype(np.uint8), [1, 92]); print("ok", i, u, round(time.time() - t0, 1), flush=True)
    else:
        T = json.load(open("out/tiempos.json")); I = T["inicios"] + [T["total"]]; I[0] = 0; ant = None
        for k in range(int(os.environ["A"]), int(os.environ["B"]) + 1):
            t = k / FPS; i = max(j for j in range(len(TOMAS)) if I[j] <= t + 1e-6)
            D = I[i + 1] - I[i]; u = min(1, (t - I[i]) / D)
            if (i, corte(i, u)) != ant: fn = arma_toma(i, u, MU); ant = (i, corte(i, u))
            humano.RELOJ[0] = t; f = fn(u, t - I[i], D); cv2.imwrite(f"{OUT}/f_{k:04d}.jpg", np.clip(f, 0, 255).astype(np.uint8), [1, 93])

if __name__ == "__main__": principal()
