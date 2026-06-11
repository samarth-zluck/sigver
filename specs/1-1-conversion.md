# Spec: 1:1 Verification (single reference, single test)

## Status
Draft

## Type
Improvement

## Goal
Make verification strictly **1:1** — exactly one genuine reference image checked
against exactly one test image — instead of today's N:1 (one *or more* references
vs. one test).

## Current State
- How it works today:
  - `POST /staged_verify` (`app/main.py`) accepts `references: List[UploadFile]`
    (one or more) plus a single `test: UploadFile`, reads every reference into a
    list of `bytes`, and calls `staged_verify_pipeline(ref_files, test_bytes)`.
  - The two-stage pipeline (`app/forgery/pipeline.py`) builds a **centroid
    prototype** = L2-normalized mean of all reference embeddings, then computes
    `centroid_similarity`, a `reference_similarities` list (one median cosine per
    reference), and `min_reference_similarity` (min of that list).
  - `decide_from_similarities` (`app/similarity.py`) uses both signals: MATCH needs
    `centroid_similarity >= 0.90 AND min_ref >= 0.72`; else POTENTIAL_FORGERY if
    `centroid_similarity >= 0.83`; else NO_MATCH.
  - Two-stage flow: Stage 1 SigNet; short-circuit on NO_MATCH; else Stage 2 SigNet-F;
    `final_decision` = stage2 if run, else stage1.
- Known problems / limitations relevant to this change:
  - With a single reference the centroid equals that reference's embedding, so
    `centroid_similarity == reference_similarities[0] == min_reference_similarity`.
    The dual-threshold MATCH check collapses into a single comparison — fine, but
    redundant, and the `min_ref >= 0.72` guard becomes a no-op below 0.90.
  - Both stages preprocess + embed each reference **twice** (centroid loop and
    per-reference loop) — wasteful, and clearly avoidable at 1:1.
  - No validation today: an empty `references` list is not rejected, and any count
    is silently accepted.
  - `app/main.py` and `app/forgery/pipeline.py` import `from typing import List`,
    which violates `.claude/rules/code-style.md` (built-in generics only in `app/`).
- Relevant existing files: `app/main.py`, `app/forgery/pipeline.py`,
  `app/similarity.py`, `app/preprocess.py`, `app/embedding.py`,
  `app/forgery/__init__.py`.

## Proposed Change
- **Enforce 1:1 at the API boundary.** Change the route to accept a single
  `reference: UploadFile = File(...)` and a single `test: UploadFile = File(...)`.
  This makes the 1:1 contract explicit and self-documenting (a wrong count is a
  framework-level 422), rather than accepting a list and validating its length.
- **Simplify the pipeline to one reference.** Update `staged_verify_pipeline`,
  `signet_stage`, and `signetf_stage` to take a single `ref_bytes: bytes`:
  - Compute the reference embedding(s) **once** per stage and reuse them; no second
    preprocess/embed pass.
  - With one reference, the prototype is just that reference's (L2-normalized)
    embedding, so `centroid_similarity == reference_similarities[0] == min_ref`.
  - Keep `statistics.median` aggregation across **test crops** (the
    `preprocess_from_bytes` list contract still permits multi-crop) and across the
    single reference's crops.
- **Preserve the response contract.** Keep `centroid_similarity`,
  `reference_similarities` (now a single-element list), and
  `min_reference_similarity` exactly as `.claude/rules/api-conventions.md` mandates.
  At 1:1 all three carry the same value; this avoids a breaking change to the
  documented contract. Stage 2 still adds `model_path`.
- **Keep decision logic untouched.** `decide_from_similarities` stays the only place
  thresholds live (per `model-inference.md`). With 1 ref, MATCH effectively requires
  `similarity >= 0.90` (since `centroid == min_ref`), POTENTIAL_FORGERY at `>= 0.83`,
  else NO_MATCH — unchanged numbers.
- **Preserve two-stage behavior.** NO_MATCH short-circuit, SigNet-F fallback `note`,
  and `final_decision` = stage2-if-run-else-stage1 all remain.
- **Style cleanup in scope.** Replace `typing.List` with built-in generics (`bytes`,
  `list[...]`) in the touched `app/` files, per code-style rules.

Why this approach: a single `reference` field is the clearest expression of a 1:1
contract and removes the need for count-validation code, while keeping the response
shape and threshold logic stable so nothing downstream of the API breaks.

## Affected Files
- `app/main.py` — route signature: `references: List[UploadFile]` →
  `reference: UploadFile`; read one reference's bytes; drop `typing.List`.
- `app/forgery/pipeline.py` — `staged_verify_pipeline`, `signet_stage`,
  `signetf_stage` take a single `ref_bytes`; remove the centroid/per-reference
  double pass; compute reference embedding once; drop `typing.List`.
- `app/forgery/__init__.py` — re-export unchanged unless the function signature
  rename requires it (verify).
- `app/similarity.py` — no logic change expected (decision thresholds unchanged);
  confirm `decide_from_similarities` still receives a 1-element list.
- `.claude/rules/api-conventions.md` — update only if the request shape change
  (`references` list → single `reference`) needs documenting; the response contract
  is preserved.

## API Changes
- **Endpoint:** `POST /staged_verify` (unchanged path/method).
- **Request shape:** multipart form-data, now exactly:
  - `reference: UploadFile` (single genuine sample) — was `references: List[UploadFile]`.
  - `test: UploadFile` (the signature to check) — unchanged.
- **Response shape:** unchanged from the documented contract —
  `final_decision`, `stages.stage1` (and `stages.stage2` when run), optional `note`.
  Each stage keeps `decision`, `confidence`, `match_percentage`,
  `centroid_similarity`, `min_reference_similarity`, `reference_similarities`
  (now single-element); stage 2 adds `model_path`.

## Risks
- **Breaking change for any existing client** posting multiple `references` or using
  the field name `references` — they must switch to a single `reference` field.
- `reference_similarities` becomes a 1-element list; any consumer that assumed
  multiple entries should be checked.
- Manual testing needed: (1) a genuine 1:1 pair → MATCH; (2) a forgery pair →
  POTENTIAL_FORGERY or NO_MATCH; (3) a clearly different signature → NO_MATCH with
  stage-2 short-circuit `note`; (4) confirm response keys match the contract exactly.

## Open Questions
- **Field name:** single `reference` field (recommended, explicit 1:1) vs. keep
  `references` as a list and validate `len == 1` (less disruptive to existing
  callers). Spec recommends the single field — confirm before implementing.
- **Thresholds at 1:1:** keep current numbers (recommended — no retraining, decision
  logic stays centralized) vs. revisit now that `centroid == min_ref`. Spec assumes
  keep as-is.
