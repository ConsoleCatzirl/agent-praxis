"""pre-push-fast-forward.py: refuse any push to origin that is not a fast-forward.

Usage (git runs it as pre-push through the shim .githooks/pre-push; run as `python3 -I`):
    pre-push-fast-forward.py REMOTE URL   (the update lines on stdin: LOCAL_REF LOCAL_SHA REMOTE_REF REMOTE_SHA)
Only a push to the remote named origin is checked; any other remote exits 0 without reading stdin. For each update:
  - a new ref (REMOTE_SHA all zeros) is allowed;
  - a deletion (LOCAL_SHA all zeros) is refused;
  - an update whose REMOTE_SHA is an ancestor of LOCAL_SHA (a fast-forward, or no change) is allowed;
  - any other update is refused, including one whose remote commit this repository does not have (fetch first).
It blocks on a doubt (a line it cannot read, a crash), since blocking is the point; `git push --no-verify` bypasses it.
Exit 0 allows the push, exit 1 refuses it with the reasons on stderr.
"""
import subprocess
import sys

REMOTE = "origin"


def zero(sha):
    return set(sha) == {"0"}


def judge(local_sha, remote_sha):
    """None when the update is allowed, else the reason it is refused."""
    if zero(local_sha):
        return "deletes the remote ref"
    if zero(remote_sha):
        return None
    r = subprocess.run(["git", "merge-base", "--is-ancestor", remote_sha, local_sha], capture_output=True, text=True)
    if r.returncode == 0:
        return None
    if r.returncode == 1:
        return "is not a fast-forward of the remote ref"
    return "cannot be compared: this repository does not have the remote commit " + remote_sha[:12] + " (fetch first)"


def main(argv, lines):
    if len(argv) < 2 or argv[1] != REMOTE:
        return 0
    refused = []
    for ln in lines:
        if not ln.strip():
            continue
        parts = ln.split()
        if len(parts) != 4:
            refused.append((ln.strip(), "is not an update line git gives a pre-push hook"))
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        why = judge(local_sha, remote_sha)
        if why:
            refused.append((remote_ref, why))
    for ref, why in refused:
        print(f"pre-push-fast-forward: refused: update of {ref} {why}", file=sys.stderr)
    if refused:
        print("pre-push-fast-forward: nothing was pushed to origin (git push --no-verify bypasses this hook)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv, sys.stdin.read().splitlines()))
    except Exception as e:  # blocking is the point of this hook: a crash refuses the push
        if len(sys.argv) > 1 and sys.argv[1] == REMOTE:
            print(f"pre-push-fast-forward: refused: the hook failed ({e})", file=sys.stderr)
            sys.exit(1)
        sys.exit(0)
