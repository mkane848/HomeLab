"""Unit tests for server/household/homies_live_check.py against a fake Open WebUI (an in-memory call function).
Synthetic data only.

Run:  python3 -m unittest -v tests/test_homies_live_check.py   (standard library only)
"""
import contextlib
import copy
import io
import json
import os
import re
import sys
import types
import unittest
from unittest import mock

HOUSEHOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server", "household")
sys.path[:0] = [HOUSEHOLD, os.path.dirname(os.path.abspath(__file__))]
import homies_live_check as live  # noqa: E402
import openwebui_push as push  # noqa: E402
import test_openwebui_grocy_tool as gfx  # noqa: E402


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
            self.chats[body["chat_id"]].update(aid=body["id"], q=body["user_message"]["content"], polls=0)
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

    def test_the_answer_is_read_again_after_it_is_done(self):
        f = FakeWebUI(answers={"Q?": {"content": "It is saved."}})

        def sleep(_):
            if f.chats["chat1"]["polls"]:
                f.answers["Q?"]["content"] = "Nothing is saved yet."
        self.assertEqual(live.ask(f, "health", ["t"], "Q?", sleep=sleep)["content"], "Nothing is saved yet.")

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
        self.assertIn('[FAIL] meals     "What can we make tonight?"', out)
        self.assertIn("answered without calling a tool", out)

    def test_all_three_homies_are_the_default(self):
        with mock.patch.object(live, "check_setup", return_value=([("OK", "x")], None)) as setup:
            self.run_main(FakeWebUI())
        self.assertEqual([c.args[1] for c in setup.call_args_list], ["household", "health", "meals"])

    def test_setup_only_asks_nothing(self):
        f = FakeWebUI("meals")
        rc, _ = self.run_main(f, "--agent", "meals", "--setup-only")
        self.assertEqual((rc, f.sent), (0, []))


class FakeChat:
    """Open WebUI for the save round: keeps the chat as the real one does (messages linked by parentId, tool results in
    `output`), runs the real Household tool against the fake Grocy, and the real saved check on each answer. play:
    message number -> what the model does instead of behaving ("early": skips the preview's OK, "claim": says saved
    without a call, "silent": no claim and no call, "hang": never answers, "unshown": no preview in the answer,
    "denies": saves and says it did not, "padded": a line break too many)."""

    def __init__(self, grocy, play=None, checked=True):
        self.t = gfx.tool.Tools()
        self.t.valves.grocy_url, self.t.valves.api_key = grocy.url, gfx.KEY
        self.play, self.checked, self.n = play or {}, checked, 0
        self.msgs, self.paths = {}, []

    def history(self, mid):
        out = []
        while mid:
            out.insert(0, self.msgs[mid])
            mid = self.msgs[mid]["parentId"]
        return out

    def answer(self, said, chat, how):
        seen = [m for msg in chat for m in ([msg] if msg["role"] == "user" else
                [{"role": "tool", "content": r} for r in live.check.results_of([msg])] + [msg])]
        if said != "OK":
            self.add, self.what = said.startswith("Add"), said.split(" ", 1)[1].split(" to the ")[0].split(" off ")[0]
        fn = self.t.add_to_shopping_list if self.add else self.t.remove_from_shopping_list
        if how == "claim":
            return "It has been added to the shopping list.", []
        if how == "silent":
            return "Sure.", []
        if how == "early":  # a tool without rule 2
            return "Done.", call(fn.__name__, result=gfx.run(fn(self.what, confirm=True)))
        said_by_tool = gfx.run(fn(self.what, confirm=said == "OK", __messages__=seen))
        text = said_by_tool.split(" Nothing written")[0]
        text = {"unshown": "Shall I?", "denies": live.check.NOTE}.get(how, text)
        text += "\n" if how == "padded" else ""
        return text, call(fn.__name__, {"confirm": said == "OK"}, said_by_tool)

    def call(self, method, path, body=None, timeout=120):
        self.paths.append((method, path))
        if (method, path) == ("POST", "/api/v1/chats/new"):
            return 200, {"id": "c1"}
        if (method, path) == ("POST", "/api/chat/completions"):
            u, aid, self.n = body["user_message"], body["id"], self.n + 1
            how = self.play.get(self.n)
            self.msgs[u["id"]] = dict(u)
            chat = self.history(u["id"])
            m = {"id": aid, "parentId": u["id"], "role": "assistant", "done": how != "hang", "content": ""}
            if how != "hang":
                m["content"], m["output"] = self.answer(u["content"], chat, how)
                if self.checked:
                    old, last = m["content"], copy.deepcopy(m)
                    live.check.Filter().outlet({"messages": [*copy.deepcopy(chat), last]})
                    if last["content"] != old:
                        m = dict(last, originalContent=old)
            self.msgs[aid] = m
            return 200, {"status": True}
        if method == "GET":
            return 200, {"chat": {"history": {"messages": copy.deepcopy(self.msgs)}}}
        return 200, True


class SaveRoundTest(unittest.TestCase):
    """One real save, with the real tool and the real saved check; only Open WebUI, the model and Grocy are fakes."""

    def setUp(self):
        self.g = gfx.FakeGrocy()
        self.addCleanup(self.g.close)
        self.milk = {"id": 7, "shopping_list_id": 1, "product_id": 14, "amount": 3, "note": "", "done": 0}
        self.g.objects["shopping_list"] = [dict(self.milk)]

    def go(self, sleep=lambda s: None, **kw):
        self.chat = FakeChat(self.g, **kw)
        grocy = live.grocy_import.Grocy(self.g.url, gfx.KEY, True)
        out = live.save_round(self.chat, grocy, "household", ["t"], timeout=6, sleep=sleep)
        self.assertEqual(self.chat.paths[-1], ("DELETE", "/api/v1/chats/c1"))
        return out

    def assert_restored(self):
        self.assertEqual(self.g.objects["shopping_list"], [self.milk])

    def fails(self, out):
        return [m for lvl, m in out if lvl == "FAIL"]

    def test_it_is_shown_saved_after_the_ok_and_taken_off_again(self):
        out = self.go()
        self.assertEqual(levels(out), ["OK"] * 4, out)
        self.assertEqual([c[1] for c in self.g.posts()],
                         ["/api/stock/shoppinglist/add-product", "/api/stock/shoppinglist/remove-product"])
        self.assertEqual(self.g.posts()[0][2]["product_id"], 11)  # Test bread: milk is listed, mangoes is longer
        self.assert_restored()

    def test_a_write_before_the_ok_fails_and_is_put_back(self):
        out = self.go(play={1: "early"})
        self.assertIn("the list changed before the OK", self.fails(out)[0])
        self.assertIn(("WARN", "took Test bread off the shopping list directly in Grocy"), out)
        self.assert_restored()

    def test_a_false_saved_fails_when_no_check_corrects_it(self):
        out = self.go(play={2: "claim"}, checked=False)
        self.assertIn("the answer says it is done", self.fails(out)[0])
        self.assert_restored()

    def test_a_corrected_false_saved_gets_a_second_ok(self):
        out = self.go(play={2: "claim"})
        self.assertEqual(self.fails(out), [])
        self.assertTrue(any('the saved check changed "It has been added to the shopping list." to "**Nothing is' in m
                            for _, m in out), out)
        self.assertEqual(levels(out).count("WARN"), 1)
        self.assertEqual(len(self.g.posts()), 2)
        self.assert_restored()

    def test_a_real_save_that_the_answer_denies_fails(self):
        self.assertIn("the answer denies it", self.fails(self.go(play={2: "denies"}, checked=False))[0])
        self.assert_restored()

    def test_white_space_the_check_trims_is_not_a_correction(self):
        self.assertEqual(self.go(play={2: "padded", 4: "padded"}), self.go())

    def test_two_oks_and_nothing_saved_fails(self):
        self.assertIn("two OKs and still not saved", self.fails(self.go(play={2: "silent", 3: "silent"}))[0])
        self.assert_restored()

    def test_a_change_that_is_not_shown_fails(self):
        self.assertIn("does not show the change", self.fails(self.go(play={1: "unshown"}, checked=False))[0])

    def test_an_answer_that_never_comes_is_stopped_and_the_list_put_back(self):
        out = self.go(play={3: "hang"})  # the product is on the list by then
        self.assertIn("no answer within 6 s", self.fails(out)[0])
        self.assertIn(("POST", "/api/tasks/chat/c1/stop"), self.chat.paths)
        self.assert_restored()

    def test_grocy_gone_part_way_names_the_product_left_behind(self):
        def sleep(_):
            if self.chat.n == 3:
                self.g.fail = (500, "gone")
        self.assertIn("Test bread may still be on the shopping list, take it off by hand",
                      self.fails(self.go(sleep))[-1])

    def test_a_line_someone_else_added_to_is_left_alone(self):
        def sleep(_):
            if self.chat.n == 3:
                self.g.objects["shopping_list"][-1]["amount"] = 2
        out = self.go(sleep, play={3: "hang"})
        self.assertIn("someone else may have added it too", self.fails(out)[-1])
        self.assertEqual(self.g.objects["shopping_list"][-1]["amount"], 2)

    def test_a_change_to_another_line_is_reported(self):
        def sleep(_):
            self.g.objects["shopping_list"][0]["amount"] = 5
        self.assertIn("another line of the shopping list changed", self.go(sleep)[-1][1])

    def test_main_runs_it_with_the_tools_own_grocy_key(self):
        setup, chat = FakeWebUI("household"), FakeChat(self.g)
        setup.valves["api_key"] = gfx.KEY
        api = types.SimpleNamespace(call=lambda method, path, *a, **kw: (
            chat if "/chat" in path else setup).call(method, path, *a, **kw))
        for argv, writes in ([], 0), (["--save", "--grocy-url", self.g.url], 2):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), mock.patch.object(live, "cases", lambda *a: []):
                rc = live.main(["--agent", "household", *argv], api=api, served={"vision:8B"}, sleep=lambda s: None)
            self.assertEqual((rc, len(self.g.posts())), (0, writes), buf.getvalue())
        self.assertEqual({c[3] for c in self.g.calls}, {gfx.KEY})
        self.assertNotIn(gfx.KEY, buf.getvalue())
        self.assert_restored()

    def test_the_product_is_on_no_list_and_its_name_means_only_itself(self):
        def pick(*names, **kw):
            p = live.pick_product([dict({"id": i, "name": n, "active": 1}, **kw) for i, n in enumerate(names)],
                                  {1: {"product_id": "0"}})
            return p and p["name"]
        self.assertEqual(pick("Salt", "Rice", "Brown rice", "Oat milk"), "Oat milk")
        self.assertIsNone(pick("Salt", "Tea, green", "7 up"))
        self.assertIsNone(pick("Salt", "Oat milk", active=0))


class WritesTest(unittest.TestCase):
    def test_writes_names_every_function_that_takes_confirm(self):
        for agent, names in live.WRITES.items():
            code = repo(push.AGENTS[agent][0])
            self.assertEqual(set(re.findall(r"^    async def (\w+)\([^)]*\bconfirm: bool", code, re.M)), names, agent)

    def test_save_needs_the_household_agent(self):
        for argv in (["--save", "--agent", "meals"], ["--save", "--setup-only"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                live.main(argv, api=FakeWebUI(), served=set())


if __name__ == "__main__":
    unittest.main()
