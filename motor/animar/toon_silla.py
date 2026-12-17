import bpy, math, sys
sys.path.insert(0, "/home/user/zona-gta/motor/animar")
from mathutils import Vector
import silla_pro
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ENG=sys.argv[-1]
sc.render.engine = 'BLENDER_EEVEE' if ENG=="eevee" else 'CYCLES'
if ENG=='eevee': sc.eevee.taa_render_samples=96
if ENG!="eevee": sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x=540; sc.render.resolution_y=960; sc.view_settings.view_transform='Standard'
def hexc(h): h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
# toon: Diffuse -> Shader to RGB -> rampa de 3 tonos * color + AO en rincones
def toon(nombre, col, sombra, luz=None, borde=0.06):
    m=bpy.data.materials.new(nombre); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); dif=nt.nodes.new("ShaderNodeBsdfDiffuse"); s2r=nt.nodes.new("ShaderNodeShaderToRGB")
    ramp=nt.nodes.new("ShaderNodeValToRGB"); cr=ramp.color_ramp; cr.interpolation='EASE'
    cr.elements[0].position=0.3; cr.elements[0].color=(*sombra,1); cr.elements[1].position=0.4; cr.elements[1].color=(*col,1)
    e=cr.elements.new(0.85); e.color=(*(luz or col),1)
    ao=nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=0.08
    mul=nt.nodes.new("ShaderNodeMix"); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs["Factor"].default_value=0.55
    em=nt.nodes.new("ShaderNodeEmission")
    nt.links.new(dif.outputs[0],s2r.inputs[0]); nt.links.new(s2r.outputs[0],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],mul.inputs["A"]); nt.links.new(ao.outputs["AO"],mul.inputs["B"])
    nt.links.new(mul.outputs["Result"],em.inputs[0]); nt.links.new(em.outputs[0],out.inputs[0])
    return m
def linea():
    L=bpy.data.materials.new("linea"); L.use_nodes=True; nt=L.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(0.01,0.01,0.015,1)
    nt.links.new(em.outputs[0],out.inputs[0]); L.use_backface_culling=True; return L
L=linea()
def hull(o,t=0.008):
    o.data.materials.append(L); md=o.modifiers.new("hull","SOLIDIFY"); md.thickness=t; md.use_flip_normals=True; md.material_offset=len(o.data.materials)-1; md.offset=1; md.use_rim=False
silla=silla_pro.hacer_brazos(toon("plast", hexc('#E8402F'), hexc('#8E1F1A'), hexc('#FF7A5C')), hull)
# piso de pasto estilizado y cielo
g=toon("pasto", hexc('#6CC24A'), hexc('#3E8A35'), hexc('#8EDB62'))
bpy.ops.mesh.primitive_plane_add(size=60); p=bpy.context.object; p.data.materials.append(g)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes["Background"]
grad=nt.nodes.new("ShaderNodeTexGradient"); tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,math.radians(-90),0)
rp=nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(*hexc('#BFE9FF'),1); rp.color_ramp.elements[1].color=(*hexc('#4FB3F0'),1)
nt.links.new(tc.outputs["Generated"],mp.inputs[0]); nt.links.new(mp.outputs[0],grad.inputs[0]); nt.links.new(grad.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0.9
# arbustos lejanos
arb=toon("arbusto", hexc('#4CA24A'), hexc('#2E6B30'), hexc('#77C860'))
import random; random.seed(3)
for i in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=random.uniform(0.6,1.1), location=(random.uniform(-6,6), random.uniform(5,8), random.uniform(0.2,0.6)))
    o=bpy.context.object; o.data.materials.append(arb); bpy.ops.object.shade_smooth(); hull(o,0.02)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(45), math.radians(-25), math.radians(30))); bpy.context.object.data.energy=5; bpy.context.object.data.angle=math.radians(4)
bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam
cam.location=Vector((1.35,-1.85,0.95)); cam.data.lens=40; cam.rotation_euler=(Vector((0,0.0,0.5))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.dof.use_dof=True; cam.data.dof.focus_object=silla; cam.data.dof.aperture_fstop=2.8
sc.render.filepath=f"/tmp/m/t_{ENG}.png"; bpy.ops.render.render(write_still=True)
