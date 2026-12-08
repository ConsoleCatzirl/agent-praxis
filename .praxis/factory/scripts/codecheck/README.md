# Script: codecheck

Script created: 2026-12-02T12:33:48-08:00
Script modified: 2026-12-02T13:57:51-08:00

Status: Unstable

Confidence: Low

Complexity: Structural

## Purpose

Check the Python files of the factory scripts without judgement: a file that does not compile, an unused import or name, a bare except, a mutable default, a long function, a script with no test, a README option the code lacks, and a duplicated block; read only, for the code review.

## Origin

Part of the template's script set.

## Interface

`python3 -I .praxis/factory/scripts/codecheck/codecheck.py [--root ROOT] [--max-function-lines N] [--min-duplicate-lines N] [<file.py>...]`
- With no file it reads every Python file under the scripts directory of the factory, which is [.praxis/factory/scripts/](../README.md) when ROOT is the default (the `.praxis` directory the script is in); `__pycache__` is skipped; with files it reads those only, and the two directory kinds below are not run.
- Prints each finding as `path:line: kind: message` (the path relative to ROOT), then `Files: N`, `Counts:` for every kind (zeros included), and `Findings: N`. Read only; exit 0 whether or not it finds anything. It is a review aid with no baseline, and [.praxis/factory/scripts/checks/README.md](../checks/README.md) does not run it.
- The nine kinds: **syntax** (the file does not compile; its other checks are skipped); **unused-import** (an imported name that no name in the file uses, `__future__` and `__all__` respected); **unused-name** (a name assigned once with `name = value` in a function and never read in it or in a function inside it; names starting with `_`, tuple unpacking, and loop targets are left out); **bare-except** (`except:` with no type); **mutable-default** (a default that is a list, dict, or set, as a literal, a comprehension, or a call of `list`, `dict`, or `set`); **long-function** (longer than `--max-function-lines`, default 60, counted from its first to its last line); **no-test** (a script directory with Python files and no `test_*.py`; full scan only); **readme-option** (an option `--name` that the directory's README gives as its own, after the directory's script name inside a backticked span or as a backticked option that opens a list item, and that no Python file of the directory writes as a quoted string; full scan only; an option of git or of another script, and one named in prose, is not the directory's and is left out); **duplicate-block** (at least `--min-duplicate-lines`, default 6, consecutive lines, comments and blank lines left out, the same in two files, merged into one finding at the first file and line; a run under 80 characters in all is too small).
- Precision: **readme-option** was first written to report every `--option` a README names, and on the real tree all 14 findings were options of git or `shuf`, or of another script, and none was true (the Plan that narrowed it, 2026-12-02); it now reports only an option the README gives as its directory's own, and reports 0 on the real tree, so its tests (a planted `--missing`, a planted list item) are the evidence that it still finds a README that names an option its code lacks; **unused-name** is narrow on purpose (it found none in the real tree) and a function that assigns a name only to pass it to `locals()` would be reported; **duplicate-block** counts test files, where a shared helper written out again is a real duplication.
- On the real tree at its first run (2026-12-02), counted before this README was written: 67 files, 42 findings: unused-import 7 (each checked by counting the name in the file: 1 occurrence, the import), long-function 9, no-test 5, readme-option 10, duplicate-block 11, and 0 for the other four kinds; it took 0.51 s and wrote nothing; the README, once written, named four options of its own that the first rule reported, so a run at the commit that added the script (f57c3d1e) gives 14 `readme-option` findings and 46 in all, and the review of the same day, 14 and 47 (the other one is a `long-function` finding).
- Second run, after the narrowing and the earlier fixes of the same day: 67 files, 35 findings: unused-import 7, unused-name 1 (a leftover variable in a test of `hygiene`, found by this script minutes after it was written), long-function 10, no-test 5, readme-option 0, duplicate-block 12 (one more than before: `flow-signals.py` and `plan-counts.py` now carry the same memoized History loader).

## Files

- `codecheck.py`
- `test_codecheck.py`

## Tests

`python3 -B -I .praxis/factory/scripts/codecheck/test_codecheck.py` (16 tests on scratch trees: a clean tree, one case for each of the nine kinds with its planted defect and what must not be reported, a longer block merged into one finding, a function exactly at the bound, given files limiting the read, `__pycache__` skipped, and that it writes nothing and exits 0). They were written first and all failed before the script existed (14 of the 14 then written); two test fixtures were wrong when the script first ran (an unused import and six unused names in the fixtures, which the script rightly reported). Checked by mutation on copies: without the `__future__` skip, without the merge of a block, with `>=` for the bound, and with the no-test check off, one test failed each.

## Conditions for Revision

A kind reports mostly what is not a defect (read-me-option is the first candidate), the review finds a defect that none of the nine kinds could see and that a check could, or the factory's scripts stop being Python files.

## Domain Alignment

Reinforcing:
- Principle: Least Sufficient Complexity
- Value: Reliability

Ambiguous:
- none known

Contradictory:
- none known
