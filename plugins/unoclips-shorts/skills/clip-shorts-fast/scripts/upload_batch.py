"""Uploads the Shorts listed in upload_meta.json with the official YouTube Data API (youtube-uploader on the key).
Private by default. Usage: python upload_batch.py [--privacy private|unlisted|public] [SHORT_01 ...]"""
import json
import os
import sys

UPLOADER = r'D:\CLAUDE_SETUP\youtube-uploader'
sys.path.insert(0, UPLOADER)
from googleapiclient.errors import HttpError  # noqa: E402
from googleapiclient.http import MediaFileUpload  # noqa: E402
import upload  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    privacy = 'private'
    args = sys.argv[1:]
    if '--privacy' in args:
        i = args.index('--privacy')
        privacy = args[i + 1]
        args = args[:i] + args[i + 2:]
    meta = json.load(open(os.path.join(ROOT, 'upload_meta.json'), encoding='utf-8'))
    youtube = upload.get_service()
    for m in meta:
        name = os.path.splitext(os.path.basename(m['file']))[0]
        if args and name not in args:
            continue
        path = os.path.join(ROOT, m['file'])
        body = {
            'snippet': {'title': m['title'][:100], 'description': m['description'],
                        'tags': [t.strip() for t in m['tags'].split(',') if t.strip()], 'categoryId': '24'},
            'status': {'privacyStatus': privacy, 'selfDeclaredMadeForKids': False},
        }
        media = MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True, mimetype='video/*')
        req = youtube.videos().insert(part='snippet,status', body=body, media_body=media)
        resp = None
        try:
            while resp is None:
                status, resp = req.next_chunk()
        except HttpError as e:
            sys.exit(f'{name}: upload failed: {e}')
        print(f"{name}: uploaded, id {resp['id']} ({privacy}) https://youtu.be/{resp['id']}", flush=True)


if __name__ == '__main__':
    main()
