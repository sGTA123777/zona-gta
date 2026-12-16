# Links a Content Rewards sin PC (GitHub Actions)

Workflow `.github/workflows/links.yml`, cada media hora (x:07 y x:37, solo desde main):
1. Lee `clipping/buffer/foltyn_estado.json` y `pm_estado.json` y busca posts que salen en la próxima hora.
2. Espera a que Buffer los publique y saca el link de `externalLink` del post.
3. YouTube: marca "Incluye promoción pagada" con la API (`paidProductPlacementDetails`) y, en Foltyn, categoría Videojuegos.
4. Content Rewards: abre la campaña con la sesión guardada (secreto `CR_COOKIES`), "Enviar clip", pega el link, palomea requisitos y envía.
5. Anota en `enviados.json` y `resultado.md`, y escribe `clipping/buffer/latido.txt` si todo salió bien.

Secretos: `BUFFER_API_KEY`, `BUFFER_API_KEY_2`, `YT_TV_CLIENT_ID`, `YT_TV_CLIENT_SECRET` (cliente OAuth tipo "TV y dispositivos de entrada limitada"), `CR_COOKIES` (JSON exportado con Cookie-Editor en contentrewards.com).
Tokens de YouTube: `tokens.enc`, cifrados con `YT_TV_CLIENT_SECRET`. Para crearlos: `autorizar foltyn` / `autorizar pm` en `orden.txt` (el código sale en `resultado.md`; se escribe en google.com/device).
Todos los días 5:50 am corre `probar` (revisa sesiones y escribe latido, así Buffer programa el día).
Si falla, el workflow queda en rojo (GitHub manda correo) y sube capturas por 2 días.
No fija el comentario (la API de YouTube no permite fijar).
