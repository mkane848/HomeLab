"""
title: Home
author: HomeLab
version: 0.1.2
description: One chat for the household. Picks Household, Health or Meals for each question and lets that Homie answer with its own prompt and its own tool.
"""
# The overall agent of docs/homies.md ("Later"), planned with the owner on 2026-12-16: the routing workflow of
# Anthropic's "Building effective agents". Design: docs/homies.md.
#
# An Open WebUI Pipe: the function shows up as a model, "Home". Open WebUI attaches a model's tools only to a request
# that comes from a chat window (process_chat_payload), so asking the Homie's model from here would run none of its
# tools. Instead Home loads the chosen Homie's own tool through Open WebUI's loader (its Valves and access rules
# apply) and runs the question-and-tool loop itself, on the Homie's base model, with the Homie's prompt. Home holds
# no tool of its own and never mixes two Homies' tools in one request.
#
# The logic is in plain functions (previous_homie, parse_route, choose, relay) so the tests can drive it without Open
# WebUI; Pipe.pipe only wires them to Open WebUI.
import datetime as dt
import json
import re

from pydantic import BaseModel, Field

HOMIES = {"household": "Household", "health": "Health", "meals": "Meals"}
TAG_RE = re.compile(r"^\((%s)\)\s*" % "|".join(HOMIES.values()))
PREVIEW_END = re.compile(r"\bNothing (?:is )?written\b")  # a write tool's preview: what it would write, then this
MAX_ROUNDS = 6  # tool rounds per answer; a Homie that needs more is stuck, not busy

ROUTER_PROMPT = """You route a household's questions to one helper. Reply with one line and nothing else.
- household: what is in the house and where it is kept, stock, purchases and receipts, the shopping list, chores.
- health: medical, dental and eye appointments: what is due to book, what is coming up, when someone was last seen, whether a day is free.
- meals: what to cook, recipes, the meal plan, what to buy for the plan.
Reply with exactly one of:
household
health
meals
several: <two or more of household, health, meals, comma-separated>
unsure
The helper that answered last: {previous}. If the message carries on that conversation (an answer to its question, a yes or no, "and the other one?"), reply with that helper."""


def previous_homie(messages):
    """The Homie that answered last in this chat, from the tag Home puts on every reply; None for a new chat."""
    for m in reversed(messages):
        if m.get("role") == "assistant":
            hit = TAG_RE.match(content_text(m))
            if hit:
                return {v: k for k, v in HOMIES.items()}[hit.group(1)]
    return None


def content_text(message):
    c = message.get("content") or ""
    if isinstance(c, list):  # a message with an image: [{type: text, text}, {type: image_url, ...}]
        return " ".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
    return c


def strip_tags(messages):
    """The conversation as the Homie should see it: Home's tags off its replies, Home's own system prompt dropped."""
    out = []
    for m in messages:
        if m.get("role") == "system":
            continue
        if m.get("role") == "assistant" and isinstance(m.get("content"), str):
            m = {**m, "content": TAG_RE.sub("", m["content"], count=1)}
        out.append(m)
    return out


def fill_dates(system, variables=None):
    """A Homie's prompt with today's date in it. Open WebUI fills these in for a chat with the Homie's own model; Home
    asks the base model itself, so it does the same: the browser's values where the chat has them, else this clock."""
    today = dt.date.today()
    values = {"{{CURRENT_DATE}}": today.isoformat(), "{{CURRENT_WEEKDAY}}": today.strftime("%A")}
    for name, value in values.items():
        system = (system or "").replace(name, str((variables or {}).get(name) or value))
    return system


def with_previews(answer, results):
    """The Homie's answer, plus any change its tools showed that the answer does not repeat word for word. Home keeps
    only the answer in the chat, and a Homie's tool writes only what the chat shows was put to the user first."""
    def flat(text):
        return " ".join(re.sub(r"[*_`]", "", text).lower().split())
    for r in results:
        end = PREVIEW_END.search(r)
        if end and flat(r[:end.start()]) not in flat(answer):
            answer += "\n\n" + r[:end.start()].strip()
    return answer.strip()


def parse_route(text):
    """The router's reply -> ("one", id), ("several", [ids]) or ("unsure", None). Anything else is unsure."""
    line = (text or "").strip().lower().splitlines()[0].strip(" .`*") if (text or "").strip() else ""
    # The model often drops the "several:" label and answers "meals, health" (qwen3-vl:A3B, 2026-12-17), so a line
    # made only of Homie names counts; a line with any other word ("I think meals") is unsure.
    words = [w for w in re.split(r"[\s,:;/&+]+", line) if w and w not in ("several", "and")]
    if not words or any(w not in HOMIES for w in words):
        return "unsure", None
    ids = list(dict.fromkeys(words))
    return ("one", ids[0]) if len(ids) == 1 else ("several", ids)


def choose(route, previous):
    """Which Homie answers, or the question Home asks instead: ("homie", id) or ("ask", text)."""
    kind, value = route
    if kind == "one":
        return "homie", value
    if kind == "unsure" and previous:
        return "homie", previous  # a follow-up the router could not place stays where it was
    if kind == "several":
        names = [HOMIES[i] for i in value]
        return "ask", "That covers %s. Which should I ask?" % (", ".join(names[:-1]) + " and " + names[-1])
    return "ask", "Is that for Household (the house, stock, shopping, chores), Health (appointments) or Meals (cooking and the meal plan)?"


async def relay(complete, tools, system, messages):
    """Run one Homie: its prompt, the conversation, its tools; call tools until it answers in words.
    complete(messages, specs) -> an OpenAI chat completion message dict; tools: name -> {"spec", "callable"}."""
    convo = ([{"role": "system", "content": system}] if system else []) + list(messages)
    results = []
    specs = [{"type": "function", "function": t["spec"]} for t in tools.values()]
    for _ in range(MAX_ROUNDS):
        msg = await complete(convo, specs)
        calls = msg.get("tool_calls") or []
        if not calls:
            return with_previews((msg.get("content") or "").strip(), results)
        convo.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": calls})
        for call in calls:
            fn = call.get("function") or {}
            name = fn.get("name", "")
            if name not in tools:  # only the chosen Homie's own tool can run
                result = "No tool named %s here." % name
            else:
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                    result = await tools[name]["callable"](**(args if isinstance(args, dict) else {}))
                except Exception as e:  # noqa: BLE001 - the model sees the failure and can say so
                    result = "Could not do that: %s" % e
            results.append(str(result))
            convo.append({"role": "tool", "tool_call_id": call.get("id", ""), "content": str(result)})
    return "I could not finish that in %d steps. Please ask again more simply." % MAX_ROUNDS


class Pipe:
    class Valves(BaseModel):
        router_model: str = Field("", description="Model that picks the Homie; empty means the Household model's base model")

    def __init__(self):
        self.valves = self.Valves()

    async def pipe(self, body: dict, __user__: dict, __request__=None, __metadata__: dict = None,
                   __event_emitter__=None, __event_call__=None, __chat_id__=None, __message_id__=None):
        from open_webui.models.models import Models
        from open_webui.models.users import Users
        from open_webui.utils.chat import generate_chat_completion
        from open_webui.utils.tools import get_tools

        user = await Users.get_user_by_id(__user__["id"])
        messages = body.get("messages") or []
        homies = {}
        for hid in HOMIES:
            m = await Models.get_model_by_id(hid)
            if m is not None:
                homies[hid] = m
        if not homies:
            return "No Homie is installed (Household, Health or Meals)."

        async def complete(model, convo, specs=None, **settings):
            form = {"model": model, "messages": convo, "stream": False, **settings}
            if specs:
                form["tools"] = specs
            res = await generate_chat_completion(__request__, form, user, bypass_filter=True)
            if hasattr(res, "body"):
                res = json.loads(res.body)
            if not isinstance(res, dict) or not res.get("choices"):
                raise RuntimeError("the model gave no answer: %s" % str(res)[:200])
            return res["choices"][0]["message"]

        previous = previous_homie(messages)
        router = self.valves.router_model or (homies.get("household") or next(iter(homies.values()))).base_model_id
        last = content_text(next((m for m in reversed(messages) if m.get("role") == "user"), {}))
        asked = await complete(router, [{"role": "system", "content": ROUTER_PROMPT.format(
            previous=HOMIES.get(previous, "none"))}, {"role": "user", "content": last}], temperature=0)  # same question, same Homie
        what, value = choose(parse_route(asked.get("content")), previous)
        if what == "homie" and value not in homies:
            what, value = "ask", "%s is not installed here." % HOMIES[value]
        if what == "ask":
            return value

        model = homies[value]
        params = model.params.model_dump() if model.params else {}
        meta = model.meta.model_dump() if model.meta else {}
        convo = strip_tags(messages)
        extra = {"__user__": __user__, "__messages__": convo, "__request__": __request__,
                 "__metadata__": __metadata__ or {}, "__event_emitter__": __event_emitter__,
                 "__event_call__": __event_call__, "__chat_id__": __chat_id__, "__message_id__": __message_id__,
                 "__model__": {"id": value}}
        tools = await get_tools(__request__, list(meta.get("toolIds") or []), user, extra)
        answer = await relay(lambda c, s: complete(model.base_model_id, c, s), tools,
                             fill_dates(params.get("system"), (__metadata__ or {}).get("variables")), convo)
        return "(%s) %s" % (HOMIES[value], answer)
