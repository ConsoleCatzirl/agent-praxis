"""tmplcheck.py: check that files follow their templates, without judgement.

Usage (run as `python3 -I`): tmplcheck.py [--root ROOT] [PATH ...]
For each file under the root, and each file of a skill installed in the project's `.claude/skills/` (or the given paths), that has a template, prints each `## ` heading or leading
field (`Label:` line) that the template requires and the file lacks, and each `## ` heading the file has that the
template does not, and headings out of the template's order; a template's `[ placeholder ]` in a heading matches any
text (Rule: Praxis Records MUST Conform to Their Templates and Lifecycles). Covered: domain items, patterns, skills (the optional heading `Notes` may be absent),
factory product READMEs, state items, and (since 2026-11-21) domain lists and domain READMEs, whose `# ` title is also
compared. A skill's `## Procedure` must be one ordered list (since 2026-11-22): every line that is not blank and not
indented is a step `N. `, the steps are numbered 1, 2, 3 ... without a gap or a repeat, and numbered sub-steps (indented)
are numbered the same way under each step; indented lines that are not numbered (notes, bullets, code) belong to the
step above them. Prints `Findings: N`; exit 0 when none.
"""
import argparse
import os
import re
import sys
from pathlib import Path

OPTIONAL = {"skill": {"Notes"}}
KIND_TEMPLATE = {"Rule": "rule", "Principle": "principle", "Value": "value", "Belief": "belief", "Opinion": "opinion", "Practice": "practice",
                 "Expectation": "expectation", "Intention": "intention", "Environmental Condition": "environment", "Pattern": "pattern",
                 "Signal": "signal", "Forecast": "forecast", "Introspection": "introspection", "Task": "task", "Plan": "plan", "Prediction": "prediction", "Outcomes": "outcome", "Analysis": "analysis"}
FACTORY_TYPES = {"Agent", "Hook", "Script", "Tool"}


def body(text):
    """The text after the template's own frontmatter (a template starts with two `---` blocks when it creates a file with frontmatter)."""
    m = re.match(r"---\n.*?\n---\n(.*)", text, re.S)
    return m.group(1) if m else text


def structure(text, skill=False):
    if skill:  # a skill file has one frontmatter block; its template has the template's block and then the skill's
        text = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
    heads = re.findall(r"(?m)^## (.+?)\s*$", text)
    first = re.split(r"(?m)^## ", text, maxsplit=1)[0]
    labels = set(re.findall(r"(?m)^([A-Z][A-Za-z ]*?):", first))
    if not heads:  # state items have labels, not headings
        labels = set(re.findall(r"(?m)^([A-Z][A-Za-z ]*?):", text))
    return heads, labels


def rel_of(root, path):
    """A file's path as the layout names it: inside ROOT as it is, and an installed skill's file, which lives in the project's
    `.claude/skills/<name>/`, as `factory/skills/<name>/...` (`factory/skills/README.md`, "Installing a Skill")."""
    path = Path(path)
    if root in path.parents:
        return path.relative_to(root).as_posix()
    return ("factory/skills" / path.relative_to(root.parent / ".claude/skills")).as_posix()


def template_for(root, path):
    rel = rel_of(root, path)
    text = path.read_text()
    if re.fullmatch(r"factory/skills/[^/]+/SKILL\.md", rel):
        return "skill", "skill-template.md"
    if re.fullmatch(r"factory/habits/[^/]+/README\.md", rel):
        return "habit", "habit-template.md"
    if re.fullmatch(r"factory/(agents|hooks|scripts|tools)/[^/]+/README\.md", rel):
        return "factory", "factory-product-template.md"
    if re.fullmatch(r"domains/[^/]+/README\.md", rel):
        return "domain-readme", "domain-readme-template.md"
    if re.fullmatch(r"domains/[^/]+\.md", rel) and path.name != "README.md":
        return "domain-list", "domain-list-template.md"
    m = re.match(r"# ([\w ]+?): ", text)
    if not m:
        return None
    kind = m.group(1)
    if re.fullmatch(r"(domains/[^/]+|factory/patterns|tracking/signals|tracking/forecasts|tracking/introspections|state/[^/]+)/[^/]+\.md", rel) and path.name != "README.md" and kind in KIND_TEMPLATE:
        return KIND_TEMPLATE[kind], f"{KIND_TEMPLATE[kind]}-template.md"
    return None


def procedure(text):
    """Findings for a skill's Procedure section: one ordered list, numbered without gaps or repeats at each level."""
    m = re.search(r"(?ms)^## Procedure\n(.*?)(?=^## |\Z)", text)
    if not m:
        return []
    out, count, fence = [], {}, False
    for ln in m.group(1).splitlines():
        if not ln.strip():
            continue
        indent = len(ln) - len(ln.lstrip())
        if ln.lstrip().startswith("```"):
            if indent == 0:
                out.append(f"Procedure: a code block outside a step: {ln.strip()[:40]!r}")
            fence = not fence; continue
        if fence:
            continue
        n = re.match(r"\s*(\d+)\. ", ln)
        if not n:
            if indent == 0:
                out.append(f"Procedure: text outside the ordered list: {ln.strip()[:60]!r}")
            continue
        for k in [k for k in count if k > indent]:
            del count[k]
        want = count.get(indent, 0) + 1
        if int(n.group(1)) != want:
            out.append(f"Procedure: step {n.group(1)} where {want} is expected (indent {indent}): {ln.strip()[:50]!r}")
        count[indent] = int(n.group(1))
    if not count.get(0):
        out.append("Procedure: no numbered step")
    return out


def check_file(root, path):
    t = template_for(root, path)
    if not t:
        return []
    name, tfile = t
    tt = body((root / "templates" / tfile).read_text())
    if name == "skill":  # skill-template has the template block, then the skill's block; body() removed the first
        tt = re.sub(r"\A---\n.*?\n---\n", "", tt, count=1, flags=re.S)
    th, tl = structure(tt)
    if name == "factory":
        th = list(th); tl = {l for l in tl if l not in ("Type", "Name")}
    fh, fl = structure(path.read_text(), skill=(name == "skill"))
    out = []
    opt = OPTIONAL.get(name, set())
    if name == "factory":  # the labels `[ Type ] created:` vary by type
        norm = lambda s: {re.sub(r"^(Agent|Hook|Script|Tool) ", "", x) for x in s}
        tl, fl = norm({x for x in tl if "[" not in x}), norm(fl)
    pat = {h: re.compile(re.sub(r"\\\[\\ .*?\\ \\\]|\\\[.*?\\\]", ".+", re.escape(h))) for h in th}
    hit = lambda h, f: pat[h].fullmatch(f) is not None
    for h in th:
        if not any(hit(h, f) for f in fh) and h not in opt: out.append(f"missing heading '## {h}'")
    for f in fh:
        if not any(hit(h, f) for h in th): out.append(f"extra heading '## {f}'")
    order = [next(i for i, h in enumerate(th) if hit(h, f)) for f in fh if any(hit(h, f) for h in th)]
    if order != sorted(order):
        out.append("headings are not in the template's order")
    if name in ("domain-list", "domain-readme"):
        t1 = re.search(r"(?m)^# (.+?)\s*$", tt); f1 = re.search(r"(?m)^# (.+?)\s*$", path.read_text())
        if t1 and f1 and not re.fullmatch(re.sub(r"\\\[.*?\\\]", ".+", re.escape(t1.group(1))), f1.group(1)):
            out.append(f"title '# {f1.group(1)}' does not match the template's '# {t1.group(1)}'")
    for l in sorted(tl - fl):
        if l and "[" not in l: out.append(f"missing field '{l}:'")
    if name == "skill":
        out += procedure(path.read_text())
    return out


def installed_skill_files(root):
    """Every .md file of the skills installed in the project's `.claude/skills/`."""
    base = root.parent / ".claude/skills"
    return sorted(base.rglob("*.md")) if base.is_dir() else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args(); root = Path(a.root).resolve()
    files = [Path(p).absolute() for p in a.paths] or sorted(p for p in root.rglob("*.md") if ".git" not in p.parts and "scratch" not in p.parts and "templates" not in p.parts) + installed_skill_files(root)
    n = 0
    for f in files:
        for msg in check_file(root, f):
            print(f"{rel_of(root, f)}: {msg}"); n += 1
    print(f"Findings: {n}")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
