#!/usr/bin/env python3
"""Tests for introspection-ledger.py: a scratch .praxis repository with recorded runs, a saved
flow-signals output, an introspection item and forecast items written between the first and the second run."""

import contextlib
import importlib.util
import io
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ledger", HERE / "introspection-ledger.py")
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)

LINE = ("{h} 2026-11-22: plans {{'Completed': 2}}; revised {rev}; first-pass 2 of 2 chains; "
        "results {{'Accurate': 1, '{r2}': 1}}; consistent {c} of 2; surprises {s}; items missing a template field 0; "
        "tracking rows changed 3; stages with own commit {own} of 7, folded 0; outer commits {oc}; "
        "complexity patterns none, habits S3, scripts R2, skills Q5; misaligned 0")
SIGNAL = "# Signal: {n}\n\n## Description\n\nd\n\n## Metric\n\nm. Per-run values: {vals}.\n\n## Purpose\n\np\n"


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, check=True).stdout.strip()


def commit(root, msg):
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-m", msg)
    return git(root, "rev-parse", "--short=8", "HEAD")


def run(root, signals, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = L.main(["--root", str(root), "--signals", str(signals), *args])
    return code, out.getvalue()


def main():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d); git(root, "init", "-q"); git(root, "config", "user.email", "t@t"); git(root, "config", "user.name", "t")
        (root / "tracking/signals").mkdir(parents=True)
        (root / "tracking/signals/outcomes-surprises.md").write_text(SIGNAL.format(n="Surprise Rate", vals="`surprises`"))
        (root / "tracking/signals/commits-by-stage.md").write_text(SIGNAL.format(n="Stage Commits", vals="`stage-commits`, `stage-commits-all`"))
        (root / "tracking/signals/outcomes-result-consistency.md").write_text(SIGNAL.format(n="Result Consistency", vals="`consistent`"))
        commit(root, "start"); r1 = commit(root, "Clear state")
        signals = root.parent / (root.name + "-signals.txt")

        # Empty ledger: the scope is all history; score has nothing to score.
        signals.write_text(LINE.format(h=r1, rev=0, r2="Helpful", c=2, s=3, own=7, oc=1) + "\n")
        code, out = run(root, signals, "last"); assert code == 0 and "none; the scope is all history" in out, out
        code, out = run(root, signals, "score"); assert "Scores: no forecast" in out, out

        # forecast refuses an expectation that does not parse, an unknown metric, no Signal, a missing Signal, and a Signal whose Metric does not name the metric; writing nothing.
        base = ["forecast", "--name", "F", "--made-by", "me", "--finding", "x"]
        for why, extra, want in (
                ("unparsable", ["--signal", "outcomes-surprises", "--expect", "surprises are few"], "does not parse"),
                ("unknown metric", ["--signal", "outcomes-surprises", "--expect", "mean happiness >= 1 over 2 runs"], "unknown metric"),
                ("no signal", ["--expect", "max surprises <= 5 over 2 runs"], "at least one Signal"),
                ("missing signal", ["--signal", "nope", "--expect", "max surprises <= 5 over 2 runs"], "no Signal 'nope'"),
                ("metric not named", ["--signal", "commits-by-stage", "--expect", "max surprises <= 5 over 2 runs"], "names `surprises`")):
            code, out = run(root, signals, *base, *extra)
            assert code == 2 and want in out and not (root / L.FC_DIR).exists(), f"{why}: {out}"

        # add writes an introspection item at the marker: Scope from the first commit to HEAD, no Status or Runs.
        marker = commit(root, "Act: Outcome of the introspection")
        code, out = run(root, signals, "add", "--title", "First", "--blind-spots", "1", "--findings", "found", "--suggestions", "do")
        assert code == 0 and marker in out, out
        items = sorted((root / L.INTRO_DIR).glob("*.md")); assert len(items) == 1 and items[0].name.endswith("-first.md"), items
        text = items[0].read_text()
        assert text.startswith("# Introspection: 20") and f".. {marker}" in text and "**Blind Spots:** 1" in text, text
        assert "Status:" not in text and "Runs:" not in text and "Forecasts" not in text and "Scores" not in text, text
        assert "## Findings\n\nfound" in text and "## Suggestions\n\ndo" in text and "## Notes\n\nnone" in text, text
        code, out = run(root, signals, "add", "--title", "First", "--blind-spots", "1"); assert code == 2 and "exists" in out, out
        assert f"(./introspections/{items[0].name})" in (root / L.INTRO_LIST).read_text()

        # Three forecasts, each with a Signal that names its metric; committed, then the introspection's own run and three more.
        for name, sig, exp in (("Few surprises", "outcomes-surprises", "max surprises <= 5 over 2 runs -- fewer surprises"),
                               ("Stages alone", "commits-by-stage", "sum stage-commits-all >= 2 over 2 runs"),
                               ("Consistent", "outcomes-result-consistency", "mean consistent >= 0.9 over 3 runs")):
            code, out = run(root, signals, "forecast", "--name", name, "--signal", sig, "--made-by", "First", "--expect", exp, "--finding", "f")
            assert code == 0, out
        fs = sorted((root / L.FC_DIR).glob("*.md")); assert len(fs) == 3, fs
        ftext = {p.name: p.read_text() for p in fs}
        one = next(t for n, t in ftext.items() if n.endswith("few-surprises.md"))
        assert "Status: Identified" in one and "[.praxis/tracking/signals/outcomes-surprises.md](../signals/outcomes-surprises.md)" in one, one
        assert "| Date | Scored by | Window | Value | Result |" in one and "`max surprises <= 5 over 2 runs -- fewer surprises`" in one, one
        assert "Adjusts" not in one and "Status: Identified" in one, one
        assert (root / L.FC_LIST).read_text().count("./forecasts/") == 3
        assert all(f["signals"] and f["expectation"] for f in L.forecasts(root)), "each forecast parses its Signals and its expectation"
        commit(root, "ledger"); r2 = commit(root, "Clear state")
        commit(root, "work"); r3 = commit(root, "Clear state")
        commit(root, "work"); r4 = commit(root, "Clear state")
        signals.write_text("\n".join([
            LINE.format(h=r4, rev=0, r2="Accurate", c=2, s=4, own=7, oc=2),
            LINE.format(h=r3, rev=1, r2="Inaccurate", c=1, s=5, own=7, oc=0),
            LINE.format(h=r2, rev=0, r2="Helpful", c=2, s=9, own=4, oc=0),
            LINE.format(h=r1, rev=0, r2="Helpful", c=2, s=3, own=7, oc=1),
            "Runs: 4"]) + "\n")

        # last: the three runs after the marker, the introspection's own run among them.
        code, out = run(root, signals, "last")
        assert "Runs since: 3" in out and r2 in out and r1 not in out and f"marker {marker}" in out, out

        # score: over r3 and r4 only (r2 is the run that made the expectations, with 9 surprises).
        code, out = run(root, signals, "score")
        assert "few-surprises (Identified) Hit" in out and "max surprises = 5.00" in out, out
        assert "stages-alone (Identified) Hit" in out, out
        assert "consistent (Identified) Null" in out and "2 of 3 runs" in out, out
        assert "Scores: Hit 2, Null 1" in out, out

        # score --write needs --by; with it each forecast gets a row and moves to Tracked, the Null one included.
        code, out = run(root, signals, "score", "--write"); assert code == 2 and "--by" in out, out
        code, out = run(root, signals, "score", "--write", "--by", "Second"); assert code == 0 and "Identified -> Tracked" in out, out
        cons = next(p for p in fs if p.name.endswith("consistent.md")); few = next(p for p in fs if p.name.endswith("few-surprises.md"))
        t = cons.read_text()
        assert "Status: Tracked" in t and "| Second |" in t and "| Null |" in t and t.count("| Second |") == 1, t
        assert f"{r3}..{r4}" in few.read_text() and "| Hit |" in few.read_text(), few.read_text()
        # One more run makes the Null score final: the Null row is replaced, not added to, and the Hit rows stay.
        commit(root, "work"); r5 = commit(root, "Clear state")
        signals.write_text(LINE.format(h=r5, rev=0, r2="Accurate", c=2, s=1, own=7, oc=0) + "\n" + signals.read_text())
        code, out = run(root, signals, "score", "--write", "--by", "Third"); assert "consistent (Tracked) Miss" in out, out
        t = cons.read_text(); assert t.count("\n| 20") == 1 and "| Third |" in t and "| Miss |" in t and "| Null |" not in t, t
        assert "| Third |" not in few.read_text(), "a Hit is final and is not scored again"
        code, out = run(root, signals, "score"); assert "Scores: no forecast" in out, out
        code, out = run(root, signals, "score", "--all"); assert "Tracked" in out, out

        # An in-place adjustment: the old rows become one aggregate row, and the forecast needs scoring again from the new expectation.
        t = few.read_text()
        t = t.replace("`max surprises <= 5 over 2 runs -- fewer surprises`", "`max surprises <= 4 over 2 runs -- fewer surprises`")
        import re
        t = re.sub(r"(?m)^\| 20.*$", "| 2026-11-30 | adjustment | " + f"{r3}..{r4}" + " | - | Hit 1 |", t)
        few.write_text(t); commit(root, "Adjust: fewer surprises, expect at most 4")
        code, out = run(root, signals, "score"); assert "few-surprises (Tracked) Null" in out and "stages-alone" not in out, out
        code, out = run(root, signals, "score", "--write", "--by", "Fourth")
        t = few.read_text(); assert t.count("\n| 20") == 2 and "| adjustment |" in t and "| Fourth |" in t, t
        # list rebuilds both lists from the files.
        for p in list(root.glob("tracking/introspections/*.md")) + fs: p.unlink()
        code, out = run(root, signals, "list"); assert "list: 0 introspections, 0 forecasts" in out, out
        assert "./forecasts/" not in (root / L.FC_LIST).read_text() and "./introspections/" not in (root / L.INTRO_LIST).read_text()

        # metrics_of reads a real line; a run without outer commits has no outer-commits.
        m = L.metrics_of(LINE.format(h=r1, rev=0, r2="Inaccurate", c=1, s=2, own=3, oc=0).split(": ", 1)[1])
        assert m["inaccurate"] == 1 and m["accurate-or-helpful"] == 0.5 and m["stage-commits-all"] == 0 and m["consistent"] == 0.5, m
        assert "outer-commits" not in L.metrics_of("revised 0; outer commits None"), "None is not a value"
        signals.unlink()
    print("ok: 5 runs, an empty ledger, five refused forecasts, an introspection item, three forecast items, last, score (Hit, Null), score --write (Tracked, a Null row replaced), an adjustment, metrics")


if __name__ == "__main__":
    main()
