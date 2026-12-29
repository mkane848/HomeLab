"""Unit tests for server/household/openwebui_home_pipe.py (Home, the agent on top of the Homies,
docs/homies.md). Open WebUI's own modules are replaced by fakes, so no server is needed.

What they hold Home to: it reads the router's reply strictly (anything but Homie names is "unsure"); a follow-up it
cannot place stays with the Homie that answered last; a question for several Homies is asked back, not answered;
the chosen Homie answers with only its own prompt, base model and tool; a tool the Homie does not own never runs;
every answer is tagged with who answered.

Run:  python3 -m unittest -v tests/test_openwebui_home_pipe.py   (standard library only; pydantic is stubbed when
it is not installed, as in tests/test_openwebui_grocy_tool.py)
"""
import asyncio
import functools
import json
import os
import sys
import types
import unittest

try:
    import pydantic  # noqa: F401
except ImportError:
    stub = types.ModuleType("pydantic")

    def Field(default=None, **_):
        return default

    class BaseModel:
        def __init__(self, **kw):
            for k in dir(type(self)):
                if not k.startswith("_"):
                    setattr(self, k, kw.get(k, getattr(type(self), k)))

    stub.Field, stub.BaseModel = Field, BaseModel
    sys.modules["pydantic"] = stub

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server", "household"))
import openwebui_grocy_tool as grocy  # noqa: E402
import openwebui_home_pipe as home  # noqa: E402


def run(coro):
    return asyncio.run(coro)


def said(text):
    return {"role": "assistant", "content": text}


def call(name, args, cid="c1"):
    return {"id": cid, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


class Routing(unittest.TestCase):
    def test_the_previous_homie_comes_from_the_last_tag(self):
        msgs = [{"role": "user", "content": "q"}, said("(Meals) Pasta."), {"role": "user", "content": "q"},
                said("(Health) Dentist is due."), {"role": "user", "content": "and Dana?"}]
        self.assertEqual(home.previous_homie(msgs), "health")
        self.assertIsNone(home.previous_homie([{"role": "user", "content": "hi"}]))
        self.assertIsNone(home.previous_homie([said("Is that for Household, Health or Meals?")]))

    def test_tags_are_taken_off_before_the_homie_sees_the_chat(self):
        msgs = [{"role": "system", "content": "Home's own"}, {"role": "user", "content": "(Meals) q"},
                said("(Meals) Pasta (fresh).")]
        self.assertEqual(home.strip_tags(msgs), [{"role": "user", "content": "(Meals) q"}, said("Pasta (fresh).")])

    def test_the_routers_reply_is_read_strictly(self):
        for text, want in [("meals", ("one", "meals")), ("Health.", ("one", "health")),
                           ("several: meals, health", ("several", ["meals", "health"])),
                           ("meals, health", ("several", ["meals", "health"])),  # the label dropped, as A3B does
                           ("household and health", ("several", ["household", "health"])),
                           ("meals, meals", ("one", "meals")),
                           ("I think meals", ("unsure", None)), ("unsure", ("unsure", None)),
                           ("", ("unsure", None)), (None, ("unsure", None)), ("recipes", ("unsure", None))]:
            self.assertEqual(home.parse_route(text), want, text)

    def test_a_clear_answer_picks_that_homie_even_mid_chat(self):
        self.assertEqual(home.choose(("one", "meals"), "health"), ("homie", "meals"))

    def test_a_follow_up_it_cannot_place_stays_with_the_last_homie(self):
        self.assertEqual(home.choose(("unsure", None), "health"), ("homie", "health"))

    def test_an_unplaced_first_question_is_asked_back(self):
        what, text = home.choose(("unsure", None), None)
        self.assertEqual(what, "ask")
        self.assertIn("Household", text)

    def test_a_question_for_several_homies_is_asked_back_not_answered(self):
        self.assertEqual(home.choose(("several", ["meals", "health"]), "meals"),
                         ("ask", "That covers Meals and Health. Which should I ask?"))


class Relay(unittest.TestCase):
    def setUp(self):
        self.ran = []

        async def due(person=""):
            self.ran.append(("due", person))
            return "Dentist is due for %s." % person
        self.tools = {"due": {"spec": {"name": "due", "parameters": {}}, "callable": due}}

    def scripted(self, *replies):
        seen = []

        async def complete(convo, specs):
            seen.append((list(convo), specs))
            return replies[len(seen) - 1]
        return complete, seen

    def test_a_plain_answer_is_returned_with_the_homies_prompt_first(self):
        complete, seen = self.scripted({"content": " Nothing is due. "})
        out = run(home.relay(complete, self.tools, "You are Health.", [{"role": "user", "content": "due?"}]))
        self.assertEqual(out, "Nothing is due.")
        self.assertEqual(seen[0][0][0], {"role": "system", "content": "You are Health."})
        self.assertEqual([s["function"]["name"] for s in seen[0][1]], ["due"])

    def test_a_tool_call_runs_and_its_result_goes_back(self):
        complete, seen = self.scripted({"content": "", "tool_calls": [call("due", {"person": "Dana"})]},
                                       {"content": "Dana's dentist is due."})
        out = run(home.relay(complete, self.tools, "", [{"role": "user", "content": "due?"}]))
        self.assertEqual(out, "Dana's dentist is due.")
        self.assertEqual(self.ran, [("due", "Dana")])
        self.assertEqual(seen[1][0][-1], {"role": "tool", "tool_call_id": "c1", "content": "Dentist is due for Dana."})

    def test_a_tool_the_homie_does_not_own_never_runs(self):
        complete, seen = self.scripted({"tool_calls": [call("record_purchase", {"product": "milk"})]},
                                       {"content": "I can't do that here."})
        run(home.relay(complete, self.tools, "", [{"role": "user", "content": "buy milk"}]))
        self.assertEqual(self.ran, [])
        self.assertIn("No tool named record_purchase", seen[1][0][-1]["content"])

    def test_a_write_waits_for_the_ok_through_home(self):
        # The real Household tool, its Grocy calls recorded, with the chat bound as Pipe.pipe binds it (__messages__).
        written, t = [], grocy.Tools()
        t._call = lambda method, path, body=None: [{"id": 14, "name": "Test milk"}] if method == "GET" else written.append(body)
        steps = [{"tool_calls": [call("add", {"product": "milk", "confirm": True})]}, {"content": "Add milk?"}]
        chat = [{"role": "user", "content": "ok, add milk"}]
        for writes in (0, 1):
            convo = home.strip_tags(chat)
            add = functools.partial(t.add_to_shopping_list, __messages__=convo)
            complete, _ = self.scripted(*steps)
            out = run(home.relay(complete, {"add": {"spec": {"name": "add"}, "callable": add}}, "", convo))
            self.assertEqual(len(written), writes)
            chat += [said("(Household) " + out), {"role": "user", "content": "yes"}]
        self.assertEqual(chat[1]["content"], "(Household) Add milk?\n\nThis would add 1 x Test milk to the shopping list.")

    def test_an_answer_that_repeats_the_change_does_not_get_it_twice(self):
        shown = "This would add 2 x Milk. Nothing written yet. Show the user that."
        for answer in ("**This would add 2 x Milk.** OK?", "this would add 2 x milk.\nOK?"):
            self.assertEqual(home.with_previews(answer, [shown, "Milk: 2 in stock."]), answer)

    def test_a_failing_tool_is_reported_to_the_model(self):
        async def broken():
            raise ValueError("Grocy is down")
        complete, seen = self.scripted({"tool_calls": [call("due", {})]}, {"content": "Grocy is down."})
        run(home.relay(complete, {"due": {"spec": {"name": "due"}, "callable": broken}}, "", []))
        self.assertEqual(seen[1][0][-1]["content"], "Could not do that: Grocy is down")

    def test_a_homie_that_never_stops_calling_tools_is_cut_off(self):
        loop = {"tool_calls": [call("due", {})]}
        complete, seen = self.scripted(*([loop] * home.MAX_ROUNDS))
        out = run(home.relay(complete, self.tools, "", []))
        self.assertIn("could not finish", out)
        self.assertEqual(len(seen), home.MAX_ROUNDS)


class Pipe(unittest.TestCase):
    """Pipe.pipe wired to fake Open WebUI modules: which model, prompt and tools each step gets."""

    def setUp(self):
        self.calls, self.tool_requests = [], []
        self.router_reply = "health"
        homies = {
            "household": ("qwen3-vl:A3B", "You are Household.", ["grocy_household_tracker"]),
            "health": ("qwen3-vl:A3B", "You are Health.", ["health_appointments"]),
            "meals": ("qwen3-vl:A3B", "You are Meals.", ["meals_recipes"]),
        }
        self.installed = dict(homies)
        test = self

        class Dumpable:
            def __init__(self, d):
                self.d = d

            def model_dump(self):
                return dict(self.d)

        class Models:
            @staticmethod
            async def get_model_by_id(mid):
                if mid not in test.installed:
                    return None
                base, system, tools = test.installed[mid]
                return types.SimpleNamespace(base_model_id=base, params=Dumpable({"system": system}),
                                             meta=Dumpable({"toolIds": tools}))

        class Users:
            @staticmethod
            async def get_user_by_id(uid):
                return types.SimpleNamespace(id=uid, role="user")

        async def generate_chat_completion(request, form, user, bypass_filter=False):
            test.calls.append(form)
            if form["messages"][0]["content"].startswith("You route"):
                return {"choices": [{"message": {"content": test.router_reply}}]}
            return {"choices": [{"message": {"content": "Dentist is due."}}]}

        async def get_tools(request, tool_ids, user, extra):
            test.tool_requests.append((list(tool_ids), extra["__messages__"]))
            return {}

        mods = {"open_webui": types.ModuleType("open_webui"), "open_webui.models": types.ModuleType("m"),
                "open_webui.models.models": types.SimpleNamespace(Models=Models),
                "open_webui.models.users": types.SimpleNamespace(Users=Users),
                "open_webui.utils": types.ModuleType("u"),
                "open_webui.utils.chat": types.SimpleNamespace(generate_chat_completion=generate_chat_completion),
                "open_webui.utils.tools": types.SimpleNamespace(get_tools=get_tools)}
        self.saved = {k: sys.modules.get(k) for k in mods}
        sys.modules.update(mods)

    def tearDown(self):
        for k, v in self.saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v

    def ask(self, *messages):
        return run(home.Pipe().pipe({"messages": list(messages)}, {"id": "u1"}))

    def test_the_chosen_homie_answers_with_only_its_own_prompt_and_tool_and_is_tagged(self):
        out = self.ask({"role": "user", "content": "What is due to book?"})
        self.assertEqual(out, "(Health) Dentist is due.")
        self.assertEqual([ids for ids, _ in self.tool_requests], [["health_appointments"]])
        answer = self.calls[-1]
        self.assertEqual(answer["model"], "qwen3-vl:A3B")
        self.assertEqual(answer["messages"][0], {"role": "system", "content": "You are Health."})

    def test_the_homies_prompt_gets_todays_date(self):
        self.installed["health"] = ("qwen3-vl:A3B", "Today is {{CURRENT_WEEKDAY}}, {{CURRENT_DATE}}.", ["health_appointments"])
        today = home.dt.date.today()
        self.ask({"role": "user", "content": "due?"})
        self.assertEqual(self.calls[-1]["messages"][0]["content"], f"Today is {today:%A}, {today.isoformat()}.")
        browser = {"variables": {"{{CURRENT_DATE}}": "2026-12-31", "{{CURRENT_WEEKDAY}}": "Thursday"}}
        run(home.Pipe().pipe({"messages": [{"role": "user", "content": "due?"}]}, {"id": "u1"}, __metadata__=browser))
        self.assertEqual(self.calls[-1]["messages"][0]["content"], "Today is Thursday, 2026-12-31.")

    def test_routing_is_asked_at_temperature_zero_with_only_the_last_question(self):
        self.ask({"role": "user", "content": "q1"}, said("(Meals) Pasta."), {"role": "user", "content": "q2"})
        route = self.calls[0]
        self.assertEqual(route["temperature"], 0)
        self.assertEqual(route["messages"][1:], [{"role": "user", "content": "q2"}])
        self.assertIn("The helper that answered last: Meals.", route["messages"][0]["content"])

    def test_the_homie_sees_the_chat_without_home_tags(self):
        self.router_reply = "unsure"
        out = self.ask({"role": "user", "content": "due?"}, said("(Health) Dentist."), {"role": "user", "content": "yes"})
        self.assertTrue(out.startswith("(Health) "))
        self.assertEqual(self.tool_requests[0][1][1], said("Dentist."))

    def test_a_question_for_several_homies_runs_no_homie(self):
        self.router_reply = "meals, health"
        self.assertEqual(self.ask({"role": "user", "content": "dinner and dentist?"}),
                         "That covers Meals and Health. Which should I ask?")
        self.assertEqual(self.tool_requests, [])
        self.assertEqual(len(self.calls), 1)

    def test_a_homie_that_is_not_installed_is_said_so(self):
        del self.installed["meals"]
        self.router_reply = "meals"
        self.assertEqual(self.ask({"role": "user", "content": "dinner?"}), "Meals is not installed here.")
        self.assertEqual(self.tool_requests, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
