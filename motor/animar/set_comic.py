"""Escenarios cómic: colores planos con tinta, luz con color, trama de puntos. Todo hecho por código, sin marcas."""
import bpy, math, os, random, cv2, numpy as np
from mathutils import Vector as V, Matrix as Mx
W, H = int(os.environ.get("ANCHO", 720)), int(os.environ.get("ALTO", 1280)); S = lambda: bpy.context.scene; ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); hx = lambda c: tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)); lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c); MAT = {}; TIN = [.012]
def limpia():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for b in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras, bpy.data.materials, bpy.data.images, bpy.data.curves):
        for x in list(b):
            if not x.users: b.remove(x)
    MAT.clear(); s = S(); s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = int(os.environ.get("MUESTRAS", 14)); s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = W, H; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.compression = 5
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(c); s.camera = c; c.data.clip_start = .02
def mat(col, luz=0., clave=None):
    """color plano con sombra dura; luz>0 = brilla sola"""
    k = (col, luz, clave)
    if k in MAT: return MAT[k]
    m = bpy.data.materials.new("p_" + col); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, K = t.nodes.new, t.links; c = (*lin(hx(col)), 1); em = N('ShaderNodeEmission'); ou = N('ShaderNodeOutputMaterial'); K.new(em.outputs[0], ou.inputs[0]); MAT[k] = m
    if luz: em.inputs[0].default_value = c; em.inputs[1].default_value = luz; return m
    df = N('ShaderNodeBsdfDiffuse'); sr = N('ShaderNodeShaderToRGB'); K.new(df.outputs[0], sr.inputs[0]); se = N('ShaderNodeSeparateColor'); se.mode = 'HSV'; K.new(sr.outputs[0], se.inputs[0]); r = N('ShaderNodeValToRGB'); r.name = "sombra"; e = r.color_ramp.elements; e[0].position, e[0].color = .10, (.42, .33, .55, 1); e[1].position, e[1].color = .13, (.80, .74, .80, 1); q = e.new(.34); q.color = (.80, .74, .80, 1); q = e.new(.37); q.color = (1, .98, .94, 1); K.new(se.outputs[2], r.inputs[0])
    mx = N('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .001; K.new(se.outputs[2], mx.inputs[0]); cb = N('ShaderNodeCombineXYZ'); [K.new(mx.outputs[0], cb.inputs[i]) for i in range(3)]; dv = N('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; K.new(sr.outputs[0], dv.inputs[0]); K.new(cb.outputs[0], dv.inputs[1])
    def mul(a, b, f=1.):
        q = N('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.clamp_result = False; q.inputs[0].default_value = f
        for i, x in ((6, a), (7, b)): K.new(x, q.inputs[i]) if hasattr(x, 'links') else setattr(q.inputs[i], 'default_value', x)
        return q.outputs[2]
    gl = N('ShaderNodeRGB'); gl.name = "ambiente"; gl.outputs[0].default_value = (1, 1, 1, 1); K.new(mul(mul(mul(c, r.outputs[0]), dv.outputs[0], .8), gl.outputs[0]), em.inputs[0]); return m
def tinta_mat():
    k = bpy.data.materials.get("tinta_set")
    if not k: k = bpy.data.materials.new("tinta_set"); k.use_nodes = True; k.node_tree.nodes.clear(); e = k.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.008, .006, .016, 1); q = k.node_tree.nodes.new('ShaderNodeOutputMaterial'); k.node_tree.links.new(e.outputs[0], q.inputs[0]); k.use_backface_culling = True; k.use_backface_culling_shadow = True
    return k
def obj(nom, vs, fs, m, padre=None, tinta=None, suave=False, bisel=0.):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); o = bpy.data.objects.new(nom, me); S().collection.objects.link(o); o.parent = padre; me.materials.append(m)
    if suave: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if bisel: b = o.modifiers.new("b", 'BEVEL'); b.width = bisel; b.segments = 2
    t = TIN[0] if tinta is None else tinta
    if t: me.materials.append(tinta_mat()); q = o.modifiers.new("t", 'SOLIDIFY'); q.thickness = t; q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = 1
    return o
def caja(c, r, m, padre=None, tinta=None, bisel=.012, nom="caja"):
    m = mat(m) if isinstance(m, str) else m; vs = [(c[0] + sx * r[0], c[1] + sy * r[1], c[2] + sz * r[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; return obj(nom, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, padre, tinta, bisel=min(bisel, min(r) * .6))
def torno(perfil, c, m, padre=None, n=28, tinta=None, eje='z'):
    m = mat(m) if isinstance(m, str) else m; vs, fs = [], []; k = len(perfil)
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, z in perfil: p = (r * math.cos(a), r * math.sin(a), z); p = p if eje == 'z' else (p[0], -z, p[1]) if eje == 'y' else (z, p[0], p[1]); vs.append((c[0] + p[0], c[1] + p[1], c[2] + p[2]))
    for i in range(n):
        for j in range(k - 1): a, b = i * k + j, ((i + 1) % n) * k + j; fs.append((a, b, b + 1, a + 1))
    fs += [tuple(i * k for i in range(n))[::-1], tuple(i * k + k - 1 for i in range(n))]; return obj("torno", vs, fs, m, padre, tinta, suave=True)
def cil(c, r, h, m, padre=None, tinta=None, eje='z', n=28): return torno([(r * .94, -h / 2), (r, -h / 2 + r * .06), (r, h / 2 - r * .06), (r * .94, h / 2)], c, m, padre, n, tinta, eje)
def bola(c, r, m, padre=None, tinta=None, ap=1.): return torno([(max(1e-4, r * math.sin(math.pi * i / 12)), -r * ap * math.cos(math.pi * i / 12)) for i in range(13)], c, m, padre, 24, tinta)
def plano(c, rx, rz, m, padre=None, eje='y'):
    m = mat(m) if isinstance(m, str) else m; vs = [(c[0] + a * rx, c[1], c[2] + b * rz) if eje == 'y' else (c[0] + a * rx, c[1] + b * rz, c[2]) if eje == 'z' else (c[0], c[1] - a * rx, c[2] + b * rz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return obj("plano", vs, [(0, 1, 2, 3)], m, padre, 0)
def tubo(ps, r, m, padre=None, tinta=None):
    cu = bpy.data.curves.new("t", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; q = cu.splines.new('POLY'); q.points.add(len(ps) - 1)
    for a, b in zip(q.points, ps): a.co = (*b, 1)
    o = bpy.data.objects.new("tubo", cu); S().collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); vs = [v.co[:] for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); return obj("tubo", vs, fs, mat(m) if isinstance(m, str) else m, padre, tinta, suave=True)
def nodo(p=(0, 0, 0), rz=0., padre=None): o = bpy.data.objects.new("nodo", None); S().collection.objects.link(o); o.location = p; o.rotation_euler = (0, 0, math.radians(rz)); o.parent = padre; return o
def ladrillos(c, rx, rz, a="8a4438", b="a9573f", c_="6f3530", junta="3a2430", padre=None, h=.11, l=.30, seed=1, huecos=()):
    """muro de ladrillo de frente (-y): fondo de junta + ladrillos de tres tonos en mallas únicas"""
    r = random.Random(seed); G = {a: ([], []), b: ([], []), c_: ([], [])}; 
    if huecos:
        a0, a1, _, b1 = huecos[0]; [plano(((p + q) / 2, c[1], (u + v) / 2), (q - p) / 2, (v - u) / 2, junta, padre) for p, q, u, v in ((c[0] - rx, a0, c[2] - rz, c[2] + rz), (a1, c[0] + rx, c[2] - rz, c[2] + rz), (a0, a1, b1, c[2] + rz))]
    else: plano(c, rx, rz, junta, padre)
    z = c[2] - rz; f = 0
    while z < c[2] + rz:
        x = c[0] - rx - (l / 2 if f % 2 else 0)
        while x < c[0] + rx:
            x0, x1 = max(c[0] - rx, x + .008), min(c[0] + rx, x + l - .008); z0, z1 = z + .008, min(c[2] + rz, z + h - .008)
            if x1 - x0 > .02 and z1 > z0 and not any(hx0 < (x0 + x1) / 2 < hx1 and hz0 < (z0 + z1) / 2 < hz1 for hx0, hx1, hz0, hz1 in huecos):
                vs, fs = G[r.choice((a, a, a, b, c_))]; i = len(vs); y = c[1] - .02 - r.random() * .008; vs += [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; fs.append((i, i + 1, i + 2, i + 3))
            x += l
        z += h; f += 1
    for k, (vs, fs) in G.items(): vs and obj("lad", vs, fs, mat(k), padre, 0)
def sol(rot, e=3.2, col=(1, 1, 1), ang=.02): o = bpy.data.objects.new("sol", bpy.data.lights.new("sol", 'SUN')); o.data.energy = e; o.data.angle = ang; o.data.color = col; o.rotation_euler = [math.radians(a) for a in rot]; S().collection.objects.link(o); return o
def foco(p, a, e, col=(1, .75, .45), ang=80, r=.05): o = bpy.data.objects.new("foco", bpy.data.lights.new("foco", 'SPOT')); o.data.energy = e; o.data.color = col; o.data.spot_size = math.radians(ang); o.data.spot_blend = .3; o.data.shadow_soft_size = r; o.location = p; o.rotation_euler = (V(a) - V(p)).to_track_quat('-Z', 'Y').to_euler(); S().collection.objects.link(o); return o
def punto(p, e, col=(1, .75, .45), r=.1): o = bpy.data.objects.new("punto", bpy.data.lights.new("punto", 'POINT')); o.data.energy = e; o.data.color = col; o.data.shadow_soft_size = r; o.location = p; S().collection.objects.link(o); return o
def ambiente(sombra=(.42, .33, .55), borde=(.10, .85, 1.), dire=(.80, .25, .55), todo=(1, 1, 1)):
    """mismo clima para personajes y escenario: color de las sombras, del filo de luz y tinte general"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.name == "sombra": n.color_ramp.elements[0].color = (*sombra, 1)
            elif n.name == "borde_col": n.outputs[0].default_value = (*borde, 1)
            elif n.name == "borde_dir": n.inputs[1].default_value = V(dire).normalized()
            elif n.name == "ambiente": n.outputs[0].default_value = (*todo, 1)
def camara(p, t, lente=45, giro=0.): c = S().camera; c.location = p; c.rotation_euler = ((V(t) - V(p)).to_track_quat('-Z', 'Y') @ Mx.Rotation(math.radians(giro), 3, 'Z').to_quaternion()).to_euler(); c.data.lens = lente; c.data.sensor_width = 24; c.data.sensor_fit = 'HORIZONTAL'
def render(): S().render.filepath = f"/tmp/_r{os.getpid()}.png"; bpy.ops.render.render(write_still=True); return cv2.imread(S().render.filepath, -1)
# ---------- 2D
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); E_ = W / 720; BGR = lambda c: np.float32([int(c[i:i + 2], 16) for i in (4, 2, 0)])
def grad(a, b, k=1.): t = ((yy / H) ** k)[..., None]; return BGR(a) * (1 - t) + BGR(b) * t
def trama(f, col, y0=.45, y1=1., paso=16, m=None, inv=False):
    p = paso * E_; d = (((xx + yy) % p - p / 2) ** 2 + ((xx - yy) % p - p / 2) ** 2); q = np.clip((yy / H - y0) / (y1 - y0), 0, 1); q = 1 - q if inv else q; q = q if m is None else m; r2 = q * (p * .62) ** 2; a = np.clip((r2 - d) / (2.2 * p) + .5, 0, 1) * (q > .01); f += (BGR(col) - f) * a[..., None]; return f
def rayos(f, cx, cy, n=12, k=.14, t=0.): a = np.arctan2(yy - cy * H, xx - cx * W) + t; w = np.clip(np.sin(a * n) * 14, 0, 1); f *= (1 - k * w)[..., None]; return f
def junta(f, r, blanco=0, col=(255, 255, 255)):
    a = r[..., 3:].astype(np.float32) / 255
    if blanco: k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * blanco + 1,) * 2); m = cv2.GaussianBlur(cv2.dilate(r[..., 3], k), (0, 0), .8).astype(np.float32)[..., None] / 255; f = f * (1 - m) + np.float32(col) * m
    return f * (1 - a) + r[..., :3].astype(np.float32) * np.minimum(1, a + (a < .999) * 0) if False else f * (1 - a) + r[..., :3].astype(np.float32) * a
def brillo(f, u=205, k=.5, s=14): g = np.clip(f - u, 0, 60) * (255 / 60); q = cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.resize(cv2.GaussianBlur(q, (0, 0), s * E_ / 4), (W, H)); return f + q * k
def acaba(f, vin=.38, col=None, k=0.): 
    f = f * (1 - vin * np.clip(((xx / W - .5) ** 2 * 1.7 + (yy / H - .48) ** 2 * 1.5) * 1.9, 0, 1))[..., None]
    if col: f = f * (1 - k) + f * (BGR(col) / 255) * 1.25 * k
    return np.clip(f, 0, 255)
from PIL import Image, ImageDraw, ImageFont
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Anton-Regular.ttf")
def letrero(f, t, cx, cy, tam, col="ffe14a", borde="120c1e", giro=-8., k=1., sombra="d3202a"):
    """onomatopeya de cómic que entra de golpe (k = 0-1 tiempo de entrada)"""
    if k <= 0: return f
    e = 1 + .55 * (1 - min(1, k)) ** 2 if k < 1 else 1.; z = int(tam * E_ * e); ft = ImageFont.truetype(FT, z); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); w = d.textlength(t, font=ft); x, y = cx * W - w / 2, cy * H - z * .75; h_ = lambda c: tuple(int(v * 255) for v in hx(c)); b = max(4, z // 11)
    d.text((x + z * .06, y + z * .08), t, font=ft, fill=h_(borde), stroke_width=b, stroke_fill=h_(borde)); d.text((x + z * .035, y + z * .05), t, font=ft, fill=h_(sombra), stroke_width=b // 2, stroke_fill=h_(sombra)); d.text((x, y), t, font=ft, fill=h_(col), stroke_width=b, stroke_fill=h_(borde)); d.text((x, y), t, font=ft, fill=h_(col)); im = im.rotate(-giro, center=(cx * W, cy * H), resample=Image.BICUBIC); a = np.array(im).astype(np.float32); q = a[..., 3:] / 255 * min(1, k * 3); return f * (1 - q) + a[..., 2::-1] * q
def vineta_comic(f, g, pol, ancho=9, col=(255, 255, 255)):
    """pega el cuadro g dentro del polígono pol (0-1) con marco blanco y tinta"""
    p = np.int32([[x * W, y * H] for x, y in pol]); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p], 255, cv2.LINE_AA); a = m[..., None].astype(np.float32) / 255; f = f * (1 - a) + g * a; f = np.ascontiguousarray(f.astype(np.float32)); cv2.polylines(f, [p], True, (22, 12, 18), int((ancho + 8) * E_), cv2.LINE_AA); cv2.polylines(f, [p], True, tuple(map(float, col)), int(ancho * E_), cv2.LINE_AA); return f
def lineas_vel(f, cx, cy, n=60, r0=.42, seed=0, col=(255, 255, 255), k=.8):
    r = random.Random(seed); g = np.zeros((H, W), np.uint8)
    for _ in range(n): a = r.uniform(0, 2 * math.pi); q = r.uniform(r0, r0 + .25) * H; w = r.uniform(.004, .014); L = H * 1.3; p = np.int32([[cx * W + math.cos(a) * q, cy * H + math.sin(a) * q], [cx * W + math.cos(a - w) * L, cy * H + math.sin(a - w) * L], [cx * W + math.cos(a + w) * L, cy * H + math.sin(a + w) * L]]); cv2.fillPoly(g, [p], 255, cv2.LINE_AA)
    a = g[..., None].astype(np.float32) / 255 * k; return f * (1 - a) + np.float32(col) * a
def lluvia(f, t, n=130, k=.35, seed=2):
    r = random.Random(seed); g = np.zeros((H, W), np.uint8)
    for _ in range(n): x = r.random() * W * 1.2; v = r.uniform(1.6, 2.4); y = ((r.random() + t * v) % 1.1 - .05) * H; l = r.uniform(.03, .07) * H; cv2.line(g, (int(x), int(y)), (int(x - l * .18), int(y + l)), 255, max(1, int(2 * E_)), cv2.LINE_AA)
    a = g[..., None].astype(np.float32) / 255 * k; return f * (1 - a) + np.float32((255, 235, 215)) * a
