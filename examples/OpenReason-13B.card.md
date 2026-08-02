---
model_name: OpenReason-13B
license: Apache-2.0
version: 2.1.0
language:
  - en
  - es
  - fr
  - de
  - ja
pipeline_tag: text
---

# OpenReason-13B

## Model Identity & Release Status

**Model name:** OpenReason-13B

**Version:** 2.1.0

**Release date:** 2026-06-01

**Distribution method:**

- download
- api

## Model Pedigree & Scope

**Base architecture:** Transformer Decoder, dense

**Parameter count:**

- Total billions: 13

**Modality:**

- text

**Io format:** text-in / text-out, chat-formatted, with tool-call support

**License:** Apache-2.0

**Modification type:** pretrain

**Context window tokens:** 32768

**Languages:**

- en
- es
- fr
- de
- ja

**Knowledge cutoff:** 2026-02-01

## Intended Use, Users & Out-of-Scope Use

**Purpose description:** A general-purpose reasoning, coding, and analysis assistant, released as an open-weight foundation model for developers and researchers to build on, and separately offered as a hosted consumer/B2B chat API.

**Acceptable use policy:** Published Acceptable Use Policy at openreason.example/policies/aup — covers both the downloadable weights and the hosted API.

**Intended user population:**

- General Public / Consumers
- External B2B Clients

**Direct use:** Direct chat-based question answering, coding assistance, and document analysis via the hosted API or a locally served copy of the open weights.

**Downstream use:** Frequently integrated by third parties into their own products via the API or fine-tuned/adapted from the downloaded weights; see high_risk_system_addendum for one known high-risk downstream use.

**Out of scope use:**

- Autonomous decision-making without human review in consequential domains (employment, credit, housing, benefits)
- Medical diagnosis or treatment recommendations
- Real-time safety-critical control systems

**Prohibited uses:**

- Generating content that violates the published Acceptable Use Policy
- Deployment in a way that removes required human oversight for high-risk downstream systems built on this model

## Training & Adaptation Record

**Training paradigm:** Pretrained-from-scratch

**Energy consumption:**

- Kwh known or estimated: 615000
- Carbon equivalent kg: 187000
- Estimation method: Metered facility power draw during the training run, converted using the regional grid carbon intensity for eu-west.

## Evaluation & Test, Evaluation, Verification and Validation (TEVV)

**Benchmark results:**

- metric_name: MMLU, score: 0.789, benchmark_dataset: MMLU (5-shot)
- metric_name: HumanEval, score: 0.71, benchmark_dataset: HumanEval (pass@1)
- metric_name: GSM8K, score: 0.88, benchmark_dataset: GSM8K (8-shot CoT)

**Evaluation gaps:** Non-English performance is measurably weaker than English (6-11 points on translated benchmarks) and is disclosed publicly. OOD confabulation is not fully solved (see ood_uncertainty_testing). Long-horizon agentic tasks beyond ~15 tool-call steps were not systematically evaluated. Red-team coverage of highly specialized biological/chemical uplift scenarios was performed by external specialists but is not exhaustive and is re-run only annually.

## Risks - Safety, Fairness, Privacy, Security

**Limitations:** Weaker performance in non-English languages than in English; incomplete elimination of mild stereotypical associations detected in subgroup testing; open-weight distribution means downstream safety-training removal cannot be technically prevented, only discouraged by license terms; long-horizon agentic behavior beyond ~15 tool-call steps is not fully characterized.

## Monitoring, Incidents, Updates & Retirement

**Change log:**

- version: 1.0.0, date: 2025-11-01, summary: Initial public release.
- version: 2.0.0, date: 2026-04-15, summary: Full retrain on an expanded and further-deduplicated corpus; extended context window from 8K to 32K tokens.
- version: 2.1.0, date: 2026-06-01, summary: Safety patch following the Q1 2026 external red-team engagement; added tool-call chaining depth limit.

## Environmental & Operational Footprint

**Hardware class:** Single high-memory GPU (24GB+) sufficient for quantized inference; multi-GPU recommended for full-precision serving at scale

**Energy carbon estimate:**

- Inference kwh per million tokens estimated: 4.2
