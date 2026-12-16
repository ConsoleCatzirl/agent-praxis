"""Tests for analyses-history.py on a scratch repository. Run: python3 -B -I test_analyses_history.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "analyses-history.py"

ANALYSIS = """# Analysis: {name}

Plan: {name}

Analysis Status: Created

Surprises:
{surprises}

Unfulfilled:
{unfulfilled}

Result: {result}

Domain Misalignment:
Rule: Some Rule MUST Hold was set aside.

Other Notes:
A note.
"""


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                          capture_output=True, text=True, check=True).stdout


def put(repo, path, text):
    f = Path(repo) / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


def run(repo, *args):
    return subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), "--root", str(repo), *args], capture_output=True, text=True)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)
        git(self.d, "init", "-q")
        git(self.d, "commit", "-q", "--allow-empty", "-m", "start")
        # Run 1: two Analyses (one Helpful with two Surprises, one Accurate with "None"), then its Clear state.
        put(self.d, "state/analyses/a.md", ANALYSIS.format(name="Plan A", surprises="- one\n- two", unfulfilled="- none", result="Helpful"))
        put(self.d, "state/analyses/b.md", ANALYSIS.format(name="Plan B", surprises="- None unanticipated.", unfulfilled="- none", result="Accurate"))
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "Act: run one")
        git(self.d, "rm", "-rq", "state")
        git(self.d, "commit", "-qm", "Clear state", "-m", "Body.")
        self.run1 = git(self.d, "rev-parse", "HEAD").strip()
        # A commit in the middle of run 2, the way an introspection marker is.
        put(self.d, "notes.md", "n\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "Plan: run two")
        self.mid = git(self.d, "rev-parse", "HEAD").strip()
        # Run 2: one Inaccurate and Incomplete Analysis with one Surprise and one Unfulfilled.
        put(self.d, "state/analyses/c.md", ANALYSIS.format(name="Plan C", surprises="- three", unfulfilled="- four", result="Incomplete, Inaccurate"))
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "Act: run two")
        git(self.d, "rm", "-rq", "state")
        # A body line that begins with the words must not make this commit a run; the subject must.
        git(self.d, "commit", "-qm", "Clear state", "-m", "Body.")
        self.run2 = git(self.d, "rev-parse", "HEAD").strip()
        put(self.d, "other.md", "o\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "Change", "-m", "Clear state commit of an earlier run is not this one.")

    def tearDown(self):
        self.t.cleanup()

    def test_count_totals(self):
        r = run(self.d, "--count")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Runs: 2", r.stdout)
        self.assertIn("Analyses: 3", r.stdout)
        self.assertIn("Surprises: 3", r.stdout)  # one, two, three; "None unanticipated" is left out
        self.assertIn("Unfulfilled: 1", r.stdout)
        self.assertIn("Accurate 1, Helpful 1, Inaccurate 1, Incomplete 1", r.stdout)

    def test_a_body_line_does_not_make_a_run(self):
        self.assertIn("Runs: 2", run(self.d, "--count").stdout)

    def test_since_takes_a_commit_in_the_middle_of_a_run(self):
        r = run(self.d, "--since", self.mid, "--count")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Runs: 1", r.stdout)
        self.assertIn("Analyses: 1", r.stdout)

    def test_since_a_clear_state_commit_and_until(self):
        self.assertIn("Runs: 1", run(self.d, "--since", self.run1, "--count").stdout)
        self.assertIn("Runs: 1", run(self.d, "--until", self.run1, "--count").stdout)
        self.assertIn("Runs: 0", run(self.d, "--since", self.run2, "--count").stdout)

    def test_result_filter(self):
        r = run(self.d, "--result", "Inaccurate", "--count")
        self.assertIn("Analyses: 1", r.stdout)
        self.assertIn("Surprises: 1", r.stdout)

    def test_listing_prints_each_analysis_with_its_sections(self):
        r = run(self.d)
        self.assertIn("== " + self.run1[:8], r.stdout)
        self.assertIn("-- Plan C | Result: Incomplete, Inaccurate", r.stdout)
        self.assertIn("Surprises:\n- three", r.stdout)
        self.assertIn("Unfulfilled:\n- four", r.stdout)
        self.assertNotIn("Domain Misalignment:", r.stdout)

    def test_a_line_that_starts_with_a_word_and_a_colon_does_not_end_a_section(self):
        r = run(self.d, "--since", self.mid, "--sections", "Domain Misalignment")
        self.assertIn("Rule: Some Rule MUST Hold was set aside.", r.stdout)

    def test_an_unknown_revision_or_section_exits_2(self):
        self.assertEqual(run(self.d, "--since", "no-such-rev").returncode, 2)
        self.assertEqual(run(self.d, "--sections", "Nope").returncode, 2)

    def test_it_writes_nothing(self):
        before = git(self.d, "status", "--porcelain")
        run(self.d)
        run(self.d, "--count")
        self.assertEqual(git(self.d, "status", "--porcelain"), before)


if __name__ == "__main__":
    unittest.main()
