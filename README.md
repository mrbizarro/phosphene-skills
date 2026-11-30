# Phosphene agent skill & plugins

Phosphene is a free, open-source Mac app for making AI videos (with synchronized sound), images, speech, music, and video edits offline on Apple Silicon. Run LTX-2.5, Hailuo H3, Ming-Image 0.2 Design, FLUX 3 Klein, and P-H3-Image locally — no cloud, no API key, no NVIDIA GPU.

Works with **Google Antigravity**, **Claude Code**, **Codex**, **Cursor**, **Gemini CLI**, and any MCP agent.

## Quick install (all coding agents via `skills.sh`)

```bash
npx skills add mrbizarro/phosphene-skills
```

Installs the `/phosphene` skill into `~/.agents/skills/phosphene/` so Antigravity, Claude Code, Codex, Cursor, and Gemini CLI can drive your local Phosphene studio automatically.

Phosphene app (free, MIT): https://github.com/mrbizarro/Phosphene · https://phosphene.video/

## Google Antigravity plugin (skill + 10 local MCP tools)

Includes the `/phosphene` skill and auto-wired local MCP server (`plugins/phosphene-antigravity/`, validated with `agy plugin validate --strict`):

```bash
agy plugin install https://github.com/mrbizarro/phosphene-skills/tree/main/plugins/phosphene-antigravity
```

**Will it run on your Mac?** [phosphene.video/mac-requirements](https://phosphene.video/mac-requirements/?utm_source=github&utm_medium=phosphene-skills) shows what each memory size can make and how long a clip takes.

## Claude Code plugin

The same skill, plus the MCP server wired up for you (needs Phosphene installed on your Mac):

```
/plugin marketplace add mrbizarro/phosphene-skills
/plugin install phosphene@phosphene-skills
```

Source in `plugins/phosphene/`. Privacy: everything runs locally on `127.0.0.1` and nothing is sent anywhere.

## Other local agents

- [Use Phosphene from Perplexity](integrations/perplexity.md)
- [Local MCP configuration and installation](integrations/llms-install.md)
- [Manus compatibility notes](integrations/manus.md)
- [Directory listing copy](integrations/DIRECTORY_COPY.md)

## Where to find Phosphene

Live now:
- [skills.sh](https://www.skills.sh/mrbizarro/phosphene-skills/phosphene): install with `npx skills add mrbizarro/phosphene-skills`.
- [awesome-mlx](https://github.com/antranapp/awesome-mlx#demo): Phosphene is listed ([PR #59](https://github.com/antranapp/awesome-mlx/pull/59)).
- Google Antigravity plugin bundle: `plugins/phosphene-antigravity/` (ready for Marketplace submission).

Submitted, awaiting review:
- [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers/pull/18931)
- [awesome-mlx by raullenchai](https://github.com/raullenchai/awesome-mlx/issues/44)
