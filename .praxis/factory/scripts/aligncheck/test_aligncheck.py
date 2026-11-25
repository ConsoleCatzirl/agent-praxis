"""Tests for aligncheck.py: a consistent tree has no findings; each planted defect is found. Run: python3 -I test_aligncheck.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def item(kind, name, status, conf, refs):
    al = "\n".join(f"{c}:\n" + "\n".join(f"- {r}" for r in rs or ["none known"]) + "\n" for c, rs in refs.items())
    return f"# {kind}: {name}\n\nStatus: {status}\n\nConfidence: {conf}\n\n## Statement\n\nx\n\n## Domain Alignment\n\n{al}"


def run(a_refs=None, b_status="Asserted", b_conf="High", b_refs=None):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for p in ("domains/rules", "domains/values", "factory/patterns", "factory/scripts/s", "factory/skills"):
            (root / p).mkdir(parents=True)
        (root / "domains/rules/a.md").write_text(item("Rule", "A", "Asserted", "High", a_refs or {"Reinforcing": ["Value: B (because)"]}))
        (root / "domains/values/b.md").write_text(item("Value", "B", b_status, b_conf, b_refs or {"Reinforcing": ["Rule: A"]}))
        (root / "factory/scripts/s/README.md").write_text(item("Script", "s", "Unstable", "Low", {"Reinforcing": ["Rule: A", "Value: B"]}))
        r = subprocess.run([sys.executable, "-I", str(HERE / "aligncheck.py"), "--root", str(root), "--candidates"], capture_output=True, text=True)
        return r.returncode, r.stdout


def main():
    code, out = run()
    assert code == 0 and "Findings: 0" in out, out
    cases = {
        "dangling": (dict(a_refs={"Reinforcing": ["Value: C"]}), "names no existing item"),
        "dead target": (dict(b_status="Questioned", b_conf="Medium"), "'Value: B' is Questioned"),
        "one-way contradiction": (dict(a_refs={"Contradictory": ["Value: B"]}), "does not name it back as Contradictory"),
        "confidence out of range": (dict(b_conf="Low"), "Asserted at Low"),
    }
    for name, (kw, want) in cases.items():
        code, out = run(**kw)
        assert code == 1 and want in out, f"{name}: {out}"
    code, out = run(b_refs={"Reinforcing": ["none known"]})
    assert code == 0 and "candidate one-way Reinforcing: Rule: A -> Value: B" in out, out
    print(f"ok: consistent tree, {len(cases)} planted defects, and a one-way candidate")


if __name__ == "__main__":
    main()
