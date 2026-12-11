# Cola de clips de Foltyn para GTA 6 Moments (Content Rewards)

Archivos: https://raw.githubusercontent.com/sGTA123777/zona-gta/304412cb038d217474162de3b2cdedf72ba7fa89/<archivo>
Campaña: https://contentrewards.com/c/campaigns/fca02c06-f8ae-411b-90b3-62ef6d2a6c1b (cuenta santiq-ic5a)
Canal: GTA 6 Moments, Studio https://studio.youtube.com/channel/UCR6saDKyQyG1uK2DaESsBkA
Descripción de todos: "@FoltynFamily" (línea 1) y "#ad #gta6 #foltyn" (línea 2).

Estado: [x] publicado y enviado, [ ] pendiente. Versión 5 (estilo propio por clip: transición, acomodo, colores y texto del adelanto): cámara de Foltyn arriba, remate al inicio, sin silencios, zoom a sus reacciones. Los 2 de la versión vieja los borró Pulines. Siempre el primero pendiente, de arriba abajo.

- [x] mirar.mp4 | Never stare at a cop in GTA 6 👀 | comentario: he really said "last chance pal" 💀 would you stare back? | https://youtube.com/shorts/v9HN1o_9dLg | publicado y enviado 2026-12-11 18:28 UTC
- [x] alien.mp4 | There's a real alien in GTA 6 👽 | comentario: the milk was the key the whole time 😭 who knew about this? | https://youtube.com/shorts/hJrdHFWgos4 | publicado y enviado 2026-12-11 20:27 UTC
- [x] selfie.mp4 | Never take a selfie with a cop in GTA 6 📸 | comentario: he just wanted a picture 😭 did you know this? | https://youtube.com/shorts/GP6dhR3ThHA | publicado y enviado 2026-12-11 23:26 UTC (comentario fijado pendiente: no cargó la sección)
- [ ] estrellas.mp4 | His first time getting 6 stars in GTA 6 ⭐ | comentario: they sent the whole army for one tank 💀 how long would you last?
- [ ] cocodrilo.mp4 | This crocodile almost got him 🐊 | comentario: that crocodile was not playing 😭 would you run or shoot?
- [ ] policias.mp4 | GTA 6 cops are so out of shape 💀 | comentario: the cop ran out of breath in 5 seconds 💀 are gta 5 cops better?
- [ ] payaso.mp4 | The killer clown myth in GTA 6 🤡 | comentario: the "scared" sticker at the end 😭 would you take the elevator?
- [ ] carrito.mp4 | Granny in a shopping cart in GTA 6 🛒 | comentario: she came back alive somehow 💀 what was granny on?
- [ ] hablar.mp4 | Talking to a cop in GTA 6 💀 | comentario: he was literally just saying hi 😭 fair or not?
- [ ] patrulla.mp4 | Free guns in every cop car in GTA 6? 🚓 | comentario: body armor too is crazy 😳 did you know about this?
- [ ] uber.mp4 | A $400 Uber in GTA 6 💀 | comentario: and the driver still couldn't find him 💀 would you pay it?
- [ ] abducido.mp4 | You can get abducted in GTA 6 👽 | comentario: the car disappearing got me 😳 would you go near that light?
- [ ] traje.mp4 | Cops can't recognize you in a suit 💀 | comentario: walked right past them with the bags 💀 smartest heist ever?

## Procedimiento probado (navegador integrado de la app de Claude, ya con sesión en YouTube y Content Rewards)

1. Pestaña de Studio: navegar a https://studio.youtube.com/channel/UCR6saDKyQyG1uK2DaESsBkA/videos/upload?d=ud
2. javascript_tool (carga el archivo sin selector nativo):
   const name='<archivo>'; window.__clip=new File([await (await fetch('https://raw.githubusercontent.com/sGTA123777/zona-gta/304412cb038d217474162de3b2cdedf72ba7fa89/'+name)).blob()],name,{type:'video/mp4'}); window.__origClick=window.__origClick||HTMLInputElement.prototype.click; HTMLInputElement.prototype.click=function(){ if(this.type==='file'&&window.__clip&&!/THUMBNAIL/.test(this.parentElement?.tagName||'')){const dt=new DataTransfer(); dt.items.add(window.__clip); this.files=dt.files; this.dispatchEvent(new Event('change',{bubbles:true})); window.__clip=null; return;} return window.__origClick.call(this);}; await new Promise(r=>setTimeout(r,1500)); function all(r,a=[]){for(const e of r.querySelectorAll('*')){a.push(e); if(e.shadowRoot) all(e.shadowRoot,a);} return a;} all(document).find(e=>e.id==='select-files-button')?.click(); 'ok'
3. Título: clic en la caja de título del diálogo (find "Agrega un título"), ctrl+a y escribir el título (computer type). NUNCA pulsar Escape: cierra el diálogo.
4. Descripción por JS: const d=document.querySelector('ytcp-uploads-dialog'); const el=d.querySelector('#description-textarea #textbox'); el.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, '@FoltynFamily\n#ad #gta6 #foltyn'); el.dispatchEvent(new Event('input',{bubbles:true}));
5. Casillas por JS (con all() de arriba): clic en d.querySelector('#toggle-button') si dice "Mostrar más"; luego clic en los TP-YT-PAPER-RADIO-BUTTON con name VIDEO_MADE_FOR_KIDS_NOT_MFK, VIDEO_PAID_PRODUCT_PLACEMENT_NOTIFY, VIDEO_HAS_ALTERED_CONTENT_NO y verificar aria-checked=true.
6. Categoría por JS: clic en d.querySelector('#category ytcp-dropdown-trigger'), esperar 1 s, clic en el ítem cuyo innerText sea "Videojuegos".
7. JS: clic 3 veces en d.querySelector('#next-button') (1.5 s entre clics). Luego clic con el mouse en el círculo de "Público" y confirmar que el radio name=PUBLIC tiene aria-checked=true.
8. Esperar a que ytcp-video-upload-progress diga "Se completaron las verificaciones. No se encontraron problemas." (revisar cada 30 s, máx. 10 min). Si dice que hay un reclamo de derechos de autor, NO publicar: dejarlo privado, marcarlo en esta cola como "[!] reclamo" y seguir con el siguiente.
9. Clic en "Publicar" (#done-button). Sacar el ID: ir a .../videos/short y leer el primer a[href*="/video/"].
9b. Comentario fijado: abrir https://www.youtube.com/watch?v=<ID> en el navegador integrado, escribir el comentario de la cola en la caja de comentarios y publicarlo; luego en el menú de tres puntos de ese comentario elegir "Fijar" y confirmar. Si falla, seguir sin él (no bloquea el envío).
10. Pestaña de Content Rewards: abrir la campaña, botón "Enviar clip". Si el Short aparece seleccionado, usarlo; si dice "Aún no hay clips nuevos", escribir https://youtube.com/shorts/<ID> en "Pega un enlace". Marcar "He leído los requisitos" y "Enviar clip". Confirmar que sale "Clip enviado". Debe hacerse antes de 30 min de publicado.
11. Marcar el clip como [x] en esta cola con su link y hora, commit y push.
