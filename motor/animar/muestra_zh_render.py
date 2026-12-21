import sys; sys.path.insert(0,'/home/claude/zb/motor/animar')
from panadero import *; from barco_zh import barco
W,H=1080,1920; Q=sys.argv[1]
s=escena(W,H,8)
def ren(n): s.render.filepath=f'/tmp/zh/{n}.png'; bpy.ops.render.render(write_still=True)
if Q=='p1': panadero("botella"); sol((52,0,-38),3.2); camara(s,(.45,-4.3,1.2),(-.02,0,1.12),70,-5); ren('p1')
if Q=='p2': panadero("agua"); sol((50,0,40),3.2); camara(s,(0,-3.6,1.75),(0,0,1.42),62); ren('p2')
if Q=='b':
    r=bpy.data.objects.new("r",None); s.collection.objects.link(r); barco(r); sol((48,0,-30),3.2)
    r.rotation_euler=(0,math.radians(33),math.radians(-24)); camara(s,(0,-34,2.2),(1.2,0,-3.6),42); ren('b')
