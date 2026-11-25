"""lifecyclecheck.py: check that each lifecycle is a valid state machine whose prose agrees with its Stage Flow, without judgement.

Usage (run as `python3 -I`): lifecyclecheck.py [--root ROOT] [--graph]
For each `.praxis/lifecycles/*-lifecycle.md` (the confidence lifecycle uses Levels, and is skipped):
- template: `## Stages`, `## Stage Flow` and `## Stage N: Name` headings at the levels the lifecycle template gives
  (`templates/state-lifecycle-template.md`, `templates/confidence-lifecycle-template.md`), stage numbers consecutive;
- the Stages list equals the stage headings;
- every stage is reachable from New and can reach Cleared (New and Cleared are implicit);
- each stage's labelled Exit Paths name only targets the Stage Flow gives from it (a label equal to the stage itself is a
  confidence move within the stage and is allowed), and every Stage Flow target is named when the exits are labelled;
- each source named in a stage's Entry Paths (`Level: [ Source | ... ]`) has an edge to the stage in the Stage Flow, and
  every Stage Flow edge into the stage is named there;
- every backticked skill name in Entry and Exit Paths is a directory of `factory/skills/`.
With --graph it prints each lifecycle's edges. Prints `file: message` lines and `Findings: N`; exit 1 if any.
"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path


def install_module():
    """install/install.py, which knows where every skill is (factory/skills/, or the workspace's .claude/skills/ once installed)."""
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


def block(body, label):
    m = re.search(r"(?ms)^\*\*%s:?\*\*:?\s*\n(.*?)(?=^\*\*|^#|\Z)" % label, body)
    return m.group(1) if m else None


def exits(body):
    """(labelled targets, skills) of a stage's Exit Paths."""
    b = block(body, "Exit Paths?")
    if b is None:
        return None, set()
    labels = set(re.findall(r"(?m)^[*-]?\s*([A-Z]\w+)\\?:", b))
    return labels, set(re.findall(r"`(praxis-[a-z-]+)`", b))


def entries(body):
    b = block(body, "Entry Paths?")
    if b is None:
        return set(), set()
    srcs = set()
    for ln in b.splitlines():
        m = re.match(r"^[*-]?\s*[A-Z]\w+\\?:\s*(.*)$", ln)
        if m:
            sources = m.group(1)
            while re.search(r"\([^()]*\)", sources):  # a note in parentheses names no stage
                sources = re.sub(r"\([^()]*\)", "", sources)
            srcs |= set(re.findall(r"[A-Z]\w+", sources))
    return srcs, set(re.findall(r"`(praxis-[a-z-]+)`", b))


LEVELS = {"None", "Low", "Medium", "High", "Complete", "Any"}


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
    for _, num, name, body in secs:
        labels, xs = exits(body)
        srcs, es = entries(body)
        given = succ.get(name, set())
        if labels is not None and labels:
            for t in sorted(labels - given - {name} - LEVELS):
                out.append(f"Stage {num} {name}: Exit Path to '{t}' is not in the Stage Flow (it gives {sorted(given) or 'none'})")
            for t in sorted(given - labels):
                out.append(f"Stage {num} {name}: the Stage Flow gives '{t}' but the Exit Paths do not name it")
        elif labels is not None and len(given) > 1:
            out.append(f"Stage {num} {name}: unlabelled Exit Paths, but the Stage Flow gives {sorted(given)}")
        for s in sorted(srcs - LEVELS - {name}):
            if (s, name) not in edges:
                out.append(f"Stage {num} {name}: Entry Path from '{s}' is not in the Stage Flow")
        if srcs - LEVELS:
            for s in sorted({a for a, b in edges if b == name} - srcs - {name}):
                out.append(f"Stage {num} {name}: the Stage Flow gives an edge from '{s}' but the Entry Paths do not name it")
        for sk in sorted((xs | es) - skills):
            out.append(f"Stage {num} {name}: skill `{sk}` does not exist")
    if graph:
        print(f"{f.name}: " + ", ".join(f"{a}->{b}" for a, b in sorted(edges)))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--graph", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve(); bad = 0
    skills = set(install_module().skill_files(root))
    for f in sorted((root / "lifecycles").glob("*-lifecycle.md")):
        if f.name == "confidence-lifecycle.md":
            continue
        for msg in check(root, f, skills, a.graph):
            print(f"lifecycles/{f.name}: {msg}"); bad += 1
    print(f"Findings: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
