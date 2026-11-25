"""checks.py: run the check scripts of the factory in one call and compare each count with its recorded baseline.

Usage (run as `python3 -I`): checks.py [--only NAME,...] [--update-baseline] [--scripts DIR] [--baseline FILE]
Runs each check (`<DIR>/<name>/<name>.py`; `tests` runs every script's tests, DIR defaulting to `.praxis/factory/scripts`) in the order of CHECKS, reads its count
from its last `Findings: N` line (`link problems N` for links), and prints one line per check: `name N`, with `(baseline B)` when
the baseline is not 0, and `ABOVE BASELINE` or `ERROR` (the check printed no count). For a check above its baseline or in error it
then prints that check's own output. Exit 1 when any check is above its baseline or in error, else 0.
--update-baseline writes the current counts to the baseline file (`baseline.csv` beside this script: `check,count`), for when a
finding is known and accepted; say why in the commit. Read only otherwise; never commits.
"""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKS = ["hygiene", "tmplcheck", "complexitycheck", "refcheck", "install", "termcheck", "statuscheck", "lifecyclecheck", "layoutcheck",
          "aligncheck", "links", "tests"]
COUNT = re.compile(r"(?:Findings:|link problems)\s+(\d+)")


def run(scripts, name):
    r = subprocess.run([sys.executable, "-I", str(scripts / name / f"{name}.py")], capture_output=True, text=True)
    out = r.stdout + r.stderr
    counts = COUNT.findall(r.stdout)
    return (int(counts[-1]) if counts else None), out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only"); ap.add_argument("--update-baseline", action="store_true")
    ap.add_argument("--scripts", default=str(HERE.parent)); ap.add_argument("--baseline", default=str(HERE / "baseline.csv"))
    a = ap.parse_args(); scripts, bfile = Path(a.scripts), Path(a.baseline)
    names = CHECKS if not a.only else [n.strip() for n in a.only.split(",") if n.strip()]
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        ap.error(f"unknown check(s): {', '.join(unknown)} (known: {', '.join(CHECKS)})")
    base = {r[0]: int(r[1]) for r in csv.reader(bfile.read_text().splitlines()[1:]) if r} if bfile.exists() else {}
    bad, results = [], {}
    for n in names:
        count, out = run(scripts, n); results[n] = count; b = base.get(n, 0)
        note = "ERROR: no count printed" if count is None else "ABOVE BASELINE" if count > b else ""
        print(f"{n} {'-' if count is None else count}" + (f" (baseline {b})" if b else "") + (f" {note}" if note else ""))
        if note:
            bad.append((n, out))
    for n, out in bad:
        print(f"\n--- {n}\n{out.rstrip()}")
    if a.update_baseline:
        base.update({n: c for n, c in results.items() if c is not None})
        bfile.write_text("check,count\n" + "".join(f"{n},{base[n]}\n" for n in CHECKS if base.get(n)))
        print(f"baseline written to {bfile}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
