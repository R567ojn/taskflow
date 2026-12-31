"""Fail when a vulnerability exception has expired (policy: docs/security-policy.md)."""

import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

PATTERN = re.compile(r"#\s*expires:\s*(\d{4}-\d{2}-\d{2})")


def expired(text, today):
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        match = PATTERN.search(line)
        if match and date.fromisoformat(match.group(1)) < today:
            found.append((number, match.group(1), line.strip()))
    return found


def main(path=".trivyignore"):
    target = Path(path)
    if not target.exists():
        print("no exceptions file")
        return 0
    bad = expired(target.read_text(), datetime.now(timezone.utc).date())
    for number, when, line in bad:
        print(f"EXPIRED {when} (line {number}): {line}")
    if not bad:
        print("OK: no expired exceptions")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
