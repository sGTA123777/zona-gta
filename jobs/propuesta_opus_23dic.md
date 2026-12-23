# Mejoras del motor (rama agente/calidad-opus, 23-dic-2026)
Propuesta sin fusionar. Nada cambia en un job viejo, salvo lo marcado con (solo).

| Qué | Cómo se usa | Archivo |
|---|---|---|
| Premisa fija desde el cuadro 0 | `"titulo": "todo por unos lentes"` en job.json (32 letras o menos, minúsculas). Motores narrado y cine; "escena" ya la tenía | v4/plan4.py, player/v4.html, cine.py |
| Tomas oscuras se aclaran (solo) | Toma con brillo menor a 85 sube a ~88 sin lavar los negros. Apagar: `"luz": 0` en el job, o 0 en el 9º valor de esa toma | tomas.py |
| Gancho sin brinco (solo) | Con "estilo": "viral", el primer clip ya no vuelve a empezar a los 0.2 s | v4/plan4.py |
| Sin velo gris entre cortes de la misma toma, y aviso si una toma se congela (solo) | preparacion.md dice CONGELADO, qué toma y cuántos segundos | player/v4.html, v4/plan4.py |
| Avisos | validar_job.py avisa si falta "titulo" o si es muy largo; hacer.py guarda también el cuadro 0.00 | validar_job.py, hacer.py |

Probado con 77a completo, motor viejo contra nuevo (sin el sonido del juego, porque aquí no se corrió Demucs): brillo de revisar.py 76 -> 94. En cine, solo cuadros sueltos de 83b.
Lo que NO arregla: el rango del audio sigue en 1.1 LU. Con narración de corrido no hay huecos; eso se arregla en el guion.
Ojo: `kw` no se ve en "estilo": "viral" (player/v4.html oculta #kw), aunque los jobs lo sigan llenando.
