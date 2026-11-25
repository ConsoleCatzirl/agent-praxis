"""links.py <md>...: every relative link and #anchor resolves (GitHub-style anchors).
A target that starts with `.praxis/` resolves from the directory that holds `.praxis/` (the list-file convention)."""
import re, sys
from pathlib import Path
def anchors(p):
    out = set(); seen = {}
    for l in Path(p).read_text().splitlines():
        m = re.match(r'^#{1,6}\s+(.*)', l)
        if not m: continue
        a = re.sub(r'[^\w\- ]', '', m.group(1).strip().lower()).replace(' ', '-')
        k = seen.get(a, 0); seen[a] = k + 1; out.add(a if k == 0 else f'{a}-{k}')
    return out
bad = 0
for f in sys.argv[1:]:
    text = re.sub(r'`[^`\n]*`', '', Path(f).read_text())
    for tgt in re.findall(r'\]\(([^)\s]+)\)', text):
        if re.match(r'[a-z]+:', tgt): continue
        path, _, frag = tgt.partition('#')
        dest = (Path(f).parent / path).resolve() if path else Path(f).resolve()
        if path.startswith('.praxis/'):  # the list-file convention: resolve from the directory that holds .praxis/
            base = next((d for d in Path(f).resolve().parents if (d / '.praxis').is_dir()), None)
            dest = (base / path).resolve() if base else dest
        if not dest.exists(): print(f, 'missing', tgt); bad += 1; continue
        if frag and dest.is_file() and frag not in anchors(dest): print(f, 'bad anchor', tgt); bad += 1
print('link problems', bad)
