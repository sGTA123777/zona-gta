"""Probabilidad por formato: de los Shorts de canales con menos de 100 mil subs que vio el radar, cuántos llegaron a 1M y en cuántos canales distintos.
Uso: python motor/formatos_prob.py todos.json"""
import re,json,sys,statistics as st
F=[("elige / adivina / puzzle",r"choose|which one|correct|puzzle|guess|last digit|cu[aá]l es|elige|adivina|pick or|orange or|andaaza|a or b|1 or 2"),
("baile Gangnam/Boom Clap",r"gangnam|boom clap"),("nostalgia GTA 5",r"grew up|goodbye|13 year|trevor|old era|unbelievable ending|memories|emotional scene"),
("risa/actores/premios",r"laugh|manni|risa|award|voice actor|actor"),("física / vs otro juego",r"physic|\bvs\b|balance|every gta|evolution|cada gta"),
("ranking momentos",r"ranking|top \d"),("caricatura",r"animat|cartoon|animac|caricatura"),("NPC",r"\bnpc"),("secreto / easter egg / dato",r"secret|easter|hidden|detail|escond|sab[ií]as|did you know"),
("noticia / plataforma",r"\bpc\b|price|precio|release|update|fps|xbox|dlc|patch"),("manualidad / maquillaje",r"lipstick|lips|craft|paper|cube|#art\b")]
V=[x for x in json.load(open(sys.argv[1])) if 0<=x["subs"]<100000]
base=sum(x["v"]>=1e6 for x in V)/len(V);print(f"{len(V)} videos de canales chicos; base {base:.0%} llega a 1M\nformato | videos | llegan a 1M | canales distintos con 1M+ | mediana | máximo")
R=[]
for n,p in F:
    L=[x for x in V if re.search(p,x["t"],re.I)]
    if len(L)>=5:R.append((sum(x["v"]>=1e6 for x in L)/len(L),n,L))
for r,n,L in sorted(R,reverse=True,key=lambda x:x[0]):print(f"{n} | {len(L)} | {r:.0%} | {len({x['canal'] for x in L if x['v']>=1e6})} | {st.median(x['v'] for x in L):,.0f} | {max(x['v'] for x in L)/1e6:.1f}M")
