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

## Elegir tema (va antes que todo)
El radar trae lo que sube, no lo que pega. Solo se hace un tema si ya hay un Short de GTA 6 con 1M+ vistas en 7 días con la misma idea (jobs/competencia.md). Copiamos la idea, no el video: en español, con nuestro giro y clip.
1. Junta 5 candidatos de GTA 6 real (24-48 h): jobs/preparado.md, `head -40 jobs/competencia.md` y máximo 2 WebSearch (TikTok/X/Reddit/YouTube).
2. Califica 1-5: reciente, ya explotó, entretiene (risa/sorpresa/emoción/polémica), se puede hacer bien hoy (clip nítido). Haz el de más puntos; si saca menos de 14/20, dilo. Tabla corta de los 5 en el mensaje.
3. Prueba final: ¿un chavo de 13 años se lo mandaría a un amigo?
Ideas que pegan (millones esta semana): "elige el correcto" (A o B para comentar), juego vs vida real, Jason/Lucia haciendo algo absurdo o despiadado, física y comparación con otros juegos, rankings de momentos, memes viejos y nostalgia de GTA 5, venganza o historia corta de Lucia, "NUNCA hagas esto en GTA 6".
No: eventos random sin Jason/Lucia, mods o GTA V vendidos como GTA 6, escenas sin chiste (motel, misiones), noticias/precio/fecha, animales sueltos. Rechazados por Pulines: tigre de Santa Julia, Lucia en el motel.
Revisa que no esté hecho: `grep -i "<palabra>" jobs/canal_videos.tsv jobs/historial.json`.

## Guion y edición
1. Si el chiste ya está en el video (diálogo o reacción del juego), que se oiga: música baja, sin voz encima, subtítulo en español. La voz pone contexto en 1-2 frases, no narra lo que se ve. Si no necesita voz, no le pongas.
2. Como un compa contándolo: frases cortas, ~35-55 palabras, 15-18 s (nunca más de 25 s, salvo misterio con 3 pasos de recompensa, hasta 60 s). 1a frase AFIRMA algo fuerte; nunca pregunta, lista ni noticia fría. Sin "¿Sabías que…?", "nadie habla de esto", "brutal", moralejas, "chavas/morras", ni comparaciones a la fuerza.
3. Voz = imagen en ese segundo (quién y qué). Nunca termines a media frase; el loop se hace con la imagen.
4. Remate visual adelantado 0.3-0.5 s al inicio, zoom a la cara en cada reacción, audio real fuerte en el momento (baja la voz ahí), círculo/flecha roja donde mirar. Sin subtítulos en inglés del original visibles.
5. Cierre: sigue jobs/lecciones.md (la prueba A/B de cierres terminó el 17-dic; el reporte del lunes da el resultado). Anota "cierre" en historial.json.
6. Título: chiste u opinión, 3-6 palabras, personaje + acción + 1 emoji; hashtags en la descripción.
Guías opcionales (LA CLAVE): personaje conocido al frente, emoción en el segundo 1, una frase nuestra que el original no dice ("frase_nuestra" en historial).
Formatos (anota "formato" en historial.json): a) momento meme sin voz, 8-13 s, GTA 6 real, nítido a pantalla completa, remate en 0-0.5 s, texto animado y golpe de sonido; b) "NUNCA hagas esto"; c) lo mismo en cada GTA / vs otro juego (≤15 s); d) juego ↔ vida real; e) reacción de streamer en español con SU audio, zoom a su cara, 10-15 s.
Lecciones de la semana: `sed -n '0,/^# Lecciones de la semana/p;/## 5 reglas/,/## Datos usados/p' jobs/lecciones.md`

## Pasos (cada paso 1 comando; salida corta con `| tail -15`)
1. `git pull -q`, `cat jobs/preparado.md` y elige tema (arriba). Arriba trae el "Veredicto de Gemini": ya vio los videos, calificó con la regla de Pulines y dejó 2 borradores (guion, tomas, título). Úsalo como punto de partida: revísalo con tu criterio, no lo copies si es aburrido. Si trae AVISO (menos de 14/20), busca tú con tus 2 WebSearch.
2. Fuentes: los temas de preparado.md traen "Video ya bajado". Para ese y 1-2 de apoyo de YouTube: `motor/pc_bajar.sh <url> [url...]` (espera solo hasta 15 min; "OK <mp4>" o "NO <url>"). Solo los "NO": vidiq_video_upload, todos en el mismo mensaje. Para ver segundos antes de cortar: `motor/fuentes.sh <tag> "v1 <url>" "v2 <url>"` (una corrida; mira solo esas hojas).
3. Job: `cp jobs/plantilla_job.json jobs/<id>/job.json` y cambia id, slug, texto, brutas, tomas, gancho (2-3 candidatas para el 1er segundo), shots, audio_juego y "original" (link mp4 del viral en que te basas: así Gemini compara los dos). Encuadre "full" primer plano, "panel" escena abierta, "punch" solo en el remate.
4. `motor/hacer_short.sh <id>`: baja fuentes, corta tomas, el juez escoge gancho, voz Orus, video y revisión de Gemini (con PUNTAJE 0-100 contra el original y lo que falta). Mira solo /tmp/hoja_<id>.jpg y ese resumen; no abras otras imágenes.
5. Corrige lo que digan Gemini y tu revisión hasta PUNTAJE 85+ o VEREDICTO PUBLICAR, máximo 2 correcciones. Si Gemini no respondió, córrelo otra vez: sin revisión no se manda. Si tras 2 correcciones no llega, mándalo con el puntaje y lo que falta.
6. Revisa el resultado transcrito: nada de voces en inglés, nítido, se ve lo que se dice.
7. Borrador en vidIQ: vidiq_video_upload de la URL del release short-<id>/short.mp4 → vidiq_social_post_draft_create (YOUTUBE, público, publishAt de la tarea). Súbele el short.mp4 al chat con SendUserFile (display "render", nombre "<id> <tema>.mp4"). Mensaje corto: link, título, por qué el tema (de cuándo y qué tan viral, tabla de 5), puntaje, ¿vistas/likes/subs?, ¿engancha?, puntos débiles, y "¿Lo publico? Responde sí".
8. Solo con su "sí": si la hora ya pasó, quita publishAt; vidiq_social_post_publish. Espera a que vidiq_social_post_status diga "completed" con postUrl (si no, el comentario da 403). Luego un solo commit + push con jobs/historial.json (id, fecha, tema, título, yt, formato, cierre), jobs/miniatura.txt ("videoId|url_toma_limpia|segundo|TEXTO|opciones", estilos en motor/mini_diseno.py) y jobs/comentar.txt (línea 1 videoId, línea 2 comentario corto en minúsculas, sin "👇", máximo 1 emoji, sin inventar que jugamos algo). Si el log de comentar dice ERROR, vuelve a dispararlo (gh api -X POST repos/sGTA123777/zona-gta/actions/workflows/comentar.yml/dispatches -f ref=main).

## Reparto Opus / Sonnet (Pulines, 17-dic: los pasos básicos los hace Sonnet 5.5 en alto)
Tú (Opus) solo haces lo que pide criterio: elegir tema, ver las hojas para escoger segundos, escribir guion y job.json, decidir correcciones y el mensaje a Pulines.
Los pasos mecánicos van a UN subagente a la vez con la herramienta Agent: model "sonnet", effort "high", y un prompt completo (no ve esta conversación):
- Render: "En /home/user/zona-gta corre `motor/hacer_short.sh <id>` y espera a que termine. Devuélveme en máximo 15 líneas: run, duración, gancho ganador, tomas borrosas, VEREDICTO, PUNTAJE y lo que falta según Gemini, y las rutas /tmp/short_<id>.mp4 y /tmp/hoja_<id>.jpg. Si falla, una línea con el error."
- Borrador: "Sube con vidiq_video_upload la URL https://github.com/sGTA123777/zona-gta/releases/download/short-<id>/short.mp4 y crea vidiq_social_post_draft_create (YOUTUBE, público, título <título>, descripción <desc>, publishAt <hora>). Guarda postId y revision en jobs/<id>/pendiente.json, commit y push. Devuélveme link, postId y revision."
- Publicar (tras el "sí"): "Publica el postId <x> con vidiq_social_post_publish (quita publishAt si ya pasó), espera a que vidiq_social_post_status diga completed con postUrl, y luego haz el commit de historial/miniatura/comentar con estos datos: <...>. Si el log de comentar dice ERROR, vuelve a dispararlo. Devuélveme postUrl y si comentario y miniatura quedaron."
Así los logs largos no entran a tu contexto. Si un subagente falla dos veces, hazlo tú. SendUserFile y el mensaje a Pulines los mandas tú.

## Ahorro de uso (cada mensaje vuelve a cargar todo lo anterior: lo que entra al contexto se paga muchas veces)
- No leas completos archivos grandes (receta_short.md, metodo_viral.md, competencia.md, logs). Usa head/grep/tail.
- Nunca pegues JSON largos ni respuestas enteras de herramientas; nada de esperar consultando una y otra vez (los scripts ya esperan).
- Máximo 2 WebSearch por Short y máximo 3 imágenes vistas en toda la corrida.
- Junta en un mismo mensaje las llamadas que no dependen entre sí.
- Mensajes a Pulines cortos, sin explicar el proceso.
