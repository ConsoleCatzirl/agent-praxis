"""state.py: change the status of a state item, list state items, or create one from its template.

Usage (run as `python3 -I`; ROOT defaults to the .praxis that holds this script):
  state.py [--root ROOT] list <kind>
  state.py [--root ROOT] set <kind> <name> <status>
  state.py [--root ROOT] new <kind> <name> [--status S] [--field Label=value ...]
  state.py [--root ROOT] check reflect|complete
  state.py [--root ROOT] next
  state.py [--root ROOT] act <plan> | analyze <plan> | bypass <plan> <task>... | verdict <plan> approve|revise|reject [--note N]
kinds: task plan prediction outcome analysis learning. Exit 0 on success, 1 on a refusal (the reason on stderr).
`check reflect` is the gate of Reflect: it prints one line per Task that is neither Rejected nor listed in a Plan that is not
Rejected, and per Plan that is neither Rejected nor has an Outcome, and exits 1 when there is any; else prints `ok` and exits 0.
`check complete` is the gate of clearing: it prints one line per item whose status is not a stage the lifecycle's Stage Flow
leads to `Cleared` from, per Plan with no Prediction, and per Plan that is not Rejected with no Outcome or no Analysis, plus the
findings of `check reflect`; it exits 1 when there is any, else prints `ok` (or `ok: no state items`) and exits 0.
`next` prints the skill of the next Flow stage and the case of `praxis-flow-entry` that chose it (cases 2-11; case 1, a new
request, is the skill's judgement), or `none`; a Recorded Learning with the Analyses Processed sends case 11 to `praxis-flow-report`,
which marks it Reported (a Learning is cleared only from Reported, so `check complete` finds a Recorded one). The stage-end moves check every move against the lifecycles before writing any:
`act` (an Outcome with its text written: the Prediction Actualized, the Plan's Tasks and the Plan Completed), `analyze` (an
Analysis with its Result: the Predictions of the Plan and of the Rejected Plans its Notes name Analyzed, the Outcome Analyzed),
`bypass` (a Bypassed Plan listing the Tasks, its Bypassed Prediction and Outcome, the Tasks Approved then Completed), and
`verdict` (approve: Plan and Prediction Approved; revise or reject: both Rejected with `Revise: N` or `Reject: N` in the Plan's
Notes, and for reject the Plan's Tasks Rejected).
Items are files `state/<kinds>/<slug>.md`. It writes files atomically and never commits.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# kind -> (directory, status label, initial status)
KINDS = {
    "task": ("tasks", "Status", "Identified"),
    "plan": ("plans", "Plan Status", "Proposed"),
    "prediction": ("predictions", "Status", "Created"),
    "outcome": ("outcomes", "Outcome Status", "Actualized"),
    "analysis": ("analyses", "Analysis Status", "Created"),
    "learning": ("learnings", "Learning Status", "Recorded"),
}


class Refuse(Exception):
    pass


def slug(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", ""))).strip("-")


def transitions(root, kind):
    """(stages, {source: {targets}}) from the Stage Flow lines `X -> Y` of the kind's lifecycle."""
    p = root / "lifecycles" / f"{kind}-lifecycle.md"
    try:
        text = p.read_text()
    except OSError as e:
        raise Refuse(f"cannot read {p}: {e}")
    m = re.search(r"(?ms)^#+ Stage Flow\n(.*?)(?=^#+ \w|\Z)", text)
    if not m:
        raise Refuse(f"no Stage Flow in {p}")
    side = lambda s: [w.strip() for w in s.strip("[] ").split("|") if w.strip()]
    stages, trans = set(), {}
    for line in m.group(1).splitlines():
        if "->" not in line:
            continue
        left, right = (s.strip() for s in line.split("->", 1))
        for a in side(left):
            trans.setdefault(a, set()).update(side(right))
        stages.update(side(left)); stages.update(side(right))
    stages -= {"New", "Cleared"}
    if not stages:
        raise Refuse(f"the Stage Flow of {p} holds no transition")
    return stages, trans


def find(root, kind, name):
    d = root / "state" / KINDS[kind][0]
    f = d / f"{slug(name)}.md"
    if f.is_file():
        return f
    hits = [p for p in d.glob("*.md") if p.name != "README.md" and re.search(rf"(?m)^# \w+: {re.escape(name)}\s*$", p.read_text())]
    if len(hits) == 1:
        return hits[0]
    raise Refuse(f"no {kind} named {name!r}" if not hits else f"{len(hits)} {kind}s are named {name!r}")


def status_of(text, label):
    m = re.search(rf"(?m)^{re.escape(label)}: (.*?)\s*$", text)
    return m


def write(path, text):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".state-")
    with os.fdopen(fd, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def cmd_list(root, kind):
    d = root / "state" / KINDS[kind][0]
    for f in sorted(d.glob("*.md")):
        if f.name == "README.md":
            continue
        m = status_of(f.read_text(), KINDS[kind][1])
        print(f"{f.stem}: {m.group(1) if m else '?'}")


def cmd_set(root, kind, name, status):
    f = find(root, kind, name); text = f.read_text(); label = KINDS[kind][1]
    m = status_of(text, label)
    if not m:
        raise Refuse(f"{f.name} has no `{label}:` line")
    stages, trans = transitions(root, kind)
    if status not in stages:
        raise Refuse(f"{status!r} is not a {kind} stage ({', '.join(sorted(stages))})")
    old = m.group(1)
    if status not in trans.get(old, set()):
        raise Refuse(f"{kind} {f.stem}: {old} -> {status} is not in the Stage Flow of the {kind} lifecycle")
    write(f, text[:m.start(1)] + status + text[m.end(1):])
    print(f"{kind} {f.stem}: {old} -> {status}")


def template(root, kind):
    t = (root / "templates" / f"{kind}-template.md").read_text()
    m = re.match(r"---\n.*?\n---\n(.*)", t, re.S)  # the template's own frontmatter
    return (m.group(1) if m else t).lstrip("\n")


def cmd_new(root, kind, name, status, fields):
    d, label, initial = KINDS[kind]
    status = status or initial
    stages, trans = transitions(root, kind)
    if status not in stages:
        raise Refuse(f"{status!r} is not a {kind} stage")
    f = root / "state" / d / f"{slug(name)}.md"
    if f.exists():
        raise Refuse(f"{f.relative_to(root)} exists")
    text = template(root, kind)
    text, n = re.subn(r"(?m)^(# \w+s?: ).*$", lambda m: m.group(1) + name, text, count=1)
    if not n:
        raise Refuse(f"the {kind} template has no heading")
    text, n = re.subn(rf"(?m)^{re.escape(label)}: .*$", f"{label}: {status}", text, count=1)
    if not n:
        raise Refuse(f"the {kind} template has no `{label}:` line")
    if kind in ("prediction", "outcome", "analysis") and not any(f.startswith("Plan=") for f in fields):
        fields = [f"Plan={name}", *fields]  # the item's Plan field names its Plan unless the caller gives one
    for fld in fields:
        k, _, v = fld.partition("=")
        text, n = re.subn(rf"(?m)^{re.escape(k)}:.*$", lambda m: f"{k}: {v}", text, count=1)
        if not n:
            raise Refuse(f"the {kind} template has no `{k}:` line")
    write(f, text)
    lst = root / "state" / f"{d}.md"
    if lst.exists():
        entry = f"* [{name}](./{d}/{f.name})"
        body = lst.read_text()
        if entry not in body:
            write(lst, body.rstrip("\n") + "\n" + entry + "\n")
    print(f"created {f.relative_to(root)} ({label}: {status})")


def items(root, kind):
    """{slug: (heading name, status, text)} for each item of a kind."""
    d, label, _ = KINDS[kind]; out = {}
    for f in sorted((root / "state" / d).glob("*.md")):
        if f.name == "README.md":
            continue
        text = f.read_text(); h = re.search(r"(?m)^# \w+: (.*?)\s*$", text); m = status_of(text, label)
        out[f.stem] = (h.group(1) if h else f.stem, m.group(1) if m else "?", text)
    return out


def listed(text, field):
    """The consecutive `- item` lines right under `<field>:`."""
    m = re.search(rf"(?m)^{re.escape(field)}:\n((?:- .*\n?)*)", text)
    return [ln[2:].strip() for ln in (m.group(1) if m else "").splitlines()]


def plan_names(root, kind):
    """The slugs of the Plans the items of a kind belong to: by their heading and by their `Plan:` line."""
    out = set()
    for name, _, t in items(root, kind).values():
        out.add(slug(name))
        m = re.search(r"(?m)^Plan: (.*?)\s*$", t)
        if m:
            out.add(slug(m.group(1)))
    return out


def finals(root, kind):
    """The stages from which the kind's Stage Flow leads to `Cleared`."""
    return {s for s, targets in transitions(root, kind)[1].items() if "Cleared" in targets}


def complete_findings(root):
    findings = []
    for kind in KINDS:
        fin = finals(root, kind)
        findings += [f"{kind} {s}: {st}, not a stage that is cleared ({', '.join(sorted(fin))})"
                     for s, (_, st, _) in items(root, kind).items() if st not in fin]
    have = {k: plan_names(root, k) for k in ("prediction", "outcome", "analysis")}
    for s, (n, st, _) in items(root, "plan").items():
        for k in ("prediction",) if st == "Rejected" else ("prediction", "outcome", "analysis"):
            if slug(n) not in have[k] and s not in have[k]:
                findings.append(f"plan {s}: {st}, has no {'Analysis' if k == 'analysis' else k.capitalize()}")
    return list(dict.fromkeys(findings + reflect_findings(root)))  # the two checks share the missing-Outcome line


def reflect_findings(root):
    plans = items(root, "plan"); tasks = items(root, "task")
    live = [p for p in plans.values() if p[1] != "Rejected"]
    covered = {slug(t) for p in live for t in listed(p[2], "Tasks")}
    outcome_plans = plan_names(root, "outcome")  # an Outcome names its Plan in its heading and its `Plan:` line
    findings = [f"task {s}: {st}, in no Plan that is not Rejected" for s, (n, st, _) in tasks.items()
                if st != "Rejected" and s not in covered and slug(n) not in covered]
    findings += [f"plan {s}: {st}, has no Outcome" for s, (n, st, _) in plans.items()
                 if st != "Rejected" and slug(n) not in outcome_plans]
    return findings


def cmd_check(root, stage):
    findings = reflect_findings(root) if stage == "reflect" else complete_findings(root)
    for f in findings:
        print(f)
    if findings and stage == "reflect":
        raise Refuse(f"Reflect cannot start: {len(findings)} finding(s); return to praxis-flow-entry")
    if findings:
        raise Refuse(f"the run is not complete: {len(findings)} finding(s); state is not cleared")
    empty = not any(items(root, k) for k in KINDS)
    print("ok: no state items" if empty and stage == "complete" else "ok")


def dirty(root):
    # `-- .`: from a directory of a larger repository (the project's own repository) git reports the whole repository, not just `.praxis`
    r = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", "."], capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def next_stage(root, is_dirty):
    """(case, skill) for cases 2-11 of praxis-flow-entry, or (None, 'none')."""
    it = {k: items(root, k) for k in KINDS}
    st = {k: [v[1] for v in it[k].values()] for k in KINDS}
    T, P, Pr, O, A = (st[k] for k in ("task", "plan", "prediction", "outcome", "analysis"))
    if not any(st.values()):
        return 2, "praxis-flow-decompose"
    # case 3 as written cleared here, but this is also the state just after Learn: a re-entry would skip Record and Report.
    # Record commits nothing new for a run already recorded, and Report clears; a new request is decomposed after that.
    if all(x in finals(root, k) for k in KINDS for x in st[k]) and not is_dirty:
        return 3, "praxis-flow-record, then praxis-flow-report (which clears the state)"
    if T and not (P or Pr or O or A):
        return 4, "praxis-flow-plan"
    # case 4 also holds for a Task written later in the run (by Learn, for an issue it found in the automation's output):
    # a Task neither Completed nor Rejected and in no Plan that is not Rejected goes to Plan before anything else
    live = [x for x in it["plan"].values() if x[1] != "Rejected"]
    covered = {slug(t) for x in live for t in listed(x[2], "Tasks")}
    if any(x not in ("Completed", "Rejected") and s not in covered and slug(n) not in covered for s, (n, x, _) in it["task"].items()):
        return 4, "praxis-flow-plan"
    # cases 5 and 6 as written hold only before any Outcome exists; read: a Plan still waits for Predict, or for Discern,
    # so that a Plan written mid-run (a revision) is routed too
    preds = plan_names(root, "prediction")
    waiting = [(sl, n) for sl, (n, x, _) in it["plan"].items() if x == "Proposed"]
    if T and P and (not (Pr or O or A) or any(slug(n) not in preds and sl not in preds for sl, n in waiting)):
        return 5, "praxis-flow-predict"
    if P and Pr and (waiting or "Created" in Pr) and (not (O or A) or waiting):
        return 6, "praxis-flow-discern"
    # case 7 as written ("all other Plans Approved or Rejected") misses a run in which some Plans are already Completed;
    # read: at least one Plan Approved, and none still waiting for Discern
    if "Approved" in P and not any(x == "Proposed" for x in P):
        return 7, "praxis-flow-act"
    if P and all(x == "Rejected" for x in P):
        return 8, "praxis-flow-analyze"
    live = [(sl, n) for sl, (n, x, _) in it["plan"].items() if x != "Rejected"]
    outs, anas = plan_names(root, "outcome"), plan_names(root, "analysis")
    if live and all(slug(n) in outs or sl in outs for sl, n in live):
        if any(slug(n) not in anas and sl not in anas for sl, n in live):
            return 9, "praxis-flow-analyze"
        if A and any(x != "Processed" for x in A):
            return 10, "praxis-flow-learn"
        if A and all(x == "Processed" for x in A):
            if "Recorded" in st["learning"]:  # Record has written the run's Learnings: only Report is left
                return 11, "praxis-flow-report"
            return 11, "praxis-flow-record"
    return None, "none"


def apply_moves(root, moves):
    """Check every (kind, name, status) against the lifecycles, then write them all; a move to the current status is skipped."""
    todo = []
    for kind, name, status in moves:
        f = find(root, kind, name); m = status_of(f.read_text(), KINDS[kind][1])
        if not m:
            raise Refuse(f"{f.name} has no `{KINDS[kind][1]}:` line")
        if m.group(1) == status:
            continue
        stages, trans = transitions(root, kind)
        if status not in trans.get(m.group(1), set()):
            raise Refuse(f"{kind} {f.stem}: {m.group(1)} -> {status} is not in the Stage Flow of the {kind} lifecycle")
        todo.append((kind, name, status))
    for kind, name, status in todo:
        cmd_set(root, kind, name, status)


def filled(root, kind, plan, field):
    f = find(root, kind, plan); text = f.read_text()
    m = re.search(rf"(?ms)^{re.escape(field)}:[ \t]*(.*?)(?=^[A-Z][A-Za-z ]*:\s*$|\Z)", text)  # a field label, not a list item ending in a colon
    placeholder = re.compile(r"^\s*(?:- )?\[ .* \]\s*$")  # a template placeholder is a whole line or list item
    if not m or not m.group(1).strip() or any(placeholder.match(ln) for ln in m.group(1).splitlines()):
        raise Refuse(f"the {kind} of {plan!r} has no {field} written yet")
    return text


def cmd_act(root, plan):
    filled(root, "outcome", plan, "Actualized Outcomes")
    ptext = find(root, "plan", plan).read_text()
    moves = [] if status_of(find(root, "prediction", plan).read_text(), "Status").group(1) == "Bypassed" else [("prediction", plan, "Actualized")]
    # a Task another live Plan (not Rejected, not Completed) still lists is completed by the last of them, not the first
    shared = {t for n, x, text in items(root, "plan").values() if x not in ("Rejected", "Completed", "Bypassed") and slug(n) != slug(plan)
              for t in listed(text, "Tasks")}
    moves += [("task", t, "Completed") for t in listed(ptext, "Tasks") if t not in shared]
    if status_of(ptext, "Plan Status").group(1) != "Bypassed":
        moves.append(("plan", plan, "Completed"))
    apply_moves(root, moves)


def cmd_analyze(root, plan):
    text = find(root, "analysis", plan).read_text()
    r = re.search(r"(?m)^Result: (.*?)\s*$", text)
    if not r or r.group(1).startswith("["):
        raise Refuse(f"the Analysis of {plan!r} has no Result yet")
    notes = find(root, "plan", plan).read_text().split("Notes:", 1)[-1]
    chain = [n for n, x, _ in items(root, "plan").values() if x == "Rejected" and n != plan and n in notes]
    moves = []
    for p in [plan] + chain:
        if status_of(find(root, "prediction", p).read_text(), "Status").group(1) != "Bypassed":
            moves.append(("prediction", p, "Analyzed"))
    if status_of(find(root, "outcome", plan).read_text(), "Outcome Status").group(1) != "Bypassed":
        moves.append(("outcome", plan, "Analyzed"))
    apply_moves(root, moves)


def cmd_bypass(root, plan, tasks):
    for t in tasks:
        f = find(root, "task", t)
        if status_of(f.read_text(), "Status").group(1) != "Identified":
            raise Refuse(f"task {f.stem} is not Identified")
    cmd_new(root, "plan", plan, "Bypassed", ["Complexity=Trivial"])
    f = find(root, "plan", plan); t = f.read_text()
    write(f, re.sub(r"(?m)^Tasks:\n(?:- .*\n?)*", lambda m: "Tasks:\n" + "".join(f"- {x}\n" for x in tasks), t, count=1))
    cmd_new(root, "prediction", plan, "Bypassed", [f"Plan={plan}"])
    apply_moves(root, [("task", x, "Approved") for x in tasks])
    apply_moves(root, [("task", x, "Completed") for x in tasks])
    cmd_new(root, "outcome", plan, "Bypassed", [f"Plan={plan}"])


def cmd_verdict(root, plan, verdict, note):
    if verdict != "approve" and not note:
        raise Refuse(f"a {verdict} needs --note saying why")
    status = "Approved" if verdict == "approve" else "Rejected"
    moves = [("plan", plan, status), ("prediction", plan, status)]
    if verdict == "reject":
        moves += [("task", t, "Rejected") for t in listed(find(root, "plan", plan).read_text(), "Tasks")]
    apply_moves(root, moves)
    if note:
        f = find(root, "plan", plan); write(f, f.read_text().rstrip("\n") + f"\n\n{verdict.capitalize()}: {note}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").add_argument("stage", choices=["reflect", "complete"])
    sub.add_parser("next")
    for c in ("act", "analyze"):
        sub.add_parser(c).add_argument("plan")
    b = sub.add_parser("bypass"); b.add_argument("plan"); b.add_argument("tasks", nargs="+")
    v = sub.add_parser("verdict"); v.add_argument("plan"); v.add_argument("verdict", choices=["approve", "revise", "reject"]); v.add_argument("--note")
    for c in ("list", "set", "new"):
        s = sub.add_parser(c); s.add_argument("kind", choices=KINDS)
        if c != "list": s.add_argument("name")
        if c == "set": s.add_argument("status")
        if c == "new": s.add_argument("--status"); s.add_argument("--field", action="append", default=[])
    a = ap.parse_args(); root = Path(a.root).resolve()
    try:
        if a.cmd == "check": cmd_check(root, a.stage)
        elif a.cmd == "next":
            case, skill = next_stage(root, dirty(root)); print(f"{skill} (case {case})" if case else "none: no case of praxis-flow-entry matches")
        elif a.cmd == "act": cmd_act(root, a.plan)
        elif a.cmd == "analyze": cmd_analyze(root, a.plan)
        elif a.cmd == "bypass": cmd_bypass(root, a.plan, a.tasks)
        elif a.cmd == "verdict": cmd_verdict(root, a.plan, a.verdict, a.note)
        elif a.cmd == "list": cmd_list(root, a.kind)
        elif a.cmd == "set": cmd_set(root, a.kind, a.name, a.status)
        else: cmd_new(root, a.kind, a.name, a.status, a.field)
    except Refuse as e:
        print(f"refused: {e}", file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
