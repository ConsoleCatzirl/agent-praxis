"""domainfit.py: list domain items whose wording does not carry their domain's markers, as candidates for judgement.

Usage (run as `python3 -I`): domainfit.py [--root ROOT]
Reads each item's main text (`## Description` for rules, principles, and values; `## Statement` for the others) and its
name, and applies line-level regular expressions only:
- rule: no MUST, SHOULD, or SHALL (RFC 2119) in the Description;
- principle: MUST or SHOULD in the Description (reads as a rule), or a name that starts with a verb (reads as a practice);
- value: a name whose last word is not a quality noun (-ity, -ness, -ance, -ence, -ion, -ment, -y, -ship, -dge);
- belief, expectation, environment: MUST, SHOULD, must, or should in the Statement (prescribes instead of describes);
- environment: no date (YYYY-MM-DD) anywhere in the item;
- practice: a name that starts with an article or a noun ending in -ing, -tion, or -s;
- opinion: a Statement without a comparison or preference word (beats, better, worse, prefer, belongs, best, than, rather);
- any: two paragraphs of the main text that begin with the same two words (one restates the other).
A verb is a first word that does not end like a noun (-ion, -ity, -ness, -ance, -ence, -ment, -ism, -s) and is not an
article. The output is a candidate list for `praxis-assess-epistemics` step 2, not a list of defects: it prints
`file: marker` lines and `Candidates: N`, and exits 0.
"""
import argparse
import re
import sys
from pathlib import Path

NOUNISH = re.compile(r"(ion|ity|ness|ance|ence|ment|ism|s)$", re.I)
QUALITY = re.compile(r"(ity|ness|ance|ence|ion|ment|y|ship|dge)$", re.I)
ARTICLE = {"a", "an", "the"}
PRESCRIBE = re.compile(r"\b(MUST|SHOULD|SHALL|must|should)\b")
RFC = re.compile(r"\b(MUST|SHOULD|SHALL)\b")
PREFER = re.compile(r"\b(beats?|better|worse|prefer\w*|belongs?|best|than|rather)\b", re.I)


def main_text(text, head):
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % head, text)
    return m.group(1).strip() if m else ""


def check(domain, name, text):
    out = []
    head = "Description" if domain in ("rules", "principles", "values") else "Statement"
    body = main_text(text, head)
    first = name.split()[0]
    verbish = first.lower() not in ARTICLE and not NOUNISH.search(first)
    if domain == "rules" and not RFC.search(body):
        out.append("rule without MUST, SHOULD, or SHALL")
    if domain == "principles":
        if RFC.search(body):
            out.append("principle with MUST or SHOULD (reads as a rule)")
        if verbish:
            out.append(f"principle named as an imperative ('{first} ...'; reads as a practice)")
    if domain == "values" and not QUALITY.search(name.split()[-1]):
        out.append(f"value whose name does not end in a quality noun ('{name.split()[-1]}')")
    if domain in ("beliefs", "expectations", "environment") and PRESCRIBE.search(body):
        out.append(f"{domain[:-1] if domain != 'environment' else 'environment item'} that prescribes ('{PRESCRIBE.search(body).group(0)}')")
    if domain == "environment" and not re.search(r"\d{4}-\d{2}-\d{2}", text):
        out.append("environment item with no date")
    if domain == "practices" and not verbish:
        out.append(f"practice whose name does not start with a verb ('{first}')")
    if domain == "opinions" and not PREFER.search(body):
        out.append("opinion without a comparison or preference word")
    paras = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    starts = [" ".join(re.findall(r"[A-Za-z']+", p)[:2]).lower() for p in paras]
    for i, s in enumerate(starts):
        if s and s in starts[:i]:
            out.append(f"two paragraphs of the {head} begin '{s}' (one restates the other)")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args(); root = Path(a.root).resolve(); n = 0
    for f in sorted((root / "domains").glob("*/*.md")):
        if f.name == "README.md":
            continue
        text = f.read_text()
        m = re.search(r"(?m)^# [\w ]+?: (.+?)\s*$", text)
        if not m:
            continue
        for msg in check(f.parent.name, m.group(1), text):
            print(f"{f.relative_to(root)}: {msg}"); n += 1
    print(f"Candidates: {n}")
    sys.exit(0)


if __name__ == "__main__":
    main()
