"""flow-signals.py: what the history of `.praxis` says about the Flow, for `praxis-flow-introspect`, `praxis-flow-self-review`
and `praxis-flow-learn`.

Usage (run as `python3 -I`): flow-signals.py [--root ROOT] [--since REV] [--checks]
A recorded run ends at a commit whose subject starts `Clear state`; the run's state is read from that commit's
parent, and its commits are those after the previous `Clear state`. For each run (newest first, only those after
--since) it prints:
- the Plans by status, the Plans revised (a Rejected Plan with a note beginning `Revise:`), and the revision chains
  whose first Plan was not revised (First-Pass Plan Approval);
- the Analysis Results, the Surprises, and the Analyses whose Result agrees with their own Surprises and Unfulfilled
  lines by the definitions of `state/analyses/README.md` (Result Consistency);
- the items missing a field their template requires;
- the rows of `tracking/confidence/*.csv` changed in the run, and the lines added to `tracking/signals/*.md` (Tracking Freshness);
- the Flow stages with a commit of their own, and the commits that fold several stages (Stage Commits);
- the commits of the outer repositories (the project repository and each project repository) made between the run's first
  commit and its `Clear state` (Self-Work Share: a run with none worked only on `.praxis/`);
- the complexity levels of habits, scripts and skills at the run's end, and of Patterns until they lost their levels on 2026-11-22 (Complexity Spread);
- the domain items named (by their name, or its part before the first comma) in the Analyses' Domain Misalignment sections (Recurring Misalignment:
  the total gives, per item, the number of runs that named it).
Runs from before the per-item state layout are counted as skipped. Then the totals. With --checks it also runs the
check scripts on the current tree and prints each one's finding count and the sum (Structural Debt).
Read only; exit 0.
"""
import argparse
import os
import datetime
import csv
import importlib.util
import io
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

KINDS = {"tasks": "task", "plans": "plan", "predictions": "prediction", "outcomes": "outcome", "analyses": "analysis"}
STAGES = ["Decompose", "Plan", "Predict", "Discern", "Act", "Analyze", "Learn"]
LEVELS = {"Trivial": "T", "Regex": "R", "Mechanical": "M", "Structural": "S", "Qualitative": "Q"}
CHECKS = ["hygiene", "tmplcheck", "statuscheck", "lifecyclecheck", "layoutcheck", "refcheck", "termcheck", "complexitycheck", "aligncheck"]


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, errors="replace").stdout


def hist(root):
    """The History of `.praxis` (history/history.py): a commit has its files at the root of the repository or under `.praxis/`, and `ls`, `show` and `pathspecs` find them in either."""
    spec = importlib.util.spec_from_file_location("history", Path(__file__).resolve().parent.parent / "history/history.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.History(root)


def labels(text):
    return set(re.findall(r"(?m)^([A-Z][A-Za-z ]*?):", text))


def required(root, kind):
    t = (root / "templates" / f"{kind}-template.md").read_text()
    t = re.sub(r"\A---\n.*?\n---\n", "", t, count=1, flags=re.S)
    return {l for l in labels(t) if l not in ("Notes",)}


def runs(root, since):
    out = []
    for ln in git(root, "log", "--format=%H%x09%aI%x09%s", "--grep=^Clear state").splitlines():
        h, d, s = ln.split("\t", 2)
        if s.startswith("Clear state"):
            out.append((h, d[:10]))
        if since and h.startswith(since):
            out.pop(); break
    return out


def state(root, commit):
    items = {}
    for kind in KINDS:
        for f in hist(root).ls(f"{commit}~1", f"state/{kind}/"):
            if f.endswith("README.md"):
                continue
            items.setdefault(kind, []).append(hist(root).show(f"{commit}~1", f))
    return items


def bullets(text, label):
    m = re.search(r"(?ms)^%s:\s*\n(.*?)(?=^[A-Z][\w ]*:|\Z)" % label, text)
    lines = [l.strip() for l in (m.group(1).splitlines() if m else []) if l.strip().startswith("-")]
    return [l for l in lines if not re.match(r"-\s*(none|n/a)\b", l, re.I)]


TYPES = ("Accurate", "Helpful", "Inaccurate", "Incomplete", "Harmful")


def types(result):
    """The Result types an Analysis lists, comma-separated (`state/analyses/README.md`, "Result Types")."""
    return [t.split()[0] for t in result.split(",") if t.strip()] if result else []


def consistent(result, surprises, unfulfilled):
    """By `state/analyses/README.md`: Accurate alone, with neither Surprises nor Unfulfilled; otherwise Incomplete is listed
    exactly when something is Unfulfilled, and Helpful, Inaccurate or Harmful exactly when there are Surprises."""
    ts, s, u = set(types(result)), bool(surprises), bool(unfulfilled)
    if not ts or not ts <= set(TYPES):
        return False
    if "Accurate" in ts:
        return ts == {"Accurate"} and not s and not u
    if "Harmful" in ts:
        return True
    return ("Incomplete" in ts) == u and bool(ts & {"Helpful", "Inaccurate"}) == s


def first_pass(plans):
    """(chains whose first Plan was not revised, chains): a chain starts at a Plan whose Notes cite no revised Plan."""
    titles = {}
    for t in plans:
        m = re.search(r"(?m)^# Plan: (.+?)\s*$", t)
        titles[m.group(1) if m else str(len(titles))] = t
    revised = {k for k, t in titles.items() if re.search(r"(?m)^(Notes:\s*\n\s*)?Revise:", t)}
    notes = {k: t.split("Notes:", 1)[1] if "Notes:" in t else "" for k, t in titles.items()}
    starts = [k for k in titles if not any(r in notes[k] for r in revised - {k})]
    return sum(1 for k in starts if k not in revised), len(starts)


def stage_commits(subjects):
    own, folded = set(), 0
    for s in subjects:
        head = s.split(":", 1)[0]
        names = [x.strip() for x in re.split(r",| and ", head)]
        if names and all(n in STAGES for n in names):
            if len(names) == 1:
                own.add(names[0])
            else:
                folded += 1
    return own, folded


def spread(root, commit):
    out = {}
    pats, habits = Counter(), Counter()  # Patterns had levels until 2026-11-22; habits since
    hs = hist(root)
    for f in hs.ls(commit, "factory/patterns/", "factory/habits/"):
        if f.startswith("factory/habits/") and not re.fullmatch(r"factory/habits/[^/]+/README\.md", f):
            continue
        m = re.search(r"(?m)^Complexity: (\w+)", hs.show(commit, f))
        if m:
            (habits if f.startswith("factory/habits/") else pats)[m.group(1)] += 1
    scripts = Counter()
    for f in hs.ls(commit, "factory/scripts/"):
        if re.fullmatch(r"factory/scripts/[^/]+/README\.md", f):
            m = re.search(r"(?m)^Complexity: (\w+)", hs.show(commit, f))
            if m:
                scripts[m.group(1)] += 1
    skills = Counter(r.get("complexity") or "?" for r in csv.DictReader(io.StringIO(hs.show(commit, "tracking/confidence/skills.csv"))))
    for name, c in (("patterns", pats), ("habits", habits), ("scripts", scripts), ("skills", skills)):
        out[name] = " ".join(f"{LEVELS.get(k, k)}{c[k]}" for k in LEVELS if c[k]) or "none"
    return out


def tracks_praxis(project):
    """True when the project repository tracks files under `.praxis/`: then it is the Praxis repository itself, so it is not an outer repository and its commits are the Flow's own."""
    r = subprocess.run(["git", "-C", str(project), "ls-files", "--", ".praxis"], capture_output=True, text=True, errors="replace")
    return r.returncode == 0 and bool(r.stdout.strip())


def outer_repositories(root):
    """The project repository (when it has a `.git` and does not track `.praxis/`) and each project repository: a directory of the project with its own `.git`."""
    project = root.parent
    return ([project] if (project / ".git").exists() and not tracks_praxis(project) else []) + [
        d for d in sorted(project.iterdir()) if d.is_dir() and d.name != ".praxis" and (d / ".git").exists()]


def outer_commits(root, start, end):
    """Commits of the outer repositories in the window; a commit whose paths are all under `.claude/` is the Flow's own work
    (its installed skills and settings) and is not counted. A commit with no paths (a merge) counts."""
    repos = outer_repositories(root)
    if not repos:
        return None
    n = 0
    for r in repos:
        for block in git(r, "log", "--branches", f"--since={start}", f"--until={end}", "--format=%x00%h", "--name-only").split("\0")[1:]:
            paths = [ln for ln in block.splitlines()[1:] if ln.strip()]
            if not paths or not all(p.startswith(".claude/") for p in paths):
                n += 1
    return n


def item_names(root, commit):
    names = []
    hs = hist(root)
    for f in hs.ls(commit, "domains/"):
        if re.fullmatch(r"domains/[^/]+/[^/]+\.md", f) and not f.endswith("README.md"):
            m = re.search(r"(?m)^# [\w ]+?: (.+?)\s*$", hs.show(commit, f))
            if m:
                names.append(m.group(1))
    return names


def misaligned(texts, names):
    """Domain items named (case-insensitively) in the Domain Misalignment sections of a run's Analyses."""
    parts = [re.search(r"(?ms)^Domain Misalignment:\s*\n(.*?)(?=^[A-Z][\w ]*:\s*$|\Z)", t) for t in texts]
    body = " ".join(m.group(1) for m in parts if m).lower()
    def key(n):  # the name, or its part before the first comma when that part has three words or more
        head = n.split(",")[0]
        return head if len(head.split()) >= 3 else n
    return {n for n in names if key(n).lower() in body}


def checks(root):
    total = 0
    for c in CHECKS:
        p = root / "factory/scripts" / c / f"{c}.py"
        if not p.is_file():
            continue
        r = subprocess.run([sys.executable, "-I", str(p), "--root", str(root)], capture_output=True, text=True, errors="replace")
        m = re.search(r"Findings: (\d+)", r.stdout)
        n = int(m.group(1)) if m else 0; total += n
        print(f"  {c}: {n}")
    print(f"Structural Debt: {total} findings")
    return total


def write_values(root, v, debt):
    """Append one dated line for the run in progress to the Values of each Signal it computes."""
    n = v["an"]; line = f"- {datetime.date.today().isoformat()}, the run in progress ({v['plans']} Plans; `flow-signals.py --current --write` at {v['head']}): "
    vals = {
        "outcomes-accurate": f"{v['res'].get('Accurate', 0)} of {n} Results.",
        "outcomes-helpful": f"{v['res'].get('Helpful', 0)} of {n} Results.",
        "outcomes-harmful": f"{v['res'].get('Harmful', 0)} of {n} Results.",
        "outcomes-inaccurate": f"{v['res'].get('Inaccurate', 0)} of {n} Results.",
        "outcomes-surprises": f"{v['sur']} Surprises in the run.",
        "outcomes-result-consistency": f"{v['cons']} of {v['an']} Analyses consistent.",
        "plans-first-pass-approval": f"{v['fp']} of {v['chains']} chains.",
        "commits-by-stage": f"{v['own']} of {len(STAGES)} stages committed alone, {v['folded']} folded.",
        "work-self-share": f"{v['oc']} outer commits (commits only under `.claude/` left out).",
        "domain-misalignment": (", ".join(sorted(v["mis"])) or "none") + ".",
        "factory-complexity-spread": f"patterns {v['sp']['patterns']}, habits {v['sp']['habits']}, scripts {v['sp']['scripts']}, skills {v['sp']['skills']}.",
        "tracking-freshness": f"{v['rows']} confidence rows changed, {v['sig']} Signal lines added before this write.",
    }
    if debt is not None:
        vals["structural-debt"] = f"{debt} findings."
    written = []
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    for name, text in vals.items():
        p = root / "tracking/signals" / f"{name}.md"
        if not p.exists():
            continue
        s = p.read_text()
        if "## Values" not in s:
            continue
        s = s.replace("None yet: no run has been recorded in this project.\n", "")
        s = s.replace("## Values\n\n", "## Values\n\n" + line + text + "\n", 1)
        s = re.sub(r"(?m)^Signal modified: .*$", f"Signal modified: {now}", s, count=1)  # the file changed now
        p.write_text(s); written.append(name)
    print(f"Signal values written: {len(written)} ({', '.join(written)})")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3])); ap.add_argument("--since")
    ap.add_argument("--checks", action="store_true")
    ap.add_argument("--current", action="store_true", help="read the run in progress, at HEAD, as if it ended there")
    ap.add_argument("--write", action="store_true", help="with --current: append its values to the Signals")
    a = ap.parse_args(); root = Path(a.root).resolve()
    rs = runs(root, a.since)
    allclears = [h for h, _ in runs(root, None)]
    if a.current:  # an unreferenced commit whose parent is HEAD stands in for the run's `Clear state`; no ref changes
        v = subprocess.run(["git", "-C", str(root), "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "Clear state (the run in progress)"],
                           capture_output=True, text=True, env={**os.environ, "GIT_AUTHOR_NAME": "flow-signals", "GIT_AUTHOR_EMAIL": "-",
                                                                "GIT_COMMITTER_NAME": "flow-signals", "GIT_COMMITTER_EMAIL": "-"}).stdout.strip()
        rs = [(v, datetime.date.today().isoformat())]; allclears = [v] + allclears
    if a.write and not a.current:
        ap.error("--write needs --current")
    last = None
    results, plans_total, revised_total, surprises_total = Counter(), 0, 0, 0
    fp_total = chains_total = cons_total = an_total = 0
    tracking, selfwork, own_total, sigs = [], [], [], []
    recurring = Counter()
    read, skipped = [], 0
    for h, d in rs:
        st = state(root, h)
        if not st:  # a run before the per-item state layout (state/tasks.md and the like) is not read
            skipped += 1
            continue
        read.append((h, d))
        i = allclears.index(h); prev = allclears[i + 1] if i + 1 < len(allclears) else None
        rng = f"{prev}..{h}~1" if prev else f"{h}~1"
        subjects = git(root, "log", "--format=%s", rng).splitlines()
        pstat = Counter(); rev = 0
        for t in st.get("plans", []):
            m = re.search(r"(?m)^Plan Status: (\w+)", t); pstat[m.group(1) if m else "?"] += 1
            if re.search(r"(?m)^Notes:\s*\n\s*Revise:", t) or re.search(r"(?m)^Revise:", t): rev += 1
        fp, chains = first_pass(st.get("plans", []))
        res = Counter(); sur = 0; cons = 0
        for t in st.get("analyses", []):
            m = re.search(r"(?m)^Result: (.+?)\s*$", t)
            r = m.group(1) if m else ""
            for k in types(r): res[k] += 1
            s, u = bullets(t, "Surprises"), bullets(t, "Unfulfilled")
            sur += len(s); cons += consistent(r, s, u)
        an = len(st.get("analyses", []))
        missing = 0
        for kind, texts in st.items():
            req = required(root, KINDS[kind])
            missing += sum(1 for t in texts if req - labels(t))
        rows = sum(int(x.split()[0]) for x in hist(root).git("diff", "--numstat", prev, h, "--", *hist(root).pathspecs("tracking/confidence/")).splitlines() if x.split()[0].isdigit()) if prev else None
        sig = sum(int(x.split()[0]) for x in hist(root).git("diff", "--numstat", prev, h, "--", *hist(root).pathspecs("tracking/signals/")).splitlines() if x.split()[0].isdigit()) if prev else None
        own, folded = stage_commits(subjects)
        first = git(root, "log", "--reverse", "--format=%aI", rng).split()
        oc = outer_commits(root, first[0], git(root, "log", "-1", "--format=%aI", h).strip()) if first else None
        sp = spread(root, h)
        mis = misaligned(st.get("analyses", []), item_names(root, h)); recurring.update(mis)
        print(f"{h[:8]} {d}: plans {dict(pstat)}; revised {rev}; first-pass {fp} of {chains} chains; results {dict(res)}; "
              f"consistent {cons} of {an}; surprises {sur}; items missing a template field {missing}; tracking rows changed {rows}; signal lines added {sig}; "
              f"stages with own commit {len(own)} of {len(STAGES)}, folded {folded}; outer commits {oc}; "
              f"complexity patterns {sp['patterns']}, habits {sp['habits']}, scripts {sp['scripts']}, skills {sp['skills']}; misaligned {len(mis)}")
        results.update(res); plans_total += sum(pstat.values()); revised_total += rev; surprises_total += sur
        fp_total += fp; chains_total += chains; cons_total += cons; an_total += an
        if rows is not None: tracking.append(rows)
        if sig is not None: sigs.append(sig)
        if oc is not None: selfwork.append(oc == 0)
        own_total.append(len(own))
        last = {"plans": sum(pstat.values()), "res": res, "sur": sur, "cons": cons, "an": an, "fp": fp, "chains": chains, "own": len(own),
                "folded": folded, "oc": oc, "mis": mis, "sp": sp, "rows": rows, "sig": sig,
                "head": git(root, "rev-parse", "--short=8", "HEAD").strip()}
    print(f"Runs: {len(read)}" + (f" ({skipped} earlier runs in the old single-file state layout were not read)" if skipped else ""))
    if read:
        n = an_total
        print("Results (an Analysis may list several): " + (", ".join(f"{k} {v / n:.0%}" for k, v in results.most_common()) if n else "none"))
        print(f"Plans revised: {revised_total} of {plans_total}")
        print(f"First-Pass Plan Approval: {fp_total} of {chains_total} chains")
        print(f"Result Consistency: {cons_total} of {an_total} Analyses")
        print(f"Surprises per run: {surprises_total / len(read):.1f}")
        print(f"Tracking Freshness: runs with no confidence row changed {sum(1 for x in tracking if x == 0)} of {len(tracking)}; "
              f"runs with no Signal value written {sum(1 for x in sigs if x == 0)} of {len(sigs)}")
        print(f"Stage Commits: runs with every stage committed alone {sum(1 for x in own_total if x == len(STAGES))} of {len(own_total)}")
        if selfwork:
            print(f"Self-Work Share: runs with no outer commit {sum(selfwork)} of {len(selfwork)}")
        print("Recurring Misalignment: " + (", ".join(f"{k} {v}" for k, v in recurring.most_common()) or "none"))
    debt = checks(root) if a.checks else None
    if a.write and last:
        write_values(root, last, debt)


if __name__ == "__main__":
    main()
