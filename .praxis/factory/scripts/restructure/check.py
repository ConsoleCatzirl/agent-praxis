"""check.py <inventory.tsv> <homes.py> <log> <doc.md>: each item's phrase in its home (N: the rewritten <doc.md>); each G item's full line in the log."""
import sys, re
from pathlib import Path
norm = lambda s: re.sub(r'\s+', ' ', s).lower()
inv = [l.rstrip('\n').split('\t', 3) for l in open(sys.argv[1])]
ns = {}; exec(open(sys.argv[2]).read(), ns); h = ns['h']
log = Path(sys.argv[3]).read_text(); new = norm(Path(sys.argv[4]).read_text()); bad = 0
assert set(h) == {i[0] for i in inv}, 'homes do not cover the inventory'
for iid, line, s, text in inv:
    codes, nph, lp, lph = h[iid]
    if len(text) > 400 and 'G' not in codes: codes += 'G'
    if 'N' in codes and norm(nph) not in new: print(iid, 'N phrase missing:', nph); bad += 1
    if 'L' in codes or lp:
        if norm(lph) not in norm(Path(lp).read_text()): print(iid, 'L phrase missing in', lp, ':', lph); bad += 1
    if 'G' in codes and text not in log: print(iid, 'G line missing from log'); bad += 1
    if not any(c in codes for c in 'NGL'): print(iid, 'no home'); bad += 1
print('items', len(inv), 'problems', bad)
