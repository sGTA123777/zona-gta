# Vista previa de modelos de Sketchfab: 2 vistas de cada uno, luz neutra
import bpy, os, sys, math, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sketchfab
OUT = os.path.abspath("out"); os.makedirs(OUT, exist_ok=True)
UIDS = [x.split()[0] for x in open("jobs/ver_modelos.txt").read().splitlines() if x.strip()]
for uid in UIDS:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 640, 640; sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.82, 0.85, 1)
    try: objs = sketchfab.importar(uid)
    except Exception as e: print("FALLA", uid, e); continue
    ms = [o for o in objs if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); c = (lo + hi) / 2; r = (hi - lo).length / 2
    print(uid, "tam", [round(x, 2) for x in (hi - lo)], "mallas", len(ms))
    bpy.ops.object.light_add(type='SUN', rotation=(0.8, 0.2, 0.6)); bpy.context.object.data.energy = 3
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 1e4; cam.data.clip_start = r / 1000
    for k, (dx, dy, dz) in enumerate([(1.2, -2.2, 0.8), (-1.6, -1.2, 0.5)]):
        cam.location = c + Vector((dx, dy, dz)).normalized() * r * 2.4; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, f"{uid[:8]}_{k}.png"); bpy.ops.render.render(write_still=True)
json.dump(sketchfab.CREDITOS, open(os.path.join(OUT, "creditos.json"), "w"), indent=1)
