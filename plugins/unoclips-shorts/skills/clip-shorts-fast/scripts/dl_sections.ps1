# Downloads full-quality (up to 4K) SECTIONS of a YouTube video for the moments you picked, one file per Short.
# Usage: powershell -File dl_sections.ps1 -Url https://www.youtube.com/watch?v=... -OutDir D:\...\project -Sections "A=374-408","B=496.5-521"
# Output: OutDir\src_A.mp4, src_B.mp4 ... (exact cut thanks to --force-keyframes-at-cuts; re-encodes, about 0.17x real time at 4K).
# IMPORTANT: the audio of these section files came out TRUNCATED in the first project. Never use it: take the voice from the
# full 1080p source.mp4 (audio_src in the config) and use the sections only for the picture.
param(
  [Parameter(Mandatory = $true)][string]$Url,
  [Parameter(Mandatory = $true)][string]$OutDir,
  [Parameter(Mandatory = $true)][string[]]$Sections
)
$env:PYTHONPATH = 'D:\CLAUDE_SETUP\tools\pylibs'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
foreach ($s in $Sections) {
  $name, $range = $s.Split('=')
  python -m yt_dlp -f 'bv*[height<=2160]+ba/b' --merge-output-format mp4 --download-sections ('*' + $range) --force-keyframes-at-cuts -o "$OutDir\src_$name.%(ext)s" $Url
}
