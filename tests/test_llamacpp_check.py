"""Unit tests for server/scripts/llamacpp_check.py: the live-server, auth, template and
weights checks, with the HTTP layer replaced (no server needed). The static
checks and the command line are covered end to end by tests/test-llamacpp-stack.ps1.

Run:  python3 -I tests/test_llamacpp_check.py   (standard library only)
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server", "scripts"))
import llamacpp_check as lc  # noqa: E402


def levels():
    return [(lvl, subj) for lvl, subj, _ in lc.results]


def messages(level):
    return [msg for lvl, _, msg in lc.results if lvl == level]


class Base(unittest.TestCase):
    def setUp(self):
        lc.results.clear()
        self.real = lc.http_json

    def tearDown(self):
        lc.http_json = self.real


class Live(Base):
    INI = {"*": {}, "t": {"c": "65536"}}

    def fake(self, health=200, models=("t",), props=None, props_error=False, health_error=False):
        calls = []

        def f(url, data=None, timeout=15):
            calls.append(url)
            if url.endswith("/health"):
                if health_error:
                    raise OSError("connection refused")
                return health, {"status": "ok"}
            if "/models" in url:
                return 200, {"data": [{"id": m} for m in models]}
            if "/props" in url:
                if props_error:
                    raise OSError("404")
                return 200, props
            raise AssertionError(url)
        lc.http_json = f
        return calls

    def test_matching_context_and_one_slot_pass(self):
        self.fake(props={"default_generation_settings": {"n_ctx": 65536}, "total_slots": 1})
        lc.live_checks(self.INI, "http://llama.invalid:8090")
        self.assertEqual([l for l, _ in levels()], ["OK", "OK"])

    def test_a_quartered_context_fails(self):
        self.fake(props={"default_generation_settings": {"n_ctx": 16384}, "total_slots": 4})
        lc.live_checks(self.INI, "http://llama.invalid:8090")
        self.assertEqual(sorted(l for l, _ in levels()), ["FAIL", "FAIL", "OK"])
        self.assertTrue(any("serving n_ctx 16384 but the preset says c = 65536" in m for m in messages("FAIL")))
        self.assertTrue(any("total_slots = 4" in m for m in messages("FAIL")))

    def test_props_is_asked_without_autoload_and_with_the_tag_escaped(self):
        calls = self.fake(props={"default_generation_settings": {"n_ctx": 65536}, "total_slots": 1})
        lc.live_checks({"*": {}, "qwen3.6:35b-a3b-coding": {"c": "65536"}}, "http://llama.invalid:8090/")
        props = [c for c in calls if "/props" in c]
        self.assertEqual(props, ["http://llama.invalid:8090/props?model=qwen3.6%3A35b-a3b-coding&autoload=false"])

    def test_a_model_that_is_not_loaded_is_information(self):
        self.fake(props_error=True)
        lc.live_checks(self.INI, "http://llama.invalid:8090")
        self.assertEqual([l for l, _ in levels()], ["OK", "INFO"])

    def test_a_server_that_is_down_fails_and_stops(self):
        calls = self.fake(health_error=True)
        lc.live_checks(self.INI, "http://llama.invalid:8090")
        self.assertEqual(levels(), [("FAIL", "server")])
        self.assertEqual(len(calls), 1)

    def test_a_section_missing_from_the_server_is_a_warning(self):
        self.fake(models=("other",), props={"default_generation_settings": {"n_ctx": 65536}, "total_slots": 1})
        lc.live_checks(self.INI, "http://llama.invalid:8090")
        self.assertIn("WARN", [l for l, _ in levels()])

    def test_a_tag_listed_only_as_an_alias_is_present(self):
        # Router mode lists [qwen3:8b] as id "qwen3:8B"; the preset's alias keeps the tag (2026-10-13).
        def f(url, data=None, timeout=15):
            if url.endswith("/health"):
                return 200, {"status": "ok"}
            if "/models" in url:
                return 200, {"data": [{"id": "qwen3:8B", "aliases": ["qwen3:8b"]}]}
            return 200, {"default_generation_settings": {"n_ctx": 32768}, "total_slots": 1}
        lc.http_json = f
        lc.live_checks({"*": {}, "qwen3:8b": {"c": "32768"}}, "http://llama.invalid:8090")
        self.assertEqual([l for l, _ in levels()], ["OK", "OK"])


class Auth(Base):
    """The API key check (docs/engine-api-keys.md): /props without the key must be refused, and ours accepted."""
    INI = {"*": {}, "t": {"c": "65536"}}

    def setUp(self):
        super().setUp()
        self.real_bare = lc.http_status_without_key
        self.real_key = lc.API_KEY

    def tearDown(self):
        lc.http_status_without_key = self.real_bare
        lc.API_KEY = self.real_key
        super().tearDown()

    def run_with(self, key, bare, ours=200):
        lc.API_KEY = key
        lc.http_status_without_key = lambda url, timeout=15: bare
        sent = []

        def f(url, data=None, timeout=15):
            sent.append((url, dict(lc.auth_headers())))
            if url.endswith("/health"):
                return 200, {"status": "ok"}
            if "/models" in url:
                return 200, {"data": [{"id": "t"}]}
            if url.endswith("/props") and ours == 401:
                raise lc.urllib.error.HTTPError(url, 401, "Unauthorized", None, None)
            return ours, {"default_generation_settings": {"n_ctx": 65536}, "total_slots": 1}
        lc.http_json = f
        lc.live_checks(self.INI, "http://llama.invalid:8090", check_auth=True)
        return [(l, m) for l, s, m in lc.results if s == "auth"], sent

    def test_closed_to_strangers_and_open_to_us_passes(self):
        auth, sent = self.run_with("k1", bare=401)
        self.assertEqual([l for l, _ in auth], ["OK"])
        self.assertTrue(all(h == {"Authorization": "Bearer k1"} for _, h in sent))

    def test_a_key_that_did_not_take_fails(self):
        auth, _ = self.run_with("k1", bare=200)
        self.assertEqual([l for l, _ in auth], ["FAIL"])
        self.assertIn("did not take", auth[0][1])

    def test_our_key_refused_fails_and_stops(self):
        auth, sent = self.run_with("wrong", bare=401, ours=401)
        self.assertEqual([l for l, _ in auth], ["FAIL"])
        self.assertIn("refuses ours", auth[0][1])
        self.assertFalse([u for u, _ in sent if "/models" in u], "nothing past the auth check when we are refused")

    def test_no_key_against_a_server_that_wants_one_fails(self):
        auth, _ = self.run_with(None, bare=401)
        self.assertEqual([l for l, _ in auth], ["FAIL"])
        self.assertIn("none was found", auth[0][1])

    def test_no_key_on_an_open_server_is_a_warning(self):
        auth, sent = self.run_with(None, bare=200)
        self.assertEqual([l for l, _ in auth], ["WARN"])
        self.assertTrue(all(h == {} for _, h in sent))

    def test_the_key_is_never_in_a_message(self):
        for bare, ours in ((401, 200), (200, 200), (401, 401)):
            lc.results.clear()
            auth, _ = self.run_with("s3cret-key-value", bare=bare, ours=ours)
            self.assertFalse(any("s3cret-key-value" in m for _, _, m in lc.results))

    def test_read_api_key_order_and_comments(self):
        import tempfile
        old = {k: os.environ.pop(k, None) for k in ("LLAMACPP_API_KEY", "LLAMACPP_API_KEY_FILE")}
        try:
            with tempfile.NamedTemporaryFile("w", delete=False) as f:
                f.write("# fleet\n\n  first-key  \n# household\nsecond-key\n")
            self.assertEqual(lc.read_api_key(f.name), "first-key")
            os.environ["LLAMACPP_API_KEY"] = "from-env"
            self.assertEqual(lc.read_api_key(f.name), "from-env")
            del os.environ["LLAMACPP_API_KEY"]
            self.assertIsNone(lc.read_api_key(f.name + ".absent"))
            os.unlink(f.name)
        finally:
            for k, v in old.items():
                if v is not None:
                    os.environ[k] = v


class ServerOnlyImport(Base):
    # A GGUF under /models that only the server serves (the household vision seat, 2026-11-09): pinned like an import.
    SHA = "b" * 64

    def run_with(self, source, weights):
        seats = {"v:8b": {"num_ctx": "32768", "num_gpu": "-", "from": "-", "weights": weights, "source": source}}
        lc.static_checks({"*": {}, "v:8b": {"model": "/models/v-Q4_K_M.gguf", "c": "32768", "alias": "v:8b", "parallel": "1"}}, seats)

    def test_a_pinned_server_only_gguf_passes(self):
        self.run_with("import-server", "sha256:" + self.SHA)
        self.assertIn("weights are a GGUF file pinned by server-seats.tsv (bbbbbbbbbbbb...)", messages("OK"))
        self.assertEqual(messages("WARN") + messages("FAIL"), [])

    def test_an_unpinned_server_only_gguf_warns(self):
        self.run_with("import-server", "-")
        self.assertEqual(len(messages("WARN")), 1)

    def test_a_pull_seat_with_a_gguf_file_is_not_treated_as_pinned(self):
        self.run_with("pull", "sha256:" + self.SHA)
        self.assertEqual(len(messages("WARN")), 1)


class ChatTemplate(Base):
    # gpt-oss's GGUF carries no usable template; its seat loads one from the repo (2026-10-23).
    SEATS = {"g:1": {"num_ctx": "65536", "num_gpu": "-", "from": "-", "weights": "sha256:" + "a" * 64, "source": "import-server"}}

    def run_with(self, tpl):
        sec = {"model": "/models/g-1.gguf", "c": "65536", "alias": "g:1", "parallel": "1"}
        if tpl is not None:
            sec["chat-template-file"] = tpl
        lc.static_checks({"*": {}, "g:1": sec}, self.SEATS)

    def test_the_repo_template_passes(self):
        self.run_with("/config/templates/openai-gpt-oss-120b.jinja")
        self.assertIn("chat template openai-gpt-oss-120b.jinja is in the repo", messages("OK"))
        self.assertEqual(messages("FAIL"), [])

    def test_a_template_missing_from_the_repo_fails(self):
        self.run_with("/config/templates/no-such.jinja")
        self.assertEqual(len(messages("FAIL")), 1)

    def test_a_path_outside_the_mounted_folder_fails(self):
        self.run_with("/models/some.jinja")
        self.assertEqual(len(messages("FAIL")), 1)

    def test_no_template_key_is_not_checked(self):
        self.run_with(None)
        self.assertFalse(any("chat template" in m for m in messages("OK")))
        self.assertEqual(messages("FAIL"), [])


class Weights(Base):
    # The pinned GGUF is really under /models (ContainerBlobs reads it through docker exec, at the preset's path).
    def setUp(self):
        super().setUp()
        import hashlib
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.body = b"GGUF" + b"\x00" * 60
        self.sha = hashlib.sha256(self.body).hexdigest()

    def tearDown(self):
        self.tmp.cleanup()
        super().tearDown()

    def write(self, body):
        with open(os.path.join(self.tmp.name, "t-1.gguf"), "wb") as fh:
            fh.write(body)

    INI = {"*": {}, "t:1": {"model": "/models/t-1.gguf"}}

    def seats(self, source="import-server", sha=None):
        return {"t:1": {"source": source, "from": "-", "weights": "sha256:" + (sha or self.sha)}}

    def check(self, rehash=False, seats=None):
        lc.weights_checks(self.INI, seats if seats is not None else self.seats(), lc.LocalBlobs(self.tmp.name), rehash)

    def test_a_present_gguf_passes(self):
        self.write(self.body)
        self.check()
        self.assertEqual([l for l, _ in levels()], ["OK"])

    def test_a_missing_file_fails_and_says_how_to_get_it(self):
        self.check()
        self.assertEqual(len(messages("FAIL")), 1)
        self.assertIn("put its GGUF back in ~/models", messages("FAIL")[0])

    def test_a_file_that_is_not_gguf_fails(self):
        self.write(b"<html>rate limited</html>")
        self.check()
        self.assertEqual(len(messages("FAIL")), 1)

    def test_an_empty_file_fails(self):
        self.write(b"")
        self.check()
        self.assertEqual(len(messages("FAIL")), 1)

    def test_hash_matches_the_pin(self):
        self.write(self.body)
        self.check(rehash=True)
        self.assertEqual([l for l, _ in levels()], ["OK"])
        self.assertIn("sha256 matches", messages("OK")[0])

    def test_hash_catches_bytes_that_are_not_the_pinned_weights(self):
        # Right name and magic, wrong bytes (a corrupted or partial download): only --hash sees it.
        self.write(b"GGUF" + b"\x01" * 60)
        self.check()
        self.assertEqual(messages("FAIL"), [])
        lc.results.clear()
        self.check(rehash=True)
        self.assertEqual(len(messages("FAIL")), 1)

    def test_an_unpinned_model_path_is_left_to_the_static_check(self):
        self.check(seats={})
        self.assertEqual(lc.results, [])
        self.check(seats=self.seats(source="pull"))
        self.assertEqual(lc.results, [])

    def test_the_container_reader_parses_stat_and_magic(self):
        calls = []

        class R:
            def __init__(self, code, out):
                self.returncode, self.stdout = code, out

        def run(cmd, capture_output, timeout):
            calls.append(cmd)
            if cmd[3] == "sha256sum":
                return R(0, (self.sha + "  /models/t-1.gguf\n").encode())
            return R(0, b"64\nGGUF")
        lc.weights_checks(self.INI, self.seats(), lc.ContainerBlobs("llamacpp-server", run), True)
        self.assertEqual([l for l, _ in levels()], ["OK"])
        self.assertEqual(calls[0][:3], ["docker", "exec", "llamacpp-server"])
        self.assertIn("/models/t-1.gguf", calls[0])

    def test_the_container_reader_reports_a_missing_file(self):
        run = lambda cmd, capture_output, timeout: type("R", (), {"returncode": 1, "stdout": b""})()
        lc.weights_checks(self.INI, self.seats(), lc.ContainerBlobs("llamacpp-server", run))
        self.assertEqual(len(messages("FAIL")), 1)

    def test_hash_without_a_weights_option_is_a_usage_error(self):
        self.assertEqual(lc.main(["--hash"]), 2)



class SplitWeights(Base):
    # A split GGUF (Qwen4, 2026-12-11): the preset names file 1 of 3 and llama-server loads the other two from beside
    # it, so the seat table pins all three, in order, and the weights check reads every one of them.
    def setUp(self):
        super().setUp()
        import hashlib
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.bodies = [b"GGUF" + bytes([i]) * 60 for i in (1, 2, 3)]
        self.shas = [hashlib.sha256(b).hexdigest() for b in self.bodies]
        self.names = ["m-%05d-of-00003.gguf" % i for i in (1, 2, 3)]

    def tearDown(self):
        self.tmp.cleanup()
        super().tearDown()

    def write(self, skip=None, bodies=None):
        for i, (name, body) in enumerate(zip(self.names, bodies or self.bodies)):
            if i != skip:
                with open(os.path.join(self.tmp.name, name), "wb") as fh:
                    fh.write(body)

    INI = {"*": {}, "m": {"model": "/models/m-00001-of-00003.gguf", "c": "65536", "parallel": "1"}}

    def seats(self, shas=None):
        pins = ",".join("sha256:" + h for h in (self.shas if shas is None else shas))
        return {"m": {"num_ctx": "65536", "num_gpu": "-", "from": "-", "weights": pins, "source": "import-server"}}

    def check(self, rehash=False, seats=None):
        lc.weights_checks(self.INI, seats or self.seats(), lc.LocalBlobs(self.tmp.name), rehash)

    def test_the_shard_names_follow_the_first(self):
        self.assertEqual(lc.shard_names("m-00001-of-00003.gguf"), self.names)
        self.assertEqual(lc.shard_names("v-Q4_K_M.gguf"), ["v-Q4_K_M.gguf"])

    def test_one_pin_per_file_passes_the_static_check(self):
        lc.static_checks(self.INI, self.seats())
        self.assertEqual(messages("FAIL") + messages("WARN"), [])
        self.assertTrue(any("all 3 files" in m for m in messages("OK")))

    def test_pinning_only_the_first_file_fails(self):
        # The gap this closes: shards 2 and 3 (33 GB) were never hashed.
        lc.static_checks(self.INI, self.seats(shas=self.shas[:1]))
        self.assertEqual(len(messages("FAIL")), 1)
        self.assertIn("one of 3 files, but server-seats.tsv pins 1", messages("FAIL")[0])

    def test_every_file_present_and_hashed_passes(self):
        self.write()
        self.check(rehash=True)
        self.assertEqual([l for l, _ in levels()], ["OK"])
        self.assertIn("all 3 files) and their sha256 matches", messages("OK")[0])

    def test_a_missing_later_file_fails(self):
        self.write(skip=2)
        self.check()
        self.assertEqual(len(messages("FAIL")), 1)
        self.assertIn("m-00003-of-00003.gguf are not there", messages("FAIL")[0])

    def test_hash_catches_wrong_bytes_in_a_later_file(self):
        bodies = list(self.bodies)
        bodies[1] = b"GGUF" + b"\x09" * 60
        self.write(bodies=bodies)
        self.check()
        self.assertEqual(messages("FAIL"), [])
        lc.results.clear()
        self.check(rehash=True)
        self.assertEqual(len(messages("FAIL")), 1)
        self.assertIn("m-00002-of-00003", messages("FAIL")[0])
        self.assertEqual(messages("OK"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
