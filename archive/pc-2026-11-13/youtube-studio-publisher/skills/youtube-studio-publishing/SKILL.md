---
name: youtube-studio-publishing
description: Use when the user wants to prepare, upload, update, or check YouTube videos or Shorts on their own channel through this local YouTube Studio MCP plugin.
---

# YouTube Studio publishing workflow

This plugin uses a local Python MCP server and Google's **official YouTube Data API v3**, not browser automation or Metricool. It is not a standalone hosted ChatGPT web upload service. Do not claim it is directly available in ChatGPT web unless a reachable server with OAuth has actually been configured and tested.

1. Call `setup_instructions`, then `connect_youtube` if needed. Google OAuth and `client_secret.json` must be configured locally by the user; do not request secrets or tokens in messages.
2. Call `my_channel` and show the exact returned channel title and ID for verification. Never guess the target channel.
3. Call `preview_upload` with the actual local video path and metadata. Show the title, description, tags, media size, privacy and selected channel. Shorts are determined by YouTube from the actual video format and duration; this tool does not force Short classification.
4. Upload only when the user has approved the exact video file, visibility and channel in the current task. Pass `confirm=true` with `expected_channel_id` from step 2. Default privacy **private**. Never claim an upload happened until the API returns `video_id`.
5. Check `check_video` and report real privacy and processing status. A `public` request is not proof of public playback until processing succeeds. On a late upload error, inspect `recent_uploads` before retrying to avoid duplicates.
6. Updating titles/description/privacy also requires fresh approval and `confirm=true` via `update_video`; do not silently change videos.

For a batch, review every video and only upload each explicitly approved file once. Never circumvent Google quotas, other services' limits, or account verification. Google Cloud's YouTube Data API project has daily usage quotas; uploading may not be unlimited. Never include a user's API credentials or tokens in output, logs or project archives. All local videos remain on the owner's machine until an authorized upload begins.
