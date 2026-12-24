# CONTINUAR AQUÍ: lo que se hizo en la cuenta temporal (20 al 23-dic-2026)
**Claude de la otra cuenta (San): lee esto primero.** Manda sobre lo que digan contexto_canales.md, estrategia.md y fabrica_bolts.md si se contradicen. Al terminar cada sesión, agrega una línea en la bitácora del final.
Hora de Pulines: Hermosillo (UTC-7). Español, respuestas cortas y prácticas.

## 23-dic 5:30 pm: LIMPIEZA (esto manda sobre todo lo que diga abajo de Zona Historia y Professor Bolts)
- Pulines paró el 3D: los modelos y movimientos no le gustaron. Zona Historia **empieza de cero en otro chat**. No retomar Ronaldo, Tyson, Violet ni el estilo anterior.
- En `agente/bolts` se quitaron modelos, personajes, escenas y render 3D. Leer ahí `jobs/LEER_PRIMERO.md`. Lo que abajo hable de esos archivos ya no existe.
- En main solo se quitaron los videos borrador 71b a 71k (el final publicado es 71l). Antes: commit ca662768d66b338a10bd17ccd5452020222657f2
- ZONA GTA sigue igual.

## Lo que manda Pulines
- Nada se publica sin su "sí". No cambiar la programación diaria sin aprobación.
- Meta: ganar dinero con Shorts lo antes posible. Quiere que Claude haga todo y gaste POCOS tokens (Actions, Kaggle, Gemini, Freesound).
- No usar voces de personas reales. Modelos 3D: propios o CC0/dominio público, hechos con referencias reales. Hunyuan3D se ve "raro": no usarlo.
- No le gustan nombres, comentarios ni textos que suenen a "IA". Content Rewards: no lo quiere.
- No hacer esperas largas sin avisar ni pedirle muchas decisiones: UNA propuesta, no tres.

## 1. Zona Historia (canal nuevo; PRIORIDAD)
- Decisión 21-dic: historias reales animadas en 3D, en español, 1:30-2:00, suspenso cada ~3 s, datos en pantalla, subtítulo palabra por palabra. Referencia: Visión Sports (TikTok). Nombre elegido: **Zona Historia** (inglés: History Zone).
- Regla suya: "todo en este tipo de videos tiene que ser real". Primero fotos y testimonios, después modelar.
- Rama **agente/bolts**. Leer `jobs/zona_historia.md` (datos verificados, fuentes, qué es dudoso). Imágenes: `jobs/zona_historia/`.
- Código en motor/animar: comic3d.py (motor), estilo_zh.py (2D), humano.py (personas), revisor.py (choques), escena_zh.py (tomas), barco_real.py.
- Video 1: Charles Joughin, panadero del Titanic. **Estado: VERSIÓN 2 TERMINADA (release zh-joughin1, 1:20, Gemini 86/100; la v1 la rechazó por modelos que se atravesaban), enviado al chat el 21-dic; espera su "sí" para publicar.** Fábrica: workflow zonahistoria.yml, instrucciones en jobs/zona_historia.md.
- Después: Violet Jessop, Tsutomu Yamaguchi. Demanda medida (Shorts, último año): Titanic animado 114M entre los 5 mejores; Yamaguchi en español 13M; Titanic animado en español solo ~85 mil (hueco).
- Falta que Pulines cree el canal y lo conecte a vidIQ o Buffer. Se le prometió un logo (no hecho).

## 2. Professor Bolts (canal 3D en inglés)
- Conectado en Buffer como "cuenta2". Un video publicado (elevador, U7sDWcHj1Pk), con muy pocas vistas.
- Océano (oceano): terminado, CANCELADO por él y borrado de Buffer. No subirlo.
- Titanic viejo (corto5-titanic3, escena_titanic.py, guion8): rechazado por la calidad de los modelos. No subirlo.
- La fábrica de `jobs/fabrica_bolts.md` queda en pausa; ahora la idea es Zona Historia. El español "Profe Tuercas" no se creó.

## 3. ZONA GTA
- **22-dic tarde: sistema arreglado** (motor/comun.sh, validar_job.py, lecciones.py con números, radar). Orden de formatos: nostalgia (82b Chop en cine; 82a es la versión básica, descartada), elige el correcto (81a), Beto (80a). Los tres hechos y SIN publicar: esperan el "sí". En San hay que cambiar el texto de las tareas por el de jobs/prompt_tareas.md.
- **22-dic: cambio de formato pedido por Pulines.** Leer jobs/estudio.md y jobs/receta_tarea.md: apuesta principal = caricatura propia "La vida de un NPC" (motor/caricatura, capítulo 1 = 80a), sin narrador ni puntaje de Gemini. El 78a (doblaje) NO se publica: trae la marca BUMZY.
- Shorts 2 pm y 5 pm. Receta: jobs/receta_tarea.md y jobs/receta_short.md; el estado real está en jobs/historial.json y los commits.
- Arreglado aquí: audio limpio (mix4/make4/hacer), encuadre "ancho" y 9º valor para aclarar tomas, revisar.py ya no compara contra videos de más de 75 s.
- 76a (kraken) publicado el 21-dic 9:00: o6GmsvfukIo. Lo posterior lo registran sus propias tareas en historial.json.
- Las tareas de la cuenta temporal se apagan el 23-dic. **En San hay que comprobar que las de 2 pm (11:31) y 5 pm (3:31) estén encendidas, y que no corran las dos cuentas a la vez.**

## 4. Cómo se usa
- Investigar (el sandbox no abre YouTube ni Wikimedia): en agente/bolts, editar motor/animar/canales.py y poner "<etiqueta>\ncanales\n# nota" en jobs/estudio.txt -> release estudio-<etiqueta>.
- Video 3D: jobs/corto5.txt ("<etiqueta> <guion> es") -> release corto5-<etiqueta>. Rehacer partes: jobs/corto5_reusar.txt + jobs/corto5_partes.txt. Si el archivo no cambia, no arranca.
- Buffer: clipping/buffer/orden.txt ("programar <json> --cuenta2" o "borrar <archivo> --cuenta2"); resultado en clipping/buffer/resultado2.md.
- Releases: bajar con gh api .../releases/assets/<id> y "Accept: application/octet-stream"; gh release download falla.
- Límites: vidIQ gratis 3 subidas de YouTube al día y casi sin créditos; la llave gratis de Gemini no hace imagen ni video; ElevenLabs gratis 10,000 caracteres.
- PC: Blender 5.3 + Blender MCP (localhost:9876), Python en F:. Antigravity sin cuota hasta ~25-dic. Jules NO sirve: Google lo cierra el 31-dic-2026 y ya está en solo lectura. Tarjeta gráfica de la PC: AMD RX 6600 (buena para pruebas rápidas en Blender).

## Bitácora
- 21-dic 14:48: estilo de Zona Historia rehecho con fotos reales; esperando respuesta.
- 21-dic 18:00: video 1 de Zona Historia terminado y enviado. Falta: su "sí", el canal creado/conectado y el logo.
- 21-dic 21:30: rechazó la v1. Se rehízo con anatomía real y revisor de choques; v2 enviada, espera su "sí". Regla nueva: revisar cada toma en grande ANTES de enseñarla.

## 21-dic noche: versión 3 del panadero (v7 en jobs/zh.txt)
- Pulines pidió arreglar el agarre del barandal, revisar todo, mejorar el formato e investigar videos virales. Dijo que "en sí es bastante bueno".
- **Estudio de virales** (release `estudio-virales`): los Shorts de historias reales con 3 a 7 millones de vistas (canal onca) duran 47 a 57 s y cambian de plano cada 1.3 a 1.8 s. El nuestro duraba 80 s con planos de 3.8 s.
- **Cambios:** misma voz sin pausas muertas (62 s, `motor/animar/voz_joughin1/`), cortes de cámara dentro de cada toma (`CORTES` en `escena_zh.py`, se redibuja en 3D), cámara más alta en la popa y mano que envuelve el tubo (`GD`, `CZ`).
- **Movimiento real:** `motor/animar/movreal.py` + `humano_datos/movs.npz` (CMU Mocap, mocap.cs.cmu.edu, gratis y comercial; no se revenden las grabaciones). `MR.aplica(persona, "correr1", t)`; `MR.vel()` da la velocidad para que no patinen los pies. Usado en multitud, panaderos y llegada al sitio del bote.
- Herramientas: Jules y Mixamo descartados; Quaternius (CC0) y Kimodo (en Kaggle) quedan como opción para nadar o empujar.
- **Nada se publica sin el "sí" de Pulines.**
- **v3 terminada** (release `zh-joughin1`, corrida 50996716771, 1:02). Entregada a Pulines la madrugada del 22-dic; ESPERA SU "SÍ". Falta que cree el canal Zona Historia y lo conecte. Gemini 82/100 "listo" (modelo ligero; el bueno sin cuota).
- Después: logo de Zona Historia y video 2 (Violet Jessop) con las mismas reglas de ritmo.
- **22-dic: Zona Historia usará el MISMO canal de Professor Bolts** (Pulines lo va a reemplazar; ya está en Buffer como `cuenta2`, no hay que crear ni conectar otro). Foto, banner, marca de agua y textos: agente/bolts `motor/animar/marca/` (se rehacen con `marca_zh.py logo banner marca`). Professor Bolts queda cerrado.
- **Tema de Zona Historia (aclarado por Pulines el 22-dic):** historia en general, y también quiere hacer videos de deportes y otros temas. La imagen del canal NO debe ser del primer video (Titanic): reloj de arena con pirámides, casco, copa y balón.
- **22-dic 3:30 am: Pulines aprobó el panadero (v3) y quedó PROGRAMADO en Buffer** para hoy 6:00 pm Hermosillo (post 6b2a5074824a0d9d5279fca3, plan `clipping/buffer/zh_joughin.json` en agente/bolts). NO volver a programarlo.
- Canal real: UCR6saDKyQyG1uK2DaESsBkA, @ZonaHistoria99. En Buffer sale con el nombre viejo "GTA 6 Moments" (cuenta2); es el correcto. `canal --cuenta2` en orden.txt muestra la conexión y la cola. vidIQ NO tiene conectado este canal.
- Sigue: video 2, Violet Jessop.
- **22-dic 4 am: estudio de demanda** (releases `estudio-demanda` y `estudio-demanda2`, API oficial, agente/bolts `motor/animar/canales.py`). Hallazgos: 
  - La historia del panadero YA pegó en inglés: onca "Drunk Man Survived The TITANIC" 27.3M (2Pf87WKUNFs). El gancho es "borracho", no "panadero".
  - onca: 50 videos en 2 meses, mediana 4.85M, suma 255M. Patrón: una persona común + algo imposible + emoción, 37 a 73 s.
  - En español Pajolc: 20 videos, mediana 853k, 32k subs ("tardó 28 años en volver a casa" 16M).
  - Tendencia de 5 días: "Can the smartest man alive survive the Titanic?" 16.4M con 30k subs; no se encontró versión en español.
  - Torturas, Roma, Pompeya, inventores y maratón 1904 en español: casi nada. Violet Jessop: sin demanda medida, en pausa.
  - Dinero: desde 1-feb-2027 YouTube pide 20M de vistas de Shorts en 90 días u 8,000 h (antes 10M / 4,000 h) y mantener 10M/90 días para cobrar Shorts. Shorts México ~0.04 USD por mil, EE. UU. ~0.33.

## 22-dic 4:30 am: estado para quien siga
- **Panadero programado** (hoy 6:00 pm Hermosillo) con título nuevo "¿Sobrevivió al Titanic por estar BORRACHO? 🤯🚢", post `6b2a53e20ae31c9840a05235` (el 6b2a5074... se borró). NO reprogramar.
- **Video 2 EN PAUSA** hasta que Pulines diga: "¿El hombre más listo del mundo sobreviviría al Titanic?". Luego: huérfanos, montaña por su esposa, dos bombas atómicas, el mexicano del Titanic (era de Hermosillo).
- **Aspecto 3D nuevo** y telégrafo hecho en 3D Builds: ver el final de `jobs/zona_historia.md` en agente/bolts. Pulines quiere objetos bien construidos con piezas que se mueven, como los ejemplos de claude.com/es/resources/articles/claude-3d-builds.
- **Estudio de videos:** Pulines pidió verlos NUNCA con vidIQ. Se usa Gemini con el enlace de YouTube, cuadro por cuadro y con audio (`canales.py`, resultado en el release `estudio-lupa`).

## 22-dic 7 am: video 2 hecho, falta el "sí"
- **"¿El hombre más listo del mundo sobreviviría al Titanic?"** 61 s. Rama agente/bolts: guion `motor/animar/guion_genio.json` (con fuentes y sonidos), escenas `escena_genio.py`, voz `voz_genio/`. Resultado en el release `zh-genio`. NO publicar sin el "sí" de Pulines.
- Giro propio: se sube al primer bote (28 de 65), hace la cuenta y SE BAJA para llenarlos. Cierre: "¿Tú te habrías bajado del bote?".
- Un video nuevo = copiar `escena_genio.py` como base: importa el motor (`escena_zh.py`), define TOMAS y CORTES; `KC[0]` permite cambiar de escenario dentro de una toma.
- Ya hechos y reutilizables: capitán con barba, oficiales, operadores de radio, genio con lentes, puente con telégrafo, cuarto de radio, iceberg, reloj, mapa, cuadrícula de personas, siluetas de luz.
- Voz sola: `jobs/voz.txt` -> release `voz-<etiqueta>`; luego se recorta en `voz_<etiqueta>/`.
- Crítico: Gemini dio 88 y un agente aparte 58; el agente encontró errores reales de continuidad que Gemini no vio. Usar siempre los dos.
- Sigue: huérfanos del Titanic, la montaña por su esposa, dos bombas atómicas, el mexicano del Titanic.

## (REEMPLAZADA por v5) versión 4
- Es la que se publica; reemplaza a la v3. Personajes con más carácter, bote real con 28 personas, operador acostado en su litera, segunda frase de la voz más lenta. 61.5 s, -14.7 LUFS.
- FALTA el "sí" de Pulines para programarlo. Propuesta: 23-dic 6:00 pm Hermosillo (2026-12-24T01:00Z), "¿El hombre más listo del mundo sobreviviría al Titanic? 🧠🚢".
- El render tardó ~75 min por las tomas con mucha gente. Ya son varias rondas de mejora: lo siguiente es el video 3 (huérfanos del Titanic).

## 22-dic 4 pm: video 2 versión 5 (run 51174667382, release zh-genio): ESTA es la buena
- ESTILO 3 pintado a mano (Pulines mandó un TikTok de boxeo como ejemplo de cara) y ropa lisa: en la v4 las arrugas parecían costillas.
- Falta su "sí" para programar: 23-dic 6:00 pm Hermosillo (2026-12-24T01:00Z).
- Para el siguiente video: al parpadear, la línea del párpado se ve como mancha 2 cuadros (`_pestana`).

## 22-dic 6:30 pm: video 2 versión 6 (run 51204938005, release zh-genio): ESTA es la buena, reemplaza a la v5
- Lentes, barba y cuellos ya no atraviesan nada; capitán Smith, Lightoller y Murdoch hechos según fotos reales; parpadeo limpio.
- El protagonista de este video es inventado (no hay foto). En los siguientes, el protagonista se hace a partir de la foto real: ver "Reglas de Pulines" en jobs/zona_historia.md (agente/bolts).
- Falta su "sí" para programar: 23-dic 6:00 pm Hermosillo (2026-12-24T01:00Z).
- OJO (18:27): en Buffer (cuenta 2) apareció un canal nuevo de YouTube "ZonaHistoria" (channelId 6b2b17a001be4a856cbdaa31, UCf4mK02rnWHXdNpj0ezpC4A), aparte del viejo "GTA 6 Moments". El panadero NO salió: sus 2 copias están en borrador (6b2b17894ec24f5e5f55f091 sin fecha y 6b2a53e20ae31c9840a05235). Yo no lo cambié. No publicar en ninguno hasta que Pulines diga en cuál canal.
- **22-dic noche (LO MÁS NUEVO): video 2 = Violet Jessop** (release `zh-violet`). El video "¿el hombre más listo sobreviviría al Titanic?" fue RECHAZADO por tema: solo historias reales y con sentido. En Buffer apareció un canal nuevo "ZonaHistoria" (UCf4mK02rnWHXdNpj0ezpC4A). Falta el "sí" de Pulines para programar y saber en qué canal. Detalles al final de agente/bolts `jobs/zona_historia.md`.

## 23-dic 3:40 pm (LO MÁS NUEVO): el video de Ronaldo v4 fue RECHAZADO ("está muy feo"). NO publicarlo.
Se empezó de cero. Leer `jobs/NUEVO_ESTILO.md` en la rama `agente/bolts`. Prueba de 5 s entregada (`entregas/` de esa rama), espera la opinión de Pulines antes de hacer una escena.

## 23-dic (LO MÁS NUEVO): video 2 = CRISTIANO Y LAS HAMBURGUESAS
- Violet Jessop quedó RECHAZADA por Pulines: no publicarla.
- Estilo elegido: cómic, con personajes 3D profesionales hechos por el proceso nuevo. Leer `jobs/tyson_gorila.md` en la rama `agente/bolts` (ahí está todo).
- Video: release `zh-ronaldo`. NO publicar sin el "sí" de Pulines. Antes de programar en Buffer hay que apuntar al canal ZonaHistoria (id en la memoria de esa rama), porque hay dos canales de YouTube conectados.
