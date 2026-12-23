# LLM Model Card Program

A definitive, standards-anchored template system for documenting large language
models — released in Word, Excel, Markdown, and JSON, all generated from a single
YAML master so every format stays in sync. Anchored to Mitchell et al. (2019),
the Hugging Face model card spec, NIST AI RMF 1.0 and AI 600-1, ISO/IEC 42001 and
23894, and the EU AI Act (Annex XI/XII for the model itself, with an optional
Annex IV addendum if the model is embedded in a high-risk system). See
`Model_Card_Program_Design_Record.docx` for the full standards basis and design
rationale.

## Where this is published

Axiom Verity, an independent AI governance research lab, describes this template system and the governance problem it addresses: [Model-Card](https://axiom-verity.com/projects/model-card).

## Start Here, By Role

**Completing a card for your own model.** Copy `model-card.instance.yaml` (or,
if you'd rather work in a spreadsheet, `Model-Card-Workbook-Template.xlsx`) and
follow `Completion_Instructions_Guide.docx` — it covers who owns which section,
the lifecycle-gate schedule, and a worked example. Every field also carries its
own inline guidance as YAML comments (or Excel cell comments), so you rarely need
to leave the template itself.

**Reviewing a card for risk or governance.** Start with
`Model_Card_Program_Design_Record.docx` for the program's standards basis and
governance model, then `Reconciled_Field_Dictionary.docx` and
`Standards-Traceability-Matrix.xlsx` for field-by-field detail and citations.

**Providing independent assurance, or auditing a completed card.**
`Assurance_and_Quality_Checklist.docx` (or `.xlsx`) is the review instrument —
distinct from the named section reviewers on the card itself. Optionally run an
LLM-assisted first pass using `LLM_Review_Prompt_Library.md` (tool-agnostic —
works with any LLM) and `scripts/assure.py`, then log the outcome in the card's
own `assurance` section.

**Integrating a model downstream, or reading a public card.** Look for that
model's `*.card.md` or `*.card.public.json` — the public-safe render, generated
by `scripts/build.py`, containing only fields tagged `public` in the schema.

## What's In This Repository

| File | Purpose |
|---|---|
| `model-card.schema.json` | The master contract — every field's type, requirement status, standard citation, and visibility tag. The single source of truth. |
| `model-card.instance.yaml` | The fillable master template. Copy it once per model. |
| `Model-Card-Workbook-Template.xlsx` | The same blank template as a guided Excel workbook, for reviewers who prefer not to edit YAML. |
| `Completion_Instructions_Guide.docx` | Standalone process guide: ownership, lifecycle gates, worked example, definition of done. |
| `Reconciled_Field_Dictionary.docx` | Field-by-field reference, with every standard citation and visibility tag. |
| `Standards-Traceability-Matrix.xlsx` | Row-per-field map from every schema field to the standard clause(s) it satisfies, plus a reverse index by standard. |
| `Assurance_and_Quality_Checklist.docx` / `.xlsx` | Independent review instrument — a four-point rating per section plus targeted red-flag questions. |
| `LLM_Review_Prompt_Library.md` | Five tool-agnostic prompts for an LLM-assisted first pass over a completed card. |
| `Model_Card_Program_Design_Record.docx` | Program purpose, standards basis, design principles, and governance model. |
| `Model_Card_Program_Enhancement_Plan.docx` | The plan behind the assurance/validation additions in schema v1.1.0, kept for reference. |
| `scripts/build.py` | Renders Word, Excel, Markdown, and JSON from any filled YAML instance. |
| `scripts/validate.py` | Validates a filled instance against the schema. |
| `scripts/assure.py` | Assembles a filled instance into ready-to-paste LLM review prompts, and writes assurance findings back into the instance. |
| `examples/` | Two worked examples — see below. |
| `CHANGELOG.md` | What changed, by schema version. |
| `LICENSE_AND_USAGE.md` | Usage terms for this toolkit. |

## How It Works

`model-card.schema.json` is the single source of truth. You fill in one YAML
instance per model, conforming to that schema. Every other format — Word, Excel,
Markdown, public JSON, full JSON — is *generated* from that instance by
`scripts/build.py`. Never hand-edit a generated Word/Excel/Markdown file; edit
the YAML and re-render, or the next build will silently overwrite your change.

```
model-card.schema.json  (the contract)
        │
        ▼
your-model.instance.yaml  (what you actually fill in)
        │
        ▼
scripts/build.py  ──►  *.card.docx, *.card.xlsx, *.card.md, *.card.json, *.card.public.json
```

## Quick Start

On Windows the command is `python` rather than `python3`.

```bash
# 1. Validate a filled instance against the schema
python3 scripts/validate.py instances/your-model.instance.yaml

# 2. Render it into Word, Excel, Markdown, and JSON
python3 scripts/build.py instances/your-model.instance.yaml --out-dir instances/rendered

# 3. Prepare tool-agnostic LLM review prompts for an assurance pass
python3 scripts/assure.py prepare instances/your-model.instance.yaml --out-dir instances/rendered/assurance_prompts

# 4. After the checklist and/or LLM review are complete, record the findings
python3 scripts/assure.py record instances/your-model.instance.yaml assurance_update.yaml
```

## Examples

`examples/` contains two complete worked examples, deliberately chosen to
exercise different parts of the schema:

- **SupportTriage-7B** — an internal, fine-tuned, Tier 2 support-ticket triage
  model. Straightforward lifecycle, HITL oversight, no high-risk-system
  addendum.
- **OpenReason-13B** — a publicly released, pretrained-from-scratch, Tier 3
  general-purpose model, with substantive red-team and subgroup evaluation
  results, an active high-risk-system addendum documenting a known downstream
  integration, and a completed assurance review with `assurance_status:
  Cleared with conditions`.

Each is provided as a filled YAML instance plus its rendered Word, Excel,
Markdown, and public/full JSON outputs.

## Versioning

The schema is versioned independently of any individual model's card. See
`CHANGELOG.md` for what changed at each schema version. Schema changes that add
fields don't retroactively invalidate existing instances — they're expected to
be adopted at each model's next scheduled review.
