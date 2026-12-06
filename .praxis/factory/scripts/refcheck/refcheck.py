"""refcheck.py: check that backticked paths and `praxis-*` skill names name things that exist, and that the skill links
in `.claude/skills/` are sound, without judgement.

Usage (run as `python3 -I`): refcheck.py [--root ROOT] [--memory DIR | --no-memory] [--records]
Scans `.praxis/**/*.md` (not `state/`, not `.git/`, not this directory), the `CLAUDE.md` of the project and of each project
repository (a directory of the project that holds its own `.git`), `.claude/agents/*.md`, and the auto-memory directory
(default `~/.claude/projects/<outer path with / as ->/memory`).
- A backticked token with a `/` (or a bare `*.md` name in `.praxis/`) and no spaces, placeholders or globs is a path; it
  must exist relative to the file, the `.praxis/` root, or the outer root (`~` is expanded). In files outside `.praxis/` a path is
  checked only when its first part exists beside the file or at the project root (so module-relative names in the architecture notes are left
  alone).
- A backticked `praxis-<name>`, or one inside a `/skills/<name>/` path, must be a skill: a directory of `.praxis/factory/skills/`, or an
  installed skill (`.claude/skills/<name>/`, with the install path in its row of `.praxis/tracking/confidence/skills.csv`).
- Tokens with a `:` (git revisions, URLs), a single `/word` (slash commands), a method name of the Model Context Protocol
  (`tools/call`), and `.../` prefixes (any match under the root) are handled as such; a path may also be relative to `factory/` or `factory/scripts/`.
- Matches in the `## Origin` and `## Evidence Notes` sections are records of what was true then: counted apart and listed
  only with --records.
- `.claude/skills/`: each installed `praxis-*` skill is a directory (not a symlink) whose row in `.praxis/tracking/confidence/skills.csv`
  has its install path (its factory path is then a symlink to it); each skill that an installed skill or a CLAUDE.md file names (backticked or not) but that is
  not installed is listed; a mention by its path (`.praxis/factory/skills/<name>/...`) is how an uninstalled skill is named, and is
  not counted. An installed skill's or agent's files are read like the rest of `.praxis/` (they are not in it, but they are its files).
Prints `file:line: message` lines and `Findings: N`; exit 1 if any.
"""
import argparse
import importlib.util
import os
import re
import sys
from pathlib import Path

#: A template or Claude branch name of the Praxis project, written in backticks like a path; skipped when it
#: does not resolve.
BRANCH = re.compile(r"^(feature|bugfix|release)/[\w.-]+$")
#: A method name of the Model Context Protocol (JSON-RPC), written in backticks like a path (`tools/call`): it names a request,
#: not a file. Only the methods the protocol defines are skipped, so a look-alike path is still checked.
MCP = re.compile(r"^(tools/(list|call)|resources/(list|read|subscribe|unsubscribe|templates/list)|prompts/(list|get)"
                 r"|completion/complete|logging/setLevel|sampling/createMessage|roots/list|elicitation/create)$")
#: The harness settings files: they exist in a workspace only once a hook or tool is registered or the owner makes them.
HARNESS = re.compile(r"^\.claude/settings(\.local)?\.json$")
PLACEHOLDER = re.compile(r"[\s$<>{}\[\]*|:]|^-|^/[a-z-]+$|^(origin|upstream)/")
SKILL = re.compile(r"`(praxis-[a-z]+(?:-[a-z]+)*)`|/skills/(praxis-[a-z]+(?:-[a-z]+)*)/")
BARE = re.compile(r"(?<![\w./-])(praxis-[a-z]+(?:-[a-z]+)*)(?![\w-])")  # a name inside a path is a path, not a bare name
RECORD_HEADS = {"Origin", "Evidence Notes"}
#: The harness settings files: they exist in a project only once a hook or tool is registered or the owner makes them.
HARNESS = re.compile(r"^\.claude/settings(\.local)?\.json$")
PLACEHOLDER = re.compile(r"[\s$<>{}\[\]*|:]|^-|^/[a-z-]+$|^(origin|upstream)/")
SKILL = re.compile(r"`(praxis-[a-z]+(?:-[a-z]+)*)`|/skills/(praxis-[a-z]+(?:-[a-z]+)*)/")
BARE = re.compile(r"(?<![\w./-])(praxis-[a-z]+(?:-[a-z]+)*)(?![\w-])")  # a name inside a path is a path, not a bare name
RECORD_HEADS = {"Origin", "Evidence Notes"}


def load_install():
    spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parent.parent / "install/install.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def files(root, outer, memory):
    here = Path(__file__).resolve().parent  # its own README names example defects
    out = [p for p in sorted(root.rglob("*.md")) if ".git" not in p.parts and "state" not in p.relative_to(root).parts and here not in p.parents]
    out += sorted((outer / ".claude/skills").rglob("*.md")) if (outer / ".claude/skills").is_dir() else []  # installed skills
    for d in [outer] + [p for p in sorted(outer.iterdir()) if p.is_dir() and p.name != ".praxis" and (p / ".git").exists()]:
        if (d / "CLAUDE.md").is_file():
            out.append(d / "CLAUDE.md")
    out += sorted((outer / ".claude/agents").glob("*.md")) if (outer / ".claude/agents").is_dir() else []
    if memory and memory.is_dir():
        out += sorted(memory.glob("*.md"))
    return out


def in_praxis(f, root, outer):
    """A file of `.praxis/`, or of an installed skill or agent (the project's `.claude/skills/` and `.claude/agents/`, where the
    install process moves them): they are factory products, so their paths are checked like those of `.praxis/`."""
    return root in f.parents or outer / ".claude/skills" in f.parents or outer / ".claude/agents" in f.parents


def resolve(tok, f, root, outer):
    t = os.path.expanduser(tok)
    if t.startswith("/"):
        return Path(t).exists()
    inside = in_praxis(f, root, outer)
    first = t.split("/")[0]
    if not inside and not (f.parent / first).exists() and not (outer / first).exists():
        return True  # module-relative or out of scope
    t = t.rstrip("/")
    if t.startswith(".../"):  # an elided prefix: the rest must exist somewhere under the root
        return any(root.rglob(t[4:]))
    bases = [f.parent, root, outer, root / "factory", root / "factory/scripts"]
    if any((b / t).exists() for b in bases):
        return True
    if inside and "/" not in t:
        return any(root.rglob(t)) or (outer / t).exists()
    return False


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--memory"); ap.add_argument("--no-memory", action="store_true"); ap.add_argument("--records", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve(); outer = root.parent
    memory = None if a.no_memory else Path(a.memory) if a.memory else Path.home() / ".claude/projects" / str(outer).replace("/", "-") / "memory"
    skills = {p.parent.name for p in (root / "factory/skills").glob("*/SKILL.md")}
    skills |= {p.parent.name for p in (outer / ".claude/skills").glob("*/SKILL.md")}  # installed: they have left factory/
    bad = records = 0
    for f in files(root, outer, memory):
        head = None; fence = False
        rel = f.relative_to(outer) if outer in f.parents else f
        for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            if line.startswith("```"):
                fence = not fence
            m = re.match(r"^## (.+?)\s*$", line)
            if m:
                head = m.group(1)
            msgs = []
            for tok in re.findall(r"`([^`\n]+)`", line):
                is_path = ("/" in tok or (in_praxis(f, root, outer) and tok.endswith(".md"))) and not PLACEHOLDER.search(tok)
                if is_path and not BRANCH.match(tok) and not HARNESS.match(tok) and not MCP.match(tok) and not resolve(tok, f, root, outer):
                    msgs.append(f"path `{tok}` does not exist")
            for sk in {x or y for x, y in SKILL.findall(line)}:
                if sk not in skills:
                    msgs.append(f"skill `{sk}` does not exist")
            for msg in dict.fromkeys(msgs):
                if head in RECORD_HEADS:
                    records += 1
                    if a.records:
                        print(f"{rel}:{i}: (record) {msg}")
                else:
                    print(f"{rel}:{i}: {msg}"); bad += 1
    links = outer / ".claude/skills"
    installed = load_install().load_installs(root)["skills"]; linked = set()
    if links.is_dir():
        for p in sorted(links.iterdir()):
            if p.is_symlink():  # an installed skill's files are here, not a link to them
                print(f".claude/skills/{p.name}: a symlink; an installed skill's files live here (install/install.py)"); bad += 1
            elif p.is_dir() and p.name.startswith("praxis-"):
                if p.name not in skills or not (p / "SKILL.md").is_file():
                    print(f".claude/skills/{p.name}: no SKILL.md in it"); bad += 1; continue
                if p.name not in installed:
                    print(f".claude/skills/{p.name}: installed, but its row in .praxis/tracking/confidence/skills.csv has no install"); bad += 1
                linked.add(p.name)
    callers = [links / n / "SKILL.md" for n in sorted(linked)] + [root / "CLAUDE.md", outer / "CLAUDE.md"]
    called = {}
    for c in callers:
        if c.is_file():
            text = re.sub(r"factory/skills/praxis-[\w-]+", "", c.read_text())  # an uninstalled skill may be named by its path (project CLAUDE.md)
            for sk in set(BARE.findall(text)):  # bare mentions count here: only existing skill names are kept
                if sk in skills and sk not in linked:
                    called.setdefault(sk, set()).add(c.parent.name if c.name == "SKILL.md" else str(c.relative_to(outer)))
    for sk in sorted(called):
        print(f".claude/skills: `{sk}` is named by {', '.join(sorted(called[sk]))} but not installed"); bad += 1
    print(f"Records (not counted): {records}")
    print(f"Findings: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
