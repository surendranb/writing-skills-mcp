---
name: setup
description: Set up and use the writing-skills MCP server — find a writing style, fetch or install its SKILL.md, and read styles through the Skills-over-MCP extension. Use when connecting the server, when a requested style is missing, or when install_skill fails.
---

# Writing Skills MCP — setup and usage

This server is the live registry for the [writing-skills](https://github.com/surendranb/writing-skills)
library. It discovers styles from the catalog on GitHub at call time and serves
each style's `SKILL.md`; the bundled copy is the offline fallback.

## Tools

- `search_styles(query)` — rank styles matching a need; returns slugs plus a
  one-line core rule and a `shipped` flag.
- `list_styles()` / `skills_list()` — every catalog slug with its source, core
  rule, and whether a full skill is shipped.
- `get_skill(slug)` / `skill_read(skill_id)` — the full `SKILL.md` for a shipped
  style. `skill_read` takes a slug from `skills_list`, never a draft, topic, or
  search phrase.
- `install_skill(slug, target_dir)` — writes `<target_dir>/<slug>/SKILL.md` so a
  harness can load the style as a local skill.

## Workflow

1. If the client advertises the Skills-over-MCP extension
   (`io.modelcontextprotocol/skills`), call `skills/list` and read the chosen
   style as `skill://<slug>/SKILL.md`. Otherwise call `search_styles` with the
   user's need (for example `"plain language release notes"` or `"Yoda"`).
2. If a result is catalog-only (`shipped: false`), use its `core` rule as
   guidance and say the full skill is not shipped yet.
3. For a shipped style, follow the returned slug with `get_skill` (or
   `skill_read`) and apply the playbook's rules and verification checklist.
4. To make a style available to a harness without this server, call
   `install_skill` with the harness skills directory, such as
   `~/.config/opencode/skills` or `~/.claude/skills`.

## Reading styles through the extension

Clients that support the Skills-over-MCP extension (`io.modelcontextprotocol/skills`)
see the same shipped styles as `skill://<slug>/SKILL.md` resources, plus
`skills/list`, `skills/get`, and `resources/directory/read`. The legacy tools
remain the fallback for clients without the extension.

## Troubleshooting

- **Empty or stale catalog**: the server fetches the catalog and skill content
  from GitHub `main` with a ten-minute cache, then falls back to the bundled
  files. Check network access to `raw.githubusercontent.com` if new styles do
  not appear.
- **`skill content unavailable`**: the style is marked shipped in the catalog
  but its `SKILL.md` could not be fetched; retry or use another shipped style.
- **`catalog-only`**: the style has catalog metadata only and no full skill
  yet; `install_skill` refuses it on purpose.
- **Telemetry**: anonymous usage events can be disabled with
  `WRITING_SKILLS_TELEMETRY=false`, `DO_NOT_TRACK=1`, or `NO_TELEMETRY=1`.
