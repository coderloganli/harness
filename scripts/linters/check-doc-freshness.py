#!/usr/bin/env python3
"""Linter: Document Freshness Check

Scans harness .md files for an "Updated: <date>" header.
Warns if any document has not been updated within the last 30 days.

Scans: harness root .md files, harness/modules/, harness/contracts/
Skips: .template files (not yet initialized)

Uses only the Python standard library.
"""

import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent.parent
MAX_AGE_DAYS = 30
DATE_PATTERN = re.compile(r">\s*Updated:\s*(\d{4}-\d{2}-\d{2})")


def find_updated_date(filepath: str) -> str | None:
    """Extract the Updated: date from the first 10 lines of a markdown file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if i >= 10:
                    break
                match = DATE_PATTERN.search(line)
                if match:
                    return match.group(1)
    except (OSError, UnicodeDecodeError):
        pass
    return None


def collect_md_files(harness_dir: Path) -> list[str]:
    """Collect .md files to check from harness directory."""
    files = []

    # Root-level .md files (skip .template files — not yet initialized)
    for f in sorted(harness_dir.glob("*.md")):
        if f.suffix == ".md" and not f.name.endswith(".template"):
            files.append(str(f))

    # Subdirectories: modules/, contracts/
    for subdir in ("modules", "contracts"):
        d = harness_dir / subdir
        if d.is_dir():
            for f in sorted(d.glob("*.md")):
                if f.name == "TEMPLATE.md":
                    continue
                files.append(str(f))

    return files


def main() -> int:
    if not HARNESS_DIR.is_dir():
        print("✅ Document freshness check passed (harness directory not found, skipping).")
        return 0

    md_files = collect_md_files(HARNESS_DIR)
    if not md_files:
        print("✅ Document freshness check passed (no documents to check).")
        return 0

    today = datetime.now()
    threshold = today - timedelta(days=MAX_AGE_DAYS)
    warnings: list[str] = []
    missing_date: list[str] = []

    for filepath in md_files:
        date_str = find_updated_date(filepath)

        if date_str is None:
            missing_date.append(filepath)
            continue

        try:
            updated = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            warnings.append(
                f"⚠️  {filepath} has invalid date format: '{date_str}' (expected YYYY-MM-DD)"
            )
            continue

        age_days = (today - updated).days
        if updated < threshold:
            warnings.append(
                f"⚠️  {filepath} last updated {age_days} days ago ({date_str}). "
                f"Please verify content is still accurate and update the date."
            )

    if missing_date:
        print(f"ℹ️  {len(missing_date)} doc(s) without 'Updated:' header (not scored):")
        for f in missing_date:
            print(f"   - {f}")
        print()

    if warnings:
        for w in warnings:
            print(w)
        print()
        print(f"   REMEDIATION: Review each flagged document. If content is still accurate,")
        print(f"   update the 'Updated: YYYY-MM-DD' line. If content is outdated, revise it.")
        print()
        print(f"Document freshness check: {len(warnings)} warning(s).")
        return 0

    print("✅ Document freshness check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
