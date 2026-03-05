#!/usr/bin/env python3
"""Schema-Model Consistency Check

Ensures every DB schema YAML file has a corresponding model source file.

Matching algorithm:
1. Take basename of schemas/db/<name>.yaml
2. Generate candidates: <name>.rs, singular form (strip trailing 's'), plural form (add 's')
3. Try to read 'table:' or 'table_name:' from YAML for additional candidates
4. Search in the models directory for any matching file

Adapts to project structure — override MODELS_DIR and FILE_EXT as needed.
"""

import os
import re
import sys


# --- Configuration: adjust these for your project ---
SCHEMAS_DIR = os.path.join("schemas", "db")
MODELS_DIR = os.path.join("services", "shared", "src", "models")
FILE_EXT = ".rs"  # Change to .py, .ts, .go etc.
# ----------------------------------------------------


def get_candidates(basename: str) -> set[str]:
    """Generate candidate filenames from a schema basename."""
    candidates = {basename + FILE_EXT}
    # Singular form (strip trailing 's')
    if basename.endswith("s") and len(basename) > 1:
        candidates.add(basename[:-1] + FILE_EXT)
    else:
        # Plural form (add 's')
        candidates.add(basename + "s" + FILE_EXT)
    return candidates


def read_table_name(filepath: str) -> str | None:
    """Try to extract table: or table_name: from a YAML file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                m = re.match(r'^(?:table|table_name)\s*:\s*["\']?(\w+)', line)
                if m:
                    return m.group(1)
    except (OSError, UnicodeDecodeError):
        pass
    return None


def main() -> int:
    if not os.path.isdir(SCHEMAS_DIR):
        print(f"✅ Schema-model consistency check passed ({SCHEMAS_DIR}/ not found, skipping).")
        return 0

    if not os.path.isdir(MODELS_DIR):
        print(f"✅ Schema-model consistency check passed ({MODELS_DIR}/ not found, skipping).")
        return 0

    model_files = set(os.listdir(MODELS_DIR))
    errors: list[str] = []

    for fname in sorted(os.listdir(SCHEMAS_DIR)):
        if not (fname.endswith(".yaml") or fname.endswith(".yml")):
            continue

        basename = os.path.splitext(fname)[0]
        candidates = get_candidates(basename)

        # Try YAML-internal table name
        table_name = read_table_name(os.path.join(SCHEMAS_DIR, fname))
        if table_name:
            candidates.update(get_candidates(table_name))

        if not candidates.intersection(model_files):
            errors.append(
                f"❌ Schema '{SCHEMAS_DIR}/{fname}' has no matching model in '{MODELS_DIR}/'. "
                f"Tried: {', '.join(sorted(candidates))}"
            )

    if errors:
        for e in errors:
            print(e)
        print()
        print(f"   REMEDIATION: Each DB schema must have a corresponding model file.")
        print(f"   Create a {FILE_EXT} file in {MODELS_DIR}/ for each missing schema.")
        print(f"   The model should define the type(s) representing the table.")
        print()
        print(f"Schema-model consistency check failed with {len(errors)} error(s).")
        return 1

    print("✅ Schema-model consistency check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
