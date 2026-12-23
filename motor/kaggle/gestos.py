# Recorta la cara de cada dibujo y arma la lista de gestos para dibujos.py (modo editar). Uso: python gestos.py personaje1 personaje2 ...
import json, sys, os, cv2
A = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(A, "../animar/conceptos/ronaldo"); CA = json.load(open(f"{C}/caras.json"))
K = "Keep exactly the same character, same hair, same clothes, same camera, same head position, same size and same framing, same plain grey background. "
G = dict(normal="Redraw this same picture in much higher detail and sharpness: crisp clean edges, detailed eyes, hair and skin, 3D animated family movie quality. Change nothing else, same expression.",
 parpado="Only change: both eyes are fully closed, relaxed eyelids, as in the middle of a blink.", feliz="Only change: a big warm happy open smile showing the upper teeth, eyes bright.",
 habla="Only change: the mouth is open in the middle of talking, saying 'ah', eyebrows slightly raised.", sorpresa="Only change: surprised expression, eyebrows raised high, eyes wide open, small open mouth.",
 asombro="Only change: astonished expression, jaw dropped, mouth wide open, eyes very wide open, eyebrows raised very high.", risa="Only change: laughing out loud, eyes squeezed shut with joy, mouth wide open showing the teeth.",
 triste="Only change: sad expression, inner eyebrows raised, eyes looking down, corners of the mouth turned down, closed mouth.", hambre="Only change: suffering from hunger, eyes squeezed shut, inner eyebrows raised, grimacing closed mouth.",
 timido="Only change: shy nervous expression, eyes looking to the side, biting the lower lip slightly, inner eyebrows raised, blushing cheeks.", muerde="Only change: mouth wide open about to take a big bite of food, eyes wide and excited looking slightly down.",
 mastica="Only change: happily chewing with full puffed cheeks, closed mouth smiling, eyes closed in delight.", grito="Only change: shouting in victory, mouth wide open, intense proud eyes, eyebrows lowered.", emocion="Only change: moved to tears, tender closed-mouth smile, wet shiny eyes with a small tear on one cheek, inner eyebrows raised.")
Q = dict(edna="normal parpado feliz sorpresa", chica2="normal parpado feliz", chica3="normal parpado feliz", hijo="normal parpado feliz risa asombro", nino="normal parpado triste hambre timido feliz asombro muerde mastica", amigo="normal parpado feliz", amigo2="normal parpado", cr_futbol="normal parpado feliz grito", cr_traje="normal parpado habla triste", paula="normal parpado habla feliz emocion")
T = []
for n in sys.argv[1:]:
    x0, y0, x1, y1 = CA[n]; I = cv2.imread(f"{C}/{n}.png")[y0:y1, x0:x1]; cv2.imwrite(f"{C}/{n}_cara.png", cv2.resize(I, (704, 704), interpolation=cv2.INTER_CUBIC))
    for g in Q[n].split(): T.append(dict(nombre=f"{n}_{g}", prompt=(K if g != "normal" else "") + G[g], semillas=[5], imagenes=[f"motor/animar/conceptos/ronaldo/{n}_cara.png"], ancho=704, alto=704, **({} if g == "normal" else {"de": f"{n}_normal"})))
T.sort(key=lambda t: not t["nombre"].endswith("normal")); json.dump({"modo": "editar", "pasos": 4, "lado_ref": 704, "trabajos": T}, open(f"{A}/dibujos.json", "w"), indent=1, ensure_ascii=False); print(len(T))
