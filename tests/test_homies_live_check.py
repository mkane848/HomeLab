"""Unit tests for server/household/homies_live_check.py (the setup half) against a fake Open WebUI.
Synthetic data only.

Run:  python3 -m unittest -v tests/test_homies_live_check.py   (standard library only)
"""
import contextlib
import copy
import io
import os
import sys
import unittest

HOUSEHOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server", "household")
sys.path.insert(0, HOUSEHOLD)
import homies_live_check as live  # noqa: E402
import openwebui_push as push  # noqa: E402


def repo(name):
    with open(os.path.join(HOUSEHOLD, name), encoding="utf-8") as f:
        return f.read()


class FakeWebUI:
    """Open WebUI as the live check's setup half sees it."""

    def __init__(self, agent="health"):
        tool_file, prompt_file, tool_id, model_id, _ = push.AGENTS[agent]
        self.model = {"id": model_id, "base_model_id": "vision:8B",
                      "meta": {"toolIds": [tool_id], "capabilities": {"vision": True, "builtin_tools": False}},
                      "params": {"system": repo(prompt_file)}}
        self.tool = {"id": tool_id, "content": repo(tool_file)}
        self.valves = {"grocy_url": "http://grocy:80", "api_key": "k",
                       "feed_1_person": "Ann", "feed_1_url": "https://feed.example/1"}

    def call(self, method, path, body=None, timeout=120):
        if (method, path) == ("GET", "/api/models"):
            return 200, {"data": []}
        if path.startswith("/api/v1/models/model?id="):
            return (200, copy.deepcopy(self.model)) if path.endswith("=" + self.model["id"]) else (404, "not found")
        if path == f"/api/v1/tools/id/{self.tool['id']}":
            return 200, copy.deepcopy(self.tool)
        if path == f"/api/v1/tools/id/{self.tool['id']}/valves":
            return 200, dict(self.valves)
        return 404, "no route"


def levels(lines):
    return [lvl for lvl, _ in lines]


class SetupTest(unittest.TestCase):
    def test_a_correct_install_is_all_ok(self):
        lines, tools = live.check_setup(FakeWebUI(), "health", {"vision:8B"})
        self.assertEqual(set(levels(lines)), {"OK"}, lines)
        self.assertEqual(tools, ["health_appointments"])

    def test_a_missing_model_stops_with_fail(self):
        f = FakeWebUI()
        f.model["id"] = "other"
        lines, tools = live.check_setup(f, "health", {"vision:8B"})
        self.assertEqual(levels(lines), ["FAIL"])
        self.assertIsNone(tools)

    def test_a_base_model_the_engine_does_not_serve_fails(self):
        lines, _ = live.check_setup(FakeWebUI(), "health", {"other:8B"})
        self.assertIn(("FAIL", "base model 'vision:8B' is not served by the server's llama-server"), lines)

    def test_another_tool_on_the_model_fails(self):
        f = FakeWebUI()
        f.model["meta"]["toolIds"].append("grocy_household_tracker")
        lines, _ = live.check_setup(f, "health", {"vision:8B"})
        self.assertTrue(any(l == "FAIL" and "expected only" in m for l, m in lines), lines)

    def test_built_in_tools_switched_on_fail(self):
        f = FakeWebUI(agent="meals")
        f.model["meta"]["capabilities"].update(builtin_tools=True, web_search=True)
        lines, _ = live.check_setup(f, "meals", {"vision:8B"})
        self.assertIn(("FAIL", "capabilities that give it tools beyond its own are on: builtin_tools, web_search"),
                      lines)

    def test_unset_grocy_valves_fail_and_no_feeds_warn(self):
        f = FakeWebUI()
        f.valves = {"grocy_url": "http://grocy:80"}
        lines, _ = live.check_setup(f, "health", {"vision:8B"})
        self.assertIn(("FAIL", "tool Valves not set: api_key (runbook step 3/4)"), lines)
        self.assertTrue(any(l == "WARN" and "no calendar feed" in m for l, m in lines), lines)

    def test_old_code_or_prompt_is_a_warn(self):
        f = FakeWebUI()
        f.tool["content"] = '"""\nversion: 0.0.1\n"""\n'
        f.model["params"]["system"] = "old"
        lines, _ = live.check_setup(f, "health", {"vision:8B"})
        warns = [m for l, m in lines if l == "WARN"]
        self.assertTrue(any("0.0.1 installed" in m for m in warns), lines)
        self.assertTrue(any(m.startswith("prompt differs") for m in warns), lines)
        self.assertNotIn("FAIL", levels(lines))


class MainTest(unittest.TestCase):
    def run_main(self, fake, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = live.main(list(argv), api=fake, served={"vision:8B"})
        return rc, buf.getvalue()

    def test_a_correct_install_exits_0(self):
        rc, out = self.run_main(FakeWebUI("meals"), "--agent", "meals")
        self.assertEqual(rc, 0, out)
        self.assertIn("0 FAIL, 0 WARN,", out)

    def test_a_fail_exits_1_and_names_the_homie(self):
        f = FakeWebUI("meals")
        f.model["meta"]["capabilities"]["web_search"] = True
        rc, out = self.run_main(f, "--agent", "meals")
        self.assertEqual(rc, 1)
        self.assertIn("[FAIL] meals  capabilities that give it tools beyond its own are on: web_search", out)

    def test_open_webui_unreachable_exits_2(self):
        class Down:
            def call(self, *a, **k):
                return 502, "bad gateway"
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            self.assertEqual(live.main([], api=Down(), served={"vision:8B"}), 2)


if __name__ == "__main__":
    unittest.main()
