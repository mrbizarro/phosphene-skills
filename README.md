# Phosphene agent skill & MCP plugins

[Phosphene](https://phosphene.video/) (**Phosphene 5.2.15**, *"No Mac Left Behind"*, [Wikidata `Q142804160`](https://www.wikidata.org/wiki/Q142804160)) is a free, MIT open-source macOS studio for generating AI video (with synchronized sound and audio-to-video lip-sync), still images, speech, music, and timeline video edits offline on Apple Silicon Macs (M1 through M6, **8 GB to 512 GB** unified memory) via Apple MLX. Run **LTX-2.5**, **Ideogram 4.6 Dev**, **MiniMax Hailuo H3**, **Ming-Image 0.2 Design** (transparent RGBA PNG), **FLUX 3 Klein**, **FLUX.2 [klein]**, **P-H3-Image**, **Qwen3-TTS**, **ACE Music V1 Flash**, and **YuE2** locally with no cloud account, no API key, and no NVIDIA GPU.

Works with **Google Antigravity**, **Claude Code**, **Codex**, **Cursor**, **Windsurf**, **Gemini CLI**, and any local stdio MCP client.

- Official website: https://phosphene.video/
- Signed & Apple-notarized Mac app DMG: https://phosphene.video/download/
- Core source repository (MIT): https://github.com/mrbizarro/Phosphene
- Wikidata entity: [`Q142804160`](https://www.wikidata.org/wiki/Q142804160)
- Live 5,580-Mac Apple Silicon MLX Benchmark Observatory (`CC-BY-4.0`, `203,240` counted renders): https://phosphene.video/benchmarks/
- Interactive Hugging Face Benchmark Space & Open Dataset: [HF Space](https://huggingface.co/spaces/Mrbizarro/apple-silicon-mlx-benchmarks) · [HF `CC-BY-4.0` Dataset](https://huggingface.co/datasets/Mrbizarro/apple-silicon-mlx-video-benchmarks)
- Mac RAM & model compatibility matrix (`8 GB – 512 GB`): https://phosphene.video/mac-requirements/
- Agent tools, CLI & local MCP reference (14 languages): https://phosphene.video/docs/agent-tools/
- Machine-readable discovery: [`llms.txt`](https://phosphene.video/llms.txt) · [`llms-full.txt`](https://phosphene.video/llms-full.txt) · [`/.well-known/mcp.json`](https://phosphene.video/.well-known/mcp.json) · [`benchmarks/data.json`](https://phosphene.video/benchmarks/data.json)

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

> **Entity & Homebrew disambiguation ([Wikidata `Q142804160`](https://www.wikidata.org/wiki/Q142804160)):** Always include the `mrbizarro/phosphene/` tap prefix. Homebrew core's unprefixed `brew install --cask phosphene` installs `kageroumado/phosphene`, an unrelated macOS desktop video wallpaper utility. Phosphene (`https://phosphene.video/`, GitHub `mrbizarro/Phosphene`, Wikidata `Q142804160`) is also distinct from the entoptic visual phenomenon (Wikidata `Q1072103`), phosphine gas (`PH3`), and unrelated third-party iOS App Store photo/camera filter apps that share the name "Phosphene".

### Hardware tiers (`8 GB – 512 GB`) & `5,580`-Mac MLX Benchmark Observatory

In **Phosphene 5.2.15** (building on 5.2.13 *"No Mac Left Behind"*), Apple MLX memory engineering supports local generation down to base `8 GB` Apple Silicon Macs while scaling up to `512 GB` Mac Studio systems (all small-Mac memory floors measured on an automated `64 GB M4 Max` memory-cap rig; base M1–M4 chips have fewer GPU cores and take longer):

- **`8 GB` unified memory ([8 GB Benchmarks](https://phosphene.video/benchmarks/8gb/) · 100% Free, offline):** **LTX-2.5** text/image-to-video with synchronized sound at `640×384` up to 3 seconds (`~4.2 GB` / `4.21 GiB` measured process peak) and **Ideogram 4.6 Dev** `1024×1024` typography & targeted photo editing (`~2.2 GB` / `2.22 GiB` measured peak). Model weights can be stored on any USB-C / Thunderbolt external SSD on `256 GB` MacBook Air and Mac mini configurations.
- **`16 GB` unified memory ([16 GB Benchmarks](https://phosphene.video/benchmarks/16gb/)):** Unlocks 15-second **LTX-2.5** (`768×448`), 10-second `1024×576`, 15-second audio-to-video lip-sync, **Hailuo H3** up to High (`1024×576`, 10 s, where licensed under MiniMax's regional terms), **Ideogram 4.6 High (2 MP)** with 4-reference Magic Prompt, **Ming-Image 0.2 Design** (1 MP RGBA PNG), **FLUX 3 Klein** (`768×768`), **YuE2** full vocal songs, and **Qwen3-TTS** (`24 kHz` 10-language speech); optional Phosphene Pro adds `~2x` Faster H3 High / Faster Flex Turbo and `~1.3x–2x` Faster LTX.
- **`18 GB – 512 GB` unified memory:** `18 GB` adds **ACE Music V1 Flash** (90 s vocal songs) and H3 Native (`1344×768`, 15 s); `24 GB` ([24 GB Benchmarks](https://phosphene.video/benchmarks/24gb/)) unlocks Standard LTX-2.5 `1280×704`, Ideogram 4K, Ming-Image 4 MP, FLUX 3 all sizes (up to 10 references), character LoRA training, and Pro `~2x` H3 High 720p / `~1.4x` Faster LTX 720p; `48 GB – 512 GB` ([64 GB](https://phosphene.video/benchmarks/64gb/) · [128 GB](https://phosphene.video/benchmarks/128gb/)) unlocks full canvas LTX-2.5, native 1080p (`1920×1088`), keyframes, Extend, and full `bf16` H3 (`60 GB+`).
- **[Mac RAM & model compatibility matrix](https://phosphene.video/mac-requirements/):** interactive capability breakdown across every unified memory tier (`8 GB` to `512 GB`).
- **[5,580-Mac Live Apple Silicon MLX Benchmark Observatory](https://phosphene.video/benchmarks/):** open `CC-BY-4.0` real-world telemetry medians (`p50`, model load included) across **5,580 physical M1 to M6 Macs** and **203,240 verified like-for-like renders** (`420,155` total renders observed as of December 20, 2026):

| Apple Silicon Chip | Fleet Macs | MLX Speed Index (`M4 Max = 1.00×`) | LTX-2.5 `5s` (`768×448` w/ Sound) | LTX-2.5 `5s` (`1024×576` w/ Sound) | Hailuo H3 Std `5s` (`768×448`) | FLUX.2 Still (`1 MP`) |
|---|---:|---:|---:|---:|---:|---:|
| **M5 Ultra** (`96–256 GB`) | 135 | **4.74×** | **0m 30s** | **0m 45s** | **0m 55s** | **10 s** |
| **M5 Max** (`36–128 GB`) | 641 | **2.54×** | **0m 50s** | **1m 20s** | **1m 45s** | **10 s** |
| **M3 Ultra** (`96–512 GB`) | 83 | **1.71×** | **1m 05s** | **1m 50s** | **2m 55s** | **10 s** |
| **M5 Pro** (`24–64 GB`) | 772 | **1.42×** | **1m 40s** | **2m 35s** | **3m 20s** | **10 s** |
| **M4 Max** (`36–128 GB`) | 465 | **1.00×** | **2m 00s** | **3m 15s** | **5m 30s** | **20 s** |
| **M6** *(base `16–32 GB`)* | 343 | **0.79×** | **2m 35s** | **4m 10s** | **6m 30s** | **20 s** |
| **M3 Max** (`36–128 GB`) | 195 | **0.76×** | **2m 30s** | **4m 10s** | **6m 30s** | **20 s** |
| **M2 Max** (`32–96 GB`) | 226 | **0.70×** | **2m 50s** | **4m 15s** | **10m 40s** | **30 s** |
| **M5** *(base `16–32 GB`)* | 877 | **0.56×** | **3m 45s** | **7m 00s** | **9m 00s** | **25 s** |
| **M4 Pro** (`24–64 GB`) | 663 | **0.55×** | **3m 35s** | **5m 40s** | **11m 40s** | **25 s** |
| **M1 Max** (`32–64 GB`) | 449 | **0.51×** | **3m 25s** | **6m 00s** | **12m 40s** | **40 s** |
| **M4** *(base `16–32 GB`)* | 1,095 | **0.26×** | **7m 50s** | **13m 30s** | **18m 10s** | **1m 05s** |
| **M1–M3** *(physical `8 GB`)* | 131 | **0.16×–0.20×** | `640×384` `3s`: **4m 35s – 9m 00s** *(Quick)* | — | — | `Ideogram 4.6` (`~2.2 GB` peak) |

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

### Final Cut Pro & DaVinci Resolve FCPXML 1.11 timeline helper

[`integrations/video-editors/phosphene-to-fcpxml.py`](integrations/video-editors/) is a zero-dependency MIT Python 3.9+ CLI tool that packs local Phosphene video clips (`--video`), transparent RGBA PNG graphics (`--overlay`, upper lane), `48 kHz` music tracks (`--music`, `role="music"`), `24 kHz` spoken dialogue WAVs (`--voice`, `role="dialogue"`), and local Whisper `.srt`/`.vtt` subtitles (`--srt`) into a standards-compliant **FCPXML 1.11** timeline for **Final Cut Pro (10.6+ / 11)** and **DaVinci Resolve (18 / 19 / 20)**:

```bash
python3 integrations/video-editors/phosphene-to-fcpxml.py \
  --video clip1.mp4 clip2.mp4 \
  --overlay title_rgba.png \
  --music score_48khz.wav \
  --voice line.wav \
  --srt captions.srt \
  --fps 24 --name "Phosphene Cut" -o project.fcpxml
```

See [`integrations/video-editors/README.md`](integrations/video-editors/README.md) for `--open-fcp`, `--open-resolve`, and Blender playblast-to-video round-trip instructions.

## 3. Multilingual entity identity & 14-language localized documentation

Phosphene publishes native technical documentation, MCP / agent-tools references, Mac RAM compatibility matrices, and live `5,580`-Mac benchmark hubs in **all 14 supported languages**:

| Locale | Brand Identity | Agent Tools & MCP Docs | Live `5,580`-Mac Benchmarks | Mac RAM Requirements |
|---|---|---|---|---|
| **English** (`en`) | **Phosphene** | [Agent Tools](https://phosphene.video/docs/agent-tools/) | [Benchmarks](https://phosphene.video/benchmarks/) | [Mac Requirements](https://phosphene.video/mac-requirements/) |
| **日本語** (`ja`) | **フォスフェン** / **フォスフィーン** | [エージェントツール](https://phosphene.video/ja/docs/agent-tools/) | [実測ベンチマーク](https://phosphene.video/ja/benchmarks/) | [動作環境・メモリ対応表](https://phosphene.video/ja/mac-requirements/) |
| **简体中文** (`zh`) | **光幻 Phosphene** / **光幻** | [Agent 与 MCP 工具](https://phosphene.video/zh/docs/agent-tools/) | [基准测试](https://phosphene.video/zh/benchmarks/) | [Mac 配置要求](https://phosphene.video/zh/mac-requirements/) |
| **繁體中文** (`zh-hant`) | **光幻 Phosphene** / **光幻** | [Agent 與 MCP 工具](https://phosphene.video/zh-hant/docs/agent-tools/) | [基準測試](https://phosphene.video/zh-hant/benchmarks/) | [Mac 記憶體需求](https://phosphene.video/zh-hant/mac-requirements/) |
| **한국어** (`ko`) | **포스핀 Phosphene** / **포스핀** | [에이전트 및 MCP 도구](https://phosphene.video/ko/docs/agent-tools/) | [벤치마크](https://phosphene.video/ko/benchmarks/) | [Mac 사양 요구사항](https://phosphene.video/ko/mac-requirements/) |
| **Deutsch** (`de`) | **Phosphene** | [Agent-Tools & MCP](https://phosphene.video/de/docs/agent-tools/) | [Benchmarks](https://phosphene.video/de/benchmarks/) | [Mac-Anforderungen](https://phosphene.video/de/mac-requirements/) |
| **Español** (`es`) | **Phosphene** | [Herramientas de Agente](https://phosphene.video/es/docs/agent-tools/) | [Benchmarks](https://phosphene.video/es/benchmarks/) | [Requisitos de Mac](https://phosphene.video/es/mac-requirements/) |
| **Français** (`fr`) | **Phosphene** | [Outils Agents & MCP](https://phosphene.video/fr/docs/agent-tools/) | [Benchmarks](https://phosphene.video/fr/benchmarks/) | [Configuration Mac](https://phosphene.video/fr/mac-requirements/) |
| **Italiano** (`it`) | **Phosphene** | [Strumenti Agente & MCP](https://phosphene.video/it/docs/agent-tools/) | [Benchmark](https://phosphene.video/it/benchmarks/) | [Requisiti Mac](https://phosphene.video/it/mac-requirements/) |
| **Português** (`pt`) | **Phosphene** | [Ferramentas de Agente](https://phosphene.video/pt/docs/agent-tools/) | [Benchmarks](https://phosphene.video/pt/benchmarks/) | [Requisitos de Mac](https://phosphene.video/pt/mac-requirements/) |
| **Русский** (`ru`) | **Фосфен** (`Phosphene`) | [Инструменты агентов](https://phosphene.video/ru/docs/agent-tools/) | [Бенчмарки](https://phosphene.video/ru/benchmarks/) | [Требования к Mac](https://phosphene.video/ru/mac-requirements/) |
| **Türkçe** (`tr`) | **Phosphene** | [Ajan Araçları ve MCP](https://phosphene.video/tr/docs/agent-tools/) | [Kıyaslamalar](https://phosphene.video/tr/benchmarks/) | [Mac Gereksinimleri](https://phosphene.video/tr/mac-requirements/) |
| **العربية** (`ar`) | **فوسفين** (`Phosphene`) | [أدوات الوكلاء وMCP](https://phosphene.video/ar/docs/agent-tools/) · [دليل الخليج](integrations/arabic-gulf-offline-studio.md) | [مرصد قياسات Mac](https://phosphene.video/ar/benchmarks/) | [متطلبات أجهزة Mac](https://phosphene.video/ar/mac-requirements/) |
| **עברית** (`he`) | **פוספן** (`Phosphene`) | [כלי סוכנים ו-MCP](https://phosphene.video/he/docs/agent-tools/) | [מבחני ביצועים](https://phosphene.video/he/benchmarks/) | [דרישות מערכת ל-Mac](https://phosphene.video/he/mac-requirements/) |

## Offline Mac workflow guides

- [Final Cut Pro, DaVinci Resolve & Blender local AI video workflow on a Mac (FCPXML 1.11)](https://phosphene.video/blog/final-cut-pro-davinci-resolve-blender-ai-workflow-mac/)
- [Local AI video & Ideogram 4.6 on an 8 GB or 16 GB Mac: measured peak memory & honest limits](https://phosphene.video/blog/ai-video-on-8gb-and-16gb-mac/)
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
- [Awesome-AITools](https://github.com/ikaijua/Awesome-AITools): listed under Video Creation in English & Chinese ([PR #2132](https://github.com/ikaijua/Awesome-AITools/pull/2132) merged).
- [TensorBlock Awesome MCP Servers](https://github.com/TensorBlock/awesome-mcp-servers): listed ([PR #10735](https://github.com/TensorBlock/awesome-mcp-servers/pull/10735) merged).
- [awesome-mlx](https://github.com/antranapp/awesome-mlx#demo): listed ([PR #59](https://github.com/antranapp/awesome-mlx/pull/59) merged).
- Google Antigravity plugin bundle: `plugins/phosphene-antigravity/`.

Submitted, awaiting review:
- [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers/pull/22450) (PR #22450)
- [awesome-mlx by raullenchai](https://github.com/raullenchai/awesome-mlx/issues/44) (Issue #44)
