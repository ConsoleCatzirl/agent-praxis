"""lifecyclecheck.py: check that each lifecycle is a valid state machine whose prose agrees with its Stage Flow, without judgement.

Usage (run as `python3 -I`): lifecyclecheck.py [--root ROOT] [--graph]
For each `.praxis/lifecycles/*-lifecycle.md` (the confidence lifecycle uses Levels and the flow lifecycle phases; both are skipped):
- template: `## Stages`, `## Stage Flow` and `## Stage N: Name` headings at the levels the lifecycle template gives
  (`templates/state-lifecycle-template.md`, `templates/confidence-lifecycle-template.md`), stage numbers consecutive;
- the Stages list equals the stage headings;
- every stage is reachable from New and can reach Cleared (New and Cleared are implicit);
- the wording is that of the lifecycle's family (`templates/state-lifecycle-template.md`, `templates/domain-lifecycle-template.md`):
  a state lifecycle (task, plan, prediction, outcome, analysis, signal, forecast, introspection) has `### Entry Skills` and
  `### Exit Skills` by source and target stage, a domain lifecycle (assertion, evidenced, factory) has `### Entry Paths` and
  `### Exit Paths` as grammars between confidence levels and stages;
- the sources named under Entry and the targets named under Exit are exactly the Stage Flow's edges into and out of the stage
  (in a domain lifecycle a target equal to the stage itself is a confidence move within the stage and is allowed), and in a
  state lifecycle the skills of an edge are the same under the source's Exit and the target's Entry;
- every backticked skill name under Entry and Exit Skills is a directory of `factory/skills/` (or installed).
With --graph it prints each lifecycle's edges. Prints `file: message` lines and `Findings: N`; exit 1 if any.
"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path


def install_module():
    """install/install.py, which knows where every skill is (factory/skills/, or the project's .claude/skills/ once installed)."""
    spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parent.parent / "install/install.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def flow_edges(text):
    m = re.search(r"(?ms)^#+ Stage Flow\s*\n.*?```\n(.*?)```", text)
    edges = set()
    for ln in (m.group(1).splitlines() if m else []):
        if "->" not in ln:
            continue
        left, right = ln.split("->", 1)
        for a in re.findall(r"[A-Z]\w+", left):
            for b in re.findall(r"[A-Z]\w+", right):
                edges.add((a, b))
    return edges, bool(m)


def sections(text):
    """[(level, number, name, body)] for each `Stage N: Name` heading."""
    out = []
    parts = list(re.finditer(r"(?m)^(#+) Stage (\d+): (\w+)\s*$", text))
    for i, m in enumerate(parts):
        end = parts[i + 1].start() if i + 1 < len(parts) else len(text)
        out.append((len(m.group(1)), int(m.group(2)), m.group(3), text[m.end():end]))
    return out


def subsection(body, title):
    """The text under `### title` up to the next heading, or None."""
    m = re.search(r"(?ms)^### %s\s*\n(.*?)(?=^#|\Z)" % title, body)
    return m.group(1) if m else None


def skill_blocks(text):
    """({label: [skills]}, labels in order) of an Entry Skills or Exit Skills section: `Stage`: then `- `skill`` lines."""
    out, cur = {}, None
    for ln in text.splitlines():
        lm = re.match(r"^`?([A-Z]\w+)`?\\?:\s*$", ln)
        if lm:
            cur = lm.group(1); out.setdefault(cur, []); continue
        sm = re.match(r"^- `(praxis-[a-z-]+)`", ln)
        if sm and cur:
            out[cur].append(sm.group(1))
    return out


def grammar(text):
    """[(left words, right words)] of the `X -> Y` lines in the fenced block of an Entry Paths or Exit Paths section."""
    m = re.search(r"(?ms)```\n(.*?)```", text)
    out = []
    for ln in (m.group(1).splitlines() if m else []):
        if "->" in ln:
            l, r = ln.split("->", 1)
            out.append((re.findall(r"[A-Z]\w+", l), re.findall(r"[A-Z]\w+", r)))
    return out


LEVELS = {"None", "Low", "Medium", "High", "Complete", "Any"}
DOMAIN = {"assertion", "evidenced", "factory"}


def check(root, f, skills, graph=False):
    text = f.read_text(); out = []
    edges, has_flow = flow_edges(text)
    if not has_flow:
        return [f"no Stage Flow block"]
    for h, want in (("Stages", 2), ("Stage Flow", 2)):
        m = re.search(r"(?m)^(#+) %s\s*$" % h, text)
        if m and len(m.group(1)) != want:
            out.append(f"heading '{h}' is level {len(m.group(1))}, the template gives {want}")
    secs = sections(text)
    lv = {s[0] for s in secs}
    if lv and lv != {2}:
        out.append(f"stage headings are level {sorted(lv)}, the template gives 2")
    nums = [s[1] for s in secs]
    if nums and nums != list(range(nums[0], nums[0] + len(nums))):
        out.append(f"stage numbers are not consecutive: {nums}")
    sm = re.search(r"(?ms)^#+ Stages\s*\n(.*?)(?=^#)", text)
    listed = set(re.findall(r"(?m)^- (\w+)\s*$", sm.group(1))) if sm else set()
    named = {s[2] for s in secs}
    for s in sorted(listed - named):
        out.append(f"'{s}' is in the Stages list but has no Stage section")
    for s in sorted(named - listed):
        out.append(f"'{s}' has a Stage section but is not in the Stages list")
    nodes = {a for a, _ in edges} | {b for _, b in edges}
    succ = {n: {b for a, b in edges if a == n} for n in nodes}
    seen, todo = set(), ["New"]
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n); todo += list(succ.get(n, ()))
    for n in sorted((nodes | named) - seen - {"New"}):
        out.append(f"'{n}' is not reachable from New")
    back, todo = set(), ["Cleared"]
    while todo:
        n = todo.pop()
        if n in back:
            continue
        back.add(n); todo += [a for a, b in edges if b == n]
    for n in sorted((nodes | named) - back - {"New"}):
        out.append(f"'{n}' cannot reach Cleared")
    family = "domain" if f.name.split("-")[0] in DOMAIN else "state"
    bodies = {name: body for _, _, name, body in secs}
    for _, num, name, body in secs:
        given = succ.get(name, set()); into = {a for a, b in edges if b == name}
        ent, ext = subsection(body, "Entry Skills" if family == "state" else "Entry Paths"), subsection(body, "Exit Skills" if family == "state" else "Exit Paths")
        other = ("Entry Paths", "Exit Paths", "Entry Levels", "Exit Levels") if family == "state" else ("Entry Skills", "Exit Skills", "Entry Levels", "Exit Levels")
        if any(subsection(body, t) is not None or ("**%s:**" % t) in body for t in other):
            out.append(f"Stage {num} {name}: the wording is not that of the {family} family ({'Entry Skills and Exit Skills' if family == 'state' else 'Entry Paths and Exit Paths'})")
        if ent is None or ext is None:
            out.append(f"Stage {num} {name}: no {'Entry Skills' if family == 'state' else 'Entry Paths'} or no {'Exit Skills' if family == 'state' else 'Exit Paths'} section")
            continue
        if family == "state":
            entry, exit_ = skill_blocks(ent), skill_blocks(ext)
            for t in sorted(set(exit_) - given):
                out.append(f"Stage {num} {name}: Exit Skills name '{t}', which is not a target of the Stage Flow (it gives {sorted(given) or 'none'})")
            for t in sorted(given - set(exit_)):
                out.append(f"Stage {num} {name}: the Stage Flow gives '{t}' but the Exit Skills do not name it")
            for s_ in sorted(set(entry) - into):
                out.append(f"Stage {num} {name}: Entry Skills name '{s_}', which is not a source in the Stage Flow")
            for s_ in sorted(into - set(entry)):
                out.append(f"Stage {num} {name}: the Stage Flow gives an edge from '{s_}' but the Entry Skills do not name it")
            for s_ in sorted(set(entry) & into - {"New"}):
                src = skill_blocks(subsection(bodies.get(s_, ""), "Exit Skills") or "") if s_ in bodies else {}
                if name in src and set(src[name]) != set(entry[s_]):
                    out.append(f"Stage {num} {name}: the skills of the edge {s_} -> {name} differ: Entry {sorted(entry[s_])}, Exit of {s_} {sorted(src[name])}")
            for sk in sorted(({x for v in entry.values() for x in v} | {x for v in exit_.values() for x in v}) - skills):
                out.append(f"Stage {num} {name}: skill `{sk}` does not exist")
        else:
            srcs = {w for l, r in grammar(ent) for w in l} - LEVELS
            tgts = {w for l, r in grammar(ext) for w in r} - LEVELS
            for t in sorted(tgts - given - {name}):
                out.append(f"Stage {num} {name}: Exit Path to '{t}' is not in the Stage Flow (it gives {sorted(given) or 'none'})")
            for t in sorted(given - tgts):
                out.append(f"Stage {num} {name}: the Stage Flow gives '{t}' but the Exit Paths do not name it")
            for s_ in sorted(srcs - {name}):
                if (s_, name) not in edges:
                    out.append(f"Stage {num} {name}: Entry Path from '{s_}' is not in the Stage Flow")
            for s_ in sorted(into - srcs - {name}):
                out.append(f"Stage {num} {name}: the Stage Flow gives an edge from '{s_}' but the Entry Paths do not name it")
    if graph:
        print(f"{f.name}: " + ", ".join(f"{a}->{b}" for a, b in sorted(edges)))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--graph", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve(); bad = 0
    skills = set(install_module().skill_files(root))
    for f in sorted((root / "lifecycles").glob("*-lifecycle.md")):
        if f.name in ("confidence-lifecycle.md", "flow-lifecycle.md"):
            continue
        for msg in check(root, f, skills, a.graph):
            print(f"lifecycles/{f.name}: {msg}"); bad += 1
    print(f"Findings: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
