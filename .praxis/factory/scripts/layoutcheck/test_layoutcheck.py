"""Tests for layoutcheck.py: a clean scratch repository has no findings; each planted defect is found. Run: python3 -I test_layoutcheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "README.md": "x", "factory/skills/praxis-a/SKILL.md": "x", "factory/skills/praxis-a/references/README.md": "none",
    "factory/scripts/s/README.md": "x", "factory/scripts/s/s.py": "x", "lifecycles/README.md": "x", "lifecycles/plan-lifecycle.md": "x",
    "domains/README.md": "x", "factory/README.md": "x", "factory/installs.yaml": "skills:\nagents:\n",
    **{f"factory/{t}/README.md": "x" for t in ("agents", "hooks", "patterns", "scripts", "skills", "tools")},
}


def run(extra=None, drop=None):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        files = dict(FILES); files.update(extra or {})
        for k in drop or ():
            files.pop(k)
        for k, v in files.items():
            (root / k).parent.mkdir(parents=True, exist_ok=True)
            if isinstance(v, tuple):  # a symlink to the target in the tuple
                (root / k).symlink_to(v[0])
            else:
                (root / k).write_text(v)
        for t in ("agents", "hooks", "tools", "patterns"):
            (root / "factory" / t).mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "-A", "-f"], check=True)
        r = subprocess.run([sys.executable, "-I", str(HERE / "layoutcheck.py"), "--root", str(root)], capture_output=True, text=True)
        return r.returncode, r.stdout


def main():
    code, out = run()
    assert code == 0, out
    cases = {
        "stray file": ({"factory/notes.txt": "x"}, None, "factory/notes.txt: not in a location"),
        "empty file": ({"factory/skills/praxis-a/references/README.md": ""}, None, "empty file"),
        "pycache": ({"factory/scripts/s/__pycache__/s.cpython-312.pyc": "x"}, None, "generated file is tracked"),
        "no references": (None, ["factory/skills/praxis-a/references/README.md"], "no tracked references/README.md"),
        "no readme": (None, ["factory/scripts/s/README.md"], "factory/scripts/s/: no tracked README.md"),
        "no installs.yaml": (None, ["factory/installs.yaml"], None),
        "a stray file where a skill directory goes": ({"factory/skills/praxis-b": "x"}, None, "factory/skills/praxis-b: not in a location the layout gives"),
    }
    for name, (extra, drop, want) in cases.items():
        code, out = run(extra, drop)
        assert code == (1 if want else 0) and (want is None or want in out), f"{name}: {out}"  # a missing installs.yaml is the install check's
    code, out = run({"factory/skills/praxis-b": ("../../../.claude/skills/praxis-b",)})  # a symlink from the old process
    assert code == 0, out  # reported once, by install.py
    code, out = run({"factory/installs.yaml": ""})
    assert code == 1 and "factory/installs.yaml: empty file" in out, out
    print(f"ok: clean tree, installs.yaml in the layout, an old skill symlink left to install.py, and {len(cases)} planted defects")


if __name__ == "__main__":
    main()
