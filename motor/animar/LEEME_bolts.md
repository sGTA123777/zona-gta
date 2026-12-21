# Professor Bolts / Profe Tuercas — cómo sale un video nuevo con UN comando

Rama de trabajo: `agente/bolts` (no main). Nada se publica solo: el video queda en un release `corto5-<etiqueta>`.

## Un video nuevo
1. Escribe el guion en dos archivos: `motor/animar/guionN_en.json` y `guionN_es.json` (copia `guion7_*.json`).
   - `lineas`: una por plano (≈ 2–4 s cada una), `voz` = lo que se dice, `texto` = subtítulo (palabras en MAYÚSCULAS salen en amarillo).
     Si `texto` tiene el mismo número de palabras que `voz`, los subtítulos siguen palabra por palabra.
   - `titulo` (arriba, solo el plano 0), `escena` (script de Blender), `musica` (`oceano` o `alegre`),
     `sfx`: `[[tipo, plano, fracción del plano]]` con tipos `golpe tac pop whoosh splash burbujas crujido`
     (Freesound CC0 los cambia por sonidos reales), `contador` opcional `[[desde, hasta]]` por plano (p. ej. metros).
   - `fuentes`: links que respaldan cada dato. Regla: nada sin fuente.
2. Si es otro escenario, crea `motor/animar/escena_<tema>.py` copiando `escena_oceano.py`:
   misma estructura (arma la escena una vez, `cuadro(f)` pone todo según el plano y el segundo, render a `OUT/f_%04d.jpg`).
   El personaje sale de `bolts_personaje.py` (`hacer_bolts()` → raíz, ojos `mirar(dx, dz)`, boca).
3. Comando (en la rama agente/bolts):
   ```
   echo "<etiqueta> guionN en es" > jobs/corto5.txt && git add -A && git commit -m "corto5 <etiqueta>" && git push
   ```
   El workflow `corto5` hace: voces EN/ES (Gemini TTS, voz Orus) → alineado → render en 20 máquinas (Blender EEVEE 720×1280)
   → música propia → subtítulos, contador y efectos → revisión de audio (Whisper) y de video (Gemini) → release `corto5-<etiqueta>`
   con `<etiqueta>_en.mp4`, `<etiqueta>_es.mp4`, `revision_en.md`.
4. Para rehacer solo unas partes sin volver a renderizar todo: `jobs/corto5_reusar.txt` = id de la corrida anterior,
   `jobs/corto5_partes.txt` = partes a rehacer (`3,4,5`). Sin partes = reusa voz y cuadros y solo vuelve a armar.

## Prueba rápida local (sin Actions)
`pip install bpy==5.3.1` y con un `out/tiempos.json` falso: `FS=12,135,268 W=360 H=640 TAA=8 OUT=fr python /tmp/multi.py`
(ver el ejemplo en el historial: corre `cuadro(f)` de la escena para unos cuadros sueltos, ~30 s por cuadro en 2 núcleos).

## Qué aprendimos (elevador: 9 vistas)
- Segundo 1: el personaje en peligro + la pregunta en pantalla. Nunca un pasillo vacío.
- 25–35 s, una sola idea, un cambio cada 2–3 s, un número que avanza (contador) y un final que regresa al inicio.
- Temas con demanda probada en canales chicos: "qué pasa si…" con algo extremo (fondo del océano, puerta de avión abierta,
  caer al vacío), física satisfactoria, cosas cotidianas con secreto. Revisar `estudio-temas3d` (release) antes de elegir.
