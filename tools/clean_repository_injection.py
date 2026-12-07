"""Remove the injected code that `check_repository_integrity.py` detects.

Usage, from the repository root:

    python tools/clean_repository_injection.py            # show what would change
    python tools/clean_repository_injection.py --apply    # change the working tree

It uses the integrity check's own rules, so whatever the check (and so CI and Deploy) rejects,
this removes, or names for a person to look at when it cannot be removed safely:

- A loader file (an extensionless file such as `init`, the kind `node init` runs) that carries
  padded or obfuscated code is deleted outright.
- Any other file git already tracks is restored to its newest version in history that passes the
  check, which also undoes helper lines the payload added elsewhere in the file. The commits
  whose changes to that file are dropped are listed, so a person can redo any real edit.
- A file with no clean version in history has the code after a long run of whitespace cut off;
  the visible part of each line is kept.
- npm scripts that run a deleted loader (`node init && vite`) get that command removed.
- Files posing as fonts are deleted, as are VS Code task files that run on folder open.
- An obfuscated line in an ordinary source file is reported, never guessed at: it fails the run.

It only reads bytes and writes or deletes files. It never runs, imports or evaluates anything it
finds, so it is safe on an infected checkout. It does not commit: review `git diff` and commit the
cleanup yourself, so a person sees every removal.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Leave nothing behind in the checkout: git hooks run this on every pull.
sys.dont_write_bytecode = True


def _load_integrity_rules():
    # Loaded by path so it works under `python -I` and when imported as `tools.…` by pytest.
    path = Path(__file__).resolve().parent / "check_repository_integrity.py"
    spec = importlib.util.spec_from_file_location("check_repository_integrity", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


integrity = _load_integrity_rules()

# `node init`, `node ./init`, `node init.js`: one command inside an npm script.
NODE_COMMAND = re.compile(r"^\s*node\s+(?:\./)?(?P<target>[^\s&|;]+)\s*$")
SCRIPT_SEPARATOR = re.compile(r"\s*(&&|\|\||;)\s*")


@dataclass
class Plan:
    delete: dict[str, str] = field(default_factory=dict)
    """Path → why the whole file goes."""
    rewrite: dict[str, tuple[str, list[str]]] = field(default_factory=dict)
    """Path → (new text, what was removed)."""
    manual: list[str] = field(default_factory=list)
    """Problems that need a person, because no safe automatic fix exists."""

    @property
    def empty(self) -> bool:
        return not (self.delete or self.rewrite or self.manual)


def candidate_files(root: Path) -> list[str]:
    """Tracked files, plus new files git would pick up: an infection is often not committed yet."""
    output = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        check=True,
        capture_output=True,
    ).stdout
    return sorted({name for name in output.decode().split("\0") if name})


def git(root: Path, *arguments: str) -> bytes:
    return subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True).stdout


def is_clean(name: str, data: bytes) -> bool:
    if integrity.font_problem(Path(name), data):
        return False
    text = data.decode("utf-8", errors="replace")
    return not integrity.text_problems(name, text)


NEVER_CLEAN = "never-clean"
"""last_clean_version's answer for a file that was infected in every commit that ever had it."""


def last_clean_version(
    root: Path, name: str, limit: int = 200
) -> tuple[str, str, list[str]] | str | None:
    """The newest committed version of a file that passes the check.

    Returns (commit, text, the later commits whose changes to the file are dropped);
    NEVER_CLEAN when every version in history is infected, so the file was added by the
    injection; or None when history cannot tell.
    """
    try:
        revisions = git(root, "rev-list", f"--max-count={limit}", "HEAD", "--", name).split()
    except subprocess.CalledProcessError:
        return None  # No commits yet.
    dropped: list[str] = []
    for revision in (item.decode() for item in revisions):
        try:
            data = git(root, "show", f"{revision}:{name}")
        except subprocess.CalledProcessError:
            continue  # This commit deleted the file; look at the versions before it.
        if is_clean(name, data):
            try:
                return revision, data.decode("utf-8"), dropped
            except UnicodeDecodeError:
                return None
        dropped.append(
            git(root, "log", "-1", "--format=%h %ad %s", "--date=short", revision).decode().strip()
        )
    if revisions and len(revisions) < limit:
        return NEVER_CLEAN
    return None


def commits_adding(root: Path, name: str) -> set[str]:
    # -m: an injected merge can add files that neither parent has, and git log hides merge diffs.
    output = git(root, "log", "-m", "--diff-filter=A", "--format=%H", "HEAD", "--", name)
    return set(output.decode().split())


def module_names(name: str) -> set[str]:
    """The dotted names a Python file can be imported by: `utils.session`, `mechlab.utils.session`."""
    parts = list(Path(name).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    # At least two parts, so deleting `session.py` never touches an unrelated `import session`.
    return {".".join(parts[start:]) for start in range(len(parts) - 1)}


def without_imports(text: str, modules: set[str]) -> tuple[str, list[str]]:
    """Drops `import x` and `from x import y` lines for modules that were deleted."""
    if not modules:
        return text, []
    pattern = re.compile(
        r"^[ \t]*(?:import|from)[ \t]+(?:"
        + "|".join(re.escape(module) for module in sorted(modules, key=len, reverse=True))
        + r")(?![\w.])[^\n]*(?:\r?\n|$)",
        re.MULTILINE,
    )
    removed = [match.group(0).strip() for match in pattern.finditer(text)]
    return pattern.sub("", text), removed


def is_loader(name: str) -> bool:
    path = Path(name)
    if path.name.startswith(".") or path.suffix:
        return (
            False  # Dotfiles such as .gitignore are configuration: they are cleaned, not deleted.
        )
    return path.name not in {"Dockerfile", "Makefile", "LICENSE", "Caddyfile"}


def strip_padded_code(text: str) -> tuple[str, list[int]]:
    """Cuts each line at the start of a long whitespace run that hides code after it."""
    cleaned: list[str] = []
    changed: list[int] = []
    for number, line in enumerate(text.splitlines(keepends=True), start=1):
        match = integrity.PADDED_CODE.search(line)
        if match:
            ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
            line = line[: match.start("gap")].rstrip() + ending
            changed.append(number)
        cleaned.append(line)
    return "".join(cleaned), changed


def obfuscated_lines(text: str) -> list[int]:
    return [
        number
        for number, line in enumerate(text.splitlines(), start=1)
        if integrity.OBFUSCATION_MARKERS.search(line)
    ]


def without_loader_commands(command: str, loaders: set[str]) -> str:
    """Drops `node <loader>` commands from an npm script, keeping the rest of its chain."""
    parts = SCRIPT_SEPARATOR.split(command)
    commands, separators = parts[::2], parts[1::2]
    kept: list[str] = []
    for index, part in enumerate(commands):
        match = NODE_COMMAND.match(part)
        target = match.group("target").removesuffix(".js") if match else None
        if target in loaders:
            continue
        if kept:
            kept.append(separators[index - 1])
        kept.append(part.strip())
    return " ".join(kept)


def clean_package_scripts(name: str, text: str, deleted: set[str]) -> tuple[str, list[str]]:
    """Removes commands that run a deleted loader, editing only those strings in place."""
    try:
        scripts = json.loads(text).get("scripts", {})
    except (json.JSONDecodeError, AttributeError):
        return text, []
    folder = Path(name).parent
    # Loaders this package.json can reach by a relative path, as npm runs scripts from its folder.
    loaders = {
        Path(loader).relative_to(folder).as_posix()
        for loader in deleted
        if Path(loader).parent == folder
    }
    removed: list[str] = []
    for key, command in scripts.items():
        if not isinstance(command, str):
            continue
        cleaned = without_loader_commands(command, loaders)
        if cleaned == command:
            continue
        old = f"{json.dumps(key)}: {json.dumps(command)}"
        new = f"{json.dumps(key)}: {json.dumps(cleaned)}"
        if text.count(old) != 1:
            continue
        text = text.replace(old, new)
        removed.append(f'npm script "{key}": "{command}" → "{cleaned}"')
    return text, removed


def tracked(root: Path) -> set[str]:
    return {name for name in git(root, "ls-files", "-z").decode().split("\0") if name}


def plan_cleanup(root: Path = ROOT, names: list[str] | None = None) -> Plan:
    plan = Plan()
    names = candidate_files(root) if names is None else names
    in_git = tracked(root)
    texts: dict[str, str] = {}

    for name in names:
        if Path(name).name in integrity.SKIPPED_NAMES:
            continue
        path = root / name
        if not path.is_file() or path.is_symlink():
            continue
        data = path.read_bytes()
        font = integrity.font_problem(path, data)
        if font:
            plan.delete[name] = f"{font} (a disguised payload)"
            continue
        if name.startswith(integrity.VENDOR_PREFIXES):
            continue
        if not integrity.scanned_as_code(path) or b"\0" in data:
            continue
        text = data.decode("utf-8", errors="replace")
        texts[name] = text

        if name.startswith(".vscode/") and integrity.AUTO_RUN_TASK.search(text):
            plan.delete[name] = "VS Code task that runs when the folder is opened"
            continue
        if not integrity.text_problems(name, text):
            continue
        if is_loader(name):
            plan.delete[name] = "loader file carrying hidden code"
            continue
        restored = last_clean_version(root, name) if name in in_git else None
        if restored == NEVER_CLEAN:
            plan.delete[name] = "added by injected commits: no clean version ever existed"
            continue
        if restored:
            revision, clean_text, dropped = restored
            texts[name] = clean_text
            changes = [f"restored the newest clean version, from commit {revision[:7]}"]
            changes += [f"drops this commit's changes to the file: {commit}" for commit in dropped]
            plan.rewrite[name] = (clean_text, changes)
            continue
        cleaned, stripped = strip_padded_code(text)
        still_obfuscated = obfuscated_lines(cleaned)
        if stripped:
            plan.rewrite[name] = (
                cleaned,
                [f"line {n}: code hidden after whitespace padding" for n in stripped],
            )
        for number, line in enumerate(cleaned.splitlines(), start=1):
            if len(line) > integrity.LONG_LINE and number not in still_obfuscated:
                plan.manual.append(
                    f"{name}: line {number}: {len(line)} characters long; check it by hand"
                )
        for number in still_obfuscated:
            plan.manual.append(
                f"{name}: line {number}: obfuscated JavaScript in a source file; "
                "remove it by hand or restore the file from a clean commit"
            )

    # Empty files the same commits added next to a deleted module, such as its `__init__.py`.
    for name in list(plan.delete):
        if name not in in_git or not name.endswith(".py"):
            continue
        added_with = commits_adding(root, name)
        for sibling in names:
            path = root / sibling
            if (
                sibling not in plan.delete
                and sibling in in_git
                and Path(sibling).parent == Path(name).parent
                and path.is_file()
                and path.stat().st_size == 0
                and commits_adding(root, sibling) & added_with
            ):
                plan.delete[sibling] = f"empty file added together with {name}"

    deleted = set(plan.delete)
    modules = set().union(*(module_names(name) for name in deleted if name.endswith(".py")))
    for name, text in texts.items():
        if name in deleted or not name.endswith(".py"):
            continue
        current = plan.rewrite.get(name, (text, []))
        cleaned, removed = without_imports(current[0], modules)
        if removed:
            changes = [f"removed import of a deleted module: {line}" for line in removed]
            plan.rewrite[name] = (cleaned, current[1] + changes)

    for name, text in texts.items():
        if Path(name).name != "package.json" or name in deleted:
            continue
        current = plan.rewrite.get(name, (text, []))
        cleaned, removed = clean_package_scripts(name, current[0], deleted)
        if removed:
            plan.rewrite[name] = (cleaned, current[1] + removed)
    return plan


def apply_cleanup(plan: Plan, root: Path = ROOT) -> None:
    for name in plan.delete:
        (root / name).unlink()
    for name, (text, _) in plan.rewrite.items():
        # Keep the file's own bytes for everything that was not removed.
        (root / name).write_bytes(text.encode("utf-8"))


def report(plan: Plan, applied: bool) -> None:
    verb = "Deleted" if applied else "Would delete"
    for name, reason in plan.delete.items():
        print(f"{verb} {name}: {reason}")
    verb = "Cleaned" if applied else "Would clean"
    for name, (_, changes) in plan.rewrite.items():
        print(f"{verb} {name}:")
        for change in changes:
            print(f"  - {change}")
    for problem in plan.manual:
        print(f"Needs a person: {problem}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--apply", action="store_true", help="change the working tree")
    arguments = parser.parse_args(argv)

    plan = plan_cleanup()
    if plan.empty:
        print("No injected code found.")
        return 0
    report(plan, applied=arguments.apply)
    if not arguments.apply:
        print("\nNothing changed. Run again with --apply to remove it.")
        return 1
    apply_cleanup(plan)
    print("\nReview with `git status` and `git diff`, then commit the cleanup.")
    if plan.manual:
        return 1
    # The same check CI and Deploy run decides whether the cleanup is complete.
    return integrity.main()


if __name__ == "__main__":
    raise SystemExit(main())
