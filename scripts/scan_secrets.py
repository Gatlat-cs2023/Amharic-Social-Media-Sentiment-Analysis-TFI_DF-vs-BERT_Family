#!/usr/bin/env python3
"""Block commits that contain API keys or comment data.

    python scripts/scan_secrets.py            # staged files (used by the pre-commit hook)
    python scripts/scan_secrets.py --history  # every commit on every branch
    python scripts/scan_secrets.py --tree     # every tracked file

Exit code 1 = problem found.
"""
import re
import subprocess
import sys

PATTERNS = {
    "Google API key": re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),
    "GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[0-9A-Za-z_]{20,}"),
    "secret assignment": re.compile(
        r"(?i)\b(?:api[_-]?key|secret|token|passwd|password)\b\s*[:=]\s*['\"][^'\"\s]{16,}['\"]"
    ),
    "private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}
DATA_EXT = (".csv", ".tsv", ".jsonl", ".parquet", ".xlsx", ".xls")
DATA_ALLOWED_DIRS = ("config/",)  # only the public video list may be a CSV


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, errors="replace", check=True)
    return r.stdout


def bad_data_path(path):
    p = path.replace("\\", "/")
    if p.startswith("data/") and not p.endswith(".gitkeep"):
        return True
    return p.lower().endswith(DATA_EXT) and not p.startswith(DATA_ALLOWED_DIRS)


def scan_text(label, text):
    return [f"{label}: looks like a {name}" for name, rx in PATTERNS.items() if rx.search(text)]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--staged"
    problems = []
    if mode == "--history":
        names = git("log", "--all", "--name-only", "--pretty=format:").splitlines()
        for n in sorted({n for n in names if n}):
            if bad_data_path(n):
                problems.append(f"history contains data-like file: {n}")
        problems += scan_text("history", git("log", "--all", "-p", "--no-color"))
    elif mode == "--tree":
        for n in git("ls-files").splitlines():
            if bad_data_path(n):
                problems.append(f"tracked data-like file: {n}")
            else:
                problems += scan_text(n, open(n, encoding="utf-8", errors="ignore").read())
    else:
        for n in git("diff", "--cached", "--name-only", "--diff-filter=ACM").splitlines():
            if bad_data_path(n):
                problems.append(f"staged data-like file (comment data must never be committed): {n}")
            else:
                problems += scan_text(n, git("show", f":{n}"))
    if problems:
        print("BLOCKED:")
        for p in problems:
            print("  -", p)
        print("Unstage the file or remove the key. If a key was committed, revoke it in Google Cloud first.")
        return 1
    print("scan_secrets: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())