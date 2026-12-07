"""Fail when tracked files show signs of injected or disguised code.

Guards against the infection removed in October 2026: obfuscated JavaScript hidden behind
long whitespace padding in config files, editor tasks that run on folder open, and
executable payloads disguised as font files. It only reads files, so it is safe to run
before any npm or Python tooling executes project code.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CODE_SUFFIXES = {
    ".cjs",
    ".css",
    ".html",
    ".js",
    ".json",
    ".jsx",
    ".mjs",
    ".ps1",
    ".py",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".yaml",
    ".yml",
}
# Collected Django static files are vendor code, so only the font check applies there: the
# October 2026 re-infection hid its payload in exactly that folder as a fake font.
VENDOR_PREFIXES = ("mechlab/staticfiles/",)
SKIPPED_NAMES = {"package-lock.json"}

# Code pushed off-screen by a run of whitespace on the same line. The December 2026 payload used
# exactly 199 spaces to slip under an earlier 200-space threshold, so the rule is deliberately
# far stricter: 40 or more whitespace characters of any kind (not only spaces and tabs) between
# code, or 200 before the first code on a line. Nothing hand-written in this repository comes
# close. `gap` is the whitespace itself, so the cleanup tool can cut the line there.
PADDED_CODE = re.compile(r"(?P<gap>(?<=\S)[^\S\r\n]{40,}|^[^\S\r\n]{200,})\S")
OBFUSCATION_MARKERS = re.compile(
    r"global\[['\"]!['\"]\]|\b_0x[0-9a-f]{4,}\b"
    # The string-array decoder javascript-obfuscator emits: parseInt(...)/(-0x..+..)
    r"|-parseFloat\(\w+\(0x[0-9a-f]+\)\)\s*/\s*\("
    # Its hex-arithmetic index maths, as in the December 2026 payload: parseInt of a hex literal,
    # or three or more hex literals chained by * and +.
    r"|parseInt\(\s*-?0x[0-9a-f]+\s*\)|(?:-?0x[0-9a-f]+\s*[*+]\s*){3,}",
    re.IGNORECASE,
)
# Hand-written source never needs a line this long; payloads are tens of thousands of characters.
LONG_LINE = 1500
# Whole-file signs of a loader that fetches the next stage and runs it, as in the December 2026
# Python backdoor that read JavaScript out of an Ethereum transaction and ran it with node.
# Each word is written with a character class so this file does not match its own rules.
BLOCKCHAIN_LOADER = re.compile(
    r"eth_getTransact[i]onByHash|getAddressTransact[i]ons|ethplor[e]r\.io|publicno[d]e\.com"
    r"|trongr[i]d\.io|bsc-datase[e]d|aptosla[b]s\.com",
    re.IGNORECASE,
)
DOWNLOADS = re.compile(
    r"urll[i]b\.request|urlop[e]n\(|\breques[t]s\.(?:get|post)\(|\bhttp[s]?\.(?:get|request)\("
    r"|\bax[i]os\b|XMLHttp[R]equest|\bfet[c]h\("
)
RUNS_CODE = re.compile(
    r"\bsubproce[s]s\b|child_proce[s]s|\bev[a]l\(|(?<![.\w])ex[e]c\(|new Functi[o]n\("
    r"|\bexecSyn[c]\(|\bspaw[n](?:Sync)?\(|os\.syst[e]m\(|os\.pop[e]n\("
)
FROM_HEX = re.compile(r"bytes\.fromh[e]x\(|Buffer\.fr[o]m\([^)]*['\"]hex['\"]")
AUTO_RUN_TASK = re.compile(r"[\"']runOn[\"']\s*:\s*[\"']folderOpen[\"']")

FONT_SIGNATURES = {
    ".woff": (b"wOFF",),
    ".woff2": (b"wOF2",),
    ".ttf": (b"\x00\x01\x00\x00", b"true", b"OTTO"),
    ".otf": (b"OTTO",),
}


def tracked_files() -> list[str]:
    output = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
    ).stdout
    return [name for name in output.decode().split("\0") if name]


def font_problem(path: Path, data: bytes) -> str | None:
    suffix = path.suffix.lower()
    if suffix == ".eot":
        # Embedded OpenType stores the magic number 0x504C at byte offset 34.
        return None if data[34:36] == b"LP" else "not a valid EOT font"
    signatures = FONT_SIGNATURES.get(suffix)
    if signatures is None:
        return None
    return None if data.startswith(signatures) else f"not a valid {suffix} font"


def text_problems(name: str, text: str) -> list[str]:
    problems = []
    for number, line in enumerate(text.splitlines(), start=1):
        if PADDED_CODE.search(line):
            problems.append(f"line {number}: code hidden after long whitespace padding")
        if OBFUSCATION_MARKERS.search(line):
            problems.append(f"line {number}: obfuscated JavaScript marker")
        if len(line) > LONG_LINE:
            problems.append(f"line {number}: {len(line)} characters long, a sign of hidden code")
    if BLOCKCHAIN_LOADER.search(text):
        problems.append("reads code from a blockchain transaction")
    if RUNS_CODE.search(text) and (DOWNLOADS.search(text) or FROM_HEX.search(text)):
        # Nothing in this repository both downloads and runs code; keep the two in separate
        # modules if a real need arises, so this stays a sign of a loader.
        problems.append("downloads or decodes code and runs it")
    if name.startswith(".vscode/") and AUTO_RUN_TASK.search(text):
        problems.append("editor task runs automatically when the folder is opened")
    return problems


def scanned_as_code(path: Path) -> bool:
    # Extensionless files are what `node init` ran in the second infection.
    return path.suffix.lower() in CODE_SUFFIXES or path.suffix == ""


def main() -> int:
    failures = []
    for name in tracked_files():
        if Path(name).name in SKIPPED_NAMES:
            continue
        path = ROOT / name
        if not path.is_file():
            continue
        data = path.read_bytes()
        problem = font_problem(path, data)
        if problem:
            failures.append(f"{name}: {problem}")
        if name.startswith(VENDOR_PREFIXES):
            continue
        if scanned_as_code(path) and b"\0" not in data:
            text = data.decode("utf-8", errors="replace")
            failures.extend(f"{name}: {problem}" for problem in text_problems(name, text))

    if failures:
        print("Repository integrity check failed:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1
    print("Repository integrity check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
