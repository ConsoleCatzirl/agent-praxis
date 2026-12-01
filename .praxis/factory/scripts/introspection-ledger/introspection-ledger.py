#!/usr/bin/env python3
"""introspection-ledger.py [--root ROOT] [--signals FILE] {last,metrics,add,forecast,score,list}

Hold introspection to account. An introspection is an item, `tracking/introspections/<date>-<slug>.md`
(from `templates/introspection-template.md`, lifecycle `lifecycles/introspection-lifecycle.md`): its Scope,
two SHAs of `.praxis` (the end is the marker the next introspection starts from), its blind spots, findings,
suggestions and notes. Its forecasts are items of their own, `tracking/forecasts/<date>-<slug>.md` (from
`templates/forecast-template.md`, lifecycle `lifecycles/forecast-lifecycle.md`): an expectation about the
per-run values of one or more Signals, and a table of scores. Later introspections score the forecasts, so
introspection, which judges every other product against outcomes, is judged against outcomes too.

  last      the last introspection's marker and the recorded runs since it: the next introspection's
            scope. With no item: "none", the scope is all history.
  list      rebuild `tracking/introspections.md` and `tracking/forecasts.md` from the item files.
  metrics   the metric names a forecast may use, and their values for each run since the marker.
  add       write an introspection item and its list entry: --title T --blind-spots K [--findings TEXT]
            [--suggestions TEXT] [--notes TEXT]. The Scope runs from the last item's marker (or the first
            commit) to the current HEAD of `.praxis`.
  forecast  write a forecast item, Identified, and its list entry: --name N --signal S (once or more)
            --made-by TEXT --expect "<agg> <metric> <op> <number> over <N> runs" --finding TEXT. Nothing is
            written unless the expectation parses, each Signal exists, and the Metric of a Signal names the
            metric (every forecast relates to a Signal that holds its metric).
  score     score the forecasts that need it (--all: every forecast): the runs after the one that made the
            expectation are read, and the result is Hit, Miss, Null (fewer runs than the forecast names,
            with the value so far) or Unscorable. --write adds the row to the forecast's Scores table,
            naming --by (the scoring introspection), replaces a Null row by the next score, and moves an
            Identified forecast to Tracked at its first row. A forecast whose last row is a final score of
            its expectation is not scored again; an aggregate row from an adjustment is not final.

A forecast is `<agg> <metric> <op> <number> over <N> runs`, then optionally ` -- <reason>`;
agg is mean, sum, min or max; op is <=, >=, <, > or ==. Metrics are read from the per-run lines
of `flow-signals.py` (or --signals FILE, a saved copy of its output). Read only, except `add`,
`forecast`, `list` and `score --write`.
Exit 0; 2 on an expectation that does not parse or a ledger that cannot be read.
"""

import argparse
import ast
import datetime
import re
import subprocess
import sys
from pathlib import Path

INTRO_LIST, INTRO_DIR = "tracking/introspections.md", "tracking/introspections"
FC_LIST, FC_DIR = "tracking/forecasts.md", "tracking/forecasts"
INTRO_HEADER = """# Introspections

The record of each introspection: its scope, its blind spots, its findings and its suggestions
(`lifecycles/introspection-lifecycle.md`, `templates/introspection-template.md`, written with
`factory/scripts/introspection-ledger/`). Its forecasts are in `tracking/forecasts.md`. Oldest first.

## List of Introspections

"""
FC_HEADER = """# Forecasts

The record of each forecast: an expectation about one or more Signals, scored against the runs that
follow (`lifecycles/forecast-lifecycle.md`, `templates/forecast-template.md`, written with
`factory/scripts/introspection-ledger/`). A forecast relates to at least one Signal; a Signal may
have none. Oldest first.

## List of Forecasts

"""
FINAL = {"Hit", "Miss", "Unscorable"}
FORECAST = re.compile(r"^(mean|sum|min|max) ([a-z-]+) (<=|>=|==|<|>) (-?\d+(?:\.\d+)?) over (\d+) runs?(?:\s+--\s+.*)?$")
RUN = re.compile(r"^([0-9a-f]{8}) (\d{4}-\d\d-\d\d): (.*)$")
OPS = {"<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b, "==": lambda a, b: a == b,
       "<": lambda a, b: a < b, ">": lambda a, b: a > b}
AGG = {"mean": lambda v: sum(v) / len(v), "sum": sum, "min": min, "max": max}


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)


def share(a, b):
    return a / b if b else None


def metrics_of(rest):
    """The metrics of one per-run line of flow-signals (the text after 'hash date: ')."""
    m = {}
    def num(pat):
        x = re.search(pat, rest)
        return x.groups() if x else None
    res = num(r"results (\{.*?\})")
    results = ast.literal_eval(res[0]) if res else {}
    total = sum(results.values())
    m["accurate-or-helpful"] = share(results.get("Accurate", 0) + results.get("Helpful", 0), total)
    m["inaccurate"] = results.get("Inaccurate", 0)
    m["harmful"] = results.get("Harmful", 0)
    if (x := num(r"revised (\d+)")): m["revised"] = int(x[0])
    if (x := num(r"first-pass (\d+) of (\d+)")): m["first-pass-all"] = int(x[0] == x[1])
    if (x := num(r"consistent (\d+) of (\d+)")): m["consistent"] = share(int(x[0]), int(x[1]))
    if (x := num(r"surprises (\d+)")): m["surprises"] = int(x[0])
    if (x := num(r"items missing a template field (\d+)")): m["missing-fields"] = int(x[0])
    if (x := num(r"tracking rows changed (\d+)")): m["tracking-rows"] = int(x[0])
    if (x := num(r"signal lines added (\d+)")): m["signal-lines"] = int(x[0])
    if (x := num(r"stages with own commit (\d+) of (\d+)")):
        m["stage-commits"] = int(x[0]); m["stage-commits-all"] = int(x[0] == x[1])
    if (x := num(r"outer commits (\d+)")): m["outer-commits"] = int(x[0])
    if (x := num(r"misaligned (\d+)")): m["misaligned"] = int(x[0])
    return {k: v for k, v in m.items() if v is not None}


METRICS = ["accurate-or-helpful", "consistent", "first-pass-all", "harmful", "inaccurate", "misaligned",
           "missing-fields", "outer-commits", "revised", "signal-lines", "stage-commits", "stage-commits-all",
           "surprises", "tracking-rows"]


def signal_runs(root, signals):
    """Per-run (hash, date, metrics), oldest first."""
    text = Path(signals).read_text() if signals else subprocess.run(
        [sys.executable, "-I", str(Path(root) / "factory/scripts/flow-signals/flow-signals.py"), "--root", str(root)],
        capture_output=True, text=True, check=False).stdout
    out = [(m[1], m[2], metrics_of(m[3])) for m in map(RUN.match, text.splitlines()) if m]
    return out[::-1]


def after(root, marker, runs):
    """The runs whose Clear state commit comes after the marker (descends from it)."""
    return [r for r in runs if r[0] != marker[:8] and
            git(root, "merge-base", "--is-ancestor", marker, r[0]).returncode == 0]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def introspections(root):
    """Each introspection item, oldest first: {path, name, start, marker}, the marker being the end of its Scope."""
    out = []
    for p in sorted((Path(root) / INTRO_DIR).glob("*.md")):
        if p.name == "README.md":
            continue
        text = p.read_text()
        m = re.search(r"(?m)^\*\*Scope:\*\*\s*(\w+)\s*\.\.\s*(\w+)", text)
        out.append({"path": p, "name": p.stem, "start": m.group(1) if m else "", "marker": m.group(2) if m else ""})
    return out


def field(text, label):
    m = re.search(rf"(?m)^{label}: (.*?)\s*$", text)
    return m.group(1) if m else ""


def parse_rows(text):
    """The Scores table rows of a forecast: [(date, scored by, window, value, result)]."""
    sec = re.search(r"(?ms)^## Scores\s*\n(.*?)(?=^## |\Z)", text)
    rows = []
    for ln in (sec.group(1).splitlines() if sec else []):
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0] not in ("Date",) and not set(cells[0]) <= set("-: "):
            rows.append(tuple(cells))
    return rows


def forecasts(root):
    """Each forecast item, oldest first: {path, name, status, signals, expectation, rows, text}."""
    out = []
    for p in sorted((Path(root) / FC_DIR).glob("*.md")):
        if p.name == "README.md":
            continue
        text = p.read_text()
        sig = re.search(r"(?m)^Signals:\s*\n((?:- .*\n)+)", text)
        exp = re.search(r"(?ms)^## Expectation\s*\n(.*?)(?=^## |\Z)", text)
        e = re.search(r"`([^`]+)`", exp.group(1)) if exp else None
        out.append({"path": p, "name": p.stem, "status": field(text, "Status"), "text": text,
                    "signals": re.findall(r"signals/([a-z0-9-]+)\.md", sig.group(1)) if sig else [],
                    "expectation": e.group(1).strip() if e else "", "rows": parse_rows(text)})
    return out


def parse_forecast(f):
    m = FORECAST.match(f.strip())
    if not m:
        raise ValueError(f"does not parse: {f!r} (expected '<agg> <metric> <op> <number> over <N> runs')")
    agg, metric, op, val, n = m.groups()
    if metric not in METRICS:
        raise ValueError(f"unknown metric {metric!r}: one of {', '.join(METRICS)}")
    if int(n) < 1:
        raise ValueError(f"over {n} runs: N must be at least 1")
    return agg, metric, op, float(val), int(n)


def score_one(forecast, runs):
    """(result, value text, the runs read) of an expectation over the runs after the one that made it."""
    agg, metric, op, val, n = parse_forecast(forecast)
    vals = [r for r in runs if metric in r[2]]
    window = lambda rs: (f"{rs[0][0]}..{rs[-1][0]}" if rs else "no run yet")
    if len(vals) < n:
        so_far = f"{agg} {metric} = {AGG[agg]([r[2][metric] for r in vals]):.2f} so far" if vals else "no run yet"
        return "Null", f"{so_far}, {len(vals)} of {n} runs", window(vals)
    rs = vals[:n]
    got = AGG[agg]([r[2][metric] for r in rs])
    return ("Hit" if OPS[op](got, val) else "Miss"), f"{agg} {metric} = {got:.2f} over {n} runs", window(rs)


def start_of(root, f):
    """The commit that made the forecast's current expectation (the last to add its text); HEAD when it is not committed yet."""
    r = git(root, "log", "-1", "--format=%h", f"-S{f['expectation']}", "--", str(f["path"].resolve()))
    return r.stdout.strip() or git(root, "rev-parse", "--short=8", "HEAD").stdout.strip()


def needs_scoring(f):
    if not f["rows"]:
        return True
    last = f["rows"][-1]
    return last[4] == "Null" or last[1] == "adjustment"


def cmd_last(root, a):
    es = introspections(root)
    if not es:
        print("Last introspection: none; the scope is all history"); return 0
    e = es[-1]
    rs = after(root, e["marker"], signal_runs(root, a.signals))
    print(f"Last introspection: {e['name']}; marker {e['marker']}")
    print(f"Runs since: {len(rs)}" + (f" ({', '.join(r[0] for r in rs)})" if rs else ""))
    return 0


def cmd_metrics(root, a):
    es = introspections(root)
    rs = signal_runs(root, a.signals)
    if es:
        rs = after(root, es[-1]["marker"], rs)
    print("Metrics: " + ", ".join(METRICS))
    for h, d, m in rs:
        print(f"{h} {d}: " + "; ".join(f"{k} {v:.2f}" if isinstance(v, float) else f"{k} {v}" for k, v in sorted(m.items())))
    return 0


def write_lists(root):
    lines = [f"* [{e['name']}](./introspections/{e['path'].name})" for e in introspections(root)]
    (Path(root) / INTRO_LIST).write_text(INTRO_HEADER + "\n".join(lines) + ("\n" if lines else ""))
    lines = [f"* [{f['name']}](./forecasts/{f['path'].name})" for f in forecasts(root)]
    (Path(root) / FC_LIST).write_text(FC_HEADER + "\n".join(lines) + ("\n" if lines else ""))


def cmd_add(root, a):
    es = introspections(root)
    head = git(root, "rev-parse", "--short=8", "HEAD").stdout.strip()
    start = es[-1]["marker"] if es else git(root, "rev-list", "--max-parents=0", "HEAD").stdout.split()[-1][:8]
    d = Path(root) / INTRO_DIR; d.mkdir(parents=True, exist_ok=True)
    p = d / f"{datetime.date.today().isoformat()}-{slug(a.title)}.md"
    if p.exists():
        print(f"introspection-ledger: {p.name} exists", file=sys.stderr); return 2
    body = [f"# Introspection: {now()}", "", f"**Scope:** {start} .. {head}", "", f"**Blind Spots:** {a.blind_spots}", "",
            "## Findings", "", a.findings or "none", "", "## Suggestions", "", a.suggestions or "none", "",
            "## Notes", "", a.notes or "none", ""]
    p.write_text("\n".join(body))
    write_lists(root)
    print(f"added: {p.relative_to(root)}, scope {start} .. {head}")
    return 0


def metric_named_by(root, signal, metric):
    p = Path(root) / "tracking/signals" / f"{signal}.md"
    if not p.exists():
        return None
    m = re.search(r"(?ms)^## Metric\s*\n(.*?)(?=^## |\Z)", p.read_text())
    return bool(m and f"`{metric}`" in m.group(1))


def cmd_forecast(root, a):
    try:
        agg, metric, op, val, n = parse_forecast(a.expect)
    except ValueError as e:
        print(f"introspection-ledger: {e}", file=sys.stderr); return 2
    if not a.signal:
        print("introspection-ledger: a forecast relates to at least one Signal (--signal)", file=sys.stderr); return 2
    for s in a.signal:
        named = metric_named_by(root, s, metric)
        if named is None:
            print(f"introspection-ledger: no Signal {s!r} in tracking/signals/", file=sys.stderr); return 2
    if not any(metric_named_by(root, s, metric) for s in a.signal):
        print(f"introspection-ledger: the Metric of no Signal given names `{metric}`", file=sys.stderr); return 2
    d = Path(root) / FC_DIR; d.mkdir(parents=True, exist_ok=True)
    p = d / f"{datetime.date.today().isoformat()}-{slug(a.name)}.md"
    if p.exists():
        print(f"introspection-ledger: {p.name} exists", file=sys.stderr); return 2
    t = now()
    sigs = [f"- [.praxis/tracking/signals/{s}.md](../signals/{s}.md)" for s in a.signal]
    body = [f"# Forecast: {a.name}", "", f"Forecast created: {t}", f"Forecast modified: {t}", "", "Status: Identified", "",
            "Signals:"] + sigs + ["", f"Made by: {a.made_by}", "", "## Expectation", "", f"`{a.expect.strip()}`", "",
            "## Finding", "", a.finding, "", "## Scores", "", "| Date | Scored by | Window | Value | Result |",
            "|------|-----------|--------|-------|--------|", "", "## Notes", "", a.notes or "none", ""]
    p.write_text("\n".join(body))
    write_lists(root)
    print(f"added: {p.relative_to(root)}")
    return 0


def cmd_score(root, a):
    fs = forecasts(root)
    if not fs:
        print("Scores: no forecast"); return 0
    runs = signal_runs(root, a.signals)
    tally = {}
    for f in (fs if a.all else [x for x in fs if needs_scoring(x)]):
        start = start_of(root, f)
        rs = after(root, start, runs)[1:]  # the first is the run that made the expectation
        try:
            result, value, window = score_one(f["expectation"], rs)
        except ValueError as err:
            result, value, window = "Unscorable", str(err), "-"
        tally[result] = tally.get(result, 0) + 1
        print(f"{f['name']} ({f['status']}) {result}: {f['expectation']}  [{value}]")
        if a.write and needs_scoring(f):
            if not a.by:
                print("introspection-ledger: score --write needs --by <the scoring introspection>", file=sys.stderr); return 2
            row = f"| {datetime.date.today().isoformat()} | {a.by} | {window} | {value} | {result} |"
            text = f["text"]
            lines = text.split("\n")
            sec = next(i for i, l in enumerate(lines) if l.startswith("## Scores"))
            end = next((i for i in range(sec + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
            table = [i for i in range(sec + 1, end) if lines[i].startswith("|")]
            if f["rows"] and f["rows"][-1][4] == "Null":
                lines[table[-1]] = row           # the next score replaces a Null row
            else:
                lines.insert(table[-1] + 1, row)
            text = "\n".join(lines)
            text = re.sub(r"(?m)^Forecast modified: .*$", f"Forecast modified: {now()}", text)
            text = re.sub(r"(?m)^Status: Identified\s*$", "Status: Tracked", text)
            f["path"].write_text(text)
            print(f"  written to {f['path'].relative_to(root)}" + ("; Identified -> Tracked" if not f["rows"] else ""))
    print("Scores: " + (", ".join(f"{k} {v}" for k, v in sorted(tally.items())) or "no forecast"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--signals", help="a saved copy of flow-signals output, instead of running it")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("last"); sub.add_parser("metrics"); sub.add_parser("list")
    ad = sub.add_parser("add")
    ad.add_argument("--title", required=True); ad.add_argument("--blind-spots", required=True)
    ad.add_argument("--findings"); ad.add_argument("--suggestions"); ad.add_argument("--notes")
    fc = sub.add_parser("forecast")
    fc.add_argument("--name", required=True); fc.add_argument("--signal", action="append", default=[])
    fc.add_argument("--made-by", required=True); fc.add_argument("--expect", required=True)
    fc.add_argument("--finding", required=True); fc.add_argument("--notes")
    sc = sub.add_parser("score"); sc.add_argument("--all", action="store_true")
    sc.add_argument("--write", action="store_true"); sc.add_argument("--by")
    a = ap.parse_args(argv)
    def cmd_list(root, a):
        write_lists(root); print(f"list: {len(introspections(root))} introspections, {len(forecasts(root))} forecasts"); return 0
    return {"list": cmd_list, "last": cmd_last, "metrics": cmd_metrics, "add": cmd_add, "forecast": cmd_forecast,
            "score": cmd_score}[a.cmd](a.root, a)


if __name__ == "__main__":
    sys.exit(main())
