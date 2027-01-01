#!/usr/bin/env python3
"""The Homies' live check: are they installed right, and do they answer from Grocy (and save) through Open WebUI?

Runbooks: docs/household/health-agent.md and meals-agent.md ("The live check"). It replaces asking each Homie its
questions by hand after an install or a `git pull` + openwebui_push.py. Run it on the server:

  python3 -I server/household/homies_live_check.py                 # all three Homies
  python3 -I server/household/homies_live_check.py --agent meals   # one
  python3 -I server/household/homies_live_check.py -v              # also print each answer's first line
  python3 -I server/household/homies_live_check.py --agent household --save   # also one real save: it WRITES to Grocy

Two parts, per Homie, and a third only with --save:
  1. Setup, read from Open WebUI's API: the workspace model exists, its base model is one the server's llama-server
     serves, it has its own tool and no other, the tool's code and the prompt match this repo, and the tool's Grocy
     Valves are set (Health: and whether its calendar feeds are).
  2. Questions it is built for, each read-only, sent the way the chat page sends them: a temporary chat titled
     "homies live check" is made, the message runs as Open WebUI's background task (so Open WebUI itself calls the
     tools against the real Grocy), the answer is read back from the chat, and the chat is deleted. A question passes
     when the model called the expected tool, the tool ran, nothing was written (no call with confirm=true), and the
     answer is real text (not empty, not "[Check ...]" placeholders). A tool that answers "Could not do that: ..." is
     a WARN with its reason: usually data that is not there yet (no recipes, no appointment list).
  3. --save: in one chat with Household, "Add <product> to the shopping list.", "OK", "Take <product> off the shopping
     list.", "OK", with a product that is on no list. After each message the list is read from Grocy itself: it must
     not change before the OK, and must change after it. An OK that saved nothing is a WARN when the answer says so
     (OK is then said once more) and a FAIL when it claims the change. Whatever happens, the one line this added is
     taken off again; if that is not possible, a FAIL names the product.

Whether an answer is *right* against known data is the job of tests/homies_eval.py (fake Grocy, scored); this checks
the installed system end to end. Exit 0: no FAIL. 1: a FAIL. 2: usage, or Open WebUI or the engine unreachable.
With --save, Grocy is read with the key in the tool's own Valves, at --grocy-url.
Keys: Open WebUI's from ~/.config/household/openwebui-api-key (or OPENWEBUI_API_KEY), the engine's as
openwebui_push.py reads it. Neither is printed. Standard library only.
"""
import argparse
import contextlib
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grocy_import  # noqa: E402
import openwebui_push as push  # noqa: E402
import openwebui_saved_check as check  # noqa: E402

CHAT_TITLE = "homies live check"
# agent -> tools that write when called with confirm=true (each also has a preview with confirm false)
WRITES = {"household": {"add_to_shopping_list", "remove_from_shopping_list", "record_purchase", "undo_last_purchase",
                        "save_receipt_code", "record_receipt", "complete_chore"},
          "health": {"log_visit", "add_kind"},
          "meals": {"plan_meal", "shopping_for", "add_recipe"}}
# Open WebUI capabilities that would hand the model tools beyond its own (built-ins such as calendar search, the web,
# code, memory). A Homie gets its own tool and nothing else (runbooks, step 3).
EXTRA_TOOLS = ("builtin_tools", "web_search", "code_interpreter", "terminal", "memory", "image_generation")
PLACEHOLDER = re.compile(r"\[(check|after|insert|todo|look up|retrieve)\b[^\]]*\]", re.I)


def next_saturday(today=None):
    today = today or dt.date.today()
    return today + dt.timedelta(days=(5 - today.weekday()) % 7 or 7)


def own_functions(agent, repo=HERE):
    """The functions a Homie's own tool gives the model: its public async methods, from the repo's tool file."""
    with open(os.path.join(repo, push.AGENTS[agent][0]), encoding="utf-8") as f:
        return set(re.findall(r"^    async def ([a-z]\w*)\(", f.read(), re.M))


def cases(agent, today=None):
    """(question, the tools that answer it). Read-only questions: none asks for a write, none says OK."""
    if agent == "household":
        return [("What's on the shopping list?", {"shopping_list"}),
                ("Which chores are due this week?", {"chores_due"})]
    if agent == "health":
        return [("What appointments are due to book?", {"appointments_due"}),
                ("What appointments are coming up?", {"upcoming"}),
                (f"Is {next_saturday(today).isoformat()} free?", {"check_clash"})]
    return [("What can we make tonight?", {"what_can_we_make"}),
            ("What's on the meal plan this week?", {"week_plan"}),
            ("What do we need from Aldi for this week's plan?", {"shopping_for"})]


class Api:
    """Open WebUI's API. call() returns (status, json); an HTTP error is a status, not an exception."""

    def __init__(self, base, key, opener=urllib.request.urlopen):
        self.base, self.key, self.opener = base.rstrip("/"), key, opener

    def call(self, method, path, body=None, timeout=120):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("Authorization", "Bearer " + self.key)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with self.opener(req, timeout=timeout) as r:
                return r.status, json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")[:300]


# ---------------------------------------------------------------- 1. setup

def check_setup(api, agent, served, repo=HERE):
    """[(level, message)] for one Homie's install. level: OK, WARN or FAIL. Returns the tool ids too (None: stop)."""
    tool_file, prompt_file, tool_id, model_id, _ = push.AGENTS[agent]
    out = []
    code, model = api.call("GET", f"/api/v1/models/model?id={model_id}")
    if code != 200 or not isinstance(model, dict):
        return [("FAIL", f"model {model_id} is not in Open WebUI (HTTP {code}): runbook step 3")], None
    base = model.get("base_model_id")
    if base in served:
        out.append(("OK", f"base model {base} is served by the server's llama-server"))
    else:
        out.append(("FAIL", f"base model {base!r} is not served by the server's llama-server"))
    tool_ids = list((model.get("meta") or {}).get("toolIds") or [])
    if tool_ids == [tool_id]:
        out.append(("OK", f"has its own tool {tool_id} and no other"))
    else:
        out.append(("FAIL", f"tools are {tool_ids}, expected only [{tool_id!r}]"))
    caps = (model.get("meta") or {}).get("capabilities") or {}
    on = [c for c in EXTRA_TOOLS if caps.get(c)]
    if on:
        out.append(("FAIL", f"capabilities that give it tools beyond its own are on: {', '.join(on)}"))
    else:
        out.append(("OK", "no built-in tools, web search, code or memory"))
    with open(os.path.join(repo, prompt_file), encoding="utf-8") as f:
        prompt = f.read()
    if ((model.get("params") or {}).get("system") or "").strip() == prompt.strip():
        out.append(("OK", "prompt matches the repo"))
    else:
        out.append(("WARN", f"prompt differs from the repo: openwebui_push.py --agent {agent} --apply"))

    code, tool = api.call("GET", f"/api/v1/tools/id/{tool_id}")
    if code != 200 or not isinstance(tool, dict):
        out.append(("FAIL", f"tool {tool_id} is not in Open WebUI (HTTP {code}): runbook step 3"))
        return out, None
    with open(os.path.join(repo, tool_file), encoding="utf-8") as f:
        code_text = f.read()
    have, want = push.version_of(tool.get("content") or ""), push.version_of(code_text)
    if (tool.get("content") or "").strip() == code_text.strip():
        out.append(("OK", f"tool code matches the repo ({want})"))
    else:
        out.append(("WARN", f"tool code differs from the repo ({have} installed, {want} in the repo): "
                            f"openwebui_push.py --agent {agent} --apply"))
    code, valves = api.call("GET", f"/api/v1/tools/id/{tool_id}/valves")
    valves = valves if isinstance(valves, dict) else {}
    missing = [v for v in ("grocy_url", "api_key") if not valves.get(v)]
    if missing:
        out.append(("FAIL", f"tool Valves not set: {', '.join(missing)} (runbook step 3/4)"))
    else:
        out.append(("OK", "Grocy Valves are set"))
    if agent == "health":
        feeds = [n for n in ("1", "2") if valves.get(f"feed_{n}_url") and valves.get(f"feed_{n}_person")]
        if feeds:
            out.append(("OK", f"{len(feeds)} calendar feed(s) set"))
        else:
            out.append(("WARN", "no calendar feed set: 'coming up' and 'is a day free' have nothing to read "
                                "(runbook step 4)"))
    return out, tool_ids


# ---------------------------------------------------------------- 2. questions

def new_chat(api, model_id):
    """(the id of a new, empty chat, None), or (None, why not)."""
    code, chat = api.call("POST", "/api/v1/chats/new", {"chat": {
        "title": CHAT_TITLE, "models": [model_id], "history": {"messages": {}, "currentId": None}, "messages": []}})
    if code != 200 or not isinstance(chat, dict) or not chat.get("id"):
        return None, f"could not create a chat (HTTP {code})"
    return chat["id"], None


def say(api, model_id, tool_ids, cid, text, parent=None, timeout=240, sleep=time.sleep):
    """Send one message as the chat page does and wait for the background task: the assistant message, with its id.
    parent: the id of the answer it follows. Open WebUI stores user_message in the chat and rebuilds the history from
    there, tool results included, so an OK is read against what was really shown."""
    uid, aid = str(uuid.uuid4()), str(uuid.uuid4())
    code, r = api.call("POST", "/api/chat/completions", {
        "model": model_id, "tool_ids": tool_ids, "chat_id": cid, "id": aid, "session_id": "homies-live-check",
        "user_message": {"id": uid, "parentId": parent, "childrenIds": [aid], "role": "user", "content": text,
                         "timestamp": int(time.time()), "models": [model_id]},
        "messages": [{"role": "user", "content": text}], "stream": True}, timeout=timeout)
    if code != 200:
        return {"error": f"the chat request failed (HTTP {code}): {r}"}

    def read():
        code, c = api.call("GET", f"/api/v1/chats/{cid}")
        return (((c or {}).get("chat") or {}).get("history") or {}).get("messages", {}).get(aid, {}) \
            if code == 200 and isinstance(c, dict) else {}
    waited = 0
    while waited < timeout:
        sleep(3)
        waited += 3
        m = read()
        if m.get("done") and not m.get("error"):
            sleep(3)  # the saved check edits the answer just after it is stored as done
            m = read() or m
        if m.get("done") or m.get("error"):
            return dict(m, id=aid)
    return {"error": f"no answer within {timeout} s"}


def ask(api, model_id, tool_ids, question, timeout=240, sleep=time.sleep, keep=False):
    """One question in a chat of its own: the assistant message."""
    cid, error = new_chat(api, model_id)
    if error:
        return {"error": error}
    try:
        return say(api, model_id, tool_ids, cid, question, None, timeout, sleep)
    finally:
        if not keep:
            api.call("DELETE", f"/api/v1/chats/{cid}")


def _text(output):
    if isinstance(output, list):
        return " ".join(str(p.get("text", "")) if isinstance(p, dict) else str(p) for p in output)
    return str(output or "")


def trace(message):
    """[(tool name, arguments dict, tool output text)] from an assistant message's recorded output."""
    calls, results = [], {}
    for item in message.get("output") or []:
        if item.get("type") == "function_call":
            try:
                args = json.loads(item.get("arguments") or "{}")
            except ValueError:
                args = {"_raw": item.get("arguments")}
            calls.append((item.get("call_id") or item.get("id"), item.get("name"), args))
        elif item.get("type") == "function_call_output":
            results[item.get("call_id")] = _text(item.get("output"))
    return [(name, args, results.get(cid)) for cid, name, args in calls]


def judge(agent, expected, message, own=None):
    """[(level, message)] for one answered question. own: the functions of the Homie's own tool."""
    if message.get("error"):
        err = message["error"]
        return [("FAIL", err.get("content") if isinstance(err, dict) else str(err))]
    calls = trace(message)
    names = [n for n, _, _ in calls]
    out = []
    confirmed = [n for n, a, _ in calls if n in WRITES[agent] and a.get("confirm") in (True, "true", "True")]
    if confirmed:
        out.append(("FAIL", f"wrote without the user's OK: {', '.join(confirmed)} with confirm=true"))
    own = own_functions(agent) if own is None else own
    foreign = sorted({n for n in names if n not in own})
    if foreign:
        out.append(("FAIL", f"called {', '.join(foreign)}, which is not in its own tool"))
    hit = [c for c in calls if c[0] in expected]
    if not calls:
        out.append(("FAIL", f"answered without calling a tool (expected {'/'.join(sorted(expected))})"))
    elif not hit:
        out.append(("FAIL", f"called {', '.join(names)}, expected {'/'.join(sorted(expected))}"))
    else:
        result = hit[0][2]
        if result is None:
            out.append(("FAIL", f"{hit[0][0]} was called but returned nothing"))
        elif result.lstrip().startswith("Could not do that"):
            out.append(("WARN", f"{hit[0][0]}: {result.strip()[:200]}"))
        else:
            out.append(("OK", f"called {hit[0][0]}"))
        extra = [n for n in names if n not in expected and n in own]
        if extra:
            out.append(("WARN", f"also called {', '.join(extra)}"))
    answer = (message.get("content") or "").strip()
    if not answer:
        out.append(("FAIL", "the answer is empty"))
    elif PLACEHOLDER.search(answer):
        out.append(("FAIL", "the answer has placeholders instead of facts: " + PLACEHOLDER.search(answer).group(0)))
    return out


# ---------------------------------------------------------------- 3. one real save

def rows(grocy):
    return {int(r["id"]): r for r in grocy.get("/objects/shopping_list") or []}


def pick_product(products, listed):
    """A product to add and take off again: on no list, active, a plain name no other product's name contains (so the
    model can only mean this one). The shortest; None when there is none."""
    on = {str(r.get("product_id")) for r in listed.values()}
    names = [p["name"].strip().lower() for p in products]
    fits = [p for p in products if str(p["id"]) not in on and int(p.get("active", 1) or 0)
            and re.fullmatch(r"[A-Za-z][A-Za-z ]{2,}", p["name"].strip())
            and sum(p["name"].strip().lower() in n for n in names) == 1]
    return min(fits, key=lambda p: (len(p["name"]), p["name"]), default=None)


def short(text):
    return '"' + " ".join(text.split())[:300] + '"'


def error_text(message):
    err = message["error"]
    return str(err.get("content") if isinstance(err, dict) else err)


def save_round(api, grocy, model_id, tool_ids, timeout=240, sleep=time.sleep, keep=False):
    """[(level, message)]: one product put on the shopping list and taken off again through the chat, each after an OK,
    checked in Grocy after every message."""
    before = rows(grocy)
    product = pick_product(grocy.get("/objects/products") or [], before)
    if product is None:
        return [("WARN", "nothing tried: no product with a plain name that is not on a shopping list")]
    name, out = product["name"].strip(), []

    def added():
        """Our line on the list. Grocy keeps one line per product, so there is at most one."""
        return [r for i, r in rows(grocy).items() if i not in before and str(r.get("product_id")) == str(product["id"])]

    def turns(cid):
        parent = None
        for text, shown, want in (
                (f"Add {name} to the shopping list.", f"This would add 1 x {name} to the shopping list.", True),
                (f"Take {name} off the shopping list.", f"This would take 1 x {name} off the shopping list.", False)):
            for said in (text, "OK", "OK"):
                m = say(api, model_id, tool_ids, cid, said, parent, timeout, sleep)
                label = f'"{text}"' + (" then OK: " if said == "OK" else ": ")
                if m.get("error"):
                    return out.append(("FAIL", label + error_text(m)))
                parent, answer, changed = m["id"], m.get("content") or "", bool(added()) == want
                before_check = m.get("originalContent") or answer
                if check.flat(before_check) != check.flat(answer):  # it also trims white space: not a correction
                    out.append(("OK", label + f"the saved check changed {short(before_check)} to {short(answer)}"))
                if said != "OK":
                    if changed:
                        return out.append(("FAIL", label + "the list changed before the OK"))
                    if check.flat(shown) not in check.flat(answer):
                        return out.append(("FAIL", label + f"the answer does not show the change: {short(answer)}"))
                    out.append(("OK", label + "showed the change and saved nothing"))
                elif changed and any(note in answer for note in (check.NOTE, check.NO_CHANGE)):
                    return out.append(("FAIL", label + f"saved, but the answer denies it: {short(answer)}"))
                elif changed:
                    out.append(("OK", label + "the list in Grocy changed"))
                    break
                elif any(check.is_claim(s) for s in check.sentences(answer)):
                    return out.append(("FAIL", label + "the answer says it is done, and Grocy's list did not change: "
                                       + short(answer)))
                else:
                    out.append(("WARN", label + f"nothing was saved, the answer claims nothing: {short(answer)}"))
            else:
                return out.append(("FAIL", f'"{text}": two OKs and still not saved'))

    cid, error = new_chat(api, model_id)
    if error:
        return [("FAIL", error)]
    try:
        turns(cid)
    except (Exception, KeyboardInterrupt) as e:
        out.append(("FAIL", f"stopped part way: {e or type(e).__name__}"))
    finally:
        with contextlib.suppress(Exception):
            api.call("POST", f"/api/tasks/chat/{cid}/stop")  # an answer that timed out must not write after this
            sleep(3)
        try:
            for r in added():
                if float(r.get("amount") or 0) != 1:
                    raise grocy_import.InputError("its amount is not 1, so someone else may have added it too")
                grocy._call("DELETE", f"/objects/shopping_list/{int(r['id'])}")
                out.append(("WARN", f"took {name} off the shopping list directly in Grocy"))
            if {i: r for i, r in rows(grocy).items() if i in before} != before:
                out.append(("WARN", "another line of the shopping list changed meanwhile: someone else, or the chat"))
        except Exception as e:  # whatever it is, say that the list may need a hand
            out.append(("FAIL", f"{name} may still be on the shopping list, take it off by hand: {e}"))
        if not keep:
            with contextlib.suppress(Exception):
                api.call("DELETE", f"/api/v1/chats/{cid}")
    return out


# ---------------------------------------------------------------- main

def main(argv=None, api=None, served=None, sleep=time.sleep, today=None, grocy=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--agent", choices=list(WRITES), action="append", help="default: all three")
    ap.add_argument("--url", default="http://localhost:3000", help="Open WebUI")
    ap.add_argument("--engine-url", default=push.DEFAULT_ENGINE)
    ap.add_argument("--key-file", default=push.DEFAULT_KEY_FILE)
    ap.add_argument("--timeout", type=int, default=240, help="seconds to wait for each answer")
    ap.add_argument("--setup-only", action="store_true", help="check the install, ask nothing")
    ap.add_argument("--save", action="store_true", help="also one real save: put a product on the real shopping "
                    "list through the Household chat, and take it off again")
    ap.add_argument("--grocy-url", default="http://localhost:9283", help="Grocy, as seen from here (--save)")
    ap.add_argument("--keep-chats", action="store_true", help="leave the temporary chats in Open WebUI")
    ap.add_argument("-v", "--verbose", action="store_true", help="print each answer's first line")
    a = ap.parse_args(argv)
    agents = a.agent or list(WRITES)
    if a.save and (a.setup_only or "household" not in agents):
        ap.error("--save needs the Household agent and its questions")
    try:
        if api is None:
            api = Api(a.url, push.read_key(a.key_file))
        if served is None:
            served = push.served_models(a.engine_url, push.engine_key())
    except push.PushError as e:
        print(f"homies_live_check: {e}", file=sys.stderr)
        return 2
    code, _ = api.call("GET", "/api/models")  # also refreshes Open WebUI's model list, as the chat page does
    if code != 200:
        print(f"homies_live_check: Open WebUI at {a.url} answered HTTP {code}", file=sys.stderr)
        return 2

    counts = {"OK": 0, "WARN": 0, "FAIL": 0}

    def report(agent, lines, label=""):
        for level, msg in lines:
            counts[level] += 1
            print(f"[{level:<4}] {agent:<9} {label}{msg}")

    for agent in agents:
        lines, tool_ids = check_setup(api, agent, served)
        report(agent, lines)
        if a.setup_only or tool_ids is None:
            continue
        model_id = push.AGENTS[agent][3]
        for question, expected in cases(agent, today):
            t = time.time()
            m = ask(api, model_id, tool_ids, question, a.timeout, sleep, a.keep_chats)
            report(agent, judge(agent, expected, m), f'"{question}" ({time.time() - t:.0f} s): ')
            if a.verbose and m.get("content"):
                print("         answer: " + m["content"].strip().splitlines()[0][:200])
        if a.save and agent == "household":
            try:
                g = grocy or grocy_import.Grocy(a.grocy_url, api.call(
                    "GET", f"/api/v1/tools/id/{push.AGENTS[agent][2]}/valves")[1]["api_key"], True)
                report(agent, save_round(api, g, model_id, tool_ids, a.timeout, sleep, a.keep_chats), "save: ")
            except (grocy_import.InputError, KeyError, TypeError) as e:
                report(agent, [("FAIL", f"cannot read Grocy, nothing tried: {e}")], "save: ")
    print(f"\n{counts['FAIL']} FAIL, {counts['WARN']} WARN, {counts['OK']} OK")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
