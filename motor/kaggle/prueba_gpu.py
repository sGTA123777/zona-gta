# Corre DENTRO de Kaggle (con GPU): mide cuánto tarda Blender en un cuadro con Cycles en GPU y con EEVEE.
import subprocess, sys, time, os
print(subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv", shell=True, capture_output=True, text=True).stdout, flush=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bpy==5.3.1"], check=True)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=False); sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
for o in list(bpy.data.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o)
for k in range(40):
    bpy.ops.mesh.primitive_monkey_add(location=((k % 8) - 3.5, (k // 8) * 1.5, 0)); bpy.ops.object.modifier_add(type='SUBSURF'); bpy.context.object.modifiers[-1].levels = 2
os.makedirs("/kaggle/working", exist_ok=True)
prefs = bpy.context.preferences.addons["cycles"].preferences
for tipo in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = tipo; prefs.get_devices()
        for d in prefs.devices: d.use = d.type == tipo
        print(tipo, [d.name for d in prefs.devices if d.use], flush=True); break
    except Exception as e: print("sin", tipo, e)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
for i in range(3):
    t = time.time(); sc.render.filepath = f"/kaggle/working/cycles_{i}.png"; bpy.ops.render.render(write_still=True); print("CYCLES GPU cuadro", i, round(time.time() - t, 2), "s", flush=True)
try:
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24
    for i in range(3):
        t = time.time(); sc.render.filepath = f"/kaggle/working/eevee_{i}.png"; bpy.ops.render.render(write_still=True); print("EEVEE cuadro", i, round(time.time() - t, 2), "s", flush=True)
except Exception as e: print("EEVEE falló", e, flush=True)
