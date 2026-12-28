exec(open("voz.py").read().split('if __name__')[0])
V=1.07; A=lee("voz/w2.wav"); S=lee("voz/l1.wav"); rms=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean()); S*=rms(A)/rms(S)
def corte(x,t,w=.16): e=env(x); i,j=int((t-w)*sr),int((t+w)*sr); return i+int(e[i:j].argmin())
a0,a1=corte(A,45.05),corte(A,47.55); s0,s1=corte(S,45.1),corte(S,47.72); X=np.r_[A[:a0],S[s0:s1],A[a1:]]
sf.write("voz/x.wav",X,sr); subprocess.run(f"ffmpeg -v error -y -i voz/x.wav -af atempo={V} -ar {sr} voz/n.wav; ffmpeg -v error -y -i voz/n.wav -ac 1 -ar 16000 voz/n16.wav",shell=True)
N=sf.read("voz/n.wav")[0].astype(np.float32); w=pal("voz/n16.wav"); N*=.11/rms(N)
e=env(N)>.010; i=np.flatnonzero(np.diff(np.r_[0,e.astype(int),0])); T_=[]
for a,b in zip(i[::2],i[1::2]):
    if T_ and a-T_[-1][1]<.13*sr: T_[-1][1]=b
    elif b-a>.045*sr: T_.append([a,b])
lp=lambda x:x.lower().strip("¡!¿?.,:;…«»"); W=[(b,x) for b,x in w]
k_=[i for i,(b,x) in enumerate(W) if lp(x)=="saca"][-1]
if lp(W[k_+1][1]).startswith("bailar"): W.insert(k_+1,((W[k_][0]+W[k_+1][0])/2,"a"))
def fin(p,k=0): return [i for i,(b,x) in enumerate(W) if lp(x).startswith(p)][k]
# huecos especiales: despues de la palabra -> (segundos, etiqueta)
G={fin("marca"):(1.95,"llamada"),fin("dice"):(2.05,"ups"),fin("humilla"):(.24,""),fin("tampoco"):(.10,""),fin("humano"):(.34,""),fin("olvidado"):(.22,""),fin("peor"):(.16,""),fin("mensaje"):(.34,"zumb1"),fin("haciendo"):(.30,""),fin("mensaje",1):(.34,"zumb2"),fin("viendo"):(.42,""),fin("sí"):(.22,""),fin("todo"):(.30,""),fin("banco"):(.16,"")}
u0,u1=fin("ups"),fin("olvidado"); fuera=(W[u0][0]-.12,W[u1+1][0]-.12)
out=np.zeros(80*sr,np.float32); t=.05; mapa=[]; E={}
for j,(a,b) in enumerate(T_):
    if fuera[0]<=a/sr+.05 and b/sr-.05<=fuera[1]: continue
    p,q=max(0,int(a-.025*sr)),min(len(N),int(b+.05*sr)); y=N[p:q].copy(); k=int(.01*sr); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); o=int((t-.025)*sr); out[o:o+len(y)]+=y; mapa.append((a/sr,b/sr,t-a/sr)); f=t+(b-a)/sr
    sig=T_[j+1][0]/sr if j+1<len(T_) else 99; g=min(.12,sig-b/sr)
    for k_,(h,n) in G.items():
        nx=W[k_+1][0] if k_+1<len(W) else 98
        if b/sr<=nx+.10 and sig>nx-.22 and W[k_][0]<b/sr: g=h; E[n]=f if n else 0
    t=f+g
FIN=f; m=lambda x:x+([d for a,b,d in mapa if x>=a-.22] or [mapa[0][2]])[-1]
R=[]
for i_,(b,x) in enumerate(W):
    if u0<=i_<=u1: continue
    R.append([round(max(m(b),R[-1][0]+.05 if R else 0),2),x])
sf.write("voz_n.wav",out[:int((FIN+2)*sr)],sr); subprocess.run("ffmpeg -v error -y -i voz_n.wav -ac 1 -ar 16000 v16.wav",shell=True)
w2=pal("v16.wav"); sm=difflib.SequenceMatcher(None,[lp(x) for _,x in R],[lp(x) for _,x in w2],autojunk=False)
for a,b,k in sm.get_matching_blocks():
    for i in range(k):
        if abs(w2[b+i][0]-R[a+i][0])<.8: R[a+i][0]=round(w2[b+i][0],2)
json.dump(dict(w=R,ev=E,fin=FIN),open("t.json","w"),ensure_ascii=False); print("fin",round(FIN,2),E); print(" ".join(f"{i}:{x}@{b}" for i,(b,x) in enumerate(R)))
