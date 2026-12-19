# Final Cut Pro, DaVinci Resolve & Blender Timeline Helper (`phosphene-to-fcpxml.py`)

`phosphene-to-fcpxml.py` is a zero-dependency, MIT-licensed Python 3.9+ CLI helper that turns local [Phosphene](https://phosphene.video/) renders into a standards-compliant **FCPXML 1.11 (`<!DOCTYPE fcpxml>`)** multitrack timeline for **Final Cut Pro (10.6+ / 11)** and **DaVinci Resolve (18 / 19 / 20)**.

Everything runs offline on macOS using local `file://` media references—no transcoding, no cloud uploads, and no third-party Python packages.

## Supported Phosphene assets & timeline mapping

| Flag | Local Phosphene output | FCPXML 1.11 placement & role |
| :--- | :--- | :--- |
| `--video` | **LTX-2.5** or **MiniMax Hailuo H3** `.mp4` / `.mov` clips (including Blender playblast-to-video Remake renders) | Primary storyline (`<spine>` `<asset-clip>`) |
| `--overlay` | **Ming-Image 0.2 Design** native transparent RGBA `.png` graphics or **Ideogram 4.6 Dev** title cards | Connected upper lane (`<video lane="1">`) |
| `--music` | **ACE Music V1 Flash** or **YuE2** `48 kHz` stereo `.wav` score | Connected lower lane (`<audio lane="-1" role="music">`) |
| `--voice` | **Qwen3-TTS** `24 kHz` spoken `.wav` dialogue / narration lines | Connected lower lane (`<audio lane="-2" role="dialogue">`) |
| `--srt` | Local Whisper `.srt` or `.vtt` subtitle files | iTT closed captions (`<caption role="itt?captionFormat=ITT.en">`), editable Basic Titles (`--srt-mode titles`), or timeline markers (`--srt-mode markers`) |

Media durations, pixel dimensions, channel counts, and sample rates are inspected automatically via `ffprobe`, with built-in Python `wave`/PNG header parsing and macOS `afinfo` / `sips` / `mdls` fallbacks when `ffprobe` is not installed.

## Quick start

```bash
python3 integrations/video-editors/phosphene-to-fcpxml.py \
  --video clip1.mp4 clip2.mp4 \
  --overlay title_rgba.png \
  --music score_48khz.wav \
  --voice line.wav \
  --srt captions.srt \
  --fps 24 \
  --name "Phosphene Cut" \
  -o project.fcpxml
```

### Importing into Final Cut Pro, DaVinci Resolve, and Blender

- **Final Cut Pro (10.6+ / 11):** choose **File -> Import -> XML...** and select `project.fcpxml`, or append `--open-fcp` to launch it directly from Terminal.
- **DaVinci Resolve (18 / 19 / 20 Free or Studio):** choose **File -> Import -> Timeline...** and select `project.fcpxml` (or append `--open-resolve`). If you prefer editable video title tracks over closed-caption tracks in Resolve, pass `--srt-mode titles`.
- **Blender 3D playblast round-trip:** render a quick Workbench or EEVEE viewport playblast `.mp4` from Blender, restyle it locally in Phosphene **Video -> Remake** (while preserving camera motion and framing), then run `phosphene-to-fcpxml.py` to assemble your finished shots, RGBA overlays, `48 kHz` score, and dialogue into Final Cut Pro or DaVinci Resolve.

Full workflow guide with Apple Silicon unified memory tables (`8 GB` to `128 GB+`):
https://phosphene.video/blog/final-cut-pro-davinci-resolve-blender-ai-workflow-mac/

## Run unit tests

```bash
python3 -m unittest integrations/video-editors/test_fcpxml.py
```
