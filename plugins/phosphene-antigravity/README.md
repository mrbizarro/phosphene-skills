# Phosphene for Antigravity

Make AI video (with synchronized sound), images, speech, music, and video edits completely offline on your Apple Silicon Mac, right from Google Antigravity.

Phosphene is free, open source (MIT), and runs natively on Apple Silicon via MLX: [phosphene.video](https://phosphene.video/)

## What you need

- An Apple Silicon Mac (M1–M6, 8 GB to 512 GB unified memory: 8 GB Free runs LTX-2.5 3s video & Ideogram 4.6 Dev; 16 GB+ unlocks 15s video, lip-sync, Hailuo H3, speech & songs; 36–512 GB Pro/Max/Ultra recommended for fastest renders).
- [Phosphene](https://phosphene.video/download/) installed and open (Mac app or Pinokio).
- Python 3 (built into macOS).

The plugin automatically discovers your local Phosphene installation (`~/Library/Application Support/Phosphene` for the Mac app, or `~/pinokio/api/*phosphene*` for Pinokio) and connects over `127.0.0.1`. Set `PHOSPHENE_AGENTS_DIR` to override the location.

## What's included

- **`/phosphene` skill** — teaches Antigravity how to write effective video/image prompts, check hardware compatibility, queue renders, wait for completion, and copy output files into your project.
- **Local MCP server (`phosphene`)** — exposes `phosphene_status`, `phosphene_make_video`, `phosphene_make_image`, `phosphene_make_speech`, `phosphene_make_music`, `phosphene_open_cut`, `phosphene_list_jobs`, `phosphene_wait`, `phosphene_fetch`, and `phosphene_stop`.

## Privacy

Everything runs locally on your Mac. This plugin talks only to your local Phosphene instance on `127.0.0.1` — no cloud uploads, no API keys, no analytics, and no external server.

- Privacy policy: https://phosphene.video/privacy/
- Support: https://phosphene.video/contact/
- License: MIT
