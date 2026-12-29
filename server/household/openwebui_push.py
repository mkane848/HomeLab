#!/usr/bin/env python3
"""Push a household chat agent's tool code and system prompt from this repo into Open WebUI.

Runbooks: docs/household/phase2-chat.md -> "Updating the tool and prompt" (the house agent) and
docs/household/health-agent.md (Health), docs/household/meals-agent.md (Meals). Replaces pasting both by hand after every merge. Run it on the server after
`git pull`:

  python3 -I server/household/openwebui_push.py                         # dry run: says what differs, writes nothing
  python3 -I server/household/openwebui_push.py --apply                 # writes
  python3 -I server/household/openwebui_push.py --agent health --apply  # the same for Health
  python3 -I server/household/openwebui_push.py --agent meals --apply   # and for Meals

--agent picks the tool file, prompt file, tool id and model id (AGENTS below). For Health and Meals the workspace model's base
model must be one the server's own llama-server serves (--engine-url, default http://localhost:8090; its /v1/models,
with the fleet key from ~/.config/llamacpp/api-key when that file exists). Anything else, a cloud model among them, is
refused before anything is written: health and the household's food stay on its own hardware.

It changes exactly three things, through Open WebUI's own API (the same calls its editor makes):
  - the tool's code (POST /api/v1/tools/id/<tool>/update). Its Valves, the Grocy key among them, are kept;
  - the workspace model's system prompt (POST /api/v1/models/model/update). Every other model setting is sent back
    as Open WebUI returned it: base model, tools, capabilities, access;
  - the saved check (openwebui_saved_check.py), one Filter function for all three: created or updated, switched on, and
    attached to the model (its filterIds). --without-check takes it off that model again. The key must be an admin's.
Nothing else is touched, and each is written only when it differs from the repo's file.

The API key is an Open WebUI key the owner made (Settings > Account > API keys), kept in a file readable only by them
(default ~/.config/household/openwebui-api-key) or in OPENWEBUI_API_KEY. It is never printed.
Standard library only.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_KEY_FILE = os.path.expanduser("~/.config/household/openwebui-api-key")
DEFAULT_ENGINE = "http://localhost:8090"
ENGINE_KEY_FILE = os.path.expanduser("~/.config/llamacpp/api-key")
# agent -> tool file, prompt file, Open WebUI tool id, workspace model id, base model must be local
AGENTS = {
    "household": ("openwebui_grocy_tool.py", "openwebui-household-prompt.md", "grocy_household_tracker", "household",
                  False),
    "health": ("openwebui_health_tool.py", "openwebui-health-prompt.md", "health_appointments", "health", True),
    "meals": ("openwebui_meals_tool.py", "openwebui-meals-prompt.md", "meals_recipes", "meals", True),
}
CHECK_ID, CHECK_FILE = "homies_saved_check", "openwebui_saved_check.py"
DEFAULT_TOOL = AGENTS["household"][2]
DEFAULT_MODEL = AGENTS["household"][3]


class PushError(Exception):
    pass


def read_key(path):
    key = os.environ.get("OPENWEBUI_API_KEY", "").strip()
    if key:
        return key
    try:
        with open(path, encoding="utf-8") as f:
            key = f.read().strip()
    except OSError:
        raise PushError(f"no API key: set OPENWEBUI_API_KEY or put it in {path} (see the runbook)")
    if not key:
        raise PushError(f"the key file {path} is empty")
    return key


def make_call(base, key, opener=urllib.request.urlopen):
    def call(method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(base.rstrip("/") + "/api/v1" + path, data=data, method=method)
        req.add_header("Authorization", "Bearer " + key)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with opener(req, timeout=60) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            raise PushError(f"{method} {path}: HTTP {e.code} {detail}")
        except urllib.error.URLError as e:
            raise PushError(f"{method} {path}: {e.reason}")
    return call


def engine_key(path=ENGINE_KEY_FILE):
    """The fleet's llama-server key: the first line of the key file that is not blank or a # comment (as
    server/scripts/llamacpp-auth.sh reads it). None when there is no file or no key."""
    key = os.environ.get("LLAMACPP_API_KEY", "").strip()
    if key:
        return key
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    return line
    except OSError:
        pass
    return None


def served_models(engine_url, key=None, opener=urllib.request.urlopen):
    """The ids (and aliases) the llama-server at engine_url serves, from its /v1/models."""
    req = urllib.request.Request(engine_url.rstrip("/") + "/v1/models", headers={"Accept": "application/json"})
    if key:
        req.add_header("Authorization", "Bearer " + key)
    try:
        with opener(req, timeout=30) as r:
            data = json.loads(r.read() or b"null") or {}
    except urllib.error.HTTPError as e:
        hint = " (no or wrong API key: see docs/engine-api-keys.md)" if e.code == 401 else ""
        raise PushError(f"cannot list the local models at {engine_url}: HTTP {e.code}{hint}")
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise PushError(f"cannot list the local models at {engine_url}: {getattr(e, 'reason', e)}")
    ids = set()
    for m in data.get("data") or data.get("models") or []:
        for k in ("id", "model", "name"):
            if m.get(k):
                ids.add(m[k])
        ids.update(a for a in m.get("aliases") or [] if a)
    if not ids:
        raise PushError(f"the llama-server at {engine_url} lists no models")
    return ids


def version_of(code):
    for line in code.splitlines()[:12]:
        if line.strip().startswith("version:"):
            return line.split(":", 1)[1].strip()
    return "?"


def push_check(call, code, apply):
    """The saved check as a function in Open WebUI: created or updated, and switched on. Returns the lines to print."""
    have = next((f for f in call("GET", "/functions/list") or [] if f.get("id") == CHECK_ID), None)
    now = call("GET", f"/functions/id/{CHECK_ID}") if have else {}
    want, out = version_of(code), []
    if now.get("content") != code:
        old = version_of(now.get("content", "")) if have else "not there"
        out.append(f"saved check: {'updated' if apply else 'would update'} {old} -> {want}")
        if apply:
            call("POST", f"/functions/id/{CHECK_ID}/update" if have else "/functions/create",
                 {"id": CHECK_ID, "name": "Homies saved check", "meta": now.get("meta") or {}, "content": code})
            now = call("GET", f"/functions/id/{CHECK_ID}") or {}
    if not now.get("is_active"):
        out.append(f"saved check: {'switched on' if apply else 'would switch on'}")
        if apply:
            call("POST", f"/functions/id/{CHECK_ID}/toggle")
            now = call("GET", f"/functions/id/{CHECK_ID}") or {}
    if apply and not (now.get("content") == code and now.get("is_active") and now.get("type") == "filter"):
        raise PushError("the saved check did not take, or is not on")
    return out or [f"saved check: up to date ({want})"]


def push(call, tool_id, model_id, tool_code, prompt, apply, local=None, check=None):
    """Returns the lines to print. Writes only with apply, and only what differs.
    local: None, or the set of model ids the server's llama-server serves; then the model's base model must be one of
    them, checked before anything is written.
    check: None (leave it), the saved check's code to install and attach, or "" to take it off this model."""
    out = []
    if local is not None:
        model = call("GET", f"/models/model?id={model_id}")
        if not model:
            raise PushError(f"Open WebUI has no model '{model_id}'")
        base = model.get("base_model_id")
        if base not in local:
            raise PushError(f"model {model_id}: its base model '{base}' is not served by the server's llama-server; "
                            "pick a local one in Workspace > Models. Nothing written.")
        out.append(f"model {model_id}: base model {base} is local")
    if check:
        out += push_check(call, check, apply)
    tool = call("GET", f"/tools/id/{tool_id}")
    if not tool:
        raise PushError(f"Open WebUI has no tool '{tool_id}'")
    have, want = version_of(tool.get("content", "")), version_of(tool_code)
    if tool.get("content") == tool_code:
        out.append(f"tool {tool_id}: up to date ({have})")
    elif not apply:
        out.append(f"tool {tool_id}: would update {have} -> {want}")
    else:
        call("POST", f"/tools/id/{tool_id}/update",
             {"id": tool_id, "name": tool["name"], "meta": tool.get("meta") or {}, "content": tool_code})
        now = version_of((call("GET", f"/tools/id/{tool_id}") or {}).get("content", ""))
        if now != want:
            raise PushError(f"tool {tool_id}: wrote {want} but Open WebUI now reports {now}")
        out.append(f"tool {tool_id}: updated {have} -> {now}")

    model = call("GET", f"/models/model?id={model_id}")
    if not model:
        raise PushError(f"Open WebUI has no model '{model_id}'")
    params, meta = dict(model.get("params") or {}), dict(model.get("meta") or {})
    filters = [f for f in meta.get("filterIds") or [] if f != CHECK_ID] + ([CHECK_ID] if check else [])
    attach = check is not None and filters != (meta.get("filterIds") or [])
    if check is not None:
        state = "attached" if check else "taken off"
        out.append(f"model {model_id}: saved check " + (state if apply or not attach else f"would be {state}"))
    same = (params.get("system") or "").strip() == prompt.strip()
    if same:
        out.append(f"model {model_id}: prompt up to date")
    elif not apply:
        out.append(f"model {model_id}: would replace the system prompt")
    if apply and (attach or not same):
        params["system"] = prompt
        body = {k: model[k] for k in ("id", "base_model_id", "name", "meta", "access_grants", "is_active") if k in model}
        body["params"] = params
        if attach:
            body["meta"] = {**meta, "filterIds": filters}
        call("POST", "/models/model/update", body)
        after = call("GET", f"/models/model?id={model_id}") or {}
        if ((after.get("params") or {}).get("system") or "").strip() != prompt.strip():
            raise PushError(f"model {model_id}: the prompt did not take")
        if after.get("base_model_id") != model.get("base_model_id"):
            raise PushError(f"model {model_id}: its base model changed; fix it in Workspace > Models")
        if local is not None and after.get("base_model_id") not in local:
            raise PushError(f"model {model_id}: its base model is no longer local; fix it in Workspace > Models")
        if attach and ((after.get("meta") or {}).get("filterIds") or []) != filters:
            raise PushError(f"model {model_id}: the saved check did not take")
        if not same:
            out.append(f"model {model_id}: prompt replaced")
    if not apply:
        out.append("Dry run: nothing written. Run again with --apply.")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default="http://localhost:3000")
    ap.add_argument("--key-file", default=DEFAULT_KEY_FILE)
    ap.add_argument("--agent", choices=sorted(AGENTS), default="household")
    ap.add_argument("--tool", help="Open WebUI tool id (default: the agent's)")
    ap.add_argument("--model", help="workspace model id (default: the agent's)")
    ap.add_argument("--engine-url", default=DEFAULT_ENGINE, help="the server's llama-server, for the local-base check")
    ap.add_argument("--without-check", action="store_true", help="take the saved check off this model")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    tool_file, prompt_file, tool_id, model_id, must_be_local = AGENTS[a.agent]
    try:
        with open(os.path.join(HERE, tool_file), encoding="utf-8") as f:
            code = f.read()
        with open(os.path.join(HERE, prompt_file), encoding="utf-8") as f:
            prompt = f.read()
        with open(os.path.join(HERE, CHECK_FILE), encoding="utf-8") as f:
            check = "" if a.without_check else f.read()
        local = served_models(a.engine_url, engine_key()) if must_be_local else None
        for line in push(make_call(a.url, read_key(a.key_file)), a.tool or tool_id, a.model or model_id, code, prompt,
                         a.apply, local=local, check=check):
            print(line)
    except PushError as e:
        print(f"openwebui_push: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
