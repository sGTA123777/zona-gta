# 23-dic 1 pm: EMPEZAR DE CERO (Pulines: "está muy feo", "el personaje que es Cristiano de pequeño ni se parece nada")
El video zh-ronaldo quedó RECHAZADO. Estilo cabezón/juguete: PROHIBIDO.
Referencias: TikTok de Vision Sports (Gervonta Davis) y Stupy Doo. Comparación real, cuadro por cuadro:
- Vision Sports: proporciones de adulto real (7.5 cabezas); piel de 3-4 tonos planos con borde duro y un brillo claro; tinta negra fina + orilla blanca muy fina; fondos oscuros con reflectores, luz de color y piso con círculo de luz; movimiento de personas reales con peso; 86 cortes en 132 s (1.5 s por toma); subtítulo ARRIBA, blanco, itálico, palabra clave en amarillo; letreros de dato (+10 cm, ROUND 6, ATLANTA 2021); acercamientos a la cara; siluetas negras para comparar.
- Stupy Doo: objetos con volumen y grosor real, biseles, contorno negro grueso, física con peso, sonido sincronizado con cada golpe.
Mis errores: cabeza enorme, textura pintada con manchas y cachetes rojos, luz pareja, personajes parados, tomas largas, subtítulo tapando el cuerpo.
Regla: primero UN personaje en movimiento, comparado lado a lado con la referencia; luego una escena; luego el video. Mirar los cuadros en grande antes de enseñar.

## 23-dic 3:40 pm: PRUEBA DE 5 s ENTREGADA (espera opinión de Pulines) -> `entregas/prueba_cristiano_estilo_nuevo.mp4` y `entregas/comparacion.jpg`
- Código: `motor/animar/prueba_real.py` (estadio, orilla blanca, balón, patada real CMU 10_03), sonido `audio_prueba_real.py`. Personaje: `motor/animar/personajes/cr_kit`.
- Receta que funcionó: dibujo de adulto real -> `dibujos.py` modo editar pidiendo FLAT VECTOR ART (3 tonos, sin rubor, sin degradado) para cuerpo y cada gesto -> Hunyuan3D -> `armar_personaje.py` con `"acabado":"plano"` en ficha.json (tela y piel lisas en costados, rellena manchas oscuras, quita barba inventada y verde corrido).
- Luz: en primeros planos SIN sombras propias (ensucian la cara); borde de luz solo en primeros planos; tinta .34 de cerca y .55 de lejos.
- Render rápido: `jobs/escena.txt` "<etiqueta> <escena.py> <cuadros>" -> 20 máquinas -> release `escena-<etiqueta>/cuadros.tar` (~6 min). Sonidos reales CC0: `jobs/sonidos.json` -> release `sonidos`.
- Débil todavía: al gritar la cara se ve algo dura; el calcetín se aclara junto al zapato visto de lado; el torso es liso (sin escudo ni número a propósito).
- Niño: base `conceptos/real/nino.png` (inventado, sin copiar fotos de menores); en color plano sale en release `kaggle-nino-plano`. Falta 3D y aprobación.
