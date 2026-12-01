"""install.py: install a skill or an agent by moving its files from `.praxis/factory/` to where Claude Code finds them, leaving a symlink at
its factory path, and check installs against the confidence tables.

Usage (run as `python3 -I`; ROOT defaults to the .praxis that holds this script, PROJECT to the directory that holds ROOT):
  install.py [--root ROOT] [--project PROJECT] [check]      (the default)
  install.py [--root ROOT] [--project PROJECT] install NAME | uninstall NAME
An installed skill's files live in `PROJECT/.claude/skills/NAME/`, an installed agent's file at `PROJECT/.claude/agents/NAME.md`
(its README stays in `factory/agents/NAME/`). The product's own path in `factory/` (`factory/skills/NAME`, `factory/agents/NAME/NAME.md`)
is then a relative symlink to the files, so every path of `factory/` still resolves. `install` moves the files
and makes the symlink and points the skill's entry in `factory/skills.md` at the installed files (a viewer does not follow the symlink);
`uninstall` removes the symlink, moves them back and points the entry at `skills/NAME/SKILL.md` again. Neither writes the tracking row: `promote.py` writes its
`install` column (`.claude/skills/NAME`, `.claude/agents/NAME.md`, or empty), and the `source` column is the product's own path in
`factory/` whether it is installed or not.
`install` replaces an installed copy with the same content and refuses one that differs.
Agents install from Low: the Agent tool calls only installed agents.
`skill_files(root)` is every skill's SKILL.md, in `factory/skills/` or installed, and `layout_path(root, f)` names an installed skill's
file as `factory/skills/<name>/...`, for the scripts that read all skills.
`load_installs(root)` is {"skills": {name: path}, "agents": {name: path}} from the `install` columns of the tables, paths relative to the
project; `installed_path(root, ws, kind, name)` is where a product's files are now: its install location if its row has one, else its
place in `factory/`; other scripts use them instead of reading the tables themselves.
`check` prints one line per finding and `Findings: N`, against the factory lifecycle's install thresholds and the `source` and `install`
columns of `tracking/confidence/{skills,agents}.csv` (`tracking/confidence.md`, "Source and Install"):
- a `source` that is not the product's own path in `factory/`; an `install` that is neither empty nor the product's install location;
- an `install` set for a product whose factory path is not a symlink to its install location, or whose installed files are missing, or
  that is also still a real copy in `factory/`; a symlink at a factory path whose row has no `install`;
- a directory or file in `.claude/skills/` or `.claude/agents/` whose row has no `install`;
- a product the thresholds say to move: not installed at High or above (a `praxis-flow-*` skill at Medium or above, an agent at Low or
  above) and not Retired; installed at None or Retired;
- each product that is installed and Unstable: a priority for improving its confidence.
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


class Refuse(Exception):
    pass


def rows(root, kind="skill"):
    path = root / "tracking/confidence" / f"{KINDS[kind]}.csv"
    return {r[kind]: r for r in csv.DictReader(path.read_text().splitlines())} if path.is_file() else {}


def threshold(name, kind="skill"):
    if kind == "agent":
        return "Low"
    return "Medium" if name.startswith("praxis-flow-") else "High"


def should_be_installed(name, row, installed, kind="skill"):
    """The install thresholds: install at the threshold, uninstall at None or Retired, otherwise keep the current state."""
    cf, st = LEVELS.index(row["confidence"]), row["lifecycle"]
    if st == "Retired" or cf == 0:
        return False
    if cf >= LEVELS.index(threshold(name, kind)):
        return True
    return installed


def where(root, ws, kind, name):
    """(its place in factory/, its install location): a skill is a directory, an agent its one definition file."""
    if kind == "agent":
        return root / "factory/agents" / name / f"{name}.md", ws / ".claude/agents" / f"{name}.md"
    return root / "factory/skills" / name, ws / ".claude/skills" / name


def source_of(root, ws, kind, name):
    """The `source` column's value: the product's own path in factory/, relative to the project."""
    return str(where(root, ws, kind, name)[0].parent.relative_to(ws) if kind == "agent" else where(root, ws, kind, name)[0].relative_to(ws))


def install_of(root, ws, kind, name):
    """The `install` column's value when the product is installed."""
    return str(where(root, ws, kind, name)[1].relative_to(ws))


def load_installs(root):
    """{"skills": {name: path}, "agents": {name: path}} from the `install` columns of the tables (paths relative to the project)."""
    return {KINDS[k]: {n: r["install"] for n, r in rows(root, k).items() if r.get("install")} for k in KINDS}


def installed_path(root, ws, kind, name):
    inst = load_installs(root)[KINDS[kind]].get(name)
    return ws / inst if inst else where(root, ws, kind, name)[0]


def skill_files(root, ws=None):
    """{name: SKILL.md} of every skill: those in factory/skills/ and the installed ones in PROJECT/.claude/skills/, once each."""
    ws = ws or root.parent; out = {}
    for base in (root / "factory/skills", ws / ".claude/skills"):
        for f in sorted(base.glob("*/SKILL.md")):
            out[f.parent.name] = f  # the installed file comes last, and is the one that counts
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


def link(src, dst):
    """A relative symlink at SRC to DST."""
    src.symlink_to(os.path.relpath(dst, src.parent))


def relist(root, kind, name, installed):
    """A skill's entry in factory/skills.md points at the files where they are: `skills/NAME/SKILL.md` while the skill is in factory/, and its install
    path while it is installed, since a viewer does not follow the symlink that stands at the factory path."""
    lst = root / "factory/skills.md"
    if kind != "skill" or not lst.is_file():
        return
    here, there = f"](skills/{name}/SKILL.md)", f"]({os.path.relpath(root.parent / '.claude/skills' / name / 'SKILL.md', root / 'factory')})"
    text = lst.read_text()
    old, new = (here, there) if installed else (there, here)
    if old in text:
        lst.write_text(text.replace(old, new))


def kind_of(root, name, installing):
    if installing:
        if (root / "factory/skills" / name).exists() or (root / "factory/skills" / name).is_symlink():
            return "skill"
        return "agent" if (root / "factory/agents" / name).is_dir() else "skill"
    return "agent" if (root / "factory/agents" / name / f"{name}.md").is_symlink() and not (root / "factory/skills" / name).is_symlink() else "skill"


def install(root, ws, name):
    kind = kind_of(root, name, True)
    src, dst = where(root, ws, kind, name)
    if src.is_symlink():
        raise Refuse(f"{name} is already installed: {src.relative_to(ws)} is a symlink to {os.readlink(src)}")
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
    link(src, dst)
    relist(root, kind, name, True)
    return [f"installed {kind} {name}: moved to {dst}, and {src.relative_to(ws)} is a symlink to it"]


def uninstall(root, ws, name):
    kind = kind_of(root, name, False)
    src, dst = where(root, ws, kind, name)
    if not src.is_symlink():
        raise Refuse(f"{name} is not installed ({src.relative_to(ws)} is not a symlink)")
    if Path(os.path.realpath(src)) != Path(os.path.realpath(dst)) or not (dst.is_file() if kind == "agent" else dst.is_dir()):
        raise Refuse(f"{src.relative_to(ws)} is a symlink, but not to an installed {name} at {dst}")
    src.unlink()
    src.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(dst), str(src))
    relist(root, kind, name, False)
    return [f"uninstalled {kind} {name}: moved back to {src.relative_to(ws)}"]


def check_kind(root, ws, kind, r):
    """The findings for the skills or the agents."""
    out, csvname = [], f"{KINDS[kind]}.csv"
    inst_dir = ws / ".claude" / KINDS[kind]
    for name, row in sorted(r.items()):
        src, dst = where(root, ws, kind, name)
        want_src, want_inst = source_of(root, ws, kind, name), install_of(root, ws, kind, name)
        if row.get("source") != want_src:
            out.append(f"{csvname}: {name}: source is {row.get('source')!r}, not {want_src!r}")
        inst = row.get("install", "")
        if inst not in ("", want_inst):
            out.append(f"{csvname}: {name}: install is {inst!r}, not empty or {want_inst!r}"); continue
        if inst:
            if not src.is_symlink():
                out.append(f"{csvname}: {name} has install {inst}, but {src.relative_to(ws)} is "
                           + ("also a real copy: remove the wrong one" if src.exists() else "missing: it should be a symlink to it"))
            elif Path(os.path.realpath(src)) != Path(os.path.realpath(dst)):
                out.append(f"{src.relative_to(ws)} is a symlink, but not to {inst}")
            if not (dst.is_file() if kind == "agent" else (dst / "SKILL.md").is_file()):
                out.append(f"{csvname}: {name} has install {inst}, which does not exist")
        elif src.is_symlink():
            out.append(f"{src.relative_to(ws)} is a symlink, but {csvname} has no install for {name}")
        want = should_be_installed(name, row, bool(inst), kind)
        if want and not inst:
            out.append(f"{csvname}: {name} is at {row['confidence']}, at or above its install threshold ({threshold(name, kind)}): install it")
        if not want and inst:
            out.append(f"{csvname}: {name} is {row['lifecycle']} at {row['confidence']}: uninstall it")
        if inst and row["lifecycle"] == "Unstable":
            out.append(f"{csvname}: {name} is Installed and Unstable: a priority for improving its confidence")
    for f in sorted(inst_dir.iterdir()) if inst_dir.is_dir() else []:
        name = f.stem if kind == "agent" else f.name
        if (kind == "agent") == f.is_file() and not r.get(name, {}).get("install"):
            out.append(f".claude/{KINDS[kind]}/{f.name}: installed, but its row in tracking/confidence/{csvname} has no install")
    return out


def check(root, ws):
    return check_kind(root, ws, "skill", rows(root, "skill")) + check_kind(root, ws, "agent", rows(root, "agent"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE.parents[2])); ap.add_argument("--project")
    ap.add_argument("cmd", nargs="?", default="check", choices=["check", "install", "uninstall"]); ap.add_argument("name", nargs="?")
    a = ap.parse_args(); root = Path(a.root).resolve(); ws = Path(a.project).resolve() if a.project else root.parent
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
