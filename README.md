Text-on-GIF renderer for the gif-relay Telegram bot. Runs on GitHub Actions (workflow_dispatch),
burns the caption into the media with ffmpeg and POSTs the mp4 back to the bot's Worker.
Secrets: RENDER_TOKEN (shared with the Worker). No Telegram token lives here.
