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

## 23-dic: EL MÉTODO FUNCIONA (Pulines dio permiso de usar Kaggle)
1. Dibujo (Qwen-Image-2512). 2. `motor/kaggle/armar_hunyuan.py` arma `hunyuan.py`; `jobs/kaggle.txt` lo corre en Kaggle (~35 min, dos personajes) -> release `kaggle-hunyuan-personajes`. 3. `personaje_pro.py modelo.glb dibujo.png salida grosor_tarima`: quita la tarima inventada, proyecta el dibujo original al frente (cara nítida), iguala el color de lados y espalda, luz de cómic.
- El dibujo debe ir con fondo liso y SIN piso (si no, el modelo inventa una tarima). Correr un solo render a la vez (dos juntos tardan 3 veces más).
- Falta: orejas y costura en la mejilla (hacer también dibujo de perfil), esqueleto y pesos, gestos de la cara (boca y párpados).
## Tema: mejor RONALDO Y LAS HAMBURGUESAS
- API oficial de YouTube (`jobs/demanda.txt`): el mejor Short del gorila tiene 1.17 M; con Cristiano hay varios de 30 a 138 M. Quedan búsquedas por medir (cupo diario se renueva a la 1 am de Hermosillo).
- Historia comprobada por los dos lados: Ronaldo (ITV con Piers Morgan, sep-2019): a los 11-12 años, en Lisboa, con hambre, tocaba la puerta de atrás de un McDonald's a las 10:30-11 pm; Edna y otras dos chicas le daban lo que sobraba; nunca las volvió a encontrar y quería invitarlas a cenar. Luego Radio Renascença halló a Paula Leça: "era el más tímido".
- NO decir que la cena ocurrió (sin prueba). Varias personas dijeron ser Edna: no afirmar cuál. Sin logos de McDonald's ni escudos.

## Estilo propio (23-dic, 2 am)
Pulines: le gusta el nivel de Tyson, pero pide "más personalidad, más estilo, que sea auténtico y genuino". Se le mandaron 4 estilos del mismo modelo 3D (`estilos_pro.py T.blend A,B,C,D` + `estilos_fondo.py`): 1 cómic de tinta con borde celeste, 2 caricatura (cabeza y puños grandes, piernas cortas), 3 pintado a pincel, 4 cine con luz roja. Recomendación: proporciones del 2 con la tinta y colores del 1; el 4 para momentos dramáticos. ESPERANDO SU ELECCIÓN.

## ESTILO ELEGIDO: el 1, cómic (23-dic)
- Pulines eligió el 1. Se quejó de que la cara parecía "calcomanía pegada". ARREGLADO con `cara_unida.py T.blend dibujo.png salida`: quita la luz gris del dibujo, extiende la piel del rostro hacia los lados sin saltos, pelo continuo y orejas reales (malla CC0 de MakeHuman). Usar siempre después de `personaje_pro.py`.
- Las medidas de la cabeza (ojos, línea del pelo, orejas) están puestas para Tyson: ajustarlas por personaje.
- Falta: esqueleto, movimiento y gestos. Siguiente: personajes de Ronaldo y UNA escena terminada para que la apruebe.

## 23-dic, mañana: VIDEO DE RONALDO COMPLETO (v1 en máquinas)
Pulines aprobó: "Si haz el video entero ya, lo quiero sin errores y que sea un video entretenido". NO publicar sin su sí.
- **Demanda medida**: la misma historia tiene videos de 24.9 M, 10.7 M (dic-2026) y 3.8 M; ninguno animado con personajes propios.
- **Guion** `guion_ronaldo.json`: abre con el hijo que no le cree a su mamá (dato real, DN y Record 2019) y cierra con "no era mentira". Voz: Charon con gemini-3.8-flash-tts, toma 4 (ganó 8 de 8 duelos); el modelo 3.1 cortó la grabación con este texto.
- **Personajes** (10, en `motor/animar/personajes/<nombre>/`). Proceso repetible: `dibujos.py` (Qwen-Image en Kaggle, modo crear) -> `limpia_dibujo.py` -> `conceptos/ronaldo/` -> `armar_hunyuan.py` (3D) y `gestos.py` + `dibujos.py` (modo editar, gestos de la cara) -> ficha de puntos (`fichas_ronaldo.py`) -> `armar_personaje.py` -> `actor.py` (esqueleto, poses, caminata real, gestos).
- La clave del estilo: pedir "3D animated family movie cartoon character, big oversized head... NOT realistic". Con "instantly recognizable" sale casi foto.
- **Escenas** `escena_ronaldo.py` + `set_comic.py`. Probar tomas: `FIJAS="0:.3,8:.5" OUT=x TIEMPOS=motor/animar/voz_ronaldo/tiempos.json ANCHO=432 ALTO=768 FINAL=0 python motor/animar/escena_ronaldo.py`.
- **Música** `musica_ronaldo.py` (original, FluidR3 MIT). Las manos se colocan con `a.m("i", fuera, frente, arriba)` en largos de brazo.
- Kaggle: no más de 2 corridas a la vez; cada edición de cara ~5 min, cada personaje 3D ~12 min.

**RECHAZADO por Pulines el 23-dic ("está muy feo"). No publicar. Se empezó de cero: leer `jobs/NUEVO_ESTILO.md`.**

## 23-dic 12:30: VERSIÓN BUENA = v4 (run 51408426880, release zh-ronaldo)
Enviada a Pulines; ESPERANDO SU SÍ. Para cambiar solo una parte: jobs/zh_reusar.txt = 51408426880 y jobs/zh_partes.txt = partes (cada parte = 67.8 cuadros; cuadro = segundo x 24).
Puntos débiles: el revisor automático dio 88 a la v1 y 78 a las v3 y v4 (cambia mucho entre corridas); los sonidos de Freesound se eligen por nombre, nadie los ha oído; las manos por detrás se ven lisas.
