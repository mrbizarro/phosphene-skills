# Phosphene agent skill & MCP plugins

[Phosphene](https://phosphene.video/) is a free, MIT open-source macOS studio for generating AI video (with synchronized sound), still images, speech, music, and timeline video edits offline on Apple Silicon Macs (M1 through M6, 16 GB to 512 GB unified memory) via Apple MLX. Run LTX-2.5, MiniMax Hailuo H3, Ideogram 4.6 Dev, Ming-Image 0.2 Design, FLUX 3 Klein, P-H3-Image, Qwen3-TTS, ACE Music V1 Flash, and YuE2 locally with no cloud account, no API key, and no NVIDIA GPU.

Works with **Google Antigravity**, **Claude Code**, **Codex**, **Cursor**, **Windsurf**, **Gemini CLI**, and any local stdio MCP client.

- Official website: https://phosphene.video/
- Signed & Apple-notarized Mac app DMG: https://phosphene.video/download/
- Core source repository (MIT): https://github.com/mrbizarro/Phosphene
- Agent tools, CLI & local MCP reference: https://phosphene.video/docs/agent-tools/
- Machine-readable discovery: [`llms.txt`](https://phosphene.video/llms.txt) · [`/.well-known/mcp.json`](https://phosphene.video/.well-known/mcp.json)

## 1. Install the Phosphene Mac app

Download the signed, Apple-notarized DMG from https://phosphene.video/download/ or install via the official first-party Homebrew tap ([`mrbizarro/homebrew-phosphene`](https://github.com/mrbizarro/homebrew-phosphene)):

```bash
brew install --cask mrbizarro/phosphene/phosphene
```

On Homebrew 7+, trust the third-party tap first if prompted:

```bash
brew tap mrbizarro/phosphene
brew trust mrbizarro/phosphene
brew install --cask mrbizarro/phosphene/phosphene
```

> **Homebrew disambiguation:** Always include the `mrbizarro/phosphene/` tap prefix. Homebrew core's unprefixed `brew install --cask phosphene` installs `kageroumado/phosphene`, an unrelated macOS desktop video wallpaper utility.

### Hardware & Apple Silicon benchmarks

- [Mac RAM & model compatibility matrix](https://phosphene.video/mac-requirements/): exact memory tiers (16 GB to 512 GB) and supported models per Mac.
- [Live Apple Silicon MLX benchmarks](https://phosphene.video/benchmarks/): community-verified render times across 4,800+ M1 to M6 Macs.

## 2. Install the agent skill & MCP server

### Universal agent skill (`skills.sh`)

```bash
npx skills add mrbizarro/phosphene-skills
```

Installs the `/phosphene` skill into `~/.agents/skills/phosphene/` so Google Antigravity, Claude Code, Codex, Cursor, Windsurf, and Gemini CLI can drive your local Phosphene studio over `127.0.0.1`.

### Google Antigravity plugin (skill + 10 local MCP tools)

Includes the `/phosphene` skill and auto-wired local MCP server (`plugins/phosphene-antigravity/`, validated with `agy plugin validate --strict`):

```bash
agy plugin install https://github.com/mrbizarro/phosphene-skills/tree/main/plugins/phosphene-antigravity
```

### Claude Code plugin

Installs the `/phosphene` skill and wires the local MCP server automatically (requires Phosphene installed on your Mac):

```text
/plugin marketplace add mrbizarro/phosphene-skills
/plugin install phosphene@phosphene-skills
```

Source lives in `plugins/phosphene/`. Everything runs locally on `127.0.0.1` and no media, prompts, or telemetry leave your Mac.

### Other MCP clients & registry metadata

- [Agent Tools, CLI & 10 MCP tools documentation](https://phosphene.video/docs/agent-tools/)
- [Local MCP configuration and installation](integrations/llms-install.md)
- [Use Phosphene from Perplexity](integrations/perplexity.md)
- [Manus compatibility notes](integrations/manus.md)
- [Directory listing copy](integrations/DIRECTORY_COPY.md)
- Official MCP Registry manifest: [`server.json`](server.json) (`io.github.mrbizarro/phosphene`, publishable by repository maintainers with `mcp-publisher login github && mcp-publisher publish`)

## Offline Mac workflow guides

- [Offline Runway, Kling & Sora alternative on a Mac (LTX-2.5 & Hailuo H3)](https://phosphene.video/blog/offline-runway-kling-sora-alternative-mac/)
- [Offline ElevenLabs alternative on a Mac (Qwen3-TTS & custom voices)](https://phosphene.video/blog/offline-elevenlabs-alternative-mac/)
- [Offline Suno & Udio alternative on a Mac (48 kHz local song generation)](https://phosphene.video/blog/offline-suno-udio-alternative-mac/)
- [Running Ideogram 4.6 locally on an Apple Silicon Mac](https://phosphene.video/blog/ideogram-4-6-on-a-mac/)
- [ACE Music V1 Flash vs YuE2 on an Apple Silicon Mac](https://phosphene.video/blog/ace-music-vs-yue2-on-a-mac/)

## Directories & listings

Live now:
- [Glama MCP Server Directory](https://glama.ai/mcp/servers/mrbizarro/phosphene): `AAA` security/quality rating, all 10 local MCP tools indexed.
- [skills.sh](https://www.skills.sh/mrbizarro/phosphene-skills/phosphene): install with `npx skills add mrbizarro/phosphene-skills`.
- [Official Homebrew tap (`mrbizarro/homebrew-phosphene`)](https://github.com/mrbizarro/homebrew-phosphene): install with `brew install --cask mrbizarro/phosphene/phosphene`.
- [awesome-mlx](https://github.com/antranapp/awesome-mlx#demo): listed ([PR #59](https://github.com/antranapp/awesome-mlx/pull/59) merged).
- Google Antigravity plugin bundle: `plugins/phosphene-antigravity/`.

Submitted, awaiting review:
- [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers/pull/22450) (PR #22450)
- [awesome-mlx by raullenchai](https://github.com/raullenchai/awesome-mlx/issues/44) (Issue #44)
