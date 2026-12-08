#!/usr/bin/env python3
"""codecheck.py [--root ROOT] [--max-function-lines N] [--min-duplicate-lines N] [PATH ...]

Check the Python files of the factory scripts, without judgement, for the code review (`praxis-review-code`). Run as
`python3 -I`. With no PATH it reads every `*.py` under `ROOT/factory/scripts/` (ROOT defaults to the `.praxis` directory the
script is in; `__pycache__` is skipped); with PATH it reads those files only. It prints each finding as

    path:line: kind: message

with `path` relative to ROOT, then `Files: N`, `Counts:` (every kind, zeros included), and `Findings: N`. It reads only, and
exits 0 whether or not it finds anything: it is a review aid, not a gate, and `checks.py` does not run it.

Kinds:
- syntax: the file does not compile (its other checks are skipped);
- unused-import: an imported name that no name in the file uses (`__future__` imports and `__all__` are respected);
- unused-name: a name assigned once with `name = value` in a function and never read in it or in a function inside it
  (names starting with `_`, tuple unpacking, and loop targets are left out);
- bare-except: `except:` with no exception type;
- mutable-default: a default argument that is a list, dict, or set (a literal, a comprehension, or a call of `list`, `dict`, `set`);
- long-function: a function longer than `--max-function-lines` (default 60), counting its first to its last line;
- no-test: a script directory under `ROOT/factory/scripts/` that holds Python files and no `test_*.py` (full scan only);
- readme-option: an option `--name` that the directory's README gives as its own (after the directory's script name inside a
  backticked span, or beginning a backticked span that opens a list item) and no Python file of the directory writes as a quoted
  string (full scan only; an option of git or of another script, or one named in prose, is not the directory's and is left out);
- duplicate-block: a run of at least `--min-duplicate-lines` (default 6) consecutive lines, comments and blank lines left out,
  written the same in two files, reported once at its first file and line with the other (a run shorter than 80 characters in all
  is too small to count).
"""
import argparse
import ast
import re
import sys
from collections import defaultdict
from pathlib import Path

KINDS = ("syntax", "unused-import", "unused-name", "bare-except", "mutable-default", "long-function", "no-test",
         "readme-option", "duplicate-block")
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
MUTABLE_CALLS = {"list", "dict", "set"}
MIN_BLOCK_CHARS = 80
OPTION = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")
SPAN = re.compile(r"`([^`\n]+)`")
LIST_ITEM = re.compile(r"\s*[-*] ")


def display(root, path):
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def python_files(root):
    base = root / "factory" / "scripts"
    return sorted(p for p in base.rglob("*.py") if "__pycache__" not in p.parts) if base.is_dir() else []


def unused_imports(tree):
    exported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            exported |= {e.value for e in getattr(node.value, "elts", []) if isinstance(e, ast.Constant) and isinstance(e.value, str)}
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | exported
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [(a.asname or a.name.split(".")[0]) for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module != "__future__":
            names = [(a.asname or a.name) for a in node.names if a.name != "*"]
        else:
            continue
        for name in names:
            if name not in used:
                out.append((node.lineno, f"`{name}` is imported and never used"))
    return out


def own_nodes(fn):
    """The nodes of a function's own scope: those inside it, not inside a nested function, class, or lambda."""
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, SCOPES):
            stack.extend(ast.iter_child_nodes(node))


def unused_names(tree):
    out = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        declared = {n for node in ast.walk(fn) if isinstance(node, (ast.Global, ast.Nonlocal)) for n in node.names}
        loaded = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        for node in own_nodes(fn):
            target = None
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                target = node.targets[0]
            elif isinstance(node, ast.AnnAssign) and node.value is not None and isinstance(node.target, ast.Name):
                target = node.target
            if target and target.id not in loaded and target.id not in declared and not target.id.startswith("_"):
                out.append((node.lineno, f"`{target.id}` is assigned in `{fn.name}` and never read"))
    return out


def mutable(default):
    if isinstance(default, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)):
        return True
    return isinstance(default, ast.Call) and isinstance(default.func, ast.Name) and default.func.id in MUTABLE_CALLS


def tree_findings(tree, max_lines):
    out = [(n.lineno, "bare-except", "`except:` names no exception type") for n in ast.walk(tree)
           if isinstance(n, ast.ExceptHandler) and n.type is None]
    out += [(ln, "unused-import", m) for ln, m in unused_imports(tree)]
    out += [(ln, "unused-name", m) for ln, m in unused_names(tree)]
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            args = node.args
            for d in [*args.defaults, *[k for k in args.kw_defaults if k is not None]]:
                if mutable(d):
                    out.append((d.lineno, "mutable-default", "a default argument is a mutable value, shared between calls"))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            length = (node.end_lineno or node.lineno) - node.lineno + 1
            if length > max_lines:
                out.append((node.lineno, "long-function", f"`{node.name}` is {length} lines (bound {max_lines})"))
    return out


def own_options(line, names):
    """The options a README line gives as its directory's own: those after one of the directory's script names inside a backticked span
    (`name.py [--opt]`), and an option that begins a backticked span opening a list item (- `--opt TEXT`: ...). An option of git, of
    another script, or named in prose is not the directory's."""
    found, item = [], LIST_ITEM.match(line)
    for m in SPAN.finditer(line):
        span = m.group(1)
        at = [x.start() for n in names for x in re.finditer(r"(?<![\w-])" + re.escape(n), span)]
        if at:
            found += OPTION.findall(span[min(at):])
        elif item and m.start() == item.end() and span.startswith("--"):
            found += OPTION.findall(span)
    return found


def directory_findings(root, files):
    """no-test and readme-option, for each script directory of a full scan."""
    out = []
    base = root / "factory" / "scripts"
    if not base.is_dir():
        return out
    for d in sorted(p for p in base.iterdir() if p.is_dir() and p.name != "__pycache__"):
        py = [p for p in files if d in p.parents]
        if not py:
            continue
        if not any(p.name.startswith("test_") for p in py):
            out.append((display(root, d), 1, "no-test", "the directory has Python files and no `test_*.py`"))
        readme = d / "README.md"
        if readme.is_file():
            code = "\n".join(p.read_text(errors="replace") for p in py if not p.name.startswith("test_"))
            names, seen = [p.name for p in py if not p.name.startswith("test_")], set()
            for no, line in enumerate(readme.read_text(errors="replace").splitlines(), 1):
                for opt in own_options(line, names):
                    if opt in seen or opt == "--help":
                        continue
                    seen.add(opt)
                    if f'"{opt}"' not in code and f"'{opt}'" not in code:
                        out.append((display(root, readme), no, "readme-option", f"the README names `{opt}` and no Python file of the directory defines it"))
    return out


def duplicate_findings(root, texts, n):
    """Runs of at least n identical significant lines in two files, merged into maximal blocks, reported once."""
    lines = {}
    windows = defaultdict(list)
    for path, text in texts.items():
        sig = [(no, ln.strip()) for no, ln in enumerate(text.splitlines(), 1) if ln.strip() and not ln.strip().startswith("#")]
        lines[path] = sig
        for i in range(len(sig) - n + 1):
            chunk = tuple(s for _, s in sig[i:i + n])
            if sum(len(s) for s in chunk) >= MIN_BLOCK_CHARS:
                windows[chunk].append((path, i))
    pairs = defaultdict(set)
    for places in windows.values():
        for a in range(len(places)):
            for b in range(a + 1, len(places)):
                (fa, ia), (fb, ib) = sorted((places[a], places[b]))
                if fa != fb:
                    pairs[(fa, fb)].add((ia, ib))
    out = []
    for (fa, fb), found in sorted(pairs.items()):
        for ia, ib in sorted(found):
            if (ia - 1, ib - 1) in found:
                continue  # not the start of a block
            k = 0
            while (ia + k + 1, ib + k + 1) in found:
                k += 1
            size = n + k
            out.append((display(root, fa), lines[fa][ia][0], "duplicate-block",
                        f"{size} lines also in {display(root, fb)}:{lines[fb][ib][0]}"))
    return out


def main(argv):
    ap = argparse.ArgumentParser(description="Check the Python files of the factory scripts, without judgement.")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--max-function-lines", type=int, default=60)
    ap.add_argument("--min-duplicate-lines", type=int, default=6)
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    files = [Path(p).resolve() for p in a.paths] if a.paths else python_files(root)
    findings, texts = [], {}
    for path in files:
        text = path.read_text(errors="replace")
        texts[path] = text
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as e:
            findings.append((display(root, path), e.lineno or 1, "syntax", f"does not compile: {e.msg}"))
            continue
        findings += [(display(root, path), ln, kind, msg) for ln, kind, msg in tree_findings(tree, a.max_function_lines)]
    if not a.paths:
        findings += directory_findings(root, files)
    findings += duplicate_findings(root, {p: t for p, t in texts.items()}, a.min_duplicate_lines)
    findings.sort(key=lambda f: (f[0], f[1], f[2]))
    for path, line, kind, msg in findings:
        print(f"{path}:{line}: {kind}: {msg}")
    counts = {k: sum(1 for f in findings if f[2] == k) for k in KINDS}
    print(f"Files: {len(files)}")
    print("Counts: " + ", ".join(f"{k} {counts[k]}" for k in KINDS))
    print(f"Findings: {len(findings)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
