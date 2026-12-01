"""factory.py: create, touch, rename, remove and write evidence for a factory product, the same way every time.

Usage (run as `python3 -I`): factory.py [--root ROOT] [--dry-run] COMMAND ...
  create TYPE NAME --purpose TEXT --complexity LEVEL [--origin TEXT] [--description TEXT]
      Scaffold a new product (TYPE: skill, script, agent, habit, hook, tool) from its template: both timestamps from the clock, Status
      Unstable, Confidence Low, the sections of the template with the purpose and the origin written and "To be written." elsewhere (a skill
      also gets `references/README.md`, an agent a definition stub), then list it and track it through `add-item.py --register`.
      Refuses a name that exists, is listed or is tracked, and a complexity that is not a level of `factory/README.md`. A skill takes its
      frontmatter description from --description (default: the purpose).
  touch TYPE NAME
      Set the modified timestamp of a product's README (or a Pattern's file) to now. A skill has none, and says so.
  rename TYPE OLD NEW
      Move the product's files, its list entry and its table row (and a skill's frontmatter name, a README's title), then rewrite the
      name in every live text file outside `state/` and the history in `tracking/` (the confidence tables are rewritten). Refuses an
      installed skill or agent (uninstall it first), a registered hook or tool (unregister it first) and a NEW that exists.
  remove TYPE NAME [--force]
      Delete the product's files, its list entry and its table row. Refuses, writing nothing, while another live file names it (listed
      with file and line) unless --force; refuses an installed or registered product (uninstall or unregister it first).
  evidence TYPE NAME TEXT
      Append `YYYY-MM-DD TEXT` to the product's evidence: a script's, habit's, agent's, hook's or tool's README before its Conditions for
      Revision, a skill's Notes, a Pattern's Evidence Notes.
  install TYPE NAME | uninstall TYPE NAME   (TYPE: skill, agent)
      Move the files to where Claude Code finds them (`install.py`: `.claude/skills/NAME/`, `.claude/agents/NAME.md`), leave the symlink at the
      factory path, point a skill's list entry at the installed files, and write the `install` column of the row; `uninstall` reverses it.
      `promote.py` does the same when a move crosses an install threshold; this is for a product that is to be installed without one
      (an agent at creation).
  register TYPE NAME | unregister TYPE NAME   (TYPE: hook, tool)
      Merge the product's registration into the harness settings `.claude/settings.json` of the project, or take it out, and write the
      `install` column of its row (`.claude/settings.json`, or empty). The README holds a "## Registration" section with one fenced
      `json` block: a hook is {"event": "PreToolUse", "matcher": "Bash", "command": "..."} (merged under `hooks.<event>` as
      {"matcher": ..., "hooks": [{"type": "command", "command": ...}]}); a tool is {"server": {...}} (merged under `mcpServers.<NAME>`).
      Registering twice changes nothing; unregistering removes only the entry the product owns and leaves the rest of the file.
`--dry-run` prints what would change and writes nothing. It never commits and never runs git.
TYPE `pattern` is accepted by touch, rename, remove and evidence (a Pattern is created from JSON by `add-item.py`).
"""
import argparse
import csv
import datetime
import importlib.util
import io
import json
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS = ("Trivial", "Regex", "Mechanical", "Structural", "Qualitative")
TYPES = ("skill", "script", "agent", "habit", "hook", "tool", "pattern")
TEXT = (".md", ".py", ".csv", ".txt", ".json", ".sh", ".yaml")
DOCS = ("CLAUDE.md", "AGENTS.md", "README.md", "DESIGN.md", "TEMPLATES.md", "BRANCHES.md", "TODO.md")


class Refuse(Exception):
    pass


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


_MODULES = {}


def sib(script):
    if script not in _MODULES:  # one instance, so that an exception class is the same where it is raised and where it is caught
        _MODULES[script] = load(script.replace("-", "_"), HERE.parent / script / f"{script}.py")
    return _MODULES[script]


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def title(name):
    return " ".join(w.capitalize() for w in name.split("-"))


def where(root, ptype, name):
    """(the product's directory or Pattern file, the file that describes it, the list file, the table, the key column)."""
    if ptype == "pattern":
        f = root / "factory/patterns" / f"{name}.md"
        return f, f, root / "factory/patterns.md", root / "tracking/confidence/patterns.csv", "details"
    d = root / f"factory/{ptype}s" / name
    desc = d / ("SKILL.md" if ptype == "skill" else "README.md")
    return d, desc, root / f"factory/{ptype}s.md", root / f"tracking/confidence/{ptype}s.csv", ptype


def installed(root, ptype, name):
    """The install path of an installed skill or agent, or the settings file of a registered hook or tool, else None."""
    t = root / f"tracking/confidence/{ptype}s.csv"
    if ptype in ("skill", "agent", "hook", "tool") and t.is_file():
        for r in csv.DictReader(t.read_text().splitlines()):
            if r.get(ptype) == name and r.get("install"):
                return r["install"]
    return None


def headings(template):
    t = template.read_text()
    return re.findall(r"(?m)^## (.+)$", t.split("\n---\n", 1)[-1] if t.startswith("---") else t)


def readme(root, ptype, name, purpose, origin, cx):
    tpl = root / "templates" / ("habit-template.md" if ptype == "habit" else "factory-product-template.md")
    label = ptype.capitalize(); n = now()
    out = [f"# {label}: {title(name) if ptype == 'skill' else name}", "", f"{label} created: {n}", f"{label} modified: {n}", "", "Status: Unstable", "", "Confidence: Low", "", f"Complexity: {cx}"]
    for h in headings(tpl):
        out += ["", f"## {h}", ""]
        if h == "Purpose": out.append(purpose)
        elif h == "Origin": out.append(origin)
        elif h == "Domain Alignment": out += ["Reinforcing:", "- none known", "", "Ambiguous:", "- none known", "", "Contradictory:", "- none known"]
        elif h == "Files": out.append("- To be written.")
        else: out.append("To be written.")
    return "\n".join(out) + "\n"


def skill_md(root, name, purpose, origin, cx, desc):
    out = ["---", f"name: {name}", f"description: {desc}", "confidence: Low", f"complexity: {cx}", "---", "", f"# Skill: {title(name)}"]
    for h in headings(root / "templates/skill-template.md"):
        out += ["", f"## {h}", ""]
        if h == "Purpose": out.append(purpose)
        elif h == "Origin": out.append(origin)
        elif h == "Domain Alignment": out += ["Aligned", "- none known", "", "Unaligned", "- none known"]
        elif h == "Related Skills": out.append("- none")
        elif h == "Notes": out.append("None yet.")
        elif h == "Troubleshooting": out.append("None yet.")
        elif h == "Procedure": out.append("1. To be written.")  # a skill's Procedure is an ordered list
        else: out.append("To be written.")
    return "\n".join(out) + "\n"


def create(root, ptype, name, purpose, cx, origin, desc, dry):
    if ptype not in TYPES[:-1]: raise Refuse(f"create takes {', '.join(TYPES[:-1])} (a Pattern is created from JSON by add-item.py)")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name): raise Refuse(f"{name!r} is not a lower-case name with hyphens")
    if cx not in LEVELS: raise Refuse(f"complexity {cx!r} is not one of {', '.join(LEVELS)}")
    d, desc_file, lst, table, key = where(root, ptype, name)
    if d.exists() or d.is_symlink(): raise Refuse(f"{d.relative_to(root)} exists")
    files = {desc_file: skill_md(root, name, purpose, origin, cx, desc or purpose) if ptype == "skill" else readme(root, ptype, name, purpose, origin, cx)}
    if ptype == "skill": files[d / "references/README.md"] = f"# References: {name}\n\nNo supporting files.\n"
    if ptype == "agent": files[d / f"{name}.md"] = f"---\nname: {name}\ndescription: {purpose}\nmodel: haiku\n---\n\nTo be written.\n"
    add = sib("add-item")
    if re.search(rf"(?m)^[*-] \[{re.escape(name)}\]\(", lst.read_text()): raise Refuse(f"{lst.name} already lists {name}")
    if any(r and r[0] == name for r in list(csv.reader(table.read_text().splitlines()))[1:]): raise Refuse(f"{table.name} already has a row for {name}")
    if dry: return [f"would create {p.relative_to(root)}" for p in files] + [f"would list and track {name}"]
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
    add.register(root, ptype, name, False)
    return [f"created {p.relative_to(root)}" for p in files] + [f"listed in {lst.name} and tracked in {table.name} at Unstable and Low"]


def touch(root, ptype, name, dry):
    d, desc, *_ = where(root, ptype, name)
    if not desc.is_file(): raise Refuse(f"no {ptype} {name}")
    if ptype == "skill": return ["a skill has no modified timestamp"]
    text = desc.read_text(); rx = re.compile(rf"(?m)^({ptype.capitalize()} modified: ).*$")
    if not rx.search(text): raise Refuse(f"{desc.relative_to(root)} has no '{ptype.capitalize()} modified:' line")
    if not dry: desc.write_text(rx.sub(lambda m: m.group(1) + now(), text, count=1))
    return [("would set" if dry else "set") + f" the modified timestamp of {desc.relative_to(root)}"]


def live_files(root):
    ws = root.parent
    for base in (root, ws / ".claude/skills"):
        for d, ds, fs in os.walk(base, followlinks=False):
            ds[:] = [x for x in ds if x not in ("__pycache__", ".git")]
            rel = Path(d).relative_to(root) if base == root else None
            if rel is not None and rel.parts[:1] == ("state",): ds[:] = []; continue
            for f in fs:
                if f.endswith(TEXT): yield Path(d) / f
    for n in DOCS:
        if (ws / n).is_file(): yield ws / n


def mentions(root, name, skip):
    rx = re.compile(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])"); out = []
    for f in live_files(root):
        if any(f == s or s in f.parents for s in skip): continue
        rel = f.relative_to(root) if root in f.parents else None
        if rel is not None and rel.parts[:2] in (("tracking", "signals"), ("tracking", "forecasts"), ("tracking", "introspections")): continue
        for i, line in enumerate(f.read_text().split("\n"), 1):
            if rx.search(line): out.append((f, i, line.strip()[:100]))
    return out


def edit_table(table, key, name, new=None):
    rows = list(csv.reader(table.read_text().splitlines())); cols = rows[0]; k = cols.index(key); out = [cols]; hit = False
    for r in rows[1:]:
        if r and r[k] == name:
            hit = True
            if new is not None: out.append([c.replace(name, new) for c in r])
        else: out.append(r)
    if not hit: raise Refuse(f"{table.name} has no row for {name}")
    if new is not None: out = [out[0]] + sorted(out[1:], key=lambda r: r[0].lower()) if key != "details" else out
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(out); return buf.getvalue()


def edit_list(lst, name, new=None):
    lines = lst.read_text().split("\n"); out = []; hit = False
    rx = re.compile(r"^([*-] \[)" + re.escape(name) + r"(\]\()([^)]*)\)")
    for l in lines:
        m = rx.match(l)
        if m:
            hit = True
            if new is not None: out.append(rx.sub(lambda m: f"{m.group(1)}{new}{m.group(2)}{m.group(3).replace(name, new)})", l))
        else: out.append(l)
    if not hit: raise Refuse(f"{lst.name} does not list {name}")
    return "\n".join(out)


def remove(root, ptype, name, force, dry):
    d, desc, lst, table, key = where(root, ptype, name)
    if installed(root, ptype, name): raise Refuse(f"{name} is {'registered' if ptype in ('hook', 'tool') else 'installed'} ({installed(root, ptype, name)}): {'unregister it first with factory.py unregister' if ptype in ('hook', 'tool') else 'uninstall it first with install.py'}")
    if not d.exists() and not d.is_symlink(): raise Refuse(f"no {ptype} {name}")
    if ptype == "pattern": rowkey, lname = name + ".md", None
    else: rowkey = name
    refs = mentions(root, name, [d, lst])
    refs = [r for r in refs if r[0].name != table.name]
    if refs and not force:
        raise Refuse(f"{len(refs)} live line(s) still name {name}:\n" + "\n".join(f"  {r[0].relative_to(root.parent)}:{r[1]}: {r[2]}" for r in refs[:12]) + "\nfix them, or use --force")
    newcsv = edit_table(table, key, rowkey)
    if ptype == "pattern":
        t = re.search(r"(?m)^# Pattern: (.+)$", desc.read_text()); lname = t.group(1) if t else name
        newlist = edit_list(lst, lname)
    else: newlist = edit_list(lst, name)
    if dry: return [f"would delete {d.relative_to(root)}, its list entry and its table row"]
    shutil.rmtree(d) if d.is_dir() and not d.is_symlink() else d.unlink()
    lst.write_text(newlist); table.write_text(newcsv)
    return [f"deleted {d.relative_to(root)}, its entry in {lst.name} and its row in {table.name}"] + ([f"forced past {len(refs)} reference(s)"] if refs else [])


def rename(root, ptype, old, new, dry):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", new): raise Refuse(f"{new!r} is not a lower-case name with hyphens")
    d, desc, lst, table, key = where(root, ptype, old)
    nd, ndesc, *_ = where(root, ptype, new)
    if installed(root, ptype, old): raise Refuse(f"{old} is {'registered' if ptype in ('hook', 'tool') else 'installed'} ({installed(root, ptype, old)}): {'unregister it first with factory.py unregister' if ptype in ('hook', 'tool') else 'uninstall it first with install.py'}")
    if not d.exists(): raise Refuse(f"no {ptype} {old}")
    if nd.exists(): raise Refuse(f"{nd.relative_to(root)} exists")
    if ptype == "pattern": raise Refuse("a Pattern is renamed by hand: its heading, its details file and its Implementing Skills lists name it in several forms")
    csvtext = edit_table(table, key, old, new); listtext = edit_list(lst, old, new)
    refs = mentions(root, old, [d, lst, table])
    if dry: return [f"would move {d.relative_to(root)} to {nd.relative_to(root)}, rewrite its list entry and row, and rewrite {len(refs)} reference(s) in {len({r[0] for r in refs})} file(s)"]
    shutil.move(str(d), str(nd))
    nfile = nd / ("SKILL.md" if ptype == "skill" else "README.md")
    s = nfile.read_text()
    s = re.sub(r"(?m)^name: " + re.escape(old) + r"$", f"name: {new}", s)
    s = re.sub(r"(?m)^# (Skill|Script|Agent|Habit|Hook|Tool): .*$", lambda m: f"# {m.group(1)}: {title(new) if ptype == 'skill' else new}", s, count=1)
    nfile.write_text(s)
    if ptype == "agent" and (nd / f"{old}.md").exists(): (nd / f"{old}.md").rename(nd / f"{new}.md")
    lst.write_text(listtext); table.write_text(csvtext)
    rx = re.compile(r"(?<![\w-])" + re.escape(old) + r"(?![\w-])"); files = set()
    for f, _, _ in refs:
        if f in files: continue
        files.add(f); f.write_text(rx.sub(new, f.read_text()))
    return [f"moved {d.relative_to(root)} to {nd.relative_to(root)}, rewrote its list entry and row, and {len(files)} file(s) that named it"]


def evidence(root, ptype, name, text, dry):
    d, desc, *_ = where(root, ptype, name)
    if not desc.is_file(): raise Refuse(f"no {ptype} {name}")
    line = f"{datetime.date.today().isoformat()} {text}"; s = desc.read_text()
    if ptype == "skill": head = "## Notes"
    elif ptype == "pattern": head = "## Evidence Notes"
    else: head = "## Conditions for Revision"
    m = re.search(rf"(?m)^{re.escape(head)}\s*$", s)
    if not m: raise Refuse(f"{desc.relative_to(root)} has no '{head}' section")
    if head in ("## Notes", "## Evidence Notes"):
        nxt = re.search(r"(?m)^## ", s[m.end():]); end = m.end() + nxt.start() if nxt else len(s)
        body = s[m.end():end].strip("\n")
        body = "" if body.strip() in ("None yet.", "none", "None.") else body + "\n\n"
        new = s[:m.end()] + "\n\n" + body + line + "\n" + ("\n" + s[end:] if nxt else "")
    else:
        new = s[:m.start()] + line + "\n\n" + s[m.start():]
    if not dry: desc.write_text(new)
    return [("would add" if dry else "added") + f" an evidence line to {desc.relative_to(root)}"]


SETTINGS = ".claude/settings.json"


def registration(desc):
    m = re.search(r"(?ms)^## Registration\s*\n.*?```json\n(.*?)```", desc.read_text())
    if not m: raise Refuse(f"{desc.name} has no '## Registration' section with a json block")
    try: return json.loads(m.group(1))
    except ValueError as e: raise Refuse(f"the registration json of {desc.parent.name} does not parse: {e}")


def register(root, ptype, name, undo, dry):
    if ptype not in ("hook", "tool"): raise Refuse("only a hook or a tool is registered with the harness (a skill or an agent is installed by install.py)")
    d, desc, lst, table, key = where(root, ptype, name)
    if not desc.is_file(): raise Refuse(f"no {ptype} {name}")
    reg = registration(desc); sf = root.parent / SETTINGS
    try: cfg = json.loads(sf.read_text()) if sf.is_file() else {}
    except ValueError as e: raise Refuse(f"{SETTINGS} does not parse: {e}")
    if ptype == "hook":
        for k in ("event", "command"):
            if not reg.get(k): raise Refuse(f"a hook's registration needs '{k}'")
        entries = cfg.setdefault("hooks", {}).setdefault(reg["event"], [])
        mine = lambda e: any(h.get("command") == reg["command"] for h in e.get("hooks", []))
        new = {"hooks": [{"type": "command", "command": reg["command"]}]}
        if reg.get("matcher"): new = {"matcher": reg["matcher"], **new}
        if undo: entries[:] = [e for e in entries if not mine(e)]
        elif not any(mine(e) for e in entries): entries.append(new)
        if not entries: del cfg["hooks"][reg["event"]]
        if not cfg["hooks"]: del cfg["hooks"]
    else:
        if not isinstance(reg.get("server"), dict): raise Refuse("a tool's registration needs a 'server' object")
        servers = cfg.setdefault("mcpServers", {})
        if undo: servers.pop(name, None)
        else: servers[name] = reg["server"]
        if not servers: del cfg["mcpServers"]
    rows = list(csv.reader(table.read_text().splitlines())); cols = rows[0]; k = cols.index(key); ic = cols.index("install")
    for r in rows[1:]:
        if r and r[k] == name: r[ic] = "" if undo else SETTINGS; break
    else: raise Refuse(f"{table.name} has no row for {name}")
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(rows)
    if dry: return [("would unregister " if undo else "would register ") + f"{name} in {SETTINGS}"]
    if cfg: sf.parent.mkdir(parents=True, exist_ok=True); sf.write_text(json.dumps(cfg, indent=2) + "\n")
    elif sf.is_file(): sf.unlink()
    table.write_text(buf.getvalue())
    return [("unregistered " if undo else "registered ") + f"{name} in {SETTINGS}; install is {'empty' if undo else SETTINGS} in {table.name}"]


def set_install(root, ptype, name, value):
    d, desc, lst, table, key = where(root, ptype, name)
    rows = list(csv.reader(table.read_text().splitlines())); cols = rows[0]; k = cols.index(key); ic = cols.index("install")
    for r in rows[1:]:
        if r and r[k] == name: r[ic] = value; break
    else: raise Refuse(f"{table.name} has no row for {name}")
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(rows); table.write_text(buf.getvalue())


def do_install(root, ptype, name, undo, dry):
    if ptype not in ("skill", "agent"): raise Refuse("only a skill or an agent is installed (a hook or tool is registered)")
    inst = sib("install"); ws = root.parent
    if dry: return [("would uninstall " if undo else "would install ") + f"{ptype} {name}"]
    try:
        out = (inst.uninstall if undo else inst.install)(root, ws, name)
    except inst.Refuse as e:
        raise Refuse(str(e))
    set_install(root, ptype, name, "" if undo else inst.install_of(root, ws, ptype, name))
    return out + [f"install is {'empty' if undo else inst.install_of(root, ws, ptype, name)} in {ptype}s.csv"]


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(HERE.parents[2])); ap.add_argument("--dry-run", action="store_true")
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("create"); c.add_argument("type", choices=TYPES[:-1]); c.add_argument("name"); c.add_argument("--purpose", required=True)
    c.add_argument("--complexity", required=True); c.add_argument("--origin", default="The Plan that created it."); c.add_argument("--description")
    t = sp.add_parser("touch"); t.add_argument("type", choices=TYPES); t.add_argument("name")
    r = sp.add_parser("rename"); r.add_argument("type", choices=TYPES); r.add_argument("old"); r.add_argument("new")
    m = sp.add_parser("remove"); m.add_argument("type", choices=TYPES); m.add_argument("name"); m.add_argument("--force", action="store_true")
    for c in ("install", "uninstall"):
        g = sp.add_parser(c); g.add_argument("type", choices=("skill", "agent")); g.add_argument("name")
    for c in ("register", "unregister"):
        g = sp.add_parser(c); g.add_argument("type", choices=("hook", "tool")); g.add_argument("name")
    e = sp.add_parser("evidence"); e.add_argument("type", choices=TYPES); e.add_argument("name"); e.add_argument("text")
    a = ap.parse_args(argv); root = Path(a.root).resolve()
    try:
        if a.cmd == "create": out = create(root, a.type, a.name, a.purpose, a.complexity, a.origin, a.description, a.dry_run)
        elif a.cmd == "touch": out = touch(root, a.type, a.name, a.dry_run)
        elif a.cmd == "rename": out = rename(root, a.type, a.old, a.new, a.dry_run)
        elif a.cmd in ("install", "uninstall"): out = do_install(root, a.type, a.name, a.cmd == "uninstall", a.dry_run)
        elif a.cmd in ("register", "unregister"): out = register(root, a.type, a.name, a.cmd == "unregister", a.dry_run)
        elif a.cmd == "remove": out = remove(root, a.type, a.name, a.force, a.dry_run)
        else: out = evidence(root, a.type, a.name, a.text, a.dry_run)
    except (Refuse, sib("add-item").Refuse) as ex:
        print(f"refused: {ex}", file=sys.stderr); return 1
    print("\n".join(out)); return 0


if __name__ == "__main__":
    sys.exit(main())
