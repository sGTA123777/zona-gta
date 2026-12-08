# Clipping para Content Rewards (directos de Twitch)

El sistema encuentra momentos y arma el clip. **No publica ni envía nada**: eso lo haces tú.

## Una vez
1. Crear la cuenta en contentrewards.com (pide 18+ y una sola cuenta por persona) y conectar las redes donde se va a subir.
2. Usar una cuenta/canal de clips aparte del canal principal.

## Por campaña
1. Antes de unirte, revisar: presupuesto restante, que acepte tu plataforma y si exige % de público de EE. UU./Reino Unido/Canadá/Australia.
2. Copiar `campanas/prueba.json` a `campanas/<nombre>.json` y llenarlo con las reglas completas.
   `prueba: false`, `activa: true`, `revisada: "fecha"`. Logo obligatorio -> `logos/<archivo>.png`.
   `camara`: [x, y, ancho, alto] de la webcam del streamer, de 0 a 1 (null = sin cámara aparte).
   Se mide en `<clip>_original.jpg` (primer corte). `juego_x`: centro horizontal del juego (0.5 = medio).

## Videos de YouTube
YouTube a veces bloquea las descargas desde la nube. Entonces: bajar el video en 1080p, subirlo a Google Drive
(compartir: cualquiera con el enlace) y usar ese link en lugar del de YouTube:
    momentos foltyn https://drive.google.com/file/d/.../view
    cortar foltyn clip1 https://drive.google.com/file/d/.../view 00:03:10 00:03:42

## Por clip (jobs/clipping.txt, línea 1 = etiqueta, y push)
    momentos <campaña>                       último directo: picos del chat revisados por Gemini
    momentos <campaña> <url_vod> 01:00:00 03:00:00
    cortar <campaña> clip1 <url_vod> 01:23:10 01:23:45

Resultado en el release `clip-<etiqueta>`: momentos.md, o el video, su hoja de cuadros y la ficha
(descripción para copiar y pasos). Hay que enviar el link a la campaña antes de 30 minutos de publicado.

## Reglas que no se rompen
- Solo directos del streamer que la campaña nombre.
- Aviso de publicidad al inicio del video (ya va quemado) y casilla de promoción pagada en YouTube.
- Nada de vistas compradas, bots ni el mismo post en dos campañas.
- Nunca pagar por entrar a una campaña.
