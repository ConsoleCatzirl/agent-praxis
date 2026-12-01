"""statuscheck.py: check that the lifecycles and the status words in skills agree, without judgement.

Usage (run as `python3 -I`): statuscheck.py [--root ROOT]
- each lifecycle's `## Stages` list equals the stages in its Stage Flow (New and Cleared are implicit);
- each stage of a state lifecycle (task, plan, prediction, outcome, analysis) appears in some Stage Flow line;
- a phrase "<Status> <Item>" or "<Status> <Items>" in a skill (for example `Approved Plan`, `Created Plans`) names a stage
  of that item's lifecycle when the word is a stage of some lifecycle (plurals since 2026-11-21: `Created Plans` went
  unreported; a field such as `Anticipated Outcomes` is not a stage word and is skipped).
Prints `Findings: N`; exit 0 when none.
"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path


def install_module():
    """install/install.py, which knows where every skill is (factory/skills/, or the project's .claude/skills/ once installed)."""
    spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parent.parent / "install/install.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

STATE = {"Task": "task", "Plan": "plan", "Prediction": "prediction", "Outcome": "outcome", "Analysis": "analysis", "Analyses": "analysis"}


def lifecycle(root, name):
    t = (root / "lifecycles" / f"{name}-lifecycle.md").read_text()
    m = re.search(r"(?ms)^## Stages\n(.*?)(?=^#)", t)
    stages = set(re.findall(r"^- (\w+)\s*$", m.group(1), re.M)) if m else set()
    fm = re.search(r"(?ms)^#+ Stage Flow\n(.*?)(?=^#+ \w)", t)
    flow = {w for ln in (fm.group(1).splitlines() if fm else []) if "->" in ln for w in re.findall(r"[A-Z]\w+", ln)} - {"New", "Cleared"}
    return stages, flow


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args(); root = Path(a.root).resolve(); bad = 0
    allstages = {}
    for f in sorted((root / "lifecycles").glob("*-lifecycle.md")):
        name = f.name[: -len("-lifecycle.md")]
        if name == "confidence":
            continue
        stages, flow = lifecycle(root, name)
        allstages[name] = stages
        for s in sorted(stages ^ flow):
            print(f"{f.name}: '{s}' is in the {'Stages list' if s in stages else 'Stage Flow'} only"); bad += 1
    for f in sorted(install_module().skill_files(root).values()):
        for i, line in enumerate(f.read_text().splitlines(), 1):
            for adj, noun in re.findall(r"\b([A-Z][a-z]+(?:ed|ied)) (Tasks?|Plans?|Predictions?|Outcomes?|Analysis|Analyses)\b", line):
                lc = STATE[noun if noun in STATE else noun[:-1]]
                if lc in allstages and adj not in allstages[lc] and adj in set().union(*allstages.values()):  # a stage word on the wrong item
                    print(f"{install_module().layout_path(root, f)}:{i}: '{adj} {noun}' is not a {lc} stage"); bad += 1
    print(f"Findings: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
