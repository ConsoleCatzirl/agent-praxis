"""Tests for clear.py: run as `python3 -I test_clear.py`."""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import clear

KINDS = clear.KINDS


def make(root):
    for kind, noun in KINDS.items():
        d = root / "state" / kind
        d.mkdir(parents=True)
        (d / "README.md").write_text("# readme\n")
        (d / "a-thing.md").write_text("x")
        (root / "state" / f"{kind}.md").write_text(
            f"# {noun}s\n\n## List\n\n* [{noun}](./{kind}/{noun.lower()}-name.md)\n* [A thing](./{kind}/a-thing.md)\n")


class T(unittest.TestCase):
    def test_clear(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            self.assertEqual(len(clear.clear(root)), 6)
            for kind, noun in KINDS.items():
                self.assertEqual([p.name for p in (root / "state" / kind).iterdir()], ["README.md"])
                text = (root / "state" / f"{kind}.md").read_text()
                self.assertIn(f"* `[{noun}](./{kind}/{noun.lower()}-name.md)`", text); self.assertNotIn("a-thing", text)  # the placeholder is a backticked example
                self.assertNotIn(f"* [{noun}](./{kind}/{noun.lower()}-name.md)", text)  # no longer a link to a file that does not exist

    def test_idempotent_and_dry_run(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            self.assertEqual(len(clear.clear(root, dry_run=True)), 6)
            self.assertTrue((root / "state/tasks/a-thing.md").exists())
            clear.clear(root); self.assertEqual(clear.clear(root), [])

    def test_restores_missing_placeholder(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            (root / "state/tasks.md").write_text("# Tasks\n\n* [A thing](./tasks/a-thing.md)\n")
            clear.clear(root); self.assertIn("* `[Task](./tasks/task-name.md)`", (root / "state/tasks.md").read_text())

    def test_the_new_placeholder_is_kept_and_not_doubled(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            clear.clear(root); before = {k: (root / "state" / f"{k}.md").read_text() for k in KINDS}
            (root / "state/tasks/a-thing.md").write_text("x"); (root / "state/tasks.md").write_text(before["tasks"] + "* [A thing](./tasks/a-thing.md)\n")
            clear.clear(root)
            self.assertEqual({k: (root / "state" / f"{k}.md").read_text() for k in KINDS}, before)  # a real entry goes, the placeholder stays once
            self.assertEqual(before["tasks"].count("task-name.md"), 1)

    def test_a_list_with_dash_bullets_keeps_its_bullet(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            (root / "state/tasks.md").write_text("# Tasks\n\n- [Task](./tasks/task-name.md)\n- [A thing](./tasks/a-thing.md)\n")
            clear.clear(root); text = (root / "state/tasks.md").read_text()
            self.assertEqual(text, "# Tasks\n\n- `[Task](./tasks/task-name.md)`\n")  # the old linked placeholder becomes the example, with its bullet; the real entry goes
            (root / "state/tasks/a-thing.md").write_text("x"); (root / "state/tasks.md").write_text(text + "- [A thing](./tasks/a-thing.md)\n")
            clear.clear(root); self.assertEqual((root / "state/tasks.md").read_text(), text)  # kept once, not doubled by a starred one

    def test_a_real_entry_is_still_a_link(self):
        self.assertTrue(clear.ENTRY.match("* [A thing](./tasks/a-thing.md)")); self.assertFalse(clear.ENTRY.match("* `[Task](./tasks/task-name.md)`"))


if __name__ == "__main__":
    unittest.main()
