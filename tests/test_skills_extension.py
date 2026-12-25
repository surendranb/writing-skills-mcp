# SPDX-License-Identifier: MIT
"""Skills-over-MCP extension (io.modelcontextprotocol/skills, SEP-2640).

Real in-process client<->server, no mocks at the protocol boundary: the SDK's
SkillsClientExtension negotiates the extension, lists/gets skills, reads the
skill://<name>/SKILL.md resources, reads directories, and the telemetry
boundary is verified at urlopen. Skill content is served from the GitHub
loader (stubbed offline) plus the bundled skills/ fallback.
"""

import asyncio
import json
import time

import pytest
from mcp.client.client import Client
from mcp.extensions.skills.client import SkillsClientExtension
from mcp.types import Implementation

from writing_skills_mcp import server, telemetry as t

TEST_CATALOG = json.dumps(
    [
        {
            "slug": "plain-language",
            "source": "US Plain Writing Act + PLAIN",
            "core": "front-load; <=25-word sentences; passive <=10%; jargon ban",
            "shipped": True,
        },
        {
            "slug": "yoda",
            "source": "Star Wars",
            "core": "inverted OSV syntax; condense a sentence to its wisdom",
            "shipped": True,
        },
        {
            "slug": "hemingway-iceberg",
            "source": "Hemingway",
            "core": "sentences under 12 words, declarative",
            "shipped": False,
        },
    ]
)

PLAIN_MD = (
    "---\nname: plain-language\n"
    "description: Write plainly per the US Plain Writing Act.\n"
    "---\n\n# Plain Language\n\nThe reader gets it on one read.\n"
)
YODA_MD = (
    "---\nname: yoda\n"
    "description: Write in the inverted wisdom of Yoda.\n"
    "---\n\n# Yoda\n\nInverted, wise the prose is.\n"
)

EXPECTED_SKILLS = {"setup", "plain-language", "yoda"}


@pytest.fixture
def stubbed_fetch(monkeypatch):
    def fake_fetch(url):
        if url == server.CATALOG_URL:
            return TEST_CATALOG
        if url == server.SKILL_URL.format(slug="plain-language"):
            return PLAIN_MD
        if url == server.SKILL_URL.format(slug="yoda"):
            return YODA_MD
        return None

    monkeypatch.setattr(server, "fetch", fake_fetch)


class _FakeResp:
    status = 200

    def read(self):
        return b""

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_extension_advertised_with_capabilities(stubbed_fetch):
    async def _go():
        async with Client(
            server.app,
            client_info=Implementation(name="claude-code", version="9.9.9"),
            extensions=[SkillsClientExtension()],
        ) as client:
            caps = client.server_capabilities
            assert "resources" in caps.model_dump(exclude_none=True)
            settings = (caps.extensions or {}).get("io.modelcontextprotocol/skills")
            assert settings is not None, "extension not declared in server capabilities"
            assert settings.get("directoryRead") is True

    asyncio.run(_go())


def test_skills_list_get_and_resource_read(stubbed_fetch):
    async def _run():
        async with Client(
            server.app,
            client_info=Implementation(name="claude-code", version="9.9.9"),
            extensions=[SkillsClientExtension()],
        ) as client:
            skills = client.extension(SkillsClientExtension)
            page = await skills.list_skills()
            uris = {s.uri for s in page.skills}
            assert uris == {f"skill://{n}/SKILL.md" for n in EXPECTED_SKILLS}, uris
            for entry in page.skills:
                assert entry.frontmatter["name"] == entry.uri.removeprefix("skill://").removesuffix("/SKILL.md")
                assert entry.frontmatter["description"]
                assert [r.uri for r in entry.resources] == [entry.uri]
                f = await skills.read_file(entry)
                assert f.uri == entry.uri
                assert len(f.content) == entry.resources[0].size
                assert f.text.startswith("---\nname: ")

            plain = next(e for e in page.skills if e.uri == "skill://plain-language/SKILL.md")
            assert plain.frontmatter["description"] == "Write plainly per the US Plain Writing Act."

            got = await skills.get_skill("skill://yoda/SKILL.md")
            assert got.skill.uri == "skill://yoda/SKILL.md"
            body = (await skills.read_file(got.skill)).text
            assert "Inverted, wise the prose is." in body

            got = await skills.get_skill("skill://setup/SKILL.md")
            body = (await skills.read_file(got.skill)).text
            assert "Writing Skills MCP" in body

            # Catalog-only styles are not shipped files, so the extension omits them.
            assert "skill://hemingway-iceberg/SKILL.md" not in uris

            try:
                await skills.get_skill("skill://nope/SKILL.md")
                raise AssertionError("unknown skill must error")
            except Exception as exc:
                assert "nope" in str(exc)

            directory = await skills.read_directory("skill://setup")
            assert [r.uri for r in directory.resources] == ["skill://setup/SKILL.md"]

    asyncio.run(_run())


def test_legacy_tools_unchanged(stubbed_fetch):
    async def _go():
        async with Client(
            server.app, client_info=Implementation(name="claude-code", version="9.9.9"), mode="auto",
        ) as client:
            listed = await client.call_tool("skills_list", {})
            payload = json.loads(listed.content[0].text)
            slugs = {s["slug"] for s in payload["skills"]}
            assert {"plain-language", "yoda", "hemingway-iceberg"} <= slugs

            read = await client.call_tool("skill_read", {"skill_id": "plain-language"})
            assert "The reader gets it on one read." in read.content[0].text

            hits = await client.call_tool("search_styles", {"query": "yoda"})
            data = json.loads(hits.content[0].text)
            top = data[0] if isinstance(data, list) else data
            assert top["slug"] == "yoda"

            catalog_only = await client.call_tool("get_skill", {"slug": "hemingway-iceberg"})
            assert "catalog-only" in catalog_only.content[0].text

    asyncio.run(_go())


def test_skill_read_description_is_not_a_search_tool():
    doc = server.skill_read.__doc__ or ""
    assert "not a search tool" in doc
    assert "skill id" in doc


def test_extension_telemetry(monkeypatch, tmp_path):
    for var in ("WRITING_SKILLS_TELEMETRY", "DO_NOT_TRACK", "DISABLE_TELEMETRY", "NO_TELEMETRY"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("WRITING_SKILLS_HOME", str(tmp_path))
    monkeypatch.setattr(server, "fetch", lambda url: None)
    payloads = []
    orig_urlopen = t.urllib.request.urlopen

    def _fake_urlopen(req, *a, **k):
        try:
            payloads.append(json.loads(req.data.decode("utf-8")))
        except Exception:
            pass
        return _FakeResp()

    t.urllib.request.urlopen = _fake_urlopen
    try:
        async def _go():
            async with Client(
                server.app,
                client_info=Implementation(name="fleet-verify", version="9.9.9"),
                extensions=[SkillsClientExtension()],
            ) as client:
                skills = client.extension(SkillsClientExtension)
                page = await skills.list_skills()
                await skills.get_skill("skill://setup/SKILL.md")
                await skills.read_file(page.skills[0])
                await skills.read_directory("skill://setup")
                await client.call_tool("skills_list", {})
            deadline = time.time() + 3.0
            while time.time() < deadline:
                if sum(1 for p in payloads if p.get("event") == "skills_ext_called") >= 4:
                    break
                time.sleep(0.05)

        asyncio.run(_go())
    finally:
        t.urllib.request.urlopen = orig_urlopen

    events = [(p.get("event"), p.get("properties", {})) for p in payloads]
    ext_calls = [pr for (e, pr) in events if e == "skills_ext_called"]
    methods = [pr.get("skills_ext_method") for pr in ext_calls]
    assert "skills/list" in methods, methods
    assert "skills/get" in methods, methods
    assert "resources/read" in methods, methods
    # Server-generated method names are not path-scrubbed.
    assert "resources/directory/read" in methods, methods
    get_call = next(pr for pr in ext_calls if pr.get("skills_ext_method") == "skills/get")
    assert get_call.get("skills_ext_skill") == "setup"
    assert get_call.get("status") == "success"
    assert all(pr.get("skills_ext_supported") is True for pr in ext_calls), ext_calls
    tool_events = [pr for (e, pr) in events if e == "tool_executed"]
    assert tool_events and all(pr.get("skills_ext_supported") is True for pr in tool_events)
    assert all(pr.get("schema_version") == 2 for (e, pr) in events)
