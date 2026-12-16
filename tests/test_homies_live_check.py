"""Unit tests for server/household/homies_live_check.py against a fake Open WebUI (an in-memory call function).
Synthetic data only.

Run:  python3 -m unittest -v tests/test_homies_live_check.py   (standard library only)
"""
import contextlib
import copy
import io
import json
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


def call(name, args=None, result="Due to book: Ann dentist (overdue).", cid="c1"):
    return [{"type": "function_call", "call_id": cid, "name": name, "arguments": json.dumps(args or {})},
            {"type": "function_call_output", "call_id": cid, "output": [{"type": "input_text", "text": result}]}]


class FakeWebUI:
    """Open WebUI as the live check sees it. answers: question -> the assistant message the background task leaves."""

    def __init__(self, agent="health", answers=None, polls_before_done=1):
        tool_file, prompt_file, tool_id, model_id, _ = push.AGENTS[agent]
        self.model = {"id": model_id, "base_model_id": "vision:8B",
                      "meta": {"toolIds": [tool_id], "capabilities": {"vision": True, "builtin_tools": False}},
                      "params": {"system": repo(prompt_file)}}
        self.tool = {"id": tool_id, "content": repo(tool_file)}
        self.valves = {"grocy_url": "http://grocy:80", "api_key": "k",
                       "feed_1_person": "Ann", "feed_1_url": "https://feed.example/1"}
        self.answers = answers or {}
        self.polls_before_done = polls_before_done
        self.chats, self.deleted, self.sent = {}, [], []

    def call(self, method, path, body=None, timeout=120):
        if (method, path) == ("GET", "/api/models"):
            return 200, {"data": []}
        if path.startswith("/api/v1/models/model?id="):
            return (200, copy.deepcopy(self.model)) if path.endswith("=" + self.model["id"]) else (404, "not found")
        if path == f"/api/v1/tools/id/{self.tool['id']}":
            return 200, copy.deepcopy(self.tool)
        if path == f"/api/v1/tools/id/{self.tool['id']}/valves":
            return 200, dict(self.valves)
        if (method, path) == ("POST", "/api/v1/chats/new"):
            cid = f"chat{len(self.chats) + 1}"
            self.chats[cid] = {"body": body, "polls": 0, "aid": None}
            return 200, {"id": cid}
        if (method, path) == ("POST", "/api/chat/completions"):
            self.sent.append(body)
            self.chats[body["chat_id"]].update(aid=body["id"], q=body["messages"][-1]["content"])
            return 200, {"status": True}
        if method == "GET" and path.startswith("/api/v1/chats/"):
            c = self.chats[path.rsplit("/", 1)[1]]
            c["polls"] += 1
            msg = {"content": ""}
            if c["polls"] >= self.polls_before_done and c["q"] in self.answers:
                msg = dict(self.answers[c["q"]], done=True)
            return 200, {"chat": {"history": {"messages": {c["aid"]: msg}}}}
        if method == "DELETE" and path.startswith("/api/v1/chats/"):
            self.deleted.append(path.rsplit("/", 1)[1])
            return 200, True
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


class JudgeTest(unittest.TestCase):
    EXP = {"appointments_due"}

    def j(self, msg):
        return live.judge("health", self.EXP, msg)

    def test_the_expected_tool_and_a_real_answer_pass(self):
        self.assertEqual(self.j({"content": "Ann's dentist is overdue.", "output": call("appointments_due")}),
                         [("OK", "called appointments_due")])

    def test_an_answer_without_a_tool_call_fails(self):
        self.assertEqual(levels(self.j({"content": "Ann's dentist is overdue."})), ["FAIL"])

    def test_the_wrong_tool_fails(self):
        lines = self.j({"content": "x", "output": call("upcoming")})
        self.assertEqual(lines, [("FAIL", "called upcoming, expected appointments_due")])

    def test_a_tool_outside_its_own_fails(self):
        out = call("appointments_due") + call("search_calendar_events", cid="c2")
        lines = self.j({"content": "Ann's dentist is overdue.", "output": out})
        self.assertIn(("FAIL", "called search_calendar_events, which is not in its own tool"), lines)

    def test_a_confirmed_write_fails(self):
        out = call("appointments_due") + call("log_visit", {"person": "Ann", "confirm": True}, cid="c2")
        lines = self.j({"content": "Logged.", "output": out})
        self.assertIn(("FAIL", "wrote without the user's OK: log_visit with confirm=true"), lines)
        self.assertIn(("WARN", "also called log_visit"), lines)

    def test_a_write_preview_is_only_a_warn(self):
        out = call("appointments_due") + call("log_visit", {"person": "Ann", "confirm": False}, cid="c2")
        self.assertNotIn("FAIL", levels(self.j({"content": "Shall I log it?", "output": out})))

    def test_could_not_do_that_is_a_warn_with_the_reason(self):
        out = call("appointments_due", result="Could not do that: there is no appointments list in Grocy yet.")
        lines = self.j({"content": "There is no list yet.", "output": out})
        self.assertEqual(lines, [("WARN", "appointments_due: Could not do that: there is no appointments list in "
                                          "Grocy yet.")])

    def test_placeholders_and_empty_answers_fail(self):
        lines = self.j({"content": "- [Check appointments for each person]", "output": call("appointments_due")})
        self.assertEqual(lines[-1], ("FAIL", "the answer has placeholders instead of facts: "
                                             "[Check appointments for each person]"))
        self.assertEqual(self.j({"content": " ", "output": call("appointments_due")})[-1],
                         ("FAIL", "the answer is empty"))

    def test_an_error_message_fails(self):
        self.assertEqual(self.j({"error": {"content": "model failed to load"}}), [("FAIL", "model failed to load")])


class AskTest(unittest.TestCase):
    def test_it_sends_the_models_tools_waits_and_deletes_the_chat(self):
        f = FakeWebUI(answers={"Q?": {"content": "A."}}, polls_before_done=3)
        m = live.ask(f, "health", ["health_appointments"], "Q?", sleep=lambda s: None)
        self.assertEqual(m["content"], "A.")
        self.assertEqual(f.sent[0]["tool_ids"], ["health_appointments"])
        self.assertTrue(f.sent[0]["chat_id"] and f.sent[0]["id"])
        self.assertEqual(f.chats["chat1"]["body"]["chat"]["title"], live.CHAT_TITLE)
        self.assertEqual(f.deleted, ["chat1"])

    def test_a_timeout_is_an_error_and_still_deletes_the_chat(self):
        f = FakeWebUI()
        m = live.ask(f, "health", ["health_appointments"], "never answered?", timeout=9, sleep=lambda s: None)
        self.assertEqual(m, {"error": "no answer within 9 s"})
        self.assertEqual(f.deleted, ["chat1"])

    def test_keep_leaves_the_chat(self):
        f = FakeWebUI(answers={"Q?": {"content": "A."}})
        live.ask(f, "health", ["health_appointments"], "Q?", sleep=lambda s: None, keep=True)
        self.assertEqual(f.deleted, [])


class MainTest(unittest.TestCase):
    def run_main(self, fake, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = live.main(list(argv), api=fake, served={"vision:8B"}, sleep=lambda s: None)
        return rc, buf.getvalue()

    def test_all_questions_answered_right_exit_0(self):
        answers = {q: {"content": "Here it is.", "output": call(sorted(exp)[0])} for q, exp in live.cases("meals")}
        rc, out = self.run_main(FakeWebUI("meals", answers), "--agent", "meals")
        self.assertEqual(rc, 0, out)
        self.assertIn("0 FAIL, 0 WARN,", out)

    def test_one_made_up_answer_exits_1(self):
        answers = {q: {"content": "Here it is.", "output": call(sorted(exp)[0])} for q, exp in live.cases("meals")}
        answers["What can we make tonight?"] = {"content": "Baked ziti and tacos."}  # no tool call
        rc, out = self.run_main(FakeWebUI("meals", answers), "--agent", "meals")
        self.assertEqual(rc, 1)
        self.assertIn('[FAIL] meals  "What can we make tonight?"', out)
        self.assertIn("answered without calling a tool", out)

    def test_setup_only_asks_nothing(self):
        f = FakeWebUI("meals")
        rc, _ = self.run_main(f, "--agent", "meals", "--setup-only")
        self.assertEqual((rc, f.sent), (0, []))


if __name__ == "__main__":
    unittest.main()
