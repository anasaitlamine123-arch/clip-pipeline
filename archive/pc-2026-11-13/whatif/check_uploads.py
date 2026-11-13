import json, sys
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
H = Path.home() / ".youtube-studio-publisher"
creds = Credentials.from_authorized_user_file(str(H / "token.json"), ["https://www.googleapis.com/auth/youtube"])
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
items = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=6).execute()["items"]
ids = [i["contentDetails"]["videoId"] for i in items]
vs = yt.videos().list(part="snippet,status,processingDetails", id=",".join(ids)).execute()["items"]
for v in vs:
    print(v["id"], "|", v["status"]["privacyStatus"], "| kids:", v["status"].get("selfDeclaredMadeForKids"), "|", v["snippet"]["title"].encode("ascii", "replace").decode()[:70], "|", v["processingDetails"].get("processingStatus"))
