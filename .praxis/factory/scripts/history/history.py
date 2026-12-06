"""history.py: read the git history of `.praxis` whichever way the repository holds it.

A library for the scripts that read earlier commits (load it with importlib: `python3 -I` cannot import by name):
    h = History(root)            # ROOT is the `.praxis` directory
`.praxis` is its own repository in a project, or a directory of the project's repository, where files may have moved from the
repository root to `.praxis/`. So a commit
has a path either at the root of the repository or under `.praxis/`, and `git show <commit>:<path>` takes a path from the root
of the repository, not from the current directory, so a path that is right in one commit is wrong in another.
- `h.at(commit)`: the prefix of `.praxis` paths in that commit's tree: `.praxis/` when the commit has its files there (`flow.md`, `factory/`, `domains/`, `state/` or `lifecycles/`), else none
  (always none when `.praxis` is the repository; the present prefix for a commit that does not exist).
- `h.show(commit, path)`: the text of a path (relative to `.praxis`) at a commit, or an empty string.
- `h.ls(commit, *paths)`: the files under those paths (relative to `.praxis`) at a commit, as paths relative to `.praxis`.
- `h.pathspecs(*paths)`: the pathspecs that name those paths in every layout, for `git log -- ...` and `git show <commit> -- ...`.
- `h.git(*args)`: stdout of `git` run at the top of the repository (so paths in the arguments and in its output are from there).
Never writes.
"""
import subprocess
from pathlib import Path


#: What a commit has under `.praxis/` when the files of `.praxis` are there (some other file of a project, such as its templates,
#: does not make a commit use the layout).
MARKERS = ("flow.md", "factory", "domains", "state", "lifecycles")


class History:
    def __init__(self, root):
        self.root = Path(root).resolve()
        top = self._run(self.root, "rev-parse", "--show-toplevel").strip()
        self.top = Path(top).resolve() if top else self.root
        if self._run(self.top, "rev-parse", "--is-shallow-repository").strip() == "true":  # the commits the counts come from are missing
            raise SystemExit(f"history: {self.top} is a shallow repository: the earlier commits these counts are read from are missing, "
                             "so nothing is counted (git fetch --unshallow, then run it again)")
        rel = self.root.relative_to(self.top).as_posix() if self.root != self.top and self.top in self.root.parents else ""
        self.prefix = rel + "/" if rel else ""
        self._at = {}

    @staticmethod
    def _run(cwd, *args):
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, errors="replace").stdout

    def git(self, *args):
        return self._run(self.top, *args)

    def at(self, commit):
        if not self.prefix:
            return ""
        if commit not in self._at:
            exists = bool(self.git("rev-parse", "--verify", "-q", f"{commit}^{{commit}}").strip())
            marked = self.git("ls-tree", commit, "--", *[self.prefix + m for m in MARKERS]).strip()
            self._at[commit] = self.prefix if not exists or marked else ""
        return self._at[commit]

    def show(self, commit, path):
        return self.git("show", f"{commit}:{self.at(commit)}{path}")

    def ls(self, commit, *paths):
        pre = self.at(commit)
        names = self.git("ls-tree", "-r", "--name-only", commit, "--", *[pre + p for p in paths]).split("\n")
        return [n[len(pre):] if pre and n.startswith(pre) else n for n in names if n]

    def pathspecs(self, *paths):
        return list(dict.fromkeys([self.prefix + p for p in paths] + list(paths)))
