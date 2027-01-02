"""Checks for the everyday agent container (server/docker/agent/, server/scripts/agent.sh; docs/agent-containers.md).

What it protects: the agent's only way out stays the proxy, on a network that is internal AND isolated; the proxy's
allowlist stays closed; no secret, host folder or port slips in; the key never reaches a command line; the model's
limits match the fleet's config. The compose file is read as Docker resolves it (`docker compose config`), and agent.sh
runs against a stand-in docker. It cannot show that packets are blocked: the checks on the server do.

Run:  python3 -m unittest -v tests/test_agent_stack.py   (standard library; needs bash, openssl and docker compose)
"""
import json
import os
import re
import subprocess
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
AGENT = os.path.join(ROOT, "server", "docker", "agent")
STUB = '''#!/bin/bash
echo "$*" >> "$STUB_LOG"; echo "HOST ${DOCKER_HOST:-local}" >> "$STUB_LOG"
[ -z "$STUB_DOWN" ] || [ "$DOCKER_HOST" != "$STUB_DOWN" ] || { printf "$STUB_ERROR" >&2; exit 1; }
case "$1 $2" in
  "ps --filter") echo "$STUB_RUNNING" ;;
  "ps -a") echo "ssh: a warning" >&2; printf 'agent-lfcbot: Up 2 hours\nclaude-lfcbot: Exited\n' ;;
  "container inspect")
    [ "$3" = -f ] || { [ -n "$STUB_EXISTS" ]; exit; }
    h="${DOCKER_HOST#ssh://}"; echo "ssh: a warning" >&2
    grep "^${h:-$AGENT_HERE} " <<<"$STUB_FOUND" | cut -d' ' -f2- | grep . || { echo "Error: No such container: $5" >&2; exit 1; } ;;
  "image inspect") [ -z "$STUB_NO_IMAGE" ] || [ "$3" != "$STUB_NO_IMAGE" ] ;;
  "network inspect") echo "$STUB_NET" ;;
  "inspect -f") echo "$STUB_STATE" ;;
  "logs --tail") echo "$STUB_ERROR" >&2 ;;
  "exec -it")   # two terminals' clients, this one's and another's, and then maybe a dropped connection
    env "$4" sleep 30 >/dev/null 2>&1 & echo "MINE $!" >> "$STUB_LOG"
    AGENT_ATTACH=other sleep 30 >/dev/null 2>&1 & echo "OTHER $!" >> "$STUB_LOG"
    [ -z "$STUB_DROP" ] || kill -$STUB_DROP $PPID ;;
  "exec -i") shift 3; exec "$@" ;;
  "run --rm")
    [[ "$*" != *"entrypoint tar"* ]] || { echo "TAR $(tar -tf - | sort | paste -sd,)" >> "$STUB_LOG"; exit; }
    echo "KEY $(paste -sd,)" >> "$STUB_LOG"; [ -z "$STUB_OLD" ] ;;
  "exec agent-lfcbot"|"exec claude-lfcbot")
    [ "$3" != agent-behind ] || { echo "OCI runtime error"; echo "This checkout is behind."; exit; }
    shift 2; exec "$@" ;;
  "compose -f") echo "ENV key=$LLAMACPP_API_KEY pw=${#OPENCODE_PASSWORD} ssh=$AGENT_SSH_KEYS engines=$ENGINE_SERVER,$ENGINE_NODE3 limits=$AGENT_CPUS,$AGENT_MEMORY model=$AGENT_MODEL_KEY" >> "$STUB_LOG" ;;
esac
'''


# GitHub as `agent.sh key` asks it. STUB_GITHUB: what the key may do, then main's rules, then who may skip them.
CURL = '''#!/bin/bash
echo "CURL $*" >> "$STUB_LOG"; read -r may rules skip <<<"$STUB_GITHUB"
[ "$(cat)" = 'user = "x-access-token:github_pat_Good1"' ] || exit 22
for a; do [[ "$a" != /* ]] || { echo "curl: (43) A libcurl function was given a bad argument" >&2; exit 43; }; done   # as on Windows
case "${@: -1}" in
  *git-upload-pack) printf '0155abc HEAD\\0multi_ack symref=HEAD:refs/heads/trunk agent=x\\n' ;;
  *git-receive-pack) [ "$may" = push ] && may=200; [ -z "$may" ] || printf '001f# service=git-receive-pack\\n0000\\0x $may %s' "$may" ;;
  */rules/branches/trunk) for r in ${rules//,/ }; do echo "{\\"type\\": \\"$r\\", \\"ruleset_id\\": 7}"; done ;;
  */rulesets/7) echo "{\\"current_user_can_bypass\\": \\"$skip\\"}" ;;
esac
'''


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def lives(pid):
    try:
        return read("/proc", pid, "stat").rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False


def config(*files):
    env = dict(os.environ, AGENT_PROJECT="t", AGENT_REPO="r", LLAMACPP_API_KEY="k", OPENCODE_PASSWORD="p", AGENT_SSH_KEYS="keys",
               ENGINE_SERVER="192.0.2.1", ENGINE_NODE3="192.0.2.2", AGENT_CPUS="2", AGENT_MEMORY="4g")
    args = [a for f in files for a in ("-f", os.path.join(AGENT, f))]
    return json.loads(subprocess.run(["docker", "compose", *args, "config", "--format", "json"],
                                     env=env, capture_output=True, text=True, check=True).stdout)


def jsonc(text):
    return json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))


class Compose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = config("docker-compose.yml")
        cls.agent, cls.proxy = cls.c["services"]["agent"], cls.c["services"]["proxy"]

    def test_only_way_out_is_the_proxy(self):
        self.assertEqual(list(self.agent["networks"]), ["agent-net"])
        net = self.c["networks"]["agent-net"]
        self.assertTrue(net["internal"])
        self.assertEqual(net["driver_opts"], {"com.docker.network.bridge.gateway_mode_ipv4": "isolated"})
        self.assertNotIn("extra_hosts", self.agent)
        self.assertEqual(self.agent["sysctls"], {"net.ipv6.conf.all.disable_ipv6": "1", "net.ipv6.conf.default.disable_ipv6": "1"})

    def test_no_port_is_published(self):
        for s in (self.agent, self.proxy):
            self.assertNotIn("ports", s)
            self.assertNotIn("network_mode", s)

    def test_mounts(self):
        # No bind mount: on another machine's Docker it arrives as an empty folder.
        self.assertEqual({(v["type"], v["target"]) for v in self.agent["volumes"]}, {("volume", t) for t in ("/work", "/state", "/cache")})
        self.assertNotIn("volumes", self.proxy)

    def test_hardening_and_limits(self):
        for s in (self.agent, self.proxy):
            self.assertEqual((s["cap_drop"], s["security_opt"], s["read_only"]), (["ALL"], ["no-new-privileges:true"], True))
            self.assertFalse(s.get("privileged") or s.get("cap_add"))
        a = self.agent
        self.assertEqual((float(a["cpus"]), a["cpu_shares"], int(a["mem_limit"]), a["pids_limit"]), (2.0, 2, 4 * 1024 ** 3, 1024))


class ClaudeCompose(unittest.TestCase):
    """The Claude workspace differs from the agent container in the named ways and in no other."""

    def test_only_the_named_differences(self):
        base, c = config("docker-compose.yml"), config("docker-compose.yml", "docker-compose.claude.yml")
        a, p, was = c["services"]["agent"], c["services"]["proxy"], base["services"]["agent"]
        self.assertEqual((c["name"], a["container_name"], a["image"]), ("claude-t", "claude-t", "claude-agent:1"))
        self.assertEqual({(v["type"], v["source"], v["target"]) for v in a["volumes"]},
                         {("volume", "work", "/work"), ("volume", "home", "/home/attempt"), ("volume", "cache", "/cache")})
        self.assertEqual(a["tmpfs"], ["/tmp:exec,size=2g"])
        env, old = a["environment"], was["environment"]
        self.assertEqual(set(old) - set(env), {"OPENCODE_PASSWORD", "OPENCODE_CONFIG"})
        self.assertEqual((old["LLAMACPP_API_KEY"], env["LLAMACPP_API_KEY"]), ("k", ""))   # its own variable, empty unless asked for
        self.assertEqual(set(env) - set(old), {"AGENT_SSH_KEYS", "DISABLE_AUTOUPDATER"})
        self.assertEqual(a["hostname"], "claude-t")   # what the phone shows
        own = {"build", "container_name", "environment", "healthcheck", "hostname", "image", "tmpfs", "volumes"}
        self.assertEqual({k: v for k, v in a.items() if k not in own}, {k: v for k, v in was.items() if k not in own})
        self.assertEqual((p["image"], p["build"]["dockerfile_inline"].split("\n")[:2]),
                         ("claude-proxy:1", ["FROM agent-proxy:1", "COPY --chmod=0644 squid-claude.conf /etc/squid/squid.conf"]))
        own = {"build", "container_name", "image"}
        self.assertEqual({k: v for k, v in p.items() if k not in own},
                         {k: v for k, v in base["services"]["proxy"].items() if k not in own})
        self.assertEqual(c["networks"]["agent-net"]["driver_opts"], base["networks"]["agent-net"]["driver_opts"])
        self.assertTrue(c["networks"]["agent-net"]["internal"])


class Files(unittest.TestCase):
    def test_claude_allowlist(self):
        lines = [l for l in read("server", "docker", "agent", "squid-claude.conf").splitlines() if l and not l.startswith("#")]
        self.assertEqual([l for l in lines if l.startswith(("acl", "http_access"))],
                         ["acl web dstdomain github.com registry.npmjs.org nodejs.org pypi.org files.pythonhosted.org api.anthropic.com claude.ai platform.claude.com downloads.claude.ai",
                          "acl tls port 443", "acl CONNECT method CONNECT", "acl engine dstdomain engine-server engine-node3", "acl engine_port port 8090",
                          "acl engine_api urlpath_regex ^/v1/", "http_access allow CONNECT web tls", "http_access deny CONNECT",
                          "http_access allow engine engine_port engine_api", "http_access deny all"])

    def test_sshd_takes_keys_only_and_nothing_reaches_back(self):
        lines = read("server", "docker", "agent", "sshd_config").splitlines()
        for want in ("AuthenticationMethods publickey", "AllowTcpForwarding local", "AllowAgentForwarding no", "X11Forwarding no"):
            self.assertIn(want, lines)

    def test_allowlist(self):
        lines = [l for l in read("server", "docker", "agent", "squid.conf").splitlines() if l and not l.startswith("#")]
        self.assertEqual([l for l in lines if l.startswith("http_access")],
                         ["http_access allow CONNECT web tls", "http_access deny CONNECT",
                          "http_access allow engine engine_port engine_api", "http_access deny all"])
        for want in ("acl web dstdomain github.com registry.npmjs.org nodejs.org pypi.org files.pythonhosted.org", "acl tls port 443", "acl engine_port port 8090",
                     "acl engine dstdomain engine-server engine-node3", "acl engine_api urlpath_regex ^/v1/"):
            self.assertIn(want, lines)
        self.assertEqual(sum(l.startswith("acl ") for l in lines), 6)

    def test_models_match_the_fleet_config(self):
        a, fleet = jsonc(read("server", "docker", "agent", "opencode.jsonc")), jsonc(read("opencode", "global", "opencode.jsonc"))
        hosts = {h.split("=")[0]: h.split("=")[1] for h in config("docker-compose.yml")["services"]["proxy"]["extra_hosts"]}
        self.assertEqual(hosts, {"engine-server": "192.0.2.1", "engine-node3": "192.0.2.2"})
        self.assertEqual(a["model"], "llamacpp-server/qwen3.6:35b-a3b-coding")
        for machine in ("server", "node3"):
            mine, theirs = (c["providers"]["llamacpp-" + machine] for c in (a, fleet))
            for name, model in mine["models"].items():
                for k in ("limit", "capabilities"):
                    self.assertEqual(model[k], theirs["models"][name][k])
            self.assertEqual(mine["settings"], {"baseURL": f"http://engine-{machine}:8090/v1", "apiKey": "{env:LLAMACPP_API_KEY}"})

    def test_both_agents_are_told_when_the_checkout_is_behind(self):
        self.assertEqual(jsonc(read("server", "docker", "agent", "opencode.jsonc"))["instructions"], ["/state/checkout.md"])
        hook, = json.loads(read("server", "docker", "agent", "managed-settings.json"))["hooks"]["SessionStart"]
        self.assertEqual((hook["matcher"], [h["command"] for h in hook["hooks"]]), ("startup|resume", ["/usr/local/bin/agent-behind", "/usr/local/bin/agent-model"]))
        self.assertIn("COPY --chmod=0755 agent-behind.sh /usr/local/bin/agent-behind", read("server", "docker", "agent", "agent.dockerfile"))
        self.assertIn("COPY --chmod=0644 managed-settings.json /etc/claude-code/managed-settings.json", read("server", "docker", "agent", "claude.dockerfile"))

    def test_a_session_hears_of_the_model_only_if_it_has_one(self):
        self.assertIn("COPY --chmod=0755 agent-model.sh /usr/local/bin/agent-model", read("server", "docker", "agent", "claude.dockerfile"))
        self.assertIn("COPY --chmod=0755 agent-phone.sh /usr/local/bin/agent-phone", read("server", "docker", "agent", "claude.dockerfile"))
        say = lambda key: subprocess.run(["bash", os.path.join(AGENT, "agent-model.sh")], env={"LLAMACPP_API_KEY": key}, capture_output=True, text=True, check=True).stdout
        self.assertEqual(say(""), "")
        told, server = say("sekret"), jsonc(read("server", "docker", "agent", "opencode.jsonc"))
        self.assertNotIn("sekret", told)
        for want in (server["model"].split("/")[1], server["providers"]["llamacpp-server"]["settings"]["baseURL"]):   # what OpenCode uses
            self.assertIn(want, told)

    def test_the_image_holds_the_settings(self):
        lines = read("server", "docker", "agent", "agent.dockerfile").splitlines()
        for want in ("COPY --chmod=0755 agent-key.sh /usr/local/bin/agent-key", "COPY --chmod=0755 pre-push /etc/agent/hooks/pre-push",
                     "COPY --chmod=0644 gitconfig /etc/gitconfig", "COPY --chmod=0644 opencode.jsonc /etc/agent/opencode.jsonc", "COPY --chmod=0755 --from=read-budget . /etc/agent/read-budget"):
            self.assertIn(want, lines)
        got = config("docker-compose.yml")["services"]["agent"]["build"]["additional_contexts"]["read-budget"]
        self.assertTrue(os.path.isfile(os.path.join(got, "index.js")), got)


class Entrypoint(unittest.TestCase):
    """The real script with a stand-in opencode, on a source repo whose default branch is main."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.git("init", "-q", "-b", "main", "src", cwd=self.d)
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "one", cwd=self.d + "/src")
        behind = os.path.join(os.path.abspath(AGENT), "agent-behind.sh")
        for name, body in (("opencode", 'echo "serve $*"'), ("sleep", ":"), ("agent-behind", f'exec bash "{behind}"'),
                           ("agent-key", f'exec bash "{os.path.join(os.path.abspath(AGENT), "agent-key.sh")}" "$@"')):
            with open(os.path.join(self.d, name), "w") as f:
                f.write("#!/bin/bash\n" + body + "\n")
            os.chmod(f.name, 0o755)
        os.mkdir(self.d + "/work")
        os.mkdir(self.d + "/state")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.d + "/work", capture_output=True, text=True, check=True).stdout.strip()

    def start(self, if_inet6="1 01 80 10 80 lo\n", command=()):
        with open(self.d + "/if6", "w") as f:
            f.write(if_inet6)
        env = dict(os.environ, PATH=self.d + ":" + os.environ["PATH"], WORK=self.d + "/work", STATE=self.d + "/state", IF_INET6=self.d + "/if6",
                   PROXY_HOST="127.0.0.1", AGENT_REPO="file://" + self.d + "/src")
        return subprocess.run(["bash", os.path.join(AGENT, "entrypoint.sh"), *command], env=env, capture_output=True, text=True)

    def test_first_start_finishes_an_interrupted_one_and_blocks_pushes(self):
        self.git("init", "-q", ".")   # what a clone that was cut off leaves
        self.assertEqual(self.start().stdout.splitlines()[-1], "serve serve --hostname 127.0.0.1 --port 4096")
        self.assertEqual(self.git("branch", "--show-current"), "agent/start")
        self.assertEqual(self.git("remote", "get-url", "--push", "origin"), "https://push-disabled.invalid/")

    def test_a_command_runs_in_place_of_opencode_after_the_same_checks(self):
        self.assertEqual(self.start(command=("echo", "claude")).stdout.splitlines()[-1], "claude")
        self.assertEqual(self.git("remote", "get-url", "--push", "origin"), "https://push-disabled.invalid/")
        self.assertEqual(self.start("fe80 02 40 20 80 eth0\n", ("echo", "claude")).stdout, "")

    def test_claude_workspace_keeps_its_host_key_and_hands_sessions_the_proxy(self):
        for name, body in (("tmux", 'echo "$*" >> ~/calls'), ("ssh-keygen", 'date +%N > "${@: -1}"')):
            with open(os.path.join(self.d, name), "w") as f:
                f.write("#!/bin/bash\n" + body + "\n")
            os.chmod(f.name, 0o755)
        env = {"HOME": self.d, "PATH": self.d + ":" + os.environ["PATH"], "HTTPS_PROXY": "http://proxy:3128", "no_proxy": "localhost",
               "GIT_AUTHOR_NAME": "claude-t", "UV_CACHE_DIR": "/cache/uv", "LLAMACPP_API_KEY": "k", "AGENT_SSH_KEYS": "key one\nkey two", "OTHER": "x"}
        seen = []
        for phone in (False, True):   # the owner turned phone sessions on in between
            if phone:
                open(self.d + "/.agent-phone", "w").close()
            subprocess.run(["bash", os.path.join(AGENT, "claude-workspace.sh")], env=env, check=True)
            seen.append(read(self.d, ".ssh", "host_ed25519"))
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(read(self.d, "calls").splitlines(), ["start-server", "start-server", "new-session -d -s phone agent-phone"])
        self.assertEqual(read(self.d, ".ssh", "authorized_keys"), "key one\nkey two\n")
        self.assertEqual({l.split("=")[0] for l in read(self.d, ".ssh", "environment").splitlines()},
                         {"PATH", "HTTPS_PROXY", "no_proxy", "GIT_AUTHOR_NAME", "UV_CACHE_DIR", "LLAMACPP_API_KEY"})
        self.assertEqual(os.stat(self.d + "/.ssh/environment").st_mode & 0o777, 0o600)

    def test_phone_sessions_sign_in_once_and_come_back_after_an_outage(self):
        # A stand-in claude whose sign-in works the second time, and whose server ends each time; the third pause ends the test.
        stubs = {"claude": 'echo "$*" >> ~/log; case "$1 $2" in "auth status") [ -e ~/in ] ;; "auth login") [ ! -e ~/tried ] || touch ~/in; touch ~/tried ;; esac',
                 "sleep": 'echo "sleep $*" >> ~/log; [ "$(grep -c sleep ~/log)" -lt 3 ] || kill $PPID', "tmux": 'echo "tmux $*" >> ~/log'}
        for name, body in stubs.items():
            with open(os.path.join(self.d, name), "w") as f:
                f.write("#!/bin/bash\n" + body + "\n")
            os.chmod(f.name, 0o755)
        env = {"HOME": self.d, "WORK": self.d + "/work", "PATH": self.d + ":" + os.environ["PATH"]}
        phone = lambda *a: subprocess.run(["bash", os.path.join(AGENT, "agent-phone.sh"), *a], env=env, capture_output=True, text=True, timeout=20)
        phone()
        ask, login, serve = "auth status", "auth login --claudeai", "remote-control --spawn same-dir --capacity 3"
        self.assertEqual(read(self.d, "log").splitlines(), [ask, login, ask, "sleep 30", ask, login, ask, serve, "sleep 30", ask, ask, serve, "sleep 30"])
        self.assertTrue(os.path.exists(self.d + "/.agent-phone"))
        self.assertEqual((phone("off").returncode, os.path.exists(self.d + "/.agent-phone")), (0, False))
        self.assertEqual(read(self.d, "log").splitlines()[-1], "tmux kill-session -t =phone")

    def test_a_later_start_keeps_the_work(self):
        self.start()
        self.git("checkout", "-q", "-b", "mine")
        with open(self.d + "/work/new.txt", "w") as f:
            f.write("x")
        self.git("remote", "set-url", "--push", "origin", "https://example.com/")
        self.assertEqual(self.start().returncode, 0)
        self.assertEqual((self.git("branch", "--show-current"), self.git("status", "--short")), ("mine", "?? new.txt"))
        self.assertEqual(self.git("remote", "get-url", "--push", "origin"), "https://push-disabled.invalid/")

    def push(self, n=1):
        for _ in range(n):
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "more", cwd=self.d + "/src")
        return self.git("rev-parse", "HEAD", cwd=self.d + "/src")

    def test_an_untouched_checkout_moves_to_main(self):
        self.start()
        self.assertEqual(read(self.d, "state", "checkout.md"), "This checkout has everything on origin/main.\n")
        new = self.push(2)
        r = self.start()
        # The log says how the checkout is after the move, and nothing about before it.
        self.assertEqual((r.returncode, r.stdout.splitlines()),
                         (0, ["This checkout has everything on origin/main.", "serve serve --hostname 127.0.0.1 --port 4096"]))
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("branch", "--show-current")), (new, "agent/start"))
        self.assertEqual(read(self.d, "state", "checkout.md"), "This checkout has everything on origin/main.\n")

    def test_a_checkout_with_work_stays_and_says_how_far_behind_it_is(self):
        def file():
            with open(self.d + "/work/new.txt", "w") as f:
                f.write("x")

        def commit():
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "mine")

        # Each of these alone keeps the checkout where it is.
        for i, work in enumerate((file, commit, lambda: self.git("checkout", "-q", "-b", "mine"))):
            self.start()
            work()
            head, before = self.git("rev-parse", "HEAD"), self.git("status", "--porcelain", "-b")
            self.push()
            r = self.start(command=("echo", "started"))
            self.assertEqual((r.returncode, self.git("rev-parse", "HEAD")), (0, head), i)
            self.assertEqual((self.git("status", "--porcelain", "-b")), before)
            self.assertIn("This checkout is 1 commit behind origin/main on GitHub. Nothing was merged into it.\n", r.stdout)
            self.assertIn("1 commit behind", read(self.d, "state", "checkout.md"))
            subprocess.run(["rm", "-rf", self.d + "/work"], check=True)
            os.mkdir(self.d + "/work")

    def test_a_fetch_that_fails_is_said_and_stops_nothing(self):
        self.start()
        os.rename(self.d + "/src", self.d + "/gone")
        r = self.start()
        self.assertEqual((r.returncode, r.stdout.splitlines()),
                         (0, ["GitHub didn't answer just now. As of the last fetch: This checkout has everything on origin/main.",
                              "serve serve --hostname 127.0.0.1 --port 4096"]))

    def key(self, *args, text=None, **env):
        env = {**os.environ, "STATE": self.d + "/state", "WORK": self.d + "/work", **env}
        return subprocess.run(["bash", os.path.join(AGENT, "agent-key.sh"), *args], env=env, input=text, capture_output=True, text=True, check=True).stdout

    def test_only_a_key_that_may_push_opens_the_way_out(self):
        self.start()
        for text, to in (("github_pat_a\nread\n", "https://push-disabled.invalid/"), ("github_pat_b\npush\n", "file://" + self.d + "/src")):
            self.key("set", text=text)
            self.assertEqual(os.stat(self.d + "/state/.github-key").st_mode & 0o777, 0o600)
            self.key("remote")
            self.assertEqual(self.git("remote", "get-url", "--push", "origin"), to)
            self.assertEqual(self.start().returncode, 0)   # and a restart keeps it
            self.assertEqual(self.git("remote", "get-url", "--push", "origin"), to)

    def test_git_signs_in_to_github_and_nowhere_else(self):
        config = self.d + "/gitconfig"
        with open(config, "w") as f:
            f.write(read("server", "docker", "agent", "gitconfig").replace("/usr/local/bin/agent-key", self.d + "/agent-key"))
        env = dict(os.environ, GIT_CONFIG_SYSTEM=config, GIT_CONFIG_GLOBAL="/dev/null", GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="true", STATE=self.d + "/state")
        self.key("set", text="github_pat_a\nread\n")
        for host, want in (("github.com", ["username=x-access-token", "password=github_pat_a"]), ("example.com", [])):
            r = subprocess.run(["git", "credential", "fill"], env=env, input=f"protocol=https\nhost={host}\n\n", capture_output=True, text=True, cwd=self.d)
            self.assertEqual([l for l in r.stdout.splitlines() if l[9:] and l.startswith(("username", "password"))], want)
        # The Claude workspace has no /state volume.
        self.key("set", text="github_pat_c\nread\n", STATE=self.d + "/none", HOME=self.d)
        self.assertEqual(read(self.d, ".github-key"), "github_pat_c\nread\n")

    def test_a_slip_is_not_pushed(self):
        self.start()
        self.key("set", text="github_pat_b\npush\n")
        self.key("remote")
        self.git("config", "core.hooksPath", self.d + "/hooks")
        os.mkdir(self.d + "/hooks")
        os.symlink(os.path.join(os.path.abspath(AGENT), "pre-push"), self.d + "/hooks/pre-push")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "mine")
        self.git("push", "-q", "origin", "HEAD:refs/heads/feat/x")
        self.git("tag", "v9")
        refs = self.git("for-each-ref", cwd=self.d + "/src")
        for to, why in (("HEAD:main", "pull request"), ("v9", "only branches"), ("agent/start", "a branch with a name"), (":feat/x", "deleting"), ("HEAD:refs/heads/y HEAD:main", "pull request")):
            r = subprocess.run(["git", "push", "origin", *to.split()], cwd=self.d + "/work", capture_output=True, text=True)
            self.assertIn(why, r.stderr)
            self.assertEqual((r.returncode, self.git("for-each-ref", cwd=self.d + "/src")), (1, refs), to)

    def test_ipv6_stops_it(self):
        r = self.start("1 01 80 10 80 lo\nfe80 02 40 20 80 eth0\n")
        self.assertEqual((r.returncode, r.stdout, os.listdir(self.d + "/work")), (1, "", []))


class AgentScript(unittest.TestCase):
    def run_agent(self, *args, running="", exists="", net="true isolated false [invalid IP]", state="0 healthy", drop="", keys="", me="server", down="", pub="", wsl="3.0.3.0", error="", found="", image="", cwd=None, key="", typed="", github="", old=""):
        with tempfile.TemporaryDirectory() as d:
            stub, log = os.path.join(d, "docker"), os.path.join(d, "log")
            with open(stub, "w") as f:
                f.write(STUB)
            os.chmod(stub, 0o755)
            open(log, "w").close()
            os.mkdir(os.path.join(d, ".ssh"))
            with open(os.path.join(d, ".ssh", "authorized_keys"), "w") as f:
                f.write(keys)
            for path, text in ((".ssh/id.pub", pub), (".config/opencode/.secrets/llamacpp-api-key", "deskkey"),
                               ("curl", CURL), ("wsl.exe", f"#!/bin/bash\nprintf 'WSL-Version: {wsl}\\r\\nKernel: 6.18.9\\r\\n' | iconv -t UTF-16LE\n"),
                               ("ssh", '#!/bin/bash\n[ "$2" != wsl ] || exec wsl.exe\n'
                                       '[ "$2" = server ] && echo "hostname 192.0.2.1" || echo "hostname $2"\n' + f'printf "{key}"\n')):
                os.makedirs(os.path.dirname(os.path.join(d, path)), exist_ok=True)
                with open(os.path.join(d, path), "w") as f:
                    f.write(text)
            for tool in ("ssh", "wsl.exe", "curl"):
                os.chmod(os.path.join(d, tool), 0o755)
            env = dict(os.environ, DOCKER=stub, HOME=d, STUB_LOG=log, STUB_RUNNING=running, STUB_EXISTS=exists,
                       STUB_NET=net, STUB_STATE=state, STUB_DROP=drop, STUB_DOWN=down, STUB_ERROR=error, AGENT_HERE=me, STUB_FOUND=found, STUB_NO_IMAGE=image, STUB_GITHUB=github, STUB_OLD=old,
                       PATH=d + ":" + os.environ["PATH"], LLAMACPP_API_KEY="sekret" if me == "server" else "")
            r = subprocess.run(["bash", os.path.join(ROOT, "server", "scripts", "agent.sh"), *args], env=env, cwd=cwd, input=typed, capture_output=True, text=True)
            with open(log) as f:
                log = f.read().splitlines()
            for l in log:   # the guard works on after the script has gone
                for _ in range(60 if l.startswith("MINE") else 0):
                    if not lives(l.split()[1]):
                        break
                    time.sleep(0.1)
            self.out, self.hosts = r.stdout, {l[5:] for l in log if l.startswith("HOST ")}
            return r.returncode, r.stderr, [l for l in log if not l.startswith("HOST ")]


class Script(AgentScript):
    UP = ("up", "lfcbot", "https://github.com/o/r")

    def test_up_passes_the_key_through_the_environment_only(self):
        rc, _, log = self.run_agent(*self.UP)
        self.assertEqual(rc, 0)
        self.assertIn("ENV key=sekret pw=48 ssh= engines=host-gateway,127.0.0.1 limits=2,4g model=", log)
        self.assertFalse([l for l in log if "sekret" in l and not l.startswith("ENV ")])

    def test_two_workspaces_at_once_on_the_server_and_one_elsewhere(self):
        two = "agent-other\nclaude-lfcbot"
        for running, on, may in (("claude-lfcbot", "server", True), (two, "server", False), (two + "\nagent-lfcbot", "server", False),
                                 ("agent-lfcbot\nagent-other", "server", True),   # it runs already, so it doesn't count
                                 ("", "node3", True), ("claude-lfcbot", "node3", False), ("claude-lfcbot", "desktop", False)):
            rc, err, log = self.run_agent(*self.UP, "--on", on, running=running)
            self.assertEqual((rc, len([l for l in log if l.startswith("compose")])), (0, 1) if may else (1, 0), (running, on, err))
            if not may:
                self.assertIn(running.splitlines()[0], err)
                self.assertIn("at most %d at once" % (2 if on == "server" else 1), err)
                self.assertFalse([l for l in log if l.startswith(("start", "stop"))])

    def test_a_docker_that_does_not_say_what_runs_starts_nothing(self):
        rc, err, log = self.run_agent(*self.UP, "--on", "node3", down="ssh://node3", error="error during connect")
        self.assertEqual((rc, [l for l in log if l.startswith(("compose", "start"))]), (1, []))
        self.assertIn("doesn't say what runs there", err)

    def test_an_existing_agent_is_started_not_recreated(self):
        rc, _, log = self.run_agent(*self.UP, exists="1")
        self.assertEqual((rc, [l for l in log if l.startswith("compose")]), (0, []))
        self.assertIn("start agent-lfcbot-proxy agent-lfcbot", log)

    def test_no_start_unless_the_network_is_isolated(self):
        rc, _, log = self.run_agent(*self.UP, net="true isolated false []")
        self.assertEqual(rc, 0)
        self.assertIn("network inspect -f {{.Internal}} {{index .Options \"com.docker.network.bridge.gateway_mode_ipv4\"}} {{.EnableIPv6}} "
                      "[{{range .IPAM.Config}}{{.Gateway}}{{end}}] agent-lfcbot_agent-net", log)
        for net in ("true isolated false [172.20.0.1]", "true isolated false [invalid IP172.20.0.1]", "false isolated false [invalid IP]",
                    "true  false [invalid IP]", "true isolated true [invalid IP]", ""):
            for exists in ("", "1"):   # a new agent, and one that was stopped
                rc, err, log = self.run_agent(*self.UP, net=net, exists=exists)
                self.assertEqual((rc, [l for l in log if l.startswith("start")]), (1, []), net)
                self.assertIn("not isolated", err)

    def test_an_agent_that_keeps_failing_is_stopped(self):
        rc, err, log = self.run_agent(*self.UP, state="1 starting")
        self.assertEqual((rc, log[-1]), (1, "stop agent-lfcbot agent-lfcbot-proxy"))
        self.assertIn("failed to start", err)

    def test_a_workspace_without_a_working_key_says_so(self):
        for said in ("fatal: could not read Username for 'https://github.com': terminal prompts disabled", "fatal: Authentication failed for 'https://github.com/o/r/'"):
            for before, command in (((), "'agent key lfcbot'"), (("claude",), "'agent claude key lfcbot'")):
                rc, err, log = self.run_agent(*before, *self.UP, state="1 starting", error=said, keys="k")
                self.assertEqual((rc, log[-1].split()[0]), (1, "stop"))
                self.assertIn(command, err)
                self.assertNotIn("fatal", err)

    def test_a_terminal_that_goes_away_ends_only_its_own_opencode(self):
        # It quits, its terminal hangs up, or its window is closed and the script is killed outright, as on Windows.
        for drop, want in (("", 0), ("HUP", -1), ("KILL", -9)):
            rc, _, log = self.run_agent("attach", "lfcbot", drop=drop)
            mine, other = (int(next(l for l in log if l.startswith(w)).split()[1]) for w in ("MINE", "OTHER"))
            alive = [lives(str(p)) for p in (mine, other)]
            os.kill(other, 9)
            self.assertEqual((rc, alive), (want, [False, True]))
            self.assertEqual(log[0], "exec agent-lfcbot agent-behind")   # the note is fresh when the screen opens
            self.assertRegex(next(l for l in log if " -it " in l), r"^exec -it -e AGENT_ATTACH=[0-9a-f]{16} agent-lfcbot opencode --server http://127\.0\.0\.1:4096$")

    def test_claude_up_gets_ssh_keys_and_no_engine_key(self):
        rc, _, log = self.run_agent("claude", *self.UP, keys="ssh-ed25519 AAAA me")
        self.assertEqual((rc, [l for l in log if l.startswith("ENV")]), (0, ["ENV key=unused pw=48 ssh=ssh-ed25519 AAAA me engines=127.0.0.1,127.0.0.1 limits=2,4g model="]))
        self.assertRegex(next(l for l in log if l.startswith("compose")), r"docker-compose\.yml -f \S+docker-compose\.claude\.yml up --no-start --no-build$")
        self.assertIn("claude-lfcbot_agent-net", next(l for l in log if l.startswith("network inspect")))
        self.assertIn("start claude-lfcbot-proxy claude-lfcbot", log)
        rc, err, log = self.run_agent("claude", *self.UP)
        self.assertEqual((rc, [l for l in log if l.startswith("compose")]), (1, []))
        self.assertIn("authorized_keys", err)

    def test_claude_and_opencode_share_the_limit(self):
        for args, running in ((("claude", *self.UP), "agent-lfcbot\nagent-other"), (self.UP, "claude-lfcbot\nclaude-other")):
            rc, err, log = self.run_agent(*args, running=running, keys="k")
            self.assertEqual((rc, [l for l in log if l.startswith(("compose", "start"))]), (1, []))
            self.assertIn("already running on server: " + running.replace("\n", " "), err)

    def test_claude_gets_the_models_only_when_asked(self):
        none, some = "ENV key=unused pw=48 ssh=k engines=127.0.0.1,127.0.0.1 limits=2,4g model=", "ENV key=sekret pw=48 ssh=k engines=host-gateway,127.0.0.1 limits=2,4g model=sekret"
        with mock.patch.dict(os.environ, AGENT_MODEL_KEY="left over"):
            for args, want in (((), none), (("--model",), some)):
                rc, err, log = self.run_agent("claude", *args, *self.UP, keys="k")
                self.assertEqual((rc, [l for l in log if l.startswith("ENV")]), (0, [want]), err)
                self.assertFalse([l for l in log if "sekret" in l and not l.startswith("ENV ")])
        for has, want in (("LLAMACPP_API_KEY=", 1), ("LLAMACPP_API_KEY=x", 0)):   # one that was made before
            rc, err, log = self.run_agent("claude", "--model", *self.UP, exists="1", found=f"server [A=b {has} C=d]")
            self.assertEqual((rc, bool([l for l in log if l.startswith("start")])), (want, not want), err)
        self.assertEqual(self.run_agent("--model", *self.UP)[::2], (1, []))

    def test_claude_commands_touch_only_the_claude_containers(self):
        self.assertEqual(self.run_agent("claude", "stop", "lfcbot")[2], ["stop claude-lfcbot claude-lfcbot-proxy"])
        self.assertEqual(self.run_agent("claude", "remove", "lfcbot")[2], ["rm -f claude-lfcbot claude-lfcbot-proxy"])
        rc, _, log = self.run_agent("claude", "attach", "lfcbot", drop="KILL")
        os.kill(int(next(l for l in log if l.startswith("OTHER")).split()[1]), 9)
        self.assertRegex(next(l for l in log if " -it " in l), r"^exec -it -e AGENT_ATTACH=[0-9a-f]{16} claude-lfcbot tmux new-session -A -s claude -c /work claude$")
        self.assertTrue(any(l.startswith("exec -i claude-lfcbot bash -c") for l in log))

    def test_claude_build_puts_its_image_on_the_agents(self):
        builds = [re.sub(r"\S+/", "", l) for l in self.run_agent("claude", "build")[2] if l.startswith("compose")]
        self.assertEqual(builds, ["compose -f docker-compose.yml build", "compose -f docker-compose.yml -f docker-compose.claude.yml build"])

    def test_on_another_machine(self):
        rc, err, log = self.run_agent("--on", "server", *self.UP, me="desktop")
        self.assertEqual((rc, self.hosts), (0, {"ssh://server"}))
        # The server's engine is on that Docker's own host. node3 has no address here, so it is left out, and said.
        self.assertIn("ENV key=deskkey pw=48 ssh= engines=host-gateway,127.0.0.1 limits=2,4g model=", log)
        self.assertIn("no address for node3", err)
        rc, _, log = self.run_agent(*self.UP, me="desktop")
        self.assertEqual((rc, self.hosts), (0, {"local"}))
        self.assertIn("ENV key=deskkey pw=48 ssh= engines=192.0.2.1,127.0.0.1 limits=4,6g model=", log)
        for bad in (("--on",), ("--on", "", "status"), ("--on", "server desktop", "status"), ("--on", "elsewhere", "status")):
            self.assertEqual(self.run_agent(*bad)[::2], (1, []))

    def test_claude_from_the_desktop_lets_in_the_desktops_own_keys(self):
        for where in ((), ("--on", "server")):
            rc, _, log = self.run_agent(*where, "claude", *self.UP, me="desktop", keys="theirs", pub="mine")
            self.assertEqual((rc, "ssh=mine " in next(l for l in log if l.startswith("ENV"))), (0, True))

    def test_no_agent_on_a_wsl_that_lets_containers_out(self):
        for where in ((), ("--on", "node3")):
            for wsl, want in (("3.0.3.0", 0), ("3.0.10", 0), ("2.7.14.0", 1), ("3.0.2.9", 1), ("", 1)):
                rc, err, log = self.run_agent(*where, *self.UP, me="desktop", wsl=wsl, exists="1")
                self.assertEqual((rc, bool([l for l in log if l.startswith("start")])), (want, not want), wsl)
        self.assertEqual(self.run_agent("--on", "server", *self.UP, me="desktop", wsl="2.7.14.0")[0], 0)

    def test_git_bash_gives_docker_windows_paths(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "cygpath"), "w") as f:
                f.write('#!/bin/bash\n[ "$1" = -m ] && echo M:/repo\n')
            os.chmod(f.name, 0o755)
            with mock.patch.dict(os.environ, PATH=d + ":" + os.environ["PATH"]):
                log = self.run_agent("claude", "build", me="desktop")[2]
        self.assertIn("compose -f M:/repo/server/docker/agent/docker-compose.yml build", log)

    def test_status_shows_every_machine_when_one_is_down(self):
        up = "\n  agent-lfcbot: Up 2 hours\n    This checkout is behind.\n  claude-lfcbot: Exited\n"
        rc, _, _ = self.run_agent("status", me="desktop", down="ssh://node3")
        self.assertEqual((rc, self.out), (0, "server" + up + "desktop" + up + "node3\n  no answer from its Docker: timed out\n"))
        self.assertEqual(self.hosts, {"ssh://server", "local", "ssh://node3"})
        windows = "'docker' is not recognized as an internal or external command,\r\noperable program or batch file.\n"
        self.run_agent("--on", "node3", "status", down="ssh://node3", error=windows)
        self.assertEqual(self.out, "node3\n  no Docker there\n")
        self.run_agent("--on", "node3", "status")
        self.assertEqual((self.out, self.hosts), ("node3" + up, {"ssh://node3"}))

    def test_bad_names_and_repos_are_refused(self):
        for args in (("up", "Bad Name", "https://github.com/o/r"), ("up", "ok", "git@github.com:o/r"), ("stop", "../x"), ("attach", ""),
                     ("claude", "up", "Bad Name", "https://github.com/o/r"), ("claude", "stop", "../x")):
            self.assertEqual(self.run_agent(*args)[::2], (1, []))


class Open(AgentScript):
    """`agent.sh <project>`, and `agent.sh` in a project's folder: find the workspace or make it, then open it."""
    REPO = "https://github.com/Owner/LFC-bot"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.git("init", "-q", "-b", "main", "work")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "one", cwd="work")
        self.git("clone", "-q", "--bare", "work", "Owner/LFC-bot")   # what GitHub shows without a sign-in
        self.git("remote", "add", "origin", self.REPO, cwd="work")
        github = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.file://{self.d}/.insteadOf", "GIT_CONFIG_VALUE_0": "https://github.com/"}
        patch = mock.patch.dict(os.environ, github)
        patch.start()
        self.addCleanup(patch.stop)
        self.git("fetch", "-q", "origin", cwd="work")

    def git(self, *args, cwd=""):
        return subprocess.run(["git", *args], cwd=os.path.join(self.d, cwd), capture_output=True, text=True, check=True).stdout

    def opened(self, *args, folder=False, me="desktop", **kw):
        """The exit code, and the machine and container whose screen opened."""
        rc, self.err, self.log = self.run_agent(*args, me=me, cwd=os.path.join(self.d, "work" if folder else ""), **kw)
        for l in self.log:
            if l.startswith("OTHER"):
                os.kill(int(l.split()[1]), 9)
        return rc, [l.split()[4] for l in self.log if l.startswith("exec -it")], sorted(self.hosts)

    def test_it_opens_where_the_workspace_is(self):
        here, there, node3 = (f"{m} {{}} {self.REPO}" for m in ("desktop", "server", "node3"))
        for found, where in (((there.format("false"), here.format("false")), "server"), ((there.format("false"), here.format("true")), "desktop"),
                             ((here.format("false"),), "desktop"), ((node3.format("false"), here.format("false")), "desktop")):
            for args, folder in ((("lfcbot",), False), ((), True)):
                rc, screens, _ = self.opened(*args, folder=folder, found="\n".join(found), exists="1")
                self.assertEqual((rc, screens), (0, ["agent-lfcbot"]), self.err)
                self.assertTrue(self.out.startswith(f"agent-lfcbot is on {where}"), self.out)
                self.assertEqual("another copy on" in self.out, len(found) == 2)
                self.assertFalse([l for l in self.log if l.startswith("compose")])

    def test_the_machine_can_be_picked(self):
        found = f"server true {self.REPO}\ndesktop false {self.REPO}"
        for args in (("lfcbot", "--on", "desktop"), ("--on", "desktop", "lfcbot")):
            self.assertEqual(self.opened(*args, found=found, exists="1"), (0, ["agent-lfcbot"], ["local"]))
        self.assertEqual(self.opened("claude", "lfcbot", "--on", "server", found=found, exists="1"), (0, ["claude-lfcbot"], ["ssh://server"]))

    def test_a_project_without_one_gets_it_on_the_server(self):
        for address in (self.REPO, self.REPO + ".git", "git@github.com:Owner/LFC-bot.git", "ssh://git@github.com/Owner/LFC-bot", "https://me:sekrit@github.com/Owner/LFC-bot/"):
            self.git("remote", "set-url", "origin", address, cwd="work")
            rc, screens, _ = self.opened(folder=True, down="ssh://node3", error="timed out")
            self.assertEqual((rc, screens), (0, ["agent-lfcbot"]), self.err)
            self.assertEqual(self.out.splitlines()[0], f"Making a workspace for {self.REPO} on server (no answer from: node3)")
            self.assertIn("limits=2,4g", next(l for l in self.log if l.startswith("ENV")))
            self.assertNotRegex(self.out + self.err + "".join(self.log), "Only in this folder|sekrit@")
        self.assertEqual(self.opened("mine", self.REPO)[:2], (0, ["agent-mine"]))

        self.opened(folder=True, down="ssh://node3", error="'docker' is not recognized")   # node3 today: nothing to miss there
        self.assertNotIn("no answer", self.out)

    def test_the_model_is_asked_for_by_name_or_folder_too(self):
        for args, folder in ((("claude", "--model"), True), (("claude", "--model", "lfcbot", self.REPO), False)):
            self.assertEqual(self.opened(*args, folder=folder, pub="mine")[:2], (0, ["claude-lfcbot"]), self.err)
            self.assertTrue(next(l for l in self.log if l.startswith("ENV")).endswith(" model=deskkey"), self.log)

    def test_it_says_what_stays_behind(self):
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "two", cwd="work")
        open(os.path.join(self.d, "work", "new.txt"), "w").close()
        self.assertEqual(self.opened(folder=True)[0], 0)
        self.assertIn("Only in this folder, so not in the workspace: 1 commits and 1 changed files\n", self.out)

    def test_nothing_starts_when_it_cannot_work(self):
        other = "server false https://github.com/Owner/lfcbot"
        for args, kw, why in ((("lfcbot",), {}, "has no workspace yet"), ((), {}, "name a project"),
                              (("x", "https://example.com/a/b"), {}, "the repo is"),
                              ((), {"folder": True, "found": other}, "is for https://github.com/Owner/lfcbot"), (("status", "--on"), {}, "--on takes"),
                              ((), {"folder": True, "image": "agent:1"}, "run 'agent build --on server' first"), (("claude",), {"folder": True, "image": "claude-agent:1"}, "run 'agent claude build --on server' first"),
                              ((), {"folder": True, "down": "ssh://server"}, "no answer from Docker on server"),
                              (("lfcbot",), {"found": f"server false {self.REPO}", "exists": "1", "running": "claude-lfcbot\nagent-other"}, "already running on server: claude-lfcbot agent-other")):
            rc, screens, _ = self.opened(*args, **kw)
            self.assertEqual((rc, screens, [l for l in self.log if l.startswith(("compose", "start"))]), (1, [], []), self.err)
            self.assertIn(why, self.err)
        self.assertEqual(self.opened("--help")[0], 2)
        self.assertIn("agent.sh status", self.err)
        self.assertIn("agent.sh ... --on", self.err)

    RULES = "deletion,non_fast_forward,pull_request"

    def test_a_key_is_checked_and_reaches_only_the_workspace(self):
        found = f"server true {self.REPO}"
        for kind, before in (("agent", ()), ("claude", ("claude",))):
            for github, may, said in ((f"push {self.RULES} never", "push", "can push branches to"), ("403", "read", "by hand")):
                rc, _, hosts = self.opened(*before, "key", "lfcbot", found=found, typed="\x16github_pat_Good1\r\n", github=github)
                self.assertEqual((rc, hosts), (0, ["local", "ssh://node3", "ssh://server"]), self.err)
                self.assertIn(f"KEY github_pat_Good1,{may}", self.log)
                self.assertIn(said, self.out)
                run = next(l for l in self.log if l.startswith("run"))
                self.assertRegex(run, rf"^run --rm -i --network none --read-only --volumes-from {kind}-lfcbot ")
                self.assertNotIn("github_pat", self.out + self.err + "".join(l for l in self.log if not l.startswith("KEY")))

    def test_a_key_that_could_change_main_is_refused(self):
        found, good = f"server true {self.REPO}", "github_pat_Good1\n"
        for typed, github, why in ((good, "push deletion,non_fast_forward never", 'no "pull_request" rule'), (good, "push", "rule"),
                                   (good, f"push {self.RULES} always", "bypass list"), (good, f"push {self.RULES} exempt", "bypass list"),
                                   (good, f"push {self.RULES}", "bypass list"), (good, "500", "didn't say"),
                                   ("github_pat_Bad\n", "403", "doesn't show"), ("ghp_classic\n", "403", "fine-grained"), ("", "403", "Ctrl+Shift+V"), ("\x16\n", "403", "Ctrl+Shift+V"),
                                   (good, "", "didn't say")):
            rc, _, _ = self.opened("key", "lfcbot", found=found, typed=typed, github=github)
            self.assertEqual((rc, [l for l in self.log if l.startswith(("run", "KEY"))]), (1, []), github)
            self.assertIn(why, self.err)
            self.assertNotRegex(self.out + self.err, "pat_(Good1|Bad)|classic")
        self.assertEqual(self.opened("key", "lfcbot", typed=good, github="403")[0], 1)   # no workspace
        self.assertEqual(self.opened("key", "lfcbot", found=found, typed=good, github="403", old="1")[0], 1)
        self.assertIn("from before keys", self.err)

    def test_a_private_repo_asks_for_its_key_before_the_first_start(self):
        args = ("x", "https://github.com/Owner/private")
        rc, screens, _ = self.opened(*args, typed="github_pat_Good1\n", github="403")
        self.assertEqual((rc, screens), (0, ["agent-x"]), self.err)
        order = [l.split()[0] for l in self.log if l.startswith(("compose", "KEY", "start"))]
        self.assertEqual(order, ["compose", "KEY", "start"])
        rc, screens, _ = self.opened(*args, typed="\n", github="403")
        self.assertEqual((rc, screens, [l for l in self.log if l.startswith("start")]), (1, [], []))
        self.assertIn("rm -f agent-x agent-x-proxy", self.log)

    def test_phone_sessions_open_in_the_claude_workspace(self):
        found = f"server true {self.REPO}"
        self.assertEqual(self.opened("claude", "phone", "lfcbot", found=found)[:2], (0, ["claude-lfcbot"]), self.err)
        self.assertRegex(next(l for l in self.log if l.startswith("exec -it")), r"claude-lfcbot tmux new-session -A -s phone agent-phone$")
        self.opened("claude", "phone", "lfcbot", "off", found=found)
        self.assertIn("exec claude-lfcbot agent-phone off", self.log)
        for args, found in ((("phone", "lfcbot"), found), (("claude", "phone", "lfcbot", "on"), found), (("claude", "phone", "lfcbot"), "")):
            rc, screens, _ = self.opened(*args, found=found)
            self.assertEqual((rc, screens, [l for l in self.log if l.startswith("exec claude")]), (1, [], []), args)

    def test_copy_takes_a_folder_in_and_never_a_secret(self):
        for path in ("data/snap/a.pdf", "data/app.db", "data/.env", "data/.env.local", "data/x.env", "data/.git/config"):
            os.makedirs(os.path.dirname(os.path.join(self.d, "work", path)), exist_ok=True)
            open(os.path.join(self.d, "work", path), "w").close()
        found = f"server false {self.REPO}"
        self.assertEqual(self.opened("claude", "copy", "lfcbot", "data/", folder=True, found=found)[0], 0, self.err)
        self.assertIn("TAR data/,data/app.db,data/snap/,data/snap/a.pdf", self.log)
        self.assertRegex(next(l for l in self.log if l.startswith("run")), r"^run --rm -i --network none --read-only --volumes-from claude-lfcbot --entrypoint tar .* -C /work --skip-old-files -xf -$")
        open(os.path.join(self.d, "work", "a\\b"), "w").close()   # as Windows writes a path
        for bad in ("", ".", "./", "..", "../work", "a\\b", "data/../data", self.d + "/work/data", "C:\\data", ".git", "none"):
            self.assertEqual(self.opened("copy", "lfcbot", bad, folder=True, found=found)[0], 1, bad)
            self.assertFalse([l for l in self.log if l.startswith(("run", "TAR"))], bad)
        self.assertEqual(self.opened("copy", "lfcbot", "data", folder=True)[0], 1)   # no workspace

    def test_the_ssh_entry_for_the_claude_app(self):
        entry = "Host claude-lfcbot\n  User attempt\n  ProxyCommand {}docker exec -i claude-lfcbot /usr/sbin/sshd -i\n  ConnectTimeout 120\n"
        for found, key, want in (("server true x", "", entry.format("ssh server ")), ("desktop true x", "identityfile ~/.ssh/one\n", entry.format("")),
                                 ("", "identityfile ~/.ssh/one\n", entry.format("ssh server ") + "  IdentityFile ~/.ssh/one\n"),
                                 ("", "identityfile a\nidentityfile b\n", entry.format("ssh server "))):
            self.assertEqual(self.opened("claude", "ssh", "lfcbot", found=found, key=key.replace("\n", "\\n"))[0], 0, self.err)
            self.assertEqual(self.out, want)
        self.assertEqual(self.opened("ssh", "lfcbot")[0], 1)


if __name__ == "__main__":
    unittest.main()
