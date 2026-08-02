---
model_name: SupportTriage-7B
license: Apache-2.0
version: 1.0.0
base_model:
  - OpenBase-7B-v2
language:
  - en
pipeline_tag: text
---

# SupportTriage-7B

## Model Identity & Release Status

**Model name:** SupportTriage-7B

**Version:** 1.0.0

**Release date:** 2026-07-15

**Distribution method:**

- api

## Model Pedigree & Scope

**Base architecture:** Transformer Decoder

**Parameter count:**

- Total billions: 7

**Modality:**

- text

**Io format:** text-in / text-out (ticket text -> category + priority + suggested response)

**License:** Apache-2.0

**Base models:**

- OpenBase-7B-v2

**Modification type:** fine-tune

**Context window tokens:** 8192

**Languages:**

- en

**Knowledge cutoff:** 2026-03-01

## Intended Use, Users & Out-of-Scope Use

**Purpose description:** Classifies and triages inbound customer support tickets by category and priority, and drafts a suggested first response for a human agent to review before sending.

**Acceptable use policy:** For use by trained support agents as a drafting and triage aid only. All suggested responses require human review before being sent to a customer.

**Intended user population:**

- Internal Employees

**Direct use:** Internal support-desk ticket triage and response drafting.

**Downstream use:** Not licensed for integration into other internal or external systems without a new review.

**Out of scope use:**

- Fully automated customer-facing responses without human review
- Legal, medical, or financial advice
- Non-English ticket handling

**Prohibited uses:**

- Any customer-facing deployment without a human in the loop
- Use outside the support ticketing system it was evaluated in

## Training & Adaptation Record

**Training paradigm:** Supervised-Fine-Tuning

**Energy consumption:**

- Kwh known or estimated: 380
- Carbon equivalent kg: 160
- Estimation method: Derived from GPU hours and regional grid carbon intensity.

## Evaluation & Test, Evaluation, Verification and Validation (TEVV)

**Benchmark results:**

- metric_name: Category classification accuracy, score: 0.91, benchmark_dataset: Internal held-out ticket set, n=2,400
- metric_name: Priority classification accuracy, score: 0.86, benchmark_dataset: Internal held-out ticket set, n=2,400

**Evaluation gaps:** Not evaluated on ticket volume spikes or on categories introduced after the March 2026 data cutoff; non-English tickets were excluded from evaluation, consistent with being out of scope for this version.

## Risks - Safety, Fairness, Privacy, Security

**Limitations:** Performance degrades on ticket categories not well represented in the training window, and the model has no visibility into ticket history beyond the current conversation.

## Monitoring, Incidents, Updates & Retirement

**Change log:**

- version: 1.0.0, date: 2026-07-15, summary: Initial production release.

## Environmental & Operational Footprint

**Hardware class:** Single GPU sufficient for inference
