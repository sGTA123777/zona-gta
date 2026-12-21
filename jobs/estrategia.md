> **21-dic: leer primero jobs/CONTINUAR_AQUI.md (rama main). Ahí está lo más nuevo; esto quedó en parte viejo.**

# Estrategia para ganar dinero con los dos canales (20-dic-2026)
Leer al empezar cualquier trabajo de ZONA GTA o de Professor Bolts. Escrito en la cuenta temporal; vale también para la cuenta de San.

## La meta
El Programa de Socios de YouTube por Shorts pide **1,000 suscriptores + 10 millones de vistas de Shorts en 90 días**.
- **ZONA GTA es el canal que más rápido llega:** GTA 6 está en su pico de interés. Cada día sin Short es dinero perdido.
- **Professor Bolts (inglés) paga más por vista**, pero arranca de cero. Necesita un primer hit para que el algoritmo lo empuje.

## Reglas de tiburón (las dos)
1. **Solo temas con demanda probada.** Un video con 1M+ vistas en 7 días con la misma idea (ZONA GTA) o 10M+ en 90 días (Bolts). Copiamos la idea, nunca el video.
2. **Los primeros 2 segundos deciden todo.** Desde el cuadro 1: personaje conocido, peligro o algo absurdo, con la pregunta o la afirmación en pantalla. Nada de tomas de ambiente.
3. **Corto y con loop.** ZONA GTA dura 12-18 s. Bolts dura 25-35 s (el elevador duró 49 s y sacó 9 vistas). La última frase empata con la primera.
4. **Una idea por video.** Nada de explicar 6 piezas.
5. **Audio limpio a -14 LUFS** (arreglado el 20-dic en mix4/make4): voz clara, juego bajo la voz, golpes de sonido en los momentos clave.
6. **Revisión con Gemini contra el Short viral del tema**, nunca contra un video largo (revisar.py ya lo detecta).

## ZONA GTA
- Formatos que más pegan: lo mismo en cada GTA (comparación), Jason/Lucia haciendo algo absurdo, juego vs vida real, "elige el correcto", nostalgia de GTA 5/Vice City.
- Fuentes de 720p: usar el encuadre "ancho" en las tomas. Para escenas oscuras, el 9º valor de la toma aclara la imagen (0.15-0.35).

## Professor Bolts
- Estilo: 3D limpio (Blender) con el tornillo Bolts como personaje en peligro. Render gratis en Kaggle (GPU) o en Actions. Sonidos CC0 de Freesound.
- Temas con demanda probada (estudio del 20-dic, últimos 90 días): qué pasa si te hundes al fondo del océano (18M), puerta de avión abierta en vuelo (17M), por qué los rieles no son perfectos (35M), elevador peligroso con personaje (53M), cómo funcionan los enchufes (79M, Zack D. Films).
- Meta de automatización: un guion JSON → un comando → video en inglés y español (ver motor/animar/LEEME_bolts.md cuando exista).
- El canal en español (Profe Tuercas) falta crearlo y conectarlo a vidIQ o Buffer.
