"""Claude Code, Codex, OpenCode and Antigravity CLI must load the same version of every plugin and MCP server."""

import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


claude = load(".claude/settings.json")
codex = tomllib.loads((ROOT / ".codex/config.toml").read_text(encoding="utf-8"))
opencode = load("opencode.json")
antigravity_skills = load(".agents/skills.json")
antigravity_mcp = load(".agents/plugins/filmcraft-mcp/mcp_config.json")


def test_plugin_versions_match():
    refs = {
        name.split("@")[0]: claude["extraKnownMarketplaces"][name.split("@")[1]]["source"]["ref"]
        for name in claude["enabledPlugins"]
    }
    market = load(".agents/plugins/marketplace.json")
    sources = {p["name"]: p["source"] for p in market["plugins"]}
    assert {n: s.get("ref") or s.get("sha") for n, s in sources.items()} == refs
    assert set(codex["plugins"]) == {f"{name}@{market['name']}" for name in refs}
    assert opencode["plugins"] == [
        f"superpowers@git+https://github.com/obra/superpowers.git#{refs['superpowers']}",
        f"@dietrichgebert/ponytail@{refs['ponytail'].removeprefix('v')}",
    ]
    assert antigravity_skills["entries"] == [
        {"path": "third_party/astral/skills"},
        {"path": "third_party/caveman/skills"},
    ]
    vendored = (ROOT / "third_party/VENDORED.md").read_text(encoding="utf-8").splitlines()
    for name, version in (("astral", refs["astral"][:7]), ("caveman", refs["caveman"])):
        assert version in next(line for line in vendored if line.startswith(f"| `{name}/`"))


def test_mcp_commands_match():
    wanted = {n: [s["command"], *s["args"]] for n, s in load(".mcp.json")["mcpServers"].items()}
    assert {n: [s["command"], *s["args"]] for n, s in codex["mcp_servers"].items()} == wanted
    assert {n: s["command"] for n, s in opencode["mcp"]["servers"].items()} == wanted
    assert {
        n: [s["command"], *s["args"]] for n, s in antigravity_mcp["mcpServers"].items()
    } == wanted
