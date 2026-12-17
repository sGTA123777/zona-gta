# Prueba de look realista (estilo "archviz" de Stupy Doo): silla monobloc en un patio mexicano
# con assets profesionales CC0 de Poly Haven (texturas PBR, plantas, HDRI de atardecer), Cycles.
# Corre en GitHub Actions (animar.yml). Salida: out/real_*.png + out/log de assets usados.
import bpy, math, os, sys, json, random, requests
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import silla_pro

OUT = os.path.abspath("out"); CACHE = "/tmp/ph"; os.makedirs(CACHE, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta)"
API = "https://api.polyhaven.com"
W, H = int(os.environ.get("W", 720)), int(os.environ.get("H", 1280))
BRILLO = os.environ.get("BRILLANTE", "1") == "1"  # versión de colores vivos (aprobada para probar 17-dic)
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

# ---------------- escena ----------------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
random.seed(7)

# cielo de atardecer (HDRI) + sol cálido
# Escenario típico de Stupy Doo para objetos: pasto verde brillante, cerca de madera, árboles borrosos, cielo azul, luz de día.
hd = elegir("hdris", ["kloofendal_48d_partly_cloudy_puresky", "kloofendal_43d_clear_puresky"], ["sky"])
USADOS.append(("hdri", hd)); fh = S.get(f"{API}/files/{hd}", timeout=60).json(); hp = bajar(fh["hdri"]["2k"]["hdr"]["url"])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hp)
mpw = nt.nodes.new("ShaderNodeMapping"); tcw = nt.nodes.new("ShaderNodeTexCoord"); mpw.inputs["Rotation"].default_value = (0, 0, math.radians(120))
nt.links.new(tcw.outputs["Generated"], mpw.inputs[0]); nt.links.new(mpw.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
nt.nodes["Background"].inputs[1].default_value = 1.5 if BRILLO else 1.1
if BRILLO: sc.view_settings.exposure = 0.35
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(48), 0, math.radians(-35))); sol = bpy.context.object
sol.data.energy = 5.5 if BRILLO else 4.5; sol.data.angle = math.radians(2.0); sol.data.color = (1.0, 0.95, 0.86)

AVIVADOS = set()
VERDE = (0.16, 0.55, 0.05, 1)  # verde césped vivo (lineal), como el de Stupy Doo
def avivar(mat, sat=1.5 if BRILLO else 1.2, val=1.25 if BRILLO else 1.0, verde=0.45 if BRILLO else 0.0):
    """Pasto más verde y vivo, una sola vez por material. Mezcla con un verde plano para quitar lo oliva."""
    if not mat or not mat.use_nodes or mat.name in AVIVADOS: return
    AVIVADOS.add(mat.name); nt = mat.node_tree
    print("MATERIAL", mat.name, [n.type for n in nt.nodes])
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    if not b.inputs["Base Color"].links:
        if verde: b.inputs["Base Color"].default_value = VERDE
        return
    src = b.inputs["Base Color"].links[0].from_socket; hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val; hs.inputs["Hue"].default_value = 0.5
    nt.links.new(src, hs.inputs["Color"]); salida = hs.outputs[0]
    if verde:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.inputs["Factor"].default_value = verde
        mx.inputs["B"].default_value = VERDE; nt.links.new(salida, mx.inputs["A"]); salida = mx.outputs["Result"]
    nt.links.new(salida, b.inputs["Base Color"])
    if BRILLO:  # el pasto real deja pasar luz: un poco de "brillo" por transmisión de las hojas
        try: b.inputs["Subsurface Weight"].default_value = 0.25
        except Exception: pass

m_tierra = textura("tierra", ["aerial_grass_rock", "forest_ground_04", "brown_mud_leaves_01"], ["grass"], escala=1.5)
avivar(m_tierra, 1.5 if BRILLO else 1.25, 1.2 if BRILLO else 1.0, 0.6 if BRILLO else 0.0)
m_madera = textura("madera", ["brown_planks_03", "weathered_brown_planks", "wood_planks"], ["wood"], escala=1.0)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); suelo = bpy.context.object; suelo.data.materials.append(m_tierra)

# pasto real por todo el jardín (más denso cerca de la cámara)
try:
    raizP, nuevosP = modelo(["grass_medium_01", "grass_medium_02"], ["grass"])
    for o in nuevosP:
        for ms in getattr(o, "material_slots", []): avivar(ms.material)
    cP = coleccion(raizP, nuevosP, "pasto_col")
    for (cx, cy, sx, sy, n) in [(0, -1.0, 7, 6, 70000), (0, 4.5, 14, 5, 40000)]:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, cy, 0.002)); pp = bpy.context.object; pp.scale = (sx, sy, 1)
        bpy.ops.object.transform_apply(scale=True); pp.data.materials.append(m_tierra)
        ps = pp.modifiers.new("pasto", "PARTICLE_SYSTEM").particle_system.settings
        ps.type = 'HAIR'; ps.count = n; ps.render_type = 'COLLECTION'; ps.instance_collection = cP
        ps.use_advanced_hair = True; ps.use_rotations = True; ps.rotation_mode = 'OB_Z'; ps.phase_factor_random = 2.0
        ps.particle_size = 0.7; ps.size_random = 0.35; ps.hair_length = 1.0
except Exception as e:
    print("PASTO FALLÓ", e)

# cerca de madera (postes + 2 travesaños + tablas verticales), con textura real de madera
YC = 3.2
for i in range(-14, 15):
    x = i * 0.5
    if i % 4 == 0: caja(f"poste{i}", (0.1, 0.1, 1.5), (x, YC + 0.06, 0.75), m_madera, 0.008)
    caja(f"tabla{i}", (0.14, 0.025, 1.25 + random.uniform(-0.03, 0.03)), (x + random.uniform(-0.01, 0.01), YC, 0.66), m_madera, 0.004)
for z in (0.35, 1.05): caja(f"trav{z}", (14.5, 0.05, 0.09), (0, YC + 0.04, z), m_madera, 0.006)

# árboles y arbustos detrás de la cerca (salen borrosos)
for k, (pref, pal, x, y, esc) in enumerate([(["island_tree_01", "tree_small_02", "fir_sapling"], ["tree"], -2.4, 6.5, 1.4),
                                            (["tree_small_02", "island_tree_02", "island_tree_01"], ["tree"], 2.8, 7.5, 1.6),
                                            (["shrub_01", "shrub_02", "shrub_04"], ["shrub"], -0.5, 3.8, 1.6),
                                            (["shrub_02", "shrub_04", "shrub_01"], ["shrub"], 1.4, 3.9, 1.4)]):
    try:
        r, nv = modelo(pref, pal); r.location = (x, y, 0); r.rotation_euler = (0, 0, random.uniform(0, 6.28)); r.scale = (esc, esc, esc)
    except Exception as e: print("PLANTA FALLÓ", e)

# la silla monobloc: modelo 3D generado con Hunyuan3D desde una foto real, con plástico realista
antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(AQUI, "modelos", "silla_monobloc_ia.glb"))
silla = [o for o in bpy.data.objects if o not in antes and o.type == 'MESH'][0]
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = silla; silla.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
zs = [v.co.z for v in silla.data.vertices]; f = 0.80 / (max(zs) - min(zs)); silla.scale = (f, f, f); bpy.ops.object.transform_apply(scale=True)
xs = [v.co.x for v in silla.data.vertices]; ys = [v.co.y for v in silla.data.vertices]; zs = [v.co.z for v in silla.data.vertices]
cx, cy, z0 = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)
for v in silla.data.vertices: v.co.x -= cx; v.co.y -= cy; v.co.z -= z0 + 0.015  # patas un poco hundidas en el pasto
try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
except Exception: bpy.ops.object.shade_smooth()
silla.data.materials.clear(); silla.data.materials.append(silla_pro.plastico((0.9, 0.9, 0.87)))
silla.location = (0.0, 0.0, 0.0); silla.rotation_euler = (0, 0, math.radians(float(os.environ.get("GIRO", 200))))

FIJAS = os.environ.get("FIJAS") == "1"
if FIJAS:
    from mathutils.bvhtree import BVHTree
    # 1) hoyito en el punto MÁS BAJO del asiento (ahí se junta el agua, ahí lo pone la fábrica)
    bvh = BVHTree.FromObject(silla, bpy.context.evaluated_depsgraph_get())
    atras = 1 if sum(v.co.y for v in silla.data.vertices if v.co.z > 0.65) > 0 else -1  # lado del respaldo en y local
    bajo = None
    for i in range(-24, 25):
        for j in range(-40, 41):
            h = bvh.ray_cast(Vector((i * 0.005, j * 0.005, 0.75)), Vector((0, 0, -1)))
            if h[0] is not None and 0.3 < h[0].z < 0.45 and (bajo is None or h[0].z < bajo.z - 1e-4): bajo = h[0].copy()
    pasa = []
    for i in range(-30, 31):
        for j in range(-10, 50):
            p = Vector((i * 0.004, j * 0.004, 0.75)); h = bvh.ray_cast(p, Vector((0, 0, -1)))
            if h[0] is None or h[0].z < 0.25:
                vec = [bvh.ray_cast(p + Vector((dx, dy, 0)), Vector((0, 0, -1)))[0] for dx, dy in ((0.03, 0), (-0.03, 0), (0, 0.03), (0, -0.03))]
                if all(v is not None and 0.3 < v.z < 0.45 for v in vec): pasa.append(p)
    if pasa:
        c = sum(pasa, Vector()) / len(pasa); hh = bvh.ray_cast(c + Vector((0.025, 0, 0)), Vector((0, 0, -1)))[0]
        bajo = Vector((c.x, c.y, hh.z)); print("AGUJERO DEL MODELO", len(pasa))
    print("HOYO en", bajo, "respaldo hacia y", atras)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.019, depth=0.4, location=bajo); cil = bpy.context.object
    bo = silla.modifiers.new("hoyo", "BOOLEAN"); bo.object = cil; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = silla; silla.select_set(True); bpy.ops.object.modifier_apply(modifier="hoyo"); bpy.data.objects.remove(cil)
    hoyo_w = silla.matrix_world @ bajo
    def copia(desp_local, rot_extra=0.0, loc=None):
        c = silla.copy(); c.data = silla.data; sc.collection.objects.link(c)
        c.location = (loc if loc is not None else silla.location) + silla.matrix_world.to_3x3() @ Vector(desp_local)
        c.rotation_euler = (0, 0, silla.rotation_euler.z + rot_extra); return c
    # 2) pila de 3: cada silla 7.5 cm más arriba y 1 cm hacia el respaldo (así se ven las pilas reales; las patas de arriba tapan a las de abajo)
    pila = [copia((0, atras * 0.01 * k, 0.075 * k)) for k in (1, 2)]
    # 3) agua de lluvia: charco que se junta alrededor del hoyo + chorrito que cae por abajo + gotas
    agua = bpy.data.materials.new("agua"); agua.use_nodes = True; ba = agua.node_tree.nodes["Principled BSDF"]
    ba.inputs["Base Color"].default_value = (0.55, 0.75, 0.97, 1); ba.inputs["Roughness"].default_value = 0.03; ba.inputs["IOR"].default_value = 1.33
    ba.inputs["Transmission Weight"].default_value = 0.85
    bvhw = BVHTree.FromObject(silla, bpy.context.evaluated_depsgraph_get())  # (local; se transforma abajo)
    # película de agua pegada al asiento alrededor del hoyo (escurriendo hacia él): cada vértice se apoya en la superficie real
    import bmesh
    N, ANILLOS = 72, 10
    me = bpy.data.meshes.new("charco"); bm = bmesh.new(); filas = []
    borde = [0.045 + 0.012 * math.sin(3 * (2 * math.pi * k / N) + 1.3) + 0.006 * math.sin(7 * (2 * math.pi * k / N)) for k in range(N)]
    for k in range(N):  # el agua no sube: se corta donde el asiento ya está 8 mm más alto que el hoyo (ej. el respaldo)
        t = 2 * math.pi * k / N; r = 0.02
        while r < borde[k]:
            h = bvhw.ray_cast(Vector((bajo.x + r * math.cos(t), bajo.y + r * math.sin(t), 0.75)), Vector((0, 0, -1)))
            if h[0] is None or h[0].z > bajo.z + 0.008: break
            r += 0.002
        borde[k] = max(0.024, r - 0.002)
    for _ in range(3): borde = [(borde[k - 1] + 2 * borde[k] + borde[(k + 1) % N]) / 4 for k in range(N)]
    for a_ in range(ANILLOS + 1):
        f_ = a_ / ANILLOS; fila = []
        for k in range(N):
            t = 2 * math.pi * k / N; r = 0.0195 + (borde[k] - 0.0195) * f_
            x, y = bajo.x + r * math.cos(t), bajo.y + r * math.sin(t)
            h = bvhw.ray_cast(Vector((x, y, 0.75)), Vector((0, 0, -1)))
            z = (h[0].z if h[0] is not None and h[0].z > 0.3 else bajo.z) + 0.0015
            fila.append(bm.verts.new((x, y, z)))
        filas.append(fila)
    for a_ in range(ANILLOS):
        for k in range(N): bm.faces.new((filas[a_][k], filas[a_][(k + 1) % N], filas[a_ + 1][(k + 1) % N], filas[a_ + 1][k]))
    bm.to_mesh(me); bm.free(); charco = bpy.data.objects.new("charco", me); sc.collection.objects.link(charco)
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = charco; charco.select_set(True)
    charco.data.materials.append(agua); charco.parent = silla; charco.matrix_parent_inverse.identity()
    bpy.ops.object.shade_smooth()
    agua_objs = [charco]
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=bajo.z - 0.02, location=(bajo.x, bajo.y, (bajo.z - 0.02) / 2)); chorro = bpy.context.object
    chorro.data.materials.append(agua); chorro.parent = silla; chorro.matrix_parent_inverse.identity(); agua_objs.append(chorro)
    for k in range(14):
        a = random.uniform(0, 6.28); r = random.uniform(0.1, 0.2)
        p = Vector((bajo.x + r * math.cos(a), bajo.y + r * math.sin(a), 0.75)); h = bvhw.ray_cast(p, Vector((0, 0, -1)))
        if h[0] is None: continue
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.004, 0.008), location=h[0] + Vector((0, 0, 0.002))); g = bpy.context.object
        g.scale.z = 0.45; g.data.materials.append(agua); bpy.ops.object.shade_smooth(); g.parent = silla; g.matrix_parent_inverse.identity(); agua_objs.append(g)
    # 4) muchas sillas en el pasto (algunas apiladas), blancas y unas de color
    colores = [(0.9, 0.9, 0.87), (0.9, 0.9, 0.87), (0.9, 0.9, 0.87), (0.25, 0.45, 0.2), (0.85, 0.25, 0.15), (0.2, 0.35, 0.75)]
    mats = [silla_pro.plastico(c, f"plast{i}") for i, c in enumerate(colores)]
    muchas = []
    for i in range(-2, 3):
        for j in range(-1, 3):
            if (i, j) == (0, 0): continue
            base = Vector((i * 1.05 + random.uniform(-0.08, 0.08), j * 1.05 + random.uniform(-0.08, 0.08), 0))
            alto = random.choice([1, 1, 1, 2, 3])
            m = random.choice(mats); rz = random.uniform(-0.35, 0.35)
            for k in range(alto):
                c = copia((0, atras * 0.01 * k, 0.075 * k), rz, loc=base); c.data = silla.data.copy(); c.data.materials.clear(); c.data.materials.append(m); muchas.append(c)
    def mostrar(*grupos):
        todos = pila + agua_objs + muchas
        for o in todos: o.hide_render = True
        for g in grupos:
            for o in g: o.hide_render = False

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
cam.data.dof.use_dof = True; cam.data.dof.focus_object = silla; cam.data.dof.aperture_fstop = 2.8
if not FIJAS:
    TOMAS = [("jardin_general", (0.9, -2.9, 1.1), (0.0, 0.4, 0.5)), ("jardin_bajo", (1.0, -1.5, 0.35), (0.0, 0.0, 0.42))]
    for nombre, pos, mira in TOMAS:
        cam.location = Vector(pos); cam.rotation_euler = (Vector(mira) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, nombre + ("_brillante" if BRILLO else "") + ".png"); bpy.ops.render.render(write_still=True)
else:
    sc.view_settings.exposure = -0.1
    foco = bpy.data.objects.new("foco", None); sc.collection.objects.link(foco); cam.data.dof.focus_object = foco
    H0 = hoyo_w
    FIJAS_T = [("fija1_hoyo", [], H0 + silla.matrix_world.to_3x3() @ Vector((0.2, -0.55, 0.35)), H0, H0, 45, 2.8),
               ("fija2_apiladas", [pila], Vector((1.2, -1.9, 1.25)), Vector((0, 0, 0.55)), Vector((0, 0, 0.55)), 40, 4.0),
               ("fija3_lluvia", [agua_objs], H0 + silla.matrix_world.to_3x3() @ Vector((0.3, -0.75, 0.3)), H0 + Vector((0, 0, -0.02)), H0, 40, 4.0),
               ("fija4_muchas", [muchas], Vector((1.8, -3.8, 2.4)), Vector((0, 1.3, 0.3)), Vector((0, 1.0, 0.4)), 30, 8.0)]
    SOLO = [x for x in os.environ.get("SOLO", "").split(",") if x]
    for nombre, grupos, pos, mira, enfoque, lente, fst in FIJAS_T:
        if SOLO and nombre not in SOLO: continue
        mostrar(*grupos); cam.data.lens = lente; cam.data.dof.aperture_fstop = fst; foco.location = enfoque
        cam.location = pos; cam.rotation_euler = (mira - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, nombre + ".png"); bpy.ops.render.render(write_still=True)
json.dump(USADOS, open(os.path.join(OUT, "assets_usados.json"), "w"), indent=1)
print("ASSETS", USADOS)
