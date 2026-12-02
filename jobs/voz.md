# VOZ DEL SHORT (OBLIGATORIO — Pulines, 30-nov-2026 18:16)

Pulines cambió de opinión: la fusión y Daniel normal "no tienen emoción". Ahora se usa SOLO la voz de Gemini (Sadaltager), ENÉRGICA,
estilo youtuber gamer mexicano (como Huevo), pero SIN hablar rápido. NO pongas voz_url (no se usa ElevenLabs para la voz).

En job.json pon siempre:
- "voz_temp": 2.0   (más expresiva)
- "voz_vel": 0.92   (8% más lento, mismo tono; si en info.json la duración sale muy corta para el guion, baja a 0.88)
- "voz_estilo": copia el de jobs/39c/job.json (energía alta, pausa corta después de cada frase y antes de cada revelación,
  énfasis en las palabras clave, leer los mensajes de los personajes más despacio, explotar en el momento fuerte).
- Guion: frases CORTAS separadas por puntos (cada punto = una pausa). Máximo ~300 caracteres para 20-25 s. Nada de frases largas con comas.
- En la descripción ya NO va "Voz: ElevenLabs".
- "GTA" se pronuncia en español: "ge te a" (nunca "yi ti ei"). hacer.py lo convierte solo para la voz; en el texto se escribe "GTA 6" normal.
