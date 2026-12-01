"""term-rename.py OLD NEW [--apply] FILE...: replace a term outside quotations, keeping its case and plural.

Matches OLD and OLD+"s" as whole words, case-insensitively. An occurrence inside a double-quoted span on
its line ("..." or “...”) or on a blockquote line (starting with ">") is kept and reported as QUOTED.
Without --apply, prints every occurrence as CHANGE or QUOTED with its line; with --apply, writes the
changes and prints the counts. Read only without --apply; exit status 0."""
import re, sys
from pathlib import Path

def spans(line):
    out = []
    for m in re.finditer(r'"[^"\n]*"|“[^”\n]*”', line):
        out.append((m.start(), m.end()))
    return out

def cased(src, new):
    if src.isupper(): return new.upper()
    if src[0].isupper(): return new[0].upper() + new[1:]
    return new

def main(a):
    apply = '--apply' in a; a = [x for x in a if x != '--apply']
    old, new, files = a[0], a[1], a[2:]
    pat = re.compile(r'\b(' + re.escape(old) + r')(s?)\b', re.I)
    total = {'CHANGE': 0, 'QUOTED': 0}
    for f in files:
        lines = Path(f).read_text().split('\n'); changed = False
        for i, line in enumerate(lines):
            q = spans(line); bq = line.lstrip().startswith('>')
            def sub(m):
                inside = bq or any(s <= m.start() < e for s, e in q)
                kind = 'QUOTED' if inside else 'CHANGE'; total[kind] += 1
                if not apply:
                    print(f'{kind}\t{f}:{i + 1}\t…{line[max(0, m.start() - 50):m.end() + 30]}…')
                return m.group(0) if inside else cased(m.group(1), new) + m.group(2)
            nl = pat.sub(sub, line)
            if nl != line: lines[i] = nl; changed = True
        if apply and changed: Path(f).write_text('\n'.join(lines))
    print(f"{'applied' if apply else 'dry run'}: change {total['CHANGE']}, quoted {total['QUOTED']}")

if __name__ == '__main__':
    main(sys.argv[1:])
