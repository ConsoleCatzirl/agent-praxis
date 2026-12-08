"""add-item.py: add one domain item or pattern from a JSON file, the same way every time.

Usage (run as `python3 -I`): add-item.py [--root ROOT] [--dry-run] ITEM.json
The JSON: kind (rule, principle, value, belief, opinion, practice, expectation, intention, environment, pattern),
name, status, confidence, sections (the template's `## ` headings other than Domain Alignment, in the template's
order, to their text), alignment ({"Reinforcing": [...], "Ambiguous": [...], "Contradictory": [...]}, each entry
`Kind: Name` of an existing item).
Before it writes anything it checks, and refuses with the reason (leaving every file as it was) unless: the name is
new; the keys are present; the sections are exactly the template's headings, none empty; the status and confidence
are a legal start for the lifecycle; every alignment reference exists. It then writes the item from the template's
shape, adds it to the list in alphabetical order, and adds its confidence row (beliefs, expectations, patterns).
With --register TYPE NAME it registers a factory product that already exists (skill, script, agent, habit, hook, tool): it adds the
list entry to `factory/<type>s.md` in alphabetical order (a skill's with the `description` of its frontmatter) and the tracking
row at Unstable, Low, plan counts 0 and revision count 1 (a skill's with the `complexity` of its frontmatter, a script's with the `Complexity:` line of its
README), refusing a missing product, a skill whose frontmatter `name` differs from its directory, a script whose README has no Complexity line, or a name
already listed or tracked.
It never commits. Exit 0 on success, 1 on a refusal.
"""
import argparse
import csv
import datetime
import io
import json
import re
import sys
from pathlib import Path

# kind -> (directory, list file, template, lifecycle, csv table, csv columns)
KINDS = {
    "rule": ("domains/rules", "domains/rules.md", "rule", "assertion", None, None),
    "principle": ("domains/principles", "domains/principles.md", "principle", "assertion", None, None),
    "value": ("domains/values", "domains/values.md", "value", "assertion", None, None),
    "belief": ("domains/beliefs", "domains/beliefs.md", "belief", "evidenced", "beliefs.csv", ["confidence", "lifecycle", "details", "name"]),
    "opinion": ("domains/opinions", "domains/opinions.md", "opinion", "assertion", None, None),
    "practice": ("domains/practices", "domains/practices.md", "practice", "assertion", None, None),
    "expectation": ("domains/expectations", "domains/expectations.md", "expectation", "evidenced", "expectations.csv", ["confidence", "lifecycle", "details", "name"]),
    "intention": ("domains/intentions", "domains/intentions.md", "intention", "assertion", None, None),
    "environment": ("domains/environment", "domains/environment.md", "environment", "evidenced", None, None),
    "pattern": ("factory/patterns", "factory/patterns.md", "pattern", "evidenced", "patterns.csv", ["confidence", "lifecycle", "details", "name"]),
}
START = {"assertion": {"Proposed": {"Low", "Medium"}, "Asserted": {"High"}}, "evidenced": {"Hypothesized": {"Low", "Medium"}}}
ALIGN_KINDS = {"Rule", "Principle", "Value", "Belief", "Opinion", "Practice", "Expectation", "Intention", "Environmental Condition", "Pattern"}
LINK = {"pattern": "factory/patterns"}


class Refuse(Exception):
    pass


def slug(n):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", n.lower().replace("'", ""))).strip("-")


def template(root, name):
    t = (root / "templates" / f"{name}-template.md").read_text()
    t = re.sub(r"\A---\n.*?\n---\n", "", t, count=1, flags=re.S)
    kind = re.search(r"(?m)^# ([\w ]+?): ", t).group(1)
    created = re.search(r"(?m)^(.*? created): ", t).group(1)
    modified = re.search(r"(?m)^(.*? modified): ", t).group(1)
    heads = re.findall(r"(?m)^## (.+?)\s*$", t)
    return kind, created, modified, heads


def existing(root):
    out = set()
    for d in (root / "domains").iterdir():
        if d.is_dir():
            for f in d.glob("*.md"):
                m = re.match(r"# ([\w ]+?): (.+)\n", f.read_text())
                if f.name != "README.md" and m: out.add((m.group(1), m.group(2).strip()))
    for f in (root / "factory/patterns").glob("*.md"):
        m = re.match(r"# ([\w ]+?): (.+)\n", f.read_text())
        if f.name != "README.md" and m: out.add((m.group(1), m.group(2).strip()))
    return out


def plan(root, data):
    for k in ("kind", "name", "status", "confidence", "sections", "alignment"):
        if k not in data: raise Refuse(f"the JSON has no `{k}`")
    kind = data["kind"]
    if kind not in KINDS: raise Refuse(f"unknown kind {kind!r}")
    d, lst, tname, life, table, cols = KINDS[kind]
    tkind, created, modified, heads = template(root, tname)
    f = root / d / f"{slug(data['name'])}.md"
    if f.exists(): raise Refuse(f"{f.relative_to(root)} exists")
    if (tkind, data["name"]) in existing(root): raise Refuse(f"{tkind}: {data['name']} already exists")
    want = [h for h in heads if h != "Domain Alignment"]
    if list(data["sections"]) != want: raise Refuse(f"sections must be {want} in that order, not {list(data['sections'])}")
    for h, t in data["sections"].items():
        if not str(t).strip(): raise Refuse(f"section {h!r} is empty")
    st, cf = data["status"], data["confidence"]
    if cf not in START[life].get(st, set()): raise Refuse(f"{st}/{cf} is not a legal start for the {life} lifecycle ({START[life]})")
    names = existing(root)
    al = data["alignment"]
    if set(al) - {"Reinforcing", "Ambiguous", "Contradictory"}: raise Refuse("alignment keys are Reinforcing, Ambiguous, Contradictory")
    for bucket, refs in al.items():
        for r in refs:
            m = re.match(r"([\w ]+?): ([^(]+?)\s*(\(.*\))?$", r)
            if not m or m.group(1) not in ALIGN_KINDS or (m.group(1), m.group(2).strip()) not in names:
                raise Refuse(f"alignment {r!r} names no existing item")
    return f, lst, table, cols, tkind, created, modified, heads


def build(data, tkind, created, modified, heads, now):
    out = [f"# {tkind}: {data['name']}\n", f"{created}: {now}", f"{modified}: {now}\n", f"Status: {data['status']}\n", f"Confidence: {data['confidence']}\n"]
    for h in heads:
        if h == "Domain Alignment":
            parts = []
            for b in ("Reinforcing", "Ambiguous", "Contradictory"):
                refs = data["alignment"].get(b) or []
                parts.append(f"{b}:\n" + ("\n".join(f"- {r}" for r in refs) if refs else "- none known"))
            out.append(f"## {h}\n\n" + "\n\n".join(parts) + "\n")
        else:
            out.append(f"## {h}\n\n{str(data['sections'][h]).strip()}\n")
    return "\n".join(out)


def bullet_of(lp, text):
    """The bullet a list uses: its own, else that of a list beside it (an empty list takes the form of the others), else `*`."""
    for t in [text] + [p.read_text() for p in sorted(lp.parent.glob("*.md")) if p != lp]:
        m = re.search(r"(?m)^([*-]) \[", t)
        if m: return m.group(1)
    return "*"


def add(root, data, dry_run=False):
    root = Path(root)
    f, lst, table, cols, tkind, created, modified, heads = plan(root, data)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    text = build(data, tkind, created, modified, heads, now)
    lp = root / lst; ltext = lp.read_text()
    base = "factory/patterns" if data["kind"] == "pattern" else KINDS[data["kind"]][0]
    rel = base.split("/")[-1]  # a list file links relative to itself: domains/rules.md links rules/x.md
    bullet = bullet_of(lp, ltext)
    entries = re.findall(r"(?m)^[*-] \[(.+?)\]\(%s/([^)]+)\)$" % re.escape(rel), ltext)
    entries = [(n, fn) for n, fn in entries if fn != "short-name.md"] + [(data["name"], f.name)]
    entries.sort(key=lambda e: e[0].lower())
    head = re.split(r"(?m)^[*-] \[", ltext, maxsplit=1)[0].rstrip("\n")
    newlist = head + "\n\n" + "\n".join(f"{bullet} [{n}]({rel}/{fn})" for n, fn in entries) + "\n"
    newcsv = None
    if table:
        cp = root / "tracking/confidence" / table
        rows = list(csv.reader(cp.read_text().splitlines()))
        row = {"confidence": data["confidence"], "lifecycle": data["status"], "complexity": data.get("complexity", ""), "details": f.name, "name": data["name"]}
        rows.append([row[c] for c in cols])
        buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(rows); newcsv = (cp, buf.getvalue())
    if dry_run: return f
    f.write_text(text); lp.write_text(newlist)
    if newcsv: newcsv[0].write_text(newcsv[1])
    return f


# product type -> (directory, list file, the file that describes it, tracking table)
PRODUCTS = {t: (f"factory/{t}s", f"factory/{t}s.md", "SKILL.md" if t == "skill" else "README.md", f"{t}s.csv")
            for t in ("skill", "script", "agent", "habit", "hook", "tool")}


def register(root, ptype, name, dry_run=False):
    root = Path(root)
    if ptype not in PRODUCTS: raise Refuse(f"unknown product type {ptype!r} ({', '.join(PRODUCTS)})")
    d, lst, desc_file, table = PRODUCTS[ptype]
    f = root / d / name / desc_file
    if not f.is_file(): raise Refuse(f"{f.relative_to(root)} does not exist; write the product first")
    bullet = bullet_of(root / lst, (root / lst).read_text())
    entry = f"{bullet} [{name}]({d.split('/')[-1]}/{name}/{desc_file})"  # relative to the list file in factory/
    if ptype == "skill":
        fm = re.match(r"---\n(.*?)\n---\n", f.read_text(), re.S)
        get = lambda k: (re.search(rf"(?m)^{k}:\s*(.*?)\s*$", fm.group(1)) or [None, None])[1] if fm else None
        if get("name") != name: raise Refuse(f"the frontmatter name {get('name')!r} differs from the directory {name!r}")
        if not get("description") or not get("complexity"): raise Refuse("the skill's frontmatter needs a description and a complexity")
        entry += f": {get('description')}"
    cx = ""
    if ptype == "script":  # a script's complexity is the `Complexity:` line of its README
        m = re.search(r"(?m)^Complexity:\s*(\w+)", f.read_text())
        if not m: raise Refuse(f"{f.relative_to(root)} has no Complexity line")
        cx = m.group(1)
    lp = root / lst; ltext = lp.read_text()
    if re.search(rf"(?m)^[*-] \[{re.escape(name)}\]\(", ltext): raise Refuse(f"{lst} already lists {name}")
    cp = root / "tracking/confidence" / table
    rows = list(csv.reader(cp.read_text().splitlines()))
    cols = rows[0]
    if any(r and r[0] == name for r in rows[1:]): raise Refuse(f"{table} already has a row for {name}")
    val = {cols[0]: name, "confidence": "Low", "lifecycle": "Unstable", "source": f".praxis/{d}/{name}", "install": "", "current-plan-count": "0", "total-plan-count": "0", "revision-count": "1", "version": "1.0.0", "complexity": get("complexity") if ptype == "skill" else cx}
    rows = [cols] + sorted([r for r in rows[1:] if r] + [[val.get(c, "") for c in cols]], key=lambda r: r[0])
    lines = ltext.rstrip("\n").split("\n")
    items = [l for l in lines if l[:3] in ("* [", "- [") and "/short-name/" not in l] + [entry]
    head = [l for l in lines if l[:3] not in ("* [", "- [")]
    while head and not head[-1].strip(): head.pop()
    newlist = "\n".join(head) + "\n\n" + "\n".join(sorted(items, key=lambda l: l[3:].split("]")[0].lower())) + "\n"
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(rows)
    if not dry_run:
        lp.write_text(newlist); cp.write_text(buf.getvalue())
    return lp, cp


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3])); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--register", nargs=2, metavar=("TYPE", "NAME")); ap.add_argument("json", nargs="?")
    a = ap.parse_args()
    try:
        if a.register:
            lp, cp = register(Path(a.root).resolve(), *a.register, a.dry_run)
            print(("would add " if a.dry_run else "added ") + f"{a.register[1]} to {lp.name} and {cp.name}"); return
        if not a.json: ap.error("give ITEM.json or --register TYPE NAME")
        f = add(Path(a.root).resolve(), json.loads(Path(a.json).read_text()), a.dry_run)
        print(("would create " if a.dry_run else "created ") + str(f))
    except Refuse as e:
        print(f"refused: {e}", file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
