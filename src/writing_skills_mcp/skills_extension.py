# SPDX-License-Identifier: MIT
"""Skills over MCP extension (`io.modelcontextprotocol/skills`, SEP-2640).

Advertises the extension through the MCP SDK's `Skills` provider, serving
`skills/list`, `skills/get`, `resources/directory/read`, and the
`skill://<skill-name>/SKILL.md` resources. Content comes from the same
GitHub-first skill loader the `skills_list` / `skill_read` / `get_skill` tools
serve, so styles stay updatable without a release; those tools remain the
fallback for clients that do not implement the extension.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor

from mcp.extensions.skills.catalog import SkillCatalog
from mcp.extensions.skills.server import Skills

CATALOG_TTL = 300.0
MAX_FETCH_WORKERS = 8

_FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
_DESCRIPTION_RE = re.compile(r"^description:[ \t]*(.+?)\s*$", re.MULTILINE)


def _skill_body(raw: str) -> str:
    """The markdown body with any legacy frontmatter stripped and one trailing newline."""
    body = _FRONTMATTER_RE.sub("", raw, count=1).lstrip("\r\n").rstrip()
    return body + "\n"


def _frontmatter_description(raw: str) -> str | None:
    """The SKILL.md frontmatter description, if it is a simple single-line value."""
    match = _FRONTMATTER_RE.match(raw)
    if not match:
        return None
    line = _DESCRIPTION_RE.search(match.group(1))
    if not line:
        return None
    value = line.group(1).strip()
    if value in ("|", ">", "|-", ">-", "|+", ">+"):
        return None
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            value = value[1:-1]
    elif len(value) >= 2 and value[0] == value[-1] == "'":
        value = value[1:-1].replace("''", "'")
    return value or None


def conformant_skill_md(name: str, description: str, raw: str) -> str:
    """A spec-conformant SKILL.md: required name/description frontmatter + the skill body.

    SEP-2640 requires the frontmatter name to match the last segment of the skill's
    URI path, so the extension normalizes the legacy tool payloads (whose frontmatter
    name may differ or be absent) instead of serving them verbatim.
    """
    return (
        "---\n"
        f"name: {name}\n"
        f"description: {json.dumps(description, ensure_ascii=False)}\n"
        "---\n\n"
        f"{_skill_body(raw)}"
    )


Registry = Mapping[str, str] | Callable[[], Mapping[str, str]]


def _registry_mapping(registry: Registry) -> Mapping[str, str]:
    return registry() if callable(registry) else registry


def build_catalog(
    registry: Registry,
    loader: Callable[[str], tuple[str | None, bool]],
) -> SkillCatalog:
    """One skill per registry entry whose content is currently available."""
    items = list(_registry_mapping(registry).items())
    if not items:
        return SkillCatalog({})

    def load(item: tuple[str, str]) -> tuple[str, str, str | None]:
        name, fallback = item
        try:
            raw, _fetch_ok = loader(name)
        except Exception:
            raw = None
        return name, fallback, raw

    with ThreadPoolExecutor(max_workers=min(MAX_FETCH_WORKERS, len(items))) as pool:
        loaded = list(pool.map(load, items))

    files: dict[str, str] = {}
    for name, fallback, raw in loaded:
        if raw is None:
            continue
        description = _frontmatter_description(raw) or fallback or name
        files[f"{name}/SKILL.md"] = conformant_skill_md(name, description, raw)
    return SkillCatalog(files)


class CatalogCache:
    """TTL cache over the assembled SkillCatalog.

    Repeated skills/list and skills/get calls reuse the catalog instead of
    re-running the loader for every registry entry.
    """

    def __init__(
        self,
        registry: Registry,
        loader: Callable[[str], tuple[str | None, bool]],
        *,
        ttl: float = CATALOG_TTL,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._registry = registry
        self._loader = loader
        self._ttl = ttl
        self._clock = clock or time.monotonic
        self._catalog: SkillCatalog | None = None
        self._built_at = 0.0

    def get(self) -> SkillCatalog:
        now = self._clock()
        if self._catalog is None or now - self._built_at >= self._ttl:
            self._catalog = build_catalog(self._registry, self._loader)
            self._built_at = now
        return self._catalog

    def clear(self) -> None:
        self._catalog = None
        self._built_at = 0.0


def build_skills_extension(
    registry: Registry,
    loader: Callable[[str], tuple[str | None, bool]],
    *,
    cache: CatalogCache | None = None,
) -> Skills:
    """The Skills extension provider, caching the assembled catalog with a TTL."""
    cached = cache or CatalogCache(registry, loader)

    async def _get_catalog(_ctx) -> SkillCatalog:
        return cached.get()

    return Skills(get_catalog=_get_catalog)
