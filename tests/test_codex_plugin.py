"""Validation tests for the ApiClay Codex/OpenAI plugin and optional portal packager."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
from zipfile import ZipFile


PLUGIN_ROOT = Path(__file__).resolve().parent.parent
PACKAGER_PATH = PLUGIN_ROOT.parent / "package-apiclay.py"
MARKETPLACE_PATH = PLUGIN_ROOT.parent / ".agents" / "plugins" / "marketplace.json"

EXPECTED_MCP_URL = "https://api.apiclay.com/v1/mcp"
EXPECTED_TOOLS = [
    "apiclay_search_apis",
    "apiclay_describe_api",
    "apiclay_call_api",
    "apiclay_extract_url",
    "apiclay_client_apps_list",
    "apiclay_client_app_create",
    "apiclay_client_app_add",
    "apiclay_client_app_update",
    "apiclay_client_app_call",
    "apiclay_monitor_list",
    "apiclay_monitor_create",
    "apiclay_monitor_update",
    "apiclay_monitor_delete",
    "apiclay_webset_create",
    "apiclay_webset_status",
    "apiclay_webset_results",
    "apiclay_import_spec",
    "apiclay_api_create",
]
PROMPT_APPROVAL_TOOLS = [
    "apiclay_call_api",
    "apiclay_client_app_call",
    "apiclay_extract_url",
    "apiclay_webset_create",
    "apiclay_monitor_create",
    "apiclay_monitor_update",
    "apiclay_monitor_delete",
    "apiclay_api_create",
]
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
SECRET_RE = re.compile(r"\bapiclay_[A-Za-z0-9_-]{12,}\b")
BEARER_LITERAL_RE = re.compile(r"Bearer\s+(?!\$\{|<)[A-Za-z0-9._-]{16,}")
ALLOWED_APICLAY_IDENTIFIERS = set(EXPECTED_TOOLS) | {"apiclay_package_codex"}


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text("utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise AssertionError(f"{path} must start with YAML frontmatter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise AssertionError(f"{path} frontmatter missing closing '---'")

    meta: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if not line.strip() or line.startswith(" ") or line.startswith("\t"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, "\n".join(lines[end_idx + 1 :])


def load_packager():
    spec = importlib.util.spec_from_file_location("apiclay_package_codex", PACKAGER_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CodexPluginTests(unittest.TestCase):
    def test_plugin_json_metadata_and_review_cases(self):
        data = json.loads((PLUGIN_ROOT / ".codex-plugin" / "plugin.json").read_text("utf-8"))
        self.assertEqual(data["name"], "apiclay")
        self.assertRegex(data["version"], SEMVER_RE)
        self.assertEqual(data["license"], "MIT")
        self.assertEqual(data["author"]["name"], "ApiClay Team")
        self.assertEqual(data["author"]["email"], "hello@apiclay.com")
        self.assertEqual(data["interface"]["developerName"], "ApiClay Team")
        self.assertGreaterEqual(len(data["keywords"]), 10)
        self.assertIn("oauth2", data["keywords"])

        positive = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        triggered = " ".join(case["tools_triggered"] for case in positive)
        for tool in EXPECTED_TOOLS:
            self.assertIn(tool, triggered, f"Review test cases missing {tool}")

    def test_local_mcp_json_prompts_on_all_billed_and_mutating_tools(self):
        data = json.loads((PLUGIN_ROOT / ".mcp.json").read_text("utf-8"))
        server = data["mcpServers"]["apiclay"]
        self.assertEqual(server["url"], EXPECTED_MCP_URL)
        self.assertEqual(server["bearer_token_env_var"], "APICLAY_API_KEY")
        self.assertEqual(set(server["tools"].keys()), set(PROMPT_APPROVAL_TOOLS))
        for tool in PROMPT_APPROVAL_TOOLS:
            self.assertEqual(
                server["tools"][tool]["approval_mode"],
                "prompt",
                f"{tool} must require approval_mode=prompt",
            )

    def test_local_marketplace_json_valid(self):
        if not MARKETPLACE_PATH.is_file():
            self.skipTest("Local marketplace.json is only present in a marketplace root checkout")
        data = json.loads(MARKETPLACE_PATH.read_text("utf-8"))
        self.assertEqual(data["name"], "apiclay-local")
        self.assertEqual(data["owner"]["name"], "ApiClay Team")
        self.assertEqual(data["owner"]["email"], "hello@apiclay.com")
        self.assertEqual(data["plugins"][0]["name"], "apiclay")

    def test_required_docs_and_no_ds_store(self):
        self.assertFalse((PLUGIN_ROOT / ".DS_Store").exists(), "Remove stray .DS_Store")
        for rel in (".gitignore", "LICENSE", "PRIVACY.md", "README.md"):
            p = PLUGIN_ROOT / rel
            self.assertTrue(p.is_file(), f"Missing {rel}")
            self.assertTrue(p.read_text("utf-8").strip())
        self.assertIn("MIT License", (PLUGIN_ROOT / "LICENSE").read_text("utf-8"))
        privacy = (PLUGIN_ROOT / "PRIVACY.md").read_text("utf-8")
        self.assertIn("hello@apiclay.com", privacy)
        self.assertIn("OAuth 2.1", privacy)
        self.assertIn("https://apiclay.com/privacy", privacy)

    def test_all_four_skills_cover_all_18_tools_and_safety_rules(self):
        combined = ""
        for skill_name in ("get-started", "client-apps", "url-extract", "monitors-websets"):
            skill_file = PLUGIN_ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(skill_file.is_file(), f"Missing skill {skill_name}")
            meta, body = parse_frontmatter(skill_file)
            self.assertEqual(meta.get("name"), skill_name)
            self.assertTrue(meta.get("description"))
            self.assertLessEqual(len(meta["description"]), 1024)
            combined += "\n" + body

        self.assertIn("OAuth 2.1", combined)
        self.assertIn("oauth-protected-resource", combined)
        self.assertIn("oauth-authorization-server", combined)
        self.assertIn("X-ApiClay-Async", combined)
        self.assertIn("ROUTE_NOT_ALLOWED_IN_APPS", combined)
        self.assertIn("is_active", combined)
        for tool in EXPECTED_TOOLS:
            self.assertIn(tool, combined, f"Skills missing tool {tool}")

    def test_package_apiclay_builds_strict_agent_plugins_1_0_0_zip(self):
        if not PACKAGER_PATH.is_file():
            self.skipTest("package-apiclay.py is only present in a marketplace root checkout")
        packager = load_packager()
        with tempfile.TemporaryDirectory() as tmpdir:
            out_zip = Path(tmpdir) / "apiclay-codex-plugin.zip"
            built = packager.build_portal_zip(out_zip)
            self.assertEqual(built, out_zip)
            self.assertTrue(out_zip.is_file())

            with ZipFile(out_zip, "r") as zf:
                names = set(zf.namelist())
                for required in (
                    "plugin.json",
                    "mcp.json",
                    "assets/icon.png",
                    "skills/get-started/SKILL.md",
                    "skills/client-apps/SKILL.md",
                    "skills/url-extract/SKILL.md",
                    "skills/monitors-websets/SKILL.md",
                    "LICENSE",
                    "PRIVACY.md",
                    "README.md",
                ):
                    self.assertIn(required, names)

                plugin = json.loads(zf.read("plugin.json").decode("utf-8"))
                self.assertEqual(
                    plugin["$schema"],
                    "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                )
                self.assertEqual(plugin["author"]["name"], "ApiClay Team")
                self.assertNotIn("skills", plugin)
                self.assertNotIn("mcpServers", plugin)
                self.assertIn("interface", plugin["extensions"]["com.openai"])

                # Strict Agent Plugins 1.0.0 mcp.json: pure streamable-http with OAuth 2.1 discovery
                mcp = json.loads(zf.read("mcp.json").decode("utf-8"))
                self.assertEqual(
                    mcp["$schema"],
                    "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
                )
                srv = mcp["mcpServers"]["apiclay"]
                self.assertEqual(srv, {"type": "streamable-http", "url": EXPECTED_MCP_URL})
                self.assertNotIn("extensions", srv)
                self.assertNotIn("headers", srv)

                icon_bytes = zf.read("assets/icon.png")
                self.assertTrue(icon_bytes.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_no_hardcoded_secrets(self):
        for path in PLUGIN_ROOT.rglob("*"):
            if (
                not path.is_file()
                or path.suffix == ".png"
                or any(part in {".git", "__pycache__", "node_modules"} for part in path.parts)
            ):
                continue
            text = path.read_text("utf-8")
            suspicious = [
                m.group(0)
                for m in SECRET_RE.finditer(text)
                if m.group(0) not in ALLOWED_APICLAY_IDENTIFIERS
            ]
            self.assertEqual(
                suspicious,
                [],
                f"Potential hardcoded ApiClay API key found in {path}: {suspicious}",
            )
            self.assertIsNone(
                BEARER_LITERAL_RE.search(text),
                f"Hardcoded Bearer token found in {path}",
            )


if __name__ == "__main__":
    unittest.main()
