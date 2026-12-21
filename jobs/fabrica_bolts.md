> **21-dic: leer primero jobs/CONTINUAR_AQUI.md (rama main). Ahí está lo más nuevo; esto quedó en parte viejo.**

# Fábrica de Professor Bolts — instrucciones para Antigravity (PC de Pulines)

Tú (Antigravity) produces los videos; Claude solo elige temas y hace la revisión final. Lee primero `AGENTS.md`,
`motor/animar/LEEME_bolts.md` y `jobs/estrategia.md` (en main). Trabaja SIEMPRE en la rama `agente/bolts`. Nunca publiques.

## ACTUALIZADO 21-dic: leer primero jobs/aprendizaje_virales.md
Formato nuevo: historia de ingeniero con monigotes y "If you…". Tema SOLO si los Shorts existentes del tema suman 50M+ (medir con jobs/estudio.txt → canales.py).
Ejemplo hecho: escena_titanic.py + guion8 (release corto5-titanic3, Gemini 78/100).
Temas medidos con más demanda: Titanic, puerta de avión, hoyo negro, tragarse cosas, lava, paracaídas, cristal antibalas, Burj Khalifa, rascacielos/péndulo.
Temas medidos FLOJOS (no hacer): ruedas de tren, contrapeso de elevador, cables de luz, latas, tapas de alcantarilla.

## Lote viejo (antes del estudio; usar solo los que pasen la medición)
Serie "contador": un número que avanza en pantalla (profundidad, altura, temperatura). Es el formato que mejor retiene.
| # | etiqueta | tema (EN) | por qué (demanda probada) | escena |
|---|---|---|---|---|
| 1 | oceano1 | What if you sank to the bottom of the ocean? | 18M "¿Qué pasaría si caes al fondo del océano?" | escena_oceano.py (ya existe; terminar: gancho con Bolts cayendo del barco en el cuadro 1, flechas de presión más limpias, bajar el CRASH final) |
| 2 | tierra1 | What if you dug to the center of the Earth? | contador de km, mismo formato que el océano | escena_tierra.py (copia de océano: capas de roca, lava, núcleo) |
| 3 | avion1 | What if a plane door opened mid-flight? | 17M (FactoHolic) | escena_avion.py (cabina simple, Bolts en el asiento, succión, mascarillas) |
| 4 | espacio1 | What if you jumped from space? | salto desde 39 km (Felix Baumgartner, 2012), contador de altura | escena_cielo.py |
| 5 | rieles1 | Why are there gaps in railroad tracks? | 35M "Why Perfect Railroads Don't Work"; Bolts ES un tornillo de riel | escena_rieles.py |
| 6 | hoyonegro1 | What if you fell into a black hole? | tema perenne de millones de vistas | escena_hoyonegro.py |
| 7 | microondas1 | Why does metal spark in a microwave? | cosas cotidianas con secreto | escena_microondas.py |

## Reglas de cada video (no negociables)
1. Cuadro 1: Bolts en peligro + la pregunta en pantalla. Nada de tomas vacías.
2. 25–35 s, un cambio de plano cada 2–3 s, contador si aplica, final que empata con el inicio (loop).
3. Cada dato con fuente en `fuentes` del guion. Nada inventado.
4. Un sonido por cada evento visible (sfx del guion), voz siempre más fuerte que la música.
5. Revisa `revision_en.md` del release: si Gemini da menos de 85, arregla los 3 problemas más graves y repite (máx. 3 vueltas).
   Para rehacer solo unos planos usa `jobs/corto5_reusar.txt` + `jobs/corto5_partes.txt` (ahorra 40 min de render).

## Al terminar cada video
Escribe una línea en `jobs/bolts_lote.md`: etiqueta, link del release, duración, nota de Gemini, 1 punto débil.
Claude revisa y Pulines aprueba; la publicación (1 al día, entre semana) la hace Claude con su "sí".

## Para ahorrar
- Render pesado en Actions (20 máquinas) o Kaggle (`kaggle.yml`), nunca en la PC si tarda más de 5 min.
- Reusa escenas y el personaje (`bolts_personaje.py`); modelos de Poly Haven / Sketchfab CC0 / Hunyuan3D, no modelar a mano.

## Blender MCP (PC de Pulines)
Si Antigravity tiene Blender MCP conectado, úsalo para DISEÑAR cada escena nueva viéndola: arma, toma captura del viewport,
corrige y repite hasta que se vea bien (Bolts en peligro, colores vivos, nada flotando raro). Trae modelos de Poly Haven,
Sketchfab o Hunyuan3D desde el mismo Blender MCP.
**Licencias: SOLO CC0 (dominio público), que no piden nada.** En Sketchfab filtra por licencia "CC0 Public Domain"; nada de CC-BY
(pide dar crédito), CC-BY-NC (prohíbe uso con dinero), ND/SA ni "Standard/Editorial". Poly Haven siempre es CC0.
Anota en el guion (`modelos`) el link y la licencia de cada modelo usado.
Cuando la escena esté bien, pásala a `motor/animar/escena_<tema>.py` (misma estructura que `escena_oceano.py`) para que
el render final lo hagan Actions/Kaggle. No renderices el video completo en la PC.

## Para que la cuota de Antigravity alcance (Pulines tiene Google AI Plus)
- Usa modelos Medium o Flash; "High" solo si algo no sale con Medium.
- Blender MCP: máximo 3-4 capturas por escena (una al armar, una al corregir, una final). Nada de revisar cuadro por cuadro.
- Una conversación nueva por video. No pegues logs largos: lee solo el final de los errores.
- Render, voz y revisión van en Actions/Kaggle (no gastan cuota).

## Automatización total (meta)
1. Gemini (Actions, llave GEMINI_KEY) propone 5 temas por semana midiendo demanda con canales.py y escribe guionN_en/es.json con fuentes.
2. Antigravity/Jules (o Claude si no hay cuota) crea la escena solo cuando el tema necesita un set nuevo; si reusa set (mar, barco, corte transversal, monigote), no hace falta.
3. corto5 renderiza, revisa (Whisper + Gemini) y deja el release.
4. Claude solo revisa la nota y, con el "sí" de Pulines, programa en Buffer (clipping/buffer/orden.txt, --cuenta2), uno por día a las 3:10 pm.
