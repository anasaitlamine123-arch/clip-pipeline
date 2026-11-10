"""Contact sheet per clip: 12 evenly spaced frames, 4x3 grid, in D:\\CLAUDE_SETUP\\ANALYSE\\sheets."""
import json
import os
import subprocess

FF = r'C:\Users\Anas Ait Lamine\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe'
BASE = r'D:\CLAUDE_SETUP\ANALYSE'

rows = json.load(open(os.path.join(BASE, 'stats.json'), encoding='utf-8'))
for r in rows:
    step = r['duration'] / 12
    src = os.path.join(BASE, 'clips', r['id'] + '.mp4')
    out = os.path.join(BASE, 'sheets', r['id'] + '.jpg')
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', src,
                    '-vf', f'fps=1/{step:.3f},scale=320:-2,tile=4x3', '-frames:v', '1', out])
print('ok', len(rows))
