"""Tests for lifecyclecheck.py: a clean lifecycle has no findings; each planted defect is found. Run: python3 -I test_lifecyclecheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLEAN = """# Thing Lifecycle

## Stages

- Open
- Done

## Stage Flow

```
New -> Open
Open -> Done
Done -> Cleared
```

## Stage 1: Open

Open.

**Entry Paths:**
- `praxis-x`

**Exit Paths:**
Done:
- `praxis-x`

## Stage 2: Done

Done.

**Entry Paths:**
- `praxis-x`

**Exit Paths:**
Cleared:
- `praxis-x`
"""


def run(text, installed=False):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / ".praxis"; root.mkdir()
        where = Path(d) / ".claude/skills" if installed else root / "factory/skills"  # an installed skill has left factory/skills/
        (where / "praxis-x").mkdir(parents=True)
        (where / "praxis-x/SKILL.md").write_text("x")
        (root / "lifecycles").mkdir()
        (root / "lifecycles/thing-lifecycle.md").write_text(text)
        r = subprocess.run([sys.executable, "-I", str(HERE / "lifecyclecheck.py"), "--root", str(root)], capture_output=True, text=True)
        return r.returncode, r.stdout


def main():
    code, out = run(CLEAN)
    assert code == 0 and "Findings: 0" in out, out
    cases = {
        "missing skill": (CLEAN.replace("Done:\n- `praxis-x`", "Done:\n- `praxis-y`"), "`praxis-y` does not exist"),
        "exit not in flow": (CLEAN.replace("Cleared:\n- `praxis-x`", "Open:\n- `praxis-x`"), "Exit Path to 'Open' is not in the Stage Flow"),
        "unreachable": (CLEAN.replace("New -> Open", "New -> Done"), "'Open' is not reachable from New"),
        "dead end": (CLEAN.replace("Done -> Cleared", "Done -> Open"), "cannot reach Cleared"),
        "stages list": (CLEAN.replace("- Done\n", ""), "'Done' has a Stage section but is not in the Stages list"),
        "heading level": (CLEAN.replace("## Stage Flow", "### Stage Flow"), "heading 'Stage Flow' is level 3"),
    }
    code, out = run(CLEAN, installed=True)
    assert code == 0 and "Findings: 0" in out, out  # a skill the lifecycle names is found where it is installed
    for name, (text, want) in cases.items():
        code, out = run(text)
        assert code == 1 and want in out, f"{name}: {out}"
    # A note in parentheses, even with a colon, names no stage; a real stage beside it still counts.
    noted = CLEAN.replace("**Entry Paths:**\n- `praxis-x`", "**Entry Paths:**\nAny: New (a note: the Agent tool)\n- `praxis-x`", 1)
    code, out = run(noted)
    assert code == 0 and "Agent" not in out, out
    bad = noted.replace("Any: New (a note", "Any: Shut (a note", 1)
    code, out = run(bad)
    assert code == 1 and "Entry Path from 'Shut'" in out, out
    print(f"ok: clean tree, {len(cases)} planted defects, and a note in parentheses")


if __name__ == "__main__":
    main()
