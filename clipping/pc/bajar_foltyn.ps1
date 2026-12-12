# Corre cada 10 min en la PC de San. Gratis (yt-dlp con su internet de casa).
# 1) Lista del repo jobs/descargas.txt (una URL de YouTube por linea, la llenan las tareas: ZONA GTA, clips, lo que sea)
#    -> baja cada una (max 1080p) y la sube al release "descargas" con nombre <id>.mp4
# 2) Cada hora: videos largos nuevos de Foltyn (ultimos 2 dias) en 720p -> release "fuentes-nuevas"
$R = "sGTA123777/zona-gta"
$dir = "$env:USERPROFILE\Videos\Foltyn"; Set-Location $dir
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
function Subir($tag, $file) {
  gh release create $tag -R $R --title $tag --notes "videos bajados desde la PC" 2>$null | Out-Null
  gh release upload $tag $file -R $R --clobber 2>&1 | Out-File -Append log.txt
}
# --- 1) lista
$lista = gh api "repos/$R/contents/jobs/descargas.txt" -H "Accept: application/vnd.github.raw" 2>$null
if ($LASTEXITCODE -eq 0 -and $lista) {
  New-Item -ItemType Directory -Force lista | Out-Null
  $hechos = @(); if (Test-Path hechos.txt) { $hechos = Get-Content hechos.txt }
  foreach ($u in ($lista -split "`n")) {
    $u = $u.Trim(); if (-not $u -or $u.StartsWith("#") -or $hechos -contains $u) { continue }
    yt-dlp -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]" --merge-output-format mp4 -o "lista\%(id)s.%(ext)s" $u 2>&1 | Out-File -Append log.txt
    $id = (yt-dlp --get-id $u 2>$null | Select-Object -First 1)
    if ($id -and (Test-Path "lista\$id.mp4")) { Subir "descargas" "lista\$id.mp4"; Add-Content hechos.txt $u }
  }
  Get-ChildItem lista\*.mp4 | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-3) } | Remove-Item
}
# --- 2) Foltyn, una vez por hora
$marca = "ultima_foltyn.txt"
if (-not (Test-Path $marca) -or (Get-Item $marca).LastWriteTime -lt (Get-Date).AddMinutes(-55)) {
  Set-Content $marca (Get-Date)
  yt-dlp -U 2>$null | Out-Null
  $antes = Get-ChildItem *.mp4 -ErrorAction SilentlyContinue | ForEach-Object Name
  yt-dlp --download-archive archivo.txt --dateafter now-2days --break-on-reject --playlist-end 5 `
    -f "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720]" --merge-output-format mp4 `
    -o "%(upload_date)s_%(id)s.%(ext)s" "https://www.youtube.com/channel/UCMgx8Z7DmuurzslRjYgVqrw/videos" 2>&1 | Out-File -Append log.txt
  foreach ($f in (Get-ChildItem *.mp4 | Where-Object { $antes -notcontains $_.Name })) { Subir "fuentes-nuevas" $f.FullName }
  Get-ChildItem *.mp4 | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-7) } | Remove-Item
}
