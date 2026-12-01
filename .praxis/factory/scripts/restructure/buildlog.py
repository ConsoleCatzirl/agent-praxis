"""buildlog.py <inventory.tsv> <homes.py> <summary.txt> <out> <doc.md> [attribution line]: the commit message, G items verbatim by item."""
import sys
inv = [l.rstrip('\n').split('\t', 3) for l in open(sys.argv[1])]
ns = {}; exec(open(sys.argv[2]).read(), ns); h = ns['h']
out = open(sys.argv[4], 'w'); out.write(open(sys.argv[3]).read().rstrip('\n') + '\n\n')
out.write(f'Removed from {sys.argv[5]}, verbatim (each line as it was, under the heading it sat under):\n')
sec = None; n = 0
for iid, line, s, text in inv:
    codes = h[iid][0]
    if len(text) > 400 and 'G' not in codes: codes += 'G'   # long lines kept whole (Discern's suggestion)
    if 'G' not in codes: continue
    if s != sec: out.write(f'\n## {s}\n\n'); sec = s
    out.write(text + '\n'); n += 1
if len(sys.argv) > 6: out.write('\n' + sys.argv[6] + '\n')
print(n, 'items logged')
