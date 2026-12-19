# Instrucciones para agentes (Antigravity, Jules, Claude)

Repo de los canales de Pulines (Hermosillo, UTC-7, español). Lo pesado corre en GitHub Actions; tú escribes código y disparas workflows.

## Reglas
- Nunca publiques nada ni cambies tareas programadas. Nunca uses voces de personas reales.
- No toques `jobs/receta_*.md`, `jobs/historial.json`, `clipping/` ni los workflows de ZONA GTA (short, competencia, comentar, miniatura) salvo que te lo pidan.
- Trabaja en una rama propia (`agente/<tema>`), nunca en main. Commits pequeños con mensaje en español.
- Herramientas gratis primero. Antes de reportar un error, intenta resolverlo.

## Canal nuevo (Shorts 3D "cómo funciona por dentro")
Todo vive en la rama `claude/project-thread-horj61`:
- `.github/workflows/corto4.yml` se dispara cambiando `jobs/corto4.txt` (`<tag> en es`). Voz Gemini TTS → `alinear.py` (Whisper) → `mezclar.py` → render en 20 máquinas (`escena_elev.py`, EEVEE, colores vivos + contorno) → `flechas2d.py`, `imagen_pd.py`, `final.py` (subtítulos por palabra) → `revisar_audio.py` y `revisar_video.py` (Gemini da nota 0-100).
- `jobs/corto4_partes.txt` = partes a rehacer; `jobs/corto4_reusar.txt` = id de corrida a reutilizar.
- Escenas en `motor/animar/`. Modelos y texturas de Poly Haven (CC0) y modelos desde foto con Hunyuan3D; no modeles a mano.
- Render con GPU gratis: `.github/workflows/kaggle.yml` corre un script de `motor/kaggle/` en Kaggle (2×T4) con `jobs/kaggle.txt` (línea 1 script, línea 2 slug).
- Prueba rápida local: `FRAMES=... W=360 H=640 TAA=8` (~20 s por cuadro).

Errores que Pulines ya marcó y no deben repetirse:
- Voz cortada: usa siempre `alinear.py`, nunca repartir frases contando palabras.
- Flechas solo planas (`flechas2d.py`), nunca 3D atravesando modelos.
- Cada plano con cámara distinta; nada de repetir la misma toma.
- Física real: nada que crezca sin sentido, luces que atraviesen piezas ni cables sueltos.
- Un efecto de sonido por cada evento visible, y que coincida.
- Si la voz menciona un ejemplo, debe verse (escena o foto de dominio público).
- Sencillo y entendible para cualquiera, con referencias reales de cómo es por dentro.

## Cómo entregar
Al terminar: link de la corrida de Actions, el video o imagen resultante (release) y 3 líneas de qué cambiaste. Pulines revisa; Claude puede hacer la revisión final.
