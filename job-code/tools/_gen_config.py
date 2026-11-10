ex = open(r'C:\Users\Anas Ait Lamine\.claude\skills\clip-shorts-fast\scripts\shorts_config.example.py', encoding='utf-8-sig').read()
head = ex.split('# 9:16 window of the 16:9 frame')[0]
head = head.split('"""', 2)[2]  # drop the example docstring
head = '"""Edit decisions for three Shorts cut from the IShowSpeed x Kai Cenat "Tower of Hell" Roblox stream (2 h 07 m).\n' \
       'Times are ABSOLUTE seconds in the source. Video: source.f399.mp4 (1080p, only valid up to about 1 h 52); audio: source.f251.webm.\n' \
       "Layout 'stack': game on top, Speed's webcam below, Kai's webcam as a small inset (see render_shorts_fast.py).\n" \
       '"""' + head
a = "audio_src=os.path.join(ROOT, 'source.mp4'),  # the 4K section downloads came with truncated audio: use the full 1080p file for sound"
assert a in head
head = head.replace(a, "audio_src=os.path.join(ROOT, 'source.f251.webm'),")
b = "zoom=zoom, cap_style=cap_style,\n    )"
assert b in head
head = head.replace(b, "zoom=zoom, cap_style=cap_style,\n        layout='stack', stack=STACK, cap_cy=1050,\n    )")
body = open(r'D:\CLAUDE_SETUP\CLIPS\speed_kai_tower_of_hell\tools\_config_body.py', encoding='utf-8').read()
open(r'D:\CLAUDE_SETUP\CLIPS\speed_kai_tower_of_hell\tools\shorts_config.py', 'w', encoding='utf-8').write(head + body)
print('written')
