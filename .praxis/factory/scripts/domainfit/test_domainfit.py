"""Tests for domainfit.py: well-marked items give no candidates; each planted misfit is listed. Run: python3 -I test_domainfit.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOOD = {
    "rules/r.md": "# Rule: Keep Records\n\n## Description\n\nRecords MUST be kept.\n",
    "beliefs/b.md": "# Belief: Records Help\n\n## Statement\n\nRecords help later runs.\n",
    "practices/p.md": "# Practice: Write Records\n\n## Statement\n\nWrite records.\n",
    "values/v.md": "# Value: Honesty\n\n## Description\n\nTruth.\n",
    "opinions/o.md": "# Opinion: Records Beat Memory\n\n## Statement\n\nA record beats memory.\n",
    "environment/e.md": "# Environmental Condition: Branch\n\n## Statement\n\nOn main since 2026-11-01.\n",
}


def run(over=None):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        files = dict(GOOD); files.update(over or {})
        for k, v in files.items():
            (root / "domains" / k).parent.mkdir(parents=True, exist_ok=True); (root / "domains" / k).write_text(v)
        r = subprocess.run([sys.executable, "-I", str(HERE / "domainfit.py"), "--root", str(root)], capture_output=True, text=True)
        return r.returncode, r.stdout


def main():
    code, out = run()
    assert code == 0 and "Candidates: 0" in out, out
    cases = {
        "rule without MUST": ({"rules/r.md": "# Rule: Keep Records\n\n## Description\n\nRecords are kept.\n"}, "rule without MUST"),
        "prescribing belief": ({"beliefs/b.md": "# Belief: Records Help\n\n## Statement\n\nRecords should be kept.\n"}, "belief that prescribes"),
        "noun practice": ({"practices/p.md": "# Practice: Records Everywhere\n\n## Statement\n\nx\n"}, "does not start with a verb"),
        "verb principle": ({"principles/x.md": "# Principle: Keep Going\n\n## Description\n\nx\n"}, "principle named as an imperative"),
        "undated environment": ({"environment/e.md": "# Environmental Condition: Branch\n\n## Statement\n\nOn main.\n"}, "no date"),
        "restated paragraph": ({"rules/r.md": "# Rule: Keep Records\n\n## Description\n\nAll records MUST be kept.\n\nAll records are kept.\n"}, "one restates the other"),
    }
    for name, (over, want) in cases.items():
        code, out = run(over)
        assert code == 0 and want in out, f"{name}: {out}"
    print(f"ok: well-marked items and {len(cases)} planted misfits")


if __name__ == "__main__":
    main()
