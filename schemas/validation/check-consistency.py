#!/usr/bin/env python3
"""Schema-Model Consistency Check

Ensures every DB schema YAML file has a corresponding model source file.

Matching algorithm:
1. Take basename of schemas/db/<name>.yaml
2. Generate candidates: <name>.ext, singular form (strip trailing 's'), plural form (add 's')
3. Try to read 'table:' or 'table_name:' from YAML for additional candidates
4. Search in the models directory for any matching file

Auto-detects project stack by scanning for Cargo.toml, package.json, go.mod, etc.
Falls back to manual configuration below if auto-detection fails.
"""

import os
import re
import sys


# --- Fallback configuration (used when auto-detection fails) ---
SCHEMAS_DIR = os.path.join("schemas", "db")
MODELS_DIR = os.path.join("services", "shared", "src", "models")
FILE_EXT = ".rs"
# ---------------------------------------------------------------

# Stack detection: marker file -> (extension, candidate model directories)
_STACK_HINTS: dict[str, tuple[str, list[str]]] = {
    "Cargo.toml":      (".rs", ["services/shared/src/models", "src/models"]),
    "package.json":    (".ts", ["src/types", "src/models", "lib/models"]),
    "go.mod":          (".go", ["internal/domain", "internal/models", "pkg/models"]),
    "pyproject.toml":  (".py", ["src/models", "app/models"]),
    "setup.py":        (".py", ["src/models", "app/models"]),
}


def _auto_detect() -> tuple[str, str]:
    """Auto-detect MODELS_DIR and FILE_EXT from project markers."""
    for marker, (ext, dirs) in _STACK_HINTS.items():
        if os.path.exists(marker):
            for d in dirs:
                if os.path.isdir(d):
                    return d, ext
            # Marker found but model dir doesn't exist yet — return first candidate
            return dirs[0], ext
    return MODELS_DIR, FILE_EXT


def get_candidates(basename: str, ext: str = FILE_EXT) -> set[str]:
    """Generate candidate filenames from a schema basename."""
    candidates = {basename + ext}
    # Singular form (strip trailing 's')
    if basename.endswith("s") and len(basename) > 1:
        candidates.add(basename[:-1] + ext)
    else:
        # Plural form (add 's')
        candidates.add(basename + "s" + ext)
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
    models_dir, file_ext = _auto_detect()

    if not os.path.isdir(SCHEMAS_DIR):
        print(f"✅ Schema-model consistency check passed ({SCHEMAS_DIR}/ not found, skipping).")
        return 0

    if not os.path.isdir(models_dir):
        print(f"✅ Schema-model consistency check passed ({models_dir}/ not found, skipping).")
        return 0

    model_files = set(os.listdir(models_dir))
    errors: list[str] = []

    for fname in sorted(os.listdir(SCHEMAS_DIR)):
        if not (fname.endswith(".yaml") or fname.endswith(".yml")):
            continue

        basename = os.path.splitext(fname)[0]
        candidates = get_candidates(basename, file_ext)

        # Try YAML-internal table name
        table_name = read_table_name(os.path.join(SCHEMAS_DIR, fname))
        if table_name:
            candidates.update(get_candidates(table_name, file_ext))

        if not candidates.intersection(model_files):
            errors.append(
                f"❌ Schema '{SCHEMAS_DIR}/{fname}' has no matching model in '{models_dir}/'. "
                f"Tried: {', '.join(sorted(candidates))}"
            )

    if errors:
        for e in errors:
            print(e)
        print()
        print(f"   REMEDIATION: Each DB schema must have a corresponding model file.")
        print(f"   Create a {file_ext} file in {models_dir}/ for each missing schema.")
        print(f"   The model should define the type(s) representing the table.")
        print()
        print(f"Schema-model consistency check failed with {len(errors)} error(s).")
        return 1

    print("✅ Schema-model consistency check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
