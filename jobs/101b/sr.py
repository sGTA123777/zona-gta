import torch,torch.nn as nn,cv2,numpy as np,time
class S(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__();b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b+=[nn.Conv2d(nf,3*up*up,3,1,1)];s.body=nn.ModuleList(b);s.up=nn.PixelShuffle(up);s.u=up
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=s.u,mode='nearest')
n=S();n.load_state_dict(torch.load("realesr-general-x4v3.pth",map_location="cpu",weights_only=True)["params"]);n.eval()
def sr(im):
    x=torch.from_numpy(im[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
    with torch.inference_mode(): y=n(x)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]
    return (y*255).round().astype(np.uint8)
if __name__=="__main__":
    c=cv2.VideoCapture("/home/claude/s101/moto_raw.mov");c.set(0,int(10.9*60));ok,im=c.read();a=im[:,560:1168]
    t=time.time();y=sr(a);print("s/frame",round(time.time()-t,1),y.shape)
    l=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4);y=cv2.resize(y,(1080,1920),interpolation=cv2.INTER_AREA)
    mix=cv2.addWeighted(y,.6,l,.4,0);cv2.imwrite("cmp.jpg",np.hstack([l,mix,y])[500:1500],[1,92])
