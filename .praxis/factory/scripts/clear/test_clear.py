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
            self.assertEqual(len(clear.clear(root)), 5)
            for kind, noun in KINDS.items():
                self.assertEqual([p.name for p in (root / "state" / kind).iterdir()], ["README.md"])
                text = (root / "state" / f"{kind}.md").read_text()
                self.assertIn(f"{noun.lower()}-name.md", text); self.assertNotIn("a-thing", text)

    def test_idempotent_and_dry_run(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            self.assertEqual(len(clear.clear(root, dry_run=True)), 5)
            self.assertTrue((root / "state/tasks/a-thing.md").exists())
            clear.clear(root); self.assertEqual(clear.clear(root), [])

    def test_restores_missing_placeholder(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); make(root)
            (root / "state/tasks.md").write_text("# Tasks\n\n* [A thing](./tasks/a-thing.md)\n")
            clear.clear(root); self.assertIn("task-name.md", (root / "state/tasks.md").read_text())


if __name__ == "__main__":
    unittest.main()
