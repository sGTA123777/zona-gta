# Zona Historia, video 1: el panadero del Titanic. 21 tomas. Uso: A=0 B=99 OUT=frames python escena_zh.py   (lee out/tiempos.json)
#   PRUEBA="0:.5,3:.2" saca solo esos momentos (toma:fracción) en OUT.
import os, sys, json, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from persona import *; import bmesh; from barco_real import titanic, malla, palo; from estilo_zh import *; import joughin as J
AQUI = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 24; MU = int(os.environ.get("TAA", 6)); OUT = os.environ.get("OUT", "frames"); os.makedirs(OUT, exist_ok=True)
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
def ren(*n):
    """Dibuja solo lo que cuelga de los nodos n (con transparencia)."""
    s = bpy.context.scene; R = set(x.name for x in n)
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT'): v = raiz(o).name not in R or 'no' in o; o.hide_render = v if o.hide_render != v else v
    p = f"/tmp/zh_{os.getpid()}.png"; s.render.filepath = p; s.render.image_settings.compression = 5; s.render.image_settings.color_depth = '8'; bpy.ops.render.render(write_still=True); return cv2.imread(p, -1)
def px(p):
    from bpy_extras.object_utils import world_to_camera_view as f; bpy.context.view_layer.update(); q = f(bpy.context.scene, bpy.context.scene.camera, V(p)); return q.x * W, (1 - q.y) * H
def horizonte(): c = bpy.context.scene.camera; bpy.context.view_layer.update(); d = c.matrix_world.to_quaternion() @ V((0, 0, -1)); return int(px((c.location.x + d.x * 900, c.location.y + d.y * 900, 0))[1])
def cam2d(f, z=1., dx=0., dy=0., g=0., c=(540, 860)):
    if abs(z - 1) < 1e-4 and not dx and not dy and not g: return f
    M = cv2.getRotationMatrix2D(c, g, z); M[:, 2] += (dx, dy); return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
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
def cel(rot=(52, 0, -32), e=3.0): sol(rot, e)
def tablas(n, x0, x1, y0, y1, z=0., cols=(("a8794e", "8f6442", "4e3630"), ("9c6e46", "835b3c", "4e3630")), a=.125):
    i = 0; x = x0
    while x < x1: J.bloque((x, (y0 + y1) / 2, z - .03), (a * .47, (y1 - y0) / 2, .03), tono(*cols[i % 3 == 0]), n, 0, bis=.004); x += a; i += 1
BLC, MAD, NEG, CAL = ("dcd8d0", "b5b5c2", "6d7290"), ("a8794e", "8a6040", "4e3630"), ("2f364e", "1d2136", "0f111d"), "ffcf7d"
def J1(**k): return Persona(**{**dict(chaleco=True), **k})
def extra(i, **k):
    r = random.Random(i * 7 + 3); mujer = i % 2 == 0; pel = r.choice([J.PEL, ("6a4a30", "4a3222", "2a1c16"), ("8a6a3c", "684c2c", "3a2a1c")]); piel = r.choice([J.PIEL, ("f6c6a4", "d99f7e", "966050"), ("e0a07a", "bd7c5c", "7c4a40")])
    c = r.choice([("6a4a62", "4a3048", "251828"), ("4f6a72", "36494f", "1b2629"), ("7a5a44", "573e30", "2c1f1a"), ("56607e", "3c435c", "1e2132")]) if mujer else r.choice([("3b435f", "282e45", "171a29"), ("4b4038", "332b28", "1c1719"), ("5a4a3a", "3f3329", "221b1a")])
    return Persona(**{**dict(saco=c, pan=c if mujer else r.choice([J.PAN, ("3a3632", "272422", "131112")]), piel=piel, pelo=pel, falda=mujer, abrigo=not mujer, bigote=(not mujer) and i % 4 == 1, sombrero=[("7a4a6a", "573450", "2f1d33"), ("35566a", "263e50", "14212e"), ("8a5a34", "664126", "372318"), ("7c3a3e", "592a31", "30171f")][i // 2 % 4], gorro="dama" if mujer else ("bombin" if i % 4 == 1 else "gorra"), fino=1.7), **k})
def corre(p, t, v=2.6, amp=.34, fase=0., **k):
    a = t * v * 2 * math.pi + fase; s, c = math.sin(a), math.cos(a); p.pose(pi=(-.09, -amp * s, .08 + .2 * max(0, c)), pd=(.09, amp * s, .08 + .2 * max(0, -c)), cad=(0, 0, -.05 + .035 * abs(c)), **{**dict(tr=(14, 0, 0), mi=(-.24, -.12 + .26 * s, 1.0 + .1 * s), md=(.24, -.12 - .26 * s, 1.0 - .1 * s), pie=(-20 * max(0, c), -20 * max(0, -c))), **k})
def prop_en(o, p, L, M=None): o.matrix_world = p.n.matrix_world @ p.mano(L) @ (M or Mx.Identity(4))
def vaso(n):
    solo([cap((0, 0, -.045), (0, 0, .055), .034, .04)[0]], tono("cfe6f2", "a8c6da", "7590ac"), .003, n); solo([cap((0, 0, -.043), (0, 0, .01), .036, .039)[0]], tono("d98a2b", "b2641f", "7c3f1c"), 0, n)
def sin_piernas(p, si=True):
    for q in p.partes:
        if q['h'][:3] in ('pie', 'fal'):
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
    for x in (-3.4, 3.3): fundir([cap((x, 1.6, 0), (x, 1.6, .75), .14), cap((x, 1.6, .75), (x - .1, 1.35, 1.0), .17, .26)], bl, vox=.02, g=.008, padre=n)
    for i in range(-7, 8):
        if i % 2: solo(eli((i * 1.2 + .3, -.155, -1.9), (.13, .02, .13)), plano("ffd58a"), .01, n)
    bpy.ops.object.text_add(location=(-.02, -.165, -1.05), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.data.body = "TITANIC"; o.data.size = .62; o.data.align_x = 'CENTER'; o.data.extrude = .01; o.data.space_character = 1.25; o.data.materials.append(plano("e8bd62")); o.parent = n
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
def set_botes(bote=True):
    """Corte de la cubierta: suelo a la izquierda, hueco, bote 10 colgado a la derecha."""
    n = nodo(); bl = tono(*BLC); tablas_c(n); J.bloque((-3.0, 1.5, -2.55), (3.35, 6, 2.45), tono(*NEG), n, .014); J.bloque((.36, 1.5, -.06), (.03, 6, .06), bl, n, .006)
    J.bloque((-2.9, 4.4, 1.3), (2.1, .1, 1.4), bl, n, .01)
    for x in (-3.6, -2.7, -1.8): J.bloque((x, 4.27, 1.5), (.27, .03, .36), plano(CAL), n, .008); J.bloque((x, 4.24, 1.5), (.012, .012, .36), tono(*MAD), n, 0)
    solo([cap((-2.6, 6.5, 0), (-2.8, 6.5, 7.5), 1.0)[0]], tono("d99a4e", "ad6d33", "643a2c"), .02, n)
    for y in (-.9, 3.0): fundir([tubo([(.15, y, 0), (.15, y, 1.55), (.42, y, 2.15), (.95, y, 2.42), (1.45, y, 2.38)], [.06, .06, .055, .05, .045])], tono("eee6d6", "b9bccb", "707794"), vox=.02, suave=2, g=.008, padre=n)
    limpia(); return n
def tablas_c(n):
    for i in range(40): J.bloque((-2.9, -2.6 + i * .19, -.03), (3.24, .088, .03), tono("a8794e", "8f6442", "4e3630") if i % 3 else tono("9c6e46", "835b3c", "4e3630"), n, 0, bis=.004)
def lancha(n, L=2.6, B=.72, Hh=.62):
    def sup(k, dz=0.):
        P = []; N, M = 24, 12
        for i in range(N + 1):
            u = -1 + 2 * i / N; w = max(.02, (1 - abs(u) ** 2.6)) * B * k; sh = .16 * u * u
            for j in range(M + 1): a = math.pi * j / M; P.append((-w * math.cos(a), u * L * (.98 if k < 1 else 1), -Hh * k * math.sin(a) ** .8 * (1 - .45 * abs(u) ** 3) + sh + dz))
        return P, [(i * (M + 1) + j, i * (M + 1) + j + 1, (i + 1) * (M + 1) + j + 1, (i + 1) * (M + 1) + j) for i in range(N) for j in range(M)]
    P, Q = sup(1.); malla(P, Q, tono("f4efe2", "c3c6d4", "7f86a4"), .014, n); P, Q = sup(.93); malla(P, Q, tono("b98a58", "946a44", "56403a"), 0, n)
    for s in (-1, 1): fundir([tubo([(s * max(.02, 1 - abs(u) ** 2.6) * B * 1.02, u * L, .16 * u * u + .01) for u in [-1 + i / 9 for i in range(19)]], [.034] * 19)], tono(*MAD), vox=.02, suave=1, g=.006, padre=n)
def partir(n):
    """Parte el barco entre la 3a y la 4a chimenea: devuelve (popa, proa) con el corte tapado."""
    bpy.context.view_layer.update(); A, B = nodo(), nodo(); dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.parent == n]:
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
def popa(modo):
    tilt = {"gancho": 24, "chaleco": 17, "hunde": 24, "loop": 24}[modo]; n = set_popa(tilt); p = J1(gesto="serio"); p.n.parent = None; cel((55, 0, -28))
    lej = modo in ("gancho", "loop"); camara(bpy.context.scene, (-.7, -4.2 if lej else -3.3, .55 if lej else 1.0), (0, 0, .78 if lej else 1.02), 34 if lej else 40, 3); hz = horizonte(); fijo = ren(n); base = noche(min(1500, max(700, hz)), 2); sl = math.tan(math.radians(tilt)); zb = 1.075 / math.cos(math.radians(tilt)) - .03
    def cuadro(u, t, D):
        f = base.copy(); r = math.sin(t * 2.2); kw = dict(mi=(-.42, .04, zb + .42 * sl), md=(.46, .04, zb - .46 * sl), ci=(-.9, .3, -.4), cd=(.9, .3, -.4), pi=(-.1, 0, .08 + .1 * sl), pd=(.1, 0, .08 - .1 * sl), di=((-.3, .6, -.5), (.6, 0, .3)), dd=((.3, .6, -.5), (-.6, 0, .3)))
        pr = 1. if (t % 2.7) < .1 else 0.
        if modo == "chaleco":
            a = math.sin(t * 9) * .5 + .5; kw.update(md=(.09 - .03 * a, -.24, 1.12 + .05 * a), cd=(.8, .1, -.8), dd=((-.8, -.2, .3), (0, -.3, 1)))
            kw["mi"] = K(u, (.0, (-.2, .3, 1.25)), (.3, (-.42, .04, zb + .42 * sl)))
            p.pose(pos=(K(u, (0, -.5), (.3, 0.)), K(u, (0, .3), (.28, -.09)), K(u, (0, .35), (.18, .4), (.34, 0))), cab=(12 * ss(u, .35, .5), 4 * r, 0), cejas=.8, ojos=(0, -1), parp=pr, **kw)
        else:
            sl_ = K(u, (.2, 0.), (.29, 1.), (.42, 1.), (.56, 0.)) if modo == "gancho" else 0.; pat = math.sin(t * 24) * sl_
            if sl_: kw.update(pi=(-.02 + .1 * pat, -.12 - .16 * pat, .02), pd=(.26 - .1 * pat, -.12 + .16 * pat, -.1), pie=(20 * pat, -20 * pat))
            p.pose(pos=(.1 * sl_, -.09 - .03 * sl_, -.2 * sl_), tr=(-3 + 2 * r, 4 + 10 * sl_, 0), cab=(K(u, (0, 0), (.45, 14)) if modo != "loop" else 0, -3 * r, K(u, (0, -22), (.4, 14), (1, 4)) if modo != "loop" else -22), cejas=1.1, ojos=(K(u, (0, -1), (.4, 1), (1, 0)), 0), boca=1.6 + r * .5, parp=pr, **kw)
        q = ren(p.n); pegar(f, fijo, 0); pegar(f, q, 5)
        z, dx, dy = 1.02, 0, 0
        if modo == "gancho": sube = K(u, (0, 1790), (.18, 1640), (1, 1190)); z = K(u, (0, 1.42), (.11, 1.0), (.2, 1.02), (.3, 1.2), (.5, 1.2), (1, 1.08)); dx, dy = temblor(t, 6 + 12 * ss(u, .19, .26) * (1 - ss(u, .3, .45)))
        elif modo == "hunde": sube = K(u, (0, 1500), (.5, 1000), (.8, 860), (1, 850)); dx, dy = temblor(t, 7 * (1 - ss(u, .5, .8))); z = 1.06
        elif modo == "loop": sube = 1790; z = K(u, (0, 1.0), (1, 1.42)); dx, dy = temblor(t, 5)
        else: sube = 1860; z = K(u, (0, 1.02), (1, 1.12)); dx, dy = temblor(t, 3)
        if sube < 1850:
            g = f.copy(); mar(g, sube - 10, (38, 58, 116), MB); m = np.clip((np.arange(H)[:, None] - sube - 13 * np.sin(np.arange(W)[None] / 60 + t * 4) - 7 * np.sin(np.arange(W)[None] / 23 - t * 5)) / 4, 0, 1)[..., None].astype(np.float32); f = f * (1 - m * .9) + g * m * .9; brillos(f, sube + 30, 40, 5, (170, 205, 245), t)
            xs = np.arange(0, W + 10, 10); ys = sube + 13 * np.sin(xs / 60 + t * 4) + 7 * np.sin(xs / 23 - t * 5); cv2.polylines(f, [np.int32(np.c_[xs, ys])], False, (245, 225, 195), 7, cv2.LINE_AA)
        f = cam2d(f, z, dx, dy, c=(540, 760)); vineta(f, .4)
        if modo == "gancho": f = letra(f, "TITANIC · 1912", 130, 88, AM, u * 9)
        if modo == "hunde": f = letra(f, "2:20 A. M.", 130, 110, AM, u * 6)
        return f
    return cuadro
def cabina(modo):
    n = set_cabina(); p = J1(chaleco=False, chef=False); g = nodo(); vaso(g); b = nodo(); solo([cap((0, 0, -.1), (0, 0, .06), .042)[0], cap((0, 0, .06), (0, 0, .11), .04, .016)[0], cap((0, 0, .11), (0, 0, .17), .016)[0]], tono("5b7a3a", "3f5a2c", "22341f"), .004, b); solo([cap((0, 0, -.07), (0, 0, .02), .0435)[0]], tono("e9d9b4", "c9b081", "866f58"), 0, b); limpia(); cel((48, 0, -38)); cer = modo == "cerca"
    camara(bpy.context.scene, (.1, -2.35, 1.5) if cer else (.15, -3.9, 1.3), (0, 0, 1.4) if cer else (.1, 0, 1.12), 42 if cer else 39, 4); fijo = ren(n); Z = .16; yag = px((0, 0, Z))[1]
    def cuadro(u, t, D):
        f = np.full((H, W, 3), (70, 62, 60), np.float32); pr = 1. if (t % 2.3) < .1 else 0.
        if cer:
            k = K(u, (0, 0.), (.3, 1.), (.62, 1.), (.85, 0.)); m = K(k, (0, (.17, -.34, 1.2)), (1, (.085, -.255, 1.44))); inc = 62 * k; p.pose(yaw=6, cab=(-16 * k, 0, 0), md=m, cd=(.9, 0, -.45), dd=((-.75, -.35, .2), (0, math.sin(math.radians(inc)) * .6, 1)), mi=(-.26, -.1, .9), cejas=.5 + .5 * k, parp=max(pr, .45 * k), boca=1.3, ojos=(.6 * (1 - k), 0))
            g.matrix_world = p.n.matrix_world @ Mx.Translation(p.mano("d").translation + V((-.035, -.03, .02))) @ Mx.Rotation(math.radians(inc), 4, 'X'); b.location = (9, 9, 9)
        else:
            k = K(u, (0, 0.), (.22, 1.), (.5, 1.), (.6, 0.)); q = K(u, (.6, 0.), (.74, 1.), (.95, 1.)); mi = K(q, (0, (-.12, -.34, 1.1)), (1, (-.07, -.25, 1.44))); inc = -58 * q
            p.pose(yaw=4, mi=mi, md=K(k, (0, (.26, -.25, 1.05)), (1, (.05, -.34, 1.33))), ci=(-.9, 0, -.45), cd=(.9, 0, -.3), di=((.75, -.35, .1), (0, .6 * q, 1)), dd=((-.75, -.35, -.1), (-.7 * k, 0, 1 - .6 * k)), cab=(12 * k - 14 * q, 0, 0), ojos=(0, -1 + q), cejas=.6, parp=max(pr, .5 * q), boca=1.2)
            g.matrix_world = p.n.matrix_world @ Mx.Translation(p.mano("i").translation + V((.035, -.03, .02))) @ Mx.Rotation(math.radians(-inc), 4, 'X'); b.matrix_world = p.n.matrix_world @ Mx.Translation(p.mano("d").translation + V((-.03, -.03, .03))) @ Mx.Rotation(math.radians(-105 * k), 4, 'Y')
        q_ = ren(p.n, g, b); pegar(f, fijo, 0)
        if not cer:
            if True:
                y0 = int(px((0, 1.45, Z))[1]); a = f.copy(); pegar(a, q_, 5); f2 = a.copy(); mar(f2, y0, (74, 120, 156), (28, 62, 100)); m = np.clip((np.arange(H)[:, None] - y0) / 4., 0, 1)[..., None] * .8; fondo = f * (1 - m) + f2 * m; rf = fondo.astype(np.float32); reflejo(rf, q_, yag, .3, t); brillos(rf, y0 + 10, 60, 8, (190, 225, 245), t)
                cu = q_.copy(); cu[int(yag):, :, 3] = 0; pegar(rf, cu, 5); f = rf
                for x in (-.1, .1): X, Y = px((x, 0, Z)); e = (t * .7 + (x > 0) * .4) % 1; cv2.ellipse(f, (int(X), int(Y)), (int(60 + 60 * e), int(13 + 12 * e)), 0, 0, 360, (235, 220, 200), 3, cv2.LINE_AA)
        else: pegar(f, q_, 5)
        f *= np.float32((.88, .95, 1.0)); f = cam2d(f, K(u, (0, 1.05), (1, 1.16 if cer else 1.12)), g=3 + 1.2 * math.sin(t * 1.1)); vineta(f, .5)
        if cer: f = letra(f, "¿BORRACHO?", 130, 120, AM, (u - .12) * 7)
        else: f = letra(f, "MEDIO VASO DE LICOR", 130, 96, AM, (u - .5) * 6)
        return f
    return cuadro
def presenta():
    n, m = set_panaderia(); p = Persona(chaleco=False, chef=True); c = nodo(); fundir([eli((0, 0, 0), (.13, .1, .07))], tono("f3dcae", "d2b482", "94785a"), vox=.012, g=.005, padre=c); limpia(); cel((50, 0, -30)); camara(bpy.context.scene, (0, -3.7, 1.5), (.0, 0, 1.28), 40, 0); A = ren(n); im = foto()
    def cuadro(u, t, D):
        f = np.full((H, W, 3), 200, np.float32); a = math.sin(t * 7); c.location = (.38, -.42, .96 + .008 * a); c.scale = (1 + .12 * a, 1, 1 - .16 * a); p.pose(pos=(.38, 0, 0), yaw=0, tr=(12 + 4 * a, 0, 0), mi=(-.11, -.42 - .04 * a, 1.03 - .02 * a), md=(.11, -.42 - .04 * a, 1.03 - .02 * a), di=((.2, -1, -.4), (.7, 0, .5)), dd=((-.2, -1, -.4), (-.7, 0, .5)), cab=(K(u, (.3, 8), (.45, -10)), 0, K(u, (.3, 0), (.45, -8))), cejas=K(u, (.3, 0), (.5, -.4)), parp=1. if (t % 2.1) < .1 else 0)
        pegar(f, A, 0); f = cv2.GaussianBlur(f, (0, 0), 2.5); pegar(f, ren(p.n, c, m), 4); f = cam2d(f, K(u, (0, 1.12), (1, 1.02))); vineta(f, .4)
        f = tarjeta(f, im, (300, 720), 360, 6, (u - .08) * 6); f = letra(f, "FOTO REAL", 975, 60, BL, (u - .18) * 7, 300); return letra(letra(f, "CHARLES JOUGHIN", 120, 104, AM, (u - .1) * 7), "33 AÑOS", 250, 78, BL, (u - .3) * 7)
    return cuadro
def panaderos():
    n = nodo(); bl = tono(*BLC); tablas(n, -2.4, 2.4, -3, 14); J.bloque((-1.75, 6, 1.4), (.08, 9, 1.5), bl, n, .008); J.bloque((1.75, 6, 1.4), (.08, 9, 1.5), bl, n, .008); J.bloque((0, 15, 1.4), (2, .1, 1.5), bl, n, .008); J.bloque((0, 6, 2.85), (1.9, 9, .05), bl, n, .008).visible_shadow = False
    for i in range(9): solo(eli((0, -1 + i * 1.7, 2.72), (.12, .12, .07)), plano("fff0c0"), .008, n); [J.bloque((s * 1.66, .6 + i * 1.7, 1.05), (.02, .4, 1.02), tono(*MAD), n, .008) for s in (-1, 1)]
    P = [Persona(chaleco=False, chef=True, gorro="chef", bigote=i % 2 == 0, pelo=[J.PEL, ("6a4a30", "4a3222", "2a1c16"), ("9a7440", "71532f", "3d2c1e")][i % 3], piel=[J.PIEL, ("f6c6a4", "d99f7e", "966050")][i % 2], fino=1.3 + .25 * (i > 1)) for i in range(5)]; B = [nodo() for _ in P]
    for b in B: [pan(c, b) for c in ((-.1, 0, 0), (.1, 0, 0), (0, 0, .11), (0, -.09, .03))]
    limpia(); cel((45, 0, -25)); camara(bpy.context.scene, (.35, -3.6, 1.35), (0, 0, 1.12), 34, -4); fijo = ren(n)
    def cuadro(u, t, D):
        f = np.full((H, W, 3), 90, np.float32); pegar(f, fijo, 0)
        for i in reversed(range(5)):
            y = 7.0 + i * 1.5 - t * 2.1; y = max(-2.6, y - 5.2)
            if y <= -2.5: B[i].location = P[i].n.location = (9, 40, 0); continue
            x = .42 * (-1) ** i; a = t * 1.75 * 2 * math.pi + i * 1.3; bo = .02 * abs(math.cos(a)); corre(P[i], t, 1.75, .24, i * 1.3, pos=(x, y, 0), tr=(-4, 0, 0), mi=(-.16, -.33, 1.0 + bo), md=(.16, -.33, 1.0 + bo), di=((.6, -.6, 0), (0, 0, 1)), dd=((-.6, -.6, 0), (0, 0, 1)), cejas=.8, cab=(0, 0, 10 * math.sin(a / 2))); B[i].location = (x, y - .36, 1.12 + bo)
        pegar(f, ren(*[p.n for p in P], *B), 4); f = cam2d(f, 1.05 + .05 * u, 0, 6 * math.sin(t * 11), g=1.5); vineta(f, .4); return letra(f, "13 PANADEROS", 130, 116, AM, (u - .3) * 7)
    return cuadro
def botes(modo):
    n = set_botes(); s = bpy.context.scene; L = nodo((1.28, 1.05, .28)); lancha(L); limpia(); p = J1(chaleco=True); cel((50, 0, -35)); G = []
    if modo != "vacio":
        for i, (x, y) in enumerate(((-.3, 1.9), (.28, 1.5), (-.28, .95), (.3, .45), (-.1, -.15))):
            e = extra(i * 2 if i != 3 else 5, falda=False, abrigo=False, chaleco=True); e.pose(pos=(1.28 + x, 1.05 + y - .9, -.62), yaw=random.Random(i).uniform(-70, 20), cejas=1, mi=(-.12, -.22, 1.05), md=(.12, -.22, 1.05)); sin_piernas(e); e.y0 = e.n.location.z; G.append(e)
    DM = [extra(k, chaleco=False) for k in ((0, 6) if modo == "avienta" else ())]; m = DM[0] if DM else None; ofi = [extra(k, chaleco=False, gorro="gorra", saco=("2f3a5e", "20284a", "111630")) for k in ((1, 3) if modo == "avienta" else ())]
    cu = nodo(); [solo([cap((1.28, y, .25 if modo != "vacio" else -1.5), (1.43, y, 2.4), .014)[0]], tono("d8c49a", "a8946e", "6a5c48"), .004, cu) for y in (-.9, 3.0)]
    cl = (-.15, -5.1, 1.65) if modo != "vacio" else (-1.0, -5.0, 1.6); camara(s, cl, (.25, 0, 1.0) if modo != "vacio" else (.1, 0, 1.05), 38, -2); hz = horizonte(); fijo = ren(n); base = mar(noche(hz, 4), hz, MA, MB); ma = p.n
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, hz, 50, 3, t=t); pr = 1. if (t % 2.4) < .1 else 0; baja = 0; m = DM[int(t / 1.9) % 2] if DM else None
        if modo == "avienta":
            c = (t % 1.9) / 1.9 if D > 3.2 else u; k = ss(c, .34, .5); v = max(0, (c - .46) / .36); X0 = p_x = -.62
            p.pose(pos=(X0, .1, 0), yaw=70, tr=(-8 + 30 * k, 0, 0), mi=K(k, (0, (-.16, -.38, 1.05)), (1, (-.2, -.5, 1.5))), md=K(k, (0, (.16, -.38, 1.05)), (1, (.2, -.5, 1.5))), pi=(-.1, -.28 * k, .08), pd=(.1, .2, .08), cejas=.2, boca=1.5, cab=(-8, 0, 0))
            for i, o in enumerate(ofi): o.pose(pos=(-1.35 - .35 * i, .5 + .9 * i, 0), yaw=60, mi=(-.25, -.4, 1.35 + .08 * math.sin(t * 9 + i)), md=(.2, -.35, 1.2), cejas=.8)
            br = dict(cejas=1.4, boca=3.2, mi=(-.42, -.15, 1.55 + .1 * math.sin(t * 17)), md=(.42, -.15, 1.55 - .1 * math.sin(t * 17)))
            if c < .4: m.pose(pos=(X0 + .52, -.02, .22 * ss(c, .1, .34)), rot=(0, 14 * ss(c, .1, .34), 20), **br)
            elif v < 1: m.pose(pos=(X0 + .52 + v * 1.45, .1, .3 + 2.9 * v * (1 - v) * .8 - .25 * v), rot=(0, 14 + 62 * math.sin(v * math.pi) , 20), pi=(-.1, -.2 * math.sin(t * 20), .2), pd=(.1, .2 * math.sin(t * 20), .2), **br)
            else: m.pose(pos=(1.33, .1, -.5 + .06 * math.exp(-8 * (v - 1)) * math.sin(40 * (v - 1))), yaw=0, cejas=1.2, boca=2, mi=(-.12, -.22, 1.05), md=(.12, -.22, 1.05))
            sin_piernas(m, c >= .4 and v >= 1); baja = -.05 * math.exp(-6 * max(0, v - 1)) * (v > 1)
        elif modo == "sin_el":
            baja = -2.6 * ss(u, .3, 1.15); p.pose(pos=(-.35, .0, 0), yaw=48, cab=(K(u, (.2, 0), (.8, 20)), 0, 0), ojos=(0, -.6), cejas=K(u, (.3, .2), (.6, 1)), mi=K(u, (.45, (-.24, -.05, .86)), (.6, (-.36, -.3, 1.55)), (.8, (-.32, -.3, 1.5)), (.95, (-.24, -.05, .86))), parp=pr)
        else:
            x = K(u, (0, -2.0), (.45, -.55)); qu = u >= .45
            if not qu: corre(p, t, 2.2, .3, pos=(x, 0, 0), yaw=85)
            else: p.pose(pos=(x, 0, 0), yaw=K(u, (.45, 85), (.6, 40), (.8, 10)), cab=(0, 0, K(u, (.5, 0), (.62, 40), (.8, -10))), mi=K(u, (.6, (-.26, -.05, .9)), (.78, (-.12, -.08, 1.62))), md=(.26, -.05, .9), di=((.4, .3, .8), (.6, -.3, 0)) if u > .7 else None, cejas=1.2, boca=2)
        L.location.z = .28 + baja - (9 if modo == "vacio" else 0)
        for e in G: e.n.location.z = e.y0 + baja
        dl = [L] + [e.n for e in G]; vol = modo == "avienta" and c >= .4
        detr = [o.n for o in ofi] + ([] if vol else [])
        pegar(f, fijo, 0); pegar(f, ren(cu, *[e.n for e in G], *([m.n] if vol else [])), 3)
        if modo != "vacio":
            q = ren(L); pegar(f, q, 0)
        pegar(f, ren(*detr, p.n, *([m.n] if m and not vol else [])), 5) if modo != "vacio" else pegar(f, ren(p.n), 5)
        if modo == "avienta": f = cam2d(f, 1.04 + .05 * u, *temblor(t, 3)); vineta(f, .4); f = letra(f, "¡LAS AVENTARON!", 130, 110, AM, (u - .45) * 8)
        elif modo == "sin_el": f = cam2d(f, K(u, (0, 1.02), (1, 1.2)), c=(420, 760)); vineta(f, .4); f = letra(f, "BOTE 10", 130, 116, AM, (u - .05) * 8); f = letra(f, "SIN ÉL", 265, 92, RO, (u - .62) * 8)
        else: f = cam2d(f, K(u, (0, 1.12), (1, 1.0))); vineta(f, .45); f = letra(f, "0 BOTES", 130, 140, RO, (u - .5) * 8)
        return f
    return cuadro
def sillas():
    n = nodo(); bl, ma = tono(*BLC), tono(*MAD); tablas(n, -2.3, 1.9, -5, 20); J.bloque((-2.2, 6, 1.35), (.08, 14, 1.4), bl, n, .008); J.bloque((0, 6, 2.86), (2.3, 14, .05), bl, n, .008)
    for i in range(12): J.bloque((0, -2 + i * 1.5, 2.76), (2.2, .05, .07), bl, n, .008)
    J.bloque((1.75, 6, .42), (.06, 14, .42), bl, n, .008); J.bloque((1.72, 6, .86), (.1, 14, .03), ma, n, .008); J.bloque((1.75, 6, 2.6), (.06, 14, .25), bl, n, .008)
    for i in range(10): J.bloque((1.75, -2.6 + i * 1.9, 1.6), (.07, .12, .8), bl, n, .008); solo(eli((-.2, .1 + i * 1.9, 2.66), (.1, .1, .06)), plano("fff0c0"), .008, n)
    for i in range(8): y = -.8 + i * 1.9; J.bloque((-2.1, y, 1.55), (.03, .42, .48), ma, n, .008); J.bloque((-2.075, y, 1.55), (.02, .36, .42), plano(CAL), n, .006)
    for y in (1.8, 3.2, 4.6): c = nodo((-1.5, y, .3), (0, 0, 90), n); J.silla(c)
    p = J1(); c = nodo(); J.silla(c); limpia(); cel((50, 0, -40), 3.2); camara(bpy.context.scene, (-1.0, -4.3, 1.45), (.45, 0, 1.25), 46, 3); so = next(o for o in bpy.data.objects if o.type == 'LIGHT'); so.data.use_shadow = False; fijo = ren(n); so.data.use_shadow = True; hz = horizonte(); base = mar(noche(hz, 1), hz, MA, MB)
    def cuadro(u, t, D):
        T = 1.15; i = int(t / T); c_ = (t % T) / T; f = base.copy(); brillos(f, hz, 50, 1, t=t); pegar(f, fijo, 0, tinte=(.9, .93, 1.0)); k = ss(c_, .30, .5); up = ss(c_, .0, .28); z = K(c_, (0, 1.0), (.28, 1.62), (.36, 1.62), (.5, 1.35), (1, 1.0)); fy = K(c_, (0, -.35), (.28, -.18), (.5, -.62), (1, -.35))
        p.pose(pos=(.35, 0, 0), yaw=72, tr=(K(c_, (0, 22), (.28, -10), (.5, 24), (1, 22)), 0, 0), mi=(-.24, fy, z), md=(.24, fy, z), ci=(-.8, .2, -.5), cd=(.8, .2, -.5), pi=(-.1, -.26, .08), pd=(.1, .2, .1), cejas=.4, boca=1.6, cab=(-6, 0, 0)); M = p.n.matrix_basis
        bpy.context.view_layer.update(); M = p.n.matrix_world.copy(); v = max(0., (c_ - .44) / .56)
        if v <= 0: c.matrix_world = M @ Mx.Translation((0, fy - .3, z + .13)) @ Mx.Rotation(math.radians(K(c_, (0, 50), (.28, -8), (.44, 25))), 4, 'X')
        else: c.matrix_world = M @ Mx.Translation((0, -.8 - 3.4 * v, 1.55 + .9 * v - 3.6 * v * v)) @ Mx.Rotation(math.radians(25 + 250 * v), 4, 'X')
        q = ren(p.n, c) if v < .28 else ren(p.n); sombra(f, px((.35, 0, 0)), 200); pegar(f, q, 5); f = cam2d(f, 1.03 + .06 * u, *temblor(t, 3 * (v > 0) * (1 - min(1, v * 3)))); vineta(f, .4)
        return letra(f, f"{min(50, int(50 * min(1, max(0, (u - .3) / .55)) ** 1.3)) if u > .3 else 1} SILLAS", 130, 130, AM, (u - .28) * 8)
    return cuadro
def caen():
    n = nodo(); neg, bl = tono(*NEG), tono(*BLC); J.bloque((-3.3, 40, 1.0), (1.6, 48, 3.1), neg, n, .014); J.bloque((-3.25, 40, 5.4), (1.6, 48, 1.4), bl, n, .014); J.bloque((-1.68, 40, 4.08), (.03, 48, .05), plano("dcae5a"), n, 0)
    for i in range(45): J.bloque((-1.64, -3 + i * 1.1, 5.35), (.03, .36, .42), plano(CAL), n, .01)
    for i in range(60):
        for z in (2.9, 1.9): solo(eli((-1.7, -3 + i * .9, z), (.03, .13, .13)), plano("ffd58a"), .01, n)
    C = [nodo() for _ in range(6)]; [J.silla(c) for c in C]; limpia(); cel((50, 0, -40), 3.2); camara(bpy.context.scene, (.55, -6.5, 1.5), (-.1, 0, 2.0), 32, 0); hz = horizonte(); fijo = ren(n); base = mar(noche(hz, 9), hz, MA, MB); R = random.Random(4); Z = [(R.uniform(-.9, 1.1), R.uniform(-2.2, 2.2), R.uniform(0, 360), i * .33 - .5) for i in range(6)]
    def cuadro(u, t, D):
        f = base.copy(); wl = px((0, 4, 0))[1]; fj = fijo.copy(); fj[int(wl):, :, 3] = 0; q = fijo.copy(); reflejo(f, q, wl, .3, t); pegar(f, fj, 0); brillos(f, hz, 90, 4, t=t); A = []; Bf = []
        for c, (x, y, g, t0) in zip(C, Z):
            d = t - t0; h = 5.2 - 4.9 * d * d
            if d < 0: c.location = (0, 60, 0); continue
            if h > 0: c.location = (-1.4 + (x + 1.4) * min(1, d), y, h); giro(c, (g + 210 * d, 40 * d, g)); A.append(c)
            else: e = d - (5.2 / 4.9) ** .5; c.location = (x, y, -.02 + .06 * math.sin(3 * t + g)); giro(c, (6 * math.sin(2 * t + g), 8 * math.sin(1.7 * t), g + 9 * t)); Bf.append((c, e, x, y))
        for c, e, x, y in sorted(Bf, key=lambda b: -b[3]):
            X, Y = px((x, y, 0)); esc = 5.5 / (y + 6.5); pegar(f, ren(c), 3)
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
    solo([cap((-1.2, 11, 0), (-1.2, 12, 8), 1.1)[0]], tono("d99a4e", "ad6d33", "643a2c"), .02, n); P = [extra(i, chaleco=i % 3 != 0) for i in range(8)]; j = J1(fino=1.2); limpia(); cel((48, 0, -30)); camara(bpy.context.scene, (0, -4.4, 1.5), (0, 0, 1.1), 30); fijo = ren(n); hz = horizonte(); base = mar(noche(hz, 12), hz, MA, MB); R = random.Random(2); Q = [(R.uniform(-1.6, 1.4), 1.0 + i * .72, R.uniform(0, 6), R.uniform(2.3, 2.9)) for i in range(9)]
    def cuadro(u, t, D):
        k = ss(u, .55, .75); f = base.copy(); pegar(f, fijo, 0)
        for i, p in enumerate(P + [j]):
            x, y, fa, v = Q[i]; y2 = y - min(t, .62 * D) * 1.35; xx = x * (1 - .55 * k) + (.75 + .1 * (i % 3)) * k
            if k < .05: corre(p, t, v, .36, fa, pos=(x, y2, 0), yaw=0, cejas=1.3, boca=2.6)
            else: b = t * 13 + fa; p.pose(pos=(xx, y2, 0), rot=(0, 16 * k + 5 * math.sin(b), 25 * (i % 3 - 1)), mi=(-.42, -.2, 1.45 + .12 * math.sin(b)), md=(.45, -.2, 1.35 + .12 * math.cos(b)), pi=(-.2, -.1, .08), pd=(.25, .1, .08), cejas=1.5, boca=3.2)
        pegar(f, ren(*[p.n for p in P], j.n), 4); q_ = temblor(t, 5 + 8 * k * (1 - ss(u, .8, 1))); f = cam2d(f, 1.12 + .22 * k, q_[0] - 230 * k, q_[1], g=-3 - 13 * k); vineta(f, .45); return f
    return cuadro
def agua(modo):
    q0 = np.random.default_rng(3); HIELO = sum(cv2.resize(q0.random((a * 2, a)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) * b for a, b in ((14, .16), (40, .1), (120, .06)))
    p = J1(gesto="serio"); limpia(); cel((58, 0, 45)); camara(bpy.context.scene, (0, -2.75, 1.62) if modo == "frio" else (0, -4.6, 1.7), (0, 0, 1.36) if modo == "frio" else (0, 0, 1.3), 50, 0); wl = 860 if modo == "frio" else 900; N = noche(wl, 5); est = estrellas(np.zeros((H, W, 3), np.float32), 420, .5, 8)
    def cuadro(u, t, D):
        s = math.sin(t * 5.2); tr = math.sin(t * 46) * .5; bob = .03 * math.sin(t * 2.1); al = K(u, (.15, 0), (1, 1)) if modo == "horas" else 0
        p.pose(pos=(0, 0, bob), yaw=8 + 4 * math.sin(t * .9), mi=(-.42 - .06 * s, -.3 - .05 * math.cos(t * 5.2), 1.16), md=(.42 + .06 * s, -.3 + .05 * math.cos(t * 5.2), 1.16), ci=(-.8, .4, -.4), cd=(.8, .4, -.4), di=((-.5, -.9, .1), (.8, 0, .6)), dd=((.5, -.9, .1), (-.8, 0, .6)), cab=(-6 + tr, tr, 12 * math.sin(t * .7)), cejas=1.1, boca=1.1 + .5 * (int(t * 12) % 2), parp=1. if (t % 1.9) < .12 else (.35 if modo == "horas" else .1), ojos=(math.sin(t * .8), 0))
        ca = tuple(a + (b - a) * al for a, b in zip(MA, (150, 124, 140))); cb = tuple(a + (b - a) * al for a, b in zip(MB, (26, 38, 82)))
        if modo == "frio": f = N.copy()
        else:
            f = degradado(W, H, [(0, tuple(a + (b - a) * al for a, b in zip((5, 7, 24), (40, 52, 108)))), (.25, tuple(a + (b - a) * al for a, b in zip((15, 21, 58), (92, 92, 142)))), (wl / H, tuple(a + (b - a) * al for a, b in zip((44, 58, 108), (228, 164, 134)))), (1, (0, 0, 0))]); f += cam2d(est, 1.5, g=-46 * u, c=(540, 860)) * (1 - al)
        mar(f, wl, ca, cb); brillos(f, wl, 110, 6, tuple(a + (b - a) * al for a, b in zip((120, 160, 215), (250, 200, 180))), t); q = ren(p.n); A = px((0, 0, 1.13))[1]; ti = (1.0 + .06 * (1 - al), .94, .86 + .1 * al); f = flota(f, q, A, t, wl, tinte=ti)
        if modo == "frio":
            X, Y = px((0, -.12, 1.49 + bob)); e = (t % 1.5) / 1.5
            for k in range(5): c_ = np.zeros((H, W, 3), np.float32); cv2.circle(c_, (int(X + 90 * e + 26 * k * e), int(Y - 60 * e - 13 * k)), int(16 + 38 * e), (90, 84, 76), -1); f += cv2.GaussianBlur(c_, (0, 0), 14) * (1 - e) * .55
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
def hombres(n, k, fino=1.7): return [extra(2 * i + 1, abrigo=False, chaleco=i % 3 > 0, gorro=[None, "gorra", None, "bombin"][i % 4], fino=fino) for i in range(k)]
def bote_lejos():
    n = nodo(); volteado(n); P = hombres(n, 9); limpia(); cel((60, 0, 55)); camara(bpy.context.scene, (0, -13, 1.35), (0, 0, 1.25), 44); p = J1(fino=1.2); hz = horizonte(); base = degradado(W, H, [(a if a < .5 else hz / H if a < 1 else 1, c) for a, c in ALBA]); estrellas(base, 60, .2, 8); R = random.Random(5); Q = [(-2.9 + i * .72, R.uniform(-.3, .35), R.uniform(-40, 40), R.uniform(0, 6)) for i in range(9)]
    def cuadro(u, t, D):
        f = base.copy(); mar(f, hz, MC, MD); brillos(f, hz, 100, 9, BR, t); n.rotation_euler = (0, math.radians(1.3 * math.sin(t * 1.4)), 0)
        for q, (x, y, g, a) in zip(P, Q): q.pose(pos=(x, y, .22 + .05 * (1 - (x / 3.4) ** 2) + x * -.0225 * math.sin(t * 1.4)), rot=(3 * math.sin(t * 1.1 + a), 5 * math.sin(t * 1.4 + a) * .7, g), cejas=1, mi=(-.12, -.2, 1.1), md=(.12, -.2, 1.12))
        A = px((0, -1, -.05))[1]; q = ren(n, *[x.n for x in P]); f = flota(f, q, A, t, hz, borde=4, ondas=False)
        p.pose(pos=(.1, -9.6 + .5 * u, -1.05 + .02 * math.sin(t * 2)), yaw=176, mi=(-.42, -.35, 1.25 + .06 * math.sin(t * 5)), md=(.42, -.35, 1.25 - .06 * math.sin(t * 5))); q = ren(p.n); Aq = px((.1, -9.6 + .5 * u, .06))[1]; f = flota(f, q, Aq, t, hz); f = cam2d(f, K(u, (0, 1.0), (1, 1.12)), c=(540, 760)); vineta(f, .4); return letra(f, "AMANECE", 130, 120, AM, (u - .05) * 8)
    return cuadro
def bote_cerca(modo):
    n = nodo((3.7, .3, .18)); volteado(n); loc = lambda o, y, P: tuple(Mx.Rotation(math.radians(-y), 3, 'Z') @ (V(P) - V(o))); P = hombres(n, 4, 1.3) if modo == "empuja" else hombres(n, 3, 1.3); co = Persona(saco=("f1eee6", "c6cad8", "7a819f"), chaleco=True, pelo=("6a4a30", "4a3222", "2a1c16"), piel=("f6c6a4", "d99f7e", "966050"), bigote=False, gorro=None); p = J1(); limpia(); cel((58, 0, 40)); camara(bpy.context.scene, (-.4 if modo == "empuja" else -.1, -5.4, 1.5), (-.12 if modo == "empuja" else .2, 0, .95), 42 if modo == "empuja" else 50); hz = horizonte(); base = degradado(W, H, [(a if a < .5 else hz / H if a < 1 else 1, c) for a, c in ALBA]); mar(base, hz, MC, MD)
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, hz, 100, 9, BR, t); b = .015 * math.sin(t * 1.6)
        for i, q in enumerate(P[1:] if modo == "empuja" else P): q.pose(pos=(1.25 + .62 * i, .55 + .15 * (i % 2), .5 + b), yaw=-30 + 20 * i, cejas=.9, mi=(-.12, -.2, 1.1), md=(.12, -.2, 1.12), tr=(4 * math.sin(t + i), 0, 0))
        if modo == "empuja":
            k = K(u, (.36, 0.), (.47, 1.), (.72, 1.), (.92, 0.)); g = K(u, (0, 0.), (.35, 1.), (.5, 1.), (.62, -.9)); a = P[0]; o = (.68, .22, .4 + b); a.pose(pos=o, yaw=-62, cad=(0, 0, -.42), tr=(34 + 12 * k, 0, 0), mi=K(k, (0, (-.2, -.4, .85)), (1, loc(o, -62, (.24, .06, .84)))), md=K(k, (0, (.2, -.4, .85)), (1, loc(o, -62, (.27, -.16, .84)))), pi=(-.16, -.05, .1), pd=(.16, .1, .1), cejas=-1.2, boca=2.5, cab=(-10, 0, 0))
            x = -.2 + .2 * max(0, g) - .26 * ss(u, .47, .75) - .25 * ss(u, .5, .7); z = -1.02 + .24 * max(0, g) - .2 * ss(u, .5, .62) + .16 * ss(u, .72, .95); p.pose(pos=(x, -.12, z), rot=(0, 10 * g - 16 * ss(u, .48, .62) * (1 - ss(u, .75, .95)), 62), mi=K(g, (0, (-.3, -.35, 1.2)), (1, (-.18, -.52, 1.42))), md=K(g, (0, (.3, -.35, 1.2)), (1, (.18, -.52, 1.42))), cejas=1.3, boca=2.4)
            co.n.location = (0, 60, 0); dl = [a.n]
        else:
            k = ss(u, .28, .52); s = math.sin(t * 5) * .02; o = (.68, .22, .42 + b); j_ = (-.3, -.12, -.9 + s); M_ = V((.17, -.05, .86 + s)); co.pose(pos=o, yaw=-66, cad=(0, -.02, -.44), tr=(46, 0, 0), pi=(-.16, -.2, .1), pd=(.16, .2, .1), ri=(-.4, -1, .3), rd=(.4, -1, .3), md=(.24, -.4, .7), mi=K(k, (0, (-.18, -.35, 1.0)), (1, loc(o, -66, M_ + V((.055, .02, .03))))), di=(loc((0, 0, 0), -66, (-1, -.35, -.3)), (0, 0, 1)), cejas=.7, boca=2, cab=(-34, 0, 0))
            p.pose(pos=j_, yaw=62, tr=(8, 0, 0), md=K(k, (0, (.35, -.3, 1.2)), (1, loc(j_, 62, M_ - V((.055, 0, .03))))), mi=(-.38, -.25, 1.2), cd=(.8, .2, -.5), dd=(loc((0, 0, 0), 62, (1, .2, .35)), (0, 0, 1)), cejas=1.2, boca=1.6, cab=(-14, 0, 0)); dl = [co.n]
        q = ren(n, *[x.n for x in P], *([co.n] if modo != "empuja" else [])); A = px((0, -.2, .1))[1]; f = flota(f, q, A, t, hz, borde=4, ondas=False); Aq = px((-.2, -.2, .1))[1]; f = flota(f, ren(p.n), Aq, t, hz)
        if modo == "empuja" and .5 < u < .8:
            e = (u - .5) * D; X, Y = px((p.n.location.x, -.12, .13))
            for kk in range(22): a = kk / 22 * math.pi; r = 420 * e ** .6 * (.5 + .5 * ((kk * 37) % 10) / 10); cv2.circle(f, (int(X + math.cos(a) * r), int(Y - math.sin(a) * r + 700 * e * e)), max(1, int(14 * (1 - e))), (255, 240, 225), -1, cv2.LINE_AA)
        f = cam2d(f, 1.04 + (.1 * u if modo == "empuja" else .3 * ss(u, .3, 1)), *temblor(t, 9 * (modo == "empuja") * ss(u, .48, .52) * (1 - ss(u, .6, .8))), c=(540, 850)); vineta(f, .4); return letra(f, "¡LO EMPUJARON!", 130, 112, RO, (u - .5) * 8) if modo == "empuja" else letra(f, "ISAAC MAYNARD", 130, 104, AM, (u - .3) * 8)
    return cuadro
def ciencia():
    p = J1(chaleco=False); g = nodo(); vaso(g); limpia(); cel((55, 0, -35)); camara(bpy.context.scene, (0, -2.55, 1.42), (0, 0, 1.27), 44)
    def cuadro(u, t, D):
        k = ss(u, .28, .75); f = degradado(W, H, [(0, (16, 22, 60)), (.6, (30, 44, 104)), (1, (10, 16, 48))]); p.pose(yaw=4, md=(.24, -.34, 1.2), cd=(.8, 0, -.6), dd=((-.7, -.4, .2), (0, 0, 1)), mi=(-.26, -.05, .87), cab=(math.sin(t * 40) * .8 * k, 0, 5), cejas=.3 + .9 * k, boca=1.3 + .6 * k * (int(t * 12) % 2), parp=1. if (t % 2.2) < .1 else 0)
        bpy.context.view_layer.update(); g.matrix_world = p.n.matrix_world @ Mx.Translation(p.mano("d").translation + V((-.035, -.03, .02))); q = ren(p.n, g); a = q[..., 3]; bo = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4)), (0, 0), 16), (W, H)).astype(np.float32)[..., None] / 255.; f += bo * np.float32((40, 110, 255)) * (1.15 - .95 * k)
        y = np.arange(H)[:, None]; fr = np.clip((y - (1500 - 1300 * k)) / 260, 0, 1); lu = cv2.cvtColor(q[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.; ca = np.stack([40 + 60 * lu, 70 + 140 * lu, 190 + 65 * lu], -1); hi = np.stack([150 + 105 * lu, 70 + 165 * lu, 25 + 150 * lu], -1); c = ca * (1 - fr[..., None]) + hi * fr[..., None]; w = ss(u, .12, .3); q[..., :3] = np.clip(q[..., :3] * (1 - w * .8) + c * w * .8, 0, 255)
        R = random.Random(3)
        for i in range(26):
            e = (t * .55 + R.random()) % 1; s = R.choice((-1, 1)); X = 540 + s * (150 + 330 * e); Y = R.uniform(600, 1300) - 170 * e; b_ = (1 - e) * w; cv2.circle(f, (int(X), int(Y)), int(6 + 15 * (1 - e)), (60 * b_ + 60 * (1 - b_), 150 * b_ + 40 * (1 - b_), 255 * b_ + 30 * (1 - b_)), -1, cv2.LINE_AA)
        pegar(f, q, 5); f = cam2d(f, 1.0 + .1 * u); vineta(f, .4); f = letra(f, "EL ALCOHOL", 120, 96, BL, (u - .02) * 8); return letra(f, "ENFRÍA MÁS RÁPIDO", 235, 96, AZ, (u - .45) * 8) if u > .45 else letra(f, "¿LO SALVÓ?", 235, 96, AM, (u - .06) * 8)
    return cuadro
TOMAS = [lambda: popa("gancho"), lambda: cabina("cerca"), presenta, panaderos, lambda: botes("avienta"), lambda: botes("sin_el"), lambda: cabina("lejos"), lambda: botes("vacio"), sillas, caen, rompe, gente, lambda: popa("chaleco"), lambda: popa("hunde"), lambda: agua("frio"), lambda: agua("horas"), bote_lejos, lambda: bote_cerca("empuja"), lambda: bote_cerca("mano"), ciencia, lambda: popa("loop")]
if __name__ == "__main__":
    PR = os.environ.get("PRUEBA")
    if PR:
        ant = None
        for x in PR.split(","):
            i, u = x.split(":"); i, u = int(i), float(u)
            if i != ant: escena(W, H, MU); fn = TOMAS[i](); ant = i
            import time; t0 = time.time(); D = 4.0; f = fn(u, u * D, D); cv2.imwrite(f"{OUT}/p{i:02d}_{int(u * 100):02d}.jpg", np.clip(f, 0, 255).astype(np.uint8), [1, 92]); print("ok", i, u, round(time.time() - t0, 1), flush=True)
    else:
        T = json.load(open("out/tiempos.json")); I = T["inicios"] + [T["total"]]; I[0] = 0; ant = None
        for k in range(int(os.environ["A"]), int(os.environ["B"]) + 1):
            t = k / FPS; i = max(j for j in range(len(TOMAS)) if I[j] <= t + 1e-6)
            if i != ant: escena(W, H, MU); fn = TOMAS[i](); ant = i
            D = I[i + 1] - I[i]; f = fn(min(1, (t - I[i]) / D), t - I[i], D); cv2.imwrite(f"{OUT}/f_{k:04d}.jpg", np.clip(f, 0, 255).astype(np.uint8), [1, 93])
