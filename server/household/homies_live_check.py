#!/usr/bin/env python3
"""The Homies' live check: are Health and Meals installed right in Open WebUI?

Runbooks: docs/household/health-agent.md and meals-agent.md. Run it on the server after an install or a `git pull` +
openwebui_push.py:

  python3 -I server/household/homies_live_check.py                 # both Homies
  python3 -I server/household/homies_live_check.py --agent meals   # one

Per Homie, read from Open WebUI's API: the workspace model exists, its base model is one the server's llama-server
serves, it has its own tool and no other and none of Open WebUI's built-in tools, the tool's code and the prompt match
this repo, and the tool's Grocy Valves are set (Health: and whether its calendar feeds are). Asking each Homie its
questions through the chat comes next (the runbooks' live check, still by hand until then).

Exit 0: no FAIL. 1: a FAIL. 2: usage, or Open WebUI or the engine unreachable. Keys: Open WebUI's from
~/.config/household/openwebui-api-key (or OPENWEBUI_API_KEY), the engine's as openwebui_push.py reads it. Neither is
printed. Standard library only.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import openwebui_push as push  # noqa: E402

# Open WebUI capabilities that would hand the model tools beyond its own (built-ins such as calendar search, the web,
# code, memory). A Homie gets its own tool and nothing else (runbooks, step 3).
EXTRA_TOOLS = ("builtin_tools", "web_search", "code_interpreter", "terminal", "memory", "image_generation")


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


# ---------------------------------------------------------------- main

def main(argv=None, api=None, served=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--agent", choices=["health", "meals"], action="append", help="default: both")
    ap.add_argument("--url", default="http://localhost:3000", help="Open WebUI")
    ap.add_argument("--engine-url", default=push.DEFAULT_ENGINE)
    ap.add_argument("--key-file", default=push.DEFAULT_KEY_FILE)
    a = ap.parse_args(argv)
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
    for agent in a.agent or ["health", "meals"]:
        lines, _ = check_setup(api, agent, served)
        for level, msg in lines:
            counts[level] += 1
            print(f"[{level:<4}] {agent:<6} {msg}")
    print(f"\n{counts['FAIL']} FAIL, {counts['WARN']} WARN, {counts['OK']} OK")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
