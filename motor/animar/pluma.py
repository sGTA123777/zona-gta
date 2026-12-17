# Pluma tipo "Cristal" (cuerpo hexagonal transparente, tapa azul con clip) modelada con medidas reales.
# Los 2 hoyitos del video: el de la punta de la tapa (seguridad, ISO 11540) y el del costado del cuerpo (presión de la tinta).
# hacer() devuelve un Empty raíz (la pluma acostada sobre una cara plana, punta hacia -X) y las posiciones de los hoyos.
import bpy, math
from mathutils import Vector

def _mat(nombre, color, rough=0.3, metal=0.0, trans=0.0, ior=1.5, coat=0.0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    return m

def _activo(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)

def _restar(o, cortador):
    md = o.modifiers.new("corte", "BOOLEAN"); md.object = cortador; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    _activo(o); bpy.ops.object.modifier_apply(modifier="corte"); bpy.data.objects.remove(cortador)

def _bisel(o, ancho, seg=3):
    b = o.modifiers.new("bisel", "BEVEL"); b.width = ancho; b.segments = seg; b.limit_method = 'ANGLE'
    _activo(o); bpy.ops.object.modifier_apply(modifier="bisel")

def _cil(r, largo, z0, vert=48, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=vert, radius=r, depth=largo, location=(0, 0, z0 + largo / 2))
    else: bpy.ops.mesh.primitive_cone_add(vertices=vert, radius1=r, radius2=r2, depth=largo, location=(0, 0, z0 + largo / 2))
    return bpy.context.object

def hacer(color_tapa=(0.015, 0.09, 0.55), tinta=0.7):
    M = {"cristal": _mat("plastico_cristal", (0.97, 0.98, 1.0), 0.06, trans=1.0, ior=1.49, coat=0.3),
         "tapa": _mat("plastico_tapa", color_tapa, 0.28, coat=0.2),
         "laton": _mat("laton", (0.92, 0.72, 0.38), 0.22, metal=1.0),
         "acero": _mat("acero", (0.8, 0.8, 0.82), 0.15, metal=1.0),
         "tubo": _mat("tubo_tinta", (0.95, 0.95, 0.95), 0.2, trans=0.8),
         "tinta": _mat("tinta", (0.01, 0.03, 0.4), 0.15)}
    piezas = []
    AP = 0.0039                       # apotema del hexágono (7.8 mm entre caras)
    RH = AP / math.cos(math.radians(30))
    # cuerpo hexagonal (z = 0.012 .. 0.135), hueco por dentro para el tubo de tinta
    cuerpo = _cil(RH, 0.123, 0.012, vert=6); cuerpo.rotation_euler.z = math.radians(30)
    _activo(cuerpo); bpy.ops.object.transform_apply(rotation=True)
    _bisel(cuerpo, 0.0005, 2)
    _restar(cuerpo, _cil(0.0019, 0.13, 0.008))
    # hoyito del costado (lado -X, que queda hacia arriba al acostarla), a 7 cm de la punta
    Z_HOYO_CUERPO = 0.07
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0006, depth=0.006, location=(-0.003, 0, Z_HOYO_CUERPO), rotation=(0, math.radians(90), 0))
    _restar(cuerpo, bpy.context.object)
    cuerpo.data.materials.clear(); cuerpo.data.materials.append(M["cristal"]); piezas.append(cuerpo)
    # cono delantero transparente + punta de latón + balín
    cono = _cil(AP * 0.98, 0.012, 0.0, vert=48, r2=0.0021); cono.rotation_euler.x = math.pi; _activo(cono); bpy.ops.object.transform_apply(rotation=True)
    cono.location.z = 0.0; cono.data.materials.clear(); cono.data.materials.append(M["cristal"]); piezas.append(cono)
    punta = _cil(0.0021, 0.004, -0.004, vert=32, r2=0.0008); punta.rotation_euler.x = math.pi; _activo(punta); bpy.ops.object.transform_apply(rotation=True)
    punta.data.materials.clear(); punta.data.materials.append(M["laton"]); piezas.append(punta)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.00045, location=(0, 0, -0.0043)); bal = bpy.context.object; bal.data.materials.clear(); bal.data.materials.append(M["acero"]); piezas.append(bal)
    # tubo de tinta y tinta (70 % lleno, desde la punta)
    tubo = _cil(0.0015, 0.122, 0.004); tubo.data.materials.clear(); tubo.data.materials.append(M["tubo"]); piezas.append(tubo)
    tin = _cil(0.00115, 0.122 * tinta, 0.005); tin.data.materials.clear(); tin.data.materials.append(M["tinta"]); piezas.append(tin)
    # tapón trasero
    tap = _cil(0.0034, 0.008, 0.131); _bisel(tap, 0.0006); tap.data.materials.clear(); tap.data.materials.append(M["tapa"]); piezas.append(tap)
    # tapa (cubre la punta): extremo cerrado en z = -0.016, abierta hacia +z; hoyo en el centro del extremo
    tapa = _cil(0.0056, 0.05, -0.016, vert=64); _bisel(tapa, 0.0012, 4)
    _restar(tapa, _cil(AP * 1.02, 0.05, -0.012, vert=64))
    Z_HOYO_TAPA = -0.016
    _restar(tapa, _cil(0.0011, 0.01, -0.02, vert=24))
    # clip: puente en el extremo cerrado y lengüeta a lo largo de la tapa
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.0068, 0, -0.012)); puente = bpy.context.object; puente.scale = (0.0024, 0.0024, 0.005)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.0076, 0, 0.006)); leng = bpy.context.object; leng.scale = (0.001, 0.0024, 0.036)
    leng.rotation_euler.y = math.radians(-1.5)
    for o in (puente, leng): _activo(o); bpy.ops.object.transform_apply(scale=True, rotation=True); _bisel(o, 0.00045, 4)
    _activo(tapa); puente.select_set(True); leng.select_set(True); bpy.ops.object.join()
    tapa.data.materials.clear(); tapa.data.materials.append(M["tapa"]); piezas.append(tapa)
    for o in piezas:
        _activo(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)) if hasattr(bpy.ops.object, "shade_smooth_by_angle") else bpy.ops.object.shade_smooth()
    raiz = bpy.data.objects.new("pluma", None); bpy.context.scene.collection.objects.link(raiz)
    for o in piezas: o.parent = raiz
    # acostada: eje Z -> +X (punta en x=0, tapa hacia -X); el lado del hoyo y el clip quedan arriba.
    # La tapa es más gruesa que el cuerpo: la pluma se apoya en la tapa y en la cola, un poquito inclinada (como en la vida real).
    def minz(o):
        mw = o.matrix_world; return min((mw @ v.co).z for v in o.data.vertices)
    tilt = 0.0
    for _ in range(40):
        raiz.rotation_euler = (0, math.radians(90) + tilt, 0); raiz.location = (0, 0, 0); bpy.context.view_layer.update()
        dt, dc = minz(tapa), minz(cuerpo); tilt += (dc - dt) * 4.0
    raiz.location.z = -min(minz(tapa), minz(cuerpo)) + 0.00005
    bpy.context.view_layer.update(); print("PLUMA inclinación °", math.degrees(tilt))
    R = raiz.matrix_world
    return {"raiz": raiz, "tapa": tapa, "piezas": piezas,
            "hoyo_tapa": R @ Vector((0, 0, Z_HOYO_TAPA - 0.0002)), "hoyo_cuerpo": R @ Vector((-AP, 0, Z_HOYO_CUERPO)), "eje": R.to_3x3() @ Vector((0, 0, 1)),
            "M": M}
