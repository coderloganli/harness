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


def run_dependency_checks() -> list[dict]:
    """Run dependency-unused checks based on detected project type.

    Auto-detects the project stack by looking for marker files
    (Cargo.toml, package.json, etc.) and runs the appropriate tool.
    """
    results: list[dict] = []

    # Rust: cargo machete
    if (REPO_ROOT / "Cargo.toml").exists():
        result = run_check(["cargo", "machete"], "cargo-machete")
        if result["passed"] is False and "no such command" in (result["output"] or ""):
            result["passed"] = None
            result["output"] = "cargo-machete is not installed (optional: cargo install cargo-machete)."
        results.append(result)

    # Node.js: depcheck (only if installed)
    if (REPO_ROOT / "package.json").exists():
        result = run_check(["npx", "--no", "depcheck"], "depcheck")
        if result["passed"] is None:
            result["output"] = "depcheck is not installed (optional: npm i -g depcheck)."
        results.append(result)

    # Go: go mod tidy check (built-in)
    if (REPO_ROOT / "go.mod").exists():
        result = run_check(["go", "mod", "verify"], "go-mod-verify")
        results.append(result)

    # If no stack detected, return a skip entry
    if not results:
        results.append({
            "label": "dependency-check",
            "passed": None,
            "output": "No supported project type detected (Cargo.toml/package.json/go.mod).",
        })

    return results


def build_report(linter_results: list[dict], dep_results: list[dict]) -> str:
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

    # --- Dependency checks ---
    lines.append("## Dependency Checks (unused dependencies)")
    lines.append("")

    for r in dep_results:
        total += 1
        if r["passed"] is None:
            lines.append(f"*{r['label']}: Skipped — {r['output']}*")
            lines.append("")
            skipped += 1
        elif r["passed"]:
            lines.append(f"**{r['label']}**: No unused dependencies detected.")
            lines.append("")
            passed += 1
        else:
            lines.append(f"**{r['label']}**: Potential unused dependencies found:")
            lines.append("")
            lines.append("```")
            lines.append(r["output"])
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

    print("Running dependency checks ...")
    dep_results = run_dependency_checks()

    report = build_report(linter_results, dep_results)

    # Write to file
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Report written to {REPORT_PATH}")
    print("")

    # Also print to stdout
    print(report)

    # Return non-zero only if any check actually failed (not skipped).
    any_failed = any(
        r["passed"] is False
        for r in linter_results + dep_results
    )
    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
