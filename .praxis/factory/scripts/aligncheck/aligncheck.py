"""aligncheck.py: build the Domain Alignment graph of domain items, Patterns, and factory products, and report what is
inconsistent in it, without judgement.

Usage (run as `python3 -I`): aligncheck.py [--root ROOT] [--candidates]
Nodes: domain items (`domains/<domain>/*.md`), Patterns, product READMEs (agents, hooks, scripts, tools), and skills.
Edges: each `- Kind: Name` (a trailing ` (reason)` is dropped) under Reinforcing / Ambiguous / Contradictory (skills:
Aligned / Unaligned); a `- Summary: ...` line is a prose summary in place of links and is listed as a candidate.
Findings (counted): a reference to no existing item; a reference to an item in Questioned, Abandoned, Challenged, or
Debunked; a Contradictory reference the other item does not return; a confidence outside its stage's range (assertion:
Proposed and Questioned Low or Medium, Asserted High or Complete; evidence-based: Hypothesized Low or Medium).
Candidates (with --candidates; not counted, for the epistemic skill to judge): one-way Reinforcing or Ambiguous pairs
between domain items; domain items nothing names; Asserted items no factory product names; products and skills with no
alignment; every Ambiguous and Contradictory pair; and pairs of items in different domains whose names share two or
more content words. Prints `file: message` lines, counts, and `Findings: N`; exit 1 if any.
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

CATS = ("Reinforcing", "Ambiguous", "Contradictory", "Aligned", "Unaligned")
DEAD = {"Questioned", "Abandoned", "Challenged", "Debunked"}
RANGE = {"Proposed": {"Low", "Medium"}, "Questioned": {"Low", "Medium"}, "Asserted": {"High", "Complete"},
         "Hypothesized": {"Low", "Medium"}}
STOP = set("a an the and or of in to is are be by for with from on at as it its not no only when where each every a's".split())


def parse(f, root):
    text = f.read_text()
    m = re.search(r"(?m)^# ([\w ]+?): (.+?)\s*$", text)
    if not m:
        return None
    kind, name = m.group(1), m.group(2)
    st = re.search(r"(?m)^Status: (\w+)", text); cf = re.search(r"(?m)^Confidence: (\w+)", text)
    sec = re.search(r"(?ms)^## Domain Alignment\s*\n(.*?)(?=^## |\Z)", text)
    refs = []
    cat = None
    for ln in (sec.group(1).splitlines() if sec else []):
        h = re.match(r"^(%s):?\s*$" % "|".join(CATS), ln.strip())
        if h:
            cat = h.group(1); continue
        r = re.match(r"^\s*[-*]\s+([\w ]+?):\s+(.+?)\s*$", ln)
        if r and cat and not r.group(2).lower().startswith("none"):
            if r.group(1) == "Summary":
                refs.append(("Summary", "Summary"))  # a prose summary in place of links
                continue
            refs.append((cat, f"{r.group(1)}: {re.sub(r'\s+\(.*$', '', r.group(2))}"))
    return {"key": f"{kind}: {name}", "kind": kind, "name": name, "file": str(install_module().layout_path(root, f)),
            "status": st.group(1) if st else None, "conf": cf.group(1) if cf else None, "refs": refs,
            "domain": f.parent.name if "domains" in f.parts else None,
            "product": "domains" not in f.parts}


def nodes(root):
    fs = [p for p in (root / "domains").glob("*/*.md") if p.name != "README.md"]
    fs += [p for p in (root / "factory/patterns").glob("*.md") if p.name != "README.md"]
    for t in ("agents", "hooks", "scripts", "tools"):
        fs += sorted((root / "factory" / t).glob("*/README.md"))
    fs += sorted(install_module().skill_files(root).values())
    out = {}
    for f in sorted(fs):
        n = parse(f, root)
        if n and f.name == "SKILL.md":
            n["key"] = f"Skill: {f.parent.name}"
        if n:
            out[n["key"]] = n
    return out


def words(name):
    return {w for w in re.findall(r"[a-z]+", name.lower()) if w not in STOP and len(w) > 2}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--candidates", action="store_true")
    a = ap.parse_args(); root = Path(a.root).resolve(); g = nodes(root); out = []; cand = []
    named_by = {k: set() for k in g}
    for k, n in g.items():
        for cat, ref in n["refs"]:
            if cat == "Summary":
                cand.append(f"summary in place of links: {k}"); continue
            if ref not in g:
                out.append(f"{n['file']}: {cat} '{ref}' names no existing item"); continue
            named_by[ref].add(k)
            if g[ref]["status"] in DEAD:
                out.append(f"{n['file']}: {cat} '{ref}' is {g[ref]['status']}")
            if ref == k:
                out.append(f"{n['file']}: names itself under {cat}")
            back = {c for c, r in g[ref]["refs"] if r == k}
            if cat == "Contradictory" and "Contradictory" not in back:
                out.append(f"{n['file']}: Contradictory '{ref}' does not name it back as Contradictory")
            elif cat in ("Reinforcing", "Ambiguous") and not n["product"] and not g[ref]["product"] and not back:
                cand.append(f"one-way {cat}: {k} -> {ref}")
            if cat in ("Ambiguous", "Contradictory"):
                cand.append(f"{cat}: {k} <-> {ref}")
        if n["status"] in RANGE and n["conf"] and n["conf"] not in RANGE[n["status"]]:
            out.append(f"{n['file']}: {n['status']} at {n['conf']} (the lifecycle gives {sorted(RANGE[n['status']])})")
    for k, n in g.items():
        if not n["product"] and not named_by[k]:
            cand.append(f"named by nothing: {k}")
        if n["status"] == "Asserted" and not any(g[x]["product"] for x in named_by[k]):
            cand.append(f"Asserted, named by no factory product: {k}")
        if n["product"] and not n["refs"]:
            cand.append(f"no alignment: {k}")
    items = [n for n in g.values() if not n["product"]]
    for i, x in enumerate(items):
        for y in items[i + 1:]:
            if x["domain"] != y["domain"] and len(words(x["name"]) & words(y["name"])) >= 2:
                cand.append(f"overlapping names: {x['key']} ~ {y['key']} ({', '.join(sorted(words(x['name']) & words(y['name'])))})")
    for m in out:
        print(m)
    kinds = {}
    for c in cand:
        kinds[c.split(":")[0]] = kinds.get(c.split(":")[0], 0) + 1
    if a.candidates:
        for c in cand:
            print(f"candidate {c}")
    print(f"{len(g)} nodes; candidates: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    print(f"Findings: {len(out)}")
    sys.exit(1 if out else 0)


if __name__ == "__main__":
    main()
