# VOZ DEL SHORT (OBLIGATORIO, lo escogió Pulines el 29-nov-2026)

Pulines escogió la voz FUSIÓN: la actuación emocional de Gemini convertida a la voz de "Daniel Virgen" de ElevenLabs (cambiador de voz). Guion estilo amigo que cuenta algo ("Mira…", "Así que…", "y de repente…"), `texto` de 180 a 260 caracteres.

Revisa créditos con ElevenLabs `account_get_usage` y elige:

A) FUSIÓN (si quedan 600 créditos o más), ~270 créditos:
   1. Renderiza normal (sin voz_url): el release short-<id> trae voz.wav (voz de Gemini). Revisa cuadros e info.json como siempre.
   2. `creative_attach_reference_file` con url https://github.com/sGTA123777/zona-gta/releases/download/short-<id>/voz.wav y flow_id `9QjycFKFUYsjneIYOnz2` → node_id.
   3. `creative_generate_in_flow` node_type `voice-changer`, model_id `eleven_multilingual_sts_v2`, flow_id `9QjycFKFUYsjneIYOnz2`, connect_from [ese node_id], prompt "Daniel Virgen", estimate_only true → te da el node_id del cambiador. Luego `creative_update_node` con ese node_id y voice_id `7QXA3lh7d25G1SzsIJdv`, y `creative_run_flow_nodes` con generations_count 1 (UNA sola vez, cada llamada cobra).
   4. Espera ~20 s, `creative_get_generations` (flow_id + generation_id de `pending`) → `full_res_url`.
   5. Copia el job a un id con letra (p. ej. 35 → 35b) con `"voz_url"` = ese link, escríbelo en jobs/actual.txt y renderiza otra vez. Ese es el que se manda y publica.
B) DANIEL NORMAL (si quedan entre 200 y 599): `creative_generate_speech` con el texto, voice_id `7QXA3lh7d25G1SzsIJdv`, model_id `eleven_flash_v2_5`, generations_count 1; toma `full_res_url` con `creative_get_generations` y ponlo como `"voz_url"` antes del primer render.
C) GEMINI (menos de 200 o si algo falla): sin voz_url. Dilo en una línea en el mensaje del paso 6.

En la descripción (A o B) agrega: `Voz: ElevenLabs (elevenlabs.io)`. Revisa que "escuchado" en info.json coincida con el guion (en la fusión el transcriptor a veces oye mal "Vice City"; si suena bien en el audio, está bien).
