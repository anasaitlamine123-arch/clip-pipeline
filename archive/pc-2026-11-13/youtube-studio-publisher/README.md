# YouTube Studio Publisher (private local MCP plugin)

A real local MCP plugin for uploading YouTube videos and Shorts from your PC using **Google OAuth + YouTube Data API v3**. It does NOT bypass YouTube quotas, does NOT deploy a cloud server, and does NOT directly upload from ChatGPT web.

## Features

- `setup_instructions`: setup checklist without changing anything
- `connect_youtube`: sign in through Google's OAuth consent page; tokens are stored only on your computer
- `my_channel`: check which channel is connected
- `preview_upload`: validate a local video and draft metadata without uploading
- `upload_video`: resumable upload; exact channel and confirmation required; defaults to private
- `recent_uploads`: see recent videos and visibility
- `check_video`: check upload and processing status
- `update_video`: update metadata or visibility of a channel-owned video with explicit approval

## Windows installation

1. Install Python 3.11+ (with `python` on PATH) if not already installed.
2. Extract the ZIP to a folder (for example `C:\\YouTubeStudioPublisher`).
3. Open PowerShell in the extracted plugin folder and run:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. In [Google Cloud Console](https://console.cloud.google.com/), create/select a project, enable **YouTube Data API v3**, configure the **OAuth consent screen** and create an **OAuth client ID** of type **Desktop app**.
5. Download the Desktop client JSON, create `%USERPROFILE%\\.youtube-studio-publisher\\` and save the downloaded file as `client_secret.json` in that folder. Never paste this JSON or tokens into a chat. If the consent screen is in testing mode, add your own Google email as a test user. This setup requires access to a Google Cloud project.
6. In your local MCP-capable client (e.g. Codex desktop), register the stdio server. For Codex, a typical command is:

   ```powershell
   codex mcp add youtube-studio-publisher -- python "C:\\YouTubeStudioPublisher\\youtube-studio-publisher\\server\\main.py"
   ```

   Change the path to the actual extracted `server/main.py`; this command is illustrative. The included `mcp.json` provides the portable plugin config for clients that support plugin manifests and `${PLUGIN_ROOT}`.
7. Restart/reload your MCP client. Call `setup_instructions`, `connect_youtube`, `my_channel`, then `preview_upload`. Google asks you to authorize the app in a browser.
8. Only after reviewing the video and channel, ask your client to call `upload_video` with `confirm=True`.

## Security and limits

- Client JSON and OAuth token stay outside this archive, in the local user's home directory. Do not commit or share them.
- All uploads/updates require explicit confirmation AND matching channel ID.
- YouTube's API uses quotas and may impose per-channel limits. There is **no guaranteed unlimited posting**.
- Shorts recognition depends on YouTube's current criteria, file format and duration, not a special API parameter.
- Google may restrict unverified OAuth apps or require verification/audit for broad use; use official YouTube API guidance. Playback visibility is determined by YouTube after upload.
- MP4 1080×1920 is sufficient for many Shorts; this plugin does not create or edit videos.

Official docs: https://developers.google.com/youtube/data/reference/rest/v3/videos/insert and https://developers.google.com/youtube/data/guides/auth/installed-apps
