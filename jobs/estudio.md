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
