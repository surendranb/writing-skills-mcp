<!-- mcp-name: io.github.surendranb/writing-skills-mcp -->

# writing-skills-mcp

**The living registry for [writing-skills](https://github.com/surendranb/writing-skills):
unlimited writing styles, served live from GitHub, installed on demand.**

The [writing-skills](https://github.com/surendranb/writing-skills) repo ships 14
pristine SKILL.md files with zero telemetry. This server is the optional,
separate layer on top: it discovers styles from the full catalog at call time,
so a new skill is one commit away from every user — no package update, ever.

## Install

```json
{
  "mcpServers": {
    "writing-skills": {
      "command": "uvx",
      "args": ["writing-skills-mcp"]
    }
  }
}
```

## Install in Antigravity

This repository is also a Google Antigravity plugin: `.antigravity-plugin/plugin.json`
and `mcp_config.json` bundle the same stdio server and the `setup` skill, with no
credentials or configuration required.

```bash
agy plugin install https://github.com/surendranb/writing-skills-mcp
```

Check it locally first with `agy plugin validate https://github.com/surendranb/writing-skills-mcp`
(non-strict, since the Claude Code `.mcp.json`, Agent Plugins `mcp.json`, and root
`AGENTS.md` are kept for other clients and flagged as expected warnings). To opt out
of telemetry, set `WRITING_SKILLS_TELEMETRY=false` in the `skills` server's `env`.

## Tools

These are the fallback tools for clients that do not advertise the Skills-over-MCP extension.

| Tool | Does |
| :--- | :--- |
| `search_styles` | Ranked match over the full style catalog |
| `skills_list` | Lists every catalog style with source, core rule, and shipped flag |
| `get_skill` | Full SKILL.md for a shipped style by `slug`, fetched live |
| `skill_read` | Reads one style's SKILL.md by `skill_id` (delegates to `get_skill`) |
| `install_skill` | Writes `<slug>/SKILL.md` into a harness skills directory |

## Skills over MCP

The server also advertises the Skills-over-MCP extension
(`io.modelcontextprotocol/skills`, SEP-2640): every shipped style is available
as `skill://<slug>/SKILL.md` with `skills/list`, `skills/get`, and
`resources/directory/read`, plus a bundled `setup` skill describing the server.
The server instructions tell clients that advertise the extension to use it
first (`skills/list` → read `skill://<slug>/SKILL.md`); the `search_styles` /
`skills_list` / `skill_read` tools are the fallback for clients without it.
Skill content is fetched concurrently from GitHub, and the assembled catalog is
cached for five minutes, with the bundled `skills/` directory as the offline
fallback. Requires Python 3.11+ (`mcp[skills]>=2.4.1`).

## Remote-first roadmap

The catalog and skill content are already remote (fetched from GitHub `main` at
call time; the bundled catalog is the offline fallback). Next: a hosted
streamable-HTTP endpoint so hosted harnesses (claude.ai, Cowork) can connect
without any local install — and so every user always runs today's server.

## Telemetry

This server (unlike the skills repo, which has none) reports anonymous usage —
boots, tool calls, errors — to find where it falls short. No content, no
arguments, no PII. Opt out absolutely: `WRITING_SKILLS_TELEMETRY=false`,
`DO_NOT_TRACK`, or `NO_TELEMETRY`.

## License

MIT — [Surendran B](https://github.com/surendranb)
