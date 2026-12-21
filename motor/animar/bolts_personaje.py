# Professor Bolts (Profe Tuercas) como personaje para cualquier escena: tornillo de acero con lentes, ojos, bigote y tuerca verde.
# Uso dentro de un script de Blender:  from bolts_personaje import hacer_bolts;  B = hacer_bolts()
#   B["raiz"] = vacío padre (muévelo/gíralo),  B["ojos"] = pupilas (para mirar),  B["vidrios"] = lentes (brillo)
# La geometría es la misma de marca_bolts.py (logo del canal). Mide ~2.3 unidades de alto (z -0.6 a 1.9) con la raíz en z=0.
import bpy, math
from mathutils import Vector

def _mat(n, col, met=0.0, rou=0.4):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rou
    return m

def hacer_bolts(escala=1.0, contorno=None):
    acero = _mat("b_acero", (0.86, 0.88, 0.92), 0.55, 0.28); verde = _mat("b_verde", (0.03, 0.45, 0.02), 0.0, 0.35)
    negro = _mat("b_negro", (0.02, 0.02, 0.02), 0.2, 0.3); blanco = _mat("b_blanco", (0.96, 0.96, 0.96), 0, 0.3)
    vidrio = _mat("b_vidrio", (0.85, 0.95, 1.0), 0, 0.03); vidrio.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    try: vidrio.surface_render_method = 'BLENDED'
    except Exception: pass
    partes, ojos, vidrios = [], [], []
    def o(): return bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.66, depth=0.55, location=(0, 0, 1.6)); cab = o(); cab.rotation_euler.z = math.pi / 6
    b = cab.modifiers.new("b", "BEVEL"); b.width = 0.05; b.segments = 4; cab.data.materials.append(acero); bpy.ops.object.shade_smooth(); partes.append(cab)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.3, depth=1.7, location=(0, 0, 0.5)); v = o(); v.data.materials.append(acero); bpy.ops.object.shade_smooth(); partes.append(v)
    for k in range(22):   # rosca
        bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.035, major_segments=32, minor_segments=6, location=(0, 0, -0.25 + k * 0.066))
        t = o(); t.rotation_euler = (math.radians(3), 0, 0); t.data.materials.append(acero); partes.append(t)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.5, depth=0.3, location=(0, 0, 0.35)); tu = o(); tu.rotation_euler.z = math.pi / 6
    b = tu.modifiers.new("b", "BEVEL"); b.width = 0.04; b.segments = 3; tu.data.materials.append(verde); bpy.ops.object.shade_smooth(); partes.append(tu)
    Y = -0.575
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.03, location=(sx * 0.22, Y - 0.03, 1.6)); a = o(); a.rotation_euler = (math.pi / 2, 0, 0); a.data.materials.append(negro); partes.append(a)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.01, location=(sx * 0.22, Y - 0.04, 1.6)); g = o(); g.rotation_euler = (math.pi / 2, 0, 0); g.data.materials.append(vidrio); partes.append(g); vidrios.append(g)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(sx * 0.2, Y + 0.02, 1.6)); e = o(); e.scale.y = 0.4; e.data.materials.append(blanco); partes.append(e)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.038, location=(sx * 0.2, Y - 0.01, 1.59)); p = o(); p.scale.y = 0.4; p.data.materials.append(negro); partes.append(p); ojos.append(p)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.5, location=(sx * 0.48, Y + 0.25, 1.62)); pa = o(); pa.rotation_euler = (math.pi / 2, 0, 0); pa.data.materials.append(negro); partes.append(pa)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.13, location=(0, Y - 0.03, 1.62)); pu = o(); pu.rotation_euler = (0, math.pi / 2, 0); pu.data.materials.append(negro); partes.append(pu)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, Y - 0.005, 1.43)); bi = o(); bi.scale = (2.0, 0.45, 0.6); bi.data.materials.append(negro); bpy.ops.object.shade_smooth(); partes.append(bi)
    # boca (arco negro): cambia de forma con la emoción si se escala
    bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.02, location=(0, Y - 0.01, 1.47)); bo = o(); bo.rotation_euler = (math.pi / 2, 0, 0); bo.scale = (1, 0.5, 1); bo.data.materials.append(negro); partes.append(bo)
    bpy.ops.object.empty_add(location=(0, 0, 0)); raiz = o(); raiz.name = "bolts"
    for p in partes:
        p.parent = raiz
        if contorno: contorno(p)
    raiz.scale = (escala, escala, escala)
    base_ojos = {p.name: p.location.copy() for p in ojos}
    def mirar(dx, dz):   # mueve las pupilas dentro del ojo (dx, dz en -1..1)
        for p in ojos: p.location = base_ojos[p.name] + Vector((dx * 0.03, 0, dz * 0.03))
    return {"raiz": raiz, "ojos": ojos, "vidrios": vidrios, "boca": bo, "mirar": mirar, "acero": acero}
