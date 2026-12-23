> Contexto general de los canales: jobs/CONTINUAR_AQUI.md (rama main).

# Receta corta de las tareas de 2 pm y 5 pm. Leer SOLO esto.
Versión compacta del 17-dic-2026 (misma regla que antes, sin historia). Si dudas de un detalle: grep en jobs/receta_short.md, no la leas completa.

## Reglas de Pulines
- Nunca publicar sin su "sí" (salvo una fecha que él avise como día sin señal). Nunca entrar a su cuenta ni usar cookies.
- Solo 2 Shorts al día (2:00 y 5:00 pm Hermosillo). Tema de las últimas 24-48 h, con prueba (link y vistas por hora), nunca repetido.
- Prohibido: bloques de texto grandes arriba, cámara lenta, emojis/polaroids en la edición, desnudos, gore, voces de personas reales o clonadas.
- Nítido (fuentes 1080p+). Lo que se dice se ve. Solo se oye nuestra voz (quitar_voces para el juego), salvo el formato "reacción de streamer".
- Clips de otros: transformarlos (2+ fuentes si se puede, nuestro orden, gancho, remate y narración propia) y "Clips: <canal>" en la descripción. Material de otros sí se puede mientras no traiga reclamos y dé vistas; narrar solo lo que se ve no cuenta como aporte (YouTube baja re-subidas desde el 1-oct-2026).
- Si algo falla, investiga y prueba otra forma antes de reportarlo.
- Sus ejemplos son ejemplos, no reglas literales. Guías de abajo = guías; el tema fuerte y reciente manda.

## Lo que cambió el 22-dic (Pulines: "mis videos son genéricos y repetitivos"). Manda sobre lecciones.md y lo de abajo
Datos en jobs/estudio.md. Los nuestros eran el mismo video siempre: narrador + karaoke amarillo + un dato + imagen recortada y oscura.
**Un Short es una SITUACIÓN, no un dato.** Se entiende sin sonido, con buena luz, y alguien etiquetaría a una persona concreta ("este eres tú").

## Elegir tema
1. Candidatos: jobs/preparado.md (ya sin spam) y máximo 2 WebSearch. La idea debe tener un Short de 1M+ en 7 días. Copiamos la idea, no el video.
2. Descarta: datos, easter eggs explicados, noticias, precio, fecha, listas, tomas oscuras, mods o GTA V vendidos como GTA 6. Rechazados: tigre de Santa Julia, Lucia en el motel.
3. Revisa que no esté hecho: `grep -i "<palabra>" jobs/canal_videos.tsv jobs/historial.json`.

## Formatos (nunca el mismo que el Short anterior de historial.json, salvo la serie de Beto mientras dure la prueba)
- **N. NOSTALGIA / EMOCIÓN DE GTA 5** (la mejor prueba: 80 % de los del radar llegó a 1M, 8 canales; y es el mejor nuestro: Trevor, 84 mil vistas y 275 subs). Un personaje que el jugador abandonó, hechos REALES verificados, "tú" como culpable, 40-55 palabras, 16-20 s, motor narrado de siempre. **Se hace con el motor de cine** (abajo), ejemplo jobs/82b. Cada uno con otro personaje; máximo 1 por semana.
- **PRIMERO: "ELIGE EL CORRECTO" con dibujo propio** (el de mejor probabilidad). 5-6 s, sin voz, bucle perfecto, dos dibujos que cambian en UN color o detalle, y una lupa que solo roza la respuesta 3-6 cuadros. La respuesta NUNCA se da. Cambia solo jobs/81a/job.json y la función `escena` de motor/caricatura/ep_elige.js; que cada uno tenga otra escena y otro detalle. Cuida que la lupa no enseñe la respuesta en otro momento.
- **A. CARICATURA PROPIA "La vida de un NPC"** (segunda apuesta, 22-dic). Beto, un NPC con mala suerte, sufre lo que los jugadores hacen en GTA. Sin clips de nadie, sin marcas de agua. `"motor": "caricatura"`, ejemplo jobs/80a/job.json + motor/caricatura/ep1.js (personajes y fondos en rig.js). Pasos: 1) job con "solo_voces": true para tener las voces; 2) escribir epN.js; 3) `python3 motor/caricatura/hacer.py <id> --cuadros 0.5,1.2,... hoja.jpg` y corregir; 4) `motor/hacer_short.sh <id>`.
  Reglas del chiste: algo que TODO jugador ha hecho, visto por la víctima; escala 3-4 veces; pantalla "−1 ..."; el último golpe le cae a quien no esperabas; Beto cierra con 1-3 palabras. Personajes propios: nunca dibujar a Jason, Lucia ni a otros de Rockstar.
- **A2. Doblaje mexicano:** solo con escenas SIN marca de agua de otro canal (cinemática limpia o partida propia). `"motor": "escena"`, ejemplo jobs/78a/job.json. **Nunca se borra ni se tapa la marca de otro: se cambia de fuente.**
- **B. Escena real:** el audio del juego y subtítulo en español, sin narrador. `"motor": "escena", "audio": "original"`.
- **C. Comparación sin voz:** lo mismo en cada GTA o contra la vida real; se ve todo en el segundo 0.
Prueba: 4 de "elige el correcto" y 2 de Beto. A las 48 h de cada uno, mira jobs/analytics.md. Sigue si la mediana supera 6,500 vistas o si "% se quedó" pasa de 55; si no, se cambia de idea. No juzgar con uno solo.

## Regla de Pulines (22-dic): "de ahora en adelante, más elaborados"
Todo Short sale con calidad de cine como el 82b (publicado). Los básicos (clips con texto en fondo negro) ya no se entregan. Mejor uno bueno que dos flojos.
Historias de nostalgia en reserva: Lamar, Michael en su sillón, Niko Bellic, CJ en Grove Street.

## No ser repetitivos (Pulines, 22-dic: "estás haciendo videos repetitivos")
Antes de elegir, mira los últimos 4 de historial.json. El nuevo cambia EMOCIÓN y PERSONAJE respecto a los 2 anteriores.
- Nostalgia triste ("te sigue esperando", piano): máximo 1 por semana. El mismo personaje: no antes de 30 días, salvo que el primero haya GANADO en lecciones.md.
- Rotar: risa, asombro, reto o adivinanza, comparación, emoción. Cambia también música, color y ritmo.
- 82e "Si Chop fuera real" está hecho y GUARDADO: no publicar sin que Pulines lo pida.
- Siguiente: 84a "Si la vida real funcionara como GTA" (risa, tomas propias con IA).

## Calidad de cine (22-dic; a Pulines los videos con "clips + texto en fondo negro" le parecen básicos)
`"motor": "cine"` + jobs/<id>/edicion.py; copia jobs/82b y cambia planos. Medido en un edit de 17M contra el nuestro viejo: plano 1.3 s (2.3), movimiento 15 (3), cortes en la música 57 % (29 %).
1. Pantalla completa, sin franjas. La cámara SIEMPRE se mueve hacia lo que importa (claves de encuadre por toma).
2. Color por acto: cálido = pasado, frío = pérdida, neón = Vice City, y vuelve la luz al final.
3. Un golpe a los ~6 s (choque, silencio, corazón) y UN momento que nadie más tiene (en Chop: 13 años escritos en la arena).
4. Texto dentro de la escena: detrás del personaje o pintado en el piso. Subtítulos palabra por palabra, chicos.
5. Cortes en el compás; la música baja, se calla y vuelve a crecer. Sonido real del juego debajo.
6. Nunca más de 3 destellos por segundo. Revisa con `python3 motor/cine.py <id> --cuadros ... hoja.jpg` antes de renderizar.
Fuente: 1080p o más y 60 cuadros si se puede. La PC de Pulines baja en 1440p; vidIQ a veces da 360p.

## Guion y edición
1. Doblaje: 2-5 líneas cortas, como se habla. La primera línea ya trae el problema. El remate es la ÚLTIMA y la más corta. Nada de explicar el chiste. 8-18 s.
2. Escoge la escena por los gestos: primero anota qué hace cada quien por segundo, luego escribe lo que "dice". Termina en una cara.
3. Título arriba: una línea corta en minúsculas con la situación. Sin emojis en la imagen.
4. Imagen casi completa (no recortar a 9:16). Luz 85 o más (la mide revision.md).
5. Voces de personajes inventadas por nosotros; nunca imitar a los actores ni a personas reales. Sin "chavas/morras", "brutal" ni moralejas.
6. Título de YouTube: la situación, 3-6 palabras + 1 emoji. Di en la descripción "Doblaje de parodia" y "Clips: <canal>".
7. Anota "formato" y "cierre" en historial.json. Sin "suscríbete" en el video.

## Si algo falla (respaldo; manda sobre lo que diga la tarea)
- preparado.md viejo o vacío: no importa, los formatos propios no lo necesitan. Haz el siguiente "elige el correcto" (jobs/81a) con otra escena.
- Tomas borrosas: cambia la fuente o usa "panel"; no pongas permitir_borroso.
- Antes de decidir: `head -40 jobs/lecciones.md` (números del canal, se calculan solos cada día).

## Pasos (cada paso 1 comando; salida corta con `| tail -15`)
1. `git pull -q`, `cat jobs/preparado.md` y elige tema (arriba). Arriba trae el "Veredicto de Gemini": ya vio los videos, calificó con la regla de Pulines y dejó 2 borradores (guion, tomas, título). Úsalo como punto de partida, con tu criterio. Si trae AVISO, busca tú con tus 2 WebSearch.
2. Fuentes: los temas de preparado.md traen "Video ya bajado". Para ese y 1-2 de apoyo de YouTube: `motor/pc_bajar.sh <url> [url...]` (espera solo hasta 15 min; "OK <mp4>" o "NO <url>"). Solo los "NO": vidiq_video_upload, todos en el mismo mensaje. Para ver segundos antes de cortar: `motor/fuentes.sh <tag> "v1 <url>" "v2 <url>"` (una corrida; mira solo esas hojas).
3. Job formatos A y B: copia jobs/78a/job.json. Formatos C y D: `cp jobs/plantilla_job.json jobs/<id>/job.json` y cambia id, slug, texto, brutas, tomas, gancho (2-3 candidatas para el 1er segundo), shots, audio_juego y "original" (link mp4 del viral en que te basas: así Gemini compara los dos). Encuadre "full" primer plano, "panel" escena abierta, "punch" solo en el remate.
4. `motor/hacer_short.sh <id>`: baja fuentes, corta tomas, el juez escoge gancho, voz Orus, video y revisión (medidas + errores; ya no hay puntaje: no predecía vistas). Mira solo /tmp/hoja_<id>.jpg y ese resumen; no abras otras imágenes.
5. Corrige solo errores reales (máximo 2 correcciones). Si dice NO SE ENTIENDE u OSCURO, cambia la escena, no la maquilles. Sin revisión no se manda.
6. Revisa el resultado transcrito: nada de voces en inglés, nítido, se ve lo que se dice.
7. Borrador en vidIQ: vidiq_video_upload de la URL del release short-<id>/short.mp4 → vidiq_social_post_draft_create (YOUTUBE, público, publishAt de la tarea). Súbele el short.mp4 al chat con SendUserFile (display "render", nombre "<id> <tema>.mp4"). Mensaje corto: link, título, por qué el tema (de cuándo y qué tan viral, tabla de 5), ¿vistas/likes/subs?, ¿engancha?, puntos débiles, y "¿Lo publico? Responde sí".
8. Solo con su "sí": si la hora ya pasó, quita publishAt; vidiq_social_post_publish. Espera a que vidiq_social_post_status diga "completed" con postUrl (si no, el comentario da 403). Luego un solo commit + push con jobs/historial.json (id, fecha, tema, título, yt, formato, cierre), jobs/miniatura.txt ("videoId|url_toma_limpia|segundo|TEXTO|opciones", estilos en motor/mini_diseno.py) y jobs/comentar.txt (línea 1 videoId, línea 2 comentario corto en minúsculas, sin "👇", máximo 1 emoji, sin inventar que jugamos algo). Si el log de comentar dice ERROR, vuelve a dispararlo (gh api -X POST repos/sGTA123777/zona-gta/actions/workflows/comentar.yml/dispatches -f ref=main).

## Reparto Opus / Sonnet (Pulines, 17-dic: los pasos básicos los hace Sonnet 5.5 en alto)
Tú (Opus) solo haces lo que pide criterio: elegir tema, ver las hojas para escoger segundos, escribir guion y job.json, decidir correcciones y el mensaje a Pulines.
Los pasos mecánicos van a UN subagente a la vez con la herramienta Agent: model "sonnet", effort "high", y un prompt completo (no ve esta conversación):
- Render: "En /home/user/zona-gta corre `motor/hacer_short.sh <id>` y espera a que termine. Devuélveme en máximo 15 líneas: run, duración, gancho ganador, tomas borrosas, medidas (duración, luz), errores y VEREDICTO, y las rutas /tmp/short_<id>.mp4 y /tmp/hoja_<id>.jpg. Si falla, una línea con el error."
- Borrador: "Sube con vidiq_video_upload la URL https://github.com/sGTA123777/zona-gta/releases/download/short-<id>/short.mp4 y crea vidiq_social_post_draft_create (YOUTUBE, público, título <título>, descripción <desc>, publishAt <hora>). Guarda postId y revision en jobs/<id>/pendiente.json, commit y push. Devuélveme link, postId y revision."
- Publicar (tras el "sí"): "Publica el postId <x> con vidiq_social_post_publish (quita publishAt si ya pasó), espera a que vidiq_social_post_status diga completed con postUrl, y luego haz el commit de historial/miniatura/comentar con estos datos: <...>. Si el log de comentar dice ERROR, vuelve a dispararlo. Devuélveme postUrl y si comentario y miniatura quedaron."
Así los logs largos no entran a tu contexto. Si un subagente falla dos veces, hazlo tú. SendUserFile y el mensaje a Pulines los mandas tú.

## Ahorro de uso (cada mensaje vuelve a cargar todo lo anterior: lo que entra al contexto se paga muchas veces)
- No leas completos archivos grandes (receta_short.md, metodo_viral.md, competencia.md, logs). Usa head/grep/tail.
- Nunca pegues JSON largos ni respuestas enteras de herramientas; nada de esperar consultando una y otra vez (los scripts ya esperan).
- Máximo 2 WebSearch por Short y máximo 3 imágenes vistas en toda la corrida.
- Junta en un mismo mensaje las llamadas que no dependen entre sí.
- Mensajes a Pulines cortos, sin explicar el proceso.
