"""complexitycheck.py: check complexity levels, habits, and which skills implement which Patterns, without judgement.

Usage (run as `python3 -I`): complexitycheck.py [--root ROOT] [--verbose]
The rules (`factory/README.md`, "Factory Products and Complexity Levels"; the rules Every Habit Step MUST Name a Factory Product Other Than a Skill or
Agent, and Every Pattern MUST Be Implemented by at Least One Skill):
- Each product declares its level: a skill in the `complexity:` of its `SKILL.md` frontmatter; a script, agent, hook, tool or
  habit in the `Complexity:` of its README. A product with none is reported, not assumed.
- A habit's Procedure is numbered steps, each naming a `Script:`, `Hook:`, `Tool:` or `Habit:`; a step naming a skill, an agent,
  a Pattern, a missing product, or nothing is reported, as is a habit that reaches itself. Its declared level must equal the
  highest of its steps' and must not be above Structural.
- A skill's declared level must not be below the level of a habit or script its Procedure names by path.
- A Pattern has no `Complexity:`; its `## Implementing Skills` names at least one existing skill, each of which lists the Pattern
  in the `implements:` of its frontmatter, and every skill's `implements:` names Patterns that list it.
- A live Plan in `state/plans/` (not a Rejected one, which stays unedited): each step `N. Pattern: <name> — Skill: <skill>` names a Pattern the skill implements, and the
  Plan's `Complexity:` is the highest of its skills' levels, now or at the start of the run (the last `Clear state` commit): a
  Plan valid when the run began stays valid when the run renames or changes what it names. The skills at
  the start are read from `.praxis` with git, an installed skill from the project's `.claude/skills/` at its last commit then (and,
  for a run that began before the move-install process, a skill that was a symlink in `.praxis`, at the target of the link).
- An installed skill (moved to the project's `.claude/skills/<name>/`) is a skill like any other: its level, its `implements:`
  and its Procedure are read there.
Prints `file: message` lines and `Findings: N`; exit 1 if any.
"""
import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

LEVELS = ["Trivial", "Regex", "Mechanical", "Structural", "Qualitative"]
STEP = re.compile(r"^\s*\d+\.\s+(\w+):\s*(.*)$")
SKILLNAME = re.compile(r"\bpraxis-[a-z0-9-]*[a-z0-9]")
LISTED = re.compile(r"(?m)^\s*[-*]\s+(praxis-[a-z0-9-]*[a-z0-9])")


def listed_skills(text):
    """The implementing skills of a Pattern: the name that begins each list item of its `## Implementing Skills` section (a `praxis-` word in the item's description is prose)."""
    return LISTED.findall(section(text, "Implementing Skills"))


def section(text, name):
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(name), text)
    return m.group(1) if m else ""


def field(text, name):
    m = re.search(r"(?m)^%s:\s*(\w+)" % name, text)
    return m.group(1) if m else None


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, []
    fm = m.group(1); lv = re.search(r"(?m)^complexity:\s*(\w+)\s*$", fm)
    imp = re.search(r"(?ms)^implements:\s*\n((?:\s+-\s+.*\n?)+)", fm + "\n")
    return (lv.group(1) if lv else None), ([l.split("-", 1)[1].strip() for l in imp.group(1).splitlines() if l.strip()] if imp else [])


class Factory:
    def __init__(self, root):
        self.root = root; self.skills = {}; self.implements = {}; self.patterns = {}; self.habits = {}; self.skill_file = {}
        installed = sorted((root.parent / ".claude/skills").glob("*/SKILL.md"))  # an installed skill has left factory/
        for f in sorted((root / "factory/skills").glob("*/SKILL.md")) + installed:
            self.skills[f.parent.name], self.implements[f.parent.name] = frontmatter(f.read_text()); self.skill_file[f.parent.name] = f
        for f in sorted((root / "factory/patterns").glob("*.md")):
            m = re.search(r"(?m)^# Pattern: (.+?)\s*$", f.read_text())
            if m:
                self.patterns[m.group(1)] = f
        for f in sorted((root / "factory/habits").glob("*/README.md")):
            m = re.search(r"(?m)^# Habit: (.+?)\s*$", f.read_text())
            if m:
                self.habits[m.group(1)] = f

    def readme_level(self, typ, name):
        f = self.root / "factory" / typ / name / "README.md"
        return field(f.read_text(), "Complexity") if f.is_file() else None

    def habit_named(self, rest):
        name = re.split(r"\s+\(", rest.strip(), maxsplit=1)[0].strip("` ")
        m = re.search(r"factory/habits/([^/`]+)", name)
        if m:
            return next((h for h, f in self.habits.items() if f.parent.name == m.group(1)), None)
        return name if name in self.habits else None

    def habit(self, name, out, stack=()):
        """The computed level of a habit, reporting its faults once."""
        f = self.habits[name]; rel = f.relative_to(self.root); levels = []
        if name in stack:
            out.append(f"{rel}: reaches itself through {' -> '.join(stack + (name,))}"); return None
        for ln in section(f.read_text(), "Procedure").splitlines():
            m = STEP.match(ln)
            if not m:
                if re.match(r"^\s*\d+\.\s+\S", ln):
                    out.append(f"{rel}: step names no factory product: '{ln.strip()[:70]}'")
                continue
            kind, rest = m.groups()
            if kind in ("Skill", "Agent", "Pattern"):
                out.append(f"{rel}: a habit step may not name a {kind.lower()}: '{ln.strip()[:70]}'"); continue
            if kind == "Habit":
                h = self.habit_named(rest)
                lv = self.habit(h, out, stack + (name,)) if h else None
            elif kind in ("Script", "Hook", "Tool"):
                pm = re.search(r"factory/(scripts|hooks|tools)/([^/`]+)", rest)
                lv = self.readme_level(pm.group(1), pm.group(2)) if pm else None
            else:
                out.append(f"{rel}: step names no factory product: '{ln.strip()[:70]}'"); continue
            if lv in LEVELS:
                levels.append(lv)
            elif not (kind == "Habit" and h in stack):
                out.append(f"{rel}: no level for '{kind}: {rest.strip()[:60]}'")
        return max(levels, key=LEVELS.index) if levels else None


def git(repo, *a):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def history(root):
    """The History of `.praxis` (history/history.py): a commit has its files at the root of the repository or under `.praxis/`."""
    spec = importlib.util.spec_from_file_location("history", Path(__file__).resolve().parent.parent / "history/history.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.History(root)


def skills_at_start(root):
    """{skill: (complexity, implements)} as of the last `Clear state` commit, or None when there is none."""
    head = (git(root, "log", "-1", "--format=%H %cI", "--grep=^Clear state") or "").split()
    if not head:
        return None
    c, t = head; out = {}
    try:
        hs = history(root)
    except SystemExit:  # a shallow clone: the commits are missing, so there is no start of the run to compare with
        return None
    for ln in hs.git("ls-tree", c, "--", hs.at(c) + "factory/skills/").splitlines():
        mode, _, _, path = ln.split(None, 3); name = path.rsplit("/", 1)[-1]
        if mode == "040000":
            text = git(root, "show", f"{c}:{path}/SKILL.md")
        elif mode == "120000":  # installed: the files are in the project, at the target of the link
            ws = root.parent; target = (root / "factory/skills" / (git(root, "show", f"{c}:{path}") or "").strip()).resolve()
            try:
                rel = str(target.relative_to(ws.resolve()))
            except ValueError:
                continue
            wc = (git(ws, "log", "-1", f"--until={t}", "--format=%H", "--", rel) or "").strip()
            text = git(ws, "show", f"{wc}:{rel}/SKILL.md") if wc else None
        else:
            continue
        if text:
            out[name] = frontmatter(text)
    ws = root.parent  # skills installed by moving them: in the project repository, under .claude/skills/
    wc = (git(ws, "log", "-1", f"--until={t}", "--format=%H") or "").strip()
    for ln in (git(ws, "ls-tree", wc, ".claude/skills/") or "").splitlines() if wc else []:
        mode, _, _, path = ln.split(None, 3); text = git(ws, "show", f"{wc}:{path}/SKILL.md") if mode == "040000" else None
        if text:
            out[path.rsplit("/", 1)[-1]] = frontmatter(text)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve(); fx = Factory(root); out = []
    for name, f in fx.habits.items():
        rel = f.relative_to(root); declared = field(f.read_text(), "Complexity"); computed = fx.habit(name, out)
        if a.verbose:
            print(f"{rel}: declared {declared}, computed {computed}")
        if declared not in LEVELS:
            out.append(f"{rel}: no Complexity")
        elif declared == "Qualitative":
            out.append(f"{rel}: a habit is never above Structural")
        if computed and declared in LEVELS and declared != computed:
            out.append(f"{rel}: Complexity {declared}, but its highest step is {computed}")
    for s, lv in fx.skills.items():
        rel = f"factory/skills/{s}/SKILL.md"
        if lv not in LEVELS:
            out.append(f"{rel}: no complexity in its frontmatter"); continue
        proc = section(fx.skill_file[s].read_text(), "Procedure")
        named = [(f"habit {m.group(1)}", fx.readme_level("habits", m.group(1))) for m in re.finditer(r"factory/habits/([a-z0-9-]+)", proc)]
        named += [(f"script {m.group(1)}", fx.readme_level("scripts", m.group(1))) for m in re.finditer(r"factory/scripts/([a-z0-9-]+)/", proc)]
        for what, plv in named:
            if plv in LEVELS and LEVELS.index(plv) > LEVELS.index(lv):
                out.append(f"{rel}: complexity {lv}, but its Procedure runs {what} at {plv}")
    for p, f in fx.patterns.items():
        rel = f.relative_to(root); text = f.read_text()
        if field(text, "Complexity"):
            out.append(f"{rel}: a Pattern has no Complexity (its implementing skills have levels)")
        listed = sorted(set(listed_skills(text)))
        if not listed:
            out.append(f"{rel}: no implementing skill under ## Implementing Skills")
        for s in listed:
            if s not in fx.skills:
                out.append(f"{rel}: implementing skill {s} does not exist")
            elif p not in fx.implements[s]:
                out.append(f"{rel}: lists {s}, whose implements: does not name this Pattern")
    for s, pats in fx.implements.items():
        for p in pats:
            if p not in fx.patterns:
                out.append(f"factory/skills/{s}/SKILL.md: implements '{p}', which is not a Pattern")
            elif s not in listed_skills(fx.patterns[p].read_text()):
                out.append(f"factory/skills/{s}/SKILL.md: implements '{p}', which does not list it")
    start = skills_at_start(root) or {}
    for f in sorted((root / "state/plans").glob("*.md")):
        if f.name == "README.md":
            continue
        text = f.read_text(); levels = []; start_levels = []
        if re.search(r"(?m)^Plan Status:\s*Rejected\b", text):
            continue  # a Rejected Plan is kept unedited (Rule: Praxis Records MUST Conform...), so it is not checked
        for ln in section_plain(text, "Plan Procedure").splitlines():
            m = re.match(r"^\s*\d+\.\s+Pattern:\s*(.+?)\s+—\s+Skill:\s*`?(praxis-[a-z0-9-]+)", ln)
            if not m:
                continue
            p, s = m.group(1).strip(), m.group(2)
            was = start.get(s)  # (complexity, implements) at the start of the run
            if was:
                start_levels.append(was[0])
            if s not in fx.skills:
                if not was:
                    out.append(f"state/plans/{f.name}: skill {s} does not exist")
                continue
            if p not in fx.implements[s] and not (was and p in was[1]):
                out.append(f"state/plans/{f.name}: {s} does not implement Pattern '{p}'")
            levels.append(fx.skills[s])
        declared = field(text, "Complexity")
        wants = [max(lv, key=LEVELS.index) for lv in ([x for x in levels if x in LEVELS], [x for x in start_levels if x in LEVELS]) if lv]
        if wants and declared not in wants:
            out.append(f"state/plans/{f.name}: Complexity {declared}, but its highest skill is {wants[0]}")
    out = list(dict.fromkeys(out))  # a habit's faults are found again through the habits that include it
    for m in out:
        print(m)
    print(f"Findings: {len(out)}")
    sys.exit(1 if out else 0)


def section_plain(text, label):
    m = re.search(r"(?ms)^%s:\s*\n(.*?)(?=^[A-Z][A-Za-z ]+:\s*$|\Z)" % re.escape(label), text)
    return m.group(1) if m else ""


if __name__ == "__main__":
    main()
