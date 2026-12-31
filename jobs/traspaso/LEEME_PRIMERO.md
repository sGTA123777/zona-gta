# TRASPASO · Zona GTA (31-dic-2026)

Lee esto completo antes de proponer nada. Complementa a CLAUDE.md, jobs/receta_short.md y jobs/historial.json.

## Meta
Un Short de más de 1 millón de vistas. Ninguno del canal ha pasado de 100 mil (récord: Trevor, 84 mil).
Pulines pide: tema que entretenga por sí solo, ACTUAL, que se sienta GTA, idea auténtica y creativa. Que actúes como dueño: decide tú, no le des a escoger entre muchas opciones.

## Lo que RECHAZÓ (no repetir ni el tema ni la fórmula)
| id | idea | por qué |
|---|---|---|
| 95a | (ver jobs/95a) | tema nada interesante |
| 97a | (ver jobs/97a) | "eso es algo viejo" |
| 98a | caricatura "Mi mamá se metió al GTA 6" | "ni parece de gta" |
| 101a/b | "Estoy sola", mensajes entre Lucía y Jason | el tema no entretiene |
| 102a | "Parar el tren" | genérico, misma música, se nota la IA |
| 103a | "El salvavidas más falso", Jason vs Lucía con Manny Muscles | "malísimo el tema" |
| idea | oso polar, animales en los carros, perro en moto acuática | se le hicieron los mismos videos de siempre |
| idea | "Ladrones de juguete" (muñecos hechos con IA) | "no se relaciona con gta" |
| 104a | "Mira a JASON", actores en los Game Awards (10-dic) | "este contenido es viejo ya" |

Patrón: rechaza lo viejo (3 semanas ya es viejo), lo que no se ve como GTA y lo que parece un clip con texto encima.

## Datos propios (jobs/analytics.md, 60 Shorts, corte 30-dic)
- Los 8 Shorts de más de 30 mil vistas duran entre 15 y 21 s. Ninguno de 22 s o más pasó de 21 mil. Hacer de 21 s o menos.
- Ganadores: Trevor se quedó solo 84k · Chop 63k · la risa de Lucía es real 43k (937 likes, 19 compartidos) · Jason se cansa 35k · Jason y la tabla 34k · jet con un six 32k · Lucía cachetea 30k. Son personajes que dan risa o ternura, con UNA situación que se entiende desde el título.
- Terror y misterio casi siempre abajo. 99a (51 s) hizo 254. 100a (acertijo) unos 4.3 mil en 24 h.
- "% se quedó" casi siempre 43-50 %: el gancho es lo más flojo.

## Qué hacen los que sí pegan (radar_all.json; ojo: solo contiene éxitos, no fracasos)
1. Repiten el formato que les funcionó: unos 28 canales de menos de 60 mil subs tienen 2 o más Shorts de más de 1 millón, casi siempre con la misma idea. Zona GTA cambia de formato cada vez y nunca hizo serie de sus ganadores.
2. Muchos no son gameplay normal: gente real, memes, bromas; GTA 6 va en el título.
3. Se entienden sin sonido y sin inglés.
4. No están mejor editados: texto simple, 6 a 15 s, una situación.

## Sin explorar (ideas mías, NO aprobadas por él)
- Convertir en serie un ganador propio (Trevor o Jason haciendo el ridículo) con un hecho NUEVO de esta semana.
- Empezar por lo que explotó en las últimas 24 a 48 h, y enseñarle título + primer cuadro ANTES de editar.

## Reglas en pie
- Nunca publicar sin su "sí". Con cada Short va comentario, miniatura y créditos.
- No entrar a su cuenta ni usar cookies. No cambiar sus tareas programadas.
- Trabajar en rama propia. A main solo los archivos chicos de jobs (descargas, historial, miniatura, comentar).
- No tapar ni borrar marcas de otros. No clonar voces de personas reales. No afirmar romance entre los actores.
- Sin música repetida, sin cámara lenta, sin bloques grandes de texto, sin emojis en la imagen, sin tachas ni números.
- No pagar herramientas. Ser honesto con las probabilidades.

## Herramientas
- Bajar videos por su PC: agregar la URL a jobs/descargas.txt en main; sale en releases/download/descargas/<id>.mp4 (unos 10 min, hasta 1440p60).
- jobs/103a/ed.py: quita el subtítulo del juego usando pixeles de cuadros vecinos y recorta a vertical.
- jobs/104a/ed.py: montaje de escenas con recuadro y texto arriba.
- jobs/traspaso/transcribir.py: transcribe con motor/asr (audio wav de 16 kHz, tramos de menos de 5 min).
- Reddit no abre en el navegador en la nube. No buscarle la vuelta.
- ElevenLabs gratis: imágenes sí (~190 créditos cada una); video solo de paga.
- vidIQ: quedaban 4 créditos el 31-dic.

## Estado
- Nada pendiente de publicarse hecho en esta sesión. Sin publicar: 95a, 97a, 98a, 101a, 101b, 102a, 103a, 104a.
- Rama agente/calidad-opus: NO se ha unido a main; él no lo ha decidido.
