"""Prueba de 5 s del estilo nuevo: Cristiano adulto, estadio de noche, patada real (CMU 10_03). A,B cuadros a 24 fps; OUT carpeta."""
import os, sys, math, random, bpy, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import actor; from actor import Actor, RELOJ, mezcla; from set_comic import *; import set_comic as C
MC = np.load(os.environ.get("MC", os.path.join(AQ, "humano_datos", "patada.npy"))); sen = math.sin; OUT = os.environ.get("OUT", "frames"); os.makedirs(OUT, exist_ok=True)
def estadio(t, tono=("050914", "14305e"), hz=.52, desp=0., luces=1., circ=(.5, .86, .62, .15), sem=3, foco=1.):
    """noche de estadio: gradas con gente desenfocada y flashes, reflectores con destello ancho, neblina y pasto con círculo de luz"""
    q = 2; w, h = W // q, H // q; r = random.Random(sem); f = cv2.resize(grad(tono[0], tono[1], 1.1), (w, h)); e_ = E_ / q; g = np.zeros((h, w, 3), np.float32); top = hz - .34
    ms = np.clip((np.arange(h) / h - top + .05) / .10, 0, 1)[:, None, None]; f = f * (1 - ms) + (BGR(tono[0]) * .7) * ms; f = f.astype(np.float32)   # la grada, más oscura que el cielo, sin corte duro
    for fila in range(15):
        y = top + .02 + (hz - top - .03) * fila / 14
        for c in range(34): x = (c + .5 * (fila % 2) + r.uniform(-.2, .2)) / 33 * 1.7 - .35 + desp * (.45 + .01 * fila); v = r.uniform(.25, .8); co = r.choice((tono[1], tono[1], "c23040", "2f7a52", "c9b48a")); b = .010 * sen(t * 6 + r.random() * 30); cv2.circle(g, (int(x * w), int((y + b * .4) * h)), int(9.5 * e_ * 1.25), tuple(map(float, BGR(co) * v * .55)), -1, cv2.LINE_AA)
    f = np.maximum(f, cv2.GaussianBlur(g, (0, 0), 3.2 * e_ * foco)); g[:] = 0
    for k in range(60):   # flashes de cámaras y bokeh
        x = (r.random() * 1.6 - .3 + desp * .45) * w; y = (top + r.random() * (hz - top - .02)) * h; fr, fa = r.uniform(2, 6), r.uniform(0, 6.3); v = max(0, sen(t * fr + fa)) ** 6; s = r.uniform(2.5, 9) * e_ * 1.3; cv2.circle(g, (int(x), int(y)), max(1, int(s)), tuple(map(float, BGR("dfe9ff") * (.10 + .9 * v))), -1, cv2.LINE_AA)
    f += cv2.GaussianBlur(g, (0, 0), 1.6 * e_ * foco) * .8 + cv2.GaussianBlur(g, (0, 0), 9 * e_) * .8; l = np.zeros((h, w, 3), np.float32)
    for x, y, s in ((.06, .115, 1.15), (.50, .055, .85), (.95, .13, 1.15), (.27, .165, .6), (.75, .175, .6)): X, Y = int((x + desp * .6) * w), int(y * h); cv2.circle(l, (X, Y), int(27 * s * e_ * 1.3), (255, 250, 242), -1, cv2.LINE_AA); cv2.ellipse(l, (X, Y), (int(170 * s * e_ * 1.3), max(1, int(1.5 * s * e_ * 1.3))), 0, 0, 360, (96, 78, 62), -1, cv2.LINE_AA)
    c = cv2.resize(l, (w // 4, h // 4), interpolation=cv2.INTER_AREA); ti = BGR(tono[1]) / BGR(tono[1]).max() * .75 + .35; f += luces * (cv2.GaussianBlur(l, (0, 0), 3.0 * e_) * 1.25 + cv2.resize(cv2.GaussianBlur(c, (0, 0), 4 * e_), (w, h)) * 1.3 * ti + cv2.resize(cv2.GaussianBlur(c, (0, 0), 17 * e_), (w, h)) * 3.6 * ti)
    ne = np.exp(-((np.arange(h) / h - hz) / .10) ** 2)[:, None, None]; f += ne * BGR(tono[1]) * .55; f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    yb = int(hz * H); a = np.zeros((H, W, 1), np.float32); a[yb:] = 1; pi = np.empty_like(f); pi[:] = BGR("0a2a20")
    for i in range(8):
        y0, y1 = hz + (1 - hz) * (i / 8) ** 1.8, hz + (1 - hz) * ((i + 1) / 8) ** 1.8
        if i % 2: cv2.rectangle(pi, (0, int(y0 * H)), (W, int(y1 * H)), tuple(map(float, BGR("0d3527"))), -1)
    pi += np.exp(-((np.arange(H) / H - hz) / .07) ** 2)[:, None, None] * BGR(tono[1]) * .6
    for k, c_ in ((1.55, .16), (1.22, .22), (1., .34)): e = np.zeros((H, W), np.uint8); cv2.ellipse(e, (int((circ[0] + desp) * W), int(circ[1] * H)), (int(circ[2] * k * W), int(circ[3] * k * H)), 0, 0, 360, 255, -1, cv2.LINE_AA); pi += e[..., None] / 255. * BGR("3f8f6a") * c_
    return np.clip(f, 0, 255) * (1 - a) + pi * a
def orilla(f, r, w=3):   # orilla blanca finita, como recorte
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(w * E_)) + 1,) * 2); m = cv2.GaussianBlur(cv2.dilate(r[..., 3], k), (0, 0), .7).astype(np.float32)[..., None] / 255; f = f * (1 - m) + np.float32((250, 246, 242)) * m; a = r[..., 3:].astype(np.float32) / 255; return f * (1 - a) + r[..., :3].astype(np.float32) * a
def sombra_piso(f, x, y, rx, ry, k=.55): e = np.zeros((H, W), np.uint8); cv2.ellipse(e, (int(x), int(y)), (max(2, int(rx)), max(2, int(ry))), 0, 0, 360, 255, -1, cv2.LINE_AA); a = cv2.GaussianBlur(e, (0, 0), 2 * E_)[..., None] / 255. * k; return f * (1 - a) + np.float32((16, 14, 6)) * a
from bpy_extras.object_utils import world_to_camera_view as w2
def px(p): bpy.context.view_layer.update(); q = w2(S(), S().camera, V(p)); return q.x * W, (1 - q.y) * H, q.z
CORT = [0, 1.0, 2.1, 3.05, 3.85, 5.0]; IMP = 138.
def balon(r=.112):
    """balón redondo de verdad: esfera fina con los 12 pentágonos y las costuras pintados en la superficie (sin piezas pegadas)"""
    n = nodo(); import bmesh; g = (1 + 5 ** .5) / 2; Ve = np.array([v for a in (-1, 1) for b in (-g, g) for v in ((0, a, b), (a, b, 0), (b, 0, a))], float); Ve /= np.linalg.norm(Ve[0]); D = Ve @ Ve.T; ve = (D > .4) & (D < .9)
    F_ = np.array([Ve[a] + Ve[b] + Ve[c] for a in range(12) for b in range(a) for c in range(b) if ve[a, b] and ve[b, c] and ve[a, c]]); F_ /= np.linalg.norm(F_, axis=1)[:, None]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=r); me = bpy.data.meshes.new("balon"); bm.to_mesh(me); bm.free(); C_ = np.zeros(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("center", C_); C_ = C_.reshape(-1, 3); C_ /= np.linalg.norm(C_, axis=1)[:, None]
    ap5, ap6 = .9393, .9149
    X = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); X /= np.linalg.norm(X, axis=1)[:, None]; p5 = np.sort(X @ Ve.T, 1)[:, -1] / ap5; q6 = np.sort(X @ F_.T, 1); p6 = q6[:, -1] / ap6
    me.attributes.new("mancha", 'FLOAT', 'POINT').data.foreach_set("value", np.maximum((p5 - p6) * 60 + .5, 1.5 - (q6[:, -1] - q6[:, -2]) / ap6 * 60).astype(np.float32))   # el borde lo corta el material, fino a cualquier distancia
    o = bpy.data.objects.new("balon", me); S().collection.objects.link(o); o.parent = n; m = mat("f6f4ee").copy(); K = m.node_tree; at = K.nodes.new('ShaderNodeAttribute'); at.attribute_name = "mancha"; rp = K.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = .47; e[1].position = .53; e[0].color = (*lin(hx("f6f4ee")), 1); e[1].color = (*lin(hx("1b1a26")), 1); K.links.new(at.outputs['Fac'], rp.inputs[0])
    for q in K.nodes:
        if q.type == 'MIX' and not q.inputs[6].is_linked: K.links.new(rp.outputs[0], q.inputs[6])
    for x in (m, tinta_mat()): me.materials.append(x)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); q = o.modifiers.new("t", 'SOLIDIFY'); q.thickness = .0035; q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = 1; return n
def golpe(p, s):   # la captura es un pase corto: aquí la pierna sigue hacia arriba, como en un tiro fuerte
    a = V(p["pi"]); p["pi"] = tuple(a + V((.02, -.34, .62)) * s); p["ri"] = (-.25, -1, .5); p["tr"] = (p["tr"][0] - 13 * s, p["tr"][1], p["tr"][2]); e = list(p["pie"]); e[0] = e[0] * (1 - s) - 25 * s; p["pie"] = tuple(e); return p
ES = {}
def monta(i):
    limpia(); a = Actor("cr_kit"); b = balon(); sol((76 if i in (2, 3) else 58, 0, 62 if i == 1 else -30 if i in (0, 4) else -44), 3.1, (1, .97, .92)); q = sol((70, 0, 200 if i == 1 else 150), .9 if i == 1 else 1.2, (.45, .65, 1.)); ambiente((.30, .26, .46), (.50, .26, .85) if i == 1 else (.06, .03, .08) if i in (2, 3) else (.55, .80, 1.), (.75, .35, .45)); p = a.real(MC, IMP); a.pose(**p); bpy.context.view_layer.update(); pt = a.n.matrix_world @ (a.M["foot_r"] @ a.J["dedopie_r"]); 
    for o in a.n.children:
        for md in o.modifiers:
            if md.type == 'SOLIDIFY': md.thickness *= .34 if i in (0, 4) else .55
    if i in (0, 4):   # de cerca la sombra propia ensucia la cara: luz limpia, el dibujo ya trae su volumen
        for l in bpy.data.lights: l.use_shadow = False
    ES.update(a=a, b=b, pie=V((pt.x, pt.y - .10, .112)))
    return a, b
def pisa(f, a):
    for l in "rl":
        w = a.n.matrix_world @ (a.M["foot_" + l] @ a.J["foot_" + l]); x, y, z = px((w.x, w.y - .06, 0)); rr = .17 / max(.3, z) * S().camera.data.lens / 24 * W; f = sombra_piso(f, x, y, rr * 1.25, rr * .38, .6 * max(.15, 1 - w.z * 1.5))
    x, y, z = px((a.n.location.x, a.n.location.y, 0)); rr = .42 / max(.3, z) * S().camera.data.lens / 24 * W; return sombra_piso(f, x, y, rr * 1.3, rr * .34, .30)
def cuadro(t):
    i = max(k for k in range(5) if t >= CORT[k] - 1e-6); e = t - CORT[i]; d = CORT[i + 1] - CORT[i]; k = e / d; RELOJ[0] = t
    if ES.get("i") != i: monta(i); ES["i"] = i
    a, b = ES["a"], ES["b"]; b.location = (0, 0, -9)
    for o in b.children: o.hide_render = i not in (2, 3)
    if i == 0:   # mirada
        r = .5 + .5 * sen(t * 5); a.pose(yaw=8 - 5 * k, tr=(3 - 1.5 * r, 0, 0), cab=(12 - 13 * ss(k, .10, .55), 0, 0), expr="parpado" if .26 < e < .36 else "normal", vivo=.3); z = a.oj; camara((.10 - .06 * k, -1.18 + .30 * ss(k, 0, 1), z - .06), (0, 0, z - .035 + .015 * k), 40, 2 - 4 * k); f = estadio(t, ("04060f", "17386e"), .66, -.08 * k); return acaba(brillo(orilla(f, render(), 4), 236, .25), .55)
    if i == 1:   # carrera, cámara acompañando de lado y abajo
        q = 40 + (112 - 40) * k; p = a.real(MC, q); a.pose(**p, expr="esfuerzo"); x = V(p["pos"]); c = x + V((2.35 - .45 * k, -1.25, .30)); camara(c, x + V((0, -.16, .90)), 34, 5); f = estadio(t, ("0a0612", "3b1c5e"), .60, .55 - 1.15 * k, circ=(.5, .90, .7, .16)); f = pisa(f, a); f = orilla(f, render()); return acaba(f, .5)
    if i == 2:   # el pie llega: cámara al ras, junto al balón
        q = 108 + (IMP - 108) * ss(k, -.15, .62) ** 1.0 if k < .62 else IMP + 5 * (k - .62) / .38; p = golpe(a.real(MC, q), ss(k, .64, .95)); a.pose(**p, expr="esfuerzo" if k < .62 else "grito"); m = max(0, k - .62) / .38; b0 = ES["pie"]; b.location = b0 + V((-.10, -1.15, .34)) * m; b.scale = (1 + .28 * (m > 0) * max(0, 1 - m * 5), 1 - .22 * (m > 0) * max(0, 1 - m * 5), 1); b.rotation_euler = (-14 * m, 0, 0); camara(b0 + V((-.55 + .10 * k, -1.35, .06)), b0 + V((.16, .30, .74)), 31, -7 + 4 * k); f = estadio(t, ("050914", "14305e"), .60, .1, circ=(.5, .88, .8, .16)); f = pisa(f, a); x, y, z = px((b0.x, b0.y, 0)); f = sombra_piso(f, x, y, .12 / z * 30 / 24 * W * 1.2, .035 / z * 30 / 24 * W * 1.2, .6 * (1 - m)); f = orilla(f, render())
        if k >= .62 and m < .34:
            x, y, _ = px(b0); s = 1 - m / .34; f = lineas_vel(f, x / W, y / H, 46, .16, int(t * 24), k=.75 * s); st = np.zeros((H, W), np.uint8); R_ = [(150 if j % 2 else 62) * E_ * (.8 + .6 * (1 - s)) for j in range(18)]; cv2.fillPoly(st, [np.int32([[x + R_[j] * math.cos(j * math.pi / 9 + .2), y + R_[j] * math.sin(j * math.pi / 9 + .2)] for j in range(18)])], 255, cv2.LINE_AA); f = f + st[..., None] / 255. * (np.float32((170, 240, 255)) - f) * s; f = f + 255 * .22 * max(0, 1 - m / .08)
        return acaba(np.clip(f, 0, 255), .45)
    if i == 3:   # el balón sale hacia la cámara
        q = 142 + 4 * k; p = golpe(a.real(MC, q), .75 + .35 * ss(k, 0, .6) - .15 * k); a.pose(**p, expr="grito"); b0 = ES["pie"]; c = b0 + V((-.22, -3.1, .55)); camara(c, b0 + V((.12, .2, .88)), 48, 4 - 5 * k); b.location = (b0 + V((-.05, -.75, .45))).lerp(c + V((.03, .36, .0)), k ** 1.25); b.rotation_euler = (-t * 16, t * 4, 0); f = estadio(t, ("0c0509", "5a1c2e"), .56, 0); f = lineas_vel(f, .5, .5, 40, .40, int(t * 20), (255, 225, 205), .45); f = pisa(f, a); f = orilla(f, render()); return acaba(f, .5)
    a.pose(yaw=26 - 30 * ss(k, 0, .4), tr=(-2, 0, -5 + 5 * k), cab=(-3, 4 - 2 * k, 14 - 16 * ss(k, 0, .4)), expr="parpado" if .45 < e < .53 else "feliz" if e > .53 else "normal", vivo=.5); z = a.oj; camara((-.12 + .10 * k, -1.42 + .40 * ss(k, 0, 1), z - .14), (0, 0, z - .10 + .05 * k), 38, -4 + 4 * k); f = estadio(t, ("080a04", "6a4a12"), .70, .05 * k); return acaba(brillo(orilla(f, render(), 4), 236, .25), .55)
if __name__ == "__main__":
    for n in ([int(x) for x in os.environ["FR"].split(",")] if os.environ.get("FR") else range(int(os.environ["A"]), int(os.environ["B"]) + 1)):
        cv2.imwrite(f"{OUT}/f_{n:04d}.jpg", np.clip(cuadro(n / 24), 0, 255).astype(np.uint8), [1, 95]); print("cuadro", n, flush=True)
