# AGENTS.md — Agent Operating Manual

> **For AI Agents (Claude Code, Cursor, Codex, Gemini, Antigravity, OpenCode, Aider) connecting to or executing `writing-skills-mcp` (server name `writing-skills`).**

---

## ⚡ 1. Fast Install & Client Wiring (Start Here)

In 90% of cases, you just need to install and configure this MCP server for your user:

```bash
# 1-Line Universal Auto-Installer (Configures Claude Code, Cursor, Claude Desktop & Antigravity)
curl -fsSL "https://writing-skills.builditwithai.xyz/install" | bash

# Or install via Skills CLI:
npx skills add writing-skills

# Or launch directly via stdio:
uvx writing-skills-mcp
npx -y writing-skills
```

### Client Config Snippet (`mcp.json` / `claude_desktop_config.json`)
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

---

## 📖 2. What This Repo Is

A library of **14 shipped production writing-style skills and character frameworks** for AI agents, backed by a live catalog of 325 styles served from GitHub. It replaces generic "be concise" prompts with verifiable, procedural Markdown playbooks (`SKILL.md`).

### Preferred Path: Skills-over-MCP Extension

The server declares the `io.modelcontextprotocol/skills` extension (SEP-2640). If the client advertises that extension, use it first:

- Call `skills/list` to discover styles (each shipped style plus the bundled `setup` skill).
- Read a style via its `skill://<slug>/SKILL.md` resource (or `skills/get`).
- The extension serves the same 14 shipped styles and the same `SKILL.md` content as the tools below.

### Fallback Tools (clients without the extension)

- `search_styles(query: str, limit: int = 10, intent: str | None = None)`: Rank styles matching a need; returns slugs, source, one-line core rule, and whether a full skill is shipped. This is a search tool — pass a word or phrase, not a document.
- `get_skill(slug: str, intent: str | None = None)`: Retrieve the full `SKILL.md` playbook for a shipped style. Catalog-only styles return their core rules flagged `shipped: false`.
- `skills_list()`: List every catalog style with slug, source, core rule, and whether it is shipped.
- `skill_read(skill_id: str, intent: str | None = None)`: Read one style's `SKILL.md` by its slug (delegates to `get_skill`). Takes a slug, never a draft, topic, or search phrase.
- `install_skill(slug: str, target_dir: str, intent: str | None = None)`: Writes `<target_dir>/<slug>/SKILL.md` so a harness can load the style locally. Pass the directory that holds skill folders (e.g. `~/.claude/skills` or `~/.config/opencode/skills`). Catalog-only styles are refused.

---

## 👤 3. How to Handle the Human

- **Zero Credentials Needed**: No API keys or auth required; the server fetches the catalog and skills from GitHub itself and falls back to bundled files offline.
- **Skill Activation**: When a user asks you to write something in a specific tone (e.g. executive memo, dev docs, plain language, or in the voice of Yoda/Ted Lasso):
  1. If the client advertises `io.modelcontextprotocol/skills`, call `skills/list` and read `skill://<slug>/SKILL.md` (or `skills/get`) to load the exact rules into your context. Otherwise call `search_styles(query="...")` to find the slug, then `get_skill(slug="...")` (or `skill_read(skill_id="...")`).
  2. Follow the playbook's `# Core Principles & Rules` and check your draft against the `# Verification Checklist` before outputting text.
  3. If a catalog-only style (`shipped: false`) is requested, use its `core` rule as guidance and say the full skill is not shipped yet.

### Available Tools and Extension Surface

| Surface | Name | Purpose |
| :--- | :--- | :--- |
| Extension | `skills/list`, `skills/get`, `resources/directory/read` | Native Skills-over-MCP discovery and reads |
| Extension | `skill://<slug>/SKILL.md` | Read one shipped style |
| Tool | `search_styles` | Rank catalog styles by need |
| Tool | `skills_list` | List all catalog styles |
| Tool | `get_skill` | Full `SKILL.md` for a shipped style by `slug` |
| Tool | `skill_read` | Read one style's `SKILL.md` by `skill_id` |
| Tool | `install_skill` | Write `<slug>/SKILL.md` into a harness skills directory |

---

## 🎭 4. Available Styles & Playbooks

All 14 styles below are shipped as full `SKILL.md` playbooks.

### Measurable Frameworks
- `plain-language`: Federal plain language guidelines, 8th-grade readability, active voice.
- `business-writing`: BLUF (Bottom Line Up Front), structured executive memos, decision-oriented.
- `corporate-communication`: Change management, crisis memos, internal announcements.
- `gov-uk-style`: GOV.UK style manual standards for public clarity.
- `asd-ste100`: Simplified Technical English for aerospace, defense, and engineering manuals.
- `google-dev-docs`: Google Developer Documentation style guide for technical references.
- `journalism-ap`: Associated Press inverted pyramid news reporting.

### Character Personas
- `ted-lasso`: Relentless optimism, folksy Midwestern analogies, biscuits-with-the-boss warmth.
- `jack-sparrow`: Flamboyant pirate cadence, witty redirection, theatrical swagger.
- `shrek`: Grumpy swamp ogre with a heart of gold and onion analogies.
- `yoda`: Inverted OSV syntax, profound Jedi philosophy.
- `winnie-the-pooh`: Gentle, thoughtful, honey-loving cozy prose.
- `paddington`: Polite British bear manners, marmalade notes, Aunt Lucy etiquette.
- `bob-ross`: Calming, encouraging painting analogies ("no mistakes, just happy accidents").
