> Contexto general de los canales: jobs/CONTINUAR_AQUI.md (rama main).

# Zona Historia (decisión 21-dic)
Canal nuevo de Shorts 3D en español: historias reales animadas, 1:30-2:00, suspenso cada ~3 s, datos en pantalla, subtítulo palabra por palabra. Nombre elegido por el usuario: "Zona Historia" (inglés: History Zone).
**Regla del usuario: TODO real.** Antes de modelar, juntar fotos reales y testimonios; modelos claros y algo realistas. Nada se publica sin su "sí".
Motor: motor/animar/comic3d.py + estilo_zh.py. Personaje joughin.py, barco barco_real.py, muestras muestra2.py (3D) y muestra2_comp.py (composición). Los viejos panadero.py / barco_zh.py quedaron reemplazados.
## Video 1: Charles Joughin, panadero del Titanic
Fuentes: titanicinquiry.org BOTInq06Joughin01-03 (testimonio 1912), Encyclopedia Titanica. Fotos: Commons (Charles_Joughin.jpg, Titanic's life jacket, Olympic stern and rudder, Boat Deck of Titanic, RMS_Titanic_3).
- 13 panaderos a su cargo; le tocaba el bote 10 y no subió; tomó medio vaso de licor en su cuarto (lo de "borracho de whisky" es leyenda, decirlo así); lanzó ~50 sillas desde la cubierta B; oyó el crujido en la despensa de la cubierta A; se sostuvo por fuera del barandal de estribor en la popa; llevaba chaleco; "más de dos horas" en el agua SEGÚN ÉL (los historiadores lo dudan); al amanecer encontró el plegable B volteado.
- Ambiente: mar en calma total, sin luna, cielo estrellado. NO poner olas ni gorro de cocinero.
- Ropa exacta de esa noche: no documentada (filipina blanca = suposición razonable). El ángulo del barco varía según el testigo.
## Falta
Aprobación de las 4 escenas -> guion -> animación (jobs/corto5.txt) -> revisión Gemini -> enviar al chat. El usuario crea el canal y lo conecta. Siguientes temas: Violet Jessop, Tsutomu Yamaguchi.

## 21-dic noche: VIDEO 1 TERMINADO (release zh-joughin1, 1:20, Gemini 82/100). Espera el "sí" de Pulines. NO publicado.
El usuario dijo "si continua": estilo aprobado.
Archivos: guion_joughin.json (voz Charon), persona.py (personajes animables), escena_zh.py (21 tomas), musica_zh.py, final_zh.py (sonidos CC0 + subtítulos).
**Cómo hacer el siguiente video:** nuevo guion_X.json + nueva escena (copiar escena_zh.py: reusar utilidades, sets y Persona) -> probar cuadros sueltos con PRUEBA="toma:fracción" -> escribir "<etiqueta> <guion> <escena> v1" en jobs/zh.txt -> release zh-<etiqueta>. Tarda ~40 min en Actions.
Rehacer partes: jobs/zh_reusar.txt = id de la corrida anterior, jobs/zh_partes.txt = partes (cada una dura total/20 s); vacío = solo rehace sonido y subtítulos (~5 min). PARA UN VIDEO NUEVO, VACIAR zh_reusar.txt.
musica_zh.py y los efectos de final_zh.py están atados a las tomas de este guion: ajustarlos en cada video. Revisar nombres en sonidos.json (Freesound a veces trae audios de tragedias reales).
Lecciones: acción desde el primer segundo; subtítulos Anton 150; que las manos se toquen; no repetir la misma persona; tomas de más de 5 s se parten en dos.
Título propuesto: "El panadero que sobrevivió al Titanic 😳 (historia real)".

## 21-dic 21:30: VIDEO 1, VERSIÓN 2 (release zh-joughin1, Gemini 86/100). Espera el "sí". NO publicado. La versión 1 fue RECHAZADA.
Por qué rechazó la v1 (no repetir): modelos que se atravesaban, poses imposibles (parado en el barandal sin agarrarse), tirantes y cuello absurdos, y que Claude no revisó el video.
**Motor nuevo (persona.py y joughin.py quedan viejos; de joughin.py solo se usan bloque() y silla()):**
- humano.py: personas con anatomía real (base CC0 de MakeHuman/MPFB en humano_datos/), dedos, expresiones y ropa sacada de la superficie del cuerpo. Persona(sexo, edad, peso, estilo="chef|camisa|traje|abrigo|vestido", chaleco, mandil, falda, gorro, bigote, rasgos).pose(...).
- agarre(L, punto, dedos, pulgar): calcula la muñeca para que la mano agarre de verdad un objeto.
- revisor.py: mide choques en mm. `REVISA=todas python escena_zh.py` (necesita out/tiempos.json). Correrlo SIEMPRE antes de mandar a dibujar; meta: todas LIMPIA.
**Control de calidad obligatorio antes de enseñar un video:** 1) revisor en limpio, 2) sacar 8 cuadros seguidos de CADA toma y verlos en grande, 3) contactos de manos en acercamiento, 4) Gemini, 5) preguntarse si una persona real podría estar en esa pose.
Pendiente conocido: en la toma 17 el revisor marca que a las manos les faltan 12-16 cm un instante; en pantalla se ve bien.

## Ritmo obligatorio (desde v3)
- Duración 50 a 62 s; un encuadre nuevo cada 1.3 a 2 s. Cada toma lleva 2 o 3 encuadres en `CORTES` (fracción, acercamiento, centro x, centro y).
- Voz sin silencios de más de 0.17 s, salvo la pausa antes de una revelación. Voz editada: `motor/animar/voz_<etiqueta>/voz.flac` + `tiempos.json`; si existe, el flujo la usa y no gasta Gemini.
- Personas que caminan o corren: siempre `movreal.py`, nunca `corre()`.
- Manos en un tubo visto de frente: dedos hacia (0, .6, .8) para que se vea el dorso y el pulgar por debajo.

## Aspecto nuevo (22-dic-2026, `ESTILO=2`, ya es el normal)
- Luz suave con volumen, pelo por mechones, arrugas en la ropa, ojos más grandes, luz de contorno, línea de tinta fina. **Sin la orilla blanca** de calcomanía: ahora un resplandor frío solo donde el fondo es oscuro (`estilo_zh.py`, `BLANCO=1` la regresa). `ESTILO=1` = como el video 1.
- Sombras sin grano: 8 muestras + 2 rayos (`TAA`, `RAYOS`, `SOL`). Los botes son de tablas montadas (tingladillo), como los reales.
- **Objetos de 3D Builds:** se diseñan en Claude (artefacto "3D Builds"), se exportan a STL, `python motor/animar/objetos3d.py carpeta nombre` los empaca y `objetos3d.py` los carga con sus piezas móviles y metal pulido. Primero: `telegrafo` (artefacto https://claude.ai/artifact/3zyFto5nBW8mwmJeSHpyh6). Escena de prueba: `prueba_puente.py`. Usarlo solo en los 2 o 3 objetos que salen de cerca: gasta más del plan. No sirve para personas y no hace armas.
- El telégrafo NO es copia exacta: medidas de los J. W. Ray reales (1.13 m), pero la ventana de engranes es añadida y ya lleva los dos STAND BY de White Star (titanicology.com, nota 7), sin FINISHED WITH ENGINES.

## Mejora v4 (22-dic): personajes con más carácter
- `CARAC=1` (humano.py): cabeza y ojos más grandes, cejas y boca exageradas, interior de boca oscuro, respiración con `RELOJ`. Usarlo en todos los videos.
- Bote de tamaño real con 28 personas usando `copia()` (instancias). Las tomas con mucha gente se prueban UNA a la vez: dos juntas se quedan sin memoria.
- `litera()`: operador dormido acostado, en vez de sobre la mesa.
- El de camisa naranja y lentes puede ser el personaje fijo del canal.
- El revisor marca piernas x bote en tomas 10 y 11: van dentro del casco y no se ven en cámara.

## ESTILO 3 (22-dic, por defecto): pintado a mano, pedido por Pulines con un TikTok de boxeo como ejemplo
- `material3`: 5 tonos planos con borde duro; pelo con normales suaves; cejas gruesas; línea negra en la orilla del párpado (`_pestana`); orilla blanca de calcomanía.
- `_lisa` quita costillas y músculos de la ropa. NUNCA volver a tallar arrugas: parecían huesos y él lo notó.
- `barba=True` = barba completa sobre la cara (capitán). ESTILO=2 regresa al look anterior.
- Revisar el CUERPO a tamaño completo, no sólo la cara ni las hojas de miniaturas.

## Reglas de Pulines (22-dic tarde), OBLIGATORIAS en cada video
1. **Nada se atraviesa, tampoco las piezas del mismo personaje** (lentes, barba, cuello, gorra, medallas). Antes de renderizar: `prueba_cerca.py <personaje>` (6 posturas de cerca) para CADA personaje y `REVISA=` en cada toma; el revisor ya compara lentes, gorra y medallas contra cara, pelo y ropa.
2. **El protagonista debe parecerse a la persona real.** Escribir su nombre en `jobs/refs.txt` (una búsqueda por renglón) -> workflow `refs.yml` -> release `refs` con fotos antiguas de Commons. Sólo son guía: no se meten en el video. Copiar lo que lo distingue: pelo, barba o bigote, ropa, forma de cara.
   - Joughin (panadero): cara delgada, pelo muy corto oscuro, bigote grande. Smith: barba blanca recortada, 2 filas de botones, 4 galones, 2 medallas. Lightoller y Murdoch: afeitados.
3. Superarse en cada video.
Piezas nuevas en `Persona`: `galones=n, medallas=True, escudo=1|2, barba=True`; `lentes()` se apoya en la superficie real de la cara.

## 22-dic (noche): Violet Jessop reemplaza al "hombre más listo"
- Pulines RECHAZÓ el video del genio en el Titanic: el protagonista no era el más listo y el tema no tenía sentido. **Solo historias reales, con una persona real y un dato que se entienda solo.** No programar `zh-genio`.
- Elegido: **Violet Jessop** (Olympic 1911, Titanic 1912, Britannic 1916). Demanda: un Short en inglés de 42 s tiene 28.9 M y uno en español 3.8 M; canales chicos también pegaron (1,830 subs → 422 mil).
- Datos comprobados (Wikipedia, NatGeo, Museos de Liverpool). El bebé y el cepillo salen de sus memorias. NO usar "la llamada del bebé" (dudosa).
- Archivos: `motor/animar/escena_violet.py`, `guion_violet.json`, `voz_violet/`, `refs_zh/violet.jpg` (dominio público, 1916). Pedido: `jobs/zh.txt` → release `zh-violet`.
- Persona nueva: `peto`, `manguito` (manga abombada), `ceja`, gorro `cofia`, `medias` (piernas bajo la falda), cinturón que manda sobre la falda, cuello fino en mujeres, `cierre` (párpados cierran completo con ojos grandes; revisar SIEMPRE un cuadro con `parp=1`).
- `fijo_capa` repite unos cuadros a la multitud: baja mucho el tiempo. Holdout (`is_holdout`) para que el barco tape lo que va detrás aunque se dibuje en capa aparte.
- `revisor`: ahora vigila objetos con padre y se limpia entre tomas.
- Ideas con demanda para después: Yamaguchi (dos bombas atómicas, 11 M y 4.4 M), huérfanos del Titanic, el hombre que partió una montaña por su esposa, el único mexicano del Titanic.
- Buffer: apareció un canal nuevo de YouTube "ZonaHistoria" (UCf4mK02rnWHXdNpj0ezpC4A) además de "GTA 6 Moments". `programar()` elige por servicio: con dos YouTube hay que indicarle el canal. El video del panadero NO se publicó (quedó en borrador). Nada se programa sin un "sí" de Pulines.
- **Violet v5 TERMINADA** (release `zh-violet`, 51.6 s, corrida 51240246954). Entregada a Pulines el 22-dic en la noche; falta su "sí" y en qué canal. Título: "Se subió a 3 barcos gemelos… y los 3 chocaron". Para rehacer solo unas partes: `jobs/zh_reusar.txt` (corrida) + `jobs/zh_partes.txt` (0-19, cada una dura total/20).
- La música sigue cada historia con `"musica": {"mapa": [20 tomas]}` en el guion.
- **Violet v6 (LA BUENA, 54.8 s)**: release `zh-violet`. Reemplaza a la v5. Falta el "sí" de Pulines.
- **VOZ de Zona Historia desde el 22-dic: Charon con `gemini-3.1-flash-tts-preview`** (en `voces.py`, prefijo `31:`), usando `estilo` + `ritmo` del guion. Ganó 8 de 10 duelos y tiene la entonación más viva. NUNCA recortar pausas ni acelerar: eso la hacía sonar a robot. Se piden 3-4 tomas y se elige con `jobs/voces.txt`; luego `jobs/alinear.txt` comprueba que diga todas las palabras y da los tiempos. Guion escrito como plática (frases unidas), no telegráfico.
- Cupo gratis: 10 voces al día por modelo. El juez automático prefiere lo que oye primero: usar siempre duelos en los dos órdenes.
- ElevenLabs suena más humano todavía, pero el plan gratis NO permite monetizar (haría falta el de paga, unos 6 dólares al mes). No publicar nada con esa voz sin plan de paga.
