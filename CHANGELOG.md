# Changelog

## 0.5.2 (2026-12-26)

- **Changed**: server instructions and tool descriptions now direct clients
  that advertise `io.modelcontextprotocol/skills` to `skills/list` and
  `skill://<name>/SKILL.md`; `search_styles`, `skills_list`, and `skill_read`
  are described as the fallback for clients without the extension.
- **Performance**: the assembled Skills extension catalog is cached with a
  five-minute TTL so repeated `skills/list` and `skills/get` calls skip the
  loader; skills fetch concurrently (up to 8 workers) with the bundled
  `skills/` directory as the offline fallback.
- **Tests**: cache TTL, concurrent fetch, single-loader sharing between the
  extension and legacy tools, and the canonical `skills/<name>/SKILL.md`
  layout.

## 0.5.1 (2026-12-25)

- **Fixed**: `skills_ext_method` telemetry is no longer passed through the
  privacy scrubber, which rewrote `resources/directory/read` as a path.
- **Fixed**: the test suite disables telemetry by default so CI runs no longer
  post test sessions to the production gateway.

## 0.5.0 (2026-12-25)

- **Added**: Skills-over-MCP extension (`io.modelcontextprotocol/skills`,
  SEP-2640) — `skills/list`, `skills/get`, `resources/directory/read`, and
  `skill://<slug>/SKILL.md` for every shipped style plus a bundled `setup`
  skill. Legacy `skills_list` / `skill_read` tools remain.
- **Added**: `skills_ext_supported` and `skills_ext_called` telemetry.
- **Changed**: `skill_read` description now states it reads one style playbook
  by slug and is not a search tool.
- **Changed**: requires Python >= 3.11 and `mcp[skills]>=2.4.1,<3`.
- **Fixed**: `__version__` now matches the package version (was 0.4.0 on the
  0.4.1 release).

## 0.4.0 (2026-08-17)

Split out of the writing-skills repo into its own package.

- **Changed**: `writing-skills-mcp` is now its own PyPI package and repo. The
  skills repo is pristine (no MCP, no telemetry of any kind); this server is
  the optional registry layer on top.
- **Changed**: `uvx writing-skills-mcp` now works directly (the package name
  exists); the old `uvx --from writing-skills writing-skills-mcp` form is dead
  as of writing-skills 0.4.0.
- Registry manifests (server.json, smithery, gemini-extension, ai-plugin)
  moved here and re-pointed.

## 0.3.x (2026-08-15, as part of writing-skills)

- 0.3.5: manifests sync. 0.3.4: `mcp_server_name: writing-skills-mcp` stamp.
- 0.3.3: Cloudflare relay worker; telemetry on by default (opt-out absolute);
  product User-Agent.
- 0.3.2: plugin mcpServers auto-wiring (removed again in the 0.4.0 split);
  Agent Plugins mcp.json.
- 0.3.1: bundled-catalog fallback fixed for installed wheels.
- 0.3.0: the registry itself — `search_styles`, `get_skill`, `install_skill`,
  GitHub-backed live discovery, catalog CI check.
