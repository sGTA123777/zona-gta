# Baja los videos largos nuevos de Foltyn (ultimos 2 dias) en 720p y los sube al release "fuentes-nuevas" del repo.
$dir = "$env:USERPROFILE\Videos\Foltyn"; Set-Location $dir
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
$antes = Get-ChildItem *.mp4 -ErrorAction SilentlyContinue | ForEach-Object Name
yt-dlp -U 2>$null | Out-Null
yt-dlp --download-archive archivo.txt --dateafter now-2days --break-on-reject --playlist-end 5 `
  -f "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720]" --merge-output-format mp4 `
  -o "%(upload_date)s_%(id)s.%(ext)s" "https://www.youtube.com/channel/UCMgx8Z7DmuurzslRjYgVqrw/videos" 2>&1 | Out-File -Append log.txt
$nuevos = Get-ChildItem *.mp4 | Where-Object { $antes -notcontains $_.Name }
foreach ($f in $nuevos) {
  gh release create fuentes-nuevas -R sGTA123777/zona-gta --title fuentes-nuevas --notes "videos nuevos de Foltyn" 2>$null
  gh release upload fuentes-nuevas $f.FullName -R sGTA123777/zona-gta --clobber 2>&1 | Out-File -Append log.txt
}
# borra videos de mas de 7 dias para no llenar el disco
Get-ChildItem *.mp4 | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-7) } | Remove-Item
