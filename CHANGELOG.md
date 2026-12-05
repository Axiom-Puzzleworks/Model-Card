# Changelog

All notable changes to the LLM Model Card Program are recorded here. Version
numbers refer to `schema_version` in `model-card.schema.json`; the rest of the
toolkit (scripts, templates, and guidance documents) is versioned alongside it,
since they're all generated from or written against that schema.

## [1.1.1] — 2026-12-05

Tooling only. The schema is unchanged and `schema_version` stays at 1.1.0.

### Fixed

- `scripts/validate.py`, `scripts/build.py` and `scripts/assure.py` now read
  and write every file as UTF-8 explicitly, instead of using the platform
  default encoding. On Windows the default (cp1252) misread the em dash in
  the `## Prompt n — Name` headings of `LLM_Review_Prompt_Library.md`, so
  `assure.py prepare` failed with "found 0 prompt headings".
- `build.py` and `assure.py` write text outputs with LF line endings on every
  platform, so a build on Windows produces the same bytes as the committed
  files in `examples/`.

### Changed

- README Quick Start notes that on Windows the command is `python`, not
  `python3`.

## [1.1.0] — 2026-08-01

### Added

- `assurance` section in the schema: an independent review record — reviewer,
  review method, a per-section quality rating, an LLM-assisted review log with
  structured findings, residual concerns, and an overall status. Distinct from
  the named section reviewers in `ownership.reviewers`, who approve their own
  function's content; assurance checks the completed card as a whole.
- **Assurance & Quality Checklist** (Word + Excel) — a four-point rating
  (Not started / Inadequate / Adequate / Strong) per schema section, plus ten
  targeted red-flag questions covering substance-vs-boilerplate, risk/oversight
  consistency, mitigation-vs-residual-risk consistency, evaluation-disclosure
  honesty, and visibility-tag appropriateness.
- **LLM Review Prompt Library** (`LLM_Review_Prompt_Library.md`) — five
  tool-agnostic prompts for an LLM-assisted first pass: completeness &
  substance, internal consistency, standards sufficiency, disclosure safety,
  and red-team & bias adequacy. Not wired to any specific vendor or API.
- `scripts/assure.py` — a `prepare` command that assembles a filled instance
  into ready-to-paste versions of each prompt above, and a `record` command
  that writes a reviewer's findings back into the instance's `assurance`
  section, re-validating the result.
- Second worked example, **OpenReason-13B** (`examples/OpenReason-13B.*`) — a
  publicly released, pretrained-from-scratch, Tier 3 general-purpose model with
  substantive red-team and subgroup evaluation findings, an active
  high-risk-system addendum documenting a known downstream integration, and a
  completed assurance review (`assurance_status: Cleared with conditions`).
  Chosen to exercise schema paths the first example doesn't: `pretrain` rather
  than `fine-tune`, `Public` confidentiality, multiple languages, a non-empty
  `red_team_results`, and an active `high_risk_system_addendum`.
- `README.md` (this repository's front door, with role-based starting points),
  `CHANGELOG.md`, and `LICENSE_AND_USAGE.md`.

### Changed

- `model-card.instance.yaml`, `Model-Card-Workbook-Template.xlsx`, and
  `Standards-Traceability-Matrix.xlsx` regenerated from the updated schema to
  include the new assurance section (now 129 total fields, up from 110).
- `Completion_Instructions_Guide.docx` — added the assurance reviewer to the
  roles & responsibilities table, and an "Assurance review" gate to the
  lifecycle-gate schedule, positioned between pre-release approval and
  production deployment; added references to the two new companion artifacts.
- `Model_Card_Program_Design_Record.docx` — file manifest and section taxonomy
  updated for the new artifacts and the assurance section; the `examples/`
  entry updated to describe both worked examples.
- `Reconciled_Field_Dictionary.docx` — added Section 14, Assurance Review
  Record, with the same per-field citation format as the other 13 sections.
- `examples/SupportTriage-7B.instance.yaml` updated with a completed,
  lightweight assurance record (`assurance_status: Cleared`), demonstrating
  that an existing instance extends cleanly onto the new schema version without
  any other changes.

### Compatibility

Existing instances authored against schema_version 1.0.0 remain valid — the
`assurance` section is optional at schema level, consistent with the versioning
policy in `Completion_Instructions_Guide.docx` §9. Add an assurance review at
each model's next scheduled review rather than retroactively.

## [1.0.0] — 2026-08-01

Initial release of the LLM Model Card Program: `model-card.schema.json`,
`model-card.instance.yaml`, the Word/Excel/Markdown/JSON renderer
(`scripts/build.py`) and validator (`scripts/validate.py`),
`Completion_Instructions_Guide.docx`, `Reconciled_Field_Dictionary.docx`,
`Standards-Traceability-Matrix.xlsx`, `Model_Card_Program_Design_Record.docx`,
and the SupportTriage-7B worked example.
