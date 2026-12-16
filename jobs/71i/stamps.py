from PIL import Image, ImageDraw, ImageFont
F='/home/claude/zona-gta/motor/fonts/Anton-Regular.ttf'
def stamp(lines, color, xs, name, rot=-10):
    fs=[ImageFont.truetype(F, s) for _,s in lines]
    W=860; H=sum(s for _,s in lines)+90
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([8,8,W-8,H-8],radius=30,fill=(255,255,255,215),outline=color,width=16)
    y=40; x0=60
    for (t,s),f in zip(lines,fs):
        tw=d.textlength(t,font=f); tx=(W-tw)/2
        if xs and y==40:
            n=xs; size=s*0.7; gap=18; total=n*size+(n-1)*gap+30+tw; tx=(W-total)/2
            for k in range(n):
                cx=tx+k*(size+gap); cy=y+s*0.18
                d.line([cx,cy,cx+size,cy+size],fill=color,width=22); d.line([cx+size,cy,cx,cy+size],fill=color,width=22)
            tx=tx+n*(size+gap)+30-gap
        d.text((tx,y-s*0.12),t,font=f,fill=color)
        y+=s+10
    im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.save(f'/tmp/w71/st/{name}.png')
    big=im.resize((int(im.width*1.3),int(im.height*1.3)),Image.BICUBIC); big.save(f'/tmp/w71/st/{name}_b.png')
R=(220,25,25,255); O=(235,140,0,255)
stamp([("RECHAZADO",150)],R,1,'rech')
stamp([("ACEPTADO…",130),("DE MALA GANA",80)],O,0,'acep',rot=8)
stamp([("NI LOCA",170)],R,2,'nilo')
def match(name):
    G=(20,170,60,255); f=ImageFont.truetype(F,170)
    W=760; H=260; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([8,8,W-8,H-8],radius=30,fill=(255,255,255,225),outline=G,width=16)
    d.line([70,135,125,195],fill=G,width=28); d.line([125,195,220,70],fill=G,width=28)
    d.text((250,22),"MATCH",font=f,fill=G)
    im=im.rotate(8,expand=True,resample=Image.BICUBIC); im.save(f'/tmp/w71/st/{name}.png')
    im.resize((int(im.width*1.3),int(im.height*1.3)),Image.BICUBIC).save(f'/tmp/w71/st/{name}_b.png')
match('match')
