#!/usr/bin/env python3
"""
Contract Format Linter

Scans harness/contracts/*.md and checks:
- Required sections: 概述, 用户流程, 验收标准
- Forbidden sections: 技术设计, 实现步骤
"""

import os
import re
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent.parent
CONTRACTS_DIR = HARNESS_DIR / "contracts"

REQUIRED_SECTIONS = ["概述", "用户流程", "验收标准"]
FORBIDDEN_SECTIONS = ["技术设计", "实现步骤"]

SECTION_PATTERN = re.compile(r"^#{1,3}\s+(.+)", re.MULTILINE)


def check_contract(filepath: Path) -> list[str]:
    """Check a single contract file. Returns list of error messages."""
    errors = []
    content = filepath.read_text(encoding="utf-8", errors="replace")
    sections = [m.group(1).strip() for m in SECTION_PATTERN.finditer(content)]

    for required in REQUIRED_SECTIONS:
        if not any(required in s for s in sections):
            errors.append(
                f"  Missing required section: '{required}'\n"
                f"  Remediation: Add a '## {required}' section to the contract."
            )

    for forbidden in FORBIDDEN_SECTIONS:
        if any(forbidden in s for s in sections):
            errors.append(
                f"  Forbidden section found: '{forbidden}'\n"
                f"  Remediation: Remove the '{forbidden}' section. "
                f"Contracts must not contain technical design details."
            )

    return errors


def main() -> int:
    if not CONTRACTS_DIR.is_dir():
        print("No contracts/ directory found — skipping.")
        return 0

    contracts = list(CONTRACTS_DIR.glob("*.md"))
    # Skip TEMPLATE.md
    contracts = [c for c in contracts if c.name != "TEMPLATE.md"]

    if not contracts:
        print("No contracts found (excluding TEMPLATE.md) — skipping.")
        return 0

    total_errors = 0
    for contract in sorted(contracts):
        errors = check_contract(contract)
        if errors:
            print(f"FAIL: {contract.relative_to(HARNESS_DIR)}")
            for err in errors:
                print(err)
            total_errors += len(errors)
        else:
            print(f"PASS: {contract.relative_to(HARNESS_DIR)}")

    if total_errors > 0:
        print(f"\n{total_errors} error(s) found in contracts.")
        return 1

    print("\nAll contracts conform to format requirements.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
