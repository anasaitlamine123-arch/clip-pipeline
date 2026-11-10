# Word-level transcript of a long video with whisper.cpp, split in 4 chunks that run in parallel (16-thread PC: about 4x faster).
# Usage: powershell -File asr_parallel.ps1 -Video D:\...\source.mp4 -OutDir D:\...\_work\asr -Seconds 700
# Output: OutDir\c0.json .. c3.json (offsets in ms from each chunk start; chunk i starts at i * ChunkLen seconds), OutDir\_DONE.txt
# Merge: absolute time = i * ChunkLen + offsets.from / 1000. See references/lessons.md for the merge snippet.
param(
  [Parameter(Mandatory = $true)][string]$Video,
  [Parameter(Mandatory = $true)][string]$OutDir,
  [Parameter(Mandatory = $true)][double]$Seconds,
  [string]$Lang = 'en'
)
$ff = (Get-Command ffmpeg).Source
$wcli = 'D:\CLAUDE_SETUP\skills\short-editing\.runtime\whisper\Release\whisper-cli.exe'
$model = 'C:\Users\Anas Ait Lamine\AppData\Local\whisper-cpp\ggml-large-v3-turbo-q5_0.bin'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
& $ff -y -hide_banner -loglevel error -i $Video -vn -ac 1 -ar 16000 "$OutDir\full.wav"
$len = [math]::Ceiling($Seconds / 4)
$procs = foreach ($i in 0..3) {
  & $ff -y -hide_banner -loglevel error -ss ($i * $len) -t $len -i "$OutDir\full.wav" "$OutDir\c$i.wav"
  Start-Process -FilePath $wcli -ArgumentList '-m', ('"' + $model + '"'), '-f', ('"' + "$OutDir\c$i.wav" + '"'), '-l', $Lang, '-ojf', '-ml', '1', '-sow', '-t', '4', '-of', ('"' + "$OutDir\c$i" + '"') -WindowStyle Hidden -PassThru
}
$procs | Wait-Process
"done, chunk length $len s" | Out-File "$OutDir\_DONE.txt"
