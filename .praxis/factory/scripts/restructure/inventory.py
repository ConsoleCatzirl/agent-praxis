"""inventory.py <md> <out.tsv>: one item per non-blank, non-heading, non-table-separator line, with its section."""
import re, sys
sec = ''; rows = []
for n, line in enumerate(open(sys.argv[1]), 1):
    s = line.rstrip('\n')
    if not s.strip(): continue
    if s.startswith('#'): sec = s.lstrip('# ').strip(); continue
    if re.match(r'^\|[-| ]+\|$', s): continue
    rows.append((n, sec, s))
with open(sys.argv[2], 'w') as f:
    for i, (n, sec, s) in enumerate(rows, 1): f.write(f'I{i:03d}\t{n}\t{sec}\t{s}\n')
print(len(rows), 'items')
