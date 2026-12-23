# Video nuevo: Tyson ofreció 10 mil dólares por pelear con un gorila (23-dic)
**Violet quedó DESCARTADA por Pulines** ("a la gente no le va a interesar", modelos "muñecos baratos", bebé feo, piernas atravesando el barco). No publicarla.
## Por qué este tema
Persona famosísima, historia absurda y corta, pocos personajes, un solo lugar, y deja una pregunta para comentar (¿quién ganaba?). La demanda en YouTube NO se pudo medir (vidIQ sin créditos): medirla antes de publicar.
## Datos comprobados
- La contó el propio Tyson (The Sun): pagó a un trabajador para reabrir el zoológico de Nueva York para él y Robin Givens; un gorila macho molestaba a los demás; ofreció 10 mil dólares para que abriera la jaula; el cuidador dijo que no. Fecha aproximada 1988-89. Decir siempre "contó él mismo".
- Su primera pelea fue de niño: un abusón le mató una paloma (su autobiografía). Une las dos mitades: Tyson no soportaba a los abusones.
- 1988: campeón invicto; noqueó a Spinks en 91 segundos.
- No inventar cifras de fuerza del gorila.
## Método nuevo de personajes (sustituye a humano.py para los protagonistas)
1. Dibujo del personaje con Qwen-Image-2512 (el mejor: Tyson se reconoce solo) o Z-Image-Turbo: `jobs/concepto.txt` + workflow `concepto`. Elegidos en `motor/animar/conceptos/`.
2. Imagen -> 3D con textura: TRELLIS.2 (MIT) por Hugging Face, línea `3d:nombre|ruta.png` en `jobs/concepto.txt`. Cupo gratis: se renueva cada 24 h (se agotó el 22-dic 23:40). Plan B: Hunyuan3D 2.1 en Kaggle; el modo automático bloqueó subirlo, hace falta el permiso de Pulines.
3. Esqueleto y movimiento encima. Secundarios: Microsoft Rocketbox (MIT, 115 personas profesionales).
- Estilo claramente animado, nunca fotorrealista de una persona viva. Sin logos, sin su voz, sin tatuajes (en 1988 no tenía).
