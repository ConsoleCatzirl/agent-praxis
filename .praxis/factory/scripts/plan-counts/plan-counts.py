#!/usr/bin/env python3
"""plan-counts.py [--root ROOT] [--current] [--write]

The plan and revision counts of each factory product in
`tracking/confidence/{skills,scripts,habits,hooks,agents,tools}.csv`:
- `version`: MAJOR.MINOR.PATCH (semver; `glossary.md`, "Major revision", "Minor revision", "Patch revision"),
  1.0.0 at the creating commit. A later commit that changed the product's files is a major revision with the
  trailer `Revision: breaking`, a minor one with `Revision: feature` (or the earlier `Revision: major`), and a
  patch otherwise (`Revision: fix`, or no trailer). A commit before MAJOR_SINCE is a minor
  revision, as every revision was a change of behavior under the rule of that time. Only a commit that changed a
  product's requirements, inputs, procedure or outputs is a revision: lines in a Markdown
  file's Requirements, Inputs, Procedure, Output(s) or Interface section, an agent definition's body or its
  `model:`, `effort:` or `tools:` line, or any line of another file but a test (`test_*`); a change elsewhere
  (Purpose, Origin, Tests, Notes, Evidence Notes, Domain Alignment, ...) or of only `Status:`, `Confidence:`,
  `confidence:` or `... modified:` lines (a promotion) is none. The creating commit is any first content.
  An installed product's files moved to the project (its `install` column holds `.claude/skills/<name>` or
  `.claude/agents/<name>.md`, and its factory path is a symlink to them): its revisions are the `.praxis` commits before the move and the project commits
  after it, but not the commit that moved the files in (a skill directory deleted from `factory/skills/`, an agent's
  definition deleted from `factory/agents/<name>/`, and the project commit that wrote them). A product installed
  by the old process (`.praxis/factory/<type>s/<name>` became a symlink, or a file of it is a symlink to the
  project) is read the same way through the link.
- `total-plan-count`: the Plans that used the product, over all its revisions (runs that end after its creation).
- `current-plan-count`: those Plans in runs that end after its last major revision (or its creation).
A recorded run ends at a `Clear state` commit and is read from its parent; --current also reads the run in
progress at HEAD. A Plan used a product when its Plan step names it in a `Skill:` field, or when the Plan, its
Prediction, Outcome or Analysis names the product's path (`factory/<type>s/<name>/`), its file name
(`<name>.py`, `<name>.sh`), or its name alone in backticks. A `praxis-flow-*` skill (but
`praxis-flow-introspect`) and the products those skills name by path count in every Plan, since the Flow runs
them for each (an approximation). Bare names are not matched.
Prints `<table> <name> current/total/revisions` with the old `run-count` or counts, and `Changed: N`; --write
writes the three columns in place of `run-count`. Read only otherwise. Exit 0.
"""
import argparse
import csv
from datetime import datetime
import importlib.util
import io
import re
import subprocess
from pathlib import Path

TABLES = {"skills": "skill", "scripts": "script", "habits": "habit", "hooks": "hook", "agents": "agent", "tools": "tool"}
COLS = ["current-plan-count", "total-plan-count", "version"]
KINDS = ("plans", "predictions", "outcomes", "analyses")
MAJOR_SINCE = datetime.fromisoformat("2026-11-22T19:30:00-08:00")
PROMOTION = re.compile(r"^(Status:|Confidence:|confidence:|[\w ]* modified:)")
#: The sections of a Markdown product file whose lines are a product's requirements, inputs, procedure and outputs
#:; Interface states the inputs and outputs of a script, hook, habit, tool or agent.
SCOPED = {"requirements", "inputs", "procedure", "output", "outputs", "interface"}
#: An agent definition's front matter lines that are part of how it works.
AGENT_FRONT = re.compile(r"^(model|effort|tools):")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, errors="replace").stdout


#: {resolved path of a `.praxis` root: its History}: the files of `.praxis` may be at the root of the repository or under
#: `.praxis/` depending on the commit, so paths and `git` for a root go through `history/history.py`.
HISTORY = {}


def history(root):
    key = str(Path(root).resolve())
    if key not in HISTORY:
        spec = importlib.util.spec_from_file_location("history", Path(__file__).resolve().parent.parent / "history/history.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        HISTORY[key] = mod.History(root)
    return HISTORY[key]


def spec(repo, *paths):
    """Pathspecs for paths of `.praxis` in every layout when REPO is a `.praxis` root; the paths themselves for another repository."""
    h = HISTORY.get(str(Path(repo).resolve()))
    return h.pathspecs(*paths) if h else list(paths)


def top_git(repo, *a):
    """`git` at the top of the repository of a `.praxis` root (pathspecs and names are from there), else at REPO."""
    h = HISTORY.get(str(Path(repo).resolve()))
    return h.git(*a) if h else git(repo, *a)


def plans_of(read, names):
    """{slug: text of the Plan and its Prediction, Outcome and Analysis} from a reader of state files."""
    out = {}
    for f in names:
        parts = f.split("/")
        if len(parts) == 3 and parts[1] in KINDS and f.endswith(".md") and parts[2] != "README.md":
            out.setdefault(parts[2][:-3], []).append(read(f))
    return {k: "\n".join(v) for k, v in out.items()}


def runs(root, current):
    """[(Clear state commit or HEAD, its time, {plan slug: text})] oldest first."""
    out = []
    for ln in git(root, "log", "--reverse", "--format=%H\t%cI", "--grep=^Clear state").splitlines():
        h, t = ln.split("\t")
        hs = history(root); names = hs.ls(f"{h}~1", "state/")
        out.append((h, t, plans_of(lambda f: hs.show(f"{h}~1", f), names)))
    if current:
        ps = plans_of(lambda f: (Path(root) / f).read_text(), git(root, "ls-files", "state").split())
        if ps:
            out.append(("HEAD", "9999", ps))
    return out


def kind(repo, commit, time, path, typ, name):
    """'major', 'minor' or 'patch' for a commit that revised the product, or None for a commit that changed none of
    its requirements, inputs, procedure or outputs (docstring)."""
    if not revised(repo, commit, path, typ, name):
        return None
    if datetime.fromisoformat(time) < MAJOR_SINCE:
        return "minor"
    # a `Revision:` line anywhere in the message: git reads trailers only from the last paragraph, and a line above the
    # attribution lines (`Co-Authored-By:`) is not one
    values = {m.group(1).lower() for m in re.finditer(r"(?mi)^Revision:[ \t]*(\w+)[ \t]*$", git(repo, "log", "-1", "--format=%B", commit))}
    return "major" if "breaking" in values else "minor" if values & {"feature", "major"} else "patch"


def semver(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) if re.fullmatch(r"\d+\.\d+\.\d+", v or "") else ()


def version(revs):
    m = n = p = 0
    for r in revs:
        k = r[3]
        if k == "create": m, n, p = 1, 0, 0
        elif k == "major": m, n, p = m + 1, 0, 0
        elif k == "minor": n, p = n + 1, 0
        elif k == "patch": p += 1
    return f"{m}.{n}.{p}" if revs else "1.0.0"


def floored(root, table, name, recorded, revs):
    """The version of an installed product whose recorded version is above the one its visible history computes: the
    recorded version (a floor: the earlier history is elsewhere) plus the revisions made after the commit that last
    wrote the product's row in the tracking table. Compared by ancestry in one repository, else by time."""
    dots = lambda x: x.replace(".", r"\.")
    out = top_git(root, "log", "-1", "--format=%H %cI", "-G", f"^{dots(name)},.*,{dots(recorded)}$", "--",
                  *spec(root, f"tracking/confidence/{table}.csv")).split()
    if len(out) != 2:
        return recorded
    c, t = out
    m, n, p = semver(recorded)
    for repo, h, rt, k in revs:
        rc = subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", c, h], capture_output=True).returncode
        later = (h != c) if rc == 0 else datetime.fromisoformat(rt) > datetime.fromisoformat(t) if rc != 1 else False
        if not later:
            continue
        if k == "major": m, n, p = m + 1, 0, 0
        elif k == "minor": n, p = n + 1, 0
        elif k == "patch": p += 1
    return f"{m}.{n}.{p}"


def content_change(repo, commit, path):
    """Whether a commit changed any of a product's content but promotion lines (for its creation)."""
    diff = top_git(repo, "show", "--format=", "-U0", commit, "--", *spec(repo, path))
    lines = [l[1:] for l in diff.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    return not lines or not all(PROMOTION.match(l.strip()) for l in lines if l.strip())


def scoped(text, file, typ, name):
    """The 1-based numbers of the lines of a product file that state its requirements, inputs, procedure or
    outputs: in a Markdown file, those in a SCOPED section; in an agent's definition, its body and its AGENT_FRONT
    lines; every line of another file but a test (`test_*`)."""
    p = Path(file); lines = text.splitlines()
    if p.name.startswith("test_"):
        return set()
    if p.suffix != ".md":
        return set(range(1, len(lines) + 1))
    definition = typ == "agents" and p.name == f"{name}.md"
    out, section, front = set(), None, lines[:1] == ["---"]
    for i, line in enumerate(lines, 1):
        if front:
            if i > 1 and line.strip() == "---":
                front = False
            elif definition and AGENT_FRONT.match(line):
                out.add(i)
            continue
        if line.startswith("## "):
            section = line[3:].strip().lower()
        elif definition or section in SCOPED:
            out.add(i)
    return out


def revised(repo, commit, path, typ, name):
    """Whether a commit changed a line in scope (`scoped`) of the product at `path`, not counting promotion lines."""
    for file in top_git(repo, "show", "--format=", "--name-only", commit, "--", *spec(repo, path)).splitlines():
        old, new = git(repo, "show", f"{commit}~1:{file}"), git(repo, "show", f"{commit}:{file}")
        old_in, new_in = scoped(old, file, typ, name), scoped(new, file, typ, name)
        old_lines, new_lines = old.splitlines(), new.splitlines()
        for ln in top_git(repo, "show", "--format=", "-U0", commit, "--", file).splitlines():
            m = HUNK.match(ln)
            if not m:
                continue
            a, b = int(m[1]), int(m[2] if m[2] is not None else 1)
            c, d = int(m[3]), int(m[4] if m[4] is not None else 1)
            for n in range(a, a + b):
                if n in old_in and n <= len(old_lines) and not PROMOTION.match(old_lines[n - 1].strip()) and old_lines[n - 1].strip():
                    return True
            for n in range(c, c + d):
                if n in new_in and n <= len(new_lines) and not PROMOTION.match(new_lines[n - 1].strip()) and new_lines[n - 1].strip():
                    return True
    return False


def installed_target(root, typ, name):
    """The path, relative to the project, where the `install` column says a skill or an agent was installed, or None."""
    spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parent.parent / "install/install.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    try:
        return mod.load_installs(Path(root).resolve()).get(typ, {}).get(name)
    except mod.Refuse:
        return None


def moved_from(root, typ, name):
    """(commit, old path) when the product's directory was created by moving the directory of the same name of
    another type (`factory/<other>/<name>`, deleted in the same commit), else None."""
    rel = f"factory/{typ}/{name}"
    adds = top_git(root, "log", "--diff-filter=A", "--reverse", "--format=%H", "--", *spec(root, rel)).split()
    if not adds:
        return None
    for other in ("agents", "habits", "hooks", "scripts", "skills", "tools"):
        old = f"factory/{other}/{name}"
        if other != typ and top_git(root, "log", "-1", "--diff-filter=D", "--format=%H", adds[0], "--", *spec(root, old)).strip() == adds[0]:
            return adds[0], old
    return None


def revisions(root, typ, name):
    """[(repo, commit, time, kind)] oldest first: the creating commit ('create') and the revisions. A move from another
    type's directory (hooks to scripts) is followed: the history before it counts, and the move is no revision."""
    rel = f"factory/{typ}/{name}"
    history(root)
    mv = moved_from(root, typ, name)
    hist = [ln.split() for ln in top_git(root, "log", "--reverse", "--format=%H %cI", "--", *spec(root, rel, *([mv[1]] if mv else []))).splitlines()]
    out, moved, past = [], None, mv is None
    inst = installed_target(root, typ, name)
    # an agent's definition leaves its directory (the README stays) when it is installed: that commit is the move
    deleted = set(top_git(root, "log", "--diff-filter=D", "--format=%H", "--", *spec(root, f"{rel}/{name}.md")).split()) if inst and typ == "agents" else set()
    for h, t in hist:
        p = rel if past else mv[1]
        if mv and h == mv[0]:
            past = True
            continue  # the move: no creation and no revision
        here = top_git(root, "ls-tree", h, "--", history(root).at(h) + p)
        if here.startswith("120000") or (inst and typ == "skills" and not here.strip()):  # the directory became a symlink, or left: moved to the project
            moved = t; break
        if typ == "agents" and out and top_git(root, "ls-tree", h, "--", history(root).at(h) + f"{rel}/{name}.md").startswith("120000"):
            moved = t; break  # the definition became a symlink to the installed file (2026-11-30): that commit is the move
        if h in deleted:
            moved = t; continue
        k = ("create" if content_change(root, h, p) else None) if not out else kind(root, h, t, p, typ, name)
        if k:
            out.append((root, h, t, k))
    d = Path(root) / rel
    ws = Path(root).resolve().parent
    # An installed product's files in the project: the whole directory moved there, or a file of it that is a
    # symlink to the project (an agent's definition, `.claude/agents/<name>.md`).
    targets = [(inst, moved)] if inst else [(str(d.resolve().relative_to(ws)), moved)] if d.is_symlink() else [
        (str(f.resolve().relative_to(ws)), None)
        for f in sorted(d.glob("*")) if f.is_symlink() and f.resolve().is_relative_to(ws) and not f.resolve().is_relative_to(Path(root).resolve())
    ] if d.is_dir() else []
    for target, since in targets:
        for ln in git(ws, "log", "--reverse", "--format=%H %cI", "--", target).splitlines():
            h, t = ln.split()
            added = subprocess.run(["git", "-C", str(ws), "cat-file", "-e", f"{h}~1:{target}"], capture_output=True).returncode != 0
            if added and (since is None or inst):
                continue  # the commit that wrote the file: part of the product's creation or its move, not a revision
            k = kind(ws, h, t, target, typ, name) if since is None or t >= since else None
            if k:
                out.append((ws, h, t, k))
    out.sort(key=lambda r: r[2])
    return out


def ends_after(root, rev, run):
    repo, c, t = rev[:3]; h, rt = run[0], run[1]
    if Path(repo).resolve() != Path(root).resolve():
        return rt >= t
    return h != c and subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", c, h]).returncode == 0


def flow_products(root):
    out = set()
    installed = sorted((Path(root).resolve().parent / ".claude/skills").glob("praxis-flow-*"))  # moved out of factory/ when installed
    for d in sorted((Path(root) / "factory/skills").glob("praxis-flow-*")) + installed:
        if d.name != "praxis-flow-introspect" and (d / "SKILL.md").exists():
            out |= set(re.findall(r"factory/(scripts|habits|hooks|agents|tools)/([\w-]+)/", (d / "SKILL.md").read_text()))
    return out


def used(typ, name, text, flow):
    if (typ, name) in flow or (typ == "skills" and name.startswith("praxis-flow-") and name != "praxis-flow-introspect"):
        return True
    if typ == "skills" and re.search(rf"Skill: {re.escape(name)}\b", text):
        return True
    if f"factory/{typ}/{name}/" in text or (typ != "skills" and f"`{name}`" in text):
        return True
    return typ in ("scripts", "hooks") and re.search(rf"(?<![\w-]){re.escape(name)}\.(py|sh)\b", text) is not None


def compute(root, current=False):
    rs = runs(root, current); flow = flow_products(root); out = []
    for table, key in TABLES.items():
        p = Path(root) / "tracking/confidence" / f"{table}.csv"
        if not p.exists():
            continue
        for r in csv.DictReader(p.read_text().splitlines()):
            name = r[key]; revs = revisions(root, table, name)
            resets = [x for x in revs if x[3] in ("create", "major")]
            total = cur = 0
            for run in rs:
                if revs and run[0] != revs[0][1] and not ends_after(root, revs[0], run):
                    continue  # the run ended before the product existed
                n = sum(1 for text in run[2].values() if used(table, name, text, flow))
                total += n
                if not resets or ends_after(root, resets[-1], run):
                    cur += n
            old = "/".join(r.get(c, "") for c in COLS) if COLS[0] in r else r.get("run-count", "")
            ver = version(revs)
            if r.get("install") and semver(r.get("version")) > semver(ver):
                ver = floored(root, table, name, r["version"], revs)  # a floor: its later commits may be in a repository this one cannot read
            out.append((table, name, old, f"{cur}/{total}/{ver}"))
    return out


def write(root, changes):
    by = {}
    for table, name, _, new in changes:
        by.setdefault(table, {})[name] = new.split("/")
    for table in TABLES:  # every table, an empty one too, gets the columns
        counts = by.get(table, {}); p = Path(root) / "tracking/confidence" / f"{table}.csv"
        if not p.exists():
            continue
        rows = list(csv.reader(p.read_text().splitlines())); head = rows[0]
        if "revision-count" in head:  # replaced by version
            head[head.index("revision-count")] = "version"
        if "run-count" in head:
            i = head.index("run-count"); head[i:i + 1] = COLS
            for r in rows[1:]:
                if r: r[i:i + 1] = ["0", "0", "1.0.0"]
        idx = [head.index(c) for c in COLS]
        for r in rows[1:]:
            if r and r[0] in counts:
                for j, v in zip(idx, counts[r[0]]):
                    r[j] = v
        buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(rows); p.write_text(buf.getvalue())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--current", action="store_true"); ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    history(a.root)  # a shallow clone is refused before anything is counted or written
    changes = compute(a.root, a.current)
    for table, name, old, new in changes:
        print(f"{table} {name} {old} -> {new}")
    print(f"Changed: {sum(1 for c in changes if c[2] != c[3])}")
    if a.write:
        write(a.root, changes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
