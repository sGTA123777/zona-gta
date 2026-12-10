> **AVISO (10-dic-2026): manda jobs/receta_short.md; aquí quedan la técnica y el historial.** Ya NO aplica de aquí:
> - §1 y §10 (tendencias con twitch.txt/Gemini+Google): el tema sale del radar jobs/competencia.md (API oficial); Gemini ya no tiene búsqueda de Google.
> - §3 arranque "No mucha gente lo sabe, pero…" y "nada de sígueme": la receta prohíbe esas frases hechas y pide el "suscríbete" al final en loop.
> - §4/§10 `whoosh_cortes` y `voz_gapless: true`: no (sin whoosh; `voz_gapless: false` para dejar respiraciones). Voz oficial: Orus "gamer".
> - §14: las vistas de stats.sh ya salen reales (API); la nota de créditos de vidIQ puede estar vieja.

# Método viral de ZONA GTA (aprobado por Pulines el 4-dic-2026 con el Short 45d del diablo)

## 1. Tema (lo que está explotando AHORA)
- Tendencias: escribe en jobs/twitch.txt (1a línea = etiqueta nueva, p. ej. tendSAB) líneas `reciente GTA 6 easter egg`, `reciente GTA 6 secret`, `reciente GTA 6` (= lo más visto de la semana en YouTube) y `buscar <frase>`; commit+push; el workflow publica https://github.com/sGTA123777/zona-gta/releases/download/tw-<etiqueta>/twitch_log.md (~2 min). Complementa con WebSearch.
- Gana: algo reconocible o impactante, que esté en tendencia esta semana (sobre todo en español: TheGrefg, Vegetta, Rubius, iShowSpeed), con un momento visual fuerte. NO repetir temas de jobs/historial.json ni de jobs/canal_videos.tsv (ya salió: diablo/Satán, ovni, tortugas, coyote, huevo, bigfoot, mario, silent hill, streamers, policía).
- Evita gore explícito (cuerpos desmembrados): YouTube restringe y mata el alcance.

## 2. Clip limpio en 1080p (obligatorio)
- Prefiere canales de gameplay limpio SIN letreros ni narración encima (Perfect Score, Dan Allen Gaming, gameplay "no commentary"). NUNCA compilaciones de otros canales con textos/títulos encima.
- Bajar: jobs/yt.txt (1a línea etiqueta; luego `<nombre> <url_youtube>`), commit+push → release yt-<etiqueta>/<nombre>.mp4 en 1080p vía Apify (límite 230 MB ≈ videos de hasta ~12 min). Alternativa gratis para videos ≤4 min: vidiq_video_upload (1080p).
- Ver y oír el video: jobs/oido.txt (1a línea etiqueta; luego URLs) → release oido-<etiqueta>/analisis.md (Whisper + Gemini: qué pasa, sonidos, mejores momentos, textos en pantalla) + v1_hoja_NN.jpg (1 cuadro/seg con el segundo marcado). También puedes bajar el mp4 y sacar cuadros con ffmpeg.

## 3. Guion (estilo de los virales de 1-25M)
- Abre con "No mucha gente lo sabe, pero en GTA 6 ..." + la afirmación más fuerte.
- Cadena de pruebas: un dato nuevo cada ~3 s, cada frase con SU clip exacto (lo que se dice = lo que se ve). Si se dice un lugar ("si vas a este garaje"), muestra el MAPA del juego con flecha roja (`senales` tipo flecha en el punto del mapa).
- Termina con un giro/recompensa ("...y vida máxima para siempre"), nada de "sígueme". 25-35 s.
- Voz: narrador intrigante de misterio, mexicano, pausas antes de cada revelación (ver voz_estilo de jobs/45d/job.json). "GTA" se lee "ge te a" (lo hace hacer.py solo).

## 4. Edición (estilo "viral")
- Copia jobs/45d/job.json como plantilla: "estilo":"viral", "musica":"misterio", clips `["archivo", segundo, centro_x, 1.0, "recorte", 0.12]` (0.12 recorta subtítulos de abajo; súbelo a 0.15-0.17 si hay textos), "montage":["clip:<el momento más fuerte>@0"], shots [frase_exacta_del_texto, "clip:x@0", "push|hold"], senales [[frase, "flecha"|"circulo", fx, fy, dur]] en coordenadas del video vertical final (0-1), "zooms", "destello".
- PRIMER CUADRO = el momento más impactante. Sin cuadros negros ni tomas oscuras largas.
- Render: jobs/<id>/job.json + id en jobs/actual.txt, commit+push → release short-<id>/short.mp4 (~7 min). Ids nuevos: 46a, 47a... (con letra si rehaces).
- Revisa: ffmpeg -i short.mp4 -vf "fps=1,scale=180:320,tile=12x3" -frames:v 1 hoja.jpg y míralo: coherencia voz/imagen, nada negro, sin textos de otros canales, flechas en su lugar. Corrige y re-renderiza (con "voz_url": ".../short-<id>/voz.wav" para no regenerar la voz).

## 5. Filtro obligatorio (responder con honestidad)
1) ¿Va a conseguir vistas, likes y suscripciones? 2) ¿Engancha en el primer segundo? 3) ¿Hay razón para verlo completo y comentar? Si algo es "no", corrige o no lo publiques.

## 6. Publicar
- vidiq_video_upload url=https://github.com/sGTA123777/zona-gta/releases/download/short-<id>/short.mp4 → vidiq_social_post_draft_create (YOUTUBE, platformAccountId UCGqoHKZfjCa0TL2ULDzI1CQ, title <55 caracteres + emoji + #gta6, text con descripción + "Clips: <canal>" + "GTA 6 © Rockstar Games" + hashtags, tags, privacyStatus "public", categoryId 20, publishAt) → vidiq_social_post_publish.
- Guarda en jobs/historial.json (id, fecha, hora, tema, título, postId, url, estado).

## 7. Revisión con Gemini (automática) y menos "IA"
- Cada render deja short-<id>/revision.md: Gemini ve y escucha el Short y lo califica (gancho, retención, coherencia, "se siente IA", veredicto). Para re-revisar uno ya hecho: escribe el id en jobs/revisar.txt y push. Léela ANTES de publicar y corrige lo que tenga razón. OJO: Gemini no conoce bien las imágenes reales de GTA 6 y a veces dice que el clip "no es de GTA"; si el clip viene de gameplay real verificado, ignora eso.
- Diseño de sonido (lo que más quita lo "IA"): pon la fuente principal en "audio_juego" con "juego_vol": 0.18 para que se oigan fuego, golpes, rugidos y ambiente del juego debajo de la voz (si la fuente tiene diálogos con groserías fuertes, baja a 0.08).
- Evita tomas oscuras largas y cualquier letrero de botones (prompts de UI); súbele "cb" o cambia el segundo del clip.

## 8. Aprendido el 5-dic (Short 46b, Tenebrae Lux)
- Si Apify falla ("YouTube asked to verify"), importa videos ≤4:30 con vidiq_video_upload (gratis, 1080p) y pásale los videoUrl a jobs/oido.txt: el release oido-<etiqueta> deja vN_video.mp4 que sirve directo como "fuentes".
- Clip con 7o valor = brillo (gamma, p. ej. 1.3-2.0) para tomas oscuras: ["v1.mp4", 30, 0.5, 1.0, "recorte", 0.15, 2.0].
- Voz más ágil: "voz_vel": 1.12. Si la fuente tiene diálogos en inglés o groserías, quítala de "audio_juego".
- Textos de créditos/carteles: centra cx en el texto (recorte = 32% del ancho) o no los uses.
- Antes de publicar: mira la hoja de cuadros (sin grises/negros) y la revision.md de Gemini.

## 9. Juez para escoger (voces, Shorts, ganchos)
- jobs/juez.txt: 1a línea etiqueta, 2a contexto, luego URLs (mp3/wav/mp4) → release juez-<etiqueta>/juez.md. Gemini juzga 3 veces con el orden revuelto y suma puntos; úsalo antes de elegir entre opciones.
- Resultado voces1 (5-dic): ganó "creepypasta" con voz Charon (3 de 3 rondas) para temas de terror/misterio; los susurros pierden fuerza en celular. Pendiente que Pulines la apruebe.

## 10. Investigar con Gemini (pedido de Pulines: en preguntas de investigación, investigar también con Gemini)
- jobs/investigar.txt: 1a línea etiqueta, resto la pregunta → release inv-<etiqueta>/investigacion.md.
- La búsqueda en Google de Gemini (grounding) da 429 sin cuota en la llave gratis; el respaldo responde SIN internet. Por eso: Claude investiga en la web y pega lo que encontró dentro de la pregunta para que Gemini lo critique y complete por su lado.
- Voz: a Pulines le gustó más la de 46c ("voz_gapless": true, voz de 46b sin pausas largas, "lufs": -9, "whoosh_cortes": true).

## 11. Rayos X con PySceneDetect (rayosx3, 5-dic)
- Virales medidos: lucia_problema 61s, corte cada 1.5s, -11.5 LUFS; crouch_pool 56s, tomas de 3.2s; fix13 13s, 2 cortes; fisicas 13s, 0 cortes (clip continuo + loop). Nuestro 45d: corte cada 2.6s, -14 LUFS.
- Conclusión: no hay un solo ritmo; el formato manda. Narrado/misterio = cortes de 1.5-2 s. Clip corto de 12-15 s sin voz = una sola toma impactante que hace loop.

## 12. Formato comparación (47b, 5-dic)
- 3 paneles apilados 1080x560 (GTA IV 2008 / V 2013 / VI 2026) + encabezado negro de 240px con pregunta (Montserrat 900, blanco y amarillo #FFE600); impactos sincronizados al segundo 9; al final el encabezado cambia a "COMENTA ¿IV, V O VI?"; 12 s; sin voz; audio del juego (GTA VI) + otro a 0.55; -10 LUFS. Hecho con ffmpeg directo (receta en este historial). El juez lo eligió 3 de 3 contra el del diablo.

## 13. NO usar (Pulines, 5-dic)
- NO poner textos grandes en bloque arriba del video (titulares de varias líneas tipo "UN JAPONÉS TOMÓ LA BASE..."). No le gustan; no repetirlo.
- NO cámara lenta en repeticiones: la siente innecesaria.
- 48a (base militar japonés) y 47c (caídas uno por uno) rechazados; 47b (caídas 3 pantallas) tampoco lo convence.

## 14. Notas del 6-dic (53b, cajera selfie)
- FedericoCarboni/setup-ffmpeg@v3 dejó de funcionar ("Failed to read version from readme"): oido/yt/revisar/juez/edicion ahora instalan ffmpeg con apt.
- vidIQ quedó con 4 créditos: las herramientas de búsqueda (trending, outliers, youtube_search: 5 c/u) no corren; usa jobs/twitch.txt (hoy/cortos/reciente/buscar) + WebSearch. Subir y publicar sigue gratis, pero el plan gratis da 3 subidas a YouTube por día.
- Al cancelar un programado con replaceScheduled hay que mandar también "title"; el primer intento puede dar temporarilyUnavailable y el reintento sí entra.
- Revisar la voz con Whisper local (sherpa-onnx whisper-small, bajado de los releases de GitHub): frases como "de puro coraje, te comes" se traban; usa frases cortas y fáciles.

## 15. Notas del 6-dic tarde (51c, tren de Big Smoke)
- Formato "frase de un GTA viejo que regresa en GTA 6": narración corta + el AUDIO ORIGINAL de cada frase (SA y GTA 6) a pantalla completa. El motor no puede pausar la voz, así que los insertos se pegan después del render con motor/splice.py (plan de ejemplo: jobs/51c/plan_insertos.json): corta en la palabra "esto", mete el clip con su audio a -10 LUFS, subtítulo en inglés palabra por palabra (Montserrat 900 itálica, como el motor) + traducción chica en 2 partes, y retoma en la palabra siguiente (no en el corte) para que no se vea la toma siguiente ni el subtítulo viejo.
- Pre-recorte de GTA 6 con alto 0.86 (no 0.90): los subtítulos del juego quedan en y≈0.89-0.92 y con 0.90 se asoma media línea.
- El motor hace "push" y un ~7% de zoom base: un letrero grande (FAILED) a casi todo el ancho del recorte se corta y choca con los subtítulos → usar pantalla dividida o dejar margen.
- No se pueden crear releases desde la sesión (403): el video final va a ref-videos/final/<x>.mp4 y se importa con la URL fijada al commit (github.com/<repo>/raw/<sha>/final/x.mp4; la de rama puede servir la versión vieja en caché). revisar.txt acepta ahora una 2a línea con la URL del video final (publica en release rev-<id>).
- hacer.py: la voz dice "CJ" como "Si Yei".
