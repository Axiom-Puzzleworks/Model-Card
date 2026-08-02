# LLM Review Prompt Library

Five prompts for running an LLM-assisted first pass over a completed model card
instance, each targeting one failure mode that schema validation (`scripts/validate.py`)
cannot catch. Schema validation confirms fields are present and correctly typed;
these prompts ask a different question — is the content actually any good.

**Tool-agnostic by design.** These prompts are not wired to a specific vendor or
API. Paste the prompt and the instance into any LLM you have access to — a chat
interface, an API call, a coding assistant with file access. Nothing here assumes
a particular provider.

**A first pass, not a verdict.** An LLM-assisted review surfaces candidates for a
human to judge; it does not clear a card on its own. Log what you ran and what it
found in Section 4 of the [Assurance & Quality Checklist](Assurance_and_Quality_Checklist.docx),
and record the same in the instance's `assurance.llm_review` fields (or let
`scripts/assure.py` do that for you — see its `--help`). The checklist and human
judgment are what actually clear a card; this library is an aid to both.

## How to Use Each Prompt

1. Have the completed instance ready as YAML or JSON (`model-card.instance.yaml`,
   or a rendered `*.card.json`).
2. Copy the prompt text for the check you want to run.
3. Paste the prompt into your LLM of choice, followed by the instance content (or
   attach/paste the file, if your tool supports it).
4. Every prompt asks for output in the same structured format, matching
   `assurance.llm_review.findings` in the schema, so results are easy to read and
   easy to carry back into the instance:

   ```json
   [
     {
       "prompt": "<one of the five prompt names below>",
       "field_path": "<dotted path, e.g. risk_and_controls.residual_risk_rating>",
       "severity": "Info | Low | Medium | High",
       "finding": "<what was flagged>",
       "recommendation": "<what the reviewer should do about it, if anything>"
     }
   ]
   ```

5. Review every finding yourself before acting on it. LLMs miscalibrate severity
   and occasionally flag things that are fine — that is expected of a first pass,
   not a defect in the process.

---

## Prompt 1 — Completeness & Substance

**What it checks:** fields that are technically filled but generic, templated, or
too thin to mean anything for this specific model — the failure mode schema
validation is structurally blind to, since a placeholder sentence is still a
valid string.

**Inputs to provide:** the completed instance (YAML or JSON).

**Prompt text:**

```
You are reviewing a completed LLM model card for substance, not structure. Every
field below is already present and correctly typed — a separate tool has already
checked that. Your job is different: for each free-text or narrative field, judge
whether the content is actually specific to THIS model, or whether it reads as
generic boilerplate that could be pasted into any other model's card unchanged
without anyone noticing.

Pay particular attention to: model_identity fields, intended_use.purpose_description,
risk_and_controls.impact_assessment, risk_and_controls.limitations,
evaluation.evaluation_gaps, and monitoring.retirement_criteria — these are the
fields most often filled with a single generic sentence.

For each field you judge to be generic, templated, or too thin to be useful, report
a finding. Do not report fields that are genuinely specific and substantive, even
if brief — brevity is not the same failure as genericness.

Output a JSON array of findings, each with exactly these keys:
- prompt: "Completeness & substance"
- field_path: dotted path to the field, e.g. "risk_and_controls.limitations"
- severity: "Info" for stylistic thinness, "Low" for a field that's borderline
  generic, "Medium" for a field that reads as templated, "High" for a field a
  reader could not distinguish from any other card's
- finding: what specifically makes it generic or thin
- recommendation: what would make it specific to this model

Here is the instance:

<paste model-card.instance.yaml or a rendered *.card.json here>
```

---

## Prompt 2 — Internal Consistency

**What it checks:** fields that should agree with each other but were filled in
independently and may not — the card can be schema-valid while quietly
contradicting itself.

**Inputs to provide:** the completed instance (YAML or JSON).

**Prompt text:**

```
You are checking a completed LLM model card for internal consistency. Each of the
following pairs (or small groups) of fields should logically agree with each
other. Check each one and report any that don't.

1. model_identity.risk_tier vs. human_oversight.oversight_level — a risk_tier of
   "Tier 3" or "Tier 4" should rarely pair with an oversight_level of "HIC" alone,
   without HITL or HOTL controls also present somewhere in
   human_oversight.runtime_guardrails.
2. risk_and_controls.residual_risk_rating vs. risk_and_controls.applied_mitigations
   — a residual_risk_rating of "Low" or "Moderate" paired with an empty or
   minimal applied_mitigations list is inconsistent; the mitigations listed should
   plausibly justify the residual rating claimed.
3. intended_use.out_of_scope_use and intended_use.prohibited_uses vs.
   intended_use.intended_user_population — check whether the out-of-scope and
   prohibited uses listed are actually consistent with who the model is meant for;
   flag anything that seems to contradict the stated user population.
4. evaluation.evaluation_gaps vs. evaluation.benchmark_results and
   evaluation.domain_specific_metrics — does evaluation_gaps honestly reflect
   what is and isn't covered by the benchmarks and metrics actually reported, or
   does it claim gaps that are actually covered (or omit gaps that clearly exist)?
5. pedigree.modification_type vs. pedigree.base_models — if modification_type is
   anything other than "pretrain", base_models should be populated; if it is
   "pretrain", base_models should be empty or absent.
6. intended_use.intended_user_population vs. model_identity.risk_tier — if
   "Vulnerable Populations" is included, risk_tier below "Tier 3" is worth
   flagging as a possible mismatch.
7. high_risk_system_addendum.applicable vs. the rest of that section — if
   applicable is true, the remaining fields in that section should not be empty;
   if applicable is false, they should be.

Output a JSON array of findings, each with exactly these keys:
- prompt: "Internal consistency"
- field_path: the primary field path the inconsistency centers on
- severity: "Info" for a minor mismatch worth a note, "Low" for a mismatch that
  needs a one-line clarification, "Medium" for a mismatch that could mislead a
  reviewer, "High" for a mismatch that could mislead a regulator or downstream
  integrator relying on this card
- finding: what doesn't line up, citing both fields involved
- recommendation: which field should change, and to what

Here is the instance:

<paste model-card.instance.yaml or a rendered *.card.json here>
```

---

## Prompt 3 — Standards Sufficiency

**What it checks:** whether a field's content actually satisfies the standard
clause cited against it in the schema (`x-standardRefs`), not just that
something is present in the field.

**Inputs to provide:** the completed instance, plus the relevant rows from
`Standards-Traceability-Matrix.xlsx` (Field-Level Matrix tab) for the fields you
want checked — or the schema itself, since every field's `x-standardRefs` and
`description` are inline.

**Prompt text:**

```
You are checking whether specific fields in a completed LLM model card actually
satisfy the standard or clause cited against them, not merely whether the field
has content. For each field-standard pair below, read the field's value, read
what the cited clause requires (a short description follows each citation), and
judge whether the content genuinely addresses that requirement.

Check these fields specifically:
- training_record.energy_consumption, cited against EU AI Act Annex XI §2(e)
  (energy consumption, known or estimated) — does it give a real figure or
  estimate, or is it empty/zero with no rationale?
- evaluation.safety_evaluations, cited against EU AI Act Annex XI §2.1 and NIST AI
  600-1 pre-deployment testing — do the reported figures reflect an actual
  adversarial/safety evaluation, or generic placeholders?
- evaluation.red_team_results, cited against EU AI Act Annex XI §2.2 — if the
  model's risk_tier is "Tier 3" or "Tier 4", is this field populated with real
  findings, not an empty array?
- data_provenance.ip_clearance, cited against EU AI Act Annex XI §2(c) — does
  rights_basis name an actual legal basis, and does cleared reflect a real
  completed review rather than a default true/false?
- risk_and_controls.impact_assessment, cited against ISO/IEC 42005 and ISO/IEC
  23894 — does it address algorithmic discrimination, privacy, and
  fundamental-rights impact specifically, or speak only in generalities?
- monitoring.incident_reporting_process, cited against EU AI Act Article 55 — if
  the model could plausibly be considered systemic-risk, does the process
  described actually cover reporting to the AI Office, or only internal
  escalation?

If the schema or traceability matrix supplied to you includes other
x-standardRefs citations you can evaluate with confidence, check those too.

Output a JSON array of findings, each with exactly these keys:
- prompt: "Standards sufficiency"
- field_path: the field checked
- severity: "Info" if content is adequate but could be stronger, "Low" if a minor
  gap exists relative to the clause, "Medium" if the content only partially
  satisfies the clause, "High" if the field does not, in substance, satisfy the
  clause cited at all
- finding: specifically what the clause requires and what's missing or weak
- recommendation: what to add or change to close the gap

Here is the instance (and, if supplied, the relevant schema/matrix excerpts):

<paste model-card.instance.yaml or a rendered *.card.json here, plus any
x-standardRefs/description context you want the reviewer to check against>
```

---

## Prompt 4 — Disclosure Safety

**What it checks:** fields tagged `public` that actually disclose something
sensitive despite the tag, and fields tagged `internal`/`restricted` that seem
safe, and useful, to open up. This is the field-level visibility system's real
audit — the schema enforces that a field's tag can't exceed the card's overall
confidentiality ceiling, but it cannot judge whether any individual tag was the
right call.

**Inputs to provide:** the completed instance (YAML or JSON), ideally with each
field's `x-visibility` tag visible (the YAML master's comments include this; a
rendered `*.card.json` does not, so prefer the YAML or the full instance JSON for
this check).

**Prompt text:**

```
You are auditing an LLM model card's field-level visibility tags for disclosure
safety. Every field carries a tag: public, internal, restricted, or
regulator_on_request. Public-tagged fields are what would appear on a public
model card page; everything else stays internal to the organization or is
released only to a regulator on request.

For every field tagged "public" (or every field, if visibility tags are not
explicitly marked, treating fields present in a rendered *.public.json output as
the "public" set): read its value and judge whether a competitor or a journalist
reading it verbatim would learn something the organization likely did not intend
to disclose — for example, exact infrastructure details, unredacted vendor names
inside a nominally public field, or numbers that reveal more than the field's
apparent intent.

Separately, for fields tagged "internal" or "restricted": judge whether any of
them are actually safe, and useful to a downstream reader, to open up — content
that reads as generic, already public elsewhere, or valuable for a user's trust in
the model without disclosing anything sensitive.

Output a JSON array of findings, each with exactly these keys:
- prompt: "Disclosure safety"
- field_path: the field in question
- severity: "Info" for a borderline call worth a second opinion, "Low" for a tag
  that's probably fine but worth tightening the wording, "Medium" for content
  that likely over- or under-discloses, "High" for a public field that discloses
  something clearly sensitive
- finding: what the field says and why the tag looks wrong for it (over-disclosure
  or unnecessary restriction)
- recommendation: change the visibility tag, redact/generalize the content, or
  leave as-is with a one-line rationale

Here is the instance:

<paste model-card.instance.yaml (preferred, for visibility comments) or the full
instance JSON here>
```

---

## Prompt 5 — Red-Team & Bias Adequacy

**What it checks:** for higher-risk models specifically, whether
`evaluation.red_team_results` and `evaluation.subgroup_results` contain real
findings rather than an empty array or a one-line placeholder rationale — the
two fields most likely to be technically present but substantively empty on a
model that actually needs them filled in.

**Inputs to provide:** the completed instance (YAML or JSON), specifically
`model_identity.risk_tier`, `intended_use.intended_user_population`,
`evaluation.red_team_results`, `evaluation.subgroup_results`, and
`evaluation.safety_evaluations`.

**Prompt text:**

```
You are checking whether a model card's adversarial testing and fairness
evaluation are adequate for its declared risk level. First establish whether this
model warrants substantive red-team and subgroup evaluation: check
model_identity.risk_tier (Tier 3 or Tier 4 warrants it) and
intended_use.intended_user_population (inclusion of "Vulnerable Populations" or
"General Public / Consumers" warrants it even at lower tiers).

If the model warrants it:
- Check evaluation.red_team_results. An empty array, or an array containing only
  a placeholder object with no real content (e.g. an empty rationale, "N/A", or a
  single vague line), is inadequate for a model at this risk level. Look for
  evidence of actual adversarial testing: specific attack categories attempted,
  outcomes, and remediation.
- Check evaluation.subgroup_results similarly. It must contain either genuine
  disaggregated performance results across demographic or protected-class splits,
  or — if subgroup evaluation genuinely was not performed — an explicit,
  specific rationale for why not (not just "not evaluated" with no explanation).
- Check evaluation.safety_evaluations.jailbreak_pass_rate and .toxicity_score for
  plausibility — a suspiciously perfect score (e.g. exactly 0) on either without
  supporting methodology described elsewhere is worth flagging.

If the model does NOT warrant substantive red-team/subgroup evaluation at its
declared risk tier and user population, say so explicitly and do not report
findings against these fields — an empty array is legitimate for a genuinely
low-risk, internal-only model, and flagging it anyway would be a false positive.

Output a JSON array of findings, each with exactly these keys:
- prompt: "Red-team & bias adequacy"
- field_path: "evaluation.red_team_results" or "evaluation.subgroup_results" or
  "evaluation.safety_evaluations" as appropriate
- severity: "Info" if adequate but could be more detailed, "Low" if thin but
  present, "Medium" if present but not credible for this risk level, "High" if
  effectively empty on a model that clearly warrants substantive evaluation
- finding: what's missing or implausible, referencing the risk_tier/user
  population that makes it warranted
- recommendation: what evaluation work or documentation is needed

Here is the instance:

<paste model-card.instance.yaml or a rendered *.card.json here>
```

---

## Notes on Reliability

LLM-assisted review has known failure modes of its own: it can miss context that
isn't in the instance (e.g. a mitigation documented elsewhere but not linked via
`evidence_index`), it can over-flag stylistic choices as substantive gaps, and its
severity judgments are inconsistent across runs. Running the same prompt twice and
comparing findings is a reasonable sanity check for a Tier 3+ model. None of this
replaces the human judgment captured in the
[Assurance & Quality Checklist](Assurance_and_Quality_Checklist.docx) — it exists
to make that human review faster and less likely to miss something obvious.
