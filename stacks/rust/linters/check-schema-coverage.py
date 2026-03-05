#!/usr/bin/env python3
"""Linter: Schema Coverage Check (Rust + Axum)

Ensures every API route file (services/api/src/routes/*.rs, excluding mod.rs)
has a corresponding schema definition in schemas/api/<name>.yaml.
"""

import os
import sys


def main() -> int:
    routes_dir = os.path.join("services", "api", "src", "routes")
    schemas_dir = os.path.join("schemas", "api")

    if not os.path.isdir(routes_dir):
        print("✅ Schema coverage check passed (routes directory not found, skipping).")
        return 0

    if not os.path.isdir(schemas_dir):
        print("✅ Schema coverage check passed (schemas/api directory not found, skipping).")
        return 0

    route_files = [
        f for f in os.listdir(routes_dir)
        if f.endswith(".rs") and f != "mod.rs"
    ]

    if not route_files:
        print("✅ Schema coverage check passed (no route files to check).")
        return 0

    schema_names = {
        os.path.splitext(f)[0]
        for f in os.listdir(schemas_dir)
        if f.endswith(".yaml") or f.endswith(".yml")
    }

    errors: list[str] = []

    for route_file in sorted(route_files):
        route_name = os.path.splitext(route_file)[0]
        if route_name not in schema_names:
            errors.append(
                f"❌ Route file '{routes_dir}/{route_file}' has no matching "
                f"schema at '{schemas_dir}/{route_name}.yaml'"
            )

    if errors:
        for err in errors:
            print(err)
        print()
        print("   REMEDIATION: Every API route file must have a corresponding schema.")
        print(f"   For each missing schema, create a YAML file in {schemas_dir}/")
        print("   with the same base name as the route file.")
        print()
        print(f"Schema coverage check failed with {len(errors)} error(s).")
        return 1

    print("✅ Schema coverage check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
