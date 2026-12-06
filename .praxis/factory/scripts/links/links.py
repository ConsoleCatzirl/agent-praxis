"""links.py [--root ROOT] [<md>...]: every relative link and #anchor resolves (GitHub-style anchors).
Every target resolves from the directory of the file that holds it, as a GitHub or Gitea viewer resolves it, and no path goes through a
symlink (a viewer shows the symlink, not the directory behind it).
With no file names it reads every Markdown file of the project ROOT (default: the one this script is in): `.praxis/` (not `.git`,
and not the state items of the run, `.praxis/state/{tasks,plans,predictions,outcomes,analyses,learnings}/`, which are cleared every run), the
installed skills under `.claude/skills/`, and the `*.md` files of the root; a symlinked directory is not followed."""
import argparse, os, re, sys
from pathlib import Path
def anchors(p):
    out = set(); seen = {}
    for l in Path(p).read_text().splitlines():
        m = re.match(r'^#{1,6}\s+(.*)', l)
        if not m: continue
        a = re.sub(r'[^\w\- ]', '', m.group(1).strip().lower()).replace(' ', '-')
        k = seen.get(a, 0); seen[a] = k + 1; out.add(a if k == 0 else f'{a}-{k}')
    return out
STATE_ITEMS = {"tasks", "plans", "predictions", "outcomes", "analyses", "learnings"}


def default_files(root):
    out = []
    for base in (root / ".praxis", root / ".claude/skills"):
        for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
            dirnames[:] = sorted(d for d in dirnames if d not in (".git", "__pycache__"))
            parts = Path(dirpath).relative_to(root).parts
            if parts[:2] == (".praxis", "state") and len(parts) == 3 and parts[2] in STATE_ITEMS:
                continue  # the items of the run: cleared every run, and they quote links
            out += [Path(dirpath) / n for n in sorted(filenames) if n.endswith(".md")]
    return out + sorted(root.glob("*.md"))


ap = argparse.ArgumentParser(); ap.add_argument("--root"); ap.add_argument("files", nargs="*")
args = ap.parse_args()
files = args.files or default_files(Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[4])
bad = 0
for f in files:
    text = re.sub(r'`[^`\n]*`', '', Path(f).read_text())
    for tgt in re.findall(r'\]\(([^)\s]+)\)', text):
        if re.match(r'[a-z]+:', tgt): continue
        path, _, frag = tgt.partition('#')
        dest = (Path(f).parent / path).resolve() if path else Path(f).resolve()
        if not dest.exists(): print(f, 'missing', tgt); bad += 1; continue
        cur, link = Path(f).parent, None
        for comp in Path(os.path.normpath(path)).parts if path else ():  # walk the target from the file's directory, as written
            cur = Path(os.path.normpath(cur / comp))
            if cur.is_symlink(): link = str(cur); break
        if link: print(f, 'through symlink', link, 'in', tgt); bad += 1; continue
        if frag and dest.is_file() and frag not in anchors(dest): print(f, 'bad anchor', tgt); bad += 1
print('link problems', bad)
