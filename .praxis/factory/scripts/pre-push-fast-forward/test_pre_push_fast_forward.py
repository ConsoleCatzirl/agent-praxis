"""Tests for pre-push-fast-forward.py on scratch repositories, through real `git push`: a new branch and a fast-forward
are allowed; a forced rewrite and a deletion are refused with the ref named; a remote commit the pusher does not have
is refused; a push to a remote not named origin is not checked.
Run: python3 -I test_pre_push_fast_forward.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "pre-push-fast-forward.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def git(cwd, *args, check=True):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=ENV)
    if check and r.returncode != 0:
        raise AssertionError(f"git {args} failed: {r.stderr}")
    return r


def commit(repo, name, text="x"):
    (repo / name).write_text(text)
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", name)


def main():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        hooks = d / "hooks"
        hooks.mkdir()
        shim = hooks / "pre-push"
        shim.write_text(f'#!/bin/sh\nexec python3 -I "{SCRIPT}" "$@"\n')
        shim.chmod(0o755)
        for name in ("origin.git", "other.git"):
            subprocess.run(["git", "init", "-q", "--bare", str(d / name)], check=True, env=ENV)
        a, b = d / "a", d / "b"
        subprocess.run(["git", "init", "-q", "-b", "main", str(a)], check=True, env=ENV)
        git(a, "config", "core.hooksPath", str(hooks))
        git(a, "remote", "add", "origin", str(d / "origin.git"))
        git(a, "remote", "add", "other", str(d / "other.git"))
        commit(a, "one")
        # a new branch is allowed
        assert git(a, "push", "origin", "main", check=False).returncode == 0, "new branch refused"
        # a fast-forward is allowed
        commit(a, "two")
        assert git(a, "push", "origin", "main", check=False).returncode == 0, "fast-forward refused"
        # no change is allowed
        assert git(a, "push", "origin", "main", check=False).returncode == 0, "no-change push refused"
        # a forced rewrite is refused and names the ref
        git(a, "reset", "-q", "--hard", "HEAD~1")
        commit(a, "three")
        r = git(a, "push", "--force", "origin", "main", check=False)
        assert r.returncode != 0 and "refs/heads/main" in r.stderr and "not a fast-forward" in r.stderr, r.stderr
        assert git(d / "origin.git", "log", "--format=%s", "-1", "main").stdout.strip() == "two", "origin changed"
        # a deletion is refused
        r = git(a, "push", "origin", "--delete", "main", check=False)
        assert r.returncode != 0 and "deletes the remote ref" in r.stderr, r.stderr
        assert git(d / "origin.git", "rev-parse", "--verify", "main", check=False).returncode == 0, "origin ref deleted"
        # a remote commit this repository does not have is refused (even forced)
        subprocess.run(["git", "clone", "-q", "-b", "main", str(d / "origin.git"), str(b)], check=True, env=ENV)
        git(b, "config", "core.hooksPath", str(hooks))
        commit(b, "from-b")
        assert git(b, "push", "origin", "main", check=False).returncode == 0, "fast-forward from b refused"
        r = git(a, "push", "--force", "origin", "main", check=False)
        assert r.returncode != 0 and "fetch first" in r.stderr, r.stderr
        # another remote is not checked: a forced rewrite goes through
        assert git(a, "push", "other", "main", check=False).returncode == 0
        git(a, "reset", "-q", "--hard", "HEAD~1")
        commit(a, "four")
        assert git(a, "push", "--force", "other", "main", check=False).returncode == 0, "other remote was checked"
        # a line it cannot read is refused for origin and ignored for another remote
        bad = subprocess.run([sys.executable, "-I", str(SCRIPT), "origin", "u"], input="garbage\n", capture_output=True, text=True)
        assert bad.returncode == 1 and "not an update line" in bad.stderr, bad.stderr
        ok = subprocess.run([sys.executable, "-I", str(SCRIPT), "other", "u"], input="garbage\n", capture_output=True, text=True)
        assert ok.returncode == 0
    print("ok")


if __name__ == "__main__":
    main()
