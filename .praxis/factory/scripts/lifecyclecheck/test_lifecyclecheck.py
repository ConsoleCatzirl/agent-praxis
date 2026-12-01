"""Tests for lifecyclecheck.py: a clean lifecycle of each family has no findings; each planted defect is found. Run: python3 -I test_lifecyclecheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# A state lifecycle: Entry Skills and Exit Skills by source and target stage.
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

### Entry Skills

Source stages and the skills that transition into this stage:

`New`:
- `praxis-x`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Done`:
- `praxis-x`

## Stage 2: Done

Done.

### Entry Skills

Source stages and the skills that transition into this stage:

`Open`:
- `praxis-x`

### Exit Skills

Target stages and the skills that transition out of this stage:

`Cleared`:
- `praxis-x`
"""
# A domain lifecycle (assertion, evidenced, factory): Entry Paths and Exit Paths as grammars between confidence levels and stages.
DOMAIN = """# Assertion Lifecycle

## Stages

- Proposed
- Asserted

## Stage Flow

```
New -> [ Proposed | Asserted ]
Proposed -> Asserted
Asserted -> Cleared
```

## Stage 1: Proposed

Proposed.

### Confidence Levels

Allowed confidence levels for this Stage:

- Low
- Medium

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
New -> [ Low | Medium ]
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
[ Low | Medium ] -> Proposed
High -> Asserted
```

## Stage 2: Asserted

Asserted.

### Confidence Levels

Allowed confidence levels for this Stage:

- High

### Entry Paths

Grammar describing the allowed transitions into each confidence level for this stage.

```
[ New | Proposed ] -> High
```

### Exit Paths

Grammar describing the allowed transitions out of this stage for each confidence level.

```
High -> Asserted
None -> Cleared
```
"""


def run(text, installed=False, name="thing-lifecycle.md"):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / ".praxis"; root.mkdir()
        where = Path(d) / ".claude/skills" if installed else root / "factory/skills"  # an installed skill has left factory/skills/
        (where / "praxis-x").mkdir(parents=True)
        (where / "praxis-x/SKILL.md").write_text("x")
        (root / "lifecycles").mkdir()
        (root / "lifecycles" / name).write_text(text)
        r = subprocess.run([sys.executable, "-I", str(HERE / "lifecyclecheck.py"), "--root", str(root)], capture_output=True, text=True)
        return r.returncode, r.stdout


def main():
    code, out = run(CLEAN)
    assert code == 0 and "Findings: 0" in out, out
    code, out = run(DOMAIN, name="assertion-lifecycle.md")
    assert code == 0 and "Findings: 0" in out, out
    state = {
        "missing skill": (CLEAN.replace("`Done`:\n- `praxis-x`", "`Done`:\n- `praxis-y`"), "`praxis-y` does not exist"),
        "exit not in flow": (CLEAN.replace("`Cleared`:\n- `praxis-x`", "`Open`:\n- `praxis-x`"), "Exit Skills name 'Open', which is not a target of the Stage Flow"),
        "exit target not named": (CLEAN.replace("`Done`:\n- `praxis-x`\n\n## Stage 2", "## Stage 2"), "the Stage Flow gives 'Done' but the Exit Skills do not name it"),
        "entry source not in flow": (CLEAN.replace("`Open`:\n- `praxis-x`", "`Shut`:\n- `praxis-x`"), "Entry Skills name 'Shut', which is not a source in the Stage Flow"),
        "entry source not named": (CLEAN.replace("`New`:\n- `praxis-x`\n\n### Exit Skills", "### Exit Skills", 1), "the Stage Flow gives an edge from 'New' but the Entry Skills do not name it"),
        "entry and exit disagree": (CLEAN.replace("Done.\n\n### Entry Skills\n\nSource stages and the skills that transition into this stage:\n\n`Open`:\n- `praxis-x`", "Done.\n\n### Entry Skills\n\nSource stages and the skills that transition into this stage:\n\n`Open`:\n- `praxis-x`\n- `praxis-z`"), "the skills of the edge Open -> Done differ"),
        "paths in a state lifecycle": (CLEAN.replace("### Entry Skills", "### Entry Paths", 1), "the wording is not that of the state family"),
        "unreachable": (CLEAN.replace("New -> Open", "New -> Done"), "'Open' is not reachable from New"),
        "dead end": (CLEAN.replace("Done -> Cleared", "Done -> Open"), "cannot reach Cleared"),
        "stages list": (CLEAN.replace("- Done\n", ""), "'Done' has a Stage section but is not in the Stages list"),
        "heading level": (CLEAN.replace("## Stage Flow", "### Stage Flow"), "heading 'Stage Flow' is level 3"),
    }
    domain = {
        "exit not in flow": (DOMAIN.replace("High -> Asserted\n```\n\n## Stage 2", "[ High | Low ] -> [ Asserted | Shut ]\n```\n\n## Stage 2"), "Exit Path to 'Shut' is not in the Stage Flow"),
        "exit target not named": (DOMAIN.replace("High -> Asserted\n```\n\n## Stage 2", "```\n\n## Stage 2").replace("[ Low | Medium ] -> Proposed\n", "[ Low | Medium ] -> Proposed\n", 1), "the Stage Flow gives 'Asserted' but the Exit Paths do not name it"),
        "entry source not in flow": (DOMAIN.replace("[ New | Proposed ] -> High", "[ New | Shut ] -> High"), "Entry Path from 'Shut' is not in the Stage Flow"),
        "entry source not named": (DOMAIN.replace("[ New | Proposed ] -> High", "New -> High"), "the Stage Flow gives an edge from 'Proposed' but the Entry Paths do not name it"),
        "skills in a domain lifecycle": (DOMAIN.replace("### Entry Paths", "### Entry Skills", 1), "the wording is not that of the domain family"),
    }
    code, out = run(CLEAN, installed=True)
    assert code == 0 and "Findings: 0" in out, out  # a skill the lifecycle names is found where it is installed
    for name, (text, want) in state.items():
        code, out = run(text)
        assert code == 1 and want in out, f"state {name}: {out}"
    for name, (text, want) in domain.items():
        code, out = run(text, name="assertion-lifecycle.md")
        assert code == 1 and want in out, f"domain {name}: {out}"
    print(f"ok: a clean lifecycle of each family, {len(state)} planted defects in a state lifecycle and {len(domain)} in a domain lifecycle")


if __name__ == "__main__":
    main()
