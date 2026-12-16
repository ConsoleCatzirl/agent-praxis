"""Tests for commit-message-limits.py: a good message passes; a subject over 50, a subject ending in a period, a
non-blank second line and a body line over 72 are refused with the line named; a body line whose only unbreakable part
is a path or URL is allowed; a missing file fails open; the script refuses a commit through a real git hook.
Run: python3 -I test_commit_message_limits.py"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "commit-message-limits.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def run(text=None, path=None):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "MSG" if path is None else Path(path)
        if text is not None:
            p.write_text(text)
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(p)], capture_output=True, text=True)
        return r.returncode, r.stderr


class Limits(unittest.TestCase):
    def test_a_good_message_passes(self):
        self.assertEqual(run("Add the check\n\nThe body says what and why.\n\nCo-Authored-By: A <a@b>\n")[0], 0)

    def test_a_subject_of_51_is_refused_and_50_passes(self):
        self.assertEqual(run("x" * 50 + "\n")[0], 0)
        code, err = run("x" * 51 + "\n")
        self.assertEqual(code, 1); self.assertIn("subject is 51", err)

    def test_a_subject_ending_in_a_period_is_refused(self):
        code, err = run("Add the check.\n"); self.assertEqual(code, 1); self.assertIn("period", err)

    def test_a_second_line_that_is_not_blank_is_refused(self):
        code, err = run("Add the check\nbody right under it\n"); self.assertEqual(code, 1); self.assertIn("line 2", err)

    def test_a_body_line_over_72_is_refused_with_its_number(self):
        code, err = run("Add the check\n\n" + ("word " * 14).strip() + " ab\n"); self.assertEqual(code, 0)  # 72 exactly
        code, err = run("Add the check\n\n" + ("word " * 15).strip() + "\n"); self.assertEqual(code, 1)  # 74
        code, err = run("Add the check\n\n" + ("word " * 16).strip() + "\n"); self.assertEqual(code, 1); self.assertIn("line 3 is 79", err)

    def test_a_line_with_only_an_unbreakable_path_over_the_limit_is_allowed(self):
        self.assertEqual(run("Add the check\n\nSee " + "a/" * 40 + "file.md\n")[0], 0)

    def test_a_line_of_ordinary_words_whose_last_word_crosses_the_limit_is_refused(self):
        line = "Pattern: Rewrite an Identity in Git History, implemented by the new skill"  # 73, from a real commit
        code, err = run("Add the check\n\n" + line + "\n"); self.assertEqual(code, 1); self.assertIn("line 3 is 73", err)
        self.assertEqual(run("Add the check\n\nSee https://example.com/" + "a" * 70 + "\n")[0], 0)  # a URL still passes

    def test_comment_lines_are_ignored(self):
        self.assertEqual(run("Add the check\n\n# " + "x" * 100 + "\n")[0], 0)

    def test_a_list_without_the_serial_comma_is_warned_of_and_still_passes(self):
        code, err = run("Add the check\n\nSay the text, the Rule and the Plans.\n")
        self.assertEqual(code, 0); self.assertIn("warning", err); self.assertIn("line 3", err)
        code, err = run("x" * 51 + "\n\nSay the text, the Rule and the Plans.\n")
        self.assertEqual(code, 1); self.assertIn("subject is 51", err); self.assertIn("warning", err)

    def test_a_list_with_the_serial_comma_prints_no_warning(self):
        code, err = run("Add the check\n\nSay the text, the Rule, and the Plans.\n")
        self.assertEqual(code, 0); self.assertNotIn("warning", err)

    def test_a_missing_file_fails_open(self):
        code, err = run(path="/nonexistent/MSG"); self.assertEqual(code, 0); self.assertIn("not checked", err)

    def test_a_real_git_commit_with_a_long_subject_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d); subprocess.run(["git", "-C", d, "init", "-q"], env=ENV, check=True)
            hooks = repo / "hooks"; hooks.mkdir()
            h = hooks / "commit-msg"; h.write_text(f'#!/bin/sh\nexec {sys.executable} -I {SCRIPT} "$@"\n'); h.chmod(0o755)
            subprocess.run(["git", "-C", d, "config", "core.hooksPath", str(hooks)], env=ENV, check=True)
            (repo / "f").write_text("x")
            subprocess.run(["git", "-C", d, "add", "f"], env=ENV, check=True)
            bad = subprocess.run(["git", "-C", d, "commit", "-q", "-m", "x" * 60], env=ENV, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0); self.assertIn("subject is 60", bad.stderr)
            self.assertNotEqual(subprocess.run(["git", "-C", d, "log"], env=ENV, capture_output=True).returncode, 0)
            ok = subprocess.run(["git", "-C", d, "commit", "-q", "-m", "x" * 40], env=ENV, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)


if __name__ == "__main__":
    unittest.main()
