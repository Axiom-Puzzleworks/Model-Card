#!/usr/bin/env python3
"""
Assurance companion to build.py and validate.py.

Two things this script does, neither of which requires a specific LLM vendor or
API:

  prepare   Validates the instance, then assembles it into each of the five
            prompts in LLM_Review_Prompt_Library.md, writing one ready-to-paste
            file per prompt. Take each file, paste it into whatever LLM you have
            access to, and record the results.

  record    Merges a reviewer's findings (checklist scores, LLM-review summary,
            residual concerns, overall status) into the instance's assurance
            section, then re-validates the result so a bad merge can't silently
            produce an invalid instance.

Usage:
    python3 assure.py prepare <instance.yaml> [--schema model-card.schema.json]
                       [--prompt-library LLM_Review_Prompt_Library.md] [--out-dir assurance_prompts]

    python3 assure.py record <instance.yaml> <assurance_update.yaml>
                       [--schema model-card.schema.json] [--out <instance.yaml>]

assurance_update.yaml is a small file matching the shape of the schema's
assurance section, e.g.:

    reviewer_name: "Jordan Lee"
    review_date: "2026-08-01"
    review_method: ["Structured checklist", "LLM-assisted review"]
    section_ratings:
      - section: risk_and_controls
        rating: Adequate
        notes: "Mitigations proportionate to residual rating."
    llm_review:
      completed: true
      tool_used: "reviewer's own LLM of choice"
      findings:
        - prompt: "Internal consistency"
          field_path: "human_oversight.oversight_level"
          severity: Low
          finding: "..."
          recommendation: "..."
      summary: "One outstanding finding, resolved by adding a HOTL control."
    residual_concerns: "None outstanding."
    assurance_status: Cleared

record replaces the instance's assurance section wholesale with this content —
it does not attempt a field-by-field merge, so supply the complete section each
time (copy the previous assurance block out of the instance first if you want to
extend rather than replace it).
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft7Validator


# --------------------------------------------------------------------------- #
# Shared helpers
# --------------------------------------------------------------------------- #

def load_schema(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_instance(path):
    with open(path, encoding="utf-8") as f:
        if path.endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def validate(schema, instance, label):
    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.path))
    if errors:
        print(f"INVALID — {len(errors)} problem(s) found in {label}:\n")
        for e in errors:
            loc = ".".join(str(p) for p in e.path) or "(root)"
            print(f"  - {loc}: {e.message}")
        return False
    print(f"VALID — {label} satisfies the schema")
    return True


# --------------------------------------------------------------------------- #
# prepare
# --------------------------------------------------------------------------- #

def parse_prompt_library(md_text):
    """Extract (name, prompt_text) pairs from LLM_Review_Prompt_Library.md, in order."""
    names = re.findall(r"^## Prompt \d+ — (.+)$", md_text, re.MULTILINE)
    # Anchor on the "**Prompt text:**" label that immediately precedes each prompt's
    # own fenced block — this avoids ambiguity with the indented JSON example block
    # in the "How to Use" section, which is also fenced but is not itself a prompt.
    prompt_blocks = re.findall(r"\*\*Prompt text:\*\*\n\n```\n(.*?)\n```", md_text, re.DOTALL)
    if len(names) != len(prompt_blocks):
        raise ValueError(
            f"Prompt library parsing mismatch: found {len(names)} prompt headings but "
            f"{len(prompt_blocks)} candidate prompt blocks. Check LLM_Review_Prompt_Library.md "
            f"hasn't changed structure."
        )
    return list(zip(names, prompt_blocks))


def cmd_prepare(args):
    schema = load_schema(args.schema)
    instance = load_instance(args.instance)

    if not validate(schema, instance, args.instance):
        print("\nFix the instance before preparing assurance prompts — an invalid instance "
              "will only produce noisy or misleading LLM findings.")
        sys.exit(1)

    lib_path = Path(args.prompt_library)
    if not lib_path.exists():
        print(f"Prompt library not found at {lib_path}. Pass --prompt-library if it's elsewhere.")
        sys.exit(1)
    prompts = parse_prompt_library(lib_path.read_text(encoding="utf-8"))

    instance_text = Path(args.instance).read_text(encoding="utf-8")
    is_yaml = args.instance.endswith((".yaml", ".yml"))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    written = []
    for name, prompt_text in prompts:
        slug = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()
        filled = prompt_text.replace(
            "<paste model-card.instance.yaml or a rendered *.card.json here>",
            instance_text,
        ).replace(
            "<paste model-card.instance.yaml (preferred, for visibility comments) or the full\ninstance JSON here>",
            instance_text,
        ).replace(
            "<paste model-card.instance.yaml or a rendered *.card.json here, plus any\nx-standardRefs/description context you want the reviewer to check against>",
            instance_text + ("\n\n(No separate schema/matrix excerpt supplied — the instance above "
                              "is the primary input for this check.)"),
        )
        p = out_dir / f"{slug}.prompt.txt"
        p.write_text(filled, encoding="utf-8", newline="\n")
        written.append(p)

    print(f"\nWrote {len(written)} ready-to-paste prompt file(s) to {out_dir}/:")
    for p in written:
        print(f"  - {p}")
    print(
        "\nPaste each file into an LLM of your choice, review its findings, then log the "
        "results in the Assurance & Quality Checklist and/or `assure.py record`."
    )


# --------------------------------------------------------------------------- #
# record
# --------------------------------------------------------------------------- #

def cmd_record(args):
    schema = load_schema(args.schema)
    instance = load_instance(args.instance)
    update = load_instance(args.update)

    if not isinstance(update, dict):
        print(f"{args.update} must contain a mapping matching the assurance section shape.")
        sys.exit(1)

    instance["assurance"] = update

    if not validate(schema, instance, "updated instance"):
        print("\nThe assurance_update file produced an invalid instance — check it against "
              "the assurance section in model-card.schema.json and try again. Nothing was written.")
        sys.exit(1)

    out_path = args.out or args.instance
    if args.instance.endswith((".yaml", ".yml")) or (args.out and args.out.endswith((".yaml", ".yml"))):
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(instance, f, sort_keys=False, allow_unicode=True, width=100)
    else:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(instance, f, indent=2, ensure_ascii=False)

    print(f"\nWrote assurance findings into {out_path}.")
    status = update.get("assurance_status", "(not set)")
    print(f"assurance_status is now: {status}")
    if status not in ("Cleared", "Cleared with conditions"):
        print("Note: this does not clear the card. ownership.approval.status should not be set "
              "to Approved until assurance_status reflects a completed, cleared review.")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    p_prepare = sub.add_parser("prepare", help="Assemble the instance into ready-to-paste LLM review prompts")
    p_prepare.add_argument("instance")
    p_prepare.add_argument("--schema", default="model-card.schema.json")
    p_prepare.add_argument("--prompt-library", default="LLM_Review_Prompt_Library.md")
    p_prepare.add_argument("--out-dir", default="assurance_prompts")
    p_prepare.set_defaults(func=cmd_prepare)

    p_record = sub.add_parser("record", help="Write a reviewer's assurance findings into the instance")
    p_record.add_argument("instance")
    p_record.add_argument("update", help="Path to a YAML/JSON file matching the assurance section shape")
    p_record.add_argument("--schema", default="model-card.schema.json")
    p_record.add_argument("--out", default=None, help="Output path (default: overwrite the instance in place)")
    p_record.set_defaults(func=cmd_record)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
