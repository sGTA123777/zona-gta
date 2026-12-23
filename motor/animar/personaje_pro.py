# modelo de IA + dibujo original proyectado al frente (cara nítida) + luz de cómic
import bpy, sys, math, numpy as np, cv2
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
f, img, out, piso = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); s = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True) if not o.parent else None
if o.parent: M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
import bmesh
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
if piso > 0:   # quita la tarima que inventó el modelo
    zs = min(v.co.z for v in bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zs + piso], context='VERTS')
    # deja solo la pieza más grande
    vis, best = set(), []
    for v in bm.verts:
        if v in vis: continue
        st, comp = [v], []; vis.add(v)
        while st:
            a = st.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in vis: vis.add(b); st.append(b)
        if len(comp) > len(best): best = comp
    k = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in k], context='VERTS')
bm.normal_update(); bm.to_mesh(o.data); bm.free(); me = o.data; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
P = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); h = hi[2] - lo[2]; print("DIM", hi - lo, len(P))
I = cv2.imread(img, cv2.IMREAD_UNCHANGED); H_, W_ = I.shape[:2]
bg = np.median(np.concatenate([I[:H_ // 2, :20, :3].reshape(-1, 3), I[:H_ // 2, -20:, :3].reshape(-1, 3)]), 0); mk = np.full((H_, W_), cv2.GC_BGD, np.uint8); mk[int(H_ * .03):int(H_ * .985), int(W_ * .16):int(W_ * .84)] = cv2.GC_PR_FGD; cv2.grabCut(I[..., :3].copy(), mk, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK); m = ((mk == 1) | (mk == 3)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7))); nl, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print("dibujo", x0, x1, y0, y1, "aspecto", (x1 - x0) / (y1 - y0), "modelo", (hi[0] - lo[0]) / h)
cv2.imwrite(out + "_mask.jpg", I[..., :3] * m[..., None])
u = (x0 + (P[:, 0] - lo[0]) / (hi[0] - lo[0]) * (x1 - x0)) / W_; v = 1 - (y1 - (P[:, 2] - lo[2]) / h * (y1 - y0)) / H_
bv = BVHTree.FromPolygons(P.tolist(), [tuple(p.vertices) for p in me.polygons]); d = np.zeros(len(P), np.float32); me2 = cv2.erode(m, np.ones((5, 5)))
for i in range(len(P)):
    if N[i, 1] < -.12:
        r = bv.ray_cast(V(P[i]) + V((0, -.004 * h, 0)), V((0, -1, 0)))
        ok = r[0] is None and me2[min(H_ - 1, max(0, int((1 - v[i]) * H_))), min(W_ - 1, max(0, int(u[i] * W_)))]
        d[i] = min(1, max(0, (-N[i, 1] - .12) / .35)) if ok else 0
E_ = np.array([e.vertices[:] for e in me.edges])
for _ in range(2): a = d.copy(); c = np.ones(len(d)); np.add.at(a, E_[:, 0], d[E_[:, 1]]); np.add.at(a, E_[:, 1], d[E_[:, 0]]); np.add.at(c, E_[:, 0], 1); np.add.at(c, E_[:, 1], 1); d = np.minimum(d * 1.0 + 0, a / c)
at = me.attributes.new("py", 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set("vector", np.stack([u, v, d], 1).astype(np.float32).ravel())
mt = me.materials[0]; nt = mt.node_tree; tex = max([n for n in nt.nodes if n.type == 'TEX_IMAGE'], key=lambda n: any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links)); im = tex.image
uvl = me.uv_layers[0]; lu = np.zeros(len(me.loops) * 2, np.float32); uvl.data.foreach_get("uv", lu); lu = lu.reshape(-1, 2); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], -1)
UV = np.zeros((len(P), 2), np.float32); UV[lv] = lu; A = px[np.clip((UV[:, 1] * im.size[1]).astype(int), 0, im.size[1] - 1), np.clip((UV[:, 0] * im.size[0]).astype(int), 0, im.size[0] - 1), :3]; Bc = I[np.clip(((1 - v) * H_).astype(int), 0, H_ - 1), np.clip((u * W_).astype(int), 0, W_ - 1), :3][:, ::-1] / 255.
sk = (d > .5) & (Bc[:, 0] > .25) & (Bc[:, 0] < .8) & (Bc[:, 0] > Bc[:, 1] * 1.2) & (Bc[:, 1] > Bc[:, 2] * 1.05) & (A[:, 0] > .25) & (A[:, 1] > .1); ga = np.median(Bc[sk] ** 2.2, 0) / np.median(A[sk] ** 2.2, 0) if sk.sum() > 500 else np.ones(3); print("ganancia piel", ga, sk.sum())
at2 = me.attributes.new("piel", 'FLOAT', 'POINT'); at2.data.foreach_set("value", ((A[:, 0] > .22) & (A[:, 0] > A[:, 1] * 1.25) & (A[:, 1] > A[:, 2] * 1.05) & (A[:, 1] > .12)).astype(np.float32))
mt = bpy.data.materials.new("comic"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); L = nt.links; nn = lambda t: nt.nodes.new(t)
t1 = nn('ShaderNodeTexImage'); t1.image = im; t2 = nn('ShaderNodeTexImage'); t2.image = bpy.data.images.load(img); a = nn('ShaderNodeAttribute'); a.attribute_name = "py"; sep = nn('ShaderNodeSeparateXYZ'); L.new(a.outputs['Vector'], sep.inputs[0]); L.new(a.outputs['Vector'], t2.inputs[0]); mx = nn('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sep.outputs[2], mx.inputs[0]); gm = nn('ShaderNodeMix'); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs[7].default_value = (*ga.tolist(), 1); a2 = nn('ShaderNodeAttribute'); a2.attribute_name = 'piel'; L.new(a2.outputs['Fac'], gm.inputs[0]); L.new(t1.outputs[0], gm.inputs[6]); L.new(gm.outputs[2], mx.inputs[6]); L.new(t2.outputs[0], mx.inputs[7])
df = nn('ShaderNodeBsdfDiffuse'); s2 = nn('ShaderNodeShaderToRGB'); L.new(df.outputs[0], s2.inputs[0]); r = nn('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; e = r.color_ramp.elements; e[0].position = .10; e[0].color = (.52, .46, .60, 1); e[1].position = .26; e[1].color = (.98, .96, .94, 1); q = e.new(.72); q.color = (1.0, .98, .95, 1); q = e.new(.95); q.color = (1.22, 1.18, 1.1, 1); L.new(s2.outputs[0], r.inputs[0])
ml = nn('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs[0].default_value = 1; ml.clamp_result = False; L.new(mx.outputs[2], ml.inputs[6]); L.new(r.outputs[0], ml.inputs[7])
em = nn('ShaderNodeEmission'); L.new(ml.outputs[2], em.inputs[0]); ou = nn('ShaderNodeOutputMaterial'); L.new(em.outputs[0], ou.inputs[0]); me.materials.clear(); me.materials.append(mt)
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend"); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .03, .08, 1)
su = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN')); su.data.energy = 3.4; su.data.angle = .02; s.collection.objects.link(su); su.rotation_euler = (math.radians(52), 0, math.radians(-38))
c = V(((lo + hi) / 2).tolist()); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 70; s.render.resolution_x, s.render.resolution_y = 520, 760; s.view_settings.view_transform = 'Standard'
rim = bpy.data.objects.new("r", bpy.data.lights.new("r", 'SUN')); rim.data.energy = 2.2; s.collection.objects.link(rim); rim.rotation_euler = (math.radians(-62), 0, math.radians(35))
s.render.resolution_x, s.render.resolution_y = 540, 960; K = 0; os_ = __import__("os"); os_.makedirs("giro_" + out, exist_ok=True)
def cuadro(a, z, sub=0):
    global K; g = math.radians(a - 90); t = V((c.x, c.y, hi[2] - .115 * h)) if z else c; D = (.86 if z else 2.9) * h; cam.location = t + V((math.cos(g) * D, math.sin(g) * D, (.03 if z else .10) * h)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f"/tmp/k3/giro_{out}/{K:03d}.png"; bpy.ops.render.render(write_still=True); K += 1
for i in range(72): cuadro(360 * i / 72, 0)
for i in range(48): cuadro(38 * math.sin(2 * math.pi * i / 48), 1)
