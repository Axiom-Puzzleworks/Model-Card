#!/usr/bin/env python3
"""
Validate a model card instance (YAML or JSON) against model-card.schema.json.

Usage:
    python3 validate.py <instance.yaml|instance.json> [--schema model-card.schema.json]

Exits 0 and prints "VALID" if the instance satisfies every required field and type
in the schema. Exits 1 and lists every problem found otherwise — run this before
requesting review on any model card, not after.
"""
import argparse
import json
import sys

import yaml
from jsonschema import Draft7Validator


def load_instance(path):
    with open(path, encoding="utf-8") as f:
        if path.endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("instance", help="Path to a filled model card instance (.yaml or .json)")
    ap.add_argument("--schema", default="model-card.schema.json", help="Path to the schema (default: model-card.schema.json in the current directory)")
    args = ap.parse_args()

    with open(args.schema, encoding="utf-8") as f:
        schema = json.load(f)

    instance = load_instance(args.instance)

    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.path))

    if not errors:
        print(f"VALID — {args.instance} satisfies {args.schema}")
        sys.exit(0)

    print(f"INVALID — {len(errors)} problem(s) found in {args.instance}:\n")
    for e in errors:
        loc = ".".join(str(p) for p in e.path) or "(root)"
        print(f"  - {loc}: {e.message}")
    print(f"\nFix the fields above, then re-run this check before requesting review.")
    sys.exit(1)


if __name__ == "__main__":
    main()
