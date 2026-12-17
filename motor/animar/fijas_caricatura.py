import bpy, math, sys
from mathutils import Vector
OUT=sys.argv[-1]
def hexc(h): h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(name,rgb,rough=0.5):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*rgb,1); b.inputs["Roughness"].default_value=rough
    return m
def linea():
    if "linea" in bpy.data.materials: return bpy.data.materials["linea"]
    L=bpy.data.materials.new("linea"); L.use_nodes=True; nt=L.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); mx=nt.nodes.new("ShaderNodeMixShader")
    tr=nt.nodes.new("ShaderNodeBsdfTransparent"); em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(0.01,0.01,0.015,1)
    ge=nt.nodes.new("ShaderNodeNewGeometry"); lp=nt.nodes.new("ShaderNodeLightPath")
    mu=nt.nodes.new("ShaderNodeMath"); mu.operation='MULTIPLY'
    inv=nt.nodes.new("ShaderNodeMath"); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0
    nt.links.new(ge.outputs["Backfacing"],inv.inputs[1]); nt.links.new(inv.outputs[0],mu.inputs[0]); nt.links.new(lp.outputs["Is Camera Ray"],mu.inputs[1])
    nt.links.new(mu.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1])
    nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    return L
def hull(o,t=0.01):
    o.data.materials.append(linea())
    md=o.modifiers.new("hull","SOLIDIFY"); md.thickness=t; md.use_flip_normals=True; md.material_offset=1; md.offset=1; md.use_rim=False
def fin(o,name,m,h=True):
    o.name=name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if h: hull(o)
    return o
def box(name,loc,size,m,bev=0.02,h=True):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object
    o.scale=(size[0]/2,size[1]/2,size[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bev: md=o.modifiers.new("b","BEVEL"); md.width=bev; md.segments=4
    return fin(o,name,m,h)
def cyl(name,loc,r,d,m,rot=(0,0,0),r2=None,h=True):
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r,radius2=r if r2 is None else r2,depth=d,location=loc,rotation=rot)
    return fin(bpy.context.object,name,m,h)
def chair(x,y,z,M):
    box("seat",(x,y,z+0.45),(0.46,0.44,0.04),M,0.03)
    bpy.ops.mesh.primitive_cube_add(location=(x,y+0.23,z+0.75)); back=bpy.context.object
    back.scale=(0.23,0.02,0.31); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.07,depth=1.0,location=(x,y+0.24,z+0.86),rotation=(math.radians(90),0,0))
    c=bpy.context.object; c.scale=(1.6,1,1)
    bpy.context.view_layer.objects.active=back
    md=back.modifiers.new("h","BOOLEAN"); md.object=c; md.operation='DIFFERENCE'
    bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(c)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    back.rotation_euler.x=math.radians(-10)
    back.data.materials.clear()
    for p in back.data.polygons: p.material_index=0
    fin(back,"back",M)
    for sx in (-1,1):
        for sy in (-1,1):
            cyl("leg",(x+sx*0.21,y+sy*0.19,z+0.22),0.022,0.48,M,rot=(math.radians(-sy*9),math.radians(sx*9),0),r2=0.016)
def escena(cam_loc,cam_look,lens,extra,stack):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True
    sc.render.resolution_x=720; sc.render.resolution_y=1280; sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
    w.node_tree.nodes["Background"].inputs[0].default_value=(0.9,0.95,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.8
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.is_shadow_catcher=True
    M=mat("plastico",hexc('#E8402F'),0.3)
    for i in range(stack): chair(0,-i*0.028,i*0.06,M)
    if extra: extra()
    bpy.ops.object.light_add(type='SUN',rotation=(math.radians(35),math.radians(-30),math.radians(35)))
    bpy.context.object.data.energy=3.2; bpy.context.object.data.angle=0.03
    bpy.ops.object.camera_add(location=cam_loc); cam=bpy.context.object; cam.data.lens=lens
    cam.rotation_euler=(Vector(cam_look)-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
def flecha():
    A=mat("flecha",hexc('#FFD100'),0.5)
    zt=0.86+4*0.06; yt=0.23-4*0.028+0.005
    cyl("f",(0,yt-0.30,zt),0.028,0.8,A,rot=(math.radians(90),0,0))
    cyl("p",(0,yt+0.17,zt),0.065,0.15,A,rot=(math.radians(-90),0,0),r2=0.0)
tomas=[("1",(1.5,-2.3,1.1),(0,0.05,0.62),38,None,1),
       ("2",(2.2,-1.3,1.25),(0,0.0,0.75),40,flecha,5),
       ("3",(0.55,-0.9,1.05),(0,0.24,0.84),50,None,1)]
for n,cl,lk,lens,ex,st in [t for t in tomas if t[0] in sys.argv[-2]]:
    escena(cl,lk,lens,ex,st)
    bpy.context.scene.render.filepath=f"{OUT}/fija{n}.png"; bpy.ops.render.render(write_still=True)
