---
name: phosphene
description: Make AI video (with sound), images, speech, music, and video edits locally on Apple Silicon Macs (8 GB to 512 GB unified memory) with Phosphene (free, open source). Use when the user wants to generate text-to-video or image-to-video (LTX-2.5, Hailuo H3), still images (Ideogram 4.6 Dev, Ming-Image 0.2 Design, FLUX 3 Klein, P-H3-Image), spoken lines, songs, or check, wait for, and fetch Phosphene renders offline on their own Mac.
---

# Phosphene: local AI video, pictures, speech and music on a Mac

Phosphene is a free, open-source studio that runs AI video, image, speech and music models offline on Apple Silicon Macs. Nothing is uploaded. It runs as a native Mac app or inside Pinokio, and both expose the same local HTTP API, zero-dependency CLI, and MCP server for coding agents (Antigravity, Claude Code, Codex, Cursor, Gemini CLI).

Home: https://phosphene.video/?utm_source=skills&utm_medium=agent

## Before you start

- Phosphene must be installed and open on the user's Mac (the Phosphene Mac app, or Phosphene started in Pinokio). If it is not running, tell the user to open Phosphene; do not try to install models yourself.
- Renders take minutes, not seconds. Queue a job, then wait for it.
- Some models have their own licence (for example Hailuo H3). If the studio answers HTTP 451, ask the user to accept the licence once inside Phosphene. Never accept it for them.

## Resolution (Mac app & Pinokio)

If the Phosphene MCP tools (`phosphene_*`) are already available in your toolset, call them directly — no shell setup is needed.

Otherwise, resolve `phosphene_cli.py` in this order (do not hardcode port `8198` — the Mac app uses a dynamic port in `8930–8999`, and every running studio registers itself in `~/.phosphene/servers/*.json`):

1. `$PHOSPHENE_AGENTS_DIR/phosphene_cli.py` (if set)
2. `~/Library/Application Support/Phosphene/app/current/agents/phosphene_cli.py` (Mac app — or newest `~/Library/Application Support/Phosphene/app/v*/agents/phosphene_cli.py`)
3. `~/pinokio/api/phosphene*/agents/phosphene_cli.py` (Pinokio)

One-line check from shell:

```bash
PHOSPHENE_CLI=$(python3 -c 'import glob,os; h=os.path.expanduser("~"); c=([os.path.expanduser(os.environ["PHOSPHENE_AGENTS_DIR"])] if os.environ.get("PHOSPHENE_AGENTS_DIR") else [])+[os.path.join(h,"Library/Application Support/Phosphene/app/current/agents")]+sorted(glob.glob(os.path.join(h,"Library/Application Support/Phosphene/app/v*/agents")),reverse=True)+sorted(glob.glob(os.path.join(h,"pinokio/api/*phosphene*/agents"))); p=next((os.path.join(d,"phosphene_cli.py") for d in c if os.path.isfile(os.path.join(d,"phosphene_cli.py"))),""); print(p)')
python3 "$PHOSPHENE_CLI" status --json
```

Set `PHOSPHENE_URL` only if multiple studios are running and you want to force one.

## MCP tools

When connected via MCP (built into the Phosphene plugin, or via `python3 "$PHOSPHENE_CLI" mcp-config`), these tools are available:

- `phosphene_status` — check whether Phosphene is running, Free or Pro, installed engines, and limits
- `phosphene_make_video` — queue a text-to-video or image-to-video clip with synchronized sound (`ltx` or `h3`)
- `phosphene_make_image` — queue still images using the active image engine (Ideogram 4.6 Dev, Ming-Image 0.2 Design, FLUX 3 Klein, P-H3-Image)
- `phosphene_make_speech` — text to speech (WAV)
- `phosphene_make_music` — song with lyrics or instrumental
- `phosphene_open_cut` — hand a finished multi-clip edit (cut spec JSON) to Phosphene's Editor
- `phosphene_list_jobs` — inspect running, queued, and recent jobs
- `phosphene_wait` — block up to `timeout_sec` (default 1500) until a render completes; safe to call again if still running
- `phosphene_fetch` — copy finished output files into the user's project directory
- `phosphene_stop` — stop the render in progress

## CLI

Using `phosphene` as shorthand for `python3 "$PHOSPHENE_CLI"` (Python 3.9+ stdlib only):

```bash
phosphene status --json
phosphene servers --json
phosphene video "A night ferry crosses a dark harbour in light rain. Sound: rain on the deck, a low horn." --seconds 5 --out ./clips --wait
phosphene video "..." --image still.png --seconds 5 --wait              # picture to video
phosphene video "..." --engine h3 --quality draft --seconds 10 --wait   # Hailuo H3
phosphene image "a travel poster of a red tram, the words NIGHT LINE at the top" --n 2 --aspect 3:4 --out ./stills --wait
phosphene speech "Welcome aboard the night ferry." --out ./audio --wait
phosphene music --style "warm analog synth ambient" --out ./music --wait
phosphene jobs --json
phosphene wait JOB_ID --out ./clips
phosphene fetch JOB_ID --out ./clips
phosphene open-cut cut.json
phosphene stop
```

Add `--json` for machine-readable output. Exit codes: `0` ok, `1` studio refused or job failed (reason printed), `2` bad arguments, `3` Phosphene is not running.

## Writing good prompts

- Describe the shot and the sound together: what we see, how the camera moves, then `Sound: ...`. Video models here generate synchronized audio with the picture.
- Keep each clip to one clear visual idea (5–10 seconds per render; chain clips or use `open-cut` for longer films).
- For images with text, put exact words in quotes — Ideogram 4.6 Dev, Ming-Image 0.2 Design, and P-H3-Image render quoted typography cleanly.

## Hardware & capabilities

Everything runs locally on Apple Silicon unified memory (8 GB to 512 GB): 8 GB Macs run Free offline LTX-2.5 video (640×384 up to 3 s) and Ideogram 4.6 Dev (1024×1024); 16 GB+ unlocks longer LTX-2.5 clips (up to 15 s) & lip-sync (15 s), songs, speech, and Hailuo H3; character training starts from 24 GB; fastest render times on 36–512 GB Pro/Max/Ultra Macs (live 5,000-Mac benchmarks: https://phosphene.video/benchmarks/). Always run `phosphene status` first to see what this Mac supports. Free covers every feature on 8 GB and core workflows on 16 GB+; optional Pro adds faster render modes (from 16 GB) and iPhone Remote.
