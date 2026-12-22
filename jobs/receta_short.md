> **ALTO (22-dic-2026): RECETA VIEJA.** Con ella el canal quedó en 3,143 vistas de mediana. Úsala solo para dudas técnicas del motor narrado (voz Orus, tomas, zooms). El tema, el formato y el respaldo salen de jobs/receta_tarea.md.

# Receta corta: Short ZONA GTA (leer ESTO, no todo metodo_viral.md)

> 11-dic: las TAREAS programadas leen jobs/receta_tarea.md (versión corta, mismo contenido esencial). Flujo nuevo y más rápido:
> el radar deja jobs/preparado.md (Gemini ya vio los Shorts que más pegan), motor/fuentes.sh baja todo en UNA corrida, y
> motor/hacer_short.sh con "brutas"/"tomas"/"gancho"/"voz" (ver jobs/plantilla_job.json) hace tomas, juez del gancho, voz Orus,
> video y revisión en UNA corrida de GitHub Actions (~8-12 min). Los pasos 2, 2b y la voz aparte de abajo quedan solo como respaldo.

Canal @ZONA_GTA99 (UCGqoHKZfjCa0TL2ULDzI1CQ), repo sGTA123777/zona-gta. Meta: máximas vistas.

> 13-dic: LA CLAVE (personaje + emoción en seg 1 + frase nuestra) y la regla de YouTube del 1-oct contra re-subidas están en jobs/receta_tarea.md, sección "LA CLAVE". Manda sobre esta receta.

## Reglas de Pulines (no negociables)
- Tema de las últimas 24-48 h y relevante; distinto a jobs/historial.json.
- Formatos que funcionan: emocional/curioso de tendencia (perro 18k), easter egg/referencia (Tortugas 31k, Coyote 17k, Mario 9k). Flojos medidos: "streamers" (2.2k), Silent Hill (1.3k). Solo anotar datos medidos, nunca suposiciones.
- Voz según el tono del tema. Lo que se dice se ve (mapa con flecha si hay lugar; flecha roja, no círculo).
- PROHIBIDO: bloques de texto grandes arriba, cámara lenta, emojis/polaroids en la edición, desnudos, gore, voces clonadas de creadores reales.
- SOLO 2 Shorts por día: 2:00 pm y 5:00 pm (Hermosillo; el de las 7 pm se movió a las 5 pm el 10-dic como prueba). Nada a las 10 am ni horarios extra.
- Nunca publicar sin "sí" de Pulines, salvo tareas programadas que lo digan. Nunca entrar a su cuenta ni usar cookies.
- NITIDEZ: cero tomas borrosas. Fuentes 1080p+ (ideal 4K tráiler/gameplay oficial). tomas.py marca BORROSO (fuente <1080, recorte <700 px o nitidez <2.4): reemplazar esa toma, no subirla así. Nunca usar clips re-subidos de X/TikTok de baja calidad (fallo del Short del perro).
- Antes de enseñar/subir: responder ¿vistas/likes/subs? ¿engancha? ¿puntos débiles?

## Pasos (pocos pasos = menos tokens)
1. Tema: `git pull` y lee jobs/competencia.md (radar con la API oficial de YouTube: vistas reales y VISTAS POR HORA de Shorts de GTA 6 de 24 h, 48 h, en español y outliers; se actualiza solo ~10:45 am y ~2:45 pm; si la 1a línea tiene más de 6 h, corre el workflow competencia). Para ver qué le funciona al canal: `motor/stats.sh 10` (jobs/canal_stats.md: vistas, vistas/hora y likes reales). `motor/stats.sh` también deja jobs/analytics.md (YouTube Analytics, 10-dic): por Short el "% se quedó" (≈ visto vs. deslizado: <60 % = gancho flojo), "% visto" (retención) y suscriptores ganados. Úsalo para copiar lo que sí funcionó (ganchos y formatos de los Shorts con más % se quedó y más subs). Los datos tardan 1-2 días en aparecer. WebSearch solo para confirmar el contexto del ganador. Clips: vidiq_video_upload de un video de YouTube (≤4.5 min) y bajarlo vía jobs/oido.txt.
0. ANTES DE TODO: leer jobs/lecciones.md (se actualiza solo cada lunes con la retención REAL de YouTube Analytics): ahí están qué ganchos detienen el dedo, cuáles fallan, la duración que mejor retiene y qué da suscriptores. Manda sobre las ideas generales de esta receta cuando choquen (salvo las reglas de Pulines).
2. Tomas: escribir tomas.json y correr `python3 motor/tomas.py tomas.json` → recorta 9:16 nítido, sube a ref-videos, da hoja.jpg y URLs. Ver SOLO hoja.jpg.
2b. GANCHO (10-dic; Analytics: solo 45-56 % se queda en el 1er segundo, es lo que más vistas cuesta): cortar 2-4 tomas candidatas a primer segundo (el momento más fuerte, la cara con emoción, el remate puesto al inicio) y correr `motor/gancho.sh <dir> <toma1> <toma2> [toma3]`. Usar la GANADORA como primera toma. Datos del canal: arrancan bien las afirmaciones directas con humor, polémica, morbo visual o nostalgia (Streamers 62 %, Jason mandilón 58 %, Chicas 56 %); fallan las listas "X detalles…" (13 %), las preguntas informativas (30-33 %) y las noticias frías (34 %). La primera frase del guion AFIRMA algo fuerte, nunca pregunta ni da contexto.
3. Job: copiar jobs/50q/job.json o jobs/49w/job.json, cambiar id, guion, voz, fuentes (URLs del paso 2), clips `[archivo,0.0,.5,1.0,"recorte",0]`. SIEMPRE agregar (10-dic, probado en 63c): `"subs": "grupos"` (subtítulos en bloques de 2-3 palabras que forman idea, la palabra que se está diciendo se pinta amarilla tipo karaoke, nunca parte "GTA 6" ni "Vice City"; amarillo SOLO si hace falta con "resaltar": ["palabra"], máximo 1-2 palabras de todo el Short que sean el remate) y, si las tomas son de gameplay o cinemáticas, `"quitar_voces": true` + `"audio_juego": [las tomas del juego]` + `"juego_vol": 0.12` (Demucs quita diálogos/voces y deja golpes, motores y ambiente bajo la narración). No meter en audio_juego tráilers con música ni clips de streamers.
4. `motor/hacer_short.sh <id>` → render + revisión en un comando. Ver SOLO /tmp/hoja_<id>.jpg. Corregir una vez si hace falta.
5. Publicar: vidiq_video_upload (URL raw de ref-videos) → vidiq_social_post_draft_create → publish. Máx 3 subidas/día (vidIQ gratis).
6. Anotar en jobs/historial.json y push. Avisar a Pulines con título + link.
8. Miniatura DISEÑADA (10-dic). Investigado: los Shorts de GTA MÁS VISTOS de todo YouTube (25M-206M) usan UN cuadro muy fuerte (cara grande con emoción: boca abierta, ojos bien abiertos, enojo/miedo) con 0-4 palabras y colores saturados; los canales de detalles en español usan titular en bloque arriba; estudios 2026: cara con emoción + alto contraste + máximo 3-5 palabras, que el texto NO repita el título, máximo 1-2 flechas/círculos. ESCOGER ESTILO de motor/mini_diseno.py (ver su cabecera): emoción/personaje -> estilo=impacto (zoom a la cara con zoom/cx/cy + 1-3 palabras gigantes); detalles/curiosidad -> estilo=bloque ("RENGLÓN/*RENGLÓN AMARILLO*", sub=, bajar=0.24 si la cara está arriba); situación chistosa -> estilo=meme (frase tipo "Cuando…:"); comparación entre juegos -> estilo=paneles (cuadro2, cuadro3, anios=2008:2013:2026, fuentes horizontales). Extras: flecha=x:y:izq|der, circulo=x:y:r, palabra=, etiqueta=, luz=1.3. Cuadro de una toma LIMPIA (ref-videos o tomas-*, sin nuestros subtítulos). SIEMPRE probarla en local (python3 motor/mini_diseno.py cuadro.jpg out.jpg "TEXTO" "opciones") y mirar out_chica.png (tamaño de la parrilla del celular): si no se entiende en chiquito, rehacer. jobs/miniatura.txt: "videoId|url_toma_limpia|segundo|TEXTO|opciones" + push. Ejemplo 63b: Trevor gritando, "*LO DEJARON*" estilo=impacto,zoom=1.35,cx=0.62,cy=0.36.
   Al correr, el workflow miniatura también marca las casillas de Studio que pide Pulines (motor/ajustes.py): Uso de IA = SÍ, Promoción pagada = NO, Hecho para niños = NO, sin restricción de edad. Revisar en el log "ajustes OK".
7. Cuando el Short ya esté PÚBLICO: escribir jobs/comentar.txt (línea 1 videoId, línea 2 comentario según "Comentario que no suene a IA") y push → workflow comentar publica el comentario del canal y manda aviso al celular (ntfy) para que Pulines lo fije.

## Ahorro de tokens (Pulines: lo mínimo posible, mismo rendimiento)
- La BÚSQUEDA DEL TEMA sale de jobs/competencia.md (datos reales, gratis). Gemini (investigar) ya no busca en Google (sin cuota): úsalo solo para opinar sobre esos datos; investigar.py le pega el radar solo. Si aun así quieres su opinión: escribe jobs/investigar.txt (1a línea etiqueta, resto: "¿Qué es lo más viral de GTA 6 en las últimas 24 h? Top 5 con fecha/hora, vistas y links de YouTube Shorts 1080p"), push, y lee solo el resultado. Máximo 2 WebSearch propias para confirmar el ganador.
- El trabajo pesado (cortar tomas, voz, render, revisión Gemini, comentario, miniatura) va en GitHub Actions: tú solo escribes el job y lees el resumen.
- Usa motor/hacer_short.sh (un comando) y espera con UN bucle `sleep`, nunca consultando una y otra vez.
- No pegues JSON largos ni logs completos: `| tail -15`, `| cut -c1-200`.
- Mensajes al usuario cortos; sin explicar el proceso.
- No leer imágenes sueltas: una hoja de cuadros por paso.
- Cortar salidas largas (`| tail`, `| cut -c1-200`). No listar tareas programadas completas.
- No releer metodo_viral.md salvo para un detalle concreto (§8-§13).

## Anti-"se nota IA" (Pulines + Gemini, 7-dic)
- Encuadre que sigue la acción (no recorte fijo al centro). Cortar donde empieza/termina el movimiento, no por palabra.
- Ritmo variable copiado de Shorts reales (medir con edicion.py): tomas largas quietas + ráfagas cortas; cámara quieta ≥35-40 %; punch-in 105-112 % solo en el remate.
- Audio: J-cut (audio de la siguiente toma 0.2 s antes), sonido del juego bajo la voz, SFX suaves (-18 a -22 dB) solo en transiciones clave. Música: bajarla o cortarla en seco antes de la frase importante, no plana todo el video.
- Voz: NO quitar todas las pausas (voz_gapless con cuidado): dejar respiración antes del remate. Tono que cambia, no entusiasmo constante.
- Subtítulos: bloques de 2-4 palabras que formen idea (no cortar en "y/de/que"), tipografía sobria, resaltar solo 1 palabra clave por frase, sin neón ni rebote igual en todo.
- Guion: frases cortas como habla la gente, con palabras generales (NO "chavas", "morras" ni modismos fuertes; sí "chicas", "personas"). Terminar con CTA corto de suscripción, enlazado en loop con el gancho (variar según "Retención y loop"). PROHIBIDO "¿Sabías que…?", "el 99 % no sabe", "nadie habla de esto", "brutal/impactante/secreto oculto", moraleja final de manual.
- B-roll no literal: gameplay real que acompañe la historia, no ilustrar palabra por palabra.
- Continuidad: misma corrección de color y grano sutil (3-5 %) en todas las tomas; no mezclar estilos.

## Comentario que no suene a IA (Pulines, 7-dic)
- Escrito como en el celular: corto (máx. ~15 palabras), casi todo en minúsculas, sin puntuación perfecta ni "…".
- PROHIBIDO: "👇", "Team X o Team Y", un emoji por opción, dos preguntas seguidas.
- Máximo 1 emoji o "jaja", y muchas veces ninguno. No repetir la estructura de los últimos comentarios.
- Una opinión o reacción concreta del tema y, si acaso, una pregunta suelta. Nunca inventar que jugamos o probamos algo.
- Ejemplos de tono (no copiar): "yo sí me bajaba a ayudar a la llorona, aunque me quede sin carro" · "lo del tren no me lo esperaba jaja" · "la del yate o la del lodo? yo digo yate"

## Retención y loop (7-dic, web + Gemini)
- Primer 1-2 s decide todo: arrancar con movimiento/el momento más fuerte, nunca toma abierta ni contexto.
- LOOP: la última frase lleva "suscríbete" y debe sonar natural seguida de la primera (corte seco al gancho), sin cuadro de cierre. La pregunta va en el comentario fijado, no al final del video.
- VARIAR EL CIERRE (Pulines, 7-dic: siempre terminaba en "porque"): no usar el mismo de los últimos 3 Shorts y anotarlo en historial.json como "cierre". "Suscríbete, porque…" máximo 1 de cada 5. Opciones (se puede inventar otras):
  "Suscríbete para más GTA 6." · "Suscríbete. Ah, y por cierto…" · "Suscríbete, y no me vas a creer que…" · "Suscríbete antes de que se te olvide que…" · "Suscríbete, que además…"
  Leer en voz seguida final + primera frase; si no suena natural, cambiar de cierre.
- Duración: 15-20 s (zona de oro medida: todos los Shorts del canal con >100 % visto duran 15-19 s); NUNCA más de 25 s: de 30 s para arriba la retención cae a 48-64 %. Meta: >90 % visto y >1.5 repeticiones.
- Cortes frecuentes (~1.5-2 s) cuando cambia la acción, pero sin mover la cámara artificialmente (cámara quieta dentro de la toma).
- Voz: español de México natural, alguna expresión local suave ("neta") si va con el tema, sin exagerar.
- Medir después: "Vistos vs. deslizados" (Studio). <60 % vistos = gancho roto; 70-90 % = bien.

## Cómo escoger el tema (7-dic)
- FECHA PRIMERO: solo temas con prueba de que explotaron en las últimas 24-48 h (post de Reddit/X/YouTube con fecha y muchas vistas). Si no hay fecha, no va. Easter eggs viejos o ya muy cubiertos = NO.
- Cada tema debe pegar en al menos UNA emoción fuerte (calificar 1-5):
  morbo (¿qué pasa si…? consecuencias crudas, temas "prohibidos" tipo el tacón de los GTA: picantes sin desnudos ni nada explícito) · curiosidad (detalle que no sabías, "¿cómo lo hicieron?") · ternura/empatía (perro 18k) · risa (NPCs, fails) · nostalgia (personajes/referencias viejas) · indignación/polémica (cosas injustas, comunidad dividida) · asombro (realismo exagerado) · reto/comparación (GTA 5 vs 6, real vs juego).
- Formatos a probar (rotar, medir con stats.sh):
  1) "¿Qué pasa si…?" experimento con consecuencia inesperada (el del perro fue de este tipo).
  2) GTA 5 vs GTA 6 en lo mismo (asaltante).
  3) Vida real vs Vice City (Miami real vs juego).
  4) Rockstar pensó en todo: detalle absurdo de realismo.
  5) NPCs que reaccionan raro / momentos chistosos (no streamers).
  6) Polémica de la semana explicada en 15 s.
- Descartar si: lo hicieron 10+ canales en español ya, no tiene emoción clara, o no hay clips 1080p nítidos.

## Voz oficial (7-dic, elegida por Pulines): Gemini TTS voz Orus, estilo "gamer" (youtuber mexicano 24 años, algo rasposa, emocionado pero relajado) + resemble-enhance, 48 kHz 192 kbps. Ver motor/voces_prueba4.py.

## Opciones del job ya programadas (probadas 7-dic con 50r)
- `"jcut": 0.2` audio de cada toma entra 0.2 s antes · `"loop": true` sin fade final (corte seco al inicio)
- `"audio_juego": [nombres de archivo CON .mp4]` + `"juego_vol": 0.08` sonido del juego bajo la voz
- `"voz_gapless": false` (deja respiraciones) · tomas.py: 7º valor `"seguir"` = encuadre que sigue la acción

## Revisión obligatoria antes de enseñar (error del 7-dic: voz en inglés de fondo)
- audio_juego: con `"quitar_voces": true` ya se pueden usar cinemáticas y gameplay con diálogos (Demucs los quita). Sin quitar_voces, SOLO gameplay limpio. Tráilers con música o clips de streamers: nunca.
- Transcribir el short.mp4 final: solo debe oírse NUESTRA voz. Cualquier otra voz = rehacer.
- Antes de editar: analizar 2-3 Shorts de GTA 6 de creadores grandes (vidiq_watch_shortform_content o Gemini con oido) y copiar su estilo de edición (duración de tomas, encuadre, texto, audio, final).

## Encuadre por toma (desde 57a)
- "full" = primer plano / una persona llena el cuadro. "panel" = escena abierta, grupo, vehículo, mapa (menos zoom, fondo desenfocado).
- "punch" SOLO en el remate (1–2 por Short); el resto "hold".
- Tráiler 1: la del balcón limpia 37.45–38.75 s (antes de 37.3 es aérea).
- job.json nuevo: cambiar "id" y "slug" (si no, align4 falla con KeyError). miniatura.txt usa el id ("57a"), no "short-57a".

## Tema (manda sobre todo lo demás, 7-dic)
- Solo lo MÁS viral de las ÚLTIMAS 24 h. Entre más reciente, mejor: lo de hace 3 h le gana a lo de hace 20 h si está pegando.
- Busca primero: Reddit r/GTA6 (rising/top hoy), X, YouTube Shorts de hoy con muchas vistas por hora, noticias. Mide "vistas por hora" del video fuente.
- Solo si no hay nada fuerte en 24 h, amplía a 48 h. Nunca easter eggs viejos ni temas ya hechos (jobs/canal_videos.tsv, historial.json).

## Si NO hay tendencia fuerte (error del 58a, 7-dic: robo a joyería aburrido llamado "viral" sin pruebas)
- La prueba de "viral" es el radar (jobs/competencia.md): link, vistas y vistas por hora reales. Si el radar falló o no trae nada, investiga tú con WebSearch (hasta 6 búsquedas). Es la excepción a la regla de ahorro.
- Prohibido decir "se hizo viral" sin prueba: un video fuente de las últimas 24-48 h con muchas vistas por hora (anota link y vistas).
- Si no hay nada fuerte, NO fuerces una "tendencia". Usa criterio propio: busca qué formato de GTA 6 está sacando 1M+ vistas en otros canales esta semana (outliers en cualquier idioma) y hazlo mejor en español. Ideas de Pulines (son ejemplos, no reglas): comparaciones, nostalgia, momentos que mueven sin categoría. Nuestros números (19k-31k) son POCOS: no los uses como referencia de éxito; la meta es 100k+.
- Si no hay tiempo para hacerlo bien, mejor no subir nada en ese horario.
- Prueba final: "¿Pulines lo vería completo?" Si el tema es de logística, pasos de una misión, tutoriales o tomas oscuras de interiores, descártalo.

## Clipping para Content Rewards (7-dic)
- Sistema aparte, no cambia los Shorts diarios: leer clipping/README.md. No publica nada; la salida va a un canal/cuenta de clips aparte.

## Clips de otros creadores sin perder alcance (10-dic)
Pulines no tiene todos los GTA: usar clips de otros está bien y es la base del canal. Desde el 1-oct-2026 YouTube le baja el alcance a lo que se RESUBE "sin cambios importantes"; lo que se transforma (edición, historia, narración o comparación propia) no entra en eso. Para que cada Short cuente como nuestro:
- Mezcla 2+ fuentes cuando se pueda y arma TU orden, tu gancho y tu remate; no copies la misma idea + las mismas tomas de un solo video (ej. una compilación que ya es "caídas en cada GTA" tal cual).
- Algo nuestro siempre visible o audible: narración, texto/línea de tiempo/logos propios, mapa con flecha, música y ritmo propios.
- Recorta a lo que importa; nunca un tramo largo seguido de otro creador.
- Crédito en la descripción ("Clips: <canal>").
