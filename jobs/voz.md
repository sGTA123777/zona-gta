# VOZ DEL SHORT (OBLIGATORIO, lo pidió Pulines el 29-nov-2026)

La voz es ElevenLabs "Daniel Virgen" (plan gratis, 10,000 créditos/mes ≈ 2 Shorts al día). Hazlo justo ANTES de escribir el id en jobs/actual.txt (paso 4):

1. Guion estilo narración de amigo (no locutor): frases cortas con conectores naturales ("Mira…", "Así que…", "y de repente…", "Pero ojo…"). `texto` de 180 a 260 caracteres (el costo va por carácter).
2. Revisa créditos con ElevenLabs `account_get_usage`. Si quedan 200 o más:
   - Llama UNA sola vez `creative_generate_speech` con prompt = el `texto` exacto del job.json, voice_id `7QXA3lh7d25G1SzsIJdv`, model_id `eleven_flash_v2_5`, generations_count 1. Nunca la repitas (cada llamada cobra).
   - Espera ~20 s y con `creative_get_generations` (flow_id y generation_id que te dio la respuesta, en `pending`) toma el `full_res_url` (link .mp3 firmado).
   - Ponlo en job.json como `"voz_url"`. El motor lo descarga; si falla, usa Gemini solo.
3. Si quedan menos de 200 créditos o algo falla: no pongas `voz_url` (sale con la voz de Gemini) y dilo en una línea en el mensaje del paso 6.
4. En la descripción (paso 6) agrega la línea: `Voz: ElevenLabs (elevenlabs.io)`.
5. Revisa en info.json que "escuchado" coincida con el guion.
