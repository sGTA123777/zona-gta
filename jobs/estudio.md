# Por qué ZONA GTA no llega a millones (estudio del 22-dic-2026)
Gemini vio con las mismas preguntas 57 Shorts con 1M+ vistas (búsquedas de GTA 6, última semana) y 43 nuestros. Datos: jobs/estudio_virales.json. Rehacer: cambiar jobs/estudio.txt.

| | virales | nuestros |
|---|---|---|
| narrador encima | 11 % | 93 % |
| la idea es "un dato" | 0 de 57 | 20 de 43 |
| se entiende sin sonido | 56 % | 19 % |
| imagen oscura | 0 de 57 | 12 de 43 |

## En nuestros propios videos (YouTube Analytics, 49 Shorts)
- Lo que más va junto con las vistas: % visto (correlación 0.75), luego % se quedó (0.60). Con 100 %+ visto, 62 % pasa de 10 mil; con menos de 85 %, 5 %.
- Mediana de vistas: "dato" 1,387 y el resto 6,571; oscuro 1,547 y claro 6,309. Más de 30 s: máximo 2,302.
- 83 compartidos en 487,549 vistas. Casi nadie los manda.
- Poner una cara en el segundo 0 NO nos ha ayudado (1,516 contra 3,292): no es regla.
- La nota de Gemini no predice vistas (-0.34). Por eso se quitó el puntaje.

## Cuidado al leerlo
- Solo se vieron virales, no los videos parecidos que fracasaron: esto son pistas, no pruebas. El 71l (sin narrador) sacó 1,465.
- 23 de los 57 no enseñan el juego (magia, sketches, dibujos). Muchos "dato" son de la semana del lanzamiento, con el canal recién abierto.
- El doblaje es una apuesta nuestra apoyada en esos datos; se confirma o se tira con la prueba de 4 Shorts.

## Fallas que se arreglaron
- El radar mandaba spam de #gta6 como tema (7 de 8 candidatos el 22-dic).
- preparar.py leía "videos" y el historial usa "shorts": Gemini nunca supo qué temas ya estaban hechos.
- La semana con los de 1M+ no llegaba a preparado.md.

## Por qué dejar los clips de otros (agregado el 22-dic)
- Digital Trends, 2-oct-2026: los canales que sobre todo re-suben videos ajenos tienen "noticeably less reach" en Shorts. Una voz que solo describe lo que se ve NO cuenta como cambio. https://digitaltrends.com/phones/youtube-cracks-down-on-reposted-shorts-with-a-new-recommendation-update/
- Para ganar dinero: hoy 1,000 subs + 10M de vistas de Shorts en 90 días; desde el 1-feb-2027 serían 20M para canales nuevos (Metricool, fuente secundaria). https://metricool.com/youtube-partner-program-2027-changes/
- Caricaturas de GTA que pegaron en canales chicos: 5.8M (GTAUnlisted, 3,540 subs), 4.9M (Sumario Animation, 6,300 subs), 3.7M (RID, 400 mil subs). También hay flojas: CP Animations, 280 mil con 1.98M subs.

## Probabilidad por formato (22-dic, 34 radares desde el 28-nov, 836 Shorts de canales con menos de 100 mil subs)
Rehacer: motor/formatos_prob.py. "Llega a 1M": nostalgia GTA 5 80 % (15 videos), caricatura 62 % (8), risa/actores 48 % (33), ranking 43 % (14), **elige/adivina 38 % (45, 16 canales, máximo 67.9M)**, baile 37 %, física 18 % (102), NPC 13 % (61), **secreto/easter egg/dato 4 % (48)**: lo que más hacíamos.
Ojo: el radar solo guarda los más vistos, así que los porcentajes reales son mucho más bajos; sirven para comparar formatos, no como promesa. Casi todos los "elige" usan a Jason y Lucia; el nuestro usa personajes propios y puede jalar menos.

## Corrección (22-dic, 3 pm): qué era lo flojo
En nuestro canal (jobs/lecciones.md): nostalgia/emoción 24,499 de mediana y 24 subs por cada 10 mil vistas; easter egg 9,740; noticias/precio/plataforma 1,349. El grupo "dato" del primer estudio mezclaba easter eggs con noticias: lo que hundía la mediana eran las noticias.
