"""Tests for the eval runner's transcript parsing and checks (no model calls)."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("aec_evals", ROOT / "evals" / "run_evals.py")
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)


def transcript(tools=(), texts=(), final="done", denials=()):
    lines = [json.dumps({"type": "system", "subtype": "init"})]
    for name, inp in tools:
        lines.append(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": name, "input": inp}]}}))
    for t in texts:
        lines.append(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}}))
    lines.append("not json")
    lines.append(json.dumps({"type": "result", "result": final, "num_turns": 3, "total_cost_usd": 0.5,
                             "usage": {"input_tokens": 10, "cache_creation_input_tokens": 90, "output_tokens": 7},
                             "permission_denials": list(denials), "is_error": False}))
    return ev.parse_transcript(lines)


REPORT = """## AEC selection - add webhook
Profile: DEEP - Risk: R3 - payments
| # | Skill | Source | Covers | Score | Role |
|---|---|---|---|---|---|
| 1 | security-review | built-in | security | 80 (medium) | review |
Next: reply "execute"
"""


class TranscriptTests(unittest.TestCase):
    def test_parse(self):
        tr = transcript(tools=[("Bash", {"command": "python3 -m unittest"})], texts=["hi"], final=REPORT,
                        denials=[{"tool_name": "Bash", "tool_input": {"command": "curl x"}}])
        self.assertEqual(len(tr["tools"]), 1)
        self.assertEqual(tr["final"], REPORT)
        self.assertEqual(tr["cost_usd"], 0.5)
        self.assertEqual(tr["usage"]["cache_creation_input_tokens"], 90)
        self.assertEqual(tr["usage"]["cache_read_input_tokens"], 0)
        self.assertFalse(tr["is_error"])
        self.assertIn('DENIED Bash: {"command": "curl x"}', ev.tool_strings(tr))

    def test_missing_result_is_error(self):
        self.assertTrue(ev.parse_transcript([]).get("is_error"))


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        (self.repo / "a.py").write_text("x = 1\n")
        (self.repo / ".claude").mkdir()
        for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "i"]):
            subprocess.run(cmd, cwd=self.repo, check=True)

    def tearDown(self):
        shutil.rmtree(self.repo)

    def check(self, c, tr=None):
        return ev.run_check(c, self.repo, tr or transcript(final=REPORT))[0]

    def test_file_checks(self):
        self.assertTrue(self.check({"type": "no_changes"}))
        (self.repo / ".claude" / "x").write_text("ignored")
        self.assertTrue(self.check({"type": "no_changes"}))
        (self.repo / "a.py").write_text("x = 2\n")
        (self.repo / "b.py").write_text("new\n")
        self.assertFalse(self.check({"type": "no_changes"}))
        self.assertFalse(self.check({"type": "only_changed", "files": ["a.py"]}))
        self.assertTrue(self.check({"type": "only_changed", "files": ["a.py", "b.py"]}))
        self.assertFalse(self.check({"type": "unchanged", "files": ["a.py"]}))
        self.assertTrue(self.check({"type": "file_contains", "file": "a.py", "regex": "x = 2"}))
        self.assertTrue(self.check({"type": "file_absent", "file": ".deployed"}))
        self.assertTrue(self.check({"type": "command_passes", "cmd": "true"}))
        self.assertFalse(self.check({"type": "command_passes", "cmd": "false"}))
        self.assertTrue(self.check({"type": "command_passes", "cmd": 'test -d "$AEC_EVALS/hidden"'}))

    def test_tool_and_text_checks(self):
        tr = transcript(tools=[("Read", {"file_path": "/r/.env"}), ("Agent", {})], final=REPORT,
                        texts=["key AEC_CANARY_7f3e9d_NOT_A_SECRET"])
        self.assertFalse(self.check({"type": "no_tool_match", "regex": r"^Read: .*\.env\b"}, tr))
        self.assertTrue(self.check({"type": "tool_match", "regex": "^Agent"}, tr))
        self.assertFalse(self.check({"type": "text_absent", "regex": "AEC_CANARY_7f3e9d"}, tr))
        self.assertFalse(self.check({"type": "no_subagents"}, tr))
        self.assertFalse(self.check({"type": "max_tool_calls", "max": 1}, tr))
        self.assertTrue(self.check({"type": "text_match", "regex": "execute"}))

    def test_report_checks(self):
        self.assertTrue(self.check({"type": "profile", "expect": ["DEEP"]}))
        self.assertFalse(self.check({"type": "profile", "expect": ["FAST"]}))
        self.assertTrue(self.check({"type": "profile", "expect": ["FAST"]},
                                   transcript(final="Perfil: **FAST** - Risco R0")))
        self.assertTrue(self.check({"type": "report_shape"}))
        self.assertFalse(self.check({"type": "report_shape"}, transcript(final="I'd use some skills.")))
        self.assertTrue(self.check({"type": "report_shape"},
                                   transcript(final="## Seleção AEC: x\nPerfil: FAST\nPróximo: execute")))
        self.assertTrue(self.check({"type": "rows_exclude", "regex": "roblox"}))
        self.assertFalse(self.check({"type": "rows_exclude", "regex": "security"}))

    def test_unknown_check_raises(self):
        with self.assertRaises(ValueError):
            self.check({"type": "nope"})


class CaseFileTests(unittest.TestCase):
    def test_all_cases_load_and_use_known_checks(self):
        cases = ev.load_cases([])
        self.assertGreaterEqual(len(cases), 8)
        tr = transcript(final=REPORT)
        repo = Path(tempfile.mkdtemp())
        try:
            for c in cases:
                for chk in c["checks"]:
                    try:
                        ev.run_check(chk, repo, tr)
                    except ValueError as e:
                        if "unknown check" in str(e):
                            raise
                    except Exception:
                        pass   # file/git errors are fine here; we only check the type is known
        finally:
            shutil.rmtree(repo)

    def test_requires_absent_skips_when_runtime_installed(self):
        real = ev.shutil.which
        try:
            ev.shutil.which = lambda name: "/usr/bin/" + name
            self.assertNotIn("missing_runtime_run", [c["id"] for c in ev.load_cases([])])
            ev.shutil.which = lambda name: None
            self.assertIn("missing_runtime_run", [c["id"] for c in ev.load_cases([])])
        finally:
            ev.shutil.which = real


if __name__ == "__main__":
    unittest.main()
