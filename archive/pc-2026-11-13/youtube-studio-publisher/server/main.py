"""Local MCP YouTube Studio publisher; requires Google OAuth set up by the user.

Never prints credentials to stdout. MCP uses stdout for JSON-RPC.
"""
import json
import os
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from helpers import validate_video, validate_metadata, require_confirmation

mcp = FastMCP("YouTube Studio Publisher")
HOME = Path.home() / ".youtube-studio-publisher"
CLIENT_JSON = Path(os.environ.get("YOUTUBE_OAUTH_CLIENT_JSON", str(HOME / "client_secret.json"))).expanduser()
TOKEN_JSON = HOME / "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube"]


def _error(exc):
    return {"ok": False, "error": str(exc)}


def _write_token(credentials):
    HOME.mkdir(parents=True, exist_ok=True)
    TOKEN_JSON.write_text(credentials.to_json(), encoding="utf-8")
    if os.name != "nt":
        os.chmod(TOKEN_JSON, 0o600)


def _get_credentials():
    if not TOKEN_JSON.is_file():
        raise ValueError("Not connected. Create a Desktop OAuth client in Google Cloud, place its JSON at ~/.youtube-studio-publisher/client_secret.json, and call connect_youtube.")
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    creds = Credentials.from_authorized_user_file(str(TOKEN_JSON), SCOPES)
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            _write_token(creds)
        else:
            raise ValueError("Authorization expired. Run connect_youtube to authorize again.")
    return creds


def _service():
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=_get_credentials(), cache_discovery=False)


def _channel(service):
    data = service.channels().list(part="snippet,contentDetails", mine=True).execute()
    entries = data.get("items", [])
    if not entries:
        raise ValueError("No authorized YouTube channel found. Check the Google account/channel selected during authorization.")
    item = entries[0]
    return {"id": item["id"], "title": item.get("snippet", {}).get("title", ""),
            "uploads_playlist": item.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads", "")}


@mcp.tool()
def setup_instructions() -> dict:
    """Get required setup steps, OAuth credential location and YouTube API quota warning (no upload)."""
    return {"ok": True, "mode": "local MCP only", "oauth_config_path": str(CLIENT_JSON),
            "connected": TOKEN_JSON.is_file(),
            "steps": ["Enable YouTube Data API v3 in a Google Cloud project.",
                      "Configure OAuth consent screen and create a Desktop app OAuth client.",
                      "Download JSON locally and save it as the OAuth config path above; do not paste it into chat.",
                      "Install requirements.txt and invoke connect_youtube in a supported local MCP client.",
                      "Call my_channel before uploading, and explicitly confirm exact video and visibility."],
            "limits": "Google and YouTube quotas apply; not unlimited. YouTube classifies Shorts based on the file, not an API short flag."}


@mcp.tool()
def connect_youtube() -> dict:
    """Start official Google OAuth in the local computer's browser; credentials remain local and private."""
    if not CLIENT_JSON.is_file():
        return {"ok": False, "error": f"Missing Desktop OAuth config at {CLIENT_JSON}. Follow setup_instructions."}
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_JSON), SCOPES)
        credentials = flow.run_local_server(port=0, open_browser=True, authorization_prompt_message="Authorize your own YouTube channel in the browser: {url}", success_message="YouTube authorized. You may close this tab.", prompt="consent")
        _write_token(credentials)
        channel = _channel(_service())
        return {"ok": True, "channel": channel, "token_location": str(TOKEN_JSON)}
    except Exception as e:
        return _error(e)


@mcp.tool()
def my_channel() -> dict:
    """Read the channel currently authorized for uploads; use its ID to prevent publishing to the wrong channel."""
    try:
        return {"ok": True, "channel": _channel(_service())}
    except Exception as e:
        return _error(e)


@mcp.tool()
def preview_upload(video_path: str, title: str, description: str = "", privacy: str = "private", tags: list[str] | None = None) -> dict:
    """Inspect a local MP4/MOV/WebM and proposed YouTube metadata without uploading anything."""
    try:
        return {"ok": True, "video": validate_video(video_path), "metadata": validate_metadata(title, description, privacy, tags),
                "notice": "This is a local preview only. YouTube does not guarantee Shorts classification or upscaling quality."}
    except Exception as e:
        return _error(e)


@mcp.tool()
def upload_video(video_path: str, title: str, description: str, expected_channel_id: str, privacy: str = "private",
                 tags: list[str] | None = None, category_id: str = "24", made_for_kids: bool = False,
                 contains_synthetic_media: bool = False, confirm: bool = False) -> dict:
    """Upload an actual LOCAL video through YouTube's official resumable API. Requires user approval and exact channel check. Defaults PRIVATE."""
    try:
        video = validate_video(video_path)
        metadata = validate_metadata(title, description, privacy, tags)
        service = _service()
        channel = _channel(service)
        require_confirmation(confirm, expected_channel_id, channel["id"], "Video upload")
        if not str(category_id).isdigit():
            raise ValueError("category_id must be a YouTube category ID as digits; 24=Entertainment, 20=Gaming.")
        from googleapiclient.http import MediaFileUpload
        media = MediaFileUpload(video["path"], mimetype=video["mime"], chunksize=8*1024*1024, resumable=True)
        body = {"snippet": {"title": metadata["title"], "description": metadata["description"],
                            "tags": metadata["tags"], "categoryId": str(category_id)},
                "status": {"privacyStatus": metadata["privacy"], "selfDeclaredMadeForKids": made_for_kids,
                           "containsSyntheticMedia": contains_synthetic_media}}
        request = service.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        while response is None:
            _, response = request.next_chunk(num_retries=3)
        vid = response.get("id")
        if not vid:
            raise RuntimeError("API returned success without a video ID. Check YouTube Studio before retrying; duplicate upload is possible.")
        return {"ok": True, "video_id": vid, "url": "https://www.youtube.com/watch?v=" + vid,
                "youtube_studio": "https://studio.youtube.com/", "requested_visibility": metadata["privacy"],
                "channel_id": channel["id"], "note": "Check the video processing/status in YouTube Studio. Public playback may be delayed."}
    except Exception as e:
        return {"ok": False, "error": str(e), "warning": "If an upload failed late, check YouTube Studio before retrying to avoid duplicates."}


@mcp.tool()
def recent_uploads(limit: int = 10) -> dict:
    """List the most recent uploaded videos from the connected channel with their privacy/status where accessible."""
    try:
        limit = max(1, min(int(limit), 50))
        service = _service()
        chan = _channel(service)
        playlist = chan["uploads_playlist"]
        items = service.playlistItems().list(part="contentDetails", playlistId=playlist, maxResults=limit).execute().get("items", [])
        ids = [x["contentDetails"]["videoId"] for x in items]
        if not ids:
            return {"ok": True, "channel": chan, "videos": []}
        data = service.videos().list(part="snippet,status,processingDetails", id=",".join(ids)).execute()
        videos = [{"id": p["id"], "title": p.get("snippet", {}).get("title"),
                   "privacy": p.get("status", {}).get("privacyStatus"),
                   "upload_status": p.get("status", {}).get("uploadStatus"),
                   "processing_status": p.get("processingDetails", {}).get("processingStatus"),
                   "url": "https://www.youtube.com/watch?v=" + p["id"]} for p in data.get("items", [])]
        return {"ok": True, "channel": chan, "videos": videos}
    except Exception as e:
        return _error(e)


@mcp.tool()
def check_video(video_id: str) -> dict:
    """Read the selected video metadata, owner channel, processing and current privacy. Does not mutate anything."""
    try:
        data = _service().videos().list(part="snippet,status,processingDetails", id=video_id).execute().get("items", [])
        if not data:
            return {"ok": False, "error": "Video not found or not accessible to this account."}
        item = data[0]
        return {"ok": True, "video": {"id": item["id"], "title": item.get("snippet", {}).get("title"),
                "description": item.get("snippet", {}).get("description"),
                "channel_id": item.get("snippet", {}).get("channelId"),
                "privacy": item.get("status", {}).get("privacyStatus"),
                "upload_status": item.get("status", {}).get("uploadStatus"),
                "processing_status": item.get("processingDetails", {}).get("processingStatus"),
                "url": "https://www.youtube.com/watch?v=" + video_id}}
    except Exception as e:
        return _error(e)


@mcp.tool()
def update_video(video_id: str, expected_channel_id: str, title: str = "", description: str = "",
                 privacy: str = "", confirm: bool = False) -> dict:
    """Update an existing owned video's title, description or privacy. Omit blank fields to preserve them; requires explicit user confirmation."""
    try:
        service = _service()
        chan = _channel(service)
        require_confirmation(confirm, expected_channel_id, chan["id"], "Video edit")
        found = service.videos().list(part="snippet,status", id=video_id).execute().get("items", [])
        if not found:
            raise ValueError("Video not found")
        v = found[0]
        if v.get("snippet", {}).get("channelId") != chan["id"]:
            raise ValueError("Refusing to edit a video that is not owned by the connected channel.")
        if not (title or description or privacy):
            raise ValueError("Supply at least one field to update.")
        snippet = v["snippet"]
        status = v["status"]
        if title:
            if len(title) > 100:
                raise ValueError("Title must have <=100 characters")
            snippet["title"] = title
        if description:
            if len(description) > 5000:
                raise ValueError("Description must have <=5000 characters")
            snippet["description"] = description
        if privacy:
            if privacy not in ("public", "private", "unlisted"):
                raise ValueError("Invalid privacy")
            status["privacyStatus"] = privacy
        body = {"id": video_id, "snippet": {k: snippet[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage") if k in snippet}}
        if not body["snippet"].get("categoryId"):
            body["snippet"]["categoryId"] = "24"
        body["status"] = {k: status[k] for k in ("privacyStatus", "selfDeclaredMadeForKids", "embeddable", "license", "publicStatsViewable", "containsSyntheticMedia") if k in status}
        edited = service.videos().update(part="snippet,status", body=body).execute()
        return {"ok": True, "video_id": video_id, "title": edited.get("snippet", {}).get("title"),
                "privacy": edited.get("status", {}).get("privacyStatus"), "url": "https://www.youtube.com/watch?v=" + video_id}
    except Exception as e:
        return _error(e)


if __name__ == "__main__":
    mcp.run(transport="stdio")
