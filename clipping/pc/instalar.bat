@echo off
rem Instala yt-dlp, ffmpeg y GitHub CLI (gratis) y deja una tarea que cada 10 min baja lo que pidan las tareas (jobs/descargas.txt) y cada hora los videos nuevos de Foltyn.
winget install -e --id yt-dlp.yt-dlp --accept-source-agreements --accept-package-agreements
winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
winget install -e --id GitHub.cli --accept-source-agreements --accept-package-agreements
mkdir "%USERPROFILE%\Videos\Foltyn" 2>nul
copy /y "%~dp0bajar_foltyn.ps1" "%USERPROFILE%\Videos\Foltyn\bajar_foltyn.ps1"
copy /y "%~dp0correr_oculto.vbs" "%USERPROFILE%\Videos\Foltyn\correr_oculto.vbs"
echo.
echo Ahora se abre GitHub para iniciar sesion (solo esta vez). Elige GitHub.com, HTTPS y "Login with a web browser".
"%ProgramFiles%\GitHub CLI\gh.exe" auth login
schtasks /create /f /tn "Bajar videos Foltyn" /sc minute /mo 10 /tr "wscript.exe \"%USERPROFILE%\Videos\Foltyn\correr_oculto.vbs\""
echo Listo. Probando la primera descarga...
powershell -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\Videos\Foltyn\bajar_foltyn.ps1"
pause
