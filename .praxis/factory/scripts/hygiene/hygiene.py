"""hygiene.py: check the cohesion of domains, factory, and tracking, without judgement.

Usage (run as `python3 -I`): hygiene.py [--root ROOT]
Checks (Rule: Praxis Records MUST Conform to Their Templates and Lifecycles):
- each list (`domains/<domain>.md`, `factory/patterns.md`, `factory/skills.md`, and the other factory lists) names exactly the items that exist;
- each item's Status is a stage of its lifecycle and its Confidence a confidence level;
- each Domain Alignment reference (`- Kind: Name`) names an item that exists;
- each confidence table row (`tracking/confidence/*.csv`) matches an item or product, and each tracked item has a row;
- each signal listed in `tracking/signals.md` has its file, and each file is listed; the same for `tracking/introspections.md` and
  `tracking/forecasts.md`; each forecast's Status is a stage of `lifecycles/forecast-lifecycle.md` (Tracked exactly when its Scores table
  has a row), and it names at least one Signal that exists;
- each skill's `name` equals its directory, and its `confidence` and `complexity` equal its tracking row; every product's `source` is its own path
  in `.praxis/factory/`, and a skill's `install` is empty or `.claude/skills/<name>` (`install/install.py check` compares them with the files);
- each rule's name has the form `X V Y` (V is MUST, MUST NOT, SHOULD or SHOULD NOT), and each line of its Exceptions has the form
  `X MAY Y if/when Z` or is `None.` (`domains/rules/README.md`, Rule Template).
Prints counts, then findings; exit 0 when there are none, 1 otherwise.
"""
import argparse
import csv
import importlib.util
import re
import sys
from pathlib import Path


def install_module():
    """install/install.py, which knows where every skill is (factory/skills/, or the project's .claude/skills/ once installed)."""
    spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parent.parent / "install/install.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

LEVELS = {"None", "Low", "Medium", "High", "Complete"}
KINDS = {"Rule", "Principle", "Value", "Belief", "Opinion", "Practice", "Expectation", "Intention", "Environmental Condition", "Pattern"}
TABLES = {"beliefs": "beliefs.csv", "expectations": "expectations.csv", "patterns": "patterns.csv"}
RULE_NAME = re.compile(r"(.+?) (?:MUST NOT|MUST|SHOULD NOT|SHOULD) (.+)")
EXCEPTION = re.compile(r"(?:- )?(.+?) MAY (.+?) (?:if|when) (.+)")


def stages(root, lifecycle):
    t = (root / "lifecycles" / lifecycle).read_text()
    m = re.search(r"(?ms)^## Stages\n(.*?)(?=^#)", t)
    return set(re.findall(r"^- (\w+)\s*$", m.group(1), re.M)) if m else set()


def head(text):
    m = re.match(r"# ([\w ]+?): (.+)\n", text)
    st = re.search(r"(?m)^Status: (.+?)\s*$", text); cf = re.search(r"(?m)^Confidence: (.+?)\s*$", text)
    return (m.group(1), m.group(2).strip()) if m else (None, None), st and st.group(1), cf and cf.group(1)


def items(root):
    """{(kind, name): (path, status, confidence, domain)} for domain items and patterns."""
    out = {}
    for d in sorted((root / "domains").iterdir()):
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.md")):
            if f.name == "README.md":
                continue
            (k, n), st, cf = head(f.read_text())
            out[(k, n)] = (f, st, cf, d.name)
    for f in sorted((root / "factory/patterns").glob("*.md")):
        if f.name == "README.md":
            continue
        (k, n), st, cf = head(f.read_text())
        out[(k, n)] = (f, st, cf, "patterns")
    return out


def check(root):
    root = Path(root); findings = []
    f = findings.append
    its = items(root)
    # lifecycles per domain
    life = {}
    for d in (root / "domains").iterdir():
        if d.is_dir():
            r = (d / "README.md").read_text() if (d / "README.md").exists() else ""
            life[d.name] = "assertion-lifecycle.md" if "assertion-lifecycle" in r else "evidenced-lifecycle.md"
    life["patterns"] = "evidenced-lifecycle.md"
    stg = {l: stages(root, l) for l in set(life.values())}
    # lists
    for d in sorted(life):
        base = "factory/patterns" if d == "patterns" else f"domains/{d}"
        lst = root / ("factory/patterns.md" if d == "patterns" else f"domains/{d}.md")
        listed = set(re.findall(r"\]\(%s/([^)/]+\.md)\)" % re.escape(d), lst.read_text())) - {"short-name.md"}  # relative to the list file
        have = {p.name for p in (root / base).glob("*.md") if p.name != "README.md"}
        for n in sorted(have - listed): f(f"{lst.relative_to(root)}: does not list {n}")
        for n in sorted(listed - have): f(f"{lst.relative_to(root)}: lists {n}, which does not exist")
    skill_file = install_module().skill_files(root); skills = sorted(skill_file)  # an installed skill has left factory/skills/
    sl = (root / "factory/skills.md").read_text()
    listed = set(re.findall(r"\]\((?:skills|\.\./\.\./\.claude/skills)/([^)/]+)/SKILL\.md\)", sl))  # relative to factory/skills.md: an installed skill by its install path
    for n in sorted(set(skills) - listed): f(f"factory/skills.md: does not list {n}")
    for n in sorted(listed - set(skills)): f(f"factory/skills.md: lists {n}, which does not exist")
    for typ in ("agents", "habits", "hooks", "scripts", "tools"):
        have = {p.parent.name for p in (root / f"factory/{typ}").glob("*/README.md")}
        lst = (root / f"factory/{typ}.md").read_text()
        listed = set(re.findall(r"\]\(%s/([^)/]+)/README\.md\)" % typ, lst)) - {"short-name"}  # relative to the list file
        for n in sorted(have - listed): f(f"factory/{typ}.md: does not list {n}")
        for n in sorted(listed - have): f(f"factory/{typ}.md: lists {n}, which does not exist")
    # status, confidence, alignment
    names = {(k, n) for (k, n) in its}
    links = []
    for (k, n), (p, st, cf, dom) in its.items():
        rel = p.relative_to(root)
        if st not in stg[life[dom]]: f(f"{rel}: Status {st!r} is not a stage of {life[dom]}")
        if cf not in LEVELS: f(f"{rel}: Confidence {cf!r} is not a confidence level")
        if k == "Rule":
            if not RULE_NAME.fullmatch(n): f(f"{rel}: rule name {n!r} is not of the form X V Y, V being MUST, MUST NOT, SHOULD or SHOULD NOT")
            m = re.search(r"(?ms)^## Exceptions\s*\n(.*?)(?=^## |\Z)", p.read_text())
            for ln in (x.strip() for x in (m.group(1) if m else "").splitlines()):
                if ln and not ln.startswith("None.") and not EXCEPTION.fullmatch(ln): f(f"{rel}: exception {ln[:60]!r} is not of the form X MAY Y if/when Z")
        c = 0
        for ref in re.findall(r"(?m)^- ([A-Z][\w ]+?: [^(\n]+?)(?: \(.*)?$", p.read_text()):
            kk, nn = ref.split(": ", 1)
            if kk in KINDS:
                c += 1
                if (kk, nn.strip()) not in names: f(f"{rel}: alignment names {kk}: {nn.strip()}, which does not exist")
        links.append(c)
    # tracking tables
    for dom, csvname in TABLES.items():
        rows = list(csv.DictReader((root / "tracking/confidence" / csvname).read_text().splitlines()))
        want = {(r["name"]): r for r in rows}
        have = {n: v for (k, n), v in its.items() if v[3] == dom}
        for n in sorted(set(have) - set(want)): f(f"tracking/confidence/{csvname}: no row for {n}")
        for n in sorted(set(want) - set(have)): f(f"tracking/confidence/{csvname}: row for {n}, which does not exist")
        for n in set(have) & set(want):
            p, st, cf, _ = have[n]; r = want[n]
            if (r["confidence"], r["lifecycle"]) != (cf, st): f(f"tracking/confidence/{csvname}: {n} is {r['confidence']}/{r['lifecycle']}, its file says {cf}/{st}")
            if r["details"] != p.name: f(f"tracking/confidence/{csvname}: {n} details {r['details']} != {p.name}")
    # signals
    sg = (root / "tracking/signals.md").read_text()
    sfiles = {p.name for p in (root / "tracking/signals").glob("*.md") if p.name != "README.md"}
    slisted = set(re.findall(r"\]\(\./signals/([^)]+\.md)\)", sg))
    for n in sorted(sfiles - slisted): f(f"tracking/signals.md: does not list {n}")
    for n in sorted(slisted - sfiles): f(f"tracking/signals.md: lists {n}, which does not exist")
    # introspections (an item has no Status: it is Recorded by existing) and forecasts
    for list_name, dname, kind in (("introspections", "introspections", "introspection"), ("forecasts", "forecasts", "forecast")):
        il, idir = root / f"tracking/{list_name}.md", root / f"tracking/{dname}"
        if il.exists() or idir.exists():
            ifiles = {p.name for p in idir.glob("*.md") if p.name != "README.md"} if idir.exists() else set()
            ilisted = set(re.findall(r"\]\(\./%s/([^)]+\.md)\)" % dname, il.read_text())) if il.exists() else set()
            for n in sorted(ifiles - ilisted): f(f"tracking/{list_name}.md: does not list {n}")
            for n in sorted(ilisted - ifiles): f(f"tracking/{list_name}.md: lists {n}, which does not exist")
    fdir = root / "tracking/forecasts"
    if fdir.exists():
        lc = root / "lifecycles/forecast-lifecycle.md"
        fstages = set(re.findall(r"(?m)^- (\w+)\s*$", lc.read_text().split("## Stage Flow")[0])) if lc.exists() else set()
        for p in sorted(fdir.glob("*.md")):
            if p.name == "README.md": continue
            text = p.read_text(); n = p.name
            m = re.search(r"(?m)^Status: (\w+)", text)
            if not m or m.group(1) not in fstages: f(f"tracking/forecasts/{n}: Status {m.group(1) if m else 'missing'} is not a stage of the forecast lifecycle")
            scored = bool(re.search(r"(?m)^\| \d{4}-\d\d-\d\d \|", text))
            if m and m.group(1) == "Tracked" and not scored: f(f"tracking/forecasts/{n}: Tracked, but its Scores table has no row")
            if m and m.group(1) == "Identified" and scored: f(f"tracking/forecasts/{n}: Identified, but its Scores table has a row")
            sg = re.search(r"(?m)^Signals:\s*\n((?:- .*\n)+)", text)
            names = re.findall(r"signals/([a-z0-9-]+)\.md", sg.group(1)) if sg else []
            if not names: f(f"tracking/forecasts/{n}: relates to no Signal")
            for sname in names:
                if not (root / "tracking/signals" / f"{sname}.md").exists(): f(f"tracking/forecasts/{n}: Signal {sname} does not exist")
    # skills tracking and frontmatter
    rows = {r["skill"]: r for r in csv.DictReader((root / "tracking/confidence/skills.csv").read_text().splitlines())}
    for n in sorted(set(skills) - set(rows)): f(f"tracking/confidence/skills.csv: no row for {n}")
    for n in sorted(set(rows) - set(skills)): f(f"tracking/confidence/skills.csv: row for {n}, which does not exist")
    for n in sorted(rows):
        if rows[n].get("source") != f".praxis/factory/skills/{n}": f(f"tracking/confidence/skills.csv: {n}: source is {rows[n].get('source')!r}, not '.praxis/factory/skills/{n}'")
        if rows[n].get("install", "") not in ("", f".claude/skills/{n}"): f(f"tracking/confidence/skills.csv: {n}: install is {rows[n].get('install')!r}, not empty or '.claude/skills/{n}'")
    for n in skills:
        m = re.match(r"---\nname: (.*)\ndescription: .*\n(?:confidence: (.*)\n)?(?:complexity: (.*)\n)?(?:implements:\n(?:  - .*\n)+)?---\n", skill_file[n].read_text())
        if not m: f(f"factory/skills/{n}/SKILL.md: frontmatter is not name, description, confidence, complexity, implements"); continue
        if m.group(1) != n: f(f"factory/skills/{n}/SKILL.md: name is {m.group(1)!r}")
        if n in rows and m.group(2) and m.group(2) != rows[n]["confidence"]: f(f"factory/skills/{n}/SKILL.md: confidence {m.group(2)} != tracking row {rows[n]['confidence']}")
        if not m.group(3): f(f"factory/skills/{n}/SKILL.md: no complexity in its frontmatter")
        elif n in rows and m.group(3) != rows[n]["complexity"]: f(f"factory/skills/{n}/SKILL.md: complexity {m.group(3)} != tracking row {rows[n]['complexity']}")
    for typ, col in (("scripts", "script"), ("agents", "agent"), ("habits", "habit"), ("hooks", "hook"), ("tools", "tool")):
        trows = list(csv.DictReader((root / f"tracking/confidence/{typ}.csv").read_text().splitlines()))
        rws = {r[col] for r in trows}
        for r in trows:
            if r.get("source") != f".praxis/factory/{typ}/{r[col]}": f(f"tracking/confidence/{typ}.csv: {r[col]}: source is {r.get('source')!r}, not '.praxis/factory/{typ}/{r[col]}'")
            if typ in ("scripts", "habits") and r.get("install"): f(f"tracking/confidence/{typ}.csv: {r[col]}: install is {r.get('install')!r}, but a {col} is not installed")
        have = {p.parent.name for p in (root / f"factory/{typ}").glob("*/README.md")}
        for n in sorted(have - rws): f(f"tracking/confidence/{typ}.csv: no row for {n}")
        for n in sorted(rws - have): f(f"tracking/confidence/{typ}.csv: row for {n}, which does not exist")
    return its, links, skills, findings


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args()
    its, links, skills, findings = check(Path(a.root).resolve())
    print(f"{len(its)} domain items and patterns, {len(skills)} skills; alignment links per item: min {min(links, default=0)}, max {max(links, default=0)}")
    for x in findings: print("FINDING", x)
    print(f"Findings: {len(findings)}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
