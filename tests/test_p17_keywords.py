"""P-17 D-P17-1 / D-P17-2 (the user, 2026-12-04, after Assemble Anything v2 missed SOP and customer service):
central keywords reach the CV or the letter, the ad's repetition sets the weight, and a keyword backed only by a
synonym becomes a yes/no question for the user."""
import os
import subprocess
import unittest

from hcb import engine, util

KC = util.ROOT / "engine" / "build" / "keyword_check.py"


class KeywordCheckSelftest(unittest.TestCase):
    def test_selftest_covers_central_weight_and_ask(self):
        env = dict(os.environ, HCB_PRIVATE_DIR=str((util.ROOT / "examples" / "candidate").resolve()))
        out = subprocess.run([engine.ENGINE_PY, str(KC), "--selftest"], capture_output=True, text=True, env=env)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        for code in ("CENTRAL", "WEIGHT", "ASK"):
            self.assertIn(code, out.stdout)
        self.assertNotIn("MAL", out.stdout)


class BriefCarriesQuestions(unittest.TestCase):
    def test_ask_lines_reach_the_brief(self):
        res = {"all_passed": True, "engine_unchanged": True, "folder": "/tmp/x", "steps": [
            {"cmd": "keyword_check.py", "exit": 0, "stdout_tail":
                "[WARN KEYWORDS] ASK: 'SOP' (peso 3) solo se respalda por sinonimo\nKEYWORDS: 5 de 18", "stderr_tail": ""}]}
        b = engine.brief(res)
        self.assertEqual(b.get("ask"), ["'SOP' (peso 3) solo se respalda por sinonimo"])
        self.assertEqual(b["fix"], [])

    def test_no_questions_no_key(self):
        res = {"all_passed": True, "engine_unchanged": True, "folder": "/tmp/x",
               "steps": [{"cmd": "verify.py", "exit": 0, "stdout_tail": "ok", "stderr_tail": ""}]}
        self.assertNotIn("ask", engine.brief(res))


class ConfigSwitches(unittest.TestCase):
    def test_rollback_switches_exist_and_are_on(self):
        text = (util.ROOT / "config" / "system.yaml").read_text(encoding="utf-8")
        for flag in ("central_literal", "weight_from_ad", "ask_weak_cover"):
            self.assertRegex(text, rf"\n  {flag}: true\b", flag)


if __name__ == "__main__":
    unittest.main()
