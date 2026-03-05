#!/usr/bin/env python3
"""
Entropy Report Generator

Runs all linter checks and cargo machete, then produces a Markdown
summary report with per-check status and an overall health score.

Output: stdout + entropy-report.md in the repository root.
"""

import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure UTF-8 output on all platforms.
os.environ["PYTHONUTF8"] = "1"

# Reconfigure stdout/stderr to UTF-8 so emoji/Unicode prints correctly
# even on Windows terminals with GBK or other non-UTF-8 default encodings.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent.parent
LINTER_DIR = REPO_ROOT / "scripts" / "linters"
VALIDATION_DIR = REPO_ROOT / "schemas" / "validation"
REPORT_PATH = REPO_ROOT / "entropy-report.md"

# Detect Python interpreter (same logic as lint-all.sh).
PYTHON = None
for candidate in ("python3", "python"):
    try:
        subprocess.run(
            [candidate, "-c", "import sys"],
            capture_output=True,
            timeout=10,
        )
        PYTHON = candidate
        break
    except (FileNotFoundError, subprocess.TimeoutExpired):
        continue


def run_check(cmd: list[str], label: str) -> dict:
    """Run a command and return its result dict."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            cwd=str(REPO_ROOT),
        )
        return {
            "label": label,
            "passed": result.returncode == 0,
            "output": (result.stdout + result.stderr).strip(),
        }
    except FileNotFoundError:
        return {
            "label": label,
            "passed": None,  # skipped
            "output": f"Command not found: {cmd[0]}",
        }
    except subprocess.TimeoutExpired:
        return {
            "label": label,
            "passed": False,
            "output": "Timed out after 120s",
        }


def collect_linter_results() -> list[dict]:
    """Discover and run every linter under scripts/linters/ and schemas/validation/."""
    results: list[dict] = []

    # Shell linters — use paths relative to REPO_ROOT so that bash on
    # Windows (Git Bash / MSYS2) can resolve them without drive-letter issues.
    if LINTER_DIR.is_dir():
        for script in sorted(LINTER_DIR.glob("*.sh")):
            label = script.stem
            rel = script.relative_to(REPO_ROOT).as_posix()
            results.append(run_check(["bash", rel], label))

    # Python linters
    if PYTHON and LINTER_DIR.is_dir():
        for script in sorted(LINTER_DIR.glob("*.py")):
            label = script.stem
            rel = script.relative_to(REPO_ROOT).as_posix()
            results.append(run_check([PYTHON, rel], label))

    # Schema validation scripts
    if PYTHON and VALIDATION_DIR.is_dir():
        for script in sorted(VALIDATION_DIR.glob("*.py")):
            label = script.stem
            rel = script.relative_to(REPO_ROOT).as_posix()
            results.append(run_check([PYTHON, rel], label))

    return results


def run_cargo_machete() -> dict:
    """Run cargo machete if available.

    cargo is usually installed but the machete subcommand may not be.
    In that case cargo exits non-zero with 'no such command' — treat
    this as skipped, not failed.
    """
    result = run_check(["cargo", "machete"], "cargo-machete")
    if result["passed"] is False and "no such command" in (result["output"] or ""):
        result["passed"] = None  # mark as skipped
        result["output"] = "cargo-machete is not installed."
    return result


def build_report(linter_results: list[dict], machete_result: dict) -> str:
    """Build the Markdown report string."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    total = 0
    passed = 0
    skipped = 0

    lines: list[str] = []
    lines.append("# Entropy Report")
    lines.append("")
    lines.append(f"**Date:** {now}")
    lines.append("")

    # --- Linter results table ---
    lines.append("## Linter Checks")
    lines.append("")
    lines.append("| Check | Status |")
    lines.append("|-------|--------|")

    for r in linter_results:
        total += 1
        if r["passed"] is None:
            icon = "SKIP"
            skipped += 1
        elif r["passed"]:
            icon = "PASS"
            passed += 1
        else:
            icon = "FAIL"
        lines.append(f"| {r['label']} | {icon} |")

    lines.append("")

    # --- cargo machete ---
    lines.append("## Cargo Machete (unused dependencies)")
    lines.append("")
    total += 1
    if machete_result["passed"] is None:
        lines.append("*Skipped — cargo-machete not installed.*")
        skipped += 1
    elif machete_result["passed"]:
        lines.append("No unused dependencies detected.")
        passed += 1
    else:
        lines.append("Potential unused dependencies found:")
        lines.append("")
        lines.append("```")
        lines.append(machete_result["output"])
        lines.append("```")

    lines.append("")

    # --- Health score ---
    scorable = total - skipped
    if scorable > 0:
        score = int((passed / scorable) * 100)
    else:
        score = 100  # nothing to check means healthy

    lines.append("## Health Score")
    lines.append("")
    lines.append(f"**{score}%** ({passed}/{scorable} checks passed, {skipped} skipped)")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    print("Collecting linter results ...")
    linter_results = collect_linter_results()

    print("Running cargo machete ...")
    machete_result = run_cargo_machete()

    report = build_report(linter_results, machete_result)

    # Write to file
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Report written to {REPORT_PATH}")
    print("")

    # Also print to stdout
    print(report)

    # Return non-zero only if any check actually failed (not skipped).
    any_failed = any(
        r["passed"] is False
        for r in linter_results + [machete_result]
    )
    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
