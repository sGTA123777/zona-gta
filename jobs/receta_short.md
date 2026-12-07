# Receta corta: Short ZONA GTA (leer ESTO, no todo metodo_viral.md)

Canal @ZONA_GTA99 (UCGqoHKZfjCa0TL2ULDzI1CQ), repo sGTA123777/zona-gta. Meta: máximas vistas.

## Reglas de Pulines (no negociables)
- Tema de las últimas 24-48 h y relevante; distinto a jobs/historial.json.
- Formatos que funcionan: emocional/curioso de tendencia (perro 18k), easter egg/referencia (Tortugas 31k, Coyote 17k, Mario 9k). Flojos: datos útiles (código del yate), "streamers".
- Voz según el tono del tema. Lo que se dice se ve (mapa con flecha si hay lugar; flecha roja, no círculo).
- PROHIBIDO: bloques de texto grandes arriba, cámara lenta, emojis/polaroids en la edición, desnudos, gore, voces clonadas de creadores reales.
- Nunca publicar sin "sí" de Pulines, salvo tareas programadas que lo digan. Nunca entrar a su cuenta ni usar cookies.
- NITIDEZ: cero tomas borrosas. Fuentes 1080p+ (ideal 4K tráiler/gameplay oficial). tomas.py marca BORROSO (fuente <1080, recorte <700 px o nitidez <2.4): reemplazar esa toma, no subirla así. Nunca usar clips re-subidos de X/TikTok de baja calidad (fallo del Short del perro).
- Antes de enseñar/subir: responder ¿vistas/likes/subs? ¿engancha? ¿puntos débiles?

## Pasos (pocos pasos = menos tokens)
1. Tema: `motor/stats.sh 10` (qué funciona) + WebSearch tendencias GTA 6 de hoy. Clips: vidiq_video_upload de un video de YouTube (≤4.5 min) y bajarlo vía jobs/oido.txt.
2. Tomas: escribir tomas.json y correr `python3 motor/tomas.py tomas.json` → recorta 9:16 nítido, sube a ref-videos, da hoja.jpg y URLs. Ver SOLO hoja.jpg.
3. Job: copiar jobs/50q/job.json o jobs/49w/job.json, cambiar id, guion, voz, fuentes (URLs del paso 2), clips `[archivo,0.0,.5,1.0,"recorte",0]`.
4. `motor/hacer_short.sh <id>` → render + revisión en un comando. Ver SOLO /tmp/hoja_<id>.jpg. Corregir una vez si hace falta.
5. Publicar: vidiq_video_upload (URL raw de ref-videos) → vidiq_social_post_draft_create → publish. Máx 3 subidas/día (vidIQ gratis).
6. Anotar en jobs/historial.json y push. Avisar a Pulines con título + link.
7. Cuando el Short ya esté PÚBLICO: escribir jobs/comentar.txt (línea 1 videoId, línea 2 comentario coherente con CTA) y push → workflow comentar publica el comentario del canal y manda aviso al celular (ntfy) para que Pulines lo fije.

## Ahorro de tokens
- No leer imágenes sueltas: una hoja de cuadros por paso.
- Cortar salidas largas (`| tail`, `| cut -c1-200`). No listar tareas programadas completas.
- No releer metodo_viral.md salvo para un detalle concreto (§8-§13).
