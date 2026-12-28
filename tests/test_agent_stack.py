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
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
AGENT = os.path.join(ROOT, "server", "docker", "agent")
STUB = '''#!/bin/bash
echo "$*" >> "$STUB_LOG"
case "$1 $2" in
  "ps --filter") echo "$STUB_RUNNING" ;;
  "container inspect") [ -n "$STUB_EXISTS" ] ;;
  "network inspect") echo "$STUB_NET" ;;
  "inspect -f") echo "$STUB_STATE" ;;
  "exec -it")   # two terminals' clients, this one's and another's, and then maybe a dropped connection
    env "$4" sleep 30 >/dev/null 2>&1 & echo "MINE $!" >> "$STUB_LOG"
    AGENT_ATTACH=other sleep 30 >/dev/null 2>&1 & echo "OTHER $!" >> "$STUB_LOG"
    [ -z "$STUB_DROP" ] || kill -HUP $PPID ;;
  "exec agent-lfcbot") shift 2; exec "$@" ;;
  "compose -f") echo "ENV key=$LLAMACPP_API_KEY pw=${#OPENCODE_PASSWORD}" >> "$STUB_LOG" ;;
esac
'''


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def jsonc(text):
    return json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))


class Compose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = dict(os.environ, AGENT_PROJECT="t", AGENT_REPO="r", LLAMACPP_API_KEY="k", OPENCODE_PASSWORD="p")
        out = subprocess.run(["docker", "compose", "-f", os.path.join(AGENT, "docker-compose.yml"), "config", "--format", "json"],
                             env=env, capture_output=True, text=True, check=True).stdout
        cls.c = json.loads(out)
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
        binds = {v["target"]: v.get("read_only") for v in self.agent["volumes"] if v["type"] == "bind"}
        self.assertEqual(binds, {"/etc/agent/opencode.jsonc": True, "/etc/agent/read-budget": True})
        self.assertEqual({v["target"] for v in self.agent["volumes"] if v["type"] == "volume"}, {"/work", "/state", "/cache"})
        self.assertNotIn("volumes", self.proxy)

    def test_hardening_and_measured_limits(self):
        for s in (self.agent, self.proxy):
            self.assertEqual((s["cap_drop"], s["security_opt"], s["read_only"]), (["ALL"], ["no-new-privileges:true"], True))
            self.assertFalse(s.get("privileged") or s.get("cap_add"))
        a = self.agent
        self.assertEqual((float(a["cpus"]), a["cpu_shares"], int(a["mem_limit"]), a["pids_limit"]), (2.0, 2, 4 * 1024 ** 3, 1024))


class Files(unittest.TestCase):
    def test_allowlist(self):
        lines = [l for l in read("server", "docker", "agent", "squid.conf").splitlines() if l and not l.startswith("#")]
        self.assertEqual([l for l in lines if l.startswith("http_access")],
                         ["http_access allow CONNECT web tls", "http_access deny CONNECT",
                          "http_access allow engine engine_port engine_api", "http_access deny all"])
        for want in ("acl web dstdomain github.com registry.npmjs.org nodejs.org", "acl tls port 443", "acl engine_port port 8090",
                     "acl engine dstdomain host.docker.internal", "acl engine_api urlpath_regex ^/v1/"):
            self.assertIn(want, lines)
        self.assertEqual(sum(l.startswith("acl ") for l in lines), 6)

    def test_model_matches_the_fleet_config(self):
        a = jsonc(read("server", "docker", "agent", "opencode.jsonc"))
        provider, model = a["model"].split("/", 1)
        fleet = jsonc(read("opencode", "global", "opencode.jsonc"))["providers"][provider]["models"][model]
        mine = a["providers"][provider]["models"][model]
        for k in ("limit", "capabilities"):
            self.assertEqual(mine[k], fleet[k])
        self.assertEqual(a["providers"][provider]["settings"]["apiKey"], "{env:LLAMACPP_API_KEY}")


class Entrypoint(unittest.TestCase):
    """The real script with a stand-in opencode, on a source repo whose default branch is main."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.git("init", "-q", "-b", "main", "src", cwd=self.d)
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "one", cwd=self.d + "/src")
        for name, body in (("opencode", 'echo "serve $*"'), ("sleep", ":")):
            with open(os.path.join(self.d, name), "w") as f:
                f.write("#!/bin/bash\n" + body + "\n")
            os.chmod(f.name, 0o755)
        os.mkdir(self.d + "/work")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.d + "/work", capture_output=True, text=True, check=True).stdout.strip()

    def start(self, if_inet6="1 01 80 10 80 lo\n"):
        with open(self.d + "/if6", "w") as f:
            f.write(if_inet6)
        env = dict(os.environ, PATH=self.d + ":" + os.environ["PATH"], WORK=self.d + "/work", IF_INET6=self.d + "/if6",
                   PROXY_HOST="127.0.0.1", AGENT_REPO="file://" + self.d + "/src")
        return subprocess.run(["bash", os.path.join(AGENT, "entrypoint.sh")], env=env, capture_output=True, text=True)

    def test_first_start_finishes_an_interrupted_one_and_blocks_pushes(self):
        self.git("init", "-q", ".")   # what a clone that was cut off leaves
        self.assertEqual(self.start().stdout, "serve serve --hostname 127.0.0.1 --port 4096\n")
        self.assertEqual(self.git("branch", "--show-current"), "agent/start")
        self.assertEqual(self.git("remote", "get-url", "--push", "origin"), "https://push-disabled.invalid/")

    def test_a_later_start_keeps_the_work(self):
        self.start()
        self.git("checkout", "-q", "-b", "mine")
        with open(self.d + "/work/new.txt", "w") as f:
            f.write("x")
        self.git("remote", "set-url", "--push", "origin", "https://example.com/")
        self.assertEqual(self.start().returncode, 0)
        self.assertEqual((self.git("branch", "--show-current"), self.git("status", "--short")), ("mine", "?? new.txt"))
        self.assertEqual(self.git("remote", "get-url", "--push", "origin"), "https://push-disabled.invalid/")

    def test_ipv6_stops_it(self):
        r = self.start("1 01 80 10 80 lo\nfe80 02 40 20 80 eth0\n")
        self.assertEqual((r.returncode, r.stdout, os.listdir(self.d + "/work")), (1, "", []))


class Script(unittest.TestCase):
    def run_agent(self, *args, running="", exists="", net="true isolated false [invalid IP]", state="0 healthy", drop=""):
        with tempfile.TemporaryDirectory() as d:
            stub, log = os.path.join(d, "docker"), os.path.join(d, "log")
            with open(stub, "w") as f:
                f.write(STUB)
            os.chmod(stub, 0o755)
            open(log, "w").close()
            env = dict(os.environ, DOCKER=stub, STUB_LOG=log, STUB_RUNNING=running, STUB_EXISTS=exists,
                       STUB_NET=net, STUB_STATE=state, STUB_DROP=drop, LLAMACPP_API_KEY="sekret")
            r = subprocess.run(["bash", os.path.join(ROOT, "server", "scripts", "agent.sh"), *args], env=env, capture_output=True, text=True)
            with open(log) as f:
                return r.returncode, r.stderr, f.read().splitlines()

    UP = ("up", "lfcbot", "https://github.com/o/r")

    def test_up_passes_the_key_through_the_environment_only(self):
        rc, _, log = self.run_agent(*self.UP)
        self.assertEqual(rc, 0)
        self.assertIn("ENV key=sekret pw=48", log)
        self.assertFalse([l for l in log if "sekret" in l and not l.startswith("ENV ")])

    def test_one_agent_at_a_time(self):
        rc, err, log = self.run_agent(*self.UP, running="agent-other")
        self.assertEqual((rc, [l for l in log if l.startswith("compose")]), (1, []))
        self.assertIn("agent-other is running", err)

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

    def test_a_terminal_that_goes_away_ends_only_its_own_opencode(self):
        for drop, want in (("", 0), ("1", 129)):
            rc, _, log = self.run_agent("attach", "lfcbot", drop=drop)
            mine, other = (int(next(l for l in log if l.startswith(w)).split()[1]) for w in ("MINE", "OTHER"))
            alive = [os.path.exists(f"/proc/{p}/environ") and b"sleep" in open(f"/proc/{p}/cmdline", "rb").read() for p in (mine, other)]
            os.kill(other, 9)
            self.assertEqual((rc, alive), (want, [False, True]))
            self.assertRegex(log[0], r"^exec -it -e AGENT_ATTACH=[0-9a-f]{16} agent-lfcbot opencode --server http://127\.0\.0\.1:4096$")

    def test_bad_names_and_repos_are_refused(self):
        for args in (("up", "Bad Name", "https://github.com/o/r"), ("up", "ok", "git@github.com:o/r"), ("stop", "../x"), ("attach", "")):
            self.assertEqual(self.run_agent(*args)[::2], (1, []))


if __name__ == "__main__":
    unittest.main()
