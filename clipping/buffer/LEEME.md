# Subida automática con Buffer (gratis)
- Buffer gratis: 3 canales, 10 posts programados por canal, y YouTube máx. 2 posts por día por canal. Cuentas: YouTube @PerfectosMentirososFan, TikTok e Instagram @perfectosmentirosos.fan.
- Secreto del repo: BUFFER_API_KEY.
- Para correr: escribir en orden.txt `explorar` o `programar clipping/buffer/semana1.json` y hacer push (en main o en una rama). El workflow deja el resultado en resultado.md. Todo lo vigente vive en main.
- OJO: cada `programar` crea posts nuevos; no repetir el mismo plan.
- YouTube: Buffer no marca "Incluye promoción pagada"; se marca en YouTube Studio.
- Los links se mandan a Content Rewards el mismo día, ya publicado.
- 2a cuenta de Buffer (GTA 6 Moments, clips de Foltyn): secreto BUFFER_API_KEY_2, añadir `--cuenta2` en orden.txt. Foltyn exige enviar a Content Rewards antes de 30 min de publicado y marcar promoción pagada: eso lo sigue haciendo una tarea corta.
- Ids de posts: pm_posts.txt (Perfectos Mentirosos, 15), foltyn_posts_a.txt y foltyn_posts_b.txt (Foltyn). Para cambiar un video: `borrar <archivo de ids>` y luego `programar <plan>` con los archivos nuevos.
- Foltyn (12-dic): la cola completa vive en foltyn_cola.json (orden = orden de salida, lo fresco arriba). `rellenar` mantiene 10 en Buffer, 2 por día (11:30 y 16:30). Corre solo cada día 7:17 am (cron, solo desde main) con orden_diaria.txt. Lo programado queda en foltyn_estado.json y foltyn1.json.
