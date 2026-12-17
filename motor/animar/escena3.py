# Short "¿por qué las sillas de plástico tienen un hoyo?" en estilo caricatura 3D (contorno negro, colores planos, sin personaje).
# Cada frase del guion es un plano. Los movimientos se calculan por cuadro (rebotes, squash/stretch, overshoot) y se renderiza con Cycles.
# Uso: A=0 B=100 OUT=frames python escena3.py   (lee out/tiempos.json)
import bpy, math, os, json, random
from mathutils import Vector
from PIL import Image, ImageDraw

T = json.load(open("out/tiempos.json")); INI = T["inicios"]; TOTAL = T["total"]
A = int(os.environ.get("A", 0)); B = int(os.environ.get("B", 10)); OUT = os.environ.get("OUT", "frames")
W = int(os.environ.get("W", 720)); H = int(os.environ.get("H", 1280)); FPS = 24
os.makedirs(OUT, exist_ok=True)

# ---------- curvas de animación ----------
def cl(x): return max(0.0, min(1.0, x))
def e_out_back(x, s=1.9): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def e_in_out(x): x = cl(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def e_out(x): x = cl(x); return 1 - (1 - x) ** 3
def e_in(x): x = cl(x); return x * x
def lerp(a, b, t): return a + (b - a) * t
def vlerp(a, b, t): return Vector(a).lerp(Vector(b), t)
def squash(u, t0, fuerza=0.22, dur=0.42):
    """rebote de aterrizaje: aplasta y regresa oscilando (devuelve escala z; xy compensa volumen)"""
    k = u - t0
    if k < 0 or k > dur * 2.2: return 1.0
    return 1 - fuerza * math.exp(-k * 9) * math.cos(k * 26)
def caer(u, t0, z0, dur=0.32):
    """caída con gravedad hasta el piso en t0+dur"""
    k = cl((u - t0) / dur); return z0 * (1 - k * k)

# ---------- materiales ----------
def hexc(h): h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def mat(name, rgb, rough=0.35, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def linea():
    if "linea" in bpy.data.materials: return bpy.data.materials["linea"]
    L = bpy.data.materials.new("linea"); L.use_nodes = True; nt = L.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.01, 0.01, 0.015, 1)
    ge = nt.nodes.new("ShaderNodeNewGeometry"); lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'
    nt.links.new(ge.outputs["Backfacing"], inv.inputs[1]); nt.links.new(inv.outputs[0], mu.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], mu.inputs[1]); nt.links.new(mu.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return L
def hull(o, t=0.011):
    o.data.materials.append(linea())
    md = o.modifiers.new("hull", "SOLIDIFY"); md.thickness = t; md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1; md.offset = 1; md.use_rim = False

# ---------- escena base ----------
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get("SAMPLES", 28)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.95, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
bpy.ops.mesh.primitive_plane_add(size=80); piso = bpy.context.object; piso.is_shadow_catcher = True
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(38), math.radians(-28), math.radians(35)))
sol = bpy.context.object; sol.data.energy = 3.2; sol.data.angle = math.radians(2)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam

ROJO = mat("plastico", hexc('#E8402F'), 0.28)

def sel_only(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
def aplicar(o):
    sel_only([o])
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)

def hacer_silla():
    """silla monobloc sin brazos: asiento redondeado, 4 patas abiertas, postes traseros que suben al respaldo con ranura"""
    partes = []
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0.45)); s = bpy.context.object
    s.scale = (0.235, 0.225, 0.022); bpy.ops.object.transform_apply(scale=True)
    m = s.modifiers.new("b", "BEVEL"); m.width = 0.02; m.segments = 5; aplicar(s); partes.append(s)
    # faldón del asiento (borde grueso, típico de las sillas de plástico)
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.005, 0.415)); f = bpy.context.object
    f.scale = (0.225, 0.215, 0.03); bpy.ops.object.transform_apply(scale=True)
    m = f.modifiers.new("b", "BEVEL"); m.width = 0.015; m.segments = 3; aplicar(f); partes.append(f)
    for sx in (-1, 1):
        for sy in (-1, 1):
            # patas: de dentro del asiento hacia afuera en el piso
            top = Vector((sx * 0.19, sy * 0.18, 0.41)); bot = Vector((sx * 0.25, sy * 0.24, 0.0))
            d = top - bot; bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.024, radius2=0.032, depth=d.length, location=(bot + top) / 2)
            p = bpy.context.object; p.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); aplicar(p)
            sel_only([p]); bpy.ops.object.transform_apply(rotation=True); partes.append(p)
    # respaldo con ranura (hoyo ovalado)
    bpy.ops.mesh.primitive_cube_add(location=(0, 0.215, 0.735)); r = bpy.context.object
    r.scale = (0.225, 0.018, 0.29); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.055, depth=0.6, location=(0, 0.215, 0.88), rotation=(math.radians(90), 0, 0))
    c = bpy.context.object; c.scale = (1.9, 1, 1)
    sel_only([r]); m = r.modifiers.new("h", "BOOLEAN"); m.object = c; m.operation = 'DIFFERENCE'
    bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(c)
    m = r.modifiers.new("b", "BEVEL"); m.width = 0.03; m.segments = 5; m.limit_method = 'ANGLE'; aplicar(r)
    # inclinación del respaldo hacia atrás alrededor de su base (z=0.45)
    bpy.context.scene.cursor.location = (0, 0.215, 0.45); sel_only([r]); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    r.rotation_euler.x = math.radians(-9); bpy.ops.object.transform_apply(rotation=True)
    bpy.context.scene.cursor.location = (0, 0, 0)
    partes.append(r)
    sel_only(partes); bpy.ops.object.join(); o = bpy.context.object; o.name = "silla"
    o.data.materials.clear(); o.data.materials.append(ROJO)
    for poly in o.data.polygons: poly.material_index = 0
    sel_only([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    hull(o); return o

BASE = hacer_silla()
HOYO = Vector((0, 0.215 + 0.43 * math.sin(math.radians(9)), 0.45 + 0.43 * math.cos(math.radians(9))))  # centro del hoyo en coordenadas de la silla (aprox., respaldo inclinado)
def copia(nombre):
    o = BASE.copy(); o.name = nombre; sc.collection.objects.link(o); return o
sillas = [BASE] + [copia(f"s{i}") for i in range(1, 6)]

# pieza que sale del hoyo (plano 6)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.055, depth=0.034, rotation=(math.radians(90), 0, 0)); pieza = bpy.context.object
pieza.scale = (1.9, 1, 1); sel_only([pieza]); bpy.ops.object.transform_apply(scale=True, rotation=True)
pieza.data.materials.append(ROJO); hull(pieza)
# bocanadas de aire (plano 4), rayas de viento y gotas (plano 5)
BLANCO = mat("blanco", (0.95, 0.97, 1.0), 0.6, emit=0.3); AZUL = mat("gota", hexc('#3AA0FF'), 0.15); AMAR = mat("amarillo", hexc('#FFD100'), 0.5)
def nube():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.06); o = bpy.context.object
    o.data.materials.append(BLANCO); bpy.ops.object.shade_smooth(); hull(o, 0.008); return o
puffs = [nube() for _ in range(6)]
rayas = []
for i in range(7):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.5, rotation=(math.radians(90), 0, 0)); o = bpy.context.object
    o.data.materials.append(BLANCO); hull(o, 0.006); rayas.append(o)
gotas = []
for i in range(26):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.018); o = bpy.context.object; o.scale = (1, 1, 2.2)
    o.data.materials.append(AZUL); bpy.ops.object.shade_smooth(); hull(o, 0.005); gotas.append(o)
# flecha amarilla (plano 2-3: el aire atrapado)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.026, depth=0.42, rotation=(math.radians(90), 0, 0)); asta = bpy.context.object
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.06, radius2=0, depth=0.13, location=(0, 0.27, 0), rotation=(math.radians(-90), 0, 0)); punta = bpy.context.object
sel_only([asta, punta]); bpy.ops.object.join(); flecha = bpy.context.object; flecha.data.materials.clear(); flecha.data.materials.append(AMAR)
for p in flecha.data.polygons: p.material_index = 0
hull(flecha, 0.008)
# muchas sillas (plano 7)
multitud = []
random.seed(4)
for gx in range(-5, 6):
    for gy in range(0, 9):
        if gx == 0 and gy == 0: continue
        o = copia(f"m{gx}_{gy}"); o.location = (gx * 0.75, gy * 0.75, 0); o.rotation_euler.z = math.radians(random.uniform(-25, 25))
        o["delay"] = (abs(gx) + gy) * 0.06 + random.uniform(0, 0.05); multitud.append(o)

FONDOS = ['#FFD24A', '#FFD24A', '#7FD4FF', '#FF9E80', '#7FD4FF', '#A8E6FF', '#FFD24A', '#C7A6FF']
TODOS = sillas + [pieza, flecha] + puffs + rayas + gotas + multitud
def ocultar_todo():
    for o in TODOS:
        o.hide_render = True; o.location = o.location if o in multitud else (0, 0, 0); o.rotation_euler = o.rotation_euler if o in multitud else (0, 0, 0); o.scale = (1, 1, 1)
def ver(o, loc=(0, 0, 0), rot=(0, 0, 0), sz=1.0, sxy=None):
    o.hide_render = False; o.location = loc; o.rotation_euler = rot
    if sxy is not None: o.scale = (sxy, sxy, sz)
    elif isinstance(sz, (int, float)): o.scale = (1 / math.sqrt(sz), 1 / math.sqrt(sz), sz) if sz != 1 else (1, 1, 1)
def camara(pos, mira, lens=40):
    cam.location = Vector(pos); cam.data.lens = lens
    cam.rotation_euler = (Vector(mira) - cam.location).to_track_quat('-Z', 'Y').to_euler()

def plano(i, u, D):
    ocultar_todo()
    if i == 0:  # entra la silla cayendo, rebota, la cámara se acerca al hoyo
        z = caer(u, 0.0, 2.2); ver(sillas[0], (0, 0, z), sz=squash(u, 0.32))
        k = e_in_out((u - 0.5) / max(0.5, D - 0.5))
        camara(vlerp((1.55, -2.35, 1.05), (0.45, -1.0, 0.95), k), vlerp((0, 0.05, 0.6), (0, 0.22, 0.84), k), lerp(38, 46, k))
    elif i == 1:  # gira 360 con anticipación y se asienta
        a = -0.25 * e_out(u / 0.25) if u < 0.25 else -0.25 + (2 * math.pi + 0.25) * e_out_back((u - 0.25) / max(0.6, D * 0.65), 1.2)
        ver(sillas[0], (0, 0, 0), (0, 0, a), sz=squash(u, 0.25 + max(0.6, D * 0.65), 0.08))
        camara((1.3, -2.1, 1.25), (0, 0.05, 0.6), 36)
    elif i == 2:  # se apilan una por una
        n = 5; gap = max(0.28, (D - 0.6) / n)
        for k in range(n):
            t0 = k * gap; zfin = k * 0.06; yfin = -k * 0.028
            if u < t0: continue
            z = zfin + caer(u, t0, 1.6, 0.3); ver(sillas[k], (0, yfin, z), sz=squash(u, t0 + 0.3, 0.12))
        camara((2.2, -1.35, 1.3), (0, -0.05, 0.62), 40)
        flecha.hide_render = True
    elif i == 3:  # quieres levantar la de arriba y se queda pegada (se estira y regresa)
        for k in range(5): ver(sillas[k], (0, -k * 0.028, k * 0.06))
        ciclo = (u % 0.9) / 0.9
        tir = math.sin(ciclo * math.pi) ** 2 if ciclo < 0.55 else 0.0
        z4 = 4 * 0.06 + 0.035 * tir; st = 1 + 0.12 * tir
        ver(sillas[4], (0, -4 * 0.028, z4), sz=st * squash(ciclo * 0.9, 0.5, 0.1, 0.3))
        sillas[3].scale = (1, 1, 1 + 0.03 * tir)
        temblor = 0.006 * math.sin(u * 70) * tir
        camara((1.75 + temblor, -1.15, 1.25), (0, -0.08, 0.72), 44)
    elif i == 4:  # el aire sale por los hoyos y la de arriba se despega con rebote
        for k in range(4): ver(sillas[k], (0, -k * 0.028, k * 0.06))
        # sube con rebote, se va a un lado y aterriza en el piso
        lev = e_out_back((u - 0.45) / 0.55, 1.6); lado = e_in_out((u - 1.15) / 0.55); baja = e_in((u - 1.4) / 0.35)
        z = (4 * 0.06 + 0.55 * lev) * (1 - baja) if u < 1.75 else 0.0
        ver(sillas[4], (0.1 * lado, -4 * 0.028 - 0.5 * lado, z), (math.radians(-6 * lev * (1 - lado)), 0, 0), sz=squash(u, 1.75, 0.2))
        for j, p in enumerate(puffs):
            kk = cl((u - 0.05 * j) / 1.0)
            if kk <= 0: continue
            base = Vector((0, -min(j, 3) * 0.028, min(j, 3) * 0.06)) + HOYO
            ver(p, base + Vector((0.05 * math.sin(j * 2.1), 0.12 + 0.32 * e_out(kk), 0.08 * kk + 0.03 * j)), sxy=0.4 + 1.1 * e_out_back(kk), sz=0.4 + 1.1 * e_out_back(kk))
        camara((2.4, -1.5, 1.5), (0, 0.0, 0.72), 30)
    elif i == 5:  # viento y lluvia pasan por el hoyo; la silla apenas se mece
        ver(sillas[0], (0, 0, 0), (math.radians(1.5 * math.sin(u * 5)), 0, 0))
        for j, r in enumerate(rayas):
            ph = (u * 1.3 + j * 0.37) % 1.0
            y = lerp(-1.4, 1.6, ph); z = 0.86 + (j % 3 - 1) * 0.05 if j < 3 else 0.35 + j * 0.13
            x = 0.0 if j < 3 else (j - 4.5) * 0.12
            ver(r, (x, y, z), (math.radians(90), 0, 0), sxy=1, sz=1)
        random.seed(7)
        for j, g in enumerate(gotas):
            x = random.uniform(-0.6, 0.6); y = random.uniform(-0.5, 0.7); ph = (u * 1.4 + random.random()) % 1.0
            if j < 6: x = random.uniform(-0.05, 0.05); y = 0.24
            ver(g, (x, y, lerp(2.0, -0.05, ph)), sxy=1, sz=2.2)
        camara((1.45, -1.9, 1.15), (0, 0.15, 0.7), 36)
    elif i == 6:  # la pieza del hoyo sale volando: menos plástico
        ver(sillas[0])
        k = cl((u - 0.35) / 0.7)
        pos = Vector((-0.3 * e_out(k), HOYO.y - 0.75 * k, lerp(HOYO.z, 0.02, k) + 0.4 * 4 * k * (1 - k)))
        rb = squash(u, 1.05, 0.25, 0.3) if k >= 1 else 1.0
        ver(pieza, pos, (lerp(math.radians(-9), math.radians(90), e_in_out(k)), 0, k * 2 * math.pi), sxy=1, sz=1)
        pieza.scale = (1 / math.sqrt(rb), 1 / math.sqrt(rb), rb) if k >= 1 else (1, 1, 1)
        hop = max(0.0, math.sin(cl((u - D * 0.55) / 0.45) * math.pi)) * 0.28 if u > D * 0.55 else 0.0
        ver(sillas[0], (0, 0, hop), sz=squash(u, D * 0.55 + 0.45, 0.15) * (1.08 if 0 < hop < 0.05 else 1.0))
        camara((0.75, -2.0, 1.05), (-0.12, -0.2, 0.5), 32)
    elif i == 7:  # aparecen muchas sillas y la cámara se aleja
        ver(sillas[0])
        for o in multitud:
            dl = o["delay"]
            if u < dl: continue
            o.hide_render = False; o.location.z = caer(u, dl, 1.4, 0.3); s = squash(u, dl + 0.3, 0.15)
            o.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)
        k = e_in_out(u / max(1.0, D))
        camara(vlerp((1.2, -1.9, 1.1), (2.6, -5.5, 4.2), k), vlerp((0, 0.05, 0.6), (0, 2.5, 0.2), k), 36)

def fondo(i, img):
    c1 = tuple(int(c * 255) for c in [int(FONDOS[i][j:j + 2], 16) / 255 for j in (1, 3, 5)])
    bg = Image.new("RGBA", img.size); d = ImageDraw.Draw(bg); Hh = img.size[1]
    for y in range(Hh):
        t = y / Hh; d.line([(0, y), (img.size[0], y)], fill=(int(c1[0] * (1 - 0.13 * t)), int(c1[1] * (1 - 0.13 * t)), int(c1[2] * (1 - 0.13 * t)), 255))
    bg.alpha_composite(img); return bg.convert("RGB")

N = int(round(TOTAL * FPS)) + 1
for f in range(A, min(B, N - 1) + 1):
    t = f / FPS
    i = max(j for j in range(len(INI)) if INI[j] <= t + 1e-6)
    D = (INI[i + 1] if i + 1 < len(INI) else TOTAL) - INI[i]
    plano(i, t - INI[i], D)
    sc.render.filepath = "/tmp/r.png"; bpy.ops.render.render(write_still=True)
    fondo(i, Image.open("/tmp/r.png").convert("RGBA")).save(f"{OUT}/f_{f:04d}.jpg", quality=92)
    print("Saved", f)
