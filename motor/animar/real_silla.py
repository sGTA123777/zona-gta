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
W, H = int(os.environ.get("W", 1080)), int(os.environ.get("H", 1920))
SAMPLES = int(os.environ.get("SAMPLES", 160))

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
hd = elegir("hdris", ["kloofendal_48d_partly_cloudy_puresky", "venice_sunset", "golden_bay"], ["sunset"])
USADOS.append(("hdri", hd)); fh = S.get(f"{API}/files/{hd}", timeout=60).json(); hp = bajar(fh["hdri"]["2k"]["hdr"]["url"])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hp)
mpw = nt.nodes.new("ShaderNodeMapping"); tcw = nt.nodes.new("ShaderNodeTexCoord"); mpw.inputs["Rotation"].default_value = (0, 0, math.radians(200))
nt.links.new(tcw.outputs["Generated"], mpw.inputs[0]); nt.links.new(mpw.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
nt.nodes["Background"].inputs[1].default_value = 1.0
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(68), 0, math.radians(215))); sol = bpy.context.object
sol.data.energy = 4.0; sol.data.angle = math.radians(1.5); sol.data.color = (1.0, 0.82, 0.62)

# materiales PBR reales
m_pared = textura("pared", ["painted_plaster_wall", "plastered_wall", "beige_wall_001"], ["plaster"], escala=1.5)
# tinte amarillo mostaza (como la casa de Stupy Doo) multiplicado sobre el yeso
nt2 = m_pared.node_tree; b2 = nt2.nodes["Principled BSDF"]; lk = b2.inputs["Base Color"].links
if lk:
    src = lk[0].from_socket; tin = nt2.nodes.new("ShaderNodeMix"); tin.data_type = 'RGBA'; tin.blend_type = 'MULTIPLY'; tin.inputs["Factor"].default_value = 1.0
    tin.inputs["B"].default_value = (0.95, 0.55, 0.12, 1); nt2.links.new(src, tin.inputs["A"]); nt2.links.new(tin.outputs["Result"], b2.inputs["Base Color"])
m_losa = textura("losa", ["concrete_floor_02", "concrete_tiles", "concrete_floor_worn_001"], ["concrete"], escala=1.0)
m_grava = textura("grava", ["gravel_floor", "gravel_concrete", "rocks_ground_02", "gravel_floor_02"], ["gravel"], escala=3.0, desplaza=0.03)
m_tierra = textura("tierra", ["brown_mud_leaves_01", "forest_ground_04", "aerial_grass_rock"], ["ground"], escala=2.0)

# suelo: tierra base, franja de grava junto a la pared, losas de concreto
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); suelo = bpy.context.object; suelo.data.materials.append(m_tierra)
grava = caja("grava", (6, 0.7, 0.04), (0, 1.45, 0.0), m_grava, 0)
sub = grava.modifiers.new("s", "SUBSURF"); sub.subdivision_type = 'SIMPLE'; sub.levels = 0; sub.render_levels = 5
grava.cycles.use_adaptive_subdivision = False
for i in range(-3, 4):
    for j in range(-2, 1):
        caja(f"losa{i}{j}", (0.58, 0.58, 0.05), (i * 0.62 + (0.31 if j % 2 else 0), j * 0.62 + 0.4, 0.0), m_losa, 0.006)
pared = caja("pared", (6, 0.2, 3.0), (0, 1.9, 1.5), m_pared, 0.01)
# rodapié de concreto
caja("rodapie", (6, 0.23, 0.12), (0, 1.79, 0.06), m_losa, 0.005)

# pasto real: brizna de Poly Haven repartida con partículas sobre la tierra de los lados
try:
    raizP, nuevosP = modelo(["grass_medium_01", "grass_medium_02"], ["grass"])
    cP = coleccion(raizP, nuevosP, "pasto_col")
    for lado in (-1, 1):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(lado * 3.3, -0.3, 0.001)); pp = bpy.context.object; pp.scale = (1.6, 3.2, 1)
        bpy.ops.object.transform_apply(scale=True); pp.data.materials.append(m_tierra)
        ps = pp.modifiers.new("pasto", "PARTICLE_SYSTEM").particle_system.settings
        ps.type = 'HAIR'; ps.count = 3500; ps.render_type = 'COLLECTION'; ps.instance_collection = cP
        ps.use_advanced_hair = True; ps.use_rotations = True; ps.rotation_mode = 'OB_Z'; ps.phase_factor_random = 2.0
        ps.particle_size = 1.0; ps.size_random = 0.5; ps.hair_length = 1.0
except Exception as e:
    print("PASTO FALLÓ", e)

# plantas en maceta / arbustos junto a la pared
for k, (pref, pal, x) in enumerate([(["potted_plant_04", "potted_plant_01"], ["potted"], -1.9),
                                   (["potted_plant_02", "potted_plant_01"], ["potted"], 2.0)]):
    try:
        r, nv = modelo(pref, pal); r.location = (x, 1.45, 0.02); r.rotation_euler = (0, 0, random.uniform(0, 6.28)); r.scale = (1.3, 1.3, 1.3)
    except Exception as e: print("PLANTA FALLÓ", e)

# la silla monobloc (nuestro modelo) con plástico realista
silla = silla_pro.hacer_brazos(silla_pro.plastico((0.88, 0.87, 0.84)))
silla.location = (0.15, 0.35, 0.05); silla.rotation_euler = (0, 0, math.radians(-18))

# cámara
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 35
cam.data.dof.use_dof = True; cam.data.dof.focus_object = silla; cam.data.dof.aperture_fstop = 4.0
TOMAS = [("real_general", (1.3, -2.3, 1.05), (0.1, 0.6, 0.55)), ("real_cerca", (0.75, -0.9, 0.95), (0.15, 0.45, 0.55))]
for nombre, pos, mira in TOMAS:
    cam.location = Vector(pos); cam.rotation_euler = (Vector(mira) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, nombre + ".png"); bpy.ops.render.render(write_still=True)
json.dump(USADOS, open(os.path.join(OUT, "assets_usados.json"), "w"), indent=1)
print("ASSETS", USADOS)
