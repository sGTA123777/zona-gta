# Elevador "Build it. Break it." en corte (rayos X), look luminoso. Corre en GitHub Actions (animar.yml). Salida: out/*.png
import bpy, math, os, sys, json, random, requests
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

OUT = os.path.abspath("out"); CACHE = "/tmp/ph"; os.makedirs(CACHE, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta)"
API = "https://api.polyhaven.com"
W, H = int(os.environ.get("W", 720)), int(os.environ.get("H", 1280))
SAMPLES = int(os.environ.get("SAMPLES", 128))

def bajar(url):
    p = os.path.join(CACHE, url.split("/")[-1])
    if not os.path.exists(p):
        r = S.get(url, timeout=120); r.raise_for_status(); open(p, "wb").write(r.content)
    return p

LISTA = {}
def lista(t):
    if t not in LISTA: LISTA[t] = S.get(f"{API}/assets?t={t}", timeout=60).json()
    return LISTA[t]

def elegir(t, preferidos, palabras):
    L = lista(t)
    for p in preferidos:
        if p in L: return p
    for k, v in L.items():
        txt = (k + " " + " ".join(v.get("tags", [])) + " " + " ".join(v.get("categories", []))).lower()
        if all(w in txt for w in palabras): return k
    raise SystemExit(f"sin asset {t} {palabras}")

USADOS = []
def textura(nombre, preferidos, palabras, escala=1.0, res="2k", desplaza=0.0):
    a = elegir("textures", preferidos, palabras); USADOS.append(("textura", a)); f = S.get(f"{API}/files/{a}", timeout=60).json()
    def mapa(*claves):
        for c in claves:
            if c in f and res in f[c]:
                d = f[c][res]; return bajar((d.get("jpg") or d.get("png") or list(d.values())[0])["url"])
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (escala, escala, escala)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    def img(path, color=True):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path); n.projection = "BOX"; n.projection_blend = 0.15
        if not color: n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], n.inputs[0]); return n
    d = mapa("Diffuse", "diff"); r = mapa("Rough", "rough"); n = mapa("nor_gl", "Normal"); ao = mapa("AO", "ao"); dp = mapa("Displacement", "disp")
    if d:
        di = img(d)
        if ao:
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs["Factor"].default_value = 0.7
            nt.links.new(di.outputs[0], mix.inputs["A"]); nt.links.new(img(ao, False).outputs[0], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else: nt.links.new(di.outputs[0], bsdf.inputs["Base Color"])
    if r: nt.links.new(img(r, False).outputs[0], bsdf.inputs["Roughness"])
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img(n, False).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    if dp and desplaza > 0:
        dn = nt.nodes.new("ShaderNodeDisplacement"); dn.inputs["Scale"].default_value = desplaza; dn.inputs["Midlevel"].default_value = 0.5
        nt.links.new(img(dp, False).outputs[0], dn.inputs["Height"]); nt.links.new(dn.outputs[0], nt.nodes["Material Output"].inputs["Displacement"])
        try: m.displacement_method = 'BOTH'
        except Exception: pass
    return m

def modelo(preferidos, palabras, res="1k"):
    a = elegir("models", preferidos, palabras); USADOS.append(("modelo", a)); f = S.get(f"{API}/files/{a}", timeout=60).json()
    g = f["gltf"].get(res) or list(f["gltf"].values())[0]; g = g["gltf"]
    carpeta = os.path.join(CACHE, a); os.makedirs(carpeta, exist_ok=True)
    main = os.path.join(carpeta, g["url"].split("/")[-1])
    if not os.path.exists(main): open(main, "wb").write(S.get(g["url"], timeout=120).content)
    for rel, inc in g.get("include", {}).items():
        p = os.path.join(carpeta, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p): open(p, "wb").write(S.get(inc["url"], timeout=120).content)
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=main)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new(a, None); bpy.context.scene.collection.objects.link(raiz)
    for o in nuevos:
        if o.parent is None: o.parent = raiz
    return raiz, nuevos

def coleccion(raiz, nuevos, nombre):
    c = bpy.data.collections.new(nombre)
    for o in nuevos:
        for uc in list(o.users_collection): uc.objects.unlink(o)
        c.objects.link(o)
    return c

def caja(nombre, tam, loc, mat, bisel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = nombre; o.scale = tam
    bpy.ops.object.transform_apply(scale=True)
    if bisel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 3
    o.data.materials.append(mat); return o

# ---------------- escena: cubo del elevador en corte ----------------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.view_settings.exposure = 0.3
FASE = os.environ.get("FASE", "normal")   # normal | corte
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.78, 0.95, 1); bg.inputs[1].default_value = 0.9
try:
    hd = elegir("hdris", ["kloofendal_48d_partly_cloudy_puresky", "kloofendal_43d_clear_puresky", "qwantani_puresky"], ["sky"]); USADOS.append(("hdri", hd))
    hp = bajar(S.get(f"{API}/files/{hd}", timeout=60).json()["hdri"]["2k"]["hdr"]["url"])
    env = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hp); w.node_tree.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
except Exception as e: print("sin cielo", e)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(10), math.radians(-35))); sol = bpy.context.object
sol.data.energy = 4.0; sol.data.angle = math.radians(5); sol.data.color = (1.0, 0.96, 0.9)
bpy.ops.object.light_add(type='AREA', location=(4, -9, 7)); rel = bpy.context.object; rel.data.size = 8; rel.data.energy = 6000; rel.data.color = (0.95, 0.97, 1.0)
rel.rotation_euler = (Vector((0, 0, 5)) - rel.location).to_track_quat('-Z', 'Y').to_euler()

def mat(n, c, met=0.0, r=0.5, em=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = r
    if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    return m
try: concreto = textura("concreto", ["concrete_wall_008", "concrete_wall_006", "plastered_wall"], ["concrete"], escala=0.5)
except SystemExit: concreto = mat("concreto", (0.7, 0.7, 0.68), r=0.9)
acero = mat("acero", (0.78, 0.79, 0.8), 1.0, 0.3); inox = mat("inox", (0.85, 0.86, 0.88), 1.0, 0.22)
riel_m = mat("riel", (0.35, 0.37, 0.4), 1.0, 0.4); hierro = mat("hierro", (0.18, 0.19, 0.21), 0.6, 0.55)
cable_m = mat("cable", (0.25, 0.26, 0.28), 1.0, 0.35); rojo = mat("rojo", (0.85, 0.08, 0.05), 0.2, 0.4)
azul = mat("azul", (0.05, 0.3, 0.85), 0.1, 0.35); amarillo = mat("amarillo", (1.0, 0.72, 0.05), 0.1, 0.4)
verde_motor = mat("motor", (0.1, 0.45, 0.3), 0.3, 0.45); piso_m = mat("piso", (0.92, 0.9, 0.86), r=0.7)

def cil(n, r, h, loc, m, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = n
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); b = o.modifiers.new("b", "BEVEL"); b.width = min(r, h) * 0.08; b.segments = 2; b.harden_normals = True; return o

PISOS = [1.0, 4.2, 7.4]; TECHO = 10.6
# cubo: muro trasero, muros laterales, foso, losas cortadas
# edificio en corte: el plano de corte pasa por el frente del cubo (y = -1.05); todo lo de enfrente se quitó
YC, YF = -1.05, 3.2           # corte y fachada trasera
caja("muro", (2.5, 0.25, TECHO + 1.2), (0, 1.17, (TECHO + 1.2) / 2 - 0.6), concreto, 0.02)
for sx in (-1, 1):
    caja("lateral", (0.25, 2.35, TECHO + 1.2), (sx * 1.38, 0.0, (TECHO + 1.2) / 2 - 0.6), concreto, 0.02)
for z in PISOS + [TECHO]:
    for sx in (-1, 1):
        caja("losa", (2.6, YF - YC, 0.25), (sx * 2.8, (YC + YF) / 2, z - 0.125), concreto, 0.02)
        caja("piso", (2.6, YF - YC, 0.02), (sx * 2.8, (YC + YF) / 2, z + 0.01), piso_m, 0.004)
        if z < TECHO:   # lámparas del pasillo y botón de llamada junto al cubo
            caja("lampara_pasillo", (0.8, 0.25, 0.03), (sx * 2.8, 0.4, z + 3.2 - 0.27), mat("luzp", (1, 0.97, 0.9), em=4.0), 0.005)
            caja("boton_placa", (0.02, 0.1, 0.2), (sx * 1.24 + (0.0), -0.6, z + 1.1), acero, 0.004) if sx < 0 else None
    caja("losa_atras", (2.5, YF - 1.3, 0.25), (0, (1.3 + YF) / 2, z - 0.125), concreto, 0.02)
# fachadas laterales con ventanas (columnas, antepechos y vidrio)
vidrio = mat("vidrio", (0.55, 0.75, 0.9), 0.0, 0.05); vidrio.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.85
fach = mat("fachada", (0.93, 0.92, 0.88), r=0.8)
for sx in (-1, 1):
    X = sx * 4.1
    for z in PISOS:
        caja("antepecho", (0.25, YF - YC, 0.9), (X, (YC + YF) / 2, z + 0.45), fach, 0.02)
        caja("vidrio", (0.04, YF - YC - 0.2, 2.05), (X, (YC + YF) / 2, z + 1.95), vidrio, 0.0)
        caja("dintel", (0.25, YF - YC, 0.3), (X, (YC + YF) / 2, z + 3.05), fach, 0.02)
    for y in (YC + 0.1, (YC + YF) / 2, YF - 0.1): caja("columna", (0.3, 0.3, TECHO - 1.0), (X, y, (TECHO + 1.0) / 2), fach, 0.02)
    caja("pretil", (0.25, YF - YC, 0.6), (X, (YC + YF) / 2, TECHO + 0.3), fach, 0.02)
caja("fachada_atras", (8.45, 0.25, TECHO - 1.0), (0, YF + 0.12, (TECHO + 1.0) / 2), fach, 0.02)
# cuarto de máquinas en la azotea (corte igual)
for x in (-1.38, 1.83): caja("cm_muro", (0.2, 2.35, 2.2), (x, 0.0, TECHO + 1.1), concreto, 0.02)
caja("cm_fondo", (3.4, 0.2, 2.2), (0.225, 1.17, TECHO + 1.1), concreto, 0.02)
caja("cm_techo", (3.4, 2.35, 0.2), (0.225, 0.0, TECHO + 2.3), concreto, 0.02)
caja("cuarto_maquinas", (2.5, 2.35, 0.25), (0, 0, TECHO - 0.125), concreto, 0.02)
# terreno en corte: tierra con el foso, pasto y banqueta encima
tierra = mat("tierra", (0.36, 0.25, 0.16), r=0.95)
try: tierra = textura("tierra", ["brown_mud_leaves_01", "aerial_ground_rock", "rocky_trail"], ["ground"], escala=0.5)
except Exception as e: print("tierra lisa", e)
for (x0, x1) in ((-14, -1.25), (1.25, 14)): caja("tierra", (x1 - x0, 16, 32.0), ((x0 + x1) / 2, YC + 8, -15.0), tierra, 0.0)
caja("tierra_atras", (2.5, 16 - 2.2, 32.0), (0, YC + 2.2 + (16 - 2.2) / 2, -15.0), tierra, 0.0)
caja("tierra_bajo_foso", (2.5, 2.2, 30.0), (0, 0, -15.9), tierra, 0.0)
pasto = mat("pasto", (0.2, 0.55, 0.12), r=0.9)
for sx in (-1, 1): caja("pasto", (9.5, 16, 0.04), (sx * 9.2, YC + 8, 1.0), pasto, 0.0)
caja("pasto_lejos", (600, 600, 0.04), (0, YC + 16 + 300, 0.98), pasto, 0.0)
for sx in (-1, 1): caja("pasto_lados", (300, 16, 0.04), (sx * (14 + 150), YC + 8, 0.98), pasto, 0.0)
caja("pasto_atras", (8.4, 16 - (YF - YC), 0.04), (0, YF + (16 - (YF - YC)) / 2, 1.0), pasto, 0.0)
caja("foso", (2.5, 2.35, 0.3), (0, 0, -0.75), concreto, 0.02)
# rieles en T (cabina a los lados, contrapeso a la derecha)
def riel(x, y):
    caja("riel_alma", (0.03, 0.14, TECHO + 0.4), (x, y, TECHO / 2 - 0.4), riel_m, 0.004)
    caja("riel_patin", (0.16, 0.03, TECHO + 0.4), (x, y + 0.085, TECHO / 2 - 0.4), riel_m, 0.004)
CX, CW = -0.3, 0.86
RX = (CX - 0.79, CX + 0.79)
for x in RX: riel(x, 0.0)
for x in (CW - 0.2, CW + 0.2): riel(x, 0.55)
# amortiguadores (resortes) en el foso
for x in (CX - 0.3, CX + 0.3, CW):
    cu = bpy.data.curves.new("res", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.018; sp = cu.splines.new('POLY'); N = 120; sp.points.add(N)
    for k in range(N + 1):
        t = k / N; a = t * 2 * math.pi * 7; sp.points[k].co = (x + 0.11 * math.cos(a), (0.55 if x == CW else -0.1) + 0.11 * math.sin(a), -0.6 + 0.75 * t, 1)
    o = bpy.data.objects.new("resorte", cu); sc.collection.objects.link(o); o.data.materials.append(amarillo)

# cabina
CAR_Z = 4.2 + (-0.35 if FASE == "corte" else 0.0)
car = []
car.append(caja("piso_cab", (1.5, 1.4, 0.12), (CX, -0.05, CAR_Z + 0.06), hierro, 0.01))
car.append(caja("techo_cab", (1.5, 1.4, 0.1), (CX, -0.05, CAR_Z + 2.35), inox, 0.01))
for sx in (-1, 1): car.append(caja("pared_cab", (0.05, 1.4, 2.2), (CX + sx * 0.725, -0.05, CAR_Z + 1.22), inox, 0.006))
car.append(caja("fondo_cab", (1.5, 0.05, 2.2), (CX, 0.625, CAR_Z + 1.22), inox, 0.006))
car.append(caja("franja", (1.42, 0.02, 0.12), (CX, 0.6, CAR_Z + 1.0), azul, 0.003))
car.append(caja("pasamanos", (1.2, 0.04, 0.04), (CX, 0.56, CAR_Z + 0.95), acero, 0.01))
car.append(caja("lampara", (0.9, 0.5, 0.02), (CX, -0.05, CAR_Z + 2.29), mat("luz", (1, 0.97, 0.9), em=6.0), 0.005))
# marco de acero (yugo) que abraza los rieles + cruceta arriba
for x in RX:
    car.append(caja("montante", (0.08, 0.12, 2.9), (x + (0.1 if x < CX else -0.1), 0.0, CAR_Z + 1.3), hierro, 0.008))
car.append(caja("cruceta", (1.75, 0.16, 0.16), (CX, 0.0, CAR_Z + 2.75), hierro, 0.01))
car.append(caja("tabla", (1.75, 0.16, 0.12), (CX, 0.0, CAR_Z - 0.06), hierro, 0.01))
# zapatas guía y frenos de seguridad (cuñas rojas) junto a los rieles
FRENO_DZ = 0.06 if FASE == "corte" else 0.0
for x in RX:
    s = 1 if x < CX else -1
    for z in (CAR_Z + 2.65, CAR_Z + 0.05):
        car.append(caja("zapata", (0.1, 0.2, 0.12), (x + s * 0.07, 0.0, z), amarillo, 0.01))
    g = 0.037 if FASE == "corte" else 0.06   # cuñas pegadas al riel cuando frenan
    for sx2 in (-1, 1):
        car.append(caja("freno", (0.045, 0.11, 0.24), (x + sx2 * g, -0.02, CAR_Z - 0.3 + FRENO_DZ), rojo, 0.008))
    car.append(caja("caja_freno", (0.24, 0.16, 0.06), (x, 0.0, CAR_Z - 0.15), hierro, 0.01))
# contrapeso: marco + bloques apilados
CW_Z = 3.4 - (CAR_Z - 4.2)
caja("cw_marco_i", (0.06, 0.2, 2.0), (CW - 0.17, 0.55, CW_Z + 1.0), hierro, 0.008)
caja("cw_marco_d", (0.06, 0.2, 2.0), (CW + 0.17, 0.55, CW_Z + 1.0), hierro, 0.008)
for k in range(12): caja("bloque", (0.3, 0.16, 0.13), (CW, 0.55, CW_Z + 0.12 + k * 0.145), hierro if k % 2 else mat("hierro2", (0.24, 0.25, 0.27), 0.6, 0.5), 0.01)
caja("cw_tapa", (0.42, 0.22, 0.1), (CW, 0.55, CW_Z + 2.05), hierro, 0.01)
# máquina: motor + polea tractora con ranuras + base
SZ = TECHO + 0.85; SX = (CX + CW) / 2; SR = (CW - CX) / 2
caja("base_maq", (2.0, 0.6, 0.15), (SX + 0.3, 0.27, TECHO + 0.08), hierro, 0.01)
for k in range(6): cil("ranura", SR - (0.0 if k % 2 else 0.02), 0.035, (SX, 0.15 + k * 0.035, SZ), acero, rot=(math.pi / 2, 0, 0), v=96)
cil("polea_c", SR * 0.95, 0.24, (SX, 0.24, SZ), azul, rot=(math.pi / 2, 0, 0), v=96)
cil("eje", 0.06, 0.9, (SX, 0.45, SZ), acero, rot=(math.pi / 2, 0, 0))
cil("motor", 0.32, 0.7, (SX, 0.95, SZ), verde_motor, rot=(math.pi / 2, 0, 0))
for k in range(16):
    a = k / 16 * 2 * math.pi; caja("aleta", (0.04, 0.6, 0.06), (SX + 0.33 * math.cos(a), 0.95, SZ + 0.33 * math.sin(a)), verde_motor, 0.005).rotation_euler = (0, -a, 0)
caja("soporte", (0.5, 0.9, 0.55), (SX, 0.7, TECHO + 0.42), hierro, 0.02)
# cables: 6 por lado, de la cruceta a la polea y de la polea al contrapeso
YS = [0.13 + k * 0.035 + 0.0175 for k in range(0, 6, 1)]
cables = []
def cable(p, q):
    d = q - p; bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.008, depth=d.length, location=(p + q) / 2); o = bpy.context.object
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(cable_m); bpy.ops.object.shade_smooth(); cables.append(o); return o
for y in YS[:5]:
    top_l = Vector((SX - SR, y, SZ)); top_r = Vector((SX + SR, y, SZ))
    car_p = Vector((CX + 0.02, y - 0.13, CAR_Z + 2.83)); cw_p = Vector((CW, y + 0.39, CW_Z + 2.1))
    if FASE == "corte":
        g = 1.6   # hueco del corte arriba de la cabina; puntas deshilachadas
        cable(car_p, car_p + Vector((0, 0, 0.5))); cable(top_l - Vector((0, 0, SZ - car_p.z - 0.5 - g)), top_l)
    else:
        cable(car_p, top_l)
    cable(cw_p, top_r)
    # vuelta sobre la polea
    cu = bpy.data.curves.new("vuelta", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.008; sp = cu.splines.new('POLY'); sp.points.add(24)
    for k in range(25):
        a = math.pi * k / 24; sp.points[k].co = (SX - SR * math.cos(a), y, SZ + SR * math.sin(a), 1)
    o = bpy.data.objects.new("vuelta", cu); sc.collection.objects.link(o); o.data.materials.append(cable_m)
# regulador de velocidad (rueda chica arriba, cable hasta el foso)
GX, GY = CX - 0.45, 0.88
cil("regulador", 0.18, 0.06, (GX, GY, TECHO + 0.45), rojo, rot=(math.pi / 2, 0, 0), v=64)
caja("reg_base", (0.3, 0.2, 0.25), (GX, GY, TECHO + 0.13), hierro, 0.01)
for dx in (-0.17, 0.17):
    cable(Vector((GX + dx, GY, -0.3)), Vector((GX + dx, GY, TECHO + 0.45)))
cil("tensora", 0.18, 0.06, (GX, GY, -0.3), amarillo, rot=(math.pi / 2, 0, 0), v=64)

# flechas planas estilo Stupy: siempre de frente a la cámara (se leen desde cualquier ángulo), verde con borde negro, sin sombra
fl_m = mat("flecha", (0.12, 0.75, 0.05), 0.0, 0.5, 0.5); ne_m = mat("borde", (0, 0, 0), 0.0, 1.0)
def forma(punta, desde, n, w, extra=0.0):
    d = punta - desde; d = (d - n * d.dot(n)).normalized(); lado = n.cross(d); L = (punta - desde).length; hl = min(w * 4.5, L * 0.45)
    a = desde - d * extra; b = punta - d * hl; t = punta + d * extra * 1.6
    pts = [a + lado * (w + extra), b + lado * (w + extra), b + lado * (w * 2.6 + extra * 1.8), t, b - lado * (w * 2.6 + extra * 1.8), b - lado * (w + extra), a - lado * (w + extra)]
    me = bpy.data.meshes.new("fl"); me.from_pydata(pts, [], [list(range(7))]); o = bpy.data.objects.new("flecha", me); sc.collection.objects.link(o)
    o.visible_shadow = False; return o
def flecha_plana(punta, desde, w, campos):
    n = (campos - (punta + desde) / 2).normalized(); ob = []
    v = forma(punta, desde, n, w); v.data.materials.append(fl_m); ob.append(v)
    k = forma(punta - n * w * 0.15, desde - n * w * 0.15, n, w, extra=w * 0.35); k.data.materials.append(ne_m); ob.append(k)
    return ob
FL = {"polea": (Vector((SX - SR * 0.55, -0.05, SZ + 0.15)), Vector((SX - SR - 1.0, -1.0, SZ + 1.0)), 0.06),
      "freno": (Vector((RX[0] + 0.07, -0.08, CAR_Z - 0.32)), Vector((RX[0] + 0.55, -0.6, CAR_Z - 0.95)), 0.025),
      "contrapeso": (Vector((CW - 0.04, 0.4, CW_Z + 1.0)), Vector((CW - 0.75, -0.45, CW_Z + 0.3)), 0.035)}
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.clip_start = 0.01
TOMAS = {"normal": [("elev1_cubo", [], Vector((7.0, -20.0, 8.0)), Vector((0.0, 0.5, 5.8)), 32),
                    ("elev2_polea", ["polea"], Vector((SX - 1.6, -3.4, SZ + 1.6)), Vector((SX + 0.1, 0.4, SZ - 0.2)), 30),
                    ("elev3_contrapeso", ["contrapeso"], Vector((0.6, -4.6, CW_Z + 1.6)), Vector((CW - 0.1, 0.5, CW_Z + 1.0)), 28)],
         "corte": [("elev4_freno", ["freno"], Vector((RX[0] + 0.55, -1.7, CAR_Z + 0.25)), Vector((RX[0], 0.0, CAR_Z - 0.2)), 30),
                   ("elev5_corte", [], Vector((3.5, -9.5, 7.5)), Vector((-0.2, 0.2, 6.2)), 35)]}
SOLO = [x for x in os.environ.get("SOLO", "").split(",") if x]
for nombre, fl, pos, mira, lente in TOMAS[FASE]:
    if SOLO and nombre not in SOLO: continue
    hechas = [o for k in fl for o in flecha_plana(*FL[k], pos)]
    cam.data.lens = lente; cam.location = pos; cam.rotation_euler = (mira - pos).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, nombre + ".png"); bpy.ops.render.render(write_still=True)
    for o in hechas: bpy.data.objects.remove(o)
json.dump(USADOS, open(os.path.join(OUT, "assets_usados.json"), "w"), indent=1)
