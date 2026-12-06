"""promote.py: set the stage and confidence of a domain item, Pattern, or factory product everywhere they are recorded.

Usage (run as `python3 -I`): promote.py [--root ROOT] [--link-root PROJECT] [--dry-run] KIND NAME [--status S] [--confidence C]
KIND: rule principle value opinion practice intention (assertion lifecycle); belief expectation environment pattern (evidenced
lifecycle); skill script agent habit hook tool (factory lifecycle). NAME is the item's heading name or file name, or the product's
directory name. It refuses (exit 1, leaving every file as it was) a stage move that is not in the lifecycle's Stage Flow, a
confidence move that is not in the Level Flow of `lifecycles/confidence-lifecycle.md`, and a confidence the target stage's
`**Confidence:**` list does not allow; it never moves an item to Cleared (removal is a `git rm`). A factory product given confidence None is
retired in the same move (a fall from Low to None is a retirement), and so uninstalled. It then writes the `Status:` and
`Confidence:` lines and the `modified` timestamp of the item's file (a skill: the frontmatter `confidence:`), the item's row in
`tracking/confidence/` (beliefs, expectations, patterns, and each product type), and moves a skill by the install thresholds of
`praxis-promote-factory` through `install/install.py`: it installs a skill whose confidence reaches High (a
`praxis-flow-*` skill: Medium) by moving its files to `.claude/skills/<name>` and leaving a symlink at its factory path, uninstalls one at
None or Retired, leaves it as it is otherwise (an installed skill that becomes Unstable stays installed), and writes the `install` column
(the install path, or empty); the `source` column is the product's own path and does not change. PROJECT (`--link-root`) defaults to the directory that holds
ROOT. It prints each change and never commits: commit `.praxis/` and, for an install, the project repository.
"""
import argparse
import csv
import datetime
import importlib.util
import io
import re
import sys
from pathlib import Path

ASSERTION = ("rule", "principle", "value", "opinion", "practice", "intention")
EVIDENCED = ("belief", "expectation", "environment", "pattern")
FACTORY = ("skill", "script", "agent", "habit", "hook", "tool")
TABLES = {"belief": "beliefs.csv", "expectation": "expectations.csv", "pattern": "patterns.csv",
          **{t: f"{t}s.csv" for t in FACTORY}}


LEVELS = ["None", "Low", "Medium", "High", "Complete"]


def load_factory():
    import importlib.util
    spec = importlib.util.spec_from_file_location("factory", Path(__file__).resolve().parent.parent / "factory/factory.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def load_install():
    import importlib.util
    spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parent.parent / "install/install.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


class Refuse(Exception):
    pass


def flow(text, section):
    """{source: {targets}} from the `X -> Y` lines of a lifecycle section (`Stage Flow` or `Level Flow`)."""
    m = re.search(rf"(?ms)^#+ {section}\n(.*?)(?=^## \w|\Z)", text)
    if not m:
        raise Refuse(f"no {section} section")
    side = lambda s: [w.strip() for w in s.strip("[] ").split("|") if w.strip()]
    out = {}
    for line in m.group(1).splitlines():
        if "->" in line:
            left, right = line.split("->", 1)
            for a in side(left):
                out.setdefault(a, set()).update(side(right))
    return out


def _stages(text):
    """[(stage name, body)] of the `## Stage N: Name` sections of a domain lifecycle."""
    return re.findall(r"(?ms)^## Stage \d+: (\w+)\n(.*?)(?=^## |\Z)", text)


def _subsection(body, title):
    m = re.search(r"(?ms)^### %s\s*\n(.*?)(?=^#|\Z)" % title, body)
    return m.group(1) if m else ""


def exit_paths(text):
    """{stage: {target: allowed confidences, or None for any}} from the grammar under each stage's `### Exit Paths`
    (`[ Low | Medium ] -> [ Unstable | Retired ]`: the words left of the arrow are confidences, those right of it are targets)."""
    out = {}
    for name, body in _stages(text):
        exits = {}
        fence = re.search(r"(?ms)```\n(.*?)```", _subsection(body, "Exit Paths"))
        for ln in (fence.group(1).splitlines() if fence else []):
            if "->" not in ln:
                continue
            left, right = ln.split("->", 1)
            levels = set(re.findall(r"[A-Z]\w+", left))
            for t in re.findall(r"[A-Z]\w+", right):
                if t in exits and exits[t] is None:
                    continue
                exits[t] = None if "Any" in levels else exits.get(t, set()) | levels
        out[name] = exits
    return out


def stage_confidences(text):
    """{stage: allowed confidences or None for any} from the bullets under each stage's `### Confidence Levels`."""
    out = {}
    for name, body in _stages(text):
        vals = set(re.findall(r"(?m)^- (\w+)\s*$", _subsection(body, "Confidence Levels")))
        out[name] = None if "Any" in vals else vals
    return out


def locate(root, kind, name):
    """(file to edit, tracking key or None) for an item."""
    if kind in FACTORY:
        # an installed skill has left factory/skills/: its SKILL.md is in the project's .claude/skills/ (install.py)
        f = load_install().skill_files(root).get(name, root / "factory/skills" / name / "SKILL.md") if kind == "skill" \
            else root / "factory" / f"{kind}s" / name / "README.md"
        if not f.is_file():
            raise Refuse(f"no {kind} {name!r} ({load_install().layout_path(root, f)})")
        return f, name
    d = root / ("factory/patterns" if kind == "pattern" else "domains/environment" if kind == "environment" else f"domains/{kind}s")
    hits = [f for f in d.glob("*.md") if f.name != "README.md"
            and (f.stem == name or f.name == name or re.match(rf"# [\w ]+: {re.escape(name)}\s*\n", f.read_text()))]
    if len(hits) != 1:
        raise Refuse(f"{len(hits)} {kind} items match {name!r}")
    h = re.match(r"# [\w ]+: (.+?)\s*\n", hits[0].read_text())
    return hits[0], h.group(1) if h else hits[0].stem


def current(root, kind, f, key):
    text = f.read_text()
    if kind == "skill":
        row = rows_of(root, kind)[1].get(key)
        if not row:
            raise Refuse(f"skills.csv has no row for {key}")
        return row["lifecycle"], row["confidence"]
    st = re.search(r"(?m)^Status: (.*?)\s*$", text); cf = re.search(r"(?m)^Confidence: (.*?)\s*$", text)
    if not st or not cf:
        raise Refuse(f"{f.name} has no Status or Confidence line")
    return st.group(1), cf.group(1)


def rows_of(root, kind):
    p = root / "tracking/confidence" / TABLES[kind]
    rows = list(csv.DictReader(p.read_text().splitlines()))
    keycol = "name" if kind in EVIDENCED else list(rows[0].keys())[0] if rows else kind
    return p, {r[keycol]: r for r in rows}, keycol


def promote(root, kind, name, status=None, confidence=None, link_root=None, dry_run=False):
    root = Path(root)
    life = "assertion" if kind in ASSERTION else "evidenced" if kind in EVIDENCED else "factory" if kind in FACTORY else None
    if not life:
        raise Refuse(f"unknown kind {kind!r}")
    f, key = locate(root, kind, name)
    old_st, old_cf = current(root, kind, f, key)
    st, cf = status or old_st, confidence or old_cf
    if life == "factory" and cf == "None" and old_cf != "None" and st != "Retired":
        st = "Retired"  # a fall to None is a retirement, in the same move
    ltext = (root / "lifecycles" / f"{life}-lifecycle.md").read_text()
    if life == "factory" and st != "Retired":
        exits = exit_paths(ltext).get(old_st, {})
        allowed_here = stage_confidences(ltext).get(old_st)
        if status is None and allowed_here is not None and cf not in allowed_here:
            # the stage follows the confidence across Medium (hysteresis, the owner, 2026-11-22)
            to = [t for t, c in exits.items() if t not in (old_st, "Retired", "Cleared") and (c is None or cf in c)]
            if len(to) == 1:
                st = to[0]
        if st != old_st and st in exits and exits[st] is not None and cf not in exits[st]:
            raise Refuse(f"{old_st} -> {st} needs confidence {' or '.join(sorted(exits[st]))}, not {cf} (factory lifecycle, hysteresis at Medium)")
    if st == "Cleared":
        raise Refuse("promote does not clear an item: remove it with `git rm` and its list entry and tracking row by hand")
    if st != old_st and st not in flow(ltext, "Stage Flow").get(old_st, set()):
        raise Refuse(f"{old_st} -> {st} is not in the Stage Flow of the {life} lifecycle")
    if cf != old_cf and cf not in flow((root / "lifecycles/confidence-lifecycle.md").read_text(), "Level Flow").get(old_cf, set()):
        raise Refuse(f"confidence {old_cf} -> {cf} is not in the Level Flow of the confidence lifecycle")
    allowed = stage_confidences(ltext).get(st)
    if allowed is not None and cf not in allowed:
        raise Refuse(f"{st} allows confidence {', '.join(sorted(allowed))}, not {cf}")
    changes, writes = [], []
    text = f.read_text(); now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    if kind == "skill":
        new = re.sub(r"(?m)^confidence: .*$", f"confidence: {cf}", text, count=1)
    else:
        new = re.sub(r"(?m)^Status: .*$", f"Status: {st}", text, count=1)
        new = re.sub(r"(?m)^Confidence: .*$", f"Confidence: {cf}", new, count=1)
        new = re.sub(r"(?m)^(\w[\w ]* modified): .*$", lambda m: f"{m.group(1)}: {now}", new, count=1)
    if new != text:
        writes.append((f, new)); changes.append(f"{load_install().layout_path(root, f)}: {old_st}/{old_cf} -> {st}/{cf}")
    if kind in TABLES:
        p, rows, keycol = rows_of(root, kind)
        if key not in rows:
            raise Refuse(f"{p.name} has no row for {key!r}")
        rows[key]["confidence"] = cf; rows[key]["lifecycle"] = st
        buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=list(next(iter(rows.values())).keys()), lineterminator="\n")
        w.writeheader(); w.writerows(rows.values())
        writes.append((p, buf.getvalue())); changes.append(f"{p.relative_to(root)}: {key} -> {cf}, {st}")
    act = None
    if kind in ("skill", "agent", "hook", "tool"):  # install at the threshold, uninstall at None or Retired, else keep (a hook or tool: register at High)
        inst = load_install(); row = rows_of(root, kind)[1][key]
        was = bool(row.get("install"))
        if kind in ("hook", "tool"):
            want = False if (st == "Retired" or cf == "None") else (LEVELS.index(cf) >= LEVELS.index("High") or was)
        else:
            want = inst.should_be_installed(name, {"confidence": cf, "lifecycle": st}, was, kind)
        if want != was:
            act = ("register" if want else "unregister") if kind in ("hook", "tool") else ("install" if want else "uninstall")
            changes.append(f"{act} {name} ({'at ' + cf if want else st + ' at ' + cf}; the thresholds of praxis-promote-factory)")
        if act:
            pth, rws, keycol = rows_of(root, kind)
            where_ = ".claude/settings.json" if kind in ("hook", "tool") else inst.install_of(root, Path(link_root or root.parent), kind, name)
            rws[key].update(confidence=cf, lifecycle=st, install=where_ if want else "")
            buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=list(next(iter(rws.values())).keys()), lineterminator="\n")
            w.writeheader(); w.writerows(rws.values())
            writes = [(p_, t_) for p_, t_ in writes if p_ != pth] + [(pth, buf.getvalue())]
    if dry_run:
        return changes
    if act in ("register", "unregister"):  # a hook or tool is registered with the harness by factory.py (it refuses before anything is written)
        try:
            load_factory().register(root, kind, name, act == "unregister", False)
        except Exception as e:
            raise Refuse(str(e))
    for p, t in writes:
        p.write_text(t)
    if act in ("install", "uninstall"):
        getattr(load_install(), act)(root, Path(link_root or root.parent), name)
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--link-root"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("kind"); ap.add_argument("name"); ap.add_argument("--status"); ap.add_argument("--confidence")
    ap.add_argument("--evidence", help="a line of evidence for the move, printed by `factory.py evidence` for the commit message (a product or a Pattern)")
    a = ap.parse_args()
    if not (a.status or a.confidence):
        ap.error("give --status, --confidence, or both")
    try:
        root = Path(a.root).resolve()
        if a.evidence and a.kind not in ("skill", "script", "agent", "habit", "hook", "tool", "pattern"):
            raise Refuse(f"--evidence is for a product or a Pattern, not a {a.kind}")
        for c in promote(root, a.kind, a.name, a.status, a.confidence, a.link_root, a.dry_run):
            print(("would change " if a.dry_run else "changed ") + c)
        if a.evidence:
            for line in load_factory().evidence(root, a.kind, a.name, a.evidence, a.dry_run): print(line)
    except Refuse as e:
        print(f"refused: {e}", file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
