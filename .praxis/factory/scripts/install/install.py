"""install.py: install a skill or an agent by moving it from `.praxis/factory/` to where Claude Code finds it, record it in
`factory/installs.yaml`, and check installs.

Usage (run as `python3 -I`; ROOT defaults to the .praxis that holds this script, WORKSPACE to the directory that holds ROOT):
  install.py [--root ROOT] [--workspace WORKSPACE] [check]      (the default)
  install.py [--root ROOT] [--workspace WORKSPACE] install NAME | uninstall NAME
An installed skill's files live in `WORKSPACE/.claude/skills/NAME/`, an installed agent's file at `WORKSPACE/.claude/agents/NAME.md`
(its README stays in `factory/agents/NAME/`). `install` moves the files there and leaves nothing behind in `factory/`, no symlink;
`uninstall` moves them back. Both write `ROOT/factory/installs.yaml` (below), and neither writes the tracking row: `promote.py` does.
`install` replaces an installed copy with the same content and refuses one that differs. A product that is still a symlink from the
old process (`factory/skills/NAME` -> `.claude/skills/NAME`) is adopted: the symlink is removed, the files stay where they are, and
the product is recorded. Agents install from Low, a standing exception of the owner's.
`installs.yaml` is a `skills:` map and an `agents:` map, each `name: path` with the path relative to the workspace, sorted; it is
read and written here by hand (no PyYAML: this runs as `python3 -I` and a template branch cannot count on it).
`skill_files(root)` is every skill's SKILL.md, in `factory/skills/` or installed, and `layout_path(root, f)` names an installed skill's
file as `factory/skills/<name>/...`, for the scripts that read all skills.
`installed_path(root, ws, kind, name)` is where a product's files are now: its install location if `installs.yaml` records it, else
its place in `factory/`; other scripts use it instead of reading `installs.yaml` themselves.
`check` prints one line per finding and `Findings: N`, against the install lifecycle (`lifecycles/install-lifecycle.md`), the
`installed` column of `tracking/confidence/{skills,agents}.csv`, and `installs.yaml`:
- an `installs.yaml` entry whose path is missing, or that is also still in `factory/`; an installed directory or file in `.claude/`
  that `installs.yaml` does not record;
- a symlink left from the old process (to adopt with `install NAME`);
- an `installed` value that disagrees with `installs.yaml`, or that is not Installed or Uninstalled;
- a product the thresholds say to move: Uninstalled at High or above (a `praxis-flow-*` skill at Medium or above, an agent at Low
  or above) and not Retired; Installed at None or Retired;
- each product that is Installed and Unstable: a priority for improving its confidence.
Exit 1 on a finding or a refusal. It never commits.
"""
import argparse
import csv
import filecmp
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS = ["None", "Low", "Medium", "High", "Complete"]
KINDS = {"skill": "skills", "agent": "agents"}
HEADER = "# What is installed, and where (path relative to the workspace). Written by factory/scripts/install/install.py.\n"


class Refuse(Exception):
    pass


def rows(root):
    return {r["skill"]: r for r in csv.DictReader((root / "tracking/confidence/skills.csv").read_text().splitlines())}


def agent_rows(root):
    path = root / "tracking/confidence/agents.csv"
    return {r["agent"]: r for r in csv.DictReader(path.read_text().splitlines())} if path.is_file() else {}


def threshold(name, kind="skill"):
    if kind == "agent":
        return "Low"
    return "Medium" if name.startswith("praxis-flow-") else "High"


def should_be_installed(name, row, installed, kind="skill"):
    """The install lifecycle: install at the threshold, uninstall at None or Retired, otherwise keep the current state."""
    cf, st = LEVELS.index(row["confidence"]), row["lifecycle"]
    if st == "Retired" or cf == 0:
        return False
    if cf >= LEVELS.index(threshold(name, kind)):
        return True
    return installed


def load_installs(root):
    """installs.yaml as {"skills": {name: path}, "agents": {name: path}}; a missing file is empty."""
    out, sect, path = {"skills": {}, "agents": {}}, None, root / "factory/installs.yaml"
    for n, line in enumerate(path.read_text().splitlines() if path.is_file() else [], 1):
        text = line.split("#", 1)[0].rstrip()
        if not text.strip():
            continue
        if not line.startswith(" ") and text.endswith(":") and text[:-1] in out:
            sect = text[:-1]
        elif line.startswith(" ") and sect and ": " in text:
            key, val = text.strip().split(": ", 1); out[sect][key] = val.strip()
        else:
            raise Refuse(f"{path}:{n}: not a `skills:` or `agents:` section or a `name: path` entry: {line!r}")
    return out


def save_installs(root, data):
    text = HEADER + "".join(f"{s}:\n" + "".join(f"  {k}: {v}\n" for k, v in sorted(data[s].items())) for s in ("skills", "agents"))
    (root / "factory/installs.yaml").write_text(text)


def is_agent(root, name):
    return not (root / "factory/skills" / name).exists() and (root / "factory/agents" / name).is_dir()


def where(root, ws, kind, name):
    """(its place in factory/, its install location): a skill is a directory, an agent its one definition file."""
    if kind == "agent":
        return root / "factory/agents" / name / f"{name}.md", ws / ".claude/agents" / f"{name}.md"
    return root / "factory/skills" / name, ws / ".claude/skills" / name


def installed_path(root, ws, kind, name):
    inst = load_installs(root)[KINDS[kind]].get(name)
    return ws / inst if inst else where(root, ws, kind, name)[0]


def skill_files(root, ws=None):
    """{name: SKILL.md} of every skill: those in factory/skills/ and the installed ones in WORKSPACE/.claude/skills/, once each."""
    ws = ws or root.parent; out = {}
    for base in (root / "factory/skills", ws / ".claude/skills"):
        for f in sorted(base.glob("*/SKILL.md")):
            out[f.parent.name] = f
    return out


def layout_path(root, f):
    """A file's path as the layout names it: inside ROOT as it is, an installed skill's file as `factory/skills/<name>/...`."""
    f = Path(f)
    return f.relative_to(root) if root in f.parents else Path("factory/skills") / f.relative_to(root.parent / ".claude/skills")


def same(a, b):
    if a.is_file() or b.is_file():
        return a.is_file() and b.is_file() and filecmp.cmp(a, b, shallow=False)
    fa = sorted(p.relative_to(a) for p in a.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    fb = sorted(p.relative_to(b) for p in b.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return fa == fb and all(filecmp.cmp(a / r, b / r, shallow=False) for r in fa)


def remove(p):
    shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()


def install(root, ws, name):
    kind = "agent" if is_agent(root, name) else "skill"
    src, dst = where(root, ws, kind, name)
    data = load_installs(root); sect = data[KINDS[kind]]
    ok = (dst / "SKILL.md").is_file() if kind == "skill" else dst.is_file()
    if src.is_symlink():  # the old process: adopt it, the files are already at the install location
        if Path(os.path.realpath(src)) != Path(os.path.realpath(dst)) or not ok:
            raise Refuse(f"{src} is a symlink, but not to an installed {name} at {dst}")
        src.unlink(); sect[name] = str(dst.relative_to(ws)); save_installs(root, data)
        return [f"installed {kind} {name}: adopted the old symlink {src.relative_to(root)}; files stay at {dst}"]
    if name in sect:
        raise Refuse(f"{name} is already installed ({sect[name]})")
    if not (src / "SKILL.md" if kind == "skill" else src).is_file():
        raise Refuse(f"no {kind} {name} in {src.parent}")
    if dst.is_symlink():
        dst.unlink()
    elif dst.exists():
        if not same(src, dst):
            raise Refuse(f"{dst} exists and differs from {src}; compare them and keep the right one first")
        remove(dst)  # an earlier installed copy with the same content
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    sect[name] = str(dst.relative_to(ws)); save_installs(root, data)
    return [f"installed {kind} {name}: moved to {dst}"]


def uninstall(root, ws, name):
    data = load_installs(root)
    kind = "agent" if name in data["agents"] and name not in data["skills"] else "skill"
    src, dst = where(root, ws, kind, name); sect = data[KINDS[kind]]
    if name not in sect:
        raise Refuse(f"{name} is not installed (it is not in factory/installs.yaml)")
    if not (dst.is_file() if kind == "agent" else dst.is_dir()):
        raise Refuse(f"{name}: its installed files {dst} are missing")
    if src.is_symlink():
        src.unlink()
    elif src.exists():
        raise Refuse(f"{name} is in both {src} and {dst}; compare them and remove the wrong one first")
    src.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(dst), str(src))
    del sect[name]; save_installs(root, data)
    return [f"uninstalled {kind} {name}: moved back to {src.relative_to(root)}"]


def check_kind(root, ws, kind, data, r):
    """The findings for the skills or the agents."""
    out, sect, base, inst = [], data[KINDS[kind]], (root / "factory" / KINDS[kind]), ws / ".claude" / KINDS[kind]
    csvname, legacy = f"{KINDS[kind]}.csv", set()
    for name, path in sorted(sect.items()):
        if not (ws / path).exists():
            out.append(f"installs.yaml: {name} is at {path}, which does not exist")
        if where(root, ws, kind, name)[0].exists() and not where(root, ws, kind, name)[0].is_symlink():
            out.append(f"installs.yaml: {name} is also in {where(root, ws, kind, name)[0].relative_to(root)}: remove the wrong copy")
    # an installed product has left factory/, so the products are the tracking rows and what is still in factory/
    names = set(r) | {p.name for p in (base.iterdir() if base.is_dir() else []) if p.is_dir() or p.is_symlink()}
    for name in sorted(names):
        src = where(root, ws, kind, name)[0]
        if src.is_symlink():
            legacy.add(name)
            out.append(f"{src.relative_to(root)}: a symlink from the old process: run install.py install {name} to adopt it")
        row = r.get(name)
        if not row:
            continue
        is_inst = name in sect or name in legacy
        val = row.get("installed", "")
        if val not in ("Installed", "Uninstalled"):
            out.append(f"{csvname}: {name}: installed is {val!r}, not Installed or Uninstalled"); continue
        if (val == "Installed") != is_inst:
            out.append(f"{csvname}: {name} is {val}, but installs.yaml {'lists' if name in sect else 'does not list'} it")
        want = should_be_installed(name, row, val == "Installed", kind)
        if want and val == "Uninstalled":
            out.append(f"{csvname}: {name} is at {row['confidence']}, at or above its install threshold ({threshold(name, kind)}): install it")
        if not want and val == "Installed":
            out.append(f"{csvname}: {name} is {row['lifecycle']} at {row['confidence']}: uninstall it")
        if val == "Installed" and row["lifecycle"] == "Unstable":
            out.append(f"{csvname}: {name} is Installed and Unstable: a priority for improving its confidence")
    for f in sorted(inst.iterdir()) if inst.is_dir() else []:
        name = f.stem if kind == "agent" else f.name
        if (kind == "agent") == f.is_file() and name not in sect and name not in legacy:
            out.append(f".claude/{KINDS[kind]}/{f.name}: installed, but factory/installs.yaml does not list it")
    return out


def check(root, ws):
    data = load_installs(root)
    return check_kind(root, ws, "skill", data, rows(root)) + check_kind(root, ws, "agent", data, agent_rows(root))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE.parents[2])); ap.add_argument("--workspace")
    ap.add_argument("cmd", nargs="?", default="check", choices=["check", "install", "uninstall"]); ap.add_argument("name", nargs="?")
    a = ap.parse_args(); root = Path(a.root).resolve(); ws = Path(a.workspace).resolve() if a.workspace else root.parent
    try:
        if a.cmd == "check":
            out = check(root, ws)
            for f in out:
                print(f)
            print(f"Findings: {len(out)}"); sys.exit(1 if out else 0)
        if not a.name:
            ap.error(f"{a.cmd} needs a NAME")
        for line in (install if a.cmd == "install" else uninstall)(root, ws, a.name):
            print(line)
    except Refuse as e:
        print(f"refused: {e}", file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
