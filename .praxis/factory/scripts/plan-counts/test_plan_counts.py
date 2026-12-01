#!/usr/bin/env python3
"""Tests for plan-counts.py on a scratch .praxis: revisions (a promotion is not one; after MAJOR_SINCE, only a
`Revision: major` commit), plan counts per revision and in
total, a product created after some runs, Flow skills, --current, and --write replacing run-count."""
import contextlib, importlib.util, io, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pc", HERE / "plan-counts.py")
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)


def main():
    P.MAJOR_SINCE = P.datetime.fromisoformat("9999-01-01T00:00:00+00:00")  # the rule before MAJOR_SINCE, first
    with tempfile.TemporaryDirectory() as d:
        ws = Path(d); root = ws / ".praxis"; root.mkdir()
        g = lambda *a: subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
        g("init", "-q")
        tc = root / "tracking/confidence"; tc.mkdir(parents=True)
        (tc / "skills.csv").write_text("skill,model,effort,complexity,confidence,lifecycle,source,install,run-count\n"
                                       "praxis-x,,,Qualitative,Low,Unstable,s,,0\npraxis-flow-act,,,Qualitative,High,Stable,s,,0\n")
        (tc / "scripts.csv").write_text("script,confidence,lifecycle,run-count\nstate,Low,Unstable,0\nwidget,Low,Unstable,0\n")
        for p in ("factory/skills/praxis-x", "factory/skills/praxis-flow-act", "factory/scripts/state", "state/plans", "state/outcomes"):
            (root / p).mkdir(parents=True)
        (root / "factory/skills/praxis-x/SKILL.md").write_text("---\nconfidence: Low\n---\n## Procedure\nx\n")
        (root / "factory/skills/praxis-flow-act/SKILL.md").write_text("Runs `.praxis/factory/scripts/state/state.py act`.\n")
        (root / "factory/scripts/state/state.py").write_text("s")
        g("add", "-A"); g("commit", "-qm", "products")
        def run_with(plans, msg="Plan"):
            for n, t in plans.items():
                (root / f"state/plans/{n}.md").write_text(t)
            g("add", "-A"); g("commit", "-qm", msg)
            for n in plans:
                (root / f"state/plans/{n}.md").unlink()
            g("add", "-A"); g("commit", "-qm", "Clear state")
        run_with({"a": "1. Pattern: P — Skill: praxis-x (uses it)\n", "b": "The state of things.\n"})   # run 1: x in a; bare words in b
        (root / "factory/skills/praxis-x/SKILL.md").write_text("---\nconfidence: Medium\n---\n## Procedure\nx\n"); g("add", "-A"); g("commit", "-qm", "promote x")  # not a revision
        run_with({"c": "1. Pattern: P — Skill: praxis-x (again)\n"})                                        # run 2: x, same revision
        (root / "factory/skills/praxis-x/SKILL.md").write_text("---\nconfidence: Medium\n---\n## Procedure\nx, revised\n"); g("add", "-A"); g("commit", "-qm", "revise x")
        (root / "factory/scripts/widget").mkdir(); (root / "factory/scripts/widget/widget.py").write_text("w"); g("add", "-A"); g("commit", "-qm", "add widget")
        run_with({"d": "Ran `widget`.\n", "e": "1. Pattern: P — Skill: praxis-x (third)\n"})                # run 3: widget in d, x in e
        (root / "state/plans/f.md").write_text("Skill: praxis-x and widget.py\n"); g("add", "-A"); g("commit", "-qm", "Plan: in progress")
        got = {(t, n): new for t, n, _, new in P.compute(root)}
        assert got[("skills", "praxis-x")] == "3/3/1.1.0", got      # before MAJOR_SINCE "revise x" is minor: no reset; promote is no revision
        assert got[("skills", "praxis-flow-act")] == "5/5/1.0.0", got   # every Plan: a, b, c, d, e
        assert got[("scripts", "state")] == "5/5/1.0.0", got            # named by an every-run Flow skill
        assert got[("scripts", "widget")] == "1/1/1.0.0", got           # created before run 3; runs 1-2 are not counted
        got = {(t, n): new for t, n, _, new in P.compute(root, current=True)}
        assert got[("skills", "praxis-x")] == "4/4/1.1.0" and got[("scripts", "widget")] == "2/2/1.0.0", got
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            P.main(["--root", str(root), "--write"])
        assert "skills praxis-x 0 -> 3/3/1.1.0" in out.getvalue(), out.getvalue()
        s = (tc / "skills.csv").read_text()
        assert s.splitlines()[0].endswith("install,current-plan-count,total-plan-count,version") and "run-count" not in s, s
        assert "praxis-x,,,Qualitative,Low,Unstable,s,,3,3,1.1.0" in s, s
        assert "widget,Low,Unstable,1,1,1.0.0" in (tc / "scripts.csv").read_text()
        # From MAJOR_SINCE on, the trailer decides: breaking (major), feature or major (minor), else patch.
        (root / "state/plans/f.md").unlink(); g("add", "-A"); g("commit", "-qm", "Clear state")
        P.MAJOR_SINCE = P.datetime.fromisoformat("1970-01-01T00:00:00+00:00")
        got = {(t, n): new for t, n, _, new in P.compute(root)}
        assert got[("skills", "praxis-x")] == "4/4/1.0.1", got       # "revise x" is now a patch: a, c, e, f all current
        (root / "factory/skills/praxis-x/SKILL.md").write_text("---\nconfidence: Medium\n---\n## Procedure\nx, changed\n")
        g("add", "-A"); g("commit", "-qm", "change x", "-m", "Revision: major")
        run_with({"h": "1. Pattern: P — Skill: praxis-x (after the major revision)\n"})
        (root / "factory/skills/praxis-x/SKILL.md").write_text("---\nconfidence: Medium\n---\n## Procedure\nx, changed\n\n## Notes\nEvidence: ok.\n")
        g("add", "-A"); g("commit", "-qm", "Learn: evidence for x")                       # a Notes line: no revision
        run_with({"i": "1. Pattern: P — Skill: praxis-x (after the minor revision)\n"})
        got = {(t, n): new for t, n, _, new in P.compute(root)}
        assert got[("skills", "praxis-x")] == "6/6/1.1.0", got       # `Revision: major` reads as feature: 1.1.0; the Notes line is none
        (root / "factory/skills/praxis-x/SKILL.md").write_text("---\nconfidence: Medium\n---\n## Procedure\nx, new interface\n")
        g("add", "-A"); g("commit", "-qm", "break x", "-m", "Revision: breaking")
        run_with({"j": "1. Pattern: P — Skill: praxis-x (after the breaking revision)\n"})
        got = {(t, n): new for t, n, _, new in P.compute(root)}
        assert got[("skills", "praxis-x")] == "1/7/2.0.0", got       # a major revision resets the current count
        (root / "factory/scripts/gadget").mkdir(); (root / "factory/scripts/gadget/gadget.py").write_text("g")
        (tc / "scripts.csv").write_text((tc / "scripts.csv").read_text() + "gadget,Low,Unstable,0,0,0\n")
        g("add", "-A"); g("commit", "-qm", "add gadget")                                  # a creation needs no trailer
        got = {(t, n): new for t, n, _, new in P.compute(root)}
        assert got[("scripts", "gadget")] == "0/0/1.0.0", got
        # Only requirements, inputs, procedure and outputs are revised.
        def commit(path, text, msg):
            f = root / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
            g("add", "-A"); g("commit", "-qm", msg)
        def version(table, name):
            return {(t, n): new for t, n, _, new in P.compute(root)}[(table, name)].split("/")[2]
        skill = "factory/skills/praxis-x/SKILL.md"
        body = "---\nconfidence: Medium\n---\n## Purpose\np\n\n## Inputs\ni\n\n## Procedure\nx, new interface\n\n## Output\no\n\n## Notes\nn\n"
        commit(skill, body, "x: sections")                                   # Inputs and Output added: a patch
        assert version("skills", "praxis-x") == "2.0.1"
        commit(skill, body.replace("p\n", "p, reworded\n").replace("\nn\n", "\nn, more\n"), "x: Purpose and Notes")
        assert version("skills", "praxis-x") == "2.0.1"                       # out of scope: none
        for section in ("i", "o"):
            body = body.replace(f"\n{section}\n", f"\n{section}2\n"); commit(skill, body, f"x: {section}")
        assert version("skills", "praxis-x") == "2.0.3"                       # Inputs, then Output: two patches
        (tc / "agents.csv").write_text("agent,model,effort,confidence,lifecycle,source,install,run-count\nrev,haiku,low,Low,Unstable,s,,0\n")
        agent = "---\nname: rev\ndescription: d\nmodel: haiku\neffort: low\n---\n\nYou review.\n"
        commit("factory/agents/rev/rev.md", agent, "add rev")
        commit("factory/agents/rev/README.md", "# rev\n\n## Interface\nA brief in.\n\n## Tests\n- first use\n", "rev: README")
        assert version("agents", "rev") == "1.0.1"                            # its Interface: a patch
        commit("factory/agents/rev/README.md", "# rev\n\n## Interface\nA brief in.\n\n## Tests\n- first use\n- second\n", "rev: evidence")
        commit("factory/agents/rev/rev.md", agent.replace("description: d", "description: d2"), "rev: description")
        assert version("agents", "rev") == "1.0.1"                            # evidence and description: none
        commit("factory/agents/rev/rev.md", agent.replace("effort: low", "effort: high"), "rev: effort")
        commit("factory/agents/rev/rev.md", agent.replace("effort: low", "effort: high") + "Be brief.\n", "rev: body")
        assert version("agents", "rev") == "1.0.3"                            # effort, then the body: two patches
        # An agent installed in the project: its definition there is a symlink target, and its commits count.
        w = lambda *a: subprocess.run(["git", "-C", str(ws), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
        w("init", "-q"); (ws / ".gitignore").write_text(".praxis/\n")
        (ws / ".claude/agents").mkdir(parents=True); (ws / ".claude/agents/linked.md").write_text(agent)
        w("add", "-A"); w("commit", "-qm", "add linked")
        (tc / "agents.csv").write_text((tc / "agents.csv").read_text() + "linked,haiku,low,Low,Unstable,s,,0\n")
        (root / "factory/agents/linked").mkdir(parents=True)
        (root / "factory/agents/linked/linked.md").symlink_to("../../../../.claude/agents/linked.md")
        g("add", "-A"); g("commit", "-qm", "install linked")
        assert version("agents", "linked") == "1.0.0"
        (ws / ".claude/agents/linked.md").write_text(agent.replace("effort: low", "effort: medium")); w("commit", "-qam", "linked: effort")
        (ws / ".claude/agents/linked.md").write_text(agent.replace("effort: low", "effort: medium").replace("d\n", "d2\n", 1)); w("commit", "-qam", "linked: description")
        assert version("agents", "linked") == "1.0.1"                         # the effort in the project; the description is none
        # Installed by moving (the install process of 2026-11-30): a skill directory and an agent's definition leave factory/ for the project's
        # .claude/ and leave a symlink, with the `install` column set; the commit that moves them is no revision, a later change in the project is.
        (tc / "skills.csv").write_text((tc / "skills.csv").read_text() + "praxis-mv,,,Qualitative,Low,Unstable,s,.claude/skills/praxis-mv,0,0,1.0.0\n")
        (tc / "agents.csv").write_text((tc / "agents.csv").read_text() + "mv,haiku,low,Low,Unstable,s,.claude/agents/mv.md,0\n")
        sk = "---\nconfidence: Low\n---\n## Procedure\nmv\n"
        commit("factory/skills/praxis-mv/SKILL.md", sk, "add praxis-mv"); commit("factory/agents/mv/mv.md", agent, "add mv")
        commit("factory/agents/mv/README.md", "# mv\n", "mv: README")
        assert version("skills", "praxis-mv") == "1.0.0" and version("agents", "mv") == "1.0.0"
        (ws / ".claude/skills/praxis-mv").mkdir(parents=True); (ws / ".claude/skills/praxis-mv/SKILL.md").write_text(sk)
        (ws / ".claude/agents/mv.md").write_text(agent); w("add", "-A"); w("commit", "-qm", "move praxis-mv and mv in")
        import shutil
        shutil.rmtree(root / "factory/skills/praxis-mv"); (root / "factory/skills/praxis-mv").symlink_to("../../../.claude/skills/praxis-mv")  # the factory path is a symlink (the `install` column records it)
        (root / "factory/agents/mv/mv.md").unlink(); (root / "factory/agents/mv/mv.md").symlink_to("../../../../.claude/agents/mv.md")
        g("add", "-A"); g("commit", "-qm", "install praxis-mv and mv")
        assert version("skills", "praxis-mv") == "1.0.0" and version("agents", "mv") == "1.0.0"   # the move is no revision
        (ws / ".claude/skills/praxis-mv/SKILL.md").write_text(sk.replace("mv\n", "mv, changed\n")); w("commit", "-qam", "praxis-mv: procedure")
        (ws / ".claude/agents/mv.md").write_text(agent.replace("effort: low", "effort: high")); w("commit", "-qam", "mv: effort")
        assert version("skills", "praxis-mv") == "1.0.1" and version("agents", "mv") == "1.0.1"   # a later change in the project counts
        (ws / ".claude/skills/praxis-flow-late").mkdir(parents=True); (ws / ".claude/skills/praxis-flow-late/SKILL.md").write_text("Runs `.praxis/factory/scripts/late/late.py`.\n")
        assert ("scripts", "late") in P.flow_products(root)                                       # an installed Flow skill names its products
        # A `Revision:` line above the attribution lines still counts (git reads trailers only from the last paragraph).
        (tc / "scripts.csv").write_text((tc / "scripts.csv").read_text() + "gizmo,Low,Unstable,0,0,0\n")
        commit("factory/scripts/gizmo/gizmo.py", "g1", "add gizmo"); commit("factory/scripts/gizmo/gizmo.py", "g2", "gizmo: breaking\n\nRevision: breaking\n\nCo-Authored-By: t <t@t>")
        assert version("scripts", "gizmo") == "2.0.0"
        # An installed product's later commits are in a repository that cannot be read here: its recorded version is a floor.
        (tc / "skills.csv").write_text((tc / "skills.csv").read_text().rstrip("\n") + "\npraxis-inst,,,Qualitative,Low,Unstable,s,.claude/skills/praxis-inst,0,0,3.0.0\npraxis-open,,,Qualitative,Low,Unstable,s,,0,0,3.0.0\n")
        for n in ("praxis-inst", "praxis-open"):
            commit(f"factory/skills/{n}/SKILL.md", "---\nconfidence: Low\n---\n## Procedure\nx\n", f"add {n}")
        assert version("skills", "praxis-inst") == "3.0.0" and version("skills", "praxis-open") == "1.0.0"  # visible history is the truth for the other
        # A revision made after the row was last written is added to the recorded version; one before it is not counted again.
        commit("factory/skills/praxis-inst/SKILL.md", "---\nconfidence: Low\n---\n## Procedure\nx, revised\n", "inst: procedure")
        assert version("skills", "praxis-inst") == "3.0.1", version("skills", "praxis-inst")
        commit("factory/scripts/gadget/test_gadget.py", "t", "gadget: a test")
        commit("factory/scripts/gadget/README.md", "# gadget\n\n## Tests\nok\n", "gadget: README")
        assert version("scripts", "gadget") == "1.0.0"                        # a test and README Tests: none
        commit("factory/scripts/gadget/gadget.py", "g2", "gadget: code")
        assert version("scripts", "gadget") == "1.0.1"                        # its code: a patch
        # A product moved between type directories keeps its history: created and changed under hooks, moved to scripts, changed again.
        (tc / "scripts.csv").write_text((tc / "scripts.csv").read_text() + "mover,Low,Unstable,0,0,0\n")
        commit("factory/hooks/mover/mover.py", "m1", "add mover"); commit("factory/hooks/mover/mover.py", "m2", "mover: code")
        (root / "factory/scripts/mover").mkdir(parents=True); (root / "factory/hooks/mover/mover.py").rename(root / "factory/scripts/mover/mover.py")
        g("add", "-A"); g("commit", "-qm", "move mover to the scripts")
        assert version("scripts", "mover") == "1.0.1", version("scripts", "mover")   # the code change before the move counts; the move is none
        commit("factory/scripts/mover/mover.py", "m3", "mover: code again")
        assert version("scripts", "mover") == "1.0.2"
    print("ok: revisions (a promotion is not one), current and total plan counts, creation, Flow skills, --current, --write, "
          "major and minor revisions by trailer, revisions scoped to requirements, inputs, procedure and outputs, a product moved between types")


if __name__ == "__main__":
    main()
